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
