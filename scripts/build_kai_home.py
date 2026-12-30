"""Build the independent B study, or a proof covering supplied homepage extracts."""

import argparse
import re
from collections import defaultdict
from pathlib import Path

from build_kai_copy import ALL, period
from build_kai_five import draw
from build_kai_studies import OUT, write_study
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from kai_common import COMMON
from kai_details import DETAILS
from kai_labels import LABELS
from kai_marks import MARKS
from kai_reading import READING
from kai_reference import REFERENCE
from kai_sections import SECTIONS
from kai_strokes import bar, bowl
from kai_titles import TITLES

ROOT = Path(__file__).resolve().parents[1]
CJK = re.compile(r"[㐀-鿿　-〿！-～]")
# Use the same high dot and low open bowl across the name and running text.
EXTRA = {
    "言": """
M411 54 Q407 34 436 40 C530 54 609 126 567 172 Q535 210 510 177 Q467 109 411 54 Z
M62 228 L873 216 Q910 214 936 258 Q948 284 920 284 L108 296 Q73 297 62 228 Z
M210 372 L734 364 Q767 361 789 405 Q799 427 775 427 L249 435 Q217 436 210 372 Z
M212 512 L732 504 Q770 502 787 544 Q799 567 773 567 L250 575 Q221 576 212 512 Z
M179 644 Q176 625 199 631 L261 650 L272 892 Q270 936 236 947 Q208 951 196 897 Z
M224 657 L762 649 Q794 645 824 682 L804 909 Q797 948 765 945 Q735 940 729 903 L741 714 L224 722 Z
M239 840 L770 832 L765 899 L242 907 Z
""",
}


EXTRA["書"] = "\n".join(
    [
        bar(167, 102, 800, 52),
        bar(61, 207, 937, 55),
        bar(166, 311, 802, 52),
        "M749 101 Q790 81 828 123 L818 343 Q812 390 768 378 L745 354 Z",
        bar(143, 422, 855, 54),
        bar(59, 532, 939, 57),
        "M455 36 Q455 19 484 24 Q547 34 539 62 L536 555 L458 559 Z",
        bowl(179, 650, 818, 928, 77),
        "M225 763 L770 757 L769 809 L227 815 Z",
    ]
)
EXTRA["語"] = "\n".join(
    [
        "M148 72 Q142 54 167 59 Q327 103 286 173 Q255 210 230 178 Z",
        bar(35, 232, 405),
        bar(85, 372, 367, 54),
        bar(85, 510, 368, 54),
        bowl(78, 654, 368, 896, 65),
        bar(436, 112, 903, 61),
        "M589 148 L667 140 L607 480 L529 482 Z",
        "M451 286 L779 281 Q811 276 842 311 L824 493 L751 495 L764 339 L484 345 Q458 345 451 286 Z",
        bar(385, 474, 955, 63),
        bowl(454, 646, 890, 904, 73),
    ]
)
EXTRA["宿"] = "\n".join(
    [
        "M416 43 Q411 26 437 31 Q582 60 545 120 Q515 147 493 128 Z",
        "M124 151 Q132 129 151 151 Q186 234 120 324 Q95 351 58 318 Q36 292 65 266 Q109 221 124 151 Z",
        "M144 177 L847 165 Q883 157 936 222 Q947 239 922 255 L801 311 Q778 323 785 296 L824 230 L144 241 Z",
        "M275 288 Q284 271 307 280 Q369 311 354 339 Q242 532 65 648 Q31 659 51 631 Q196 478 275 288 Z",
        "M183 510 L261 439 L262 859 Q260 927 225 953 Q194 958 184 900 Z",
        bar(387, 358, 940, 61),
        "M544 400 L643 393 Q612 468 543 547 L483 545 Z",
        bowl(367, 535, 880, 913, 76),
        "M412 695 L838 689 L838 748 L413 756 Z",
    ]
)
EXTRA["紙"] = "\n".join(
    [
        "M219 51 Q228 32 250 42 Q316 73 297 105 L133 321 L280 313 L244 364 L104 397 Q71 406 48 328 Q131 238 219 51 Z",
        "M332 199 Q344 182 390 212 Q425 235 406 259 Q300 412 158 551 L355 519 L375 557 L114 635 Q76 646 51 562 Q211 411 332 199 Z",
        "M309 443 Q305 422 331 436 Q473 545 415 600 Q377 632 366 592 Z",
        "M203 573 L275 556 L277 861 Q274 932 242 948 Q217 949 206 893 Z",
        "M95 673 Q103 658 148 682 Q173 695 161 720 Q114 815 47 875 Q19 889 32 858 Z",
        "M314 666 Q310 647 333 660 Q467 747 416 806 Q384 839 371 806 Z",
        "M833 66 Q851 53 891 108 Q907 130 876 143 Q741 190 514 212 L493 175 Q696 131 833 66 Z",
        "M459 159 Q456 140 481 149 L537 174 L536 805 L650 746 Q678 732 666 760 L508 921 Q480 946 443 869 Q459 845 459 808 Z",
        bar(484, 427, 930, 66),
        "M643 175 L723 154 C721 547 761 747 869 818 Q885 831 891 806 L923 671 Q935 644 945 676 L947 871 Q954 972 862 931 C682 850 646 542 643 175 Z",
    ]
)


EXTRA["殼"] = "\n".join(
    [
        bar(43, 155, 473, 60),
        "M216 58 Q215 37 240 43 Q299 51 295 79 L293 314 L219 316 Z",
        bar(81, 291, 435, 56),
        "M79 405 Q88 384 102 406 Q132 475 83 557 Q62 584 34 554 Q18 533 39 504 Q64 464 79 405 Z",
        "M89 425 L385 420 Q414 416 443 459 Q451 471 436 487 L362 552 Q338 563 349 535 L366 478 L87 485 Z",
        "M148 589 Q146 572 166 579 L213 594 Q225 862 56 945 Q30 955 44 929 Q161 817 148 589 Z",
        "M171 603 L319 598 Q341 593 368 626 L358 793 L458 726 Q479 718 472 736 L337 895 Q326 906 314 893 L279 854 L292 806 L294 659 L171 663 Z",
        "M549 102 Q547 82 572 90 L621 106 Q632 321 493 393 Q467 404 478 381 Q556 295 549 102 Z",
        "M584 117 L758 110 Q780 105 811 140 L807 286 Q807 315 836 314 L866 313 Q883 310 888 289 L913 220 Q921 201 929 221 L940 300 L953 329 Q967 372 849 375 Q735 378 734 314 L736 173 L584 177 Z",
        "M490 470 L811 463 Q835 460 875 506 Q886 521 869 539 Q724 862 399 956 Q364 961 388 939 Q664 805 782 530 L506 535 Q492 536 490 470 Z",
        "M515 563 Q522 549 553 555 Q711 796 946 862 Q979 874 952 889 L880 928 Q863 939 831 922 Q630 817 515 563 Z",
    ]
)
EXTRA["鼹"] = "\n".join(
    [
        "M183 53 Q197 41 231 84 Q245 99 222 110 L122 141 L122 360 L61 366 L55 114 Q54 101 70 105 L93 112 Z",
        "M83 206 L187 204 L220 234 Q226 251 211 251 L91 254 Z",
        bar(253, 111, 447, 51),
        "M386 112 L420 107 Q451 124 448 147 L434 358 L373 361 Z",
        "M265 204 L402 201 L401 250 L283 252 Z",
        bar(76, 307, 436, 53),
        "M68 414 Q67 399 86 404 Q138 413 136 437 L131 811 L176 782 Q203 769 187 795 L97 914 Q84 937 43 862 Q68 841 68 814 Z",
        "M216 413 Q214 399 233 403 Q281 410 278 437 L276 777 L335 737 Q365 720 347 749 L246 877 Q230 899 197 833 Q216 811 216 786 Z",
        "M370 412 Q369 397 393 402 Q433 410 430 431 Q427 739 474 819 L488 746 Q498 724 501 751 L497 881 Q495 944 459 919 Q376 849 370 412 Z",
        "M112 469 L131 452 Q210 500 189 548 Q166 576 150 541 Z",
        "M112 605 L131 590 Q209 637 189 684 Q166 711 150 678 Z",
        "M252 453 L274 441 Q355 492 335 536 Q312 563 296 531 Z",
        "M252 585 L274 574 Q358 624 338 670 Q314 695 298 664 Z",
        bowl(527, 83, 886, 348, 66),
        "M562 184 L844 180 L843 232 L562 237 Z",
        "M642 403 Q636 388 659 391 Q764 408 739 440 Q718 463 703 449 Z",
        "M502 477 Q509 459 523 479 Q553 541 507 600 Q489 617 459 590 Q448 576 466 552 Z",
        "M513 488 L887 482 Q912 477 949 524 Q960 538 939 550 L873 609 Q850 619 856 596 L873 537 L514 543 Z",
        bar(467, 645, 955, 56),
        "M640 576 Q648 561 684 579 Q713 593 701 614 L604 756 Q801 798 949 889 Q971 913 933 945 Q914 962 890 943 Q741 842 534 786 Q511 778 525 754 Z",
        "M790 677 L865 673 Q796 899 560 952 Q534 956 552 937 Q731 856 790 677 Z",
    ]
)


EXTRA["品"] = "\n".join(
    [
        bowl(237, 93, 755, 418, 82, inset=22, foot=26, rail=61),
        bowl(55, 551, 439, 871, 74, inset=19, foot=40),
        bowl(532, 523, 945, 900, 78, inset=16, foot=29, rail=60),
    ]
)
EXTRA["天"] = "\n".join(
    [
        bar(162, 138, 829, 70),
        bar(70, 423, 925, 71),
        "M452 170 L543 169 C534 579 516 798 80 936 Q42 943 68 919 C415 758 455 536 452 170 Z",
        "M491 462 L554 450 Q680 753 941 848 Q969 859 943 875 L864 917 Q839 927 817 907 Q603 756 491 462 Z",
    ]
)
EXTRA["己"] = """
M136 113 L721 104 L754 91 Q764 87 775 96 L831 138 L815 167 L797 497 L734 519 L717 491 L730 169 L173 178 Q158 177 153 161 Z
M183 432 L767 423 L765 486 L185 496 Z
M140 417 Q137 405 153 409 L229 435 L225 760 Q225 811 289 815 C416 820 678 816 754 804 Q783 799 791 767 L827 629 Q839 607 845 632 L860 763 L889 808 Q903 834 878 851 Q828 886 687 888 L303 891 Q146 892 144 776 Z
"""
EXTRA["产"] = "\n".join(
    [
        "M401 63 Q395 41 421 46 Q612 93 556 163 Q526 192 505 166 Z",
        bar(99, 222, 905, 67),
        "M268 327 Q265 307 290 317 Q455 385 399 467 Q367 492 348 457 Z",
        "M637 316 Q650 294 707 326 Q735 343 718 366 Q650 435 584 475 L535 471 Z",
        bar(175, 513, 920, 70),
        "M145 510 Q143 488 165 496 L234 516 Q246 823 70 946 Q41 958 55 928 Q164 764 145 510 Z",
    ]
)
EXTRA["些"] = "\n".join(
    [
        "M246 69 Q245 49 269 54 Q330 65 326 85 L324 471 L247 483 Z",
        bar(278, 229, 467, 61),
        "M84 231 Q82 213 103 217 Q162 229 160 249 L161 513 L88 524 Z",
        "M35 511 L457 428 Q487 426 468 450 Q340 515 94 584 Q58 593 35 511 Z",
        "M794 133 Q806 118 851 160 Q878 189 857 203 Q748 276 574 309 L554 280 Q704 215 794 133 Z",
        "M516 57 Q516 45 529 49 L600 73 L596 429 Q596 469 642 472 Q758 476 817 466 Q844 463 852 434 L884 334 Q896 314 901 340 L914 439 L935 475 Q945 512 874 529 Q781 552 616 539 Q517 533 517 444 Z",
        bar(190, 654, 808, 66),
        bar(61, 848, 936, 72),
    ]
)
EXTRA["做"] = "\n".join(
    [
        "M179 59 Q187 43 217 55 Q273 77 258 103 Q163 347 44 478 Q18 492 29 466 Q124 262 179 59 Z",
        "M115 360 L186 250 L187 866 Q184 924 150 948 Q118 947 116 893 Z",
        bar(216, 294, 566, 62),
        "M346 81 Q344 62 368 66 Q426 78 421 101 L418 551 L347 555 Z",
        bowl(244, 535, 521, 829, 63),
        "M679 66 Q686 45 709 52 Q769 68 756 98 Q689 331 551 492 Q528 507 537 476 Q639 269 679 66 Z",
        bar(645, 266, 946, 65),
        "M797 299 L877 295 Q836 821 477 951 Q448 956 465 933 Q753 760 797 299 Z",
        "M603 463 L637 444 Q725 726 943 853 Q973 870 947 884 L879 916 Q854 926 838 905 Q658 722 603 463 Z",
    ]
)
EXTRA["每"] = "\n".join(
    [
        "M267 36 Q271 24 288 30 L356 66 Q235 268 74 358 Q52 367 67 345 Q198 202 267 36 Z",
        bar(245, 151, 881, 60),
        "M248 290 L324 311 L241 787 L176 801 L148 756 L173 720 Z",
        "M284 307 L741 301 L769 289 Q778 285 792 295 L846 335 L834 358 Q816 751 772 855 Q745 920 696 946 Q679 956 662 936 L547 852 Q531 836 561 841 L665 855 Q700 861 717 754 Q741 607 751 362 L286 367 Z",
        "M425 406 Q422 393 441 397 Q539 420 565 450 Q576 465 551 486 Q534 499 515 485 Z",
        bar(48, 527, 952, 67),
        "M393 633 Q390 619 409 622 Q506 644 538 672 Q549 686 524 709 Q506 721 488 713 Z",
        "M172 755 L830 746 L856 739 Q866 736 873 745 L903 783 Q912 800 893 803 L188 813 L160 779 Z",
    ]
)
EXTRA["爱"] = "\n".join(
    [
        "M799 45 Q821 35 860 80 Q883 105 853 112 Q575 161 160 174 Q126 169 151 155 Q536 110 799 45 Z",
        "M209 216 Q206 200 227 204 Q360 241 311 296 Q290 314 274 293 Z",
        "M432 202 Q431 183 455 192 Q577 236 528 288 Q501 308 489 283 Z",
        "M731 172 Q739 156 788 180 Q822 198 805 216 L658 309 L617 303 Z",
        "M100 338 Q107 318 124 337 Q160 405 99 482 Q75 500 47 473 Q28 451 53 429 Z",
        "M117 353 L862 341 Q897 336 940 397 Q950 412 930 425 L802 465 Q780 477 792 454 L827 397 L123 417 Z",
        bar(148, 509, 859, 60),
        "M345 449 L429 449 Q382 795 71 922 Q41 929 60 905 Q281 756 345 449 Z",
        "M347 639 L706 634 Q732 631 760 668 Q777 683 759 696 Q566 911 223 954 Q194 953 216 938 Q482 867 650 696 L327 700 Z",
        "M359 689 L405 682 Q621 832 931 868 Q961 876 934 895 L868 935 Q849 944 827 937 Q563 882 357 705 Z",
    ]
)
EXTRA["都"] = "\n".join(
    [
        bar(85, 198, 451, 58),
        "M239 67 Q237 48 261 54 Q317 64 314 87 L312 392 L242 395 Z",
        bar(39, 370, 575, 61),
        "M486 112 Q495 94 541 120 Q569 136 557 161 Q345 540 54 655 Q25 665 40 639 Q327 442 486 112 Z",
        bowl(165, 563, 512, 885, 71, inset=9, foot=32),
        "M193 699 L466 695 L464 749 L194 754 Z",
        "M599 107 Q598 95 613 99 L678 121 L674 852 Q674 904 644 947 Q633 959 625 944 L605 900 Z",
        "M637 131 L819 128 L847 113 Q858 108 871 119 L934 171 L909 191 L775 426 Q948 536 947 667 Q947 748 861 791 Q845 800 828 781 L717 700 Q702 685 730 688 L813 698 Q866 701 864 640 Q861 559 719 452 L716 430 L815 189 L639 192 Z",
    ]
)


def extend(drawings):
    duplicates = drawings.keys() & (ALL.keys() | EXTRA.keys() | {"。"})
    if duplicates:
        raise ValueError(f"Conflicting Kai drawings: {''.join(sorted(duplicates))}")
    EXTRA.update(drawings)


extend(TITLES)
extend(SECTIONS)
extend(MARKS)
extend(COMMON)
extend(READING)
extend(DETAILS)
extend(LABELS)
extend(REFERENCE)


def settle(glyph):
    """Ease long, shallow strokes toward B. Preserve corners, sweeps and hooks."""
    coords = glyph.coordinates
    start = 0
    for end in glyph.endPtsOfContours:
        ring = list(range(start, end + 1))
        start = end + 1
        on = [j for j, i in enumerate(ring) if glyph.flags[i] & 1]
        for a, b in zip(on, on[1:] + on[:1]):
            ids = ring[a : b + 1] if a < b else ring[a:] + ring[: b + 1]
            x, y = coords[ids[0]]
            u, v = coords[ids[-1]]
            vertical = abs(v - y) > abs(u - x)
            if vertical:
                x, y, u, v = y, x, v, u
            if abs(u - x) < 180 or abs(v - y) > abs(u - x) * 0.085:
                continue
            slope = (v - y) / (u - x)
            target = 0 if vertical else 0.014
            changes = []
            for i in ids:
                p, q = coords[i][::-1] if vertical else coords[i]
                bow = q - y - slope * (p - x)
                if abs(bow) > 16 or not min(x, u) <= p <= max(x, u):
                    break
                delta = (target - slope) * (p - (u + x) / 2) * 0.58 - bow * 0.85
                r = q + round(max(-6, min(6, delta)))
                changes.append((i, (r, p) if vertical else (p, r)))
            else:
                for i, point in changes:
                    coords[i] = point


def fit_han_pairs(font):
    """Kern adjacent Han only. Keep the base grid, punctuation and line edges."""
    left, right = defaultdict(list), defaultdict(list)
    for cp, name in font.getBestCmap().items():
        if 0x3400 <= cp <= 0x9FFF:
            glyph = font["glyf"][name]
            advance = font["hmtx"][name][0]
            # Round down so even the widest member can use its class adjustment.
            # Mixed proofs can contain overhangs. Leave those sides unkerned.
            if glyph.xMin >= 0:
                left[glyph.xMin // 10 * 10].append(name)
            if glyph.xMax <= advance:
                right[(advance - glyph.xMax) // 10 * 10].append(name)

    rules = []
    for r in sorted(right):
        for l in sorted(left):
            gap = r + l
            # In the 1000-unit study leave 50 units clear when tightening.
            trim = min(75, round(gap * 0.38), gap - 50)
            if trim > 0:
                rules.append(f"pos @R{r} @L{l} -{trim};")
    if not rules:
        return
    classes = [
        f"@{side}{key} = [{' '.join(names)}];"
        for side, groups in (("L", left), ("R", right))
        for key, names in sorted(groups.items())
    ]
    addOpenTypeFeaturesFromString(
        font,
        "\n".join(
            [
                "languagesystem DFLT dflt;",
                "languagesystem hani dflt;",
                *classes,
                "feature kern {",
                *rules,
                "} kern;",
            ]
        ),
    )


def build(text=None, out=OUT):
    originals = ALL | EXTRA
    available = originals.keys() | {"。"}
    chars = sorted(available if text is None else set(CJK.findall(text)))
    if not chars:
        raise ValueError("No CJK text")
    # Keep the independently drawn set buildable on a clean checkout.
    fonts = []
    if not available.issuperset(chars):
        fonts = [
            TTFont(ROOT / path)
            for path in ("dist/Luo-Regular.ttf", "source/LXGWWenKaiScreen-Regular.ttf")
        ]
    sources = [
        (f.getBestCmap(), f.getGlyphSet(), 1000 / f["head"].unitsPerEm) for f in fonts
    ]
    drawings = {}
    counts = [0, 0]
    for c in chars:
        if c == "。":
            drawings[c] = period()
        elif c in originals:
            drawings[c] = draw(originals[c])
        else:
            for index, (cmap, glyphs, scale) in enumerate(sources):
                if ord(c) not in cmap:
                    continue
                pen = TTGlyphPen(None)
                glyphs[cmap[ord(c)]].draw(TransformPen(pen, (scale, 0, 0, scale, 0, 0)))
                glyph = pen.glyph()
                if glyph.numberOfContours <= 0:
                    raise ValueError(f"Empty glyph {c!r}")
                if "㐀" <= c <= "鿿":
                    settle(glyph)
                drawings[c] = glyph
                counts[index] += 1
                break
            else:
                raise ValueError(f"Missing glyph {c!r}")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "home.ttf"
    write_study("Luo Home B", path, drawings)
    proof = TTFont(path)
    fit_han_pairs(proof)
    # Use the project's OFL embedding settings for the study as well as the
    # distribution font. Keep this study's own identity even in mixed proofs.
    proof["OS/2"].fsType = 0
    proof["OS/2"].achVendID = "LUO "
    revision = f"{proof['head'].fontRevision:.3f}"
    proof["name"].setName(
        f"{revision};LUO;{proof['name'].getDebugName(6)}", 3, 3, 1, 1033
    )
    proof["name"].setName(f"Version {revision}; homepage study", 5, 3, 1, 1033)
    names = {
        0: "Copyright (c) 2026, the Luo project authors.",
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        14: "https://scripts.sil.org/OFL",
    }
    for key, value in names.items():
        if fonts:
            value = fonts[0]["name"].getDebugName(key) or value
        proof["name"].setName(value, key, 3, 1, 1033)
    proof.save(path)
    proof.flavor = "woff2"
    proof.save(path.with_suffix(".woff2"))
    print(
        f"{len(chars)} glyphs: {len(chars) - sum(counts)} drawn, {counts[0]} Luo, {counts[1]} WenKai"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "pages",
        type=Path,
        nargs="*",
        help="Text files for a mixed proof. Omit for independent drawings only.",
    )
    pages = parser.parse_args().pages
    build("".join(p.read_text(encoding="utf8") for p in pages) if pages else None)
