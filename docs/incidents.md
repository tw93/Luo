# Font regressions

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
