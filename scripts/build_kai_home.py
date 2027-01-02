"""Build the independent B study, or a proof covering supplied homepage extracts."""

import argparse
import math
import re
from pathlib import Path

from build_kai_copy import period
from build_kai_five import draw
from build_kai_studies import OUT, write_study
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from kai_anchors import ANCHORS
from kai_common import COMMON
from kai_details import DETAILS
from kai_labels import LABELS
from kai_marks import MARKS
from kai_reading import READING
from kai_reference import REFERENCE
from kai_sections import SECTIONS
from kai_strokes import bar, bowl, dot, ink, rail, v
from kai_titles import TITLES

ROOT = Path(__file__).resolve().parents[1]
REVISION = 1.007
CJK = re.compile(r"[㐀-鿿　-〿！-～]")

# Keep the earlier phrase studies intact. These six drawings have a different
# entry or terminal when used in the homepage lettering.
ALL = ANCHORS | {
    "自": ink(
        "M427 38 L442 32 L528 68 L528 85 L392 224 L335 228 Q401 121 427 38 Z",
        bowl(158, 204, 844, 889, 84, inset=14, foot=43, rail=65, inside=(417, 617)),
    ),
    "的": ink(
        "M223 50 L232 39 L290 83 L294 93 Q258 191 157 261 L150 252 Q177 145 223 50 Z",
        bowl(74, 227, 426, 841, 80, inset=13, foot=54, rail=65, inside=(495,)),
        "M571 54 L580 43 L648 79 L652 89 Q627 273 483 421 L476 412 Q534 237 571 54 Z",
        "M560 227 L798 227 L861 202 L881 208 L933 254 L921 288 Q910 729 854 837 Q831 901 759 946 L741 939 L608 840 L612 829 L747 847 Q809 838 822 650 L839 287 L543 287 Z",
        "M533 411 C624 454 702 552 697 593 L683 620 L655 632 L632 615 L528 425 Z",
    ),
    "用": ink(
        "M172 87 L194 86 L255 116 C243 515 306 760 65 940 L53 927 C187 726 175 511 172 87 Z",
        "M211 102 L747 102 L802 77 L819 78 L885 134 L874 166 L874 811 Q873 901 804 947 L786 942 L664 850 L670 838 L763 848 Q795 849 793 817 L793 163 L213 163 Z",
        rail(22.2, 34.2, 81.2, 6),
        rail(21.6, 56.8, 81.2, 6.3),
        "M474 143 L554 136 L554 792 Q552 853 516 922 L497 907 L474 840 Z",
    ),
    "你": ink(
        "M268 57 Q274 36 300 48 Q370 78 350 107 C283 275 157 460 49 532 Q17 546 37 518 Q195 297 268 57 Z",
        "M176 360 L252 276 L252 857 Q254 913 218 945 Q193 961 174 888 L174 360 Z",
        "M483 52 Q491 32 520 44 Q589 67 568 102 C502 248 414 377 323 433 Q290 450 310 419 Q433 241 483 52 Z",
        "M477 224 L852 224 Q881 216 931 278 Q944 295 927 309 L800 426 Q773 437 785 406 L829 294 L449 294 Z",
        "M580 336 Q577 317 605 321 Q672 331 666 360 L666 829 Q674 909 614 946 Q600 955 584 936 Q549 894 451 858 Q429 836 460 838 L566 845 Q585 845 580 819 Z",
        "M424 471 Q435 450 490 489 Q511 504 500 532 Q417 698 301 768 Q270 779 288 752 Q378 634 424 471 Z",
        dot(74.6, 46.7, 91.1, 75, 7.7),
    ),
    "轻": ink(
        "M229 57 Q235 37 261 48 Q319 69 308 93 L136 501 L85 496 Z",
        "M53 202 L412 202 Q439 199 457 244 Q464 268 442 268 L91 268 Q57 269 53 202 Z",
        "M80 442 L358 442 Q385 440 401 486 Q407 507 389 510 L115 510 Q77 509 80 442 Z",
        "M252 332 Q249 316 274 319 Q331 327 328 352 L328 850 Q332 924 296 947 Q274 958 252 900 Z",
        "M44 683 Q255 651 447 586 Q478 587 456 610 Q339 678 102 759 Q69 771 44 683 Z",
        "M477 121 L811 121 Q842 116 877 149 Q891 167 869 182 Q684 408 441 506 Q405 514 428 489 Q649 350 767 190 L514 190 Q485 190 477 121 Z",
        "M670 311 L706 280 C800 308 984 418 931 481 Q905 513 877 481 Q776 378 670 311 Z",
        bar(496, 556, 847, 63),
        "M663 597 L742 581 L742 854 L663 858 Z",
        bar(384, 832, 953, 67),
    ),
    "记": ink(
        dot(11.7, 6.1, 26.9, 19.8, 8.2),
        "M43 344 L215 344 Q236 328 276 370 L276 711 L358 639 Q386 623 369 656 Q309 766 242 847 Q220 874 183 825 Q173 811 188 774 L188 414 L78 414 Q46 415 43 344 Z",
        "M421 134 L753 134 L802 109 L816 121 L868 160 L860 200 L860 510 L843 536 L798 544 L784 505 L784 204 L458 204 L433 185 Z",
        "M457 438 L816 438 L809 506 L465 506 Z",
        "M412 438 L430 435 L492 459 L492 772 Q493 806 522 822 L578 832 Q730 841 812 820 L840 787 L870 664 L886 670 L921 794 L938 837 L928 863 Q883 906 738 909 L559 905 L486 889 L429 842 L412 793 Z",
    ),
}

EXTRA = {
    "言": ink(
        dot(41.6, 4.6, 55.7, 15.7, 8.8),
        bar(65, 228, 929, 67),
        bar(214, 372, 793, 62),
        bar(212, 513, 793, 62),
        bowl(182, 652, 824, 909, 82, inset=14, foot=39, rail=63),
    ),
    "做": ink(
        "M179 62 L188 51 L250 89 L254 99 Q207 308 46 477 L39 468 Q120 270 179 62 Z",
        "M114 353 L188 250 L188 847 Q186 914 154 948 L137 939 L114 881 Z",
        bar(229, 293, 553, 64),
        v(38.3, 6.6, 55.4, 7.8, -0.2, "flat"),
        bowl(245, 534, 520, 827, 64, inset=11, foot=32, rail=56),
        "M678 61 L687 50 L751 88 L755 98 Q718 316 552 490 L545 481 Q629 279 678 61 Z",
        bar(648, 269, 946, 67),
        "M792 301 L879 295 Q818 814 479 947 L467 935 Q736 743 792 301 Z",
        "M620 475 L657 462 Q729 730 954 863 L950 875 L852 918 L838 910 Q660 714 620 475 Z",
    ),
    "些": ink(
        v(28.6, 5.7, 47.9, 7.9, -0.1, "flat"),
        bar(277, 228, 466, 61),
        v(12.4, 21.8, 52.3, 7.5, 0, "flat"),
        "M36 513 L464 424 L469 442 Q307 537 86 586 L58 563 Z",
        "M799 138 L815 134 L869 182 L855 204 Q725 285 572 308 L561 285 Q711 217 799 138 Z",
        "M518 48 L533 47 L598 74 L598 417 Q597 461 638 466 Q726 471 797 462 L833 450 L849 427 L885 330 L897 328 L911 433 L936 475 L921 504 Q893 534 742 538 L606 535 L555 517 L527 490 L518 447 Z",
        bar(189, 654, 808, 65),
        bar(63, 842, 935, 73),
    ),
    "己": ink(
        "M136 103 L183 110 L680 110 L745 91 L767 97 L824 140 L805 172 L805 480 L790 505 L747 518 L726 479 L726 176 L181 176 L159 161 Z",
        rail(18.2, 43.1, 76.7, 6.3),
        "M140 406 L160 407 L225 433 L225 755 Q225 807 278 807 L729 807 L775 791 L795 747 L822 617 L834 612 L849 750 L892 813 Q891 888 729 888 L337 888 Q227 888 181 852 L147 802 L143 757 L143 436 Z",
    ),
    "每": ink(
        "M269 39 L284 31 L357 67 Q235 273 75 355 L66 345 Q206 181 269 39 Z",
        bar(244, 149, 880, 61),
        "M239 292 L318 312 L246 756 L198 808 L157 765 L177 725 Z",
        "M282 302 L693 302 L751 282 L769 288 L824 334 L806 365 L806 700 Q803 884 697 942 L675 946 L541 849 L546 839 L659 853 Q717 859 727 742 L727 365 L282 365 Z",
        dot(42.1, 39.8, 56, 47.6, 7.5),
        bar(50, 529, 951, 66),
        dot(39.2, 62.4, 53.4, 70.3, 7.5),
        "M169 750 L809 750 L850 733 L872 744 L904 793 L898 810 L193 810 L157 765 Z",
    ),
    "天": ink(
        bar(170, 133, 828, 71),
        bar(74, 420, 928, 73),
        "M451 159 L545 152 C536 591 486 812 71 939 L59 925 C388 746 459 577 451 159 Z",
        "M495 464 L546 447 Q667 727 947 846 L951 857 L871 916 L843 924 L804 900 Q607 734 495 464 Z",
    ),
    "都": ink(
        bar(85, 199, 450, 59),
        v(27.7, 5.8, 39.4, 7.7, -0.1, "flat"),
        bar(39, 370, 573, 61),
        "M494 103 L503 92 L551 152 L555 162 Q378 474 50 654 L43 645 Q309 411 494 103 Z",
        bowl(165, 565, 512, 886, 71, inset=9, foot=34, rail=56, inside=(699,)),
        v(63.7, 9.9, 94.6, 7.7, -0.1),
        "M632 128 L805 128 L850 104 L869 113 L933 172 L899 212 L779 428 Q946 538 945 666 L932 725 L894 765 L847 790 L819 779 L719 687 L758 691 L825 692 Q868 683 859 630 Q847 551 708 453 L705 437 L815 192 L640 192 Z",
    ),
    "爱": ink(
        "M752 40 Q774 27 802 49 L832 80 Q838 97 813 101 Q546 149 170 161 Q143 157 151 144 Q487 104 752 40 Z",
        "M207 213 Q203 195 222 199 Q309 229 316 264 Q315 291 285 302 Q270 305 258 292 Z",
        "M431 203 Q428 183 451 188 C496 211 535 239 517 272 Q503 291 478 293 L462 284 Z",
        "M705 166 Q714 152 751 169 Q795 185 783 208 Q719 269 623 302 Q601 308 609 289 Q666 226 705 166 Z",
        "M107 334 Q112 317 124 329 Q155 395 104 465 Q91 484 77 477 L49 452 L48 435 Q80 391 105 334 Z",
        "M111 345 L820 345 L853 329 L871 332 L937 385 Q948 402 929 411 L818 456 Q795 460 804 443 L834 401 L119 401 Z",
        bar(160, 506, 813, 57),
        "M348 454 Q350 432 369 438 Q440 449 433 473 Q336 805 80 909 Q58 913 64 898 Q274 737 348 454 Z",
        "M321 626 L630 626 L664 614 Q680 609 704 621 L743 655 Q750 667 725 691 C624 817 405 922 191 950 Q162 946 184 930 Q492 834 644 682 L312 682 Z",
        "M329 666 L379 650 C527 765 723 818 924 854 Q946 859 933 872 L861 920 Q843 930 819 923 C628 872 451 776 329 678 Z",
    ),
    "产": ink(
        "M438 57 Q437 39 456 43 Q564 87 555 148 Q543 170 507 173 Q486 174 480 151 Z",
        bar(147, 217, 861, 65),
        "M270 338 Q264 315 284 317 Q383 360 399 419 L397 439 Q379 467 347 469 L331 457 Z",
        "M648 324 Q655 308 674 314 Q748 340 723 367 Q656 435 562 476 Q540 482 550 461 Q612 392 648 324 Z",
        bar(175, 517, 929, 69),
        "M171 518 Q170 491 192 496 L253 520 C255 727 207 855 70 948 Q40 957 55 929 C149 806 171 694 171 518 Z",
    ),
    "品": ink(
        bowl(245, 99, 749, 414, 84, inset=21, foot=32, rail=62),
        bowl(57, 540, 435, 889, 75, inset=19, foot=36, rail=58),
        bowl(530, 540, 945, 889, 79, inset=18, foot=36, rail=60),
    ),
}


EXTRA["書"] = "\n".join(
    [
        bar(167, 102, 800, 52),
        bar(61, 207, 937, 55),
        bar(166, 311, 802, 52),
        "M747 101 Q787 81 823 123 L823 343 Q816 378 771 369 L747 350 Z",
        bar(143, 422, 855, 54),
        bar(59, 532, 939, 57),
        "M456 36 Q456 19 484 24 Q546 34 538 62 L538 555 L456 559 Z",
        bowl(179, 650, 818, 928, 77),
        "M225 760 L770 760 L769 812 L227 812 Z",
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
        "M451 284 L772 284 Q803 279 833 314 L833 495 L758 497 L758 342 L484 342 Q458 342 451 284 Z",
        bar(385, 474, 955, 63),
        bowl(454, 646, 890, 904, 73),
    ]
)
EXTRA["宿"] = "\n".join(
    [
        "M416 43 Q411 26 437 31 Q582 60 545 120 Q515 147 493 128 Z",
        "M124 151 Q132 129 151 151 Q186 234 120 324 Q95 351 58 318 Q36 292 65 266 Q109 221 124 151 Z",
        "M144 171 L847 171 Q883 163 936 228 Q947 245 922 261 L801 317 Q778 329 785 302 L824 236 L144 236 Z",
        "M275 288 Q284 271 307 280 Q369 311 354 339 Q242 532 65 648 Q31 659 51 631 Q196 478 275 288 Z",
        "M184 510 L262 439 L262 859 Q260 927 225 953 Q194 958 184 900 Z",
        bar(387, 358, 940, 61),
        "M544 400 L643 393 Q612 468 543 547 L483 545 Z",
        bowl(367, 535, 880, 913, 76),
        "M412 692 L838 692 L838 752 L413 752 Z",
    ]
)
EXTRA["紙"] = "\n".join(
    [
        "M219 51 Q228 32 250 42 Q316 73 297 105 L133 321 L280 313 L244 364 L104 397 Q71 406 48 328 Q131 238 219 51 Z",
        "M332 199 Q344 182 390 212 Q425 235 406 259 Q300 412 158 551 L355 519 L375 557 L114 635 Q76 646 51 562 Q211 411 332 199 Z",
        "M321 456 Q317 435 342 448 Q464 545 413 600 Q377 632 366 592 Z",
        "M204 573 L276 556 L276 861 Q273 932 240 948 Q215 949 204 893 Z",
        "M95 673 Q103 658 148 682 Q173 695 161 720 Q114 815 47 875 Q19 889 32 858 Z",
        "M314 666 Q310 647 333 660 Q467 747 416 806 Q384 839 371 806 Z",
        "M833 66 Q851 53 891 108 Q907 130 876 143 Q741 190 514 212 L493 175 Q696 131 833 66 Z",
        "M459 159 Q456 140 481 149 L536 174 L536 805 L650 746 Q678 732 666 760 L508 921 Q480 946 443 869 Q459 845 459 808 Z",
        bar(484, 427, 930, 66),
        "M643 175 L723 154 C721 547 761 747 869 818 Q885 831 891 806 L923 671 Q935 644 945 676 L947 871 Q954 972 862 931 C682 850 646 542 643 175 Z",
    ]
)


# The Pake title uses 殼, including the short bar under 冖.
EXTRA["殼"] = ink(
    bar(46, 128, 471, 62),
    v(25.2, 4.6, 28.1, 7.75, 0, "flat"),
    bar(80, 238, 426, 54),
    "M81 332 L97 333 Q125 407 83 482 L63 494 L31 470 L30 449 Q68 400 81 332 Z",
    "M95 353 L364 353 L398 338 L413 344 L446 385 L441 405 L386 478 L368 472 L382 412 L95 412 Z",
    bar(130, 480, 351, 56),
    "M138 584 L151 580 L211 596 Q222 849 58 947 Q36 955 46 935 Q152 811 138 584 Z",
    "M170 596 L282 596 L315 580 L331 584 L370 620 L366 650 L366 803 L461 741 L469 756 L344 895 L328 896 L284 853 L295 810 L295 655 L170 655 Z",
    "M564 89 L580 81 L640 103 Q641 318 499 402 Q480 408 484 390 Q573 284 564 89 Z",
    "M595 105 L731 105 L771 86 L786 92 L829 131 L821 166 L821 283 Q821 308 848 308 L908 308 L929 299 L960 337 L957 358 Q921 372 828 370 Q745 370 745 306 L745 169 L595 169 Z",
    "M490 450 L766 450 L806 434 L821 439 L877 483 L865 504 Q730 835 398 956 Q370 961 391 938 Q669 770 774 517 L522 517 Q494 517 490 450 Z",
    "M518 565 L531 556 L557 560 Q716 782 961 874 L963 889 L893 936 L869 932 Q640 813 518 565 Z",
)
EXTRA["鼹"] = "\n".join(
    [
        "M184 53 Q198 41 232 84 Q246 99 223 110 L122 141 L122 360 L58 366 L58 114 Q57 101 72 105 L95 112 Z",
        "M83 205 L187 205 L220 235 Q226 252 211 252 L91 252 Z",
        bar(269, 111, 447, 51),
        "M380 112 L414 107 Q444 124 441 147 L441 358 L380 361 Z",
        "M265 202 L402 202 L401 251 L283 251 Z",
        bar(76, 307, 436, 53),
        "M68 414 Q67 399 85 404 Q137 413 134 437 L134 811 L163 792 Q189 779 174 805 L98 914 Q85 937 44 862 Q69 841 68 814 Z",
        "M216 413 Q214 399 233 403 Q280 410 277 437 L277 777 L336 737 Q366 720 348 749 L246 877 Q230 899 197 833 Q216 811 216 786 Z",
        "M370 412 Q369 397 393 402 Q433 410 430 431 Q427 739 474 819 L488 746 Q498 724 501 751 L497 881 Q495 944 459 919 Q376 849 370 412 Z",
        "M112 469 L131 452 Q198 500 179 548 Q161 573 147 541 Z",
        "M112 605 L131 590 Q198 637 179 684 Q161 709 147 678 Z",
        "M252 453 L274 441 Q355 492 335 536 Q312 563 296 531 Z",
        "M252 585 L274 574 Q358 624 338 670 Q314 695 298 664 Z",
        bowl(527, 83, 886, 348, 66),
        "M562 187 L844 187 L843 239 L562 239 Z",
        "M655 400 L667 390 Q731 403 743 421 L744 439 L722 459 L703 456 Z",
        "M505 477 L520 473 Q555 540 511 598 L491 606 L466 581 L469 560 Q499 524 505 477 Z",
        "M512 489 L860 489 L892 475 L908 479 L954 525 L950 541 L871 607 L856 602 L876 544 L518 544 Z",
        bar(467, 648, 952, 58),
        "M633 577 L648 572 L690 593 L692 608 L592 772 Q806 817 928 908 L928 923 L902 951 L886 951 Q740 843 547 812 L536 784 Z",
        "M753 680 L828 680 Q756 893 532 952 Q514 958 520 941 Q699 848 753 680 Z",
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


# Protect four-dot drawings and tight print-spread counters from outward bolstering.
BOLSTER_SKIP = frozenset(
    "点然照热烈熟焦黑杰熬熹嘿樵焉鳥墨默"
    "务熟醒酷境實蝣做紙篓齡退输熹書潮静體剑智疑幽费资贡贯贵质赞货贺贫"
)


def _flatten_contour(coords, flags, start, end, steps=6):
    pts = list(range(start, end + 1))
    n = len(pts)
    if n < 2:
        return []
    expanded = []
    for k in range(n):
        i, j = pts[k], pts[(k + 1) % n]
        p0, p1 = coords[i], coords[j]
        on0, on1 = bool(flags[i] & 1), bool(flags[j] & 1)
        expanded.append((p0, on0))
        if not on0 and not on1:
            expanded.append((((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0), True))
    first_on = next((idx for idx, (_, on) in enumerate(expanded) if on), None)
    if first_on is None:
        return [p for p, _ in expanded]
    expanded = expanded[first_on:] + expanded[:first_on]
    poly = []
    m, idx = len(expanded), 0
    while idx < m:
        p0, _ = expanded[idx]
        p1, on1 = expanded[(idx + 1) % m]
        if on1:
            poly.append(p0)
            idx += 1
        else:
            p2, _ = expanded[(idx + 2) % m]
            for s in range(steps):
                t = s / steps
                mt = 1.0 - t
                poly.append(
                    (
                        mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
                        mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1],
                    )
                )
            idx += 2
    return poly


def glyph_moments(glyph):
    """Exact polygon ink area, average stroke thickness proxy, and ink centroid."""
    coords, flags = glyph.coordinates, glyph.flags
    total_area = total_perim = cx_num = cy_num = 0.0
    start = 0
    for end in glyph.endPtsOfContours:
        poly = _flatten_contour(coords, flags, start, end)
        start = end + 1
        if len(poly) < 3:
            continue
        a2 = cx_c = cy_c = perim = 0.0
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            cross = x0 * y1 - x1 * y0
            a2 += cross
            cx_c += (x0 + x1) * cross
            cy_c += (y0 + y1) * cross
            perim += math.hypot(x1 - x0, y1 - y0)
        area = abs(a2) / 2.0
        if area > 1.0:
            total_area += area
            total_perim += perim
            cx_num += area * (cx_c / (3.0 * a2))
            cy_num += area * (cy_c / (3.0 * a2))
    if total_area <= 1.0:
        return 0.0, 0.0, 500.0, 376.0
    return (
        total_area / 1e6,
        2.0 * total_area / max(1.0, total_perim),
        cx_num / total_area,
        cy_num / total_area,
    )


def _offset_contours(glyph, delta):
    """Gently slim (-delta) or bolster (+delta) closed clockwise contours."""
    if abs(delta) < 0.25:
        return
    coords = glyph.coordinates
    new_coords = list(coords)
    start = 0
    for end in glyph.endPtsOfContours:
        n = end - start + 1
        if n < 3:
            start = end + 1
            continue
        a2 = sum(
            coords[start + k][0] * coords[start + (k + 1) % n][1]
            - coords[start + (k + 1) % n][0] * coords[start + k][1]
            for k in range(n)
        )
        if abs(a2) < 50:
            start = end + 1
            continue
        sign = 1.0 if a2 < 0 else -1.0
        for k in range(n):
            idx = start + k
            pp, pc, pn = (
                coords[start + (k - 1) % n],
                coords[idx],
                coords[start + (k + 1) % n],
            )
            dx1, dy1 = pc[0] - pp[0], pc[1] - pp[1]
            dx2, dy2 = pn[0] - pc[0], pn[1] - pc[1]
            l1, l2 = math.hypot(dx1, dy1), math.hypot(dx2, dy2)
            if l1 < 1e-3 or l2 < 1e-3:
                continue
            t1x, t1y, t2x, t2y = dx1 / l1, dy1 / l1, dx2 / l2, dy2 / l2
            # Preserve acute brush tips where adjacent edges fold back sharply.
            if t1x * t2x + t1y * t2y < -0.5:
                continue
            n1x, n1y, n2x, n2y = -t1y * sign, t1x * sign, -t2y * sign, t2x * sign
            nx, ny = n1x + n2x, n1y + n2y
            nl = math.hypot(nx, ny)
            if nl < 1e-3:
                continue
            nx, ny = nx / nl, ny / nl
            scale = min(1.25, 1.0 / max(0.8, nx * n1x + ny * n1y))
            new_coords[idx] = (
                round(pc[0] + nx * delta * scale),
                round(pc[1] + ny * delta * scale),
            )
        # Preserve dead-straight axis-aligned edges against 1-unit rounding drift.
        for k in range(n):
            i, j = start + k, start + (k + 1) % n
            if not (glyph.flags[i] & glyph.flags[j] & 1):
                continue
            x0, y0 = coords[i]
            x1, y1 = coords[j]
            if y0 == y1 and abs(x1 - x0) >= 120:
                avg_y = round((new_coords[i][1] + new_coords[j][1]) / 2.0)
                new_coords[i] = (new_coords[i][0], avg_y)
                new_coords[j] = (new_coords[j][0], avg_y)
            elif x0 == x1 and abs(y1 - y0) >= 120:
                avg_x = round((new_coords[i][0] + new_coords[j][0]) / 2.0)
                new_coords[i] = (avg_x, new_coords[i][1])
                new_coords[j] = (avg_x, new_coords[j][1])
        start = end + 1
    for i, point in enumerate(new_coords):
        coords[i] = point


def calibrate_han_glyph(ch, glyph):
    """Unify face width, stroke weight band, and optical centre for 1em reading."""
    glyph.recalcBounds(None)
    raw_w = glyph.xMax - glyph.xMin
    # Keep wide/normal faces crisp at 0.97 while avoiding double-pinching narrow
    # vertical boxes (目, 日, 白, 自, 月) inside the uniform 1em grid.
    narrow_t = max(0.0, min(1.0, (840.0 - raw_w) / 140.0))
    x_scale = 0.97 + 0.03 * narrow_t
    for i, (x, y) in enumerate(glyph.coordinates):
        glyph.coordinates[i] = round(500 + (x - 500) * x_scale), y
    glyph.recalcBounds(None)

    ink_area, stroke_est, _, _ = glyph_moments(glyph)
    if stroke_est > 66.5:
        _offset_contours(glyph, -min(4.8, (stroke_est - 65.0) * 0.36))
    elif stroke_est < 56.0 and ink_area < 0.235 and ch not in BOLSTER_SKIP:
        _offset_contours(glyph, min(2.0, (56.5 - stroke_est) * 0.28))

    glyph.recalcBounds(None)
    _, _, ink_cx, ink_cy = glyph_moments(glyph)
    bbox_cx = (glyph.xMin + glyph.xMax) / 2.0
    bbox_cy = (glyph.yMin + glyph.yMax) / 2.0
    opt_cx = 0.58 * bbox_cx + 0.42 * ink_cx
    opt_cy = 0.62 * bbox_cy + 0.38 * ink_cy
    dx = max(-42, min(42, round((500.0 - opt_cx) * 0.72)))
    dy = max(-34, min(34, round((376.0 - opt_cy) * 0.72)))
    if abs(dx) <= 4:
        dx = 0
    if abs(dy) <= 4:
        dy = 0
    dx = max(22 - glyph.xMin, min(978 - glyph.xMax, dx))
    dy = max(-95 - glyph.yMin, min(870 - glyph.yMax, dy))
    if dx or dy:
        glyph.coordinates.translate((dx, dy))
        glyph.recalcBounds(None)


# Keep the frozen moon, the two proof pairs and the separated 讠/甬.
READING_KEEP = frozenset("月纸面魔鬣诵")
# At 10 pt / 300 dpi these openings cannot afford extra ink or a grid shift.
PRINT_OPENINGS = frozenset("熟各备质斯数静黑")


# Stroke order follows the authored paths. The selected reading proof was
# drawn on the final 2048-unit grid, after optical centring and rounding.
READING_REFINEMENTS = frozenset("明品田用爱产页台文水天友然点鼹楷都")


def _reading_point(c, i, point, x, y):
    """Fit one control point of stroke i."""
    def taper(cx, cy, w, t):
        nonlocal x, y
        y += (x - cx) * 0.026
        x += (x - cx) * ((y - cy) * t + w)
    if c == '明':
        if i < 4:
            taper(495, 850, -0.02, 8.3e-05)
            x -= 24
            y = 860 + (y - 860) * 0.93
        elif i == 4:
            x -= 65 * max(0, 1 - y / 800) ** 2
        else:
            y += (x - 1100) * 0.022
    elif c == '品':
        if i < 3:
            taper(1018, 1280, 0.015, 0.00021)
            y -= 14
        elif i < 6:
            taper(530, 330, -0.012, 0.00021)
            y = 315 + (y - 330) * 0.94
            x += 26
        else:
            taper(1510, 330, 0.01, 0.00018)
            x -= 35
    elif c == '田':
        taper(1024, 752, -0.018, 8.5e-05)
    elif c == '用':
        if i == 0:
            x -= 78 * max(0, 1 - y / 970) ** 2
        if i in (1, 2, 3):
            y += (x - 1050) * 0.026
        if i == 4:
            y = 1450 + (y - 1450) * 0.964
    elif c == '爱':
        if i < 4:
            y -= 35
        if i in (4, 5):
            y -= 6
        if i >= 6:
            y += 32
        if i == 9:
            y += 60 * (max(0, x - 1300) / 630) ** 2
    elif c == '产':
        if i == 0:
            y -= 52
            x -= 42
        if i in (2, 3):
            y -= 18
            x += 24 if i == 2 else -42
        if i in (4, 5):
            y += 50 + (x - 1050) * 0.017
        if i == 5:
            # Limit the left sweep below the baseline to preserve the sidebearing.
            x -= 80 * max(0, 1 - max(0, y) / 460) ** 2
    elif c == '页':
        if i in (2, 3):
            taper(1020, 760, 0.035, 8.5e-05)
            y += 25
        if i == 5:
            x -= 35
            y += 36
    elif c == '台':
        if i < 2:
            y -= 35
        else:
            taper(1045, 305, 0.012, 0.00015)
            y += 26
    elif c in '文水天友':
        a, b = {'文': (2, 3), '水': (1, 3), '天': (2, 3), '友': (2, 3)}[c]
        if i == a:
            y += 68 * max(0, (710 - x) / 690) ** 2
        if i == b:
            z = max(0, (x - 1380) / 580)
            y += 103 * z * z - 25 * z
            if (c == '文' and 7 <= point <= 11) or (c == '水' and 6 <= point <= 10):
                y -= 18
        if c == '文' and i == 0:
            y -= 42
            x += 26
        if c == '天' and i < 2:
            y += 0.022 * (x - 1000)
        if c == '友' and i == 1:
            x -= 49 * max(0, 1 - y / 880) ** 2
    elif c in '然点':
        a = i - (8 if c == '然' else 5)
        if a >= 0:
            y = 55 + (y - 55) * [0.84, 0.9, 0.86, 0.84][a]
            x += [18, -18, -27, -26][a] + [0.12, -0.22, -0.24, -0.23][a] * (y - 55)
        elif c == '点' and i >= 2:
            taper(1000, 700, 0.02, 0.00013)
    elif c == '鼹':
        if 13 <= i <= 16:
            taper(1460, 1360, 0.005, 0.00011)
        if i == 17:
            x += 36
        if i in (21, 22):
            y = 206 + (y - 206) * 0.935
        if i <= 12:
            x -= 16
    elif c == '楷':
        if i >= 10:
            taper(1390, 250, 0.045, 0.00011)
            x -= 22
        if i in (4, 5, 6, 7, 8):
            y -= 29
        if i == 3:
            y -= 48
    elif c == '都':
        if i in (4, 5, 6, 7):
            taper(710, 260, -0.035, 0.00013)
            x -= 18
        if i in (8, 9):
            x += 22
        if i in (0, 2):
            y += 0.025 * (x - 550)
    return round(x), round(y)


def _fit_reading_form(ch, glyph, em):
    if ch not in READING_REFINEMENTS:
        return
    scale = em / 2048
    start = 0
    for stroke, end in enumerate(glyph.endPtsOfContours):
        for index in range(start, end + 1):
            x, y = glyph.coordinates[index]
            x, y = _reading_point(ch, stroke, index - start, x / scale, y / scale)
            glyph.coordinates[index] = round(x * scale), round(y * scale)
        start = end + 1


def apply_reading_drawings(font):
    """Set only authored Han drawings. Missing glyphs keep their existing outlines.

    On the shared sample the midpoint targets are .901em width, .896em
    height, .371em ink centre, .345 density and .882 horizontal/vertical
    contrast. The build needs only our own paths on their 1000-unit grid.
    """
    originals = ALL | EXTRA
    cmap = font.getBestCmap()
    scale = font["head"].unitsPerEm / 1000
    count = 0
    for ch, paths in originals.items():
        if not "㐀" <= ch <= "鿿" or ch in READING_KEEP or ord(ch) not in cmap:
            continue
        name = cmap[ord(ch)]
        glyph = draw(paths)
        calibrate_han_glyph(ch, glyph)
        if ch not in PRINT_OPENINGS:
            _offset_contours(glyph, 1.0)
            glyph.recalcBounds(None)
            centre = (glyph.xMin + glyph.xMax) / 2
            expansion = min(1.025, (centre - 12) / (centre - glyph.xMin),
                            (988 - centre) / (glyph.xMax - centre))
            for i, (x, y) in enumerate(glyph.coordinates):
                glyph.coordinates[i] = (centre + (x - centre) * expansion, y - 5)
        for i, (x, y) in enumerate(glyph.coordinates):
            glyph.coordinates[i] = round(x * scale), round(y * scale)
        _fit_reading_form(ch, glyph, font["head"].unitsPerEm)
        glyph.recalcBounds(None)
        font["glyf"][name] = glyph
        font["hmtx"][name] = (font["hmtx"][name][0], glyph.xMin)
        count += 1
    print(f"[luo] set {count} original reading drawings")


def fit_punctuation_pairs(font):
    """Keep strict 1em Han-to-Han rhythm; compress only consecutive CJK punctuation."""
    cmap = font.getBestCmap()

    def group(chars):
        return [cmap[ord(c)] for c in chars if ord(c) in cmap]

    stops = group("、，。；：")
    end_marks = group("！？")
    opens = group("（【《「『")
    closes = group("）】》」』")

    rules = []
    if stops and opens:
        rules.append("pos @STOP @OPEN -280;")
    if end_marks and opens:
        rules.append("pos @END @OPEN -240;")
    if closes and stops:
        rules.append("pos @CLOSE @STOP -340;")
    if closes and end_marks:
        rules.append("pos @CLOSE @END -260;")
    if closes and opens:
        rules.append("pos @CLOSE @OPEN -360;")
    if opens:
        rules.append("pos @OPEN @OPEN -280;")
    if closes:
        rules.append("pos @CLOSE @CLOSE -280;")
    if not rules:
        return

    classes = [
        f"@{name} = [{' '.join(glyphs)}];"
        for name, glyphs in (
            ("STOP", stops),
            ("END", end_marks),
            ("OPEN", opens),
            ("CLOSE", closes),
        )
        if glyphs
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
    available = originals.keys() | {"。", "\u3000"}
    chars = sorted(available if text is None else set(CJK.findall(text)))
    if not chars:
        raise ValueError("No CJK text")
    # Keep the independently drawn set buildable on a clean checkout.
    fonts = []
    if not available.issuperset(chars):
        fonts = [
            TTFont(ROOT / path)
            for path in ("dist/MoonlightKai-Regular.ttf", "source/LXGWWenKaiScreen-Regular.ttf")
        ]
    sources = [
        (f.getBestCmap(), f.getGlyphSet(), 1000 / f["head"].unitsPerEm) for f in fonts
    ]
    drawings = {}
    counts = [0, 0]
    for c in chars:
        if c == "\u3000":
            drawings[c] = TTGlyphPen(None).glyph()
        elif c == "。":
            drawings[c] = period()
        elif c in originals:
            glyph = draw(originals[c])
            if "㐀" <= c <= "鿿":
                calibrate_han_glyph(c, glyph)
            drawings[c] = glyph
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
    fit_punctuation_pairs(proof)
    # Use the project's OFL embedding settings for the study as well as the
    # distribution font. Keep this study's own identity even in mixed proofs.
    proof["OS/2"].fsType = 0
    proof["OS/2"].achVendID = "LUO "
    proof["head"].fontRevision = REVISION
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
        f"{len(chars)} glyphs: {len(chars) - sum(counts)} drawn, {counts[0]} Moonlight Kai, {counts[1]} WenKai"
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
