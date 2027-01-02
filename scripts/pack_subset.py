#!/usr/bin/env python3
"""Build-time static corpus font subsetter CLI for Moonlight Kai (按需打包).

Scans files, directories, globs, or inline text (HTML, Markdown, MDX, Astro,
JS/TS, JSX/TSX, Vue, Svelte, JSON, CSS, TXT) to collect the exact Unicode
codepoints present in ``dist/MoonlightKai-Regular.ttf``, and emits:

  - Content-hashed ``MoonlightKai-Subset-<hash>.woff2`` (plus optional ``--ttf``)
  - Ready-to-link ``moonlight-kai-subset.css`` with minimized ``unicode-range``
  - Machine-readable JSON report (optional ``--report`` / ``--json``) and
    concise human-readable size summary vs the full 2.38 MB WOFF2.

Key engineering guarantees:
  - ``--include-punct`` (enabled by default, disable via ``--no-include-punct``)
    includes all 33 non-Han punctuation & spacing codepoints in Moonlight Kai together
    with their full GPOS ``kern`` table, so adjacent CJK punctuation pairs
    (``」「``, ``）（``, ``！？``, ``，“``) always kern properly even when
    copy edits add new punctuation marks.
  - Exact vertical metric parity (``hhea``, ``OS/2``) and TrueType glyph
    outlines (``recalc_bounds=False``), ensuring 0.00px baseline or line-height
    shift relative to ``dist/MoonlightKai-Regular.woff2``.
  - Clean HTML / Astro / Vue / Markdown tag, comment, ``<script>``, and
    ``<style>`` stripping on markup inputs so CSS selectors or JS identifiers
    do not bloat the subset (disable via ``--raw`` when scanning JS/TS bundles
    whose text literals live inside scripts).

Dependencies: Python 3.12+ stdlib + ``fontTools[woff]`` + ``brotli``.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import html
import io
import json
import logging
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable, Sequence

from fontTools import subset
from fontTools.ttLib import TTFont

logging.getLogger("fontTools").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FONT = ROOT / "dist" / "MoonlightKai-Regular.ttf"
DEFAULT_FULL_WOFF2 = ROOT / "dist" / "MoonlightKai-Regular.woff2"
DEFAULT_SUBSET_NAME = "MoonlightKai-Subset"
DEFAULT_OUT_DIR = ROOT / "dist" / "subset"

HAN_RANGES: tuple[tuple[int, int], ...] = (
    (0x3400, 0x4DBF),
    (0x4E00, 0x9FFF),
    (0xF900, 0xFAFF),
    (0x20000, 0x323AF),
)

SUPPORTED_SCAN_SUFFIXES: frozenset[str] = frozenset(
    {
        ".html",
        ".htm",
        ".xhtml",
        ".svg",
        ".xml",
        ".md",
        ".mdx",
        ".markdown",
        ".astro",
        ".vue",
        ".svelte",
        ".js",
        ".mjs",
        ".cjs",
        ".jsx",
        ".ts",
        ".mts",
        ".cts",
        ".tsx",
        ".json",
        ".txt",
        ".yaml",
        ".yml",
        ".toml",
        ".csv",
    }
)

HTML_LIKE_SUFFIXES: frozenset[str] = frozenset(
    {".html", ".htm", ".xhtml", ".svg", ".xml"}
)
COMPONENT_MARKUP_SUFFIXES: frozenset[str] = frozenset(
    {".astro", ".vue", ".svelte"}
)
MARKDOWN_SUFFIXES: frozenset[str] = frozenset({".md", ".mdx", ".markdown"})

SKIP_DIR_NAMES: frozenset[str] = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        "node_modules",
        "__pycache__",
        ".venv",
        "venv",
        ".next",
        ".nuxt",
        ".cache",
        ".turbo",
    }
)

VISIBLE_HTML_ATTRS: frozenset[str] = frozenset(
    {
        "title",
        "alt",
        "placeholder",
        "aria-label",
        "aria-description",
        "label",
        "summary",
    }
)

_FRONTMATTER_RE = re.compile(r"\A---\r?\n[\s\S]*?\r?\n---\r?\n")
_ASTRO_FENCE_RE = re.compile(r"\A---\r?\n([\s\S]*?)\r?\n---\r?\n")
_HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")
_SCRIPT_STYLE_BLOCK_RE = re.compile(
    r"<(script|style)\b[^>]*>[\s\S]*?</\1\s*>",
    re.IGNORECASE,
)
_QUOTED_LITERAL_RE = re.compile(
    r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)"""
)
_UNICODE_ESCAPE_RE = re.compile(
    r"\\u\{([0-9a-fA-F]{1,6})\}|\\u([0-9a-fA-F]{4})"
)


def is_han_codepoint(cp: int) -> bool:
    """Return True if ``cp`` belongs to a CJK ideograph block."""
    return any(lo <= cp <= hi for lo, hi in HAN_RANGES)


def format_unicode_range(codepoints: Iterable[int]) -> str:
    """Format integer codepoints into a minimized CSS ``unicode-range`` string."""
    ordered = sorted(set(codepoints))
    if not ordered:
        raise ValueError("Cannot format an empty unicode-range")
    parts: list[str] = []
    start = prev = ordered[0]
    for cp in ordered[1:]:
        if cp == prev + 1:
            prev = cp
        else:
            parts.append(
                f"U+{start:X}" if start == prev else f"U+{start:X}-{prev:X}"
            )
            start = prev = cp
    parts.append(f"U+{start:X}" if start == prev else f"U+{start:X}-{prev:X}")
    return ", ".join(parts)


class _VisibleHTMLTextExtractor(HTMLParser):
    """Extract visible text nodes and user-facing attribute values from HTML."""

    _MUTED_TAGS = frozenset({"script", "style", "template"})
    _BUTTON_INPUT_TYPES = frozenset({"submit", "button", "reset"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._muted_stack: list[str] = []
        self.chunks: list[str] = []

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        lower = tag.lower()
        if lower in self._MUTED_TAGS:
            self._muted_stack.append(lower)
            return
        if self._muted_stack:
            return
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if lower == "meta":
            name = (
                attr_map.get("name")
                or attr_map.get("property")
                or ""
            ).lower()
            if any(
                key in name
                for key in ("title", "description", "site_name", "author")
            ):
                content = attr_map.get("content", "")
                if content:
                    self.chunks.append(content)
            return
        if lower == "input" and attr_map.get("type", "").lower() in self._BUTTON_INPUT_TYPES:
            btn_val = attr_map.get("value", "")
            if btn_val:
                self.chunks.append(btn_val)
        for key, val in attr_map.items():
            if val and key in VISIBLE_HTML_ATTRS:
                self.chunks.append(val)

    def handle_endtag(self, tag: str) -> None:
        lower = tag.lower()
        if self._muted_stack and self._muted_stack[-1] == lower:
            self._muted_stack.pop()

    def handle_data(self, data: str) -> None:
        if not self._muted_stack and data:
            self.chunks.append(data)


def _decode_js_unicode_escapes(text: str) -> str:
    def _repl(match: re.Match[str]) -> str:
        hex_str = match.group(1) or match.group(2)
        cp = int(hex_str, 16)
        if 0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
            return chr(cp)
        return match.group(0)

    return _UNICODE_ESCAPE_RE.sub(_repl, text)


def _is_ascii_ident_start(ch: str) -> bool:
    return ("A" <= ch <= "Z") or ("a" <= ch <= "z")


def _is_ascii_tag_char(ch: str) -> bool:
    return (
        ("A" <= ch <= "Z")
        or ("a" <= ch <= "z")
        or ("0" <= ch <= "9")
        or ch in "_.:-"
    )


def _strip_jsx_html_tags_preserving_prop_literals(text: str) -> tuple[str, list[str]]:
    """Strip HTML/JSX tags while preserving quoted attribute/prop string literals.

    Walks ``text`` character-by-character so ``>`` inside quoted strings
    (``label="A > B"``) or JSX brace expressions (``onClick={() => ...}``)
    never closes a tag prematurely, while comparison operators (``a < b``) and
    Chinese pseudo-book-titles (``<硅谷>``, ``<HarmonyOS 并不想替代 Android>``)
    stay untouched as visible prose.
    """
    out: list[str] = []
    prop_literals: list[str] = []
    n = len(text)
    i = 0

    while i < n:
        ch = text[i]
        if ch == "<" and i + 1 < n:
            nxt = text[i + 1]
            if nxt == ">":
                out.append(" ")
                i += 2
                continue
            is_close = nxt == "/" and i + 2 < n and _is_ascii_ident_start(text[i + 2])
            is_open = _is_ascii_ident_start(nxt)
            if is_close or is_open:
                j = i + (2 if is_close else 1)
                while j < n and _is_ascii_tag_char(text[j]):
                    j += 1
                brace_depth = 0
                quote_char: str | None = None
                lit_start = -1
                found_end = False
                local_lits: list[str] = []
                # Track whether unquoted/unbraced top-level tokens inside `<Tag ...>`
                # look like valid HTML/JSX attributes rather than prose (`<HarmonyOS 并不想...>`).
                valid_tag_body = True
                while j < n:
                    c = text[j]
                    if quote_char is not None:
                        if c == "\\" and j + 1 < n:
                            j += 2
                            continue
                        if c == quote_char:
                            raw_lit = text[lit_start:j]
                            local_lits.append(
                                html.unescape(_decode_js_unicode_escapes(raw_lit))
                            )
                            quote_char = None
                        j += 1
                        continue
                    if c in ('"', "'", "`"):
                        quote_char = c
                        lit_start = j + 1
                        j += 1
                        continue
                    if c == "{":
                        brace_depth += 1
                        j += 1
                        continue
                    if c == "}" and brace_depth > 0:
                        brace_depth -= 1
                        j += 1
                        continue
                    if brace_depth == 0:
                        if c == ">":
                            found_end = True
                            j += 1
                            break
                        if c == "<" or ord(c) >= 0x80:
                            # Unquoted non-ASCII or nested `<` at top level means
                            # this is prose like `<HarmonyOS 并不想替代 Android>`!
                            valid_tag_body = False
                            break
                    j += 1
                if found_end and valid_tag_body:
                    prop_literals.extend(local_lits)
                    out.append(" ")
                    i = j
                    continue
        out.append(ch)
        i += 1

    return "".join(out), prop_literals


def extract_text_from_HTML(raw: str) -> str:
    """Strip ``<script>``, ``<style>``, comments, and HTML tags cleanly."""
    parser = _VisibleHTMLTextExtractor()
    parser.feed(raw)
    parser.close()
    return "\n".join(parser.chunks)


def extract_text_for_path(path: Path, raw: str, *, raw_mode: bool = False) -> str:
    """Extract renderable text from ``raw`` according to ``path``'s file type."""
    if raw_mode:
        return _decode_js_unicode_escapes(raw)

    suffix = path.suffix.lower()
    if suffix in HTML_LIKE_SUFFIXES:
        return extract_text_from_HTML(raw)

    if suffix in COMPONENT_MARKUP_SUFFIXES:
        pieces: list[str] = []
        body = raw
        if suffix == ".astro":
            m = _ASTRO_FENCE_RE.match(body)
            if m:
                fence_code = m.group(1)
                for lit in _QUOTED_LITERAL_RE.findall(fence_code):
                    pieces.append(_decode_js_unicode_escapes(lit[1:-1]))
                body = body[m.end() :]
        # Also keep string literals inside <script> blocks in Vue/Svelte/Astro
        # while stripping <style> blocks and HTML tag names!
        for script_match in re.finditer(
            r"<script\b[^>]*>([\s\S]*?)</script\s*>", body, re.IGNORECASE
        ):
            for lit in _QUOTED_LITERAL_RE.findall(script_match.group(1)):
                pieces.append(_decode_js_unicode_escapes(lit[1:-1]))
        cleaned = _HTML_COMMENT_RE.sub(" ", body)
        cleaned = _SCRIPT_STYLE_BLOCK_RE.sub(" ", cleaned)
        stripped, tag_lits = _strip_jsx_html_tags_preserving_prop_literals(cleaned)
        pieces.extend(tag_lits)
        pieces.append(html.unescape(_decode_js_unicode_escapes(stripped)))
        return "\n".join(pieces)

    if suffix in MARKDOWN_SUFFIXES:
        pieces = []
        m = _FRONTMATTER_RE.match(raw)
        body = raw
        if m:
            # Keep YAML frontmatter string values (title, description, tags)
            for line in raw[: m.end()].splitlines():
                if ":" in line:
                    _, val = line.split(":", 1)
                    pieces.append(val)
            body = raw[m.end() :]
        cleaned = _HTML_COMMENT_RE.sub(" ", body)
        cleaned = _SCRIPT_STYLE_BLOCK_RE.sub(" ", cleaned)
        stripped, tag_lits = _strip_jsx_html_tags_preserving_prop_literals(cleaned)
        pieces.extend(tag_lits)
        pieces.append(html.unescape(_decode_js_unicode_escapes(stripped)))
        return "\n".join(pieces)

    if suffix in {".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx"}:
        return _decode_js_unicode_escapes(raw)

    if suffix == ".json":
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            return _decode_js_unicode_escapes(raw)
        strings: list[str] = []

        def _walk(node: object) -> None:
            if isinstance(node, str):
                strings.append(node)
            elif isinstance(node, list):
                for item in node:
                    _walk(item)
            elif isinstance(node, dict):
                for val in node.values():
                    _walk(val)

        _walk(obj)
        return "\n".join(strings)

    return raw


def resolve_scan_targets(patterns: Sequence[str | Path]) -> list[Path]:
    """Expand file paths, directories, and glob patterns into sorted unique files."""
    resolved: list[Path] = []
    seen: set[Path] = set()

    def _add_file(p: Path) -> None:
        rp = p.resolve()
        if rp not in seen and rp.is_file():
            seen.add(rp)
            resolved.append(rp)

    def _walk_dir(directory: Path) -> None:
        for child in sorted(directory.iterdir()):
            if child.name in SKIP_DIR_NAMES:
                continue
            if child.is_dir():
                _walk_dir(child)
            elif (
                child.is_file()
                and child.suffix.lower() in SUPPORTED_SCAN_SUFFIXES
            ):
                _add_file(child)

    for item in patterns:
        raw_str = str(item)
        candidate = Path(raw_str)
        if candidate.exists():
            if candidate.is_dir():
                _walk_dir(candidate)
            elif candidate.is_file():
                _add_file(candidate)
            continue

        matches = sorted(glob.glob(raw_str, recursive=True))
        if not matches:
            raise FileNotFoundError(
                f"Scan target matched no files or directories: {raw_str}"
            )
        for match_str in matches:
            mp = Path(match_str)
            if mp.is_dir():
                _walk_dir(mp)
            elif mp.is_file():
                _add_file(mp)

    return resolved


def collect_corpus_codepoints(
    *,
    scan_targets: Sequence[str | Path] = (),
    inline_texts: Sequence[str] = (),
    chars_files: Sequence[str | Path] = (),
    raw_mode: bool = False,
) -> tuple[set[int], list[Path]]:
    """Collect all valid Unicode codepoints from scan targets, texts, and char files."""
    found: set[int] = set()
    scanned_files = resolve_scan_targets(scan_targets) if scan_targets else []

    def _ingest_text(text: str) -> None:
        for ch in text:
            cp = ord(ch)
            # Filter lone UTF-16 surrogates defensively; keep all BMP & astral
            # (non-BMP / supplementary plane) scalar values intact.
            if not (0xD800 <= cp <= 0xDFFF):
                found.add(cp)

    for file_path in scanned_files:
        try:
            raw = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            raw = file_path.read_text(encoding="utf-8", errors="ignore")
        extracted = extract_text_for_path(file_path, raw, raw_mode=raw_mode)
        _ingest_text(extracted)

    for txt in inline_texts:
        _ingest_text(txt)

    for cf in chars_files:
        cf_path = Path(cf)
        if not cf_path.exists():
            raise FileNotFoundError(f"Characters file not found: {cf_path}")
        _ingest_text(cf_path.read_text(encoding="utf-8"))

    return found, scanned_files


def subset_font_bytes(
    source_font_bytes: bytes,
    codepoints: Sequence[int],
    *,
    preserve_kern: bool,
    flavor: str | None = "woff2",
) -> bytes:
    """Subset ``source_font_bytes`` to ``codepoints`` with exact metric & outline parity."""
    tt = TTFont(io.BytesIO(source_font_bytes))

    orig_hhea = {
        attr: getattr(tt["hhea"], attr)
        for attr in ("ascent", "descent", "lineGap")
    }
    orig_vhea = (
        {
            attr: getattr(tt["vhea"], attr)
            for attr in ("ascent", "descent", "lineGap")
            if hasattr(tt["vhea"], attr)
        }
        if "vhea" in tt
        else {}
    )
    orig_os2 = {
        attr: getattr(tt["OS/2"], attr)
        for attr in (
            "sTypoAscender",
            "sTypoDescender",
            "sTypoLineGap",
            "usWinAscent",
            "usWinDescent",
            "sxHeight",
            "sCapHeight",
            "fsSelection",
            "xAvgCharWidth",
        )
        if hasattr(tt["OS/2"], attr)
    }
    orig_gasp = dict(tt["gasp"].gaspRange) if "gasp" in tt else None

    opts = subset.Options()
    opts.desubroutinize = True
    opts.hinting = True
    opts.recalc_bounds = False
    opts.recalc_timestamp = False
    opts.recalc_average_width = False
    opts.prune_unicode_ranges = False
    opts.prune_codepage_ranges = False
    opts.notdef_glyph = True
    opts.notdef_outline = True
    opts.name_IDs = [0, 1, 2, 3, 4, 5, 6]
    opts.name_legacy = True
    opts.name_languages = ["*"]
    for tbl in ("hhea", "OS/2", "vhea", "gasp"):
        if tbl in tt and tbl not in opts.no_subset_tables:
            opts.no_subset_tables.append(tbl)

    if preserve_kern:
        opts.layout_features = ["kern"]
        opts.layout_scripts = ["*"]
    else:
        opts.layout_features = []
        if "GPOS" not in opts.drop_tables:
            opts.drop_tables.append("GPOS")
        if "GSUB" not in opts.drop_tables:
            opts.drop_tables.append("GSUB")

    subsetter = subset.Subsetter(options=opts)
    subsetter.populate(unicodes=list(codepoints))
    subsetter.subset(tt)

    for attr, val in orig_hhea.items():
        setattr(tt["hhea"], attr, val)
    if "vhea" in tt:
        for attr, val in orig_vhea.items():
            setattr(tt["vhea"], attr, val)
    for attr, val in orig_os2.items():
        setattr(tt["OS/2"], attr, val)
    if orig_gasp is not None and "gasp" in tt:
        tt["gasp"].gaspRange = dict(orig_gasp)

    out = io.BytesIO()
    tt.flavor = flavor
    tt.save(out)
    tt.close()
    return out.getvalue()


def render_subset_css(
    *,
    woff2_filename: str,
    unicode_range: str,
    char_count: int,
    woff2_kb: float,
    font_family: str = "Moonlight Kai",
    url_prefix: str = "./",
    font_display: str = "swap",
) -> str:
    """Render ready-to-link ``moonlight-kai-subset.css``."""
    prefix = url_prefix
    if prefix and not prefix.endswith("/"):
        prefix += "/"
    src_url = f"{prefix}{woff2_filename}"
    return "\n".join(
        (
            "/* Moonlight Kai Static Subset (auto-generated by scripts/pack_subset.py) */",
            f"/* Codepoints: {char_count} | Size: {woff2_kb:.2f} KB */",
            "@font-face {",
            f'  font-family: "{font_family}";',
            f'  src: url("{src_url}") format("woff2");',
            "  font-weight: 400;",
            "  font-style: normal;",
            f"  font-display: {font_display};",
            f"  unicode-range: {unicode_range};",
            "}",
            "",
        )
    )


def pack_subset(
    *,
    font_path: Path = DEFAULT_FONT,
    out_dir: Path = DEFAULT_OUT_DIR,
    scan_targets: Sequence[str | Path] = (),
    inline_texts: Sequence[str] = (),
    chars_files: Sequence[str | Path] = (),
    include_punct: bool = True,
    emit_ttf: bool = False,
    raw_mode: bool = False,
    font_family: str = "Moonlight Kai",
    name_prefix: str = DEFAULT_SUBSET_NAME,
    css_filename: str = "moonlight-kai-subset.css",
    url_prefix: str = "./",
    font_display: str = "swap",
    report_path: Path | None = None,
    clean_stale: bool = True,
) -> dict[str, object]:
    """Scan input corpus, build content-hashed subset WOFF2 (+ optional TTF) & CSS."""
    if not font_path.exists():
        raise FileNotFoundError(f"Source font not found: {font_path}")

    source_bytes = font_path.read_bytes()
    with TTFont(io.BytesIO(source_bytes)) as tt:
        cmap = tt.getBestCmap() or {}
        has_gpos = "GPOS" in tt

    font_cps = set(cmap.keys())
    font_punct_cps = {cp for cp in font_cps if not is_han_codepoint(cp)}

    corpus_cps, scanned_files = collect_corpus_codepoints(
        scan_targets=scan_targets,
        inline_texts=inline_texts,
        chars_files=chars_files,
        raw_mode=raw_mode,
    )

    matched_corpus_cps = corpus_cps & font_cps
    matched_han_cps = {cp for cp in matched_corpus_cps if is_han_codepoint(cp)}
    matched_punct_cps = matched_corpus_cps - matched_han_cps
    unsupported_han_cps = sorted(
        cp for cp in corpus_cps - font_cps if is_han_codepoint(cp)
    )

    selected_cps_set = set(matched_corpus_cps)
    if include_punct:
        selected_cps_set |= font_punct_cps

    # Even if input corpus is completely empty and --no-include-punct was passed,
    # keep U+0020 (or the lowest mapped codepoint) so we emit a valid, loadable
    # WOFF2 font rather than crashing with an empty cmap/glyf table!
    fallback_minimal = False
    if not selected_cps_set:
        fallback_minimal = True
        if 0x20 in font_cps:
            selected_cps_set.add(0x20)
        elif font_cps:
            selected_cps_set.add(min(font_cps))

    selected_cps = sorted(selected_cps_set)
    preserve_kern = has_gpos and bool(selected_cps_set & font_punct_cps)

    woff2_bytes = subset_font_bytes(
        source_bytes,
        selected_cps,
        preserve_kern=preserve_kern,
        flavor="woff2",
    )
    digest = hashlib.sha256(woff2_bytes).hexdigest()
    short_hash = digest[:8]
    woff2_filename = f"{name_prefix}-{short_hash}.woff2"

    out_dir.mkdir(parents=True, exist_ok=True)
    if clean_stale:
        for old_file in out_dir.glob(f"{name_prefix}-*.woff2"):
            old_file.unlink()
        if emit_ttf:
            for old_ttf in out_dir.glob(f"{name_prefix}-*.ttf"):
                old_ttf.unlink()

    woff2_out_path = out_dir / woff2_filename
    woff2_out_path.write_bytes(woff2_bytes)

    ttf_filename: str | None = None
    ttf_bytes_len: int | None = None
    if emit_ttf:
        ttf_bytes = subset_font_bytes(
            source_bytes,
            selected_cps,
            preserve_kern=preserve_kern,
            flavor=None,
        )
        ttf_hash = hashlib.sha256(ttf_bytes).hexdigest()[:8]
        ttf_filename = f"{name_prefix}-{ttf_hash}.ttf"
        (out_dir / ttf_filename).write_bytes(ttf_bytes)
        ttf_bytes_len = len(ttf_bytes)

    urange = format_unicode_range(selected_cps)
    woff2_kb = round(len(woff2_bytes) / 1024.0, 2)

    css_text = render_subset_css(
        woff2_filename=woff2_filename,
        unicode_range=urange,
        char_count=len(selected_cps),
        woff2_kb=woff2_kb,
        font_family=font_family,
        url_prefix=url_prefix,
        font_display=font_display,
    )
    css_path = out_dir / css_filename
    css_path.write_text(css_text, encoding="utf-8")

    full_woff2_bytes = (
        DEFAULT_FULL_WOFF2.stat().st_size
        if DEFAULT_FULL_WOFF2.exists() and font_path.resolve() == DEFAULT_FONT.resolve()
        else None
    )
    saved_vs_full_woff2_pct = (
        round((1.0 - len(woff2_bytes) / full_woff2_bytes) * 100.0, 2)
        if full_woff2_bytes
        else None
    )
    saved_vs_raw_ttf_pct = round(
        (1.0 - len(woff2_bytes) / len(source_bytes)) * 100.0, 2
    )

    report: dict[str, object] = {
        "schema_version": 1,
        "font_family": font_family,
        "source_ttf": str(font_path),
        "source_ttf_bytes": len(source_bytes),
        "source_ttf_kb": round(len(source_bytes) / 1024.0, 2),
        "full_woff2_bytes": full_woff2_bytes,
        "full_woff2_kb": (
            round(full_woff2_bytes / 1024.0, 2) if full_woff2_bytes else None
        ),
        "scanned_file_count": len(scanned_files),
        "scanned_files": [str(p) for p in scanned_files],
        "include_punct": include_punct,
        "preserve_kern": preserve_kern,
        "empty_input_fallback": fallback_minimal,
        "corpus_unique_codepoints": len(corpus_cps),
        "matched_han_count": len(matched_han_cps),
        "matched_punct_count": len(matched_punct_cps),
        "selected_char_count": len(selected_cps),
        "unsupported_han_count": len(unsupported_han_cps),
        "unsupported_han_sample": "".join(
            chr(c) for c in unsupported_han_cps[:32]
        ),
        "woff2_file": woff2_filename,
        "woff2_sha256": digest,
        "woff2_hash": short_hash,
        "woff2_bytes": len(woff2_bytes),
        "woff2_kb": woff2_kb,
        "ttf_file": ttf_filename,
        "ttf_bytes": ttf_bytes_len,
        "ttf_kb": round(ttf_bytes_len / 1024.0, 2) if ttf_bytes_len else None,
        "css_file": css_filename,
        "unicode_range": urange,
        "saved_vs_full_woff2_pct": saved_vs_full_woff2_pct,
        "saved_vs_source_ttf_pct": saved_vs_raw_ttf_pct,
    }

    if report_path is not None:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return report


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build-time static corpus font subsetter for Moonlight Kai."
    )
    parser.add_argument(
        "--scan",
        nargs="+",
        default=[],
        metavar="PATH_OR_GLOB",
        help="Files, directories, or glob patterns to scan (HTML/MD/MDX/Astro/JS/TS/Vue/JSON/TXT).",
    )
    parser.add_argument(
        "--text",
        action="append",
        default=[],
        help="Inline text string to include (repeatable).",
    )
    parser.add_argument(
        "--chars-file",
        action="append",
        default=[],
        help="UTF-8 text file of characters to include (repeatable).",
    )
    parser.add_argument(
        "--font",
        type=Path,
        default=DEFAULT_FONT,
        help=f"Source TrueType font path (default: {DEFAULT_FONT})",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"Output directory for subset WOFF2 and CSS (default: {DEFAULT_OUT_DIR})",
    )
    parser.add_argument(
        "--include-punct",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Include all Moonlight Kai CJK punctuation & GPOS kern rules (default: enabled; use --no-include-punct to disable).",
    )
    parser.add_argument(
        "--ttf",
        action="store_true",
        help="Also emit a content-hashed subset .ttf alongside .woff2.",
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="Scan raw file bytes without stripping HTML/Markdown tags or <script>/<style> blocks.",
    )
    parser.add_argument(
        "--font-family",
        default="Moonlight Kai",
        help='CSS font-family name in @font-face (default: "Moonlight Kai")',
    )
    parser.add_argument(
        "--name-prefix",
        default=DEFAULT_SUBSET_NAME,
        help="Filename prefix before -<hash>.woff2 (default: %(default)s)",
    )
    parser.add_argument(
        "--css-name",
        default="moonlight-kai-subset.css",
        help="Generated CSS stylesheet filename (default: moonlight-kai-subset.css)",
    )
    parser.add_argument(
        "--url-prefix",
        default="./",
        help='URL prefix prepended to WOFF2 filename in CSS src (default: "./")',
    )
    parser.add_argument(
        "--font-display",
        default="swap",
        help="CSS font-display descriptor (default: swap)",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=None,
        help="Optional path to write a machine-readable JSON subset report.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print JSON report to stdout instead of human-readable summary.",
    )
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="Keep previous <name-prefix>-*.woff2 files in --out-dir.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if not (args.scan or args.text or args.chars_file):
        print(
            "Error: provide at least one input via --scan, --text, or --chars-file.",
            file=sys.stderr,
        )
        return 2

    report = pack_subset(
        font_path=args.font,
        out_dir=args.out_dir,
        scan_targets=args.scan,
        inline_texts=args.text,
        chars_files=args.chars_file,
        include_punct=args.include_punct,
        emit_ttf=args.ttf,
        raw_mode=args.raw,
        font_family=args.font_family,
        name_prefix=args.name_prefix,
        css_filename=args.css_name,
        url_prefix=args.url_prefix,
        font_display=args.font_display,
        report_path=args.report,
        clean_stale=not args.no_clean,
    )

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        full_kb = report["full_woff2_kb"]
        saved_w2 = report["saved_vs_full_woff2_pct"]
        vs_full = (
            f" ({saved_w2:.1f}% saved vs {full_kb:.1f} KB full WOFF2)"
            if full_kb is not None and saved_w2 is not None
            else ""
        )
        kern_note = "GPOS kern preserved" if report["preserve_kern"] else "no GPOS"
        print(
            f"Packed {report['selected_char_count']} chars "
            f"({report['matched_han_count']} Han + "
            f"{int(report['selected_char_count']) - int(report['matched_han_count'])} punct, "
            f"{kern_note}) from {report['scanned_file_count']} file(s)"
        )
        print(
            f"  Raw TTF {report['source_ttf_kb']:.1f} KB -> "
            f"{report['woff2_file']} ({report['woff2_kb']:.1f} KB){vs_full}"
        )
        if report["ttf_file"]:
            print(f"  Subset TTF: {report['ttf_file']} ({report['ttf_kb']:.1f} KB)")
        print(f"  CSS: {args.out_dir / args.css_name}")
        if int(report["unsupported_han_count"]) > 0:
            print(
                f"  Note: {report['unsupported_han_count']} non-GB2312 Han char(s) "
                f"in corpus will use fallback: {report['unsupported_han_sample']}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
