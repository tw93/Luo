# Font regressions

## 2026-12-31 · Home 1.007 rhythm, optical uniformity, punctuation and humanist Latin

Aggressive Han-to-Han kerning (`-109u` to `0u`) broke vertical column order and
introduced erratic spacing gaps across Chinese paragraphs. Mixed drawing batches
also left wide stroke-weight variance (`41–80u`) and optical-centre jitter, while
`；：！？` stayed at `1000u` with wide trailing holes and `“”·` lacked Chinese
punctuation compression or midline alignment. On the Latin side, STIX Two Text
had sharp academic contrast and hacked proportional JetBrains Mono carried
monospace boxiness and dotted zeros into prose.

Luo Home 1.007 removes all Han-to-Han kerning to restore strict 1em CJK rhythm,
applies bounded analytical stroke-weight and optical-centre calibration in
`scripts/build_kai_home.py`, tightens `；：！` to `750u` and `？` to `820u` with
`『』` and `U+3000`, restricts CJK GPOS `kern` to consecutive punctuation and
quote pairs, centres `·` on `y=376`, and replaces the site Latin pairings with
native SIL OFL 1.1 `Newsreader` (`Text`, `opsz=14, wght=410, rise=52`) and
`Source Sans 3` (`Sans`, `wght=400, rise=54`) grounded onto the Han optical
midline while keeping unmodified `JetBrains Mono` for code.
`scripts/test_kai_home.py`, `scripts/test_kai_pair.py` and
`scripts/test_kai_site.py` enforce 1em Han advances, optical uniformity bands,
punctuation compression, grounded Latin alignment, all 48 Pinyin tone vowels
and clean open zeros.

## 2026-12-31 · Home components and mixed text

Straight edges did not keep the crossing in 鼹 centred under 安. The same
problem showed up above 口 in 各. The short bar under 冖 in 殼 disappeared,
and the feet in 其 were too light. Check the compiled Home outlines before
merging Latin. `scripts/test_kai_home.py` samples the white space on both
sides of each crossing, the exposed bar and both feet. It checks shared
components under ink spread as well. In 务 the gap between 夂 and 力 stays
open at normal weight but can close under 12 units of square spread per side.

Checking Latin and Han separately missed a loss of kerning when a shaper
chose one script for the whole run in the Literata build. Check both
directions with `Tw93自己AV` and `自己AV`. A decomposed vowel could also
look correct in one renderer while CoreText selected Helvetica for ǐ in
Home Text. `scripts/test_kai_pair.py` and `scripts/test_kai_site.py` check
the script lookups, direct mappings for all 48 toned vowels and the gaps
in stacked accents. The site test also samples the three stems of m,
distinguishes O from 0 and checks the actual line widths used on small screens.

Correct advances still let the serifs touch in very, Spotify and Playwright.
Both tests measure the facing ink edges on shared rows at 1000 ppem, including
accented forms and Literata's overhanging Q. This catches accidental joins
without separating intentional ligatures or widening every word.

## 2026-12-31 · Home dots and small print

The four dots in 点 looked repetitive in a headline. Several independent
drawings used the same falling stroke for all four marks, even for the one
that should taper to the left. Narrow components also hid small collisions
in 输 and 费, and the white channels in 醒, 酷, 境, 實 and 蝣 could close
under simulated ink spread.

Catch these before the Latin merge. The Home drawings now share
`kai_parts.fire_dots` with separate room for the hook in 焉 and 鳥.
`scripts/test_kai_home.py` checks each dot's taper, direction and isolation
in all 17 drawings, counts joined strokes and checks vulnerable openings
with 12 units of simulated spread on each edge. A surviving counter alone
does not rule out a new join. After spreading, the last dot in 默 must
clear 犬, the dots in 随 and 窕 must remain separate, and the space under
the bamboo in 篓 must still reach the outside. Inspect running text and
print the two reading samples at actual size to judge the result on paper.

Sampling visible copy missed eight Han characters in alternative text and
accessibility labels. The Home test includes those words. At 320 px the
Faberon profile also split 万 from the numbers. Check the statistics as a
group when applying the packaged stylesheet, including the widths just
above and below the wrap.

## 2026-12-31 · Home proof

The homepage lettering looked tilted in running text. The pen raised even
ordinary crossbars, and some of the earlier drawings kept separate slopes.
Bounding boxes alone also made the facing stems in 删除 look crowded while
leaving a large gap in 自己.

The first place to catch both problems is the independent Home build, before
merging Latin or adding website styles. `scripts/test_kai_home.py` checks
straight edges in the compiled outlines, counter and join counts, the minimum
clearance of every kerned class pair and default shaping against the 1em grid.
The bilingual tests repeat the shaping checks after merging.

At 12 px the two stems in 刷区 could touch. Testing just a pair at the start
of a line missed a second case in 可印刷区. Fractional advances in 可印 shifted
the rounded origins by a pixel relative to each other. The same build test
now checks clearance for exposed stems, including curved hook entries, and
the snapped positions in running text at 12, 13 and 14 px.

Checking the homepage copy alone missed 喜鹊的 at 12 px and 我叫刘宁 at
13 px. The former has a short hook and the latter has only one long stem
at the boundary. The Home test now covers both in running text, checks
the short edges in 吊区 and 留明, and keeps the grid when both bearings
are below 0.07em and either edge has a stem.
