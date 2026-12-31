"""Build the independent B study, or a proof covering supplied homepage extracts."""

import argparse
import re
from collections import defaultdict
from pathlib import Path

from build_kai_copy import ALL as COPY
from build_kai_copy import period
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
from kai_strokes import bar, bowl, dot, ink, rail, v
from kai_titles import TITLES

ROOT = Path(__file__).resolve().parents[1]
CJK = re.compile(r"[㐀-鿿　-〿！-～]")

# Keep the earlier phrase studies intact. These six drawings have a different
# entry or terminal when used in the homepage lettering.
ALL = COPY | {
    "自": ink(
        "M427 38 L442 32 L528 68 L528 85 L392 224 L335 228 Q401 121 427 38 Z",
        bowl(158, 204, 844, 889, 84, inset=14, foot=43, rail=65, inside=(417, 617)),
    ),
    "的": ink(
        "M223 50 L232 39 L290 83 L294 93 Q258 191 157 261 L150 252 Q177 145 223 50 Z",
        bowl(74, 227, 426, 841, 80, inset=13, foot=54, rail=65, inside=(495,)),
        "M571 54 L580 43 L648 79 L652 89 Q627 273 483 421 L476 412 Q534 237 571 54 Z",
        "M560 229 L798 225 L861 200 L881 206 L933 253 L921 287 Q910 729 854 837 Q831 901 759 946 L741 939 L608 840 L612 829 L747 847 Q809 838 822 650 L839 286 Q664 280 543 295 Z",
        "M533 411 C624 454 702 552 697 593 L683 620 L655 632 L632 615 L528 425 Z",
    ),
    "用": ink(
        "M172 87 L194 86 L255 116 C243 515 306 760 65 940 L53 927 C187 726 175 511 172 87 Z",
        "M211 105 L746 99 L801 76 L818 77 L883 133 L872 166 L875 811 Q874 901 805 947 L787 942 L665 850 L671 838 L764 848 Q796 849 794 817 L792 164 Q532 155 213 170 Z",
        rail(22.2, 34.2, 81.2, 6),
        rail(21.6, 56.8, 81.2, 6.3),
        "M470 143 L558 136 L549 792 Q551 853 516 922 L497 907 L477 840 Z",
    ),
    "你": ink(
        "M268 57 Q274 36 300 48 Q370 78 350 107 C283 275 157 460 49 532 Q17 546 37 518 Q195 297 268 57 Z",
        "M178 360 L251 276 L252 857 Q253 913 216 945 Q191 961 171 888 L176 360 Z",
        "M483 52 Q491 32 520 44 Q589 67 568 102 C502 248 414 377 323 433 Q290 450 310 419 Q433 241 483 52 Z",
        "M477 226 L852 221 Q881 214 931 276 Q944 294 927 308 L800 425 Q773 436 785 405 L829 294 L449 293 Z",
        "M579 336 Q576 317 604 321 Q671 331 665 360 L666 829 Q674 909 614 946 Q600 955 584 936 Q549 894 451 858 Q429 836 460 838 L566 845 Q585 845 580 819 Z",
        "M424 471 Q435 450 490 489 Q511 504 500 532 Q417 698 301 768 Q270 779 288 752 Q378 634 424 471 Z",
        dot(74.6, 46.7, 91.1, 75, 7.7),
    ),
    "轻": ink(
        "M229 57 Q235 37 261 48 Q319 69 308 93 L136 501 L85 496 Z",
        "M53 204 L412 199 Q439 196 457 240 Q464 264 442 264 L91 273 Q57 273 53 204 Z",
        "M80 444 L358 440 Q385 436 401 480 Q407 500 389 502 L115 518 Q77 515 80 444 Z",
        "M249 332 Q246 316 272 319 Q330 327 327 352 L329 850 Q333 924 298 947 Q276 958 254 900 Z",
        "M44 683 Q255 651 447 586 Q478 587 456 610 Q339 678 102 759 Q69 771 44 683 Z",
        "M477 124 L811 118 Q842 113 877 146 Q891 164 869 179 Q684 408 441 506 Q405 514 428 489 Q649 349 767 187 L514 192 Q485 192 477 124 Z",
        "M670 311 L706 280 C800 308 984 418 931 481 Q905 513 877 481 Q776 378 670 311 Z",
        bar(496, 556, 847, 63),
        "M664 597 L745 581 L738 854 L662 858 Z",
        bar(384, 832, 953, 67),
    ),
    "记": ink(
        dot(11.7, 6.1, 26.9, 19.8, 8.2),
        "M45 345 L218 342 Q238 326 276 368 L275 711 L355 639 Q384 623 366 656 Q306 766 238 847 Q216 874 178 825 Q168 811 182 774 L194 413 L82 414 Q49 415 45 345 Z",
        "M421 136 L762 131 L811 106 L825 118 L877 158 L869 198 L850 510 L833 536 L788 544 L774 505 L793 202 L458 205 L433 186 Z",
        "M457 440 L816 435 L809 502 L465 511 Z",
        "M414 438 L432 435 L494 459 L490 772 Q491 806 520 822 L576 832 Q730 841 812 820 L840 787 L870 664 L886 670 L921 794 L938 837 L928 863 Q883 906 738 909 L558 905 L484 889 L428 842 L411 793 Z",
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
        "M114 353 L190 250 L185 847 Q184 914 152 948 L135 939 L113 881 Z",
        bar(219, 293, 563, 64),
        v(38.3, 6.6, 55.4, 7.8, -0.2, "flat"),
        bowl(245, 534, 520, 827, 64, inset=11, foot=32, rail=56),
        "M678 61 L687 50 L751 88 L755 98 Q718 316 552 490 L545 481 Q629 279 678 61 Z",
        bar(648, 269, 946, 67),
        "M792 301 L879 295 Q818 814 479 947 L467 935 Q736 743 792 301 Z",
        "M604 458 L641 445 Q729 730 954 863 L950 875 L852 918 L838 910 Q660 714 604 458 Z",
    ),
    "些": ink(
        v(28.6, 5.7, 47.9, 7.9, -0.1, "flat"),
        bar(277, 228, 466, 61),
        v(12.4, 21.8, 52.3, 7.5, 0, "flat"),
        "M36 513 L464 424 L469 442 Q307 537 86 586 L58 563 Z",
        "M799 138 L815 134 L869 182 L855 204 Q725 285 572 308 L561 285 Q711 217 799 138 Z",
        "M518 48 L534 47 L601 74 L595 417 Q595 461 636 466 Q724 471 797 462 L833 450 L849 427 L885 330 L897 328 L911 433 L936 475 L921 504 Q893 534 741 538 L604 535 L554 517 L526 490 L518 447 Z",
        bar(189, 654, 808, 65),
        bar(63, 842, 935, 73),
    ),
    "己": ink(
        "M136 108 L183 115 L680 104 L754 86 L776 92 L834 135 L815 166 L794 480 L779 505 L736 518 L715 479 L733 170 L181 182 L159 167 Z",
        rail(18.2, 43.1, 76.7, 6.3),
        "M140 406 L160 407 L229 433 L222 755 Q220 799 278 807 Q593 817 729 797 L775 781 L795 737 L822 617 L834 612 L849 750 L892 813 Q891 847 829 864 Q741 893 337 893 Q227 895 181 857 L147 807 L142 757 Z",
    ),
    "每": ink(
        "M269 39 L284 31 L357 67 Q235 273 75 355 L66 345 Q206 181 269 39 Z",
        bar(244, 149, 880, 61),
        "M249 292 L326 315 L235 771 L189 812 L148 763 L174 717 Z",
        "M282 305 L693 300 L764 277 L782 282 L841 329 L826 360 Q819 713 775 834 L744 894 L698 941 L675 946 L541 849 L546 839 L659 853 Q690 857 711 768 Q740 614 749 362 L282 368 Z",
        dot(42.1, 39.8, 56, 47.6, 7.5),
        bar(50, 529, 951, 66),
        dot(39.2, 62.4, 53.4, 70.3, 7.5),
        "M164 754 L809 745 L850 727 L872 738 L904 787 L898 803 Q558 798 183 815 L148 763 Z",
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
        "M632 129 L805 128 L850 104 L869 113 L933 171 L899 211 L779 428 Q946 538 945 666 L932 725 L894 765 L847 790 L819 779 L719 687 L758 691 L825 692 Q868 683 859 630 Q847 551 708 453 L705 437 L815 191 L640 193 Z",
    ),
    "爱": ink(
        "M794 45 L819 40 L868 96 L852 111 Q530 166 152 174 L145 157 Q504 114 794 45 Z",
        dot(20.9, 20.9, 30.8, 28.3, 6.5),
        dot(43.4, 19.6, 52.9, 27.7, 6.5),
        "M730 172 L750 162 L810 190 L803 211 L653 307 L618 301 Z",
        "M100 334 L119 335 Q156 408 97 481 L75 487 L40 458 L41 441 Q85 389 100 334 Z",
        "M118 354 L817 344 L863 326 L888 338 L940 397 L928 418 L797 452 L789 444 L828 399 L122 417 Z",
        bar(148, 508, 857, 60),
        "M345 449 L429 446 Q377 810 70 922 L59 909 Q284 746 345 449 Z",
        "M344 641 L662 636 L713 621 L759 661 L761 683 Q581 912 218 953 L212 940 Q476 861 648 693 L327 701 Z",
        "M353 682 L397 675 Q579 817 935 866 L943 878 L856 933 L821 931 Q550 860 353 700 Z",
    ),
    "产": ink(
        dot(40.3, 5.1, 54.9, 15.7, 8.8),
        bar(99, 222, 905, 67),
        dot(27.1, 31.8, 39.1, 46, 8.3),
        "M639 310 L660 307 L724 350 L721 362 Q650 435 578 474 L538 468 Z",
        bar(176, 514, 917, 70),
        "M146 502 L163 498 L235 526 Q231 833 66 947 L55 936 Q165 749 146 502 Z",
    ),
    "品": ink(
        bowl(245, 99, 749, 414, 84, inset=21, foot=32, rail=62),
        bowl(57, 553, 435, 870, 75, inset=19, foot=41, rail=58),
        bowl(530, 526, 945, 901, 81, inset=18, foot=28, rail=61),
    ),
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


# Optical sidebearings of the approved line, on the same 10-unit grid as the
# classes below. Shorter cut terminals leave more measured white than perceived
# white. Never spend that difference twice or exceed the actual ink clearance.
TITLE_BEARINGS = {
    "做": (10, 20),
    "些": (30, 50),
    "己": (130, 90),
    "每": (40, 40),
    "天": (40, 30),
    "都": (20, 50),
    "爱": (20, 30),
    "用": (40, 110),
    "产": (40, 70),
}


def fit_han_pairs(font):
    """Kern adjacent Han only. Keep the base grid, punctuation and line edges."""
    left, right = defaultdict(list), defaultdict(list)
    for cp, name in font.getBestCmap().items():
        if 0x3400 <= cp <= 0x9FFF:
            glyph = font["glyf"][name]
            advance = font["hmtx"][name][0]
            l, r = glyph.xMin, advance - glyph.xMax
            if chr(cp) in TITLE_BEARINGS:
                cap_left, cap_right = TITLE_BEARINGS[chr(cp)]
                l, r = min(l, cap_left), min(r, cap_right)
            # Round down so even the widest member can use its class adjustment.
            # Mixed proofs can contain overhangs. Leave those sides unkerned.
            if l >= 0:
                left[l // 10 * 10].append(name)
            if r >= 0:
                right[r // 10 * 10].append(name)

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
    # Distinguish the cut-terminal drawings from the first Home B proof.
    proof["head"].fontRevision = 1.001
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
