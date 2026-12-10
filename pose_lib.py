#!/usr/bin/env python3
"""공용 자세 라이브러리 — 100개 씬용 템플릿.

scene_bench.py / scene_reading.py(개선판)의 검증된 지오메트리를 재사용한다.
머리·얼굴·목은 bench 개선판 그대로(톱니 없는 HAIR, 매끈한 FACE, 목은
닫힌 사각형이 아니라 양쪽 변만 그린다). 몸통·다리·팔만 자세 패밀리별로
바꾼다. 모든 닫힌 형태는 engine.solid()로 실루엣을 채운다 — 선만 그리면
겹친 선이 비쳐 거미줄처럼 보이기 때문이다. 해칭은 한 방향만 옅게.

자세 패밀리: sit(벤치형 앉기), sit_knee(reading형 무릎 세운 앉기),
stand(서기), walk(걷기), lie(눕기), lotus(가부좌 명상).
이 파일은 scene_*.py가 아니므로 engine.find_scenes()에 잡히지 않는다.
"""
import math
import random

from engine import (W, H, catmull, stroke, hatch, fill_ink, ellipse_poly, blob,
                    Layer, smoothstep, solid)


def rot_pts(pts, c, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa,
             c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]


def _dy(pts, d=-22):
    return [(x, y + d) for x, y in pts]


# ------------------------------------------------------------------ head ---
# bench 개선판 그대로.
HEAD_C = (1000, 336)
HEAD_TILT = -11.0
HAIR = rot_pts(_dy([(958, 352), (960, 324), (976, 308), (998, 302), (1020, 306), (1038, 318),
                    (1050, 336), (1054, 360), (1048, 388), (1036, 410), (1022, 426),
                    (1006, 434), (992, 428), (984, 412), (980, 392), (972, 372),
                    (962, 358), (954, 356)]), HEAD_C, HEAD_TILT)
FACE = rot_pts(_dy([(954, 346), (946, 360), (940, 372), (932, 384), (938, 392), (936, 400),
                    (940, 408), (944, 420), (954, 432), (968, 440), (982, 444)]), HEAD_C, HEAD_TILT)
NECK_POLY = _dy([(978, 420), (1010, 428), (1044, 478), (996, 482)])
NECKLINE = _dy([(1000, 440), (1012, 452), (1024, 468)])


def head_geom(tilt=HEAD_TILT, head_c=HEAD_C):
    """tilt/head_c만 바꿔 머리를 돌리고 옮긴다. -22는 숙인 각도(reading).
    점 목록은 bench 절대좌표이므로 head_c와의 차이만큼 평행이동한 뒤 회전한다."""
    ox, oy = head_c[0] - HEAD_C[0], head_c[1] - HEAD_C[1]

    def tr(pts):
        return [(x + ox, y + oy) for x, y in pts]

    hair = rot_pts(_dy(tr([(958, 352), (960, 324), (976, 308), (998, 302), (1020, 306), (1038, 318),
                           (1050, 336), (1054, 360), (1048, 388), (1036, 410), (1022, 426),
                           (1006, 434), (992, 428), (984, 412), (980, 392), (972, 372),
                           (962, 358), (954, 356)])), head_c, tilt)
    face = rot_pts(_dy(tr([(954, 346), (946, 360), (940, 372), (932, 384), (938, 392), (936, 400),
                           (940, 408), (944, 420), (954, 432), (968, 440), (982, 444)])), head_c, tilt)
    return hair, face


def draw_head(ly, tilt=HEAD_TILT, head_c=HEAD_C, seed=51):
    """머리 레이어를 그린다. 목은 양쪽 변만 그어 태그처럼 보이지 않게 한다.
    목·얼굴 실루엣은 head_c에서 파생하므로 머리 위치를 옮겨도 따라간다."""
    d = ly.d
    hair, face = head_geom(tilt, head_c)
    ox, oy = head_c[0] - HEAD_C[0], head_c[1] - HEAD_C[1]
    hp = lambda pts: rot_pts(_dy([(x + ox, y + oy) for x, y in pts]), head_c, tilt)
    cx, cy = head_c
    neck = [(cx - 22, cy + 84), (cx + 4, cy + 92), (cx + 22, cy + 142), (cx - 8, cy + 146)]
    solid(ly, [hair, ellipse_poly(cx - 28, cy + 58, 38, 50, n=24, rot=-0.2), neck])
    stroke(d, catmull(face, 9), value=(40, 40, 44), alpha=225, width=3.0, wob=1.2, seed=seed + 3)
    stroke(d, [neck[0], neck[3]], value=(54, 54, 58), alpha=195, width=2.2, wob=1.0, seed=seed + 4)
    stroke(d, [neck[1], neck[2]], value=(54, 54, 58), alpha=195, width=2.2, wob=1.0, seed=seed + 5)
    fill_ink(d, [hair], angle=72, value=(58, 58, 62), alpha=120, seed=seed + 10, spacing=3.0, width=2.4)
    fill_ink(d, [hair], angle=12, value=(72, 72, 76), alpha=55, seed=seed + 11, spacing=4.4, width=2.0)
    stroke(d, hair + [hair[0]], value=(40, 40, 44), alpha=225, width=3.0, wob=1.3, seed=seed + 1)
    stroke(d, catmull(hp([(994, 394), (1004, 396), (1006, 408), (998, 414), (992, 408)]), 6),
           value=(64, 64, 68), alpha=185, width=2.0, wob=0.9, seed=seed + 12, passes=1)
    stroke(d, hp([(948, 366), (964, 362)]), value=(58, 58, 62), alpha=195, width=2.2,
           wob=0.8, seed=seed + 6)
    stroke(d, catmull(hp([(948, 386), (956, 392), (964, 386)]), 5), value=(48, 48, 52),
           alpha=215, width=2.3, wob=0.7, seed=seed + 7)
    stroke(d, hp([(938, 404), (947, 405)]), value=(84, 84, 88), alpha=165, width=1.7,
           wob=0.5, seed=seed + 8, passes=1, step=4)
    # 목 앞선: 예전에는 bench 절대좌표(NECKLINE)를 그대로 써서, 머리 위치가
    # 옮겨진 씬(lotus·sit_knee)에서는 턱 옆 허공에 선이 떴다.
    # head_c에서 파생시켜 목에 붙인다. HEAD_C일 때는 예전 좌표와 같다.
    stroke(d, catmull([(cx, cy + 104), (cx + 12, cy + 116), (cx + 24, cy + 132)], 6),
           value=(54, 54, 58), alpha=195, width=2.2, wob=1.0, seed=seed + 4)


# ----------------------------------------------------------------- torso ---
# sit: bench 그대로.
BACK_SIT = _dy([(1216, 676), (1190, 600), (1140, 528), (1080, 478), (1052, 464)])
CHEST_SIT = _dy([(1176, 672), (1116, 620), (1074, 566), (1052, 514), (1046, 488)])
# stand: 엉덩이(1150,700)에서 어깨(1040,470)까지 거의 수직인 상체.
BACK_STAND = [(1216, 706), (1196, 610), (1150, 530), (1090, 482), (1052, 466)]
CHEST_STAND = [(1136, 706), (1106, 620), (1072, 548), (1040, 498), (1028, 478)]
# sit_knee: reading 그대로.
BACK_KNEE = [(1120, 850), (1160, 720), (1150, 580), (1090, 480), (1060, 460)]
CHEST_KNEE = [(1000, 820), (1030, 680), (1030, 560), (1040, 500), (1050, 480)]
# lie: 가로로 누운 몸통.
TORSO_LIE = [(760, 700), (1150, 706), (1180, 800), (790, 818)]
# lotus: 가부좌 명상용 곧은 상체. 엉덩이(1200,720) 바로 위에 어깨가 온다.
BACK_LOTUS = [(1200, 720), (1188, 620), (1162, 530), (1138, 484)]
CHEST_LOTUS = [(1088, 720), (1078, 620), (1068, 540), (1058, 494)]


def draw_torso(ly, family):
    d = ly.d
    if family == "lotus":
        back, chest = BACK_LOTUS, CHEST_LOTUS
        solid(ly, [back + list(reversed(chest))])
        stroke(d, catmull(back, 12), value=(40, 40, 44), alpha=218, width=3.0, wob=1.9, seed=42)
        stroke(d, catmull(chest, 10), value=(58, 58, 62), alpha=190, width=2.3, wob=1.7, seed=43)
        hatch(d, [back + list(reversed(chest))], angle=-40, spacing=12,
              value=(132, 132, 136), alpha=55, seed=46, dash=(16, 34, 8), width=1.5)
        stroke(d, catmull([(1092, 486), (1112, 480), (1132, 490)], 8),
               value=(48, 48, 52), alpha=205, width=2.3, wob=1.4, seed=44)
        return
    if family == "sit_knee":
        back, chest = BACK_KNEE, CHEST_KNEE
    elif family == "stand" or family == "walk":
        back, chest = BACK_STAND, CHEST_STAND
    elif family == "lie":
        solid(ly, [TORSO_LIE])
        stroke(d, TORSO_LIE + [TORSO_LIE[0]], value=(40, 40, 44), alpha=218, width=3.0, wob=1.6, seed=42)
        hatch(d, [TORSO_LIE], angle=-40, spacing=12, value=(132, 132, 136), alpha=55, seed=46,
              dash=(16, 34, 8), width=1.5)
        return
    else:
        back, chest = BACK_SIT, CHEST_SIT
    solid(ly, [back + list(reversed(chest))])
    stroke(d, catmull(back, 12), value=(40, 40, 44), alpha=218, width=3.0, wob=1.9, seed=42)
    stroke(d, catmull(chest, 10), value=(58, 58, 62), alpha=190, width=2.3, wob=1.7, seed=43)
    hatch(d, [back + list(reversed(chest))], angle=-40, spacing=12,
          value=(132, 132, 136), alpha=55, seed=46, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull([(1024, 468), (1046, 462), (1068, 474), (1080, 490)], 8),
           value=(48, 48, 52), alpha=205, width=2.3, wob=1.4, seed=44)


# ------------------------------------------------------------------ legs ---
# sit: bench 그대로 (정강이 48px).
OUT_SIT = [(1216, 650), (1096, 660), (990, 668), (902, 678), (884, 770), (880, 856)]
IN_SIT = [(1208, 690), (1074, 696), (966, 702), (928, 708), (930, 796), (928, 854)]
FOOT_SIT = [(904, 856), (902, 898), (812, 902), (794, 888), (818, 874), (882, 854)]
# sit_knee: reading 그대로.
OUT_KNEE = [(1100, 830), (990, 800), (880, 690), (830, 610), (800, 660), (760, 780), (742, 862)]
IN_KNEE = [(1090, 796), (960, 730), (872, 652), (848, 700), (800, 800), (788, 856)]
SHOE_KNEE = [(742, 862), (730, 888), (668, 896), (652, 880), (700, 858), (744, 852)]
FAR_KNEE = [(1060, 840), (980, 800), (920, 700), (880, 640), (860, 700), (880, 840)]
# stand: 엉덩이 아래로 곧게 선 두 다리. 앞다리는 살짝 앞으로, 뒷다리는 뒤로.
LEG_STAND_F = [(1140, 680), (1030, 700), (1005, 790), (995, 880), (1045, 880), (1065, 790), (1105, 715)]
LEG_STAND_B = [(1190, 690), (1145, 710), (1125, 800), (1115, 880), (1165, 880), (1185, 790), (1205, 720)]
SHOE_STAND_F = [(995, 880), (985, 905), (895, 910), (885, 895), (930, 880), (990, 875)]
SHOE_STAND_B = [(1115, 880), (1105, 905), (1035, 910), (1025, 895), (1070, 880), (1110, 875)]
# walk: 앞다리는 앞으로 뻗고, 뒷다리는 뒤로 뻗는다.
LEG_WALK_F = [(1140, 680), (1030, 700), (960, 770), (930, 860), (975, 875), (1010, 790), (1105, 715)]
LEG_WALK_B = [(1190, 690), (1160, 720), (1230, 790), (1270, 860), (1315, 850), (1280, 780), (1210, 720)]
SHOE_WALK_F = [(930, 860), (920, 885), (850, 890), (840, 875), (880, 858), (928, 855)]
SHOE_WALK_B = [(1270, 860), (1265, 885), (1200, 890), (1190, 875), (1230, 858), (1272, 855)]
# lie: 몸통에서 이어지는 다리.
LEG_LIE = [(1150, 710), (1500, 740), (1520, 800), (1160, 810)]
SHOE_LIE = [(1500, 740), (1545, 730), (1560, 760), (1520, 800), (1500, 780)]


def _leg_poly(ly, poly, seed, light=False):
    d = ly.d
    solid(ly, [poly])
    hatch(d, [poly], angle=80, spacing=12, value=(130, 130, 134),
          alpha=45 if light else 60, seed=seed, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(poly, 8) if len(poly) > 4 else poly + [poly[0]],
           value=(42, 42, 46), alpha=222, width=3.2, wob=1.6, seed=seed + 1)


def draw_legs(ly, family):
    d = ly.d
    if family == "kneel":
        # 무릎 꿇기(18번): 앞다리는 발을 딛고, 뒷다리는 무릎을 땅에 댄다.
        _leg_poly(ly, [(1200, 705), (1280, 780), (1310, 860), (1300, 900), (1180, 900), (1240, 820), (1210, 740)], 32, light=True)
        _leg_poly(ly, [(1180, 705), (1060, 740), (975, 780), (950, 860), (1000, 880), (1030, 800), (1100, 745), (1180, 745)], 34)
        for shoe in ([(1300, 880), (1290, 902), (1220, 905), (1225, 885)],
                     [(950, 880), (940, 905), (870, 908), (880, 885)]):
            solid(ly, [shoe + [shoe[0]]])
            stroke(d, shoe + [shoe[0]], value=(46, 46, 50), alpha=222, width=3.0, wob=1.3, seed=41)
        return
    if family == "lotus":
        # 가부좌: 바닥에 깔린 매트 + 다리를 꼬아 만든 낮은 언덕 형태.
        # 전에는 무릎을 세운 reading 자세라 명상으로 안 읽혔다.
        mat = ellipse_poly(1150, 892, 280, 16, n=28)
        stroke(d, mat + [mat[0]], value=(90, 90, 94), alpha=150, width=1.8, wob=1.0, seed=31, passes=1)
        mound = [(905, 900), (915, 832), (980, 772), (1080, 736), (1180, 730),
                 (1300, 750), (1370, 800), (1395, 900)]
        solid(ly, [mound])
        hatch(d, [mound], angle=70, spacing=12, value=(130, 130, 134), alpha=55, seed=39,
              dash=(16, 34, 8), width=1.5)
        stroke(d, catmull(mound, 8), value=(42, 42, 46), alpha=222, width=3.2, wob=1.6, seed=34)
        # 다리 꼬임: 가운데 세로 주름 + 대각선 접힘선 + 양끝 발.
        stroke(d, [(1150, 738), (1150, 892)], value=(90, 90, 94), alpha=150, width=1.8, wob=1.0, seed=36, passes=1)
        stroke(d, [(1000, 792), (1280, 858)], value=(90, 90, 94), alpha=140, width=1.7, wob=1.0, seed=37, passes=1)
        for shoe in ([(905, 878), (952, 872), (948, 898), (910, 900)],
                     [(1395, 878), (1348, 872), (1352, 898), (1390, 900)]):
            solid(ly, [shoe + [shoe[0]]])
            stroke(d, shoe + [shoe[0]], value=(46, 46, 50), alpha=222, width=2.6, wob=1.2, seed=41)
        return
    if family == "sit_knee":
        far = catmull(FAR_KNEE, 8)
        solid(ly, [far])
        stroke(d, far, value=(124, 124, 128), alpha=145, width=2.2, wob=1.6, seed=32, passes=1)
        trouser = catmull(OUT_KNEE, 8) + list(reversed(catmull(IN_KNEE, 8)))
        solid(ly, [trouser])
        hatch(d, [trouser], angle=70, spacing=12, value=(130, 130, 134), alpha=55, seed=39,
              dash=(16, 34, 8), width=1.5)
        stroke(d, catmull(OUT_KNEE, 8), value=(42, 42, 46), alpha=222, width=3.2, wob=1.6, seed=34)
        stroke(d, catmull(IN_KNEE, 8), value=(76, 76, 80), alpha=170, width=2.0, wob=1.3, seed=35, passes=1)
        solid(ly, [SHOE_KNEE + [SHOE_KNEE[0]]])
        stroke(d, SHOE_KNEE + [SHOE_KNEE[0]], value=(46, 46, 50), alpha=222, width=3.0, wob=1.3, seed=41)
        fill_ink(d, [SHOE_KNEE + [SHOE_KNEE[0]]], angle=-24, value=(88, 88, 92), alpha=95, seed=87,
                 spacing=3.6, width=2.2)
        return
    if family == "stand":
        _leg_poly(ly, LEG_STAND_B, 32, light=True)
        _leg_poly(ly, LEG_STAND_F, 34)
        for shoe in (SHOE_STAND_B, SHOE_STAND_F):
            solid(ly, [shoe + [shoe[0]]])
            stroke(d, shoe + [shoe[0]], value=(46, 46, 50), alpha=222, width=3.0, wob=1.3, seed=41)
        return
    if family == "walk":
        _leg_poly(ly, LEG_WALK_B, 32, light=True)
        _leg_poly(ly, LEG_WALK_F, 34)
        for shoe in (SHOE_WALK_B, SHOE_WALK_F):
            solid(ly, [shoe + [shoe[0]]])
            stroke(d, shoe + [shoe[0]], value=(46, 46, 50), alpha=222, width=3.0, wob=1.3, seed=41)
        return
    if family == "lie":
        _leg_poly(ly, LEG_LIE, 34)
        solid(ly, [SHOE_LIE + [SHOE_LIE[0]]])
        stroke(d, SHOE_LIE + [SHOE_LIE[0]], value=(46, 46, 50), alpha=222, width=3.0, wob=1.3, seed=41)
        return
    # sit (기본)
    trouser = catmull(OUT_SIT, 8) + list(reversed(catmull(IN_SIT, 8)))
    solid(ly, [trouser])
    hatch(d, [trouser], angle=80, spacing=11, value=(130, 130, 134), alpha=60, seed=39,
          dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(OUT_SIT, 8), value=(42, 42, 46), alpha=222, width=3.2, wob=1.6, seed=34)
    stroke(d, catmull(IN_SIT, 8), value=(76, 76, 80), alpha=170, width=2.0, wob=1.3, seed=35, passes=1)
    solid(ly, [FOOT_SIT + [FOOT_SIT[0]]])
    stroke(d, FOOT_SIT + [FOOT_SIT[0]], value=(46, 46, 50), alpha=222, width=3.0, wob=1.3, seed=41)
    fill_ink(d, [FOOT_SIT + [FOOT_SIT[0]]], angle=-24, value=(88, 88, 92), alpha=95, seed=87,
             spacing=3.6, width=2.2)
    stroke(d, [(902, 898), (812, 900)], value=(40, 40, 44), alpha=225, width=3.4, wob=1.0, seed=88)


# ------------------------------------------------------------------- arm ---
# sit: bench 팔 그대로 (위팔은 아래로, 아래팔은 무릎 위로).
ARM_SIT_UP_OUT = [(1062, 464), (1050, 540), (1042, 600), (1040, 634)]
ARM_SIT_UP_IN = [(1040, 470), (1024, 548), (1018, 608), (1024, 636)]
ARM_SIT_FO_OUT = [(1040, 636), (1000, 654), (962, 662), (936, 660)]
ARM_SIT_FO_IN = [(1032, 654), (996, 672), (958, 682), (934, 682)]
ARM_SIT_HAND = [(938, 658), (918, 646), (900, 652), (893, 668), (901, 681), (921, 683), (938, 676)]
# stand: 팔을 몸 옆으로 내린다. 어깨(1040,480) → 팔꿈치(1020,610) → 손(1010,700).
ARM_DOWN_UP_OUT = [(1052, 472), (1040, 540), (1030, 600), (1028, 624)]
ARM_DOWN_UP_IN = [(1024, 480), (1012, 548), (1004, 606), (1002, 626)]
ARM_DOWN_FO_OUT = [(1028, 624), (1022, 664), (1016, 700), (1010, 712)]
ARM_DOWN_FO_IN = [(1002, 626), (996, 666), (992, 700), (988, 712)]
ARM_DOWN_HAND = [(1010, 712), (990, 706), (982, 722), (992, 736), (1012, 734)]
# forward: 어깨에서 앞으로 뻗는다. 손은 (880, 600) 근처.
ARM_FWD_UP_OUT = [(1052, 472), (1010, 520), (970, 560), (950, 580)]
ARM_FWD_UP_IN = [(1024, 480), (986, 528), (948, 566), (930, 584)]
ARM_FWD_FO_OUT = [(950, 580), (910, 592), (880, 600), (862, 604)]
ARM_FWD_FO_IN = [(930, 584), (896, 600), (868, 610), (852, 614)]
ARM_FWD_HAND = [(862, 604), (838, 594), (822, 606), (832, 622), (856, 624)]
# up: 팔을 위로 든다. 손은 (950, 330) 근처.
ARM_UP_UP_OUT = [(1052, 472), (1020, 430), (990, 390), (975, 360)]
ARM_UP_UP_IN = [(1024, 480), (994, 440), (966, 400), (952, 368)]
ARM_UP_FO_OUT = [(975, 360), (962, 340), (952, 328), (946, 320)]
ARM_UP_FO_IN = [(952, 368), (940, 348), (932, 336), (926, 328)]
ARM_UP_HAND = [(946, 320), (926, 308), (910, 318), (918, 336), (938, 338)]
# lie: 팔을 배 위에 얹는다.
ARM_LIE = [(820, 730), (980, 750), (1080, 770), (1060, 800), (900, 780), (800, 760)]


def _arm_tube(ly, up_out, up_in, fo_out, fo_in, hand, seed):
    d = ly.d
    sleeve = catmull(up_out, 8) + list(reversed(catmull(up_in, 8)))
    fore = catmull(fo_out, 8) + list(reversed(catmull(fo_in, 8)))
    solid(ly, [sleeve, fore, hand])
    hatch(d, [sleeve], angle=-58, spacing=11, value=(132, 132, 136), alpha=55, seed=seed,
          dash=(14, 32, 8), width=1.4)
    hatch(d, [fore], angle=-18, spacing=11, value=(134, 134, 138), alpha=50, seed=seed + 4,
          dash=(12, 30, 8), width=1.3)
    stroke(d, catmull(up_out, 8), value=(44, 44, 48), alpha=215, width=2.8, wob=1.5, seed=seed + 1)
    stroke(d, catmull(up_in, 8), value=(78, 78, 82), alpha=160, width=1.9, wob=1.3, seed=seed + 2, passes=1)
    stroke(d, catmull(fo_out, 8), value=(42, 42, 46), alpha=215, width=2.6, wob=1.4, seed=seed + 5)
    stroke(d, catmull(fo_in, 8), value=(84, 84, 88), alpha=150, width=1.8, wob=1.2, seed=seed + 6, passes=1)
    stroke(d, hand + [hand[0]], value=(40, 40, 44), alpha=215, width=2.5, wob=1.0, seed=seed + 8)


def draw_arm(ly, family, variant):
    if family == "lotus":
        # 명상 팔: 어깨에서 아래로 내려 무릎 위에 손을 얹는다.
        _arm_tube(ly, [(1112, 480), (1102, 560), (1092, 640), (1086, 682)],
                  [(1080, 486), (1070, 564), (1062, 644), (1058, 684)],
                  [(1086, 682), (1052, 732), (1012, 780), (986, 806)],
                  [(1058, 684), (1030, 734), (996, 784), (974, 808)],
                  [(986, 806), (960, 792), (938, 800), (942, 822), (968, 828)], 71)
        return
    if family == "lie":
        d = ly.d
        solid(ly, [ARM_LIE])
        stroke(d, ARM_LIE + [ARM_LIE[0]], value=(44, 44, 48), alpha=215, width=2.8, wob=1.5, seed=72)
        hatch(d, [ARM_LIE], angle=-20, spacing=11, value=(134, 134, 138), alpha=50, seed=78,
              dash=(12, 30, 8), width=1.3)
        return
    if family == "sit_knee":
        # reading 팔: 어깨에서 무릎 쪽 책으로 뻗는다.
        _arm_tube(ly, [(1060, 500), (1040, 560), (1020, 620)], [(1020, 500), (1000, 560), (990, 610)],
                  [(1020, 620), (970, 650), (910, 670)], [(990, 610), (950, 630), (890, 650)],
                  [(918, 668), (892, 652), (866, 660), (862, 682), (884, 694), (912, 690)], 71)
        return
    if variant == "stretch":
        # 기지개(11번): 양팔을 위로 쭉 뻗는다. 앉은 자세 어깨(1050,470) 기준.
        _arm_tube(ly, [(1052, 472), (1010, 420), (960, 360), (920, 315)],
                  [(1024, 480), (986, 428), (940, 368), (905, 322)],
                  [(920, 315), (895, 290), (875, 272), (862, 262)],
                  [(905, 322), (882, 298), (864, 280), (852, 270)],
                  [(862, 262), (840, 250), (822, 260), (830, 278), (852, 280)], 71)
        _arm_tube(ly, [(1062, 468), (1100, 420), (1140, 370), (1165, 330)],
                  [(1040, 474), (1078, 426), (1118, 378), (1142, 338)],
                  [(1165, 330), (1185, 305), (1200, 288), (1210, 278)],
                  [(1142, 338), (1162, 312), (1178, 296), (1188, 286)],
                  [(1210, 278), (1190, 264), (1172, 274), (1180, 292), (1202, 294)], 73)
    elif variant == "reach":
        # 빨랫줄(17번): 위로 뻗어 집게를 잡는다. 손은 (900, 420) 근처, 줄 높이.
        _arm_tube(ly, [(1052, 472), (1015, 455), (985, 440), (965, 430)],
                  [(1024, 480), (990, 462), (962, 447), (945, 436)],
                  [(965, 430), (945, 425), (928, 420), (915, 415)],
                  [(945, 436), (928, 431), (914, 426), (902, 420)],
                  [(915, 415), (895, 405), (882, 415), (890, 430), (912, 432)], 71)
    elif variant == "stir":
        # 냄비 젓기(13번): 손을 아래로 내려 냄비에 닿게 한다. 손은 (866, 682) 근처.
        _arm_tube(ly, [(1052, 472), (1020, 520), (990, 560), (975, 585)],
                  [(1024, 480), (996, 528), (970, 566), (958, 590)],
                  [(975, 585), (940, 620), (905, 655), (885, 678)],
                  [(958, 590), (928, 626), (898, 660), (878, 682)],
                  [(885, 678), (862, 668), (848, 680), (856, 696), (878, 698)], 71)
    elif variant == "kneel":
        # 무릎 꿇고 화분 쪽으로 손을 뻗는다(18번). lotus 상체 어깨(1100,480) 기준.
        _arm_tube(ly, [(1112, 480), (1080, 550), (1050, 620), (1040, 660)],
                  [(1080, 486), (1052, 556), (1028, 624), (1020, 664)],
                  [(1040, 660), (1010, 710), (980, 760), (960, 782)],
                  [(1020, 664), (995, 714), (968, 762), (950, 784)],
                  [(960, 782), (936, 770), (916, 780), (922, 800), (948, 806)], 71)
    elif variant == "forward":
        _arm_tube(ly, ARM_FWD_UP_OUT, ARM_FWD_UP_IN, ARM_FWD_FO_OUT, ARM_FWD_FO_IN, ARM_FWD_HAND, 71)
    elif variant == "up":
        _arm_tube(ly, ARM_UP_UP_OUT, ARM_UP_UP_IN, ARM_UP_FO_OUT, ARM_UP_FO_IN, ARM_UP_HAND, 71)
    elif variant == "down":
        _arm_tube(ly, ARM_DOWN_UP_OUT, ARM_DOWN_UP_IN, ARM_DOWN_FO_OUT, ARM_DOWN_FO_IN, ARM_DOWN_HAND, 71)
    else:  # rest (sit 기본)
        _arm_tube(ly, ARM_SIT_UP_OUT, ARM_SIT_UP_IN, ARM_SIT_FO_OUT, ARM_SIT_FO_IN, ARM_SIT_HAND, 71)


# ------------------------------------------------------------------- bg ----
def draw_bg(ly, kind, seed, shift):
    """배경. 지평선·바닥 해칭은 옅게(한 방향, spacing 넓게, alpha 낮게).
    소품·인물이 땅에 닿게, 배경 요소는 shift된 인물 위치에 맞춘다."""
    d = ly.d
    sx, sy = shift
    ground_y = 900 + sy
    horizon_y = 700 + sy
    if kind == "room":
        stroke(d, [(60, 620), (1860, 620)], value=(150, 150, 154), alpha=60, width=1.4, wob=1.2, seed=seed, passes=1)
        hatch(d, [[(0, 900), (1920, 900), (1920, 1080), (0, 1080)]], angle=3, spacing=36,
              value=(158, 158, 162), alpha=50, seed=seed + 1, dash=(14, 40, 26), width=1.4)
        # 창문은 그리지 않는다: 좌측 말풍선과 겹쳤기 때문이다. 벽선만 둔다.
    elif kind == "window":
        # 창가 씬 전용: 말풍선은 왼쪽, 인물은 오른쪽에 앉으므로 창문은
        # 오른쪽(인물 뒤)에 둔다. 빗방울이 흐르는 창문 + 창틀.
        stroke(d, [(60, 620), (1860, 620)], value=(150, 150, 154), alpha=60, width=1.4, wob=1.2, seed=seed, passes=1)
        hatch(d, [[(0, 900), (1920, 900), (1920, 1080), (0, 1080)]], angle=3, spacing=36,
              value=(158, 158, 162), alpha=50, seed=seed + 1, dash=(14, 40, 26), width=1.4)
        frame = [(1520, 300), (1840, 300), (1840, 640), (1520, 640)]
        stroke(d, frame + [frame[0]], value=(50, 50, 54), alpha=215, width=3.0, wob=1.2, seed=seed + 2)
        stroke(d, [(1680, 300), (1680, 640)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 3, passes=1)
        stroke(d, [(1520, 470), (1840, 470)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 4, passes=1)
        # 빗방울: 창문 안에서 비스듬히 흐르는 짧은 선들.
        rnd = random.Random(31)
        for i in range(26):
            x = rnd.uniform(1540, 1820)
            y = rnd.uniform(320, 600)
            ln = rnd.uniform(18, 42)
            stroke(d, [(x, y), (x - 6, y + ln)], value=(110, 110, 114), alpha=130, width=1.6,
                   wob=0.6, seed=seed + 10 + i, passes=1, step=4)
        # 창틀.
        sill = [(1500, 640), (1860, 640), (1860, 662), (1500, 662)]
        _rect_solid(ly, sill, seed + 5)
    elif kind == "water":
        stroke(d, [(90, horizon_y), (1830, horizon_y)], value=(150, 150, 154), alpha=55, width=1.4, wob=1.4, seed=seed, passes=1)
        for yy in (760, 820, 880, 950):
            for xx in range(120, 1800, 260):
                stroke(d, [(xx, yy), (xx + 90, yy + 4)], value=(140, 140, 144), alpha=80, width=1.4,
                       wob=0.8, seed=seed + xx, passes=1, step=5)
    elif kind == "city":
        for (bx, bw, bh) in ((120, 180, 420), (340, 150, 300), (1560, 200, 460), (1780, 130, 320)):
            top = ground_y - bh
            rect = [(bx, top), (bx + bw, top), (bx + bw, ground_y), (bx, ground_y)]
            solid(ly, [rect])
            stroke(d, rect + [rect[0]], value=(100, 100, 104), alpha=160, width=2.0, wob=1.0, seed=seed + bx)
            for wy in range(int(top) + 50, int(ground_y) - 30, 70):
                for wx in range(bx + 30, bx + bw - 20, 55):
                    stroke(d, [(wx, wy), (wx + 22, wy)], value=(130, 130, 134), alpha=110, width=1.4,
                           wob=0.5, seed=seed + wx, passes=1, step=4)
        stroke(d, [(60, ground_y), (1860, ground_y)], value=(120, 120, 124), alpha=90, width=1.6, wob=1.2, seed=seed + 9, passes=1)
    elif kind == "night_city":
        # 옥상 야경 전용: 별·달이 있는 밤하늘 + 불 켜진 창문이 있는 건물들.
        # 전에는 낮 도시(city)라 빈 직사각형 건물만 보였다.
        for (sx_, sy_, r) in ((120, 220, 4), (300, 160, 3), (520, 260, 4), (700, 140, 3), (1800, 220, 4)):
            stroke(d, [(sx_ - r * 2, sy_), (sx_ + r * 2, sy_)], value=(90, 90, 94), alpha=170, width=1.6, wob=0.4, seed=seed + sx_, passes=1)
            stroke(d, [(sx_, sy_ - r * 2), (sx_, sy_ + r * 2)], value=(90, 90, 94), alpha=170, width=1.6, wob=0.4, seed=seed + sy_, passes=1)
        # 달은 말풍선(오른쪽 상단) 밖, 왼쪽 하늘에 둔다. 구름은 윤곽선만이라
        # 달이 글자 뒤에 비치기 때문이다.
        moon = ellipse_poly(620, 150, 46, 46, n=28)
        solid(ly, [moon])
        stroke(d, moon + [moon[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 5)
        for (bx, bw, bh) in ((120, 180, 420), (340, 150, 300), (1560, 200, 460), (1780, 130, 320)):
            top = ground_y - bh
            rect = [(bx, top), (bx + bw, top), (bx + bw, ground_y), (bx, ground_y)]
            solid(ly, [rect])
            hatch(d, [rect], angle=-40, spacing=9, value=(140, 140, 144), alpha=85, seed=seed + bx,
                  dash=(12, 22, 6), width=1.5)
            stroke(d, rect + [rect[0]], value=(70, 70, 74), alpha=190, width=2.2, wob=1.0, seed=seed + bx + 1)
            rnd = random.Random(bx)
            for wy in range(int(top) + 50, int(ground_y) - 30, 70):
                for wx in range(bx + 30, bx + bw - 20, 55):
                    if rnd.random() < 0.45:
                        stroke(d, [(wx, wy), (wx + 22, wy)], value=(60, 60, 64), alpha=200, width=2.2,
                               wob=0.5, seed=seed + wx + wy, passes=1, step=4)
        stroke(d, [(60, ground_y), (1860, ground_y)], value=(120, 120, 124), alpha=90, width=1.6, wob=1.2, seed=seed + 9, passes=1)
    elif kind == "night":
        # 별·달은 말풍선 아래쪽(하단 하늘)에 둔다. 말풍선 구름은 윤곽선만이라
        # 배경이 비치므로, 상단 하늘에 두면 달이 글자 뒤에 겹쳐 보인다.
        for (sx_, sy_, r) in ((120, 600, 4), (300, 640, 3), (1800, 600, 4)):
            stroke(d, [(sx_ - r * 2, sy_), (sx_ + r * 2, sy_)], value=(90, 90, 94), alpha=170, width=1.6, wob=0.4, seed=seed + sx_, passes=1)
            stroke(d, [(sx_, sy_ - r * 2), (sx_, sy_ + r * 2)], value=(90, 90, 94), alpha=170, width=1.6, wob=0.4, seed=seed + sy_, passes=1)
        moon = ellipse_poly(1700, 620, 52, 52, n=28)
        solid(ly, [moon])
        stroke(d, moon + [moon[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 5)
        stroke(d, [(90, horizon_y), (1830, horizon_y)], value=(150, 150, 154), alpha=50, width=1.4, wob=1.4, seed=seed + 6, passes=1)
        hatch(d, [[(0, horizon_y), (1920, horizon_y), (1920, 1080), (0, 1080)]], angle=3, spacing=36,
              value=(158, 158, 162), alpha=50, seed=seed + 7, dash=(14, 40, 26), width=1.4)
    elif kind == "forest":
        for (tx, tr) in ((260, 90), (1680, 110)):
            tree = blob(tx, 620 + sy, tr, tr * 1.4, bumps=6, seed=seed + tx, amp=0.12)
            solid(ly, [tree])
            stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2, seed=seed + tx + 1, passes=2, step=5)
            stroke(d, [(tx - 4, 720 + sy), (tx, ground_y)], value=(70, 70, 74), alpha=210, width=5.0, wob=1.0, seed=seed + tx + 2)
        stroke(d, [(90, horizon_y), (1830, horizon_y)], value=(150, 150, 154), alpha=50, width=1.4, wob=1.4, seed=seed + 8, passes=1)
        hatch(d, [[(0, horizon_y), (1920, horizon_y), (1920, 1080), (0, 1080)]], angle=3, spacing=36,
              value=(158, 158, 162), alpha=50, seed=seed + 9, dash=(14, 40, 26), width=1.4)
    else:  # field (기본): 옅은 지평선 + 옅은 바닥 해칭 + 잔디 + 그림자
        stroke(d, [(90, horizon_y), (600, horizon_y - 8), (1150, horizon_y + 4), (1830, horizon_y - 6)],
               value=(150, 150, 154), alpha=55, width=1.4, wob=1.4, seed=seed, passes=1, skip=0.16)
        hatch(d, [[(0, horizon_y + 60), (1920, horizon_y + 60), (1920, 1080), (0, 1080)]],
              angle=3, spacing=34, value=(155, 155, 159), alpha=55, seed=seed + 1, dash=(14, 40, 26), width=1.4)
        rnd = random.Random(21)
        for i in range(60):
            x = rnd.uniform(10, 1910)
            y = rnd.uniform(horizon_y + 90, 1060)
            ln = rnd.uniform(6, 22)
            stroke(d, [(x, y), (x + ln, y + rnd.uniform(-3, 3))], value=(120, 120, 124),
                   alpha=rnd.randint(50, 95), width=1.3, wob=0.8, seed=200 + i, passes=1, skip=0.0, step=6)
    # 인물 아래 그림자: shift된 인물 중심에 닿는다.
    cx = 1100 + sx
    fill_ink(d, [ellipse_poly(cx, ground_y + 6, 320, 18, n=26)], angle=3, value=(110, 110, 114),
             alpha=60, seed=seed + 20, spacing=3.2, width=2.0)


# ------------------------------------------------------------------ props ---
def _rect_solid(ly, rect, seed, alpha=215, width=2.6):
    d = ly.d
    solid(ly, [rect])
    stroke(d, rect + [rect[0]], value=(46, 46, 50), alpha=alpha, width=width, wob=1.4, seed=seed)


def draw_prop(ly, kind, seed):
    """인물과 닿는 가구·소품. prop 레이어는 인물과 같은 shift를 받는다.
    kind가 'none'이면 아무것도 그리지 않는다."""
    d = ly.d
    if kind in ("bench", "chair", "stool"):
        x0, x1, y0, y1 = (656, 1420, 706, 742) if kind == "bench" else ((900, 1240, 706, 742) if kind == "chair" else (950, 1230, 716, 742))
        _rect_solid(ly, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], seed)
        if kind == "bench":
            bx0, bx1, by0 = 1280, 1362, 498
            _rect_solid(ly, [(bx0, by0), (bx1, by0), (bx1, y0), (bx0, y0)], seed + 2)
            for yy in (556, 612, 668):
                stroke(d, [(bx0, yy), (bx1, yy)], value=(92, 92, 96), alpha=155, width=1.6, wob=1.0, seed=seed + yy)
        for (xa, xb) in ((x0 + 50, x0 + 78), (x1 - 78, x1 - 50)):
            stroke(d, [(xa, y1), (xb - 6, 902)], value=(48, 48, 52), alpha=208, width=2.4, wob=1.6, seed=seed + xa)
            stroke(d, [(xb, y1), (xa + 8, 902)], value=(70, 70, 74), alpha=165, width=1.9, wob=1.6, seed=seed + xb)
    elif kind in ("bed", "sofa"):
        x0, x1, y0, y1 = (620, 1420, 700, 760) if kind == "bed" else (640, 1420, 710, 770)
        _rect_solid(ly, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], seed)
        _rect_solid(ly, [(x0, y0 - 90), (x0 + 90, y0 - 90), (x0 + 90, y0), (x0, y0)], seed + 2)
        for xa in (x0 + 60, x1 - 60):
            stroke(d, [(xa, y1), (xa, 902)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    elif kind in ("table", "desk", "piano"):
        x0, x1, y0, y1 = 640, 1020, 640, 668
        _rect_solid(ly, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], seed)
        for xa in (x0 + 40, x1 - 40):
            stroke(d, [(xa, y1), (xa, 902)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
        if kind == "piano":
            for xx in range(x0 + 20, x1 - 20, 28):
                stroke(d, [(xx, y0 + 8), (xx, y0 + 26)], value=(60, 60, 64), alpha=180, width=1.6, wob=0.5, seed=seed + xx, passes=1)
        if kind == "desk":
            stroke(d, [(x0 + 60, y0 - 120), (x0 + 260, y0 - 120), (x0 + 260, y0), (x0 + 60, y0)],
                   value=(50, 50, 54), alpha=200, width=2.2, wob=1.0, seed=seed + 5)
    elif kind == "easel":
        stroke(d, [(760, 900), (820, 560)], value=(50, 50, 54), alpha=205, width=2.6, wob=1.2, seed=seed)
        stroke(d, [(820, 900), (820, 560)], value=(70, 70, 74), alpha=170, width=2.0, wob=1.2, seed=seed + 1, passes=1)
        canvas = [(700, 520), (940, 520), (940, 700), (700, 700)]
        _rect_solid(ly, canvas, seed + 2)
        stroke(d, [(740, 600), (900, 580)], value=(110, 110, 114), alpha=130, width=1.6, wob=0.8, seed=seed + 3, passes=1)
    elif kind == "tent":
        tri = [(700, 900), (950, 620), (1200, 900)]
        solid(ly, [tri])
        stroke(d, tri + [tri[0]], value=(44, 44, 48), alpha=215, width=2.8, wob=1.4, seed=seed)
        stroke(d, [(950, 620), (950, 900)], value=(80, 80, 84), alpha=160, width=1.8, wob=1.0, seed=seed + 1, passes=1)
    elif kind == "fireplace":
        # 벽난로: 전에는 모닥불(fire)이 의자·다리 뒤에 숨어 불꽃만
        # 의자 밑에 괴상하게 보였다. 사람을 향한 왼쪽에 맨틀·화구·
        # 불꽃을 갖춘 벽난로를 통째로 그린다.
        _rect_solid(ly, [(470, 500), (830, 500), (830, 530), (470, 530)], seed)
        _rect_solid(ly, [(470, 530), (510, 530), (510, 900), (470, 900)], seed + 1)
        _rect_solid(ly, [(790, 530), (830, 530), (830, 900), (790, 900)], seed + 2)
        box = [(510, 530), (790, 530), (790, 900), (510, 900)]
        solid(ly, [box])
        hatch(d, [box], angle=-40, spacing=7, value=(140, 140, 144), alpha=90, seed=seed + 3,
              dash=(12, 20, 6), width=1.5)
        stroke(d, box + [box[0]], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + 4)
        for (lx, ly_) in ((570, 872), (650, 872)):
            stroke(d, [(lx, ly_), (lx + 110, ly_ - 18)], value=(60, 60, 64), alpha=195, width=3.2, wob=1.0, seed=seed + lx)
        flame = blob(650, 790, 68, 92, bumps=5, seed=seed + 5, amp=0.15)
        solid(ly, [flame])
        stroke(d, flame + [flame[0]], value=(60, 60, 64), alpha=205, width=2.4, wob=1.2, seed=seed + 6)
        inner = blob(650, 810, 34, 46, bumps=4, seed=seed + 7, amp=0.12)
        stroke(d, inner + [inner[0]], value=(90, 90, 94), alpha=150, width=1.8, wob=1.0, seed=seed + 8, passes=1)
    elif kind == "fire":
        for (lx, ly_) in ((860, 880), (1040, 880)):
            stroke(d, [(lx, ly_), (lx + 120, ly_)], value=(60, 60, 64), alpha=190, width=3.0, wob=1.0, seed=seed + lx)
        flame = blob(980, 820, 70, 90, bumps=5, seed=seed + 2, amp=0.15)
        solid(ly, [flame])
        stroke(d, flame + [flame[0]], value=(60, 60, 64), alpha=200, width=2.4, wob=1.2, seed=seed + 3)
    elif kind == "rock":
        # 앉는 바위: 엉덩이(상단 y~740) 아래에 닿는 뭉툭한 돌.
        rock = [(900, 900), (910, 780), (1000, 740), (1200, 740), (1290, 780), (1300, 900)]
        solid(ly, [rock])
        stroke(d, rock + [rock[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.2, seed=seed)
        stroke(d, [(980, 800), (1120, 790)], value=(110, 110, 114), alpha=120, width=1.5, wob=0.8, seed=seed + 1, passes=1)
    elif kind == "hammock":
        # 해먹: 양쪽 기둥 + 줄 + 몸 아래로 처지는 천. 누운 몸(상단 y~700) 아래에 닿는다.
        for px in (520, 1720):
            stroke(d, [(px, 600), (px, 900)], value=(50, 50, 54), alpha=210, width=5.0, wob=1.0, seed=seed + px)
        stroke(d, [(520, 620), (640, 720)], value=(70, 70, 74), alpha=190, width=2.0, wob=0.8, seed=seed + 1, passes=1)
        stroke(d, [(1720, 620), (1600, 720)], value=(70, 70, 74), alpha=190, width=2.0, wob=0.8, seed=seed + 2, passes=1)
        cloth = [(600, 700), (750, 860), (1520, 860), (1640, 700)]
        solid(ly, [cloth])
        stroke(d, cloth + [cloth[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=1.0, seed=seed + 3)
        stroke(d, [(700, 740), (1560, 740)], value=(110, 110, 114), alpha=110, width=1.4, wob=0.8, seed=seed + 4, passes=1)
    elif kind == "boat":
        hull = [(700, 820), (1250, 820), (1180, 880), (770, 880)]
        _rect_solid(ly, hull, seed)
        stroke(d, [(975, 820), (975, 560)], value=(50, 50, 54), alpha=200, width=2.4, wob=1.0, seed=seed + 1)
        sail = [(985, 570), (985, 800), (1150, 800)]
        solid(ly, [sail])
        stroke(d, sail + [sail[0]], value=(60, 60, 64), alpha=190, width=2.2, wob=1.0, seed=seed + 2)
    elif kind == "tree":
        tree = blob(1560, 620, 88, 118, bumps=6, seed=seed, amp=0.12)
        solid(ly, [tree])
        stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2, seed=seed + 1, passes=2, step=5)
        stroke(d, [(1556, 730), (1560, 900)], value=(70, 70, 74), alpha=210, width=5.0, wob=1.0, seed=seed + 2)
    elif kind == "lighthouse":
        tower = [(1500, 500), (1580, 500), (1600, 900), (1480, 900)]
        _rect_solid(ly, tower, seed)
        lamp = [(1490, 450), (1590, 450), (1590, 500), (1490, 500)]
        _rect_solid(ly, lamp, seed + 1)
        for yy in (600, 700, 800):
            stroke(d, [(1500, yy), (1585, yy)], value=(100, 100, 104), alpha=130, width=1.5, wob=0.6, seed=seed + yy, passes=1)
    elif kind == "clock":
        face = ellipse_poly(1560, 560, 110, 110, n=32)
        solid(ly, [face])
        stroke(d, face + [face[0]], value=(44, 44, 48), alpha=220, width=3.0, wob=1.0, seed=seed)
        stroke(d, [(1560, 560), (1560, 480)], value=(50, 50, 54), alpha=210, width=2.6, wob=0.6, seed=seed + 1)
        stroke(d, [(1560, 560), (1620, 600)], value=(50, 50, 54), alpha=210, width=2.6, wob=0.6, seed=seed + 2)
        stroke(d, [(1550, 670), (1570, 900)], value=(50, 50, 54), alpha=200, width=2.6, wob=1.0, seed=seed + 3)
    elif kind == "door":
        frame = [(1480, 420), (1700, 420), (1700, 900), (1480, 900)]
        _rect_solid(ly, frame, seed)
        stroke(d, [(1590, 420), (1590, 900)], value=(90, 90, 94), alpha=150, width=1.6, wob=0.6, seed=seed + 1, passes=1)
        stroke(d, ellipse_poly(1660, 660, 8, 8, n=14) + [ellipse_poly(1660, 660, 8, 8, n=14)[0]],
               value=(60, 60, 64), alpha=200, width=1.8, wob=0.5, seed=seed + 2, passes=1)
    elif kind == "plant":
        pot = [(880, 820), (1000, 820), (980, 900), (900, 900)]
        _rect_solid(ly, pot, seed)
        for (lx, ly_) in ((920, 820), (950, 820), (980, 820)):
            stroke(d, [(lx, ly_), (lx - 20, ly_ - 90)], value=(80, 80, 84), alpha=180, width=2.0, wob=1.0, seed=seed + lx, passes=1)
            leaf = ellipse_poly(lx - 24, ly_ - 100, 22, 12, n=16, rot=-0.5)
            stroke(d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8, seed=seed + lx + 1, passes=1)
    elif kind == "laundry":
        stroke(d, [(300, 560), (1600, 540)], value=(70, 70, 74), alpha=180, width=2.0, wob=0.8, seed=seed)
        for (cx, cw) in ((500, 130), (750, 110), (1000, 140), (1250, 120)):
            rect = [(cx, 550), (cx + cw, 550), (cx + cw, 700), (cx, 700)]
            _rect_solid(ly, rect, seed + cx)
    elif kind == "snowman":
        b1 = ellipse_poly(1560, 800, 90, 80, n=28)
        b2 = ellipse_poly(1560, 660, 62, 58, n=28)
        solid(ly, [b1, b2])
        stroke(d, b1 + [b1[0]], value=(70, 70, 74), alpha=190, width=2.4, wob=1.0, seed=seed)
        stroke(d, b2 + [b2[0]], value=(70, 70, 74), alpha=190, width=2.4, wob=1.0, seed=seed + 1)
    elif kind == "bicycle":
        # 뒷바퀴·앞바퀴 + 안장. 프레임 본체는 draw_prop_front가 인물
        # 앞쪽 레이어에 다시 그린다 — 뒤 레이어에 그리면 다리 실루엣에
        # 가려져 바퀴만 남기 때문이다.
        for (wx, wy) in ((880, 850), (1240, 850)):
            circ = ellipse_poly(wx, wy, 58, 58, n=28)
            stroke(d, circ + [circ[0]], value=(50, 50, 54), alpha=215, width=2.6, wob=0.8, seed=seed + wx)
            stroke(d, [(wx - 8, wy), (wx + 8, wy)], value=(70, 70, 74), alpha=150, width=1.6,
                   wob=0.5, seed=seed + wx + 1, passes=1, step=4)
        stroke(d, [(1060, 760), (1120, 710)], value=(50, 50, 54), alpha=210, width=2.4, wob=1.0, seed=seed + 2)
        _rect_solid(ly, [(1085, 690), (1150, 706), (1150, 714), (1085, 714)], seed + 4)
        stroke(d, [(1000, 850), (1120, 850)], value=(60, 60, 64), alpha=180, width=2.0, wob=0.8, seed=seed + 3, passes=1)
    elif kind in ("cat", "dog"):
        if kind == "cat":
            # 옆모습으로 앉은 고양이(왼쪽, 사람을 향함). 전에는 머리·몸통이
            # 둥근 덩어리 두 개가 쌓인 눈사람처럼 보여서, 귀가 삼각형으로
            # 솟고 가슴이 선 앉은 실루엣으로 다시 그렸다.
            body = [(1240, 900), (1236, 800), (1252, 748), (1280, 726), (1330, 722),
                    (1380, 748), (1406, 800), (1412, 900)]
            ear_l = [(1252, 668), (1242, 622), (1280, 652)]
            ear_r = [(1300, 652), (1318, 618), (1336, 660)]
            head = ellipse_poly(1292, 692, 52, 46, n=24)
            solid(ly, [body, head, ear_l, ear_r])
            hatch(d, [body], angle=-40, spacing=12, value=(130, 130, 134), alpha=50,
                  seed=seed, dash=(16, 34, 8), width=1.5)
            stroke(d, catmull(body, 8), value=(48, 48, 52), alpha=215, width=2.6, wob=1.2, seed=seed + 1)
            stroke(d, head + [head[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + 2)
            stroke(d, ear_l + [ear_l[0]], value=(48, 48, 52), alpha=210, width=2.4, wob=0.8, seed=seed + 3)
            stroke(d, ear_r + [ear_r[0]], value=(48, 48, 52), alpha=210, width=2.4, wob=0.8, seed=seed + 4)
            # 눈·코·수염.
            stroke(d, catmull([(1262, 684), (1270, 690), (1278, 684)], 5),
                   value=(40, 40, 44), alpha=220, width=2.2, wob=0.6, seed=seed + 5)
            stroke(d, [(1244, 706), (1252, 712), (1244, 716)], value=(40, 40, 44),
                   alpha=200, width=2.0, wob=0.6, seed=seed + 6, passes=1)
            for (wy, dy_) in ((700, -8), (714, 6)):
                stroke(d, [(1246, wy), (1208, wy + dy_)], value=(90, 90, 94), alpha=150,
                       width=1.5, wob=0.6, seed=seed + 7 + wy, passes=1, step=4)
            # 앞발 + 몸을 감싸는 꼬리.
            paw = ellipse_poly(1268, 892, 26, 12, n=16)
            stroke(d, paw + [paw[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 8, passes=1)
            stroke(d, catmull([(1406, 880), (1452, 878), (1470, 848), (1462, 812)], 8),
                   value=(50, 50, 54), alpha=200, width=3.0, wob=1.0, seed=seed + 9)
        else:
            body = ellipse_poly(1420, 830, 95, 55, n=28, rot=0.1)
            head = ellipse_poly(1520, 780, 42, 38, n=22)
            solid(ly, [body, head])
            stroke(d, body + [body[0]], value=(60, 60, 64), alpha=200, width=2.4, wob=1.0, seed=seed + 1)
            stroke(d, head + [head[0]], value=(60, 60, 64), alpha=200, width=2.4, wob=1.0, seed=seed + 2)
            for lx in (1360, 1480):
                stroke(d, [(lx, 870), (lx, 900)], value=(60, 60, 64), alpha=190, width=2.2, wob=0.8, seed=seed + lx, passes=1)
    elif kind == "umbrella":
        pass  # 우산은 handprop(손에 닿는 막대)으로 그린다. 아래 참조.
    # 'none' 및 그 외: 소품 없음.


def draw_prop_front(ly, kind, seed):
    """인물 앞쪽(near side)에 그리는 소품. 다리·몸통 레이어보다 뒤에
    합성되므로, 다리 뒤에 가려지던 자전거 프레임이 보인다.
    bicycle·railing 외에는 아무것도 그리지 않는다."""
    d = ly.d
    if kind == "railing":
        # 옥상 난간: 손이 닿는 상단 바(y 720) + 중단 바(y 810) + 기둥들.
        # 인물 앞쪽에 그려야 난간에 기대 선 모습이 된다.
        for yy in (720, 810):
            stroke(d, [(300, yy), (1800, yy)], value=(46, 46, 50), alpha=220, width=3.0, wob=1.0, seed=seed + yy)
        for px in (300, 650, 1000, 1350, 1700):
            stroke(d, [(px, 720), (px, 902)], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + px)
        return
    if kind != "bicycle":
        return
    # 앞바퀴 허브(880,850) → 핸들바(손 850,610). 포크/스템.
    stroke(d, [(880, 850), (852, 655)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.9, seed=seed)
    stroke(d, [(852, 655), (850, 612)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.7, seed=seed + 1)
    stroke(d, [(832, 614), (868, 610)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.7, seed=seed + 2)
    # 프레임: 탑튜브(핸들바→안장), 다운튜브(핸들바→체인링), 시트튜브(안장→체인링).
    stroke(d, [(852, 655), (1105, 702)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.9, seed=seed + 3)
    stroke(d, [(852, 655), (1060, 850)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.9, seed=seed + 4)
    stroke(d, [(1105, 702), (1060, 850)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.9, seed=seed + 5)
    # 체인링 + 체인 + 크랭크·페달(발이 닿는 곳).
    ring = ellipse_poly(1060, 850, 34, 34, n=24)
    stroke(d, ring + [ring[0]], value=(50, 50, 54), alpha=215, width=2.6, wob=0.8, seed=seed + 6)
    stroke(d, [(1060, 816), (1240, 850)], value=(60, 60, 64), alpha=180, width=2.0, wob=0.8, seed=seed + 7, passes=1)
    stroke(d, [(1060, 884), (1240, 850)], value=(60, 60, 64), alpha=180, width=2.0, wob=0.8, seed=seed + 8, passes=1)
    stroke(d, [(1060, 850), (918, 878)], value=(50, 50, 54), alpha=210, width=2.6, wob=0.8, seed=seed + 9)
    stroke(d, [(1060, 850), (1208, 830)], value=(50, 50, 54), alpha=210, width=2.6, wob=0.8, seed=seed + 10)
    _rect_solid(ly, [(898, 872), (938, 872), (938, 884), (898, 884)], seed + 11)
    _rect_solid(ly, [(1192, 824), (1232, 824), (1232, 836), (1192, 836)], seed + 12)


def draw_handprop(ly, kind, seed, hand):
    """손에 닿는 소품. hand는 팔 끝 손 좌표."""
    d = ly.d
    hx, hy = hand
    if kind == "book":
        spine = [(hx - 10, hy - 40), (hx - 30, hy + 50)]
        lp = [(hx - 10, hy - 40), (hx - 130, hy - 66), (hx - 146, hy + 16), (hx - 30, hy + 50)]
        rp = [(hx - 10, hy - 40), (hx + 110, hy - 60), (hx + 124, hy + 18), (hx - 30, hy + 50)]
        solid(ly, [lp, rp])
        stroke(d, lp + [lp[0]], value=(30, 30, 35), alpha=230, width=2.5, wob=0.8, seed=seed)
        stroke(d, rp + [rp[0]], value=(30, 30, 35), alpha=230, width=2.5, wob=0.8, seed=seed + 1)
        for yy in (hy - 28, hy - 10, hy + 8, hy + 26):
            stroke(d, [(hx - 120, yy), (hx - 40, yy - 4)], value=(100, 100, 105), alpha=150, width=1.4, wob=0.4, seed=seed + yy, passes=1, step=4)
            stroke(d, [(hx + 10, yy - 2), (hx + 100, yy - 6)], value=(100, 100, 105), alpha=150, width=1.4, wob=0.4, seed=seed + yy + 50, passes=1, step=4)
    elif kind == "cup":
        # 손에 쥔 컵: 전에는 50px짜리라 탁자 위 작은 종이컵처럼 보였다.
        # 크게 그리고 손잡이를 손 쪽(오른쪽)에, 받침과 김을 더한다.
        cup = [(hx - 36, hy - 38), (hx + 36, hy - 38), (hx + 27, hy + 36), (hx - 27, hy + 36)]
        solid(ly, [cup])
        stroke(d, cup + [cup[0]], value=(46, 46, 50), alpha=220, width=2.6, wob=0.8, seed=seed)
        stroke(d, [(hx + 36, hy - 22), (hx + 58, hy - 10), (hx + 52, hy + 14)], value=(46, 46, 50), alpha=210, width=2.4, wob=0.6, seed=seed + 1, passes=1)
        stroke(d, [(hx - 36, hy - 38), (hx + 36, hy - 38)], value=(70, 70, 74), alpha=170, width=2.0, wob=0.6, seed=seed + 2, passes=1)
        saucer = ellipse_poly(hx, hy + 44, 56, 10, n=20)
        stroke(d, saucer + [saucer[0]], value=(70, 70, 74), alpha=170, width=2.0, wob=0.8, seed=seed + 3, passes=1)
        stroke(d, catmull([(hx - 18, hy - 52), (hx - 8, hy - 70), (hx - 16, hy - 86)], 6),
               value=(120, 120, 124), alpha=130, width=1.6, wob=0.8, seed=seed + 4, passes=1)
        stroke(d, catmull([(hx + 10, hy - 52), (hx + 20, hy - 68), (hx + 12, hy - 84)], 6),
               value=(120, 120, 124), alpha=130, width=1.6, wob=0.8, seed=seed + 5, passes=1)
    elif kind == "guitar":
        # 몸통 타원 + 넥. 손이 몸통 위에 닿는다.
        body = ellipse_poly(hx + 40, hy + 60, 95, 110, n=28, rot=-0.6)
        solid(ly, [body])
        stroke(d, body + [body[0]], value=(38, 38, 42), alpha=228, width=3.2, wob=1.2, seed=seed)
        hole = ellipse_poly(hx + 40, hy + 40, 34, 36, n=24)
        fill_ink(d, [hole], angle=62, value=(44, 44, 48), alpha=170, seed=seed + 1, spacing=2.6, width=2.4)
        stroke(d, hole + [hole[0]], value=(34, 34, 38), alpha=225, width=2.6, wob=0.8, seed=seed + 2)
        stroke(d, [(hx + 10, hy - 10), (hx - 90, hy - 150)], value=(46, 46, 50), alpha=215, width=2.4, wob=0.8, seed=seed + 3)
        stroke(d, [(hx + 30, hy + 10), (hx - 70, hy - 130)], value=(90, 90, 94), alpha=150, width=1.2, wob=0.4, seed=seed + 4, passes=1, step=5)
    elif kind == "violin":
        body = ellipse_poly(hx + 30, hy + 40, 55, 75, n=24, rot=-0.5)
        solid(ly, [body])
        stroke(d, body + [body[0]], value=(40, 40, 44), alpha=220, width=2.8, wob=1.0, seed=seed)
        stroke(d, [(hx, hy), (hx - 70, hy - 110)], value=(46, 46, 50), alpha=210, width=2.2, wob=0.8, seed=seed + 1)
        stroke(d, [(hx + 60, hy + 80), (hx + 120, hy - 20)], value=(80, 80, 84), alpha=160, width=1.8, wob=0.8, seed=seed + 2, passes=1)
    elif kind == "camera":
        rect = [(hx - 45, hy - 35), (hx + 45, hy - 35), (hx + 45, hy + 30), (hx - 45, hy + 30)]
        solid(ly, [rect])
        stroke(d, rect + [rect[0]], value=(40, 40, 44), alpha=220, width=2.6, wob=0.8, seed=seed)
        lens = ellipse_poly(hx + 10, hy - 2, 20, 20, n=20)
        stroke(d, lens + [lens[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.6, seed=seed + 1)
    elif kind == "phone":
        rect = [(hx - 22, hy - 45), (hx + 22, hy - 45), (hx + 22, hy + 45), (hx - 22, hy + 45)]
        solid(ly, [rect])
        stroke(d, rect + [rect[0]], value=(40, 40, 44), alpha=220, width=2.4, wob=0.8, seed=seed)
    elif kind in ("letter", "notebook", "album", "frame", "gift", "diary"):
        w_, h_ = (70, 95) if kind in ("letter", "notebook", "diary") else ((110, 85) if kind == "album" else ((95, 120) if kind == "frame" else (90, 75)))
        rect = [(hx - w_ // 2, hy - h_ // 2), (hx + w_ // 2, hy - h_ // 2), (hx + w_ // 2, hy + h_ // 2), (hx - w_ // 2, hy + h_ // 2)]
        solid(ly, [rect])
        stroke(d, rect + [rect[0]], value=(40, 40, 44), alpha=220, width=2.5, wob=0.8, seed=seed)
        if kind in ("letter", "notebook", "diary"):
            for yy in (hy - 30, hy - 10, hy + 10, hy + 30):
                stroke(d, [(hx - w_ // 2 + 12, yy), (hx + w_ // 2 - 12, yy)], value=(100, 100, 105), alpha=150, width=1.4, wob=0.4, seed=seed + yy, passes=1, step=4)
        elif kind == "gift":
            stroke(d, [(hx, hy - h_ // 2), (hx, hy + h_ // 2)], value=(80, 80, 84), alpha=170, width=2.0, wob=0.6, seed=seed + 1, passes=1)
            bow = ellipse_poly(hx, hy - h_ // 2 - 6, 22, 12, n=18)
            stroke(d, bow + [bow[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.6, seed=seed + 2, passes=1)
        elif kind == "frame":
            inner = [(hx - w_ // 2 + 12, hy - h_ // 2 + 12), (hx + w_ // 2 - 12, hy - h_ // 2 + 12),
                     (hx + w_ // 2 - 12, hy + h_ // 2 - 12), (hx - w_ // 2 + 12, hy + h_ // 2 - 12)]
            stroke(d, inner + [inner[0]], value=(90, 90, 94), alpha=160, width=1.6, wob=0.6, seed=seed + 1, passes=1)
    elif kind == "balloon":
        # 풍선을 손에서 오른쪽 위로 띄워 말풍선 윤곽과 닿지 않게 한다.
        circ = ellipse_poly(hx + 130, hy - 190, 55, 68, n=26)
        solid(ly, [circ])
        stroke(d, circ + [circ[0]], value=(50, 50, 54), alpha=215, width=2.6, wob=1.0, seed=seed)
        stroke(d, [(hx + 130, hy - 122), (hx + 40, hy - 40), (hx, hy)], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8, seed=seed + 1, passes=1)
    elif kind == "kite":
        dia = [(hx + 80, hy - 200), (hx + 160, hy - 120), (hx + 80, hy - 40), (hx, hy - 120)]
        solid(ly, [dia])
        stroke(d, dia + [dia[0]], value=(50, 50, 54), alpha=215, width=2.6, wob=1.0, seed=seed)
        stroke(d, [(hx + 80, hy - 40), (hx + 40, hy + 20), (hx, hy)], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8, seed=seed + 1, passes=1)
    elif kind == "lantern":
        rect = [(hx - 28, hy - 45), (hx + 28, hy - 45), (hx + 28, hy + 35), (hx - 28, hy + 35)]
        solid(ly, [rect])
        stroke(d, rect + [rect[0]], value=(50, 50, 54), alpha=215, width=2.4, wob=0.8, seed=seed)
        stroke(d, [(hx - 28, hy - 20), (hx + 28, hy - 20)], value=(110, 110, 114), alpha=130, width=1.4, wob=0.5, seed=seed + 1, passes=1)
    elif kind == "umbrella":
        stroke(d, [(hx, hy), (hx + 30, hy - 260)], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed)
        arc = [(hx - 130, hy - 200), (hx + 190, hy - 200)]
        # 우산 canopy: 반원형 blob
        can = blob(hx + 30, hy - 260, 160, 70, bumps=5, seed=seed + 1, amp=0.06)
        solid(ly, [can])
        stroke(d, can + [can[0]], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + 2)
    elif kind == "fishing":
        stroke(d, [(hx, hy), (hx - 260, hy - 260)], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed)
        stroke(d, [(hx - 260, hy - 260), (hx - 250, hy - 140)], value=(100, 100, 104), alpha=140, width=1.4, wob=0.6, seed=seed + 1, passes=1)
    elif kind == "mic":
        stroke(d, [(hx, hy), (hx + 10, hy + 70)], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed)
        circ = ellipse_poly(hx - 6, hy - 30, 26, 30, n=22)
        solid(ly, [circ])
        stroke(d, circ + [circ[0]], value=(50, 50, 54), alpha=215, width=2.4, wob=0.8, seed=seed + 1)
    elif kind == "paper_plane":
        tri = [(hx, hy - 20), (hx + 90, hy + 10), (hx, hy + 30)]
        solid(ly, [tri])
        stroke(d, tri + [tri[0]], value=(50, 50, 54), alpha=215, width=2.4, wob=0.8, seed=seed)
    elif kind == "laptop":
        rect = [(hx - 70, hy - 55), (hx + 70, hy - 55), (hx + 70, hy + 25), (hx - 70, hy + 25)]
        solid(ly, [rect])
        stroke(d, rect + [rect[0]], value=(40, 40, 44), alpha=220, width=2.5, wob=0.8, seed=seed)
        stroke(d, [(hx - 80, hy + 25), (hx + 80, hy + 25)], value=(50, 50, 54), alpha=200, width=2.4, wob=0.8, seed=seed + 1)
    elif kind == "pot":
        pot = [(hx - 70, hy - 30), (hx + 70, hy - 30), (hx + 55, hy + 35), (hx - 55, hy + 35)]
        solid(ly, [pot])
        stroke(d, pot + [pot[0]], value=(46, 46, 50), alpha=220, width=2.6, wob=0.8, seed=seed)
        stroke(d, [(hx - 20, hy - 45), (hx, hy - 65), (hx + 20, hy - 45)], value=(120, 120, 124), alpha=120, width=1.4, wob=0.8, seed=seed + 1, passes=1)
    elif kind == "watering_can":
        # 물뿌리개(14·18번): 손에 든 통 + 왼쪽 아래로 향한 주둥이 + 물방울.
        can = [(hx - 10, hy - 30), (hx + 60, hy - 30), (hx + 55, hy + 20), (hx - 5, hy + 20)]
        solid(ly, [can])
        stroke(d, can + [can[0]], value=(46, 46, 50), alpha=220, width=2.6, wob=0.8, seed=seed)
        stroke(d, [(hx - 10, hy - 10), (hx - 70, hy + 40)], value=(46, 46, 50), alpha=210, width=2.4, wob=0.8, seed=seed + 1)
        stroke(d, [(hx - 70, hy + 40), (hx - 78, hy + 52)], value=(46, 46, 50), alpha=210, width=2.4, wob=0.6, seed=seed + 2, passes=1)
        for (dx_, dy_) in ((-76, 68), (-72, 96)):
            drop = ellipse_poly(hx + dx_, hy + dy_, 5, 8, n=12)
            stroke(d, drop + [drop[0]], value=(80, 80, 84), alpha=180, width=1.6, wob=0.5, seed=seed + 3 + dy_, passes=1)
    elif kind == "ladle":
        # 국자(13번): 손에서 냄비 쪽(왼쪽 위)으로 향한 자루 + 국자통.
        stroke(d, [(hx, hy), (hx - 100, hy - 75)], value=(46, 46, 50), alpha=215, width=2.6, wob=0.8, seed=seed)
        bowl = ellipse_poly(hx - 115, hy - 70, 20, 14, n=18)
        solid(ly, [bowl])
        stroke(d, bowl + [bowl[0]], value=(46, 46, 50), alpha=215, width=2.4, wob=0.8, seed=seed + 1)
    elif kind == "comb":
        # 빗(19번): 손에 든 빗 + 빗살.
        rect = [(hx - 24, hy - 26), (hx + 24, hy - 26), (hx + 24, hy + 6), (hx - 24, hy + 6)]
        solid(ly, [rect])
        stroke(d, rect + [rect[0]], value=(46, 46, 50), alpha=220, width=2.4, wob=0.8, seed=seed)
        for xx in range(hx - 18, hx + 20, 9):
            stroke(d, [(xx, hy + 6), (xx, hy + 22)], value=(60, 60, 64), alpha=190, width=1.6, wob=0.5, seed=seed + xx, passes=1, step=3)
    elif kind == "needle":
        # 바늘·실(16번): 손에서 무릎 위 천 쪽으로 이어지는 실. 천 안에만 닿게 짧게.
        stroke(d, [(hx, hy), (hx - 40, hy + 20)], value=(50, 50, 54), alpha=215, width=2.2, wob=0.6, seed=seed)
        stroke(d, catmull([(hx - 40, hy + 20), (hx - 55, hy + 28), (hx - 70, hy + 35)], 6),
               value=(100, 100, 104), alpha=150, width=1.5, wob=0.8, seed=seed + 1, passes=1)
    # 'none': 손에 아무것도 없음.


# ---------------------------------------------------------------- bubble ---
def draw_bubble(L, new, bubble_c, rx, ry, trails):
    for i, (c, r) in enumerate(trails):
        ly = new("trail%d" % i, seed=81 + i)
        q = ellipse_poly(c[0], c[1], r, r * 0.94, n=22, rot=0.3 * i)
        stroke(ly.d, q + [q[0]], value=(48, 48, 52), alpha=200, width=2.2, wob=1.0,
               seed=81 + i, passes=2)
    cloud = new("cloud", seed=91, blur=0.5)
    q = blob(bubble_c[0], bubble_c[1], rx, ry, bumps=9, seed=92)
    stroke(cloud.d, q + [q[0]], value=(40, 40, 44), alpha=222, width=3.4, wob=1.6,
           seed=93, passes=2, skip=0.03, step=6)
    q2 = blob(bubble_c[0], bubble_c[1] + 4, rx * 0.985, ry * 0.985, bumps=9, seed=92)
    stroke(cloud.d, q2 + [q2[0]], value=(120, 120, 124), alpha=110, width=1.8, wob=1.4,
           seed=94, passes=1, skip=0.12, step=6)


# ---------------------------------------------------------------- motion ---
def person_bob(t):
    w = smoothstep((t - 5.6) / 1.6)
    ph = 2 * math.pi * 0.30 * (t - 5.6)
    return (0.0, w * 1.15 * math.sin(ph))


def head_bob(t):
    w = smoothstep((t - 5.6) / 1.6)
    ph = 2 * math.pi * 0.30 * (t - 5.6)
    return (w * 1.2 * math.sin(2 * math.pi * 0.17 * t + 0.6),
            w * (1.15 * math.sin(ph) + 0.9 * math.sin(ph + 1.1)))


def legs_bob(t):
    dx, dy = person_bob(t)
    return (dx * 0.35, dy * 0.35)


def walk_bob(t):
    w = smoothstep((t - 5.6) / 1.6)
    ph = 2 * math.pi * 0.30 * (t - 5.6)
    return (w * 1.5 * math.sin(2 * math.pi * 0.6 * (t - 5.6)),
            w * 1.15 * math.sin(ph))


ORDER_SIT = (("bg", None), ("prop", None), ("legs", legs_bob), ("torso", person_bob),
             ("head", head_bob), ("arm", person_bob), ("handprop", person_bob), ("prop_front", person_bob))
ORDER_KNEE = (("bg", None), ("prop", None), ("legs", None), ("torso", person_bob),
              ("head", head_bob), ("arm", person_bob), ("handprop", person_bob), ("prop_front", person_bob))
ORDER_STAND = (("bg", None), ("prop", None), ("legs", None), ("torso", person_bob),
               ("head", head_bob), ("arm", person_bob), ("handprop", person_bob), ("prop_front", person_bob))
ORDER_WALK = (("bg", None), ("prop", None), ("legs", walk_bob), ("torso", person_bob),
              ("head", head_bob), ("arm", person_bob), ("handprop", person_bob), ("prop_front", person_bob))
ORDER_LIE = (("bg", None), ("prop", None), ("legs", None), ("torso", person_bob),
             ("head", head_bob), ("arm", person_bob), ("handprop", person_bob), ("prop_front", person_bob))
ORDER_LOTUS = (("bg", None), ("prop", None), ("legs", None), ("torso", person_bob),
               ("head", head_bob), ("arm", person_bob), ("handprop", person_bob), ("prop_front", person_bob))

ORDERS = {"sit": ORDER_SIT, "sit_knee": ORDER_KNEE, "stand": ORDER_STAND,
          "walk": ORDER_WALK, "lie": ORDER_LIE, "lotus": ORDER_LOTUS}

# 팔 끝 손 좌표(shift 전, arm variant별). handprop이 손에 닿게 한다.
HAND_POS = {"rest": (920, 670), "forward": (850, 610), "down": (1000, 720),
            "up": (935, 325), "knee": (890, 670), "lie": (1050, 770), "lotus": (960, 810),
            "stretch": (850, 270), "reach": (900, 420), "stir": (866, 682), "kneel": (945, 788)}


def build_scene(family, prop, bg, arm, bubble_c, bubble_rx, bubble_ry, trails,
                shift, seed=11, handprop="none", head_tilt=-11.0, head_c=None, custom=None):
    """공용 씬 빌더. scene_<id>.py의 build_scene()이 이것만 호출한다.
    shift=(SX, SY)는 인물·소품 그룹 이동. bg는 이동하지 않는다.
    custom이 지정되면 11~20번 맞춤 빌더(CUSTOM_BUILDERS)로 간다."""
    if custom is not None:
        return CUSTOM_BUILDERS[custom](bubble_c, bubble_rx, bubble_ry, trails, seed)
    if head_c is None:
        head_c = (760, 640) if family == "lie" else ((980, 410) if family == "sit_knee" else ((1080, 340) if family == "lotus" else HEAD_C))
    if family == "sit_knee":
        head_tilt = -22.0
    elif family == "lotus":
        head_tilt = -14.0
    L = {}

    def new(name, **kw):
        ly = Layer(name, kw.pop("seed", abs(hash(name)) % 9999), **kw)
        L[name] = ly
        return ly

    bg_ly = new("bg", seed=seed, reveal=(0.7, 2.1), direction=(1.0, 0.25), blur=0.6)
    draw_bg(bg_ly, bg, seed, shift)
    prop_ly = new("prop", seed=seed + 1, reveal=(1.4, 2.4), direction=(0.2, 1.0), blur=0.55, gain=1.05)
    draw_prop(prop_ly, prop, seed + 10)
    if family == "sit" and prop not in ("bench", "chair", "stool", "bed", "sofa", "boat", "rock"):
        # 앉기 자세는 앉을 자리가 없으면 공중에 뜬다. 테이블·피아노·불 앞 등에도
        # 엉덩이 아래 의자(chair 판)를 깔아 준다.
        draw_prop(prop_ly, "chair", seed + 80)
    legs = new("legs", seed=seed + 20, reveal=(1.8, 2.7), direction=(1.0, 0.2), blur=0.5, gain=1.16)
    draw_legs(legs, family)
    torso = new("torso", seed=seed + 30, reveal=(2.5, 3.4), direction=(0.15, 1.0), blur=0.5, gain=1.16)
    draw_torso(torso, family)
    head = new("head", seed=seed + 40, reveal=(3.2, 3.9), direction=(0.25, 1.0), blur=0.45, gain=1.16)
    draw_head(head, tilt=head_tilt, head_c=head_c, seed=seed + 40)
    arm_ly = new("arm", seed=seed + 60, reveal=(3.8, 4.5), direction=(0.6, 0.8), blur=0.5, gain=1.20)
    variant = "knee" if family == "sit_knee" else ("lie" if family == "lie" else ("lotus" if family == "lotus" else arm))
    draw_arm(arm_ly, family, variant)
    hand_ly = new("handprop", seed=seed + 70, reveal=(4.0, 4.8), direction=(0.0, -1.0), blur=0.4, gain=1.1)
    hand = HAND_POS.get(variant, HAND_POS["rest"])
    draw_handprop(hand_ly, handprop, seed + 70, hand)
    front_ly = new("prop_front", seed=seed + 75, reveal=(4.6, 5.2), direction=(0.0, -1.0), blur=0.4, gain=1.1)
    draw_prop_front(front_ly, prop, seed + 75)
    # 말풍선 레이어(trail0..2, cloud). 인물 shift를 받지 않는다.
    draw_bubble(L, new, bubble_c, bubble_rx, bubble_ry, trails)
    sx, sy = shift
    if sx or sy:
        for name in ("prop", "legs", "torso", "head", "arm", "handprop", "prop_front"):
            L[name].move(sx, sy)
    for ly in L.values():
        ly.prep()
    return L


# ------------------------------------------------------- custom 11-20 ----
# 11~20번은 공용 템플릿(같은 의자·탁자·배치)이 1~10번과 너무 비슷하다는
# 지적을 받아 씬마다 맞춤으로 다시 그린다. 배경·소품·인물 배치를 씬마다
# 다르게 구성하고, 필요한 자세(기지개·무릎 꿇기 등)는 새로 만든다.
# 머리는 draw_head(head_c), 실루엣은 solid(), 해칭은 한 방향 옅게 — 원칙 유지.
# 맞춤 빌더는 인물을 표준 좌표로 그린 뒤 인물 레이어만 (dx, dy) 옮긴다.
# 배경·가구(prop 레이어)는 절대좌표 그대로 둔다.

def _custom_base(seed):
    L = {}

    def new(name, **kw):
        ly = Layer(name, kw.pop("seed", abs(hash(name)) % 9999), **kw)
        L[name] = ly
        return ly

    bg = new("bg", seed=seed, reveal=(0.7, 2.1), direction=(1.0, 0.25), blur=0.6)
    prop = new("prop", seed=seed + 1, reveal=(1.4, 2.4), direction=(0.2, 1.0), blur=0.55, gain=1.05)
    legs = new("legs", seed=seed + 20, reveal=(1.8, 2.7), direction=(1.0, 0.2), blur=0.5, gain=1.16)
    torso = new("torso", seed=seed + 30, reveal=(2.5, 3.4), direction=(0.15, 1.0), blur=0.5, gain=1.16)
    head = new("head", seed=seed + 40, reveal=(3.2, 3.9), direction=(0.25, 1.0), blur=0.45, gain=1.16)
    arm = new("arm", seed=seed + 60, reveal=(3.8, 4.5), direction=(0.6, 0.8), blur=0.5, gain=1.20)
    handprop = new("handprop", seed=seed + 70, reveal=(4.0, 4.8), direction=(0.0, -1.0), blur=0.4, gain=1.1)
    front = new("prop_front", seed=seed + 75, reveal=(4.6, 5.2), direction=(0.0, -1.0), blur=0.4, gain=1.1)
    return L, new, bg, prop, legs, torso, head, arm, handprop, front


def _custom_person(legs, torso, head, arm, handprop, family, variant, head_c, head_tilt, seed,
                   handprop_kind="none", hand=None, apron=False, torso_family=None):
    draw_legs(legs, family)
    draw_torso(torso, torso_family if torso_family is not None else family)
    if apron:
        _apron(torso, seed + 35)
    draw_head(head, tilt=head_tilt, head_c=head_c, seed=seed + 40)
    draw_arm(arm, family, variant)
    h = hand if hand is not None else HAND_POS.get(variant, HAND_POS["rest"])
    draw_handprop(handprop, handprop_kind, seed + 70, h)


def _room_bg(ly, seed):
    """벽선 + 바닥 해칭(옅게). 맞춤 씬 공용 실내 배경."""
    d = ly.d
    stroke(d, [(60, 620), (1860, 620)], value=(150, 150, 154), alpha=60, width=1.4, wob=1.2, seed=seed, passes=1)
    hatch(d, [[(0, 900), (1920, 900), (1920, 1080), (0, 1080)]], angle=3, spacing=36,
          value=(158, 158, 162), alpha=50, seed=seed + 1, dash=(14, 40, 26), width=1.4)


def _apron(ly, seed):
    """앞치마(12·13번): 가슴부터 허리까지 덮는 천 + 어깨 끈 + 허리 매듭.
    stand 상체 표준 좌표 기준."""
    d = ly.d
    ap = [(1062, 500), (1140, 500), (1158, 700), (1072, 700)]
    solid(ly, [ap])
    hatch(d, [ap], angle=-40, spacing=12, value=(132, 132, 136), alpha=50, seed=seed,
          dash=(16, 34, 8), width=1.5)
    stroke(d, ap + [ap[0]], value=(48, 48, 52), alpha=205, width=2.4, wob=1.2, seed=seed + 1)
    stroke(d, [(1072, 500), (1052, 472)], value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 2, passes=1)
    stroke(d, [(1130, 500), (1108, 472)], value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 3, passes=1)
    stroke(d, [(1070, 640), (1152, 640)], value=(80, 80, 84), alpha=160, width=1.8, wob=0.8, seed=seed + 4, passes=1)
    stroke(d, [(1152, 640), (1180, 628), (1182, 652)], value=(80, 80, 84), alpha=160, width=1.8, wob=0.8, seed=seed + 5, passes=1)


def _custom_finish(L, new, bubble_c, rx, ry, trails, dx, dy):
    draw_bubble(L, new, bubble_c, rx, ry, trails)
    if dx or dy:
        for name in ("legs", "torso", "head", "arm", "handprop", "prop_front"):
            L[name].move(dx, dy)
    for ly in L.values():
        ly.prep()
    return L


def _build_morning_bed(bubble_c, rx, ry, trails, seed):
    # 11번: 침대 왼쪽 끝에 앉아 기지개. 왼쪽 창문에 아침 햇살, 바닥에 슬리퍼.
    # 인물은 왼쪽(dx=-350)으로 옮겨 침대·창문과 겹치지 않게 한다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _custom_base(seed)
    d = bg.d
    _room_bg(bg, seed)
    frame = [(120, 240), (440, 240), (440, 600), (120, 600)]
    stroke(d, frame + [frame[0]], value=(50, 50, 54), alpha=215, width=3.0, wob=1.2, seed=seed + 2)
    stroke(d, [(280, 240), (280, 600)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 3, passes=1)
    stroke(d, [(120, 420), (440, 420)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 4, passes=1)
    sun = ellipse_poly(280, 330, 42, 42, n=28)
    solid(bg, [sun])
    stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 5)
    for (x0, y0, x1, y1) in ((440, 300, 640, 480), (440, 400, 660, 620), (440, 500, 640, 700)):
        stroke(d, [(x0, y0), (x1, y1)], value=(120, 120, 124), alpha=80, width=1.6, wob=0.8, seed=seed + x0, passes=1, step=6)
    _rect_solid(bg, [(100, 600), (460, 600), (460, 624), (100, 624)], seed + 6)
    # 침대: 매트리스 + 베개 + 헤드보드 + 이불 해칭.
    _rect_solid(prop, [(700, 700), (1500, 700), (1500, 780), (700, 780)], seed + 10)
    hatch(prop.d, [[(700, 700), (1100, 700), (1100, 780), (700, 780)]], angle=-40, spacing=12,
          value=(132, 132, 136), alpha=55, seed=seed + 11, dash=(16, 34, 8), width=1.5)
    _rect_solid(prop, [(1280, 640), (1420, 640), (1420, 700), (1280, 700)], seed + 12)
    _rect_solid(prop, [(1420, 540), (1500, 540), (1500, 780), (1420, 780)], seed + 13)
    for xa in (750, 1450):
        stroke(prop.d, [(xa, 780), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    for (sx0, sy0) in ((580, 905), (660, 908)):
        slip = [(sx0, sy0), (sx0 + 60, sy0), (sx0 + 66, sy0 + 18), (sx0, sy0 + 18)]
        solid(prop, [slip])
        stroke(prop.d, slip + [slip[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=1.0, seed=seed + sx0)
    _custom_person(legs, torso, head, arm, handprop, "sit", "stretch", (1000, 336), -5.0, seed)
    return _custom_finish(L, new, bubble_c, rx, ry, trails, -350, 0)


def _build_kitchen(bubble_c, rx, ry, trails, seed):
    # 12번: 서서 카운터 앞에 선 사람. 카운터 위 주전자 + 김, 벽에 걸린 프라이팬/국자.
    # coffee(5번)의 앉아서 컵 든 구성과 정반대다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _custom_base(seed)
    d = bg.d
    _room_bg(bg, seed)
    for yy in (300, 420):
        stroke(d, [(60, yy), (1860, yy)], value=(150, 150, 154), alpha=45, width=1.2, wob=1.0, seed=seed + yy, passes=1)
    _rect_solid(prop, [(150, 700), (950, 700), (950, 900), (150, 900)], seed + 10)
    for xa in (400, 650):
        stroke(prop.d, [(xa, 730), (xa, 880)], value=(100, 100, 104), alpha=130, width=1.5, wob=0.6, seed=seed + xa, passes=1)
    _rect_solid(prop, [(130, 680), (970, 680), (970, 710), (130, 710)], seed + 11)
    # 주전자 + 김.
    ket = [(650, 610), (750, 610), (740, 680), (660, 680)]
    solid(prop, [ket])
    stroke(prop.d, ket + [ket[0]], value=(46, 46, 50), alpha=220, width=2.6, wob=0.8, seed=seed + 12)
    stroke(prop.d, [(650, 630), (600, 600)], value=(46, 46, 50), alpha=210, width=2.4, wob=0.8, seed=seed + 13)
    stroke(prop.d, [(750, 620), (782, 650)], value=(60, 60, 64), alpha=190, width=2.0, wob=0.6, seed=seed + 14, passes=1)
    stroke(prop.d, catmull([(700, 596), (690, 570), (700, 548), (692, 524)], 6),
           value=(120, 120, 124), alpha=130, width=1.6, wob=0.8, seed=seed + 15, passes=1)
    # 벽에 걸린 프라이팬 + 국자(말풍선 아래쪽, 오른쪽 벽에).
    pan = ellipse_poly(850, 510, 48, 48, n=28)
    solid(prop, [pan])
    stroke(prop.d, pan + [pan[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 16)
    stroke(prop.d, [(893, 475), (960, 440)], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 17)
    stroke(prop.d, [(950, 450), (950, 530)], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + 18)
    lad = ellipse_poly(950, 548, 18, 22, n=18)
    stroke(prop.d, lad + [lad[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 19, passes=1)
    # 카운터 오른쪽 끝 작은 컵(뻗은 손 바로 아래에).
    cup = [(930, 640), (970, 640), (964, 680), (936, 680)]
    solid(prop, [cup])
    stroke(prop.d, cup + [cup[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + 20)
    _custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed, apron=True)
    return _custom_finish(L, new, bubble_c, rx, ry, trails, 100, 0)


def _build_cooking(bubble_c, rx, ry, trails, seed):
    # 13번: 스토브 앞에 선 사람, 앞치마, 국자로 냄비를 젓는다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _custom_base(seed)
    d = bg.d
    _room_bg(bg, seed)
    for yy in (300, 420):
        stroke(d, [(60, yy), (1860, yy)], value=(150, 150, 154), alpha=45, width=1.2, wob=1.0, seed=seed + yy, passes=1)
    _rect_solid(prop, [(150, 640), (1080, 640), (1080, 900), (150, 900)], seed + 10)
    _rect_solid(prop, [(130, 620), (1100, 620), (1100, 650), (130, 650)], seed + 11)
    for (bx, by) in ((400, 635), (950, 635)):
        ring = ellipse_poly(bx, by, 55, 14, n=24)
        stroke(prop.d, ring + [ring[0]], value=(70, 70, 74), alpha=170, width=2.0, wob=0.8, seed=seed + bx, passes=1)
    # 냄비 + 김 (오른쪽 버너).
    pot = [(870, 540), (1030, 540), (1020, 640), (880, 640)]
    solid(prop, [pot])
    stroke(prop.d, pot + [pot[0]], value=(46, 46, 50), alpha=220, width=2.6, wob=0.8, seed=seed + 12)
    stroke(prop.d, [(870, 540), (1030, 540)], value=(70, 70, 74), alpha=170, width=2.0, wob=0.6, seed=seed + 13, passes=1)
    stroke(prop.d, catmull([(950, 526), (940, 500), (950, 476), (942, 452)], 6),
           value=(120, 120, 124), alpha=130, width=1.6, wob=0.8, seed=seed + 14, passes=1)
    stroke(prop.d, catmull([(990, 526), (1000, 502), (992, 478)], 6),
           value=(120, 120, 124), alpha=120, width=1.5, wob=0.8, seed=seed + 15, passes=1)
    # 오븐 문 + 손잡이.
    door = [(200, 700), (1000, 700), (1000, 860), (200, 860)]
    stroke(prop.d, door + [door[0]], value=(90, 90, 94), alpha=150, width=1.8, wob=0.8, seed=seed + 16, passes=1)
    stroke(prop.d, [(250, 722), (950, 722)], value=(70, 70, 74), alpha=170, width=2.0, wob=0.6, seed=seed + 17, passes=1)
    _custom_person(legs, torso, head, arm, handprop, "stand", "stir", (1000, 336), -11.0, seed,
                   handprop_kind="ladle", hand=HAND_POS["stir"], apron=True)
    return _custom_finish(L, new, bubble_c, rx, ry, trails, 250, 0)


def _build_balcony(bubble_c, rx, ry, trails, seed):
    # 14번: 베란다 난간(prop_front, rooftop보다 낮다) 앞에 선 사람.
    # 난간 위 화분 2개, 물뿌리개에서 물방울이 화분으로 떨어진다. 아래 도시 풍경.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _custom_base(seed)
    d = bg.d
    stroke(d, [(300, 180), (320, 200)], value=(90, 90, 94), alpha=150, width=1.6, wob=0.5, seed=seed + 1, passes=1)
    stroke(d, [(320, 200), (340, 180)], value=(90, 90, 94), alpha=150, width=1.6, wob=0.5, seed=seed + 2, passes=1)
    stroke(d, [(1600, 220), (1620, 240)], value=(90, 90, 94), alpha=150, width=1.6, wob=0.5, seed=seed + 3, passes=1)
    stroke(d, [(1620, 240), (1640, 220)], value=(90, 90, 94), alpha=150, width=1.6, wob=0.5, seed=seed + 4, passes=1)
    for (bx, bw, bh) in ((200, 300, 100), (1500, 300, 120)):
        rect = [(bx, 900 - bh), (bx + bw, 900 - bh), (bx + bw, 900), (bx, 900)]
        solid(bg, [rect])
        stroke(d, rect + [rect[0]], value=(110, 110, 114), alpha=140, width=1.8, wob=1.0, seed=seed + bx)
        for wy in range(900 - bh + 30, 880, 40):
            for wx in range(bx + 30, bx + bw - 20, 50):
                stroke(d, [(wx, wy), (wx + 16, wy)], value=(130, 130, 134), alpha=100, width=1.3, wob=0.5, seed=seed + wx + wy, passes=1, step=4)
    stroke(d, [(60, 900), (1860, 900)], value=(120, 120, 124), alpha=90, width=1.6, wob=1.2, seed=seed + 9, passes=1)
    # 난간 + 화분 (front 레이어, 인물과 함께 이동한다).
    for yy in (780, 870):
        stroke(front.d, [(150, yy), (1650, yy)], value=(46, 46, 50), alpha=220, width=3.0, wob=1.0, seed=seed + yy)
    for px in (150, 500, 850, 1200, 1550):
        stroke(front.d, [(px, 780), (px, 902)], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + px)
    for (px0, px1) in ((700, 820), (1350, 1470)):
        pot = [(px0, 700), (px1, 700), (px1 - 10, 780), (px0 + 10, 780)]
        solid(front, [pot])
        stroke(front.d, pot + [pot[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + px0)
        for (lx, ly_, r, rot) in ((px0 + 30, 640, 26, -0.5), (px0 + 60, 600, 30, 0.2), (px0 + 95, 650, 24, 0.5)):
            leaf = ellipse_poly(lx, ly_, r, r * 1.6, n=18, rot=rot)
            stroke(front.d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8, seed=seed + lx, passes=1)
    _custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed,
                   handprop_kind="watering_can", hand=HAND_POS["forward"])
    return _custom_finish(L, new, bubble_c, rx, ry, trails, 100, 0)


def _build_desk_home(bubble_c, rx, ry, trails, seed):
    # 15번: library(9번)와 다르게 — 책상이 왼쪽, 노트북을 크게, 스탠드 빛 콘,
    # 어질러진 종이, 머그컵. 인물은 오른쪽에 앉아 키보드에 손을 뻗는다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _custom_base(seed)
    d = bg.d
    _room_bg(bg, seed)
    rug = ellipse_poly(550, 950, 400, 20, n=28)
    stroke(d, rug + [rug[0]], value=(120, 120, 124), alpha=80, width=1.6, wob=1.0, seed=seed + 1, passes=1)
    # 책상 + 의자.
    _rect_solid(prop, [(150, 700), (1000, 700), (1000, 730), (150, 730)], seed + 10)
    for xa in (200, 950):
        stroke(prop.d, [(xa, 730), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    _rect_solid(prop, [(1150, 700), (1450, 700), (1450, 740), (1150, 740)], seed + 11)
    for xa in (1200, 1400):
        stroke(prop.d, [(xa, 740), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    # 큰 노트북: 화면 + 빛 + 코드 줄 + 받침(말풍선 아래로 내려 화면이 안 겹치게).
    scr = [(640, 500), (980, 500), (980, 700), (640, 700)]
    solid(prop, [scr])
    hatch(prop.d, [scr], angle=0, spacing=8, value=(140, 140, 144), alpha=70, seed=seed + 12,
          dash=(10, 18, 6), width=1.4)
    stroke(prop.d, scr + [scr[0]], value=(44, 44, 48), alpha=220, width=2.8, wob=1.0, seed=seed + 13)
    for yy in (540, 580, 620, 660):
        stroke(prop.d, [(680, yy), (940, yy)], value=(100, 100, 104), alpha=140, width=1.5, wob=0.5, seed=seed + yy, passes=1, step=5)
    _rect_solid(prop, [(620, 690), (1000, 690), (1000, 715), (620, 715)], seed + 14)
    # 스탠드 + 빛 콘.
    _rect_solid(prop, [(230, 675), (270, 675), (270, 700), (230, 700)], seed + 15)
    stroke(prop.d, [(250, 560), (250, 675)], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 16)
    shade = [(210, 520), (290, 520), (300, 560), (200, 560)]
    solid(prop, [shade])
    stroke(prop.d, shade + [shade[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 17)
    for (x0, y0, x1, y1) in ((220, 560, 180, 700), (280, 560, 330, 700), (250, 560, 255, 700)):
        stroke(prop.d, [(x0, y0), (x1, y1)], value=(130, 130, 134), alpha=60, width=1.4, wob=0.8, seed=seed + x0, passes=1, step=6)
    # 어질러진 종이 + 머그컵.
    for (px0, py0, px1, py1) in ((350, 690, 430, 710), (450, 695, 540, 712)):
        paper = [(px0, py0), (px1, py0), (px1, py1), (px0, py1)]
        stroke(prop.d, paper + [paper[0]], value=(90, 90, 94), alpha=160, width=1.6, wob=0.8, seed=seed + px0, passes=1)
        stroke(prop.d, [(px0 + 10, py0 + 8), (px1 - 10, py0 + 8)], value=(120, 120, 124), alpha=120, width=1.3, wob=0.5, seed=seed + px0 + 1, passes=1, step=4)
    mug = [(430, 640), (470, 640), (464, 690), (436, 690)]
    solid(prop, [mug])
    stroke(prop.d, mug + [mug[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + 18)
    _custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -11.0, seed)
    return _custom_finish(L, new, bubble_c, rx, ry, trails, 150, 0)


def _build_sewing(bubble_c, rx, ry, trails, seed):
    # 16번: 탁자 위 실타래 2개 + 골무, 무릎 위 천 + 바늘·실.
    # 천은 인물과 함께 움직이는 front 레이어에 그려 무릎 위에 얹힌다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _custom_base(seed)
    d = bg.d
    _room_bg(bg, seed)
    _rect_solid(prop, [(1100, 640), (1500, 640), (1500, 680), (1100, 680)], seed + 10)
    for xa in (1150, 1450):
        stroke(prop.d, [(xa, 680), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    for (sx0, sy0) in ((1185, 595), (1335, 600)):
        spool = [(sx0, sy0), (sx0 + 30, sy0), (sx0 + 30, sy0 + 45), (sx0, sy0 + 45)]
        solid(prop, [spool])
        stroke(prop.d, spool + [spool[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + sx0)
        stroke(prop.d, [(sx0 - 4, sy0), (sx0 + 34, sy0)], value=(50, 50, 54), alpha=190, width=2.0, wob=0.6, seed=seed + sx0 + 1, passes=1)
        stroke(prop.d, [(sx0 - 4, sy0 + 45), (sx0 + 34, sy0 + 45)], value=(50, 50, 54), alpha=190, width=2.0, wob=0.6, seed=seed + sx0 + 2, passes=1)
    thim = blob(1290, 628, 16, 14, bumps=4, seed=seed + 20, amp=0.1)
    stroke(prop.d, thim + [thim[0]], value=(70, 70, 74), alpha=180, width=1.8, wob=0.8, seed=seed + 21, passes=1)
    # 무릎 위 천 (front, 인물과 함께 이동). 허벅지(무릎 ~850) 위에만 얹히게.
    cloth = [(800, 645), (950, 645), (950, 745), (800, 745)]
    solid(front, [cloth])
    hatch(front.d, [cloth], angle=-40, spacing=11, value=(132, 132, 136), alpha=55, seed=seed + 22,
          dash=(14, 32, 8), width=1.4)
    stroke(front.d, cloth + [cloth[0]], value=(44, 44, 48), alpha=215, width=2.6, wob=1.2, seed=seed + 23)
    for yy in (675, 705, 730):
        stroke(front.d, [(815, yy), (935, yy - 6)], value=(100, 100, 104), alpha=140, width=1.4, wob=0.5, seed=seed + yy, passes=1, step=5)
    _custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -11.0, seed,
                   handprop_kind="needle", hand=HAND_POS["rest"])
    return _custom_finish(L, new, bubble_c, rx, ry, trails, -250, 0)


def _build_laundry(bubble_c, rx, ry, trails, seed):
    # 17번: 빨랫줄에 셔츠 3장(소매 있음), 팔을 위로 뻗어 집게를 잡는다.
    # 발밑에 빨래 바구니. 배경은 들판.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _custom_base(seed)
    draw_bg(bg, "field", seed, (0, 0))
    d = prop.d
    # 빨랫줄은 머리(아래 ~390) 아래로, 말풍선(아래 ~350) 아래로 지난다.
    stroke(d, [(150, 420), (1800, 410)], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + 1)
    for (sx0, sx1, top, bot) in ((300, 500, 420, 660), (600, 800, 415, 640), (880, 1080, 410, 640)):
        body = [(sx0, top), (sx1, top), (sx1, bot), (sx0, bot)]
        solid(prop, [body])
        hatch(d, [body], angle=-40, spacing=12, value=(132, 132, 136), alpha=45, seed=seed + sx0,
              dash=(16, 34, 8), width=1.4)
        stroke(d, body + [body[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + sx0 + 1)
        sl = [(sx0, top + 20), (sx0 - 50, top + 90), (sx0, top + 100)]
        sr = [(sx1, top + 20), (sx1 + 50, top + 90), (sx1, top + 100)]
        stroke(d, sl + [sl[0]], value=(48, 48, 52), alpha=200, width=2.2, wob=0.8, seed=seed + sx0 + 2)
        stroke(d, sr + [sr[0]], value=(48, 48, 52), alpha=200, width=2.2, wob=0.8, seed=seed + sx0 + 3)
        stroke(d, [(sx0 + 70, top), (sx0 + 100, top + 18), (sx0 + 130, top)], value=(70, 70, 74), alpha=170, width=1.8, wob=0.6, seed=seed + sx0 + 4, passes=1)
        for px in (sx0 + 40, sx1 - 40):
            stroke(d, [(px, top - 8), (px + 14, top - 8), (px + 14, top + 8), (px, top + 8)],
                   value=(50, 50, 54), alpha=200, width=2.0, wob=0.6, seed=seed + px, passes=1)
    # 빨래 바구니 + 빨랫감.
    heap = blob(1350, 800, 55, 40, bumps=5, seed=seed + 30, amp=0.12)
    solid(prop, [heap])
    stroke(d, heap + [heap[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=1.0, seed=seed + 31)
    basket = [(1250, 820), (1450, 820), (1420, 900), (1280, 900)]
    solid(prop, [basket])
    stroke(d, basket + [basket[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + 32)
    _custom_person(legs, torso, head, arm, handprop, "stand", "reach", (1000, 336), -11.0, seed)
    return _custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_plant(bubble_c, rx, ry, trails, seed):
    # 18번: 무릎 꿇고 큰 화분 가꾸기. 큰 잎 화분 + 물뿌리개 + 흙삽.
    # 기존 작은 plant 소품과 다르게 화분을 크게, 인물은 무릎 꿇은 자세.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _custom_base(seed)
    draw_bg(bg, "field", seed, (0, 0))
    d = prop.d
    pot = [(600, 700), (850, 700), (830, 900), (620, 900)]
    solid(prop, [pot])
    hatch(d, [pot], angle=-40, spacing=12, value=(132, 132, 136), alpha=50, seed=seed + 1,
          dash=(16, 34, 8), width=1.5)
    stroke(d, pot + [pot[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.2, seed=seed + 2)
    stroke(d, [(610, 720), (840, 720)], value=(90, 90, 94), alpha=150, width=1.8, wob=0.8, seed=seed + 3, passes=1)
    # 잎은 뾰족한 렌즈 모양 + 잎맥 — 동그란 타원은 줄기와 합쳐져 풍선처럼 보인다.
    for (lx, ly_, r, lry, lean) in ((655, 625, 42, 68, -28), (740, 575, 46, 78, 6),
                                    (810, 630, 40, 62, 26), (705, 660, 32, 48, -12)):
        pts = [(lx, ly_ + lry), (lx + r, ly_ + lry * 0.15), (lx + lean, ly_ - lry), (lx - r, ly_ + lry * 0.15)]
        leaf = catmull(pts + [pts[0]], 10)
        solid(prop, [leaf])
        stroke(d, leaf + [leaf[0]], value=(70, 70, 74), alpha=180, width=2.2, wob=1.0, seed=seed + lx)
        stroke(d, [(lx, ly_ + lry * 0.7), (lx + lean * 0.8, ly_ - lry * 0.7)],
               value=(90, 90, 94), alpha=140, width=1.6, wob=0.6, seed=seed + lx + 1, passes=1)
        stroke(d, [(lx, ly_ + r), (725, 700)], value=(80, 80, 84), alpha=150, width=1.8, wob=0.8, seed=seed + lx + 2, passes=1)
    stroke(d, [(780, 640), (800, 680)], value=(60, 60, 64), alpha=200, width=2.4, wob=0.8, seed=seed + 4)
    blade = [(785, 680), (815, 680), (800, 712)]
    solid(prop, [blade])
    stroke(d, blade + [blade[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + 5)
    _custom_person(legs, torso, head, arm, handprop, "kneel", "kneel", (1080, 340), -14.0, seed,
                   handprop_kind="watering_can", hand=HAND_POS["kneel"], torso_family="lotus")
    return _custom_finish(L, new, bubble_c, rx, ry, trails, -100, 0)


def _build_mirror(bubble_c, rx, ry, trails, seed):
    # 19번: 벽에 큰 거울 + 거울 속 옅은 반사(좌우 반전, alpha 낮게).
    # 손에 빗을 들고 머리에 닿게 한다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _custom_base(seed)
    d = bg.d
    _room_bg(bg, seed)
    _rect_solid(prop, [(200, 280), (600, 280), (600, 880), (200, 880)], seed + 10)
    glass = [(230, 310), (570, 310), (570, 850), (230, 850)]
    solid(prop, [glass])
    stroke(prop.d, glass + [glass[0]], value=(70, 70, 74), alpha=190, width=2.2, wob=1.0, seed=seed + 11)
    # 반사(옅은 선만, solid 없음): 거울 속 인물은 오른쪽을 본다.
    g = prop.d
    gh = ellipse_poly(400, 430, 45, 50, n=24)
    stroke(g, gh + [gh[0]], value=(90, 90, 94), alpha=100, width=2.0, wob=1.0, seed=seed + 12, passes=1)
    stroke(g, catmull([(430, 420), (442, 435), (432, 450)], 5), value=(90, 90, 94), alpha=100, width=2.0, wob=0.7, seed=seed + 13, passes=1)
    stroke(g, catmull([(420, 422), (428, 428), (436, 422)], 5), value=(90, 90, 94), alpha=100, width=1.8, wob=0.6, seed=seed + 14, passes=1)
    stroke(g, [(370, 520), (430, 520), (445, 700), (360, 700)] + [(370, 520)], value=(90, 90, 94), alpha=100, width=2.0, wob=1.0, seed=seed + 15, passes=1)
    stroke(g, [(380, 700), (370, 850)], value=(90, 90, 94), alpha=100, width=2.0, wob=0.8, seed=seed + 16, passes=1)
    stroke(g, [(420, 700), (430, 850)], value=(90, 90, 94), alpha=100, width=2.0, wob=0.8, seed=seed + 17, passes=1)
    stroke(g, [(420, 540), (460, 450)], value=(90, 90, 94), alpha=100, width=2.0, wob=0.8, seed=seed + 18, passes=1)
    stroke(g, [(450, 430), (480, 430), (480, 450), (450, 450)] + [(450, 430)], value=(90, 90, 94), alpha=100, width=1.8, wob=0.6, seed=seed + 19, passes=1)
    _custom_person(legs, torso, head, arm, handprop, "stand", "up", (1000, 336), -11.0, seed,
                   handprop_kind="comb", hand=HAND_POS["up"])
    return _custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


def _build_diary(bubble_c, rx, ry, trails, seed):
    # 20번: 밤. 오른쪽 창문+달, 왼쪽 스탠드(빛 콘), 침대 끝에 앉아 무릎 위 일기장.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _custom_base(seed)
    d = bg.d
    _room_bg(bg, seed)
    frame = [(1500, 150), (1800, 150), (1800, 450), (1500, 450)]
    stroke(d, frame + [frame[0]], value=(50, 50, 54), alpha=215, width=3.0, wob=1.2, seed=seed + 2)
    stroke(d, [(1650, 150), (1650, 450)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 3, passes=1)
    stroke(d, [(1500, 300), (1800, 300)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 4, passes=1)
    moon = ellipse_poly(1680, 250, 40, 40, n=28)
    solid(bg, [moon])
    stroke(d, moon + [moon[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 5)
    for (sx_, sy_, r) in ((1560, 200, 4), (1740, 330, 3), (1580, 380, 3)):
        stroke(d, [(sx_ - r * 2, sy_), (sx_ + r * 2, sy_)], value=(90, 90, 94), alpha=170, width=1.6, wob=0.4, seed=seed + sx_, passes=1)
        stroke(d, [(sx_, sy_ - r * 2), (sx_, sy_ + r * 2)], value=(90, 90, 94), alpha=170, width=1.6, wob=0.4, seed=seed + sy_, passes=1)
    # 침대: 매트리스 + 베개 + 헤드보드.
    _rect_solid(prop, [(1150, 700), (1750, 700), (1750, 780), (1150, 780)], seed + 10)
    hatch(prop.d, [[(1150, 700), (1500, 700), (1500, 780), (1150, 780)]], angle=-40, spacing=12,
          value=(132, 132, 136), alpha=55, seed=seed + 11, dash=(16, 34, 8), width=1.5)
    _rect_solid(prop, [(1550, 640), (1680, 640), (1680, 700), (1550, 700)], seed + 12)
    _rect_solid(prop, [(1680, 480), (1750, 480), (1750, 780), (1680, 780)], seed + 13)
    for xa in (1200, 1700):
        stroke(prop.d, [(xa, 780), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    # 침대 옆 협탁 + 스탠드 + 빛 콘.
    _rect_solid(prop, [(330, 730), (620, 730), (620, 760), (330, 760)], seed + 14)
    _rect_solid(prop, [(350, 760), (600, 760), (600, 900), (350, 900)], seed + 15)
    _rect_solid(prop, [(450, 700), (500, 700), (500, 730), (450, 730)], seed + 16)
    stroke(prop.d, [(472, 620), (478, 700)], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 17)
    shade = [(430, 580), (520, 580), (540, 620), (410, 620)]
    solid(prop, [shade])
    stroke(prop.d, shade + [shade[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 18)
    for (x0, y0, x1, y1) in ((440, 620, 360, 760), (510, 620, 590, 760), (475, 620, 475, 760)):
        stroke(prop.d, [(x0, y0), (x1, y1)], value=(130, 130, 134), alpha=60, width=1.4, wob=0.8, seed=seed + x0, passes=1, step=6)
    _custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -11.0, seed,
                   handprop_kind="diary", hand=HAND_POS["rest"])
    return _custom_finish(L, new, bubble_c, rx, ry, trails, 250, 0)


CUSTOM_BUILDERS = {
    "morning_bed": _build_morning_bed,
    "kitchen": _build_kitchen,
    "cooking": _build_cooking,
    "balcony": _build_balcony,
    "desk_home": _build_desk_home,
    "sewing": _build_sewing,
    "laundry": _build_laundry,
    "plant": _build_plant,
    "mirror": _build_mirror,
    "diary": _build_diary,
}

# ------------------------------------------------------- custom 21-100 ---
# 21~100번도 11~20번과 같은 방식으로 씬마다 맞춤 빌더로 다시 그린다.
# 블록별 모듈(custom_21_30.py 등)에 빌더를 두고 여기서 합친다.
# custom 모듈은 `import pose_lib as _P`만 쓰므로, 이 import 시점에는
# pose_lib의 모든 헬퍼가 이미 정의돼 있어 순환 참조가 생기지 않는다.
from custom_21_30 import CUSTOM_BUILDERS as _CB_21_30
from custom_31_40 import CUSTOM_BUILDERS as _CB_31_40
from custom_41_50 import CUSTOM_BUILDERS as _CB_41_50
from custom_51_60 import CUSTOM_BUILDERS as _CB_51_60
from custom_61_70 import CUSTOM_BUILDERS as _CB_61_70
from custom_71_80 import CUSTOM_BUILDERS as _CB_71_80
from custom_81_90 import CUSTOM_BUILDERS as _CB_81_90
from custom_91_100 import CUSTOM_BUILDERS as _CB_91_100

CUSTOM_BUILDERS.update(_CB_21_30)
CUSTOM_BUILDERS.update(_CB_31_40)
CUSTOM_BUILDERS.update(_CB_41_50)
CUSTOM_BUILDERS.update(_CB_51_60)
CUSTOM_BUILDERS.update(_CB_61_70)
CUSTOM_BUILDERS.update(_CB_71_80)
CUSTOM_BUILDERS.update(_CB_81_90)
CUSTOM_BUILDERS.update(_CB_91_100)
