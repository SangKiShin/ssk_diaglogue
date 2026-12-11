#!/usr/bin/env python3
"""71~80번 세밀화 (몸·운동·건강) — 등대 데모 스타일.

원본 미니멀 선 스타일은 버리고 목탄화 스타일만 유지해 처음부터 다시 그린다.
pose_lib 옛 템플릿(draw_head/draw_torso/...)은 쓰지 않고 detail_lib 헬퍼와
engine 원시 함수로 그린다. 각 빌더는 절대좌표로 그리며 _custom_finish에
dx=0, dy=0을 넘긴다. BUBBLE head는 실제 머리 중심이다.
"""
import math
import random

import pose_lib as pl
import detail_lib as dl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid


# ------------------------------------------------------------------ 공용 ----
def _shadow(ly, cx, y, rad, seed):
    sh = ellipse_poly(cx, y, rad, 12, n=20)
    hatch(ly.d, [sh], angle=-40, spacing=6, value=(110, 110, 114), alpha=70,
          seed=seed, dash=(10, 22, 6), width=1.4)


def _poly(ly, pts, seed, hatch_angle=-40, hatch_alpha=55, width=3.0):
    """실루엣 + 옅은 해칭 + 윤곽선."""
    solid(ly, [pts])
    hatch(ly.d, [pts], angle=hatch_angle, spacing=12, value=(132, 132, 136),
          alpha=hatch_alpha, seed=seed, dash=(16, 34, 8), width=1.5)
    stroke(ly.d, pts + [pts[0]],
           value=(40, 40, 44), alpha=222, width=width, wob=1.4, seed=seed + 1)


def _shoe(ly, pts, seed):
    solid(ly, [pts])
    stroke(ly.d, pts + [pts[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed)
    stroke(ly.d, [(pts[0][0], pts[0][1] - 6), (pts[1][0], pts[1][1] - 6)],
           value=(80, 80, 84), alpha=160, width=1.8, wob=0.6, seed=seed + 1, passes=1)


def _speed(ly, lines, seed):
    for k, (x0, y0, ln) in enumerate(lines):
        stroke(ly.d, [(x0, y0), (x0 + ln, y0 - 6)], value=(110, 110, 114),
               alpha=135, width=1.8, wob=0.8, seed=seed + k, passes=1, step=5)


def _fold(ly, x0, y0, x1, y1, seed):
    stroke(ly.d, catmull([(x0, y0), ((x0 + x1) // 2, (y0 + y1) // 2), (x1, y1)], 6),
           value=(100, 100, 104), alpha=120, width=1.6, wob=0.8, seed=seed, passes=1)


# ------------------------------------------------------------------ 71 달리기
def _build_d_running(bubble_c, brx, bry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, 710, bottom=660)
    dl.sun(bg, 1700, 150, 42, 715)
    dl.cloud_puff(bg, 1300, 120, 120, 34, 720)
    dl.cloud_puff(bg, 1450, 90, 100, 28, 721)
    for gx, gy, gs in ((300, 200, 13), (620, 150, 11), (1560, 260, 12)):
        dl.gull(bg, gx, gy, gs, 722 + gx)
    # 지평선 + 오솔길
    dl.horizon(bg, 660, 730)
    path = [(700, 1080), (1300, 1080), (1150, 905), (850, 905)]
    hatch(bg.d, [path], angle=3, spacing=34, value=(155, 155, 159), alpha=55,
          seed=731, dash=(14, 40, 26), width=1.4)
    stroke(bg.d, [(850, 905), (700, 1080)], value=(120, 120, 124), alpha=90,
           width=1.6, wob=1.2, seed=732, passes=1)
    stroke(bg.d, [(1150, 905), (1300, 1080)], value=(120, 120, 124), alpha=90,
           width=1.6, wob=1.2, seed=733, passes=1)
    dl.ground_hatch(bg, 905, 734)
    for (tx, ty) in ((180, 880), (1780, 880)):
        dl.tree_big(bg, tx, ty, 300, 735 + tx)
    for gx in (120, 420, 1560, 1820):
        dl.grass_tuft(bg, gx, 920, 1.0, 740 + gx)
    # 속도선 (인물 뒤쪽, 왼쪽)
    _speed(bg, [(560, 520, 150), (500, 620, 180), (580, 720, 140), (640, 820, 120)], 750)
    # 다리: 앞다리(무릎 들어 앞으로) + 뒷다리(뒤로 뻗어 발이 뜸) — 굵게, 신발과 연결
    _poly(legs, [(985, 725), (1025, 730), (1100, 785), (1070, 805)], 760, 70, 70)
    _poly(legs, [(1070, 785), (1100, 805), (1065, 858), (1035, 853)], 762, 70, 70)
    _shoe(legs, [(1030, 848), (1110, 842), (1116, 874), (1034, 880)], 764)
    _poly(legs, [(950, 725), (990, 730), (900, 790), (875, 765)], 766, 70, 70)
    _poly(legs, [(875, 765), (900, 790), (935, 830), (910, 850)], 768, 70, 70)
    _shoe(legs, [(898, 824), (938, 834), (932, 872), (892, 862)], 770)
    _shadow(legs, 990, 900, 130, 772)
    # 몸통: 곧은 상체, 앞으로 살짝 기운 어깨, 반팔 셔츠 + 반바지
    _poly(torso, [(925, 535), (1042, 528), (1058, 682), (918, 688)], 774, -40, 55)
    stroke(torso.d, [(1000, 545), (1002, 680)], value=(90, 90, 94), alpha=130,
           width=1.8, wob=0.8, seed=775, passes=1)
    _fold(torso, 945, 600, 940, 670, 776)
    _fold(torso, 1025, 600, 1032, 670, 777)
    shorts = [(918, 682), (1058, 682), (1052, 742), (1000, 742), (992, 700),
              (982, 742), (924, 742)]
    _poly(torso, shorts, 778, 70, 70)
    # 머리: 오른쪽을 보는 옆모습
    dl.head_profile(head, 980, 470, 52, 780, facing=1)
    # 팔: 굽힌 채 앞뒤로 흔들림
    dl.arm_tube(arm, [(1025, 540), (1095, 595), (1075, 650)],
                [(1055, 565), (1125, 620), (1100, 670)], 784)
    fist = ellipse_poly(1090, 660, 18, 14, n=14)
    solid(arm, [fist])
    stroke(arm.d, fist + [fist[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=786)
    dl.arm_tube(arm, [(925, 540), (865, 595), (850, 650)],
                [(955, 565), (895, 620), (878, 670)], 788)
    fist2 = ellipse_poly(864, 660, 18, 14, n=14)
    solid(arm, [fist2])
    stroke(arm.d, fist2 + [fist2[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=790)
    return pl._custom_finish(L, new, bubble_c, brx, bry, trails, 0, 0)


# ------------------------------------------------------------------ 72 요가
def _build_d_yoga(bubble_c, brx, bry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 실내: 벽선 + 바닥 + 왼쪽 창문(아침 햇살)
    stroke(d, [(60, 620), (1860, 620)], value=(150, 150, 154), alpha=60, width=1.4,
           wob=1.2, seed=810, passes=1)
    hatch(d, [[(0, 900), (1920, 900), (1920, 1080), (0, 1080)]], angle=3, spacing=36,
          value=(158, 158, 162), alpha=50, seed=811, dash=(14, 40, 26), width=1.4)
    win = [(150, 200), (470, 200), (470, 520), (150, 520)]
    solid(bg, [win])
    stroke(d, win + [win[0]], value=(46, 46, 50), alpha=215, width=2.6, wob=1.2, seed=812)
    stroke(d, [(310, 200), (310, 520)], value=(70, 70, 74), alpha=180, width=2.0,
           wob=0.8, seed=813, passes=1)
    stroke(d, [(150, 360), (470, 360)], value=(70, 70, 74), alpha=180, width=2.0,
           wob=0.8, seed=814, passes=1)
    dl.sun(bg, 230, 280, 34, 815)
    # 요가 매트 + 말린 끝
    mat = [(600, 880), (1360, 880), (1360, 912), (600, 912)]
    solid(prop, [mat])
    stroke(prop.d, mat + [mat[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=816)
    stroke(prop.d, [(620, 896), (1340, 896)], value=(100, 100, 104), alpha=130,
           width=1.5, wob=0.6, seed=817, passes=1, step=5)
    roll = ellipse_poly(1360, 896, 14, 16, n=16)
    stroke(prop.d, roll + [roll[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=0.8, seed=818, passes=1)
    # 물병(매트 오른쪽) + 접은 수건(매트 왼쪽)
    bottle = [(1440, 830), (1475, 830), (1475, 900), (1440, 900)]
    solid(prop, [bottle])
    stroke(prop.d, bottle + [bottle[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=819)
    stroke(prop.d, [(1440, 862), (1475, 862)], value=(100, 100, 104), alpha=140,
           width=1.5, wob=0.6, seed=820, passes=1)
    towel = [(480, 880), (600, 880), (600, 912), (480, 912)]
    solid(prop, [towel])
    stroke(prop.d, towel + [towel[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=1.0, seed=821)
    stroke(prop.d, [(480, 896), (600, 896)], value=(100, 100, 104), alpha=140,
           width=1.5, wob=0.6, seed=822, passes=1)
    # 화분(오른쪽 구석)
    pot = [(1660, 820), (1760, 820), (1745, 900), (1675, 900)]
    solid(prop, [pot])
    stroke(prop.d, pot + [pot[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.2, seed=823)
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.32
        stroke(prop.d, [(1710, 820), (1710 + 70 * math.cos(a), 820 + 70 * math.sin(a))],
               value=(72, 72, 76), alpha=175, width=1.8, wob=1.0,
               seed=824 + k, passes=1, step=5)
    # 가부좌 다리: 낮게 깔린 다리 언덕 + 교차 결 + 발
    _poly(legs, [(770, 880), (1130, 880), (1100, 800), (800, 800)], 826, 70, 70)
    stroke(legs.d, catmull([(805, 832), (900, 858), (1000, 832), (1095, 858)], 8),
           value=(90, 90, 94), alpha=140, width=1.8, wob=1.0, seed=828, passes=1)
    stroke(legs.d, catmull([(805, 862), (950, 830), (1095, 862)], 8),
           value=(90, 90, 94), alpha=140, width=1.8, wob=1.0, seed=829, passes=1)
    # 몸통: 곧은 상체, 느슨한 요가복 — 다리 언덕과 겹치게 아래까지
    _poly(torso, [(882, 532), (1018, 532), (1010, 795), (890, 795)], 832, -40, 55)
    _fold(torso, 920, 600, 912, 760, 833)
    _fold(torso, 985, 600, 992, 760, 834)
    stroke(torso.d, [(900, 560), (1000, 560)], value=(90, 90, 94), alpha=130,
           width=1.8, wob=0.8, seed=835, passes=1)
    # 머리: 뒷모습 + 목 + 칼라
    dl.hair_back(head, 950, 470, 54, 836)
    dl.neck_collar(head, 950, 522, 838, collar=False)
    # 왼팔: 무릎 위에 얹은 손 / 오른팔: 천천히 위로 올린 곡선
    dl.arm_down(arm, (890, 545), (800, 790), 840)
    dl.arm_tube(arm, [(1006, 538), (1058, 465), (1076, 395)],
                [(1032, 562), (1082, 490), (1098, 418)], 842)
    palm = [(1070, 388), (1096, 372), (1110, 392), (1092, 410), (1076, 406)]
    solid(arm, [palm])
    stroke(arm.d, palm + [palm[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=844)
    return pl._custom_finish(L, new, bubble_c, brx, bry, trails, 0, 0)


# ------------------------------------------------------------------ 73 수영
def _build_d_swim(bubble_c, brx, bry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, 850, bottom=660)
    dl.sun(bg, 1700, 150, 40, 851)
    dl.cloud_puff(bg, 1150, 110, 110, 30, 852)
    dl.horizon(bg, 660, 853)
    # 수영장 물: y 700부터 아래 전체. 레인 라인 + 파도
    water = [(0, 700), (1920, 700), (1920, 1080), (0, 1080)]
    solid(bg, [water])
    hatch(d, [water], angle=3, spacing=26, value=(140, 140, 144), alpha=60,
          seed=854, dash=(16, 36, 10), width=1.4)
    stroke(d, [(0, 700), (1920, 700)], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.0, seed=855, passes=1)
    dl.waves(bg, 856, [(760, 4), (820, 4), (880, 3), (950, 3), (1020, 3)], x0=40, x1=1150)
    for ly in (830, 910, 990):
        for bx in range(120, 1100, 160):
            dot = ellipse_poly(bx, ly, 7, 7, n=12)
            stroke(d, dot + [dot[0]], value=(90, 90, 94), alpha=150, width=1.6,
                   wob=0.6, seed=857 + bx + ly, passes=1)
    # 데크(오른쪽): 사람이 앉는 자리
    deck = [(1180, 690), (1920, 690), (1920, 770), (1180, 770)]
    solid(prop, [deck])
    stroke(prop.d, deck + [deck[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=860)
    stroke(prop.d, [(1180, 730), (1920, 730)], value=(100, 100, 104), alpha=130,
           width=1.5, wob=0.6, seed=861, passes=1, step=5)
    # 사다리(왼쪽 물속): 난간 2개 + 발판 3개
    for lx in (700, 800):
        stroke(prop.d, [(lx, 700), (lx, 980)], value=(60, 60, 64), alpha=200,
               width=3.0, wob=1.0, seed=862 + lx)
    for ly in (780, 860, 940):
        stroke(prop.d, [(700, ly), (800, ly)], value=(60, 60, 64), alpha=200,
               width=2.4, wob=0.8, seed=863 + ly, passes=1)
    # 접은 수건 + 고글(데크 오른쪽)
    towel = [(1620, 700), (1780, 700), (1780, 736), (1620, 736)]
    solid(prop, [towel])
    stroke(prop.d, towel + [towel[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=1.0, seed=866)
    for gx in (1660, 1720):
        gog = ellipse_poly(gx, 756, 16, 11, n=14)
        stroke(prop.d, gog + [gog[0]], value=(60, 60, 64), alpha=190, width=2.0,
               wob=0.8, seed=867 + gx, passes=1)
    # 다리: 데크 끝에 앉아 물에 담근 다리 (허벅지 앞으로, 정강이 아래로)
    _poly(legs, [(1240, 690), (1290, 700), (1200, 770), (1170, 740)], 870, 70, 70)
    _poly(legs, [(1165, 740), (1205, 770), (1195, 928), (1155, 928)], 872, 70, 70)
    _poly(legs, [(1290, 700), (1330, 706), (1270, 772), (1240, 748)], 874, 70, 70)
    _poly(legs, [(1235, 748), (1275, 772), (1268, 926), (1228, 926)], 876, 70, 70)
    # 물에 잠긴 발: 발끝을 왼쪽으로
    for fx0 in (1150, 1223):
        foot = [(fx0, 924), (fx0 + 42, 920), (fx0 + 46, 942), (fx0, 946)]
        solid(legs, [foot])
        stroke(legs.d, foot + [foot[0]], value=(44, 44, 48), alpha=210, width=2.2,
               wob=0.8, seed=877 + fx0)
    # 발밑 물결 + 포말
    for fx in (1150, 1250):
        arc = catmull([(fx - 50, 950), (fx - 18, 934), (fx + 18, 932), (fx + 50, 948)], 6)
        stroke(bg.d, arc, value=(80, 80, 84), alpha=165, width=2.0, wob=0.8,
               seed=878 + fx, passes=1)
    # 몸통: 곧은 상체, 어깨에 걸친 수건
    _poly(torso, [(1230, 500), (1370, 500), (1362, 700), (1238, 700)], 880, -40, 55)
    _fold(torso, 1270, 560, 1262, 680, 881)
    _fold(torso, 1330, 560, 1338, 680, 882)
    twl = [(1240, 505), (1360, 505), (1352, 545), (1248, 545)]
    solid(torso, [twl])
    stroke(torso.d, twl + [twl[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=0.8, seed=883)
    # 머리: 왼쪽(물 쪽)을 보는 옆모습 + 수영모
    dl.head_profile(head, 1300, 430, 52, 884, facing=-1)
    cap = [(1252, 392), (1348, 392), (1348, 420), (1330, 404), (1280, 396),
           (1256, 412)]
    solid(head, [cap])
    hatch(head.d, [cap], angle=80, spacing=6, value=(70, 70, 74), alpha=120,
          seed=886, dash=(10, 20, 6), width=1.6)
    stroke(head.d, catmull(cap, 8), value=(44, 44, 48), alpha=210, width=2.4,
           wob=1.0, seed=887)
    # 팔: 한 팔은 데크를 짚고, 한 팔은 무릎 위에
    dl.arm_tube(arm, [(1364, 518), (1420, 600), (1436, 690)],
                [(1392, 542), (1442, 620), (1456, 700)], 888)
    hand1 = [(1428, 688), (1460, 686), (1464, 712), (1434, 716)]
    solid(arm, [hand1])
    stroke(arm.d, hand1 + [hand1[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=890)
    dl.arm_tube(arm, [(1232, 518), (1192, 600), (1182, 668)],
                [(1260, 544), (1220, 622), (1208, 686)], 892)
    hand2 = [(1176, 664), (1206, 662), (1210, 688), (1182, 692)]
    solid(arm, [hand2])
    stroke(arm.d, hand2 + [hand2[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=894)
    return pl._custom_finish(L, new, bubble_c, brx, bry, trails, 0, 0)


# ------------------------------------------------------------------ 74 스트레칭
def _build_d_stretch(bubble_c, brx, bry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, 900, bottom=660)
    dl.sun(bg, 200, 160, 42, 901)
    dl.cloud_puff(bg, 420, 120, 110, 30, 902)
    dl.horizon(bg, 660, 903)
    dl.ground_hatch(bg, 905, 904)
    dl.tree_big(bg, 180, 890, 300, 905)
    dl.tree_big(bg, 1750, 890, 320, 906)
    for gx in (420, 620, 1500, 1680):
        dl.grass_tuft(bg, gx, 920, 1.0, 907 + gx)
    # 벤치
    dl.bench_wood(prop, 700, 760, 1260, 910)
    # 다리: 한 다리는 벤치 앞에 쭉 뻗고, 한 다리는 굽혀 발을 땅에
    _poly(legs, [(820, 700), (865, 738), (525, 748), (508, 706)], 912, 70, 70)
    _shoe(legs, [(462, 692), (545, 688), (550, 732), (468, 736)], 914)
    _poly(legs, [(880, 740), (920, 748), (940, 830), (912, 836)], 916, 70, 70)
    _poly(legs, [(912, 836), (940, 830), (952, 890), (922, 896)], 918, 70, 70)
    _shoe(legs, [(916, 884), (986, 880), (992, 910), (920, 916)], 920)
    _shadow(legs, 950, 922, 110, 922)
    # 몸통: 다리 쪽으로 살짝 숙이되 허리는 곧게, 양팔을 발끝 쪽으로 뻗음
    _poly(torso, [(800, 545), (930, 530), (952, 730), (838, 745)], 924, -40, 55)
    _fold(torso, 850, 600, 845, 700, 925)
    _fold(torso, 905, 600, 910, 700, 926)
    # 머리: 왼쪽(뻗은 다리 쪽)을 보는 옆모습 + 목 (몸통과 이어지게)
    dl.head_profile(head, 860, 460, 52, 928, facing=-1)
    neck = [(842, 500), (880, 500), (880, 548), (842, 548)]
    solid(head, [neck])
    stroke(head.d, [(842, 500), (842, 548)], value=(54, 54, 58), alpha=195,
           width=2.2, wob=1.0, seed=929, passes=1)
    stroke(head.d, [(880, 500), (880, 548)], value=(54, 54, 58), alpha=195,
           width=2.2, wob=1.0, seed=930, passes=1)
    # 팔: 두 팔 모두 뻗은 다리 발끝 쪽으로 길게
    dl.arm_tube(arm, [(812, 560), (700, 640), (560, 715)],
                [(832, 582), (720, 660), (582, 732)], 931)
    hand1 = ellipse_poly(566, 722, 18, 13, n=14)
    solid(arm, [hand1])
    stroke(arm.d, hand1 + [hand1[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=932)
    dl.arm_tube(arm, [(920, 555), (810, 630), (680, 705)],
                [(938, 578), (830, 652), (700, 722)], 934)
    hand2 = ellipse_poly(688, 712, 18, 13, n=14)
    solid(arm, [hand2])
    stroke(arm.d, hand2 + [hand2[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=936)
    return pl._custom_finish(L, new, bubble_c, brx, bry, trails, 0, 0)


# ------------------------------------------------------------------ 75 등산
def _build_d_hike(bubble_c, brx, bry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, 950, bottom=660)
    dl.sun(bg, 1700, 150, 40, 951)
    dl.cloud_puff(bg, 1300, 130, 110, 30, 952)
    # 먼 능선 2겹
    ridge1 = [(0, 660), (300, 580), (600, 630), (900, 570), (1200, 625), (1500, 580),
              (1920, 630), (1920, 660)]
    solid(bg, [ridge1])
    hatch(bg.d, [ridge1], angle=-40, spacing=12, value=(130, 130, 134), alpha=55,
          seed=953, dash=(16, 34, 8), width=1.5)
    stroke(bg.d, catmull(ridge1, 8), value=(70, 70, 74), alpha=170, width=2.2,
           wob=1.4, seed=954)
    ridge2 = [(0, 700), (400, 640), (800, 690), (1300, 640), (1920, 690), (1920, 700)]
    solid(bg, [ridge2])
    stroke(bg.d, catmull(ridge2, 8), value=(80, 80, 84), alpha=160, width=2.0,
           wob=1.2, seed=955)
    # 등산로: 왼쪽 아래에서 오른쪽 위로 오르는 길
    trail = [(300, 1080), (900, 1080), (1250, 905), (1050, 905)]
    hatch(bg.d, [trail], angle=3, spacing=34, value=(155, 155, 159), alpha=55,
          seed=956, dash=(14, 40, 26), width=1.4)
    stroke(bg.d, [(1050, 905), (300, 1080)], value=(120, 120, 124), alpha=90,
           width=1.6, wob=1.2, seed=957, passes=1)
    dl.ground_hatch(bg, 905, 958)
    # 소나무 2그루 + 바위
    for (tx, ty, th) in ((180, 880, 280), (1780, 880, 300)):
        trunk = [(tx - 10, ty), (tx - 6, ty - th * 0.45), (tx + 6, ty - th * 0.45),
                 (tx + 10, ty)]
        solid(bg, [trunk])
        stroke(bg.d, trunk + [trunk[0]], value=(46, 46, 50), alpha=215, width=2.4,
               wob=1.2, seed=959 + tx)
        for k, (cy, cw) in enumerate(((ty - th * 0.55, 70), (ty - th * 0.75, 55),
                                      (ty - th * 0.92, 38))):
            tri = [(tx - cw, cy + 40), (tx + cw, cy + 40), (tx, cy - 50)]
            solid(bg, [tri])
            stroke(bg.d, tri + [tri[0]], value=(60, 60, 64), alpha=195, width=2.2,
                   wob=1.2, seed=960 + tx + k)
    rock = [(1500, 905), (1560, 860), (1660, 855), (1720, 905)]
    solid(prop, [rock])
    stroke(prop.d, rock + [rock[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.4, seed=970)
    for gx in (420, 700, 1420, 1860):
        dl.grass_tuft(bg, gx, 930, 1.0, 971 + gx)
    # 다리: 한 발은 앞 바위 계단에, 한 발은 뒤에 — 걷는 보폭
    _poly(legs, [(1100, 700), (1145, 706), (1210, 800), (1180, 812)], 972, 70, 70)
    _poly(legs, [(1180, 812), (1210, 800), (1230, 868), (1198, 876)], 974, 70, 70)
    _shoe(legs, [(1192, 862), (1262, 856), (1268, 888), (1196, 894)], 976)
    _poly(legs, [(1050, 700), (1095, 706), (1010, 800), (982, 782)], 978, 70, 70)
    _poly(legs, [(982, 782), (1010, 800), (1000, 868), (970, 862)], 980, 70, 70)
    _shoe(legs, [(962, 850), (1030, 844), (1036, 874), (966, 882)], 982)
    _shadow(legs, 1100, 905, 120, 984)
    # 몸통: 등산 재킷, 곧은 상체 + 지퍼 + 주머니
    _poly(torso, [(1035, 500), (1165, 500), (1155, 705), (1045, 705)], 986, -40, 55)
    stroke(torso.d, [(1100, 510), (1100, 700)], value=(90, 90, 94), alpha=130,
           width=1.8, wob=0.8, seed=987, passes=1)
    _fold(torso, 1060, 560, 1055, 680, 988)
    _fold(torso, 1140, 560, 1145, 680, 989)
    for px in (1062, 1122):
        flap = [(px, 640), (px + 30, 640), (px + 30, 656), (px, 656)]
        stroke(torso.d, flap + [flap[0]], value=(80, 80, 84), alpha=160, width=1.8,
               wob=0.6, seed=990 + px, passes=1)
    # 배낭: 등 뒤를 덮는 둥근 배낭 + 말린 매트 + 어깨끈
    pack = [(1025, 515), (1175, 515), (1185, 650), (1015, 650)]
    solid(torso, [pack])
    hatch(torso.d, [pack], angle=70, spacing=9, value=(110, 110, 114), alpha=80,
          seed=992, dash=(12, 26, 6), width=1.4)
    stroke(torso.d, pack + [pack[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=993)
    stroke(torso.d, [(1025, 580), (1180, 580)], value=(80, 80, 84), alpha=150,
           width=1.8, wob=0.8, seed=994, passes=1)
    rollm = ellipse_poly(1100, 508, 55, 14, n=18)
    stroke(torso.d, rollm + [rollm[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=0.8, seed=995, passes=1)
    # 머리: 뒷모습 + 모자
    dl.hair_back(head, 1100, 430, 54, 996)
    hat = [(1050, 410), (1052, 384), (1100, 368), (1148, 384), (1150, 410)]
    solid(head, [hat])
    stroke(head.d, hat + [hat[0]], value=(44, 44, 48), alpha=215, width=2.4,
           wob=1.0, seed=998)
    brim = [(1038, 410), (1162, 410), (1162, 422), (1038, 422)]
    solid(head, [brim])
    stroke(head.d, brim + [brim[0]], value=(44, 44, 48), alpha=210, width=2.2,
           wob=0.8, seed=999)
    dl.neck_collar(head, 1100, 482, 1000, collar=False)
    # 오른팔: 지팡이를 짚고 / 왼팔: 뒤로 흔들림
    dl.arm_tube(arm, [(1162, 515), (1215, 600), (1235, 690)],
                [(1182, 535), (1233, 618), (1251, 700)], 1002)
    hand1 = [(1228, 686), (1260, 684), (1264, 710), (1234, 714)]
    solid(arm, [hand1])
    stroke(arm.d, hand1 + [hand1[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=1004)
    stick = [(1246, 700), (1300, 905)]
    stroke(handprop.d, stick, value=(60, 60, 64), alpha=210, width=3.0, wob=1.0,
           seed=1005)
    stroke(handprop.d, [(1246, 700), (1262, 716)], value=(60, 60, 64), alpha=200,
           width=2.4, wob=0.8, seed=1006, passes=1)
    dl.arm_tube(arm, [(1040, 515), (990, 600), (975, 680)],
                [(1060, 535), (1010, 618), (995, 694)], 1008)
    hand2 = [(968, 676), (1000, 674), (1004, 700), (974, 704)]
    solid(arm, [hand2])
    stroke(arm.d, hand2 + [hand2[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=1010)
    return pl._custom_finish(L, new, bubble_c, brx, bry, trails, 0, 0)


# ------------------------------------------------------------------ 76 스케이트보드
def _build_d_skateboard(bubble_c, brx, bry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, 1100, bottom=660)
    dl.sun(bg, 1700, 140, 40, 1101)
    dl.cloud_puff(bg, 1400, 110, 100, 28, 1102)
    # 오른쪽 건물 2채 (말풍선 반대쪽) + 왼쪽 낮은 담
    for (bx0, bx1, by0) in ((1300, 1520, 380), (1560, 1820, 320)):
        bld = [(bx0, by0), (bx1, by0), (bx1, 700), (bx0, 700)]
        solid(bg, [bld])
        stroke(bg.d, bld + [bld[0]], value=(60, 60, 64), alpha=190, width=2.4,
               wob=1.2, seed=1103 + bx0)
        for wy in (by0 + 60, by0 + 150, by0 + 240):
            for wx in range(bx0 + 30, bx1 - 30, 70):
                win = [(wx, wy), (wx + 36, wy), (wx + 36, wy + 44), (wx, wy + 44)]
                stroke(bg.d, win + [win[0]], value=(100, 100, 104), alpha=150,
                       width=1.6, wob=0.8, seed=1104 + wx + wy, passes=1)
    fence = [(60, 640), (700, 640), (700, 700), (60, 700)]
    solid(bg, [fence])
    stroke(bg.d, fence + [fence[0]], value=(70, 70, 74), alpha=180, width=2.2,
           wob=1.0, seed=1105)
    for fx in range(100, 700, 60):
        stroke(bg.d, [(fx, 640), (fx, 700)], value=(90, 90, 94), alpha=140,
               width=1.6, wob=0.6, seed=1106 + fx, passes=1)
    # 보도 + 차도 경계
    dl.horizon(bg, 700, 1107)
    stroke(bg.d, [(0, 900), (1920, 900)], value=(120, 120, 124), alpha=90,
           width=2.0, wob=1.2, seed=1108, passes=1)
    dl.ground_hatch(bg, 905, 1109)
    # 속도선 (인물 뒤쪽, 왼쪽)
    _speed(bg, [(540, 500, 160), (480, 600, 190), (560, 700, 150)], 1110)
    # 보드: 살짝 기울어진 데크 + 바퀴 2개
    deck = [(820, 862), (1130, 850), (1136, 868), (826, 880)]
    solid(prop, [deck])
    stroke(prop.d, deck + [deck[0]], value=(40, 40, 44), alpha=225, width=3.0,
           wob=1.2, seed=1112)
    for wx, wy in ((880, 884), (1070, 874)):
        wh = ellipse_poly(wx, wy, 12, 12, n=16)
        stroke(prop.d, wh + [wh[0]], value=(50, 50, 54), alpha=205, width=2.2,
               wob=0.8, seed=1113 + wx, passes=1)
    _shadow(prop, 980, 905, 120, 1115)
    # 다리: 무릎 살짝 굽힌 채 보드 위 — 앞발 앞, 뒷발 뒤
    _poly(legs, [(940, 700), (980, 706), (950, 800), (918, 796)], 1116, 70, 70)
    _poly(legs, [(918, 796), (950, 800), (930, 852), (898, 850)], 1118, 70, 70)
    _shoe(legs, [(888, 838), (958, 834), (964, 862), (892, 866)], 1120)
    _poly(legs, [(1000, 700), (1040, 706), (1080, 796), (1050, 806)], 1122, 70, 70)
    _poly(legs, [(1050, 806), (1080, 796), (1092, 848), (1060, 852)], 1124, 70, 70)
    _shoe(legs, [(1052, 838), (1122, 832), (1128, 860), (1056, 866)], 1126)
    # 몸통: 곧은 상체, 후드티 + 주머니
    _poly(torso, [(930, 510), (1055, 505), (1048, 705), (938, 705)], 1128, -40, 55)
    _fold(torso, 960, 570, 955, 680, 1129)
    _fold(torso, 1020, 570, 1025, 680, 1130)
    pocket = [(960, 640), (1020, 640), (1020, 680), (960, 680)]
    stroke(torso.d, pocket + [pocket[0]], value=(80, 80, 84), alpha=160, width=1.8,
           wob=0.6, seed=1131, passes=1)
    hood = [(955, 512), (1020, 512), (1012, 540), (963, 540)]
    solid(torso, [hood])
    stroke(torso.d, hood + [hood[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=1132)
    # 머리: 오른쪽을 보는 옆모습 + 캡
    dl.head_profile(head, 990, 440, 52, 1134, facing=1)
    cap = [(945, 412), (950, 384), (990, 372), (1030, 384), (1035, 412)]
    solid(head, [cap])
    stroke(head.d, cap + [cap[0]], value=(44, 44, 48), alpha=210, width=2.4,
           wob=1.0, seed=1136)
    stroke(head.d, [(1030, 404), (1056, 410)], value=(44, 44, 48), alpha=210,
           width=2.4, wob=0.6, seed=1137, passes=1)
    # 팔: 균형 잡으려 양쪽으로 벌림
    dl.arm_tube(arm, [(1048, 525), (1130, 500), (1190, 470)],
                [(1066, 548), (1144, 522), (1198, 492)], 1138)
    hand1 = ellipse_poly(1208, 472, 18, 14, n=14)
    solid(arm, [hand1])
    stroke(arm.d, hand1 + [hand1[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=1140)
    dl.arm_tube(arm, [(938, 525), (862, 505), (806, 480)],
                [(956, 548), (876, 528), (820, 502)], 1142)
    hand2 = ellipse_poly(812, 482, 18, 14, n=14)
    solid(arm, [hand2])
    stroke(arm.d, hand2 + [hand2[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=1144)
    return pl._custom_finish(L, new, bubble_c, brx, bry, trails, 0, 0)


# ------------------------------------------------------------------ 77 태극권
def _build_d_taiji(bubble_c, brx, bry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, 1200, bottom=660)
    dl.sun(bg, 550, 150, 40, 1201)
    dl.cloud_puff(bg, 300, 130, 110, 30, 1202)
    dl.horizon(bg, 660, 1203)
    dl.ground_hatch(bg, 905, 1204)
    # 왼쪽 큰 나무 + 오른쪽 연못
    dl.tree_big(bg, 240, 890, 380, 1205)
    pond = [(1400, 880), (1920, 880), (1920, 1080), (1400, 1080)]
    solid(bg, [pond])
    hatch(bg.d, [pond], angle=3, spacing=26, value=(140, 140, 144), alpha=60,
          seed=1206, dash=(16, 36, 10), width=1.4)
    stroke(bg.d, catmull([(1400, 880), (1550, 860), (1750, 880), (1920, 865)], 8),
           value=(90, 90, 94), alpha=150, width=2.0, wob=1.2, seed=1207)
    dl.waves(bg, 1208, [(940, 3), (1000, 3)], x0=1450, x1=1900)
    for gx in (420, 620, 1300):
        dl.grass_tuft(bg, gx, 920, 1.0, 1209 + gx)
    # 발밑 돌 원
    circ = ellipse_poly(1000, 895, 220, 26, n=28)
    stroke(bg.d, circ + [circ[0]], value=(100, 100, 104), alpha=140, width=1.8,
           wob=1.2, seed=1211, passes=1)
    # 다리: 앞다리 굽히고 뒷다리 쭉 편 궁보
    _poly(legs, [(1010, 700), (1052, 706), (1120, 800), (1090, 814)], 1212, 70, 70)
    _poly(legs, [(1090, 814), (1120, 800), (1140, 872), (1108, 880)], 1214, 70, 70)
    _shoe(legs, [(1102, 866), (1172, 860), (1178, 890), (1106, 896)], 1216)
    _poly(legs, [(950, 700), (992, 706), (880, 830), (850, 806)], 1218, 70, 70)
    _poly(legs, [(850, 806), (880, 830), (840, 880), (810, 866)], 1220, 70, 70)
    _shoe(legs, [(802, 852), (872, 846), (878, 876), (806, 882)], 1222)
    _shadow(legs, 1000, 900, 130, 1224)
    # 몸통: 곧은 상체, 느슨한 태극복 + 허리띠
    _poly(torso, [(930, 500), (1070, 500), (1060, 705), (940, 705)], 1226, -40, 55)
    _fold(torso, 960, 560, 955, 680, 1227)
    _fold(torso, 1035, 560, 1040, 680, 1228)
    sash = [(938, 640), (1062, 640), (1062, 658), (938, 658)]
    solid(torso, [sash])
    stroke(torso.d, sash + [sash[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=1229)
    stroke(torso.d, [(1062, 640), (1090, 632), (1092, 654)], value=(70, 70, 74),
           alpha=170, width=1.8, wob=0.8, seed=1230, passes=1)
    # 머리: 오른쪽을 보는 옆모습
    dl.head_profile(head, 1000, 430, 52, 1232, facing=1)
    dl.neck_collar(head, 1000, 482, 1234, collar=False)
    # 팔: 천천히 원을 그리는 두 팔 — 한 팔은 위로 둥글게, 한 팔은 아래로
    dl.arm_tube(arm, [(1058, 515), (1130, 490), (1162, 445)],
                [(1076, 538), (1146, 512), (1176, 465)], 1236)
    hand1 = ellipse_poly(1168, 452, 18, 14, n=14)
    solid(arm, [hand1])
    stroke(arm.d, hand1 + [hand1[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=1238)
    dl.arm_tube(arm, [(942, 515), (880, 570), (860, 640)],
                [(960, 538), (900, 592), (880, 656)], 1240)
    hand2 = ellipse_poly(866, 648, 18, 14, n=14)
    solid(arm, [hand2])
    stroke(arm.d, hand2 + [hand2[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=1242)
    # 팔 궤적: 옅은 원호 (느린 움직임)
    arc = catmull([(1162, 445), (1230, 520), (1220, 610), (1160, 660)], 8)
    stroke(front.d, arc, value=(120, 120, 124), alpha=90, width=1.6, wob=1.0,
           seed=1244, passes=1)
    return pl._custom_finish(L, new, bubble_c, brx, bry, trails, 0, 0)


# ------------------------------------------------------------------ 78 낮잠
def _build_d_nap(bubble_c, brx, bry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 실내: 벽선 + 바닥 + 왼쪽 창문(햇살 + 커튼)
    stroke(d, [(60, 620), (1860, 620)], value=(150, 150, 154), alpha=60, width=1.4,
           wob=1.2, seed=1300, passes=1)
    hatch(d, [[(0, 940), (1920, 940), (1920, 1080), (0, 1080)]], angle=3, spacing=36,
          value=(158, 158, 162), alpha=50, seed=1301, dash=(14, 40, 26), width=1.4)
    win = [(150, 180), (500, 180), (500, 500), (150, 500)]
    solid(bg, [win])
    stroke(d, win + [win[0]], value=(46, 46, 50), alpha=215, width=2.6, wob=1.2, seed=1302)
    stroke(d, [(325, 180), (325, 500)], value=(70, 70, 74), alpha=180, width=2.0,
           wob=0.8, seed=1303, passes=1)
    dl.sun(bg, 235, 280, 32, 1304)
    for cx0 in (130, 480):
        curt = [(cx0, 170), (cx0 + 40, 170), (cx0 + 46, 510), (cx0 - 6, 510)]
        solid(bg, [curt])
        hatch(d, [curt], angle=80, spacing=8, value=(120, 120, 124), alpha=80,
              seed=1305 + cx0, dash=(12, 26, 6), width=1.4)
        stroke(d, curt + [curt[0]], value=(60, 60, 64), alpha=190, width=2.0,
               wob=1.0, seed=1306 + cx0)
    # 소파: 긴 소파, 등받이 + 팔걸이 + 쿠션 2개
    sofa_back = [(350, 640), (1650, 640), (1650, 780), (350, 780)]
    solid(prop, [sofa_back])
    stroke(prop.d, sofa_back + [sofa_back[0]], value=(44, 44, 48), alpha=225,
           width=3.0, wob=1.4, seed=1310)
    hatch(prop.d, [sofa_back], angle=-40, spacing=12, value=(132, 132, 136),
          alpha=55, seed=1311, dash=(16, 34, 8), width=1.5)
    for ax0 in (350, 1560):
        armr = [(ax0, 700), (ax0 + 90, 700), (ax0 + 90, 860), (ax0, 860)]
        solid(prop, [armr])
        stroke(prop.d, armr + [armr[0]], value=(44, 44, 48), alpha=220, width=2.6,
               wob=1.2, seed=1312 + ax0)
    seat = [(440, 780), (1560, 780), (1560, 860), (440, 860)]
    solid(prop, [seat])
    stroke(prop.d, seat + [seat[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=1314)
    for cx0 in (700, 1150):
        cush = [(cx0, 690), (cx0 + 180, 690), (cx0 + 180, 780), (cx0, 780)]
        stroke(prop.d, cush + [cush[0]], value=(80, 80, 84), alpha=160, width=1.8,
               wob=1.0, seed=1315 + cx0, passes=1)
    for lx in (480, 1520):
        stroke(prop.d, [(lx, 860), (lx - 6, 940)], value=(48, 48, 52), alpha=208,
               width=2.4, wob=1.2, seed=1316 + lx)
    # 베개: 머리 아래
    pillow = ellipse_poly(620, 768, 78, 26, n=20)
    solid(prop, [pillow])
    stroke(prop.d, pillow + [pillow[0]], value=(60, 60, 64), alpha=190, width=2.2,
           wob=1.0, seed=1317)
    # 눕는 몸: 어깨→엉덩이 긴 몸통 + 담요 덮인 다리 + 발 볼록
    _poly(torso, [(700, 700), (1120, 700), (1140, 775), (700, 780)], 1318, -40, 55)
    _fold(torso, 800, 720, 800, 765, 1319)
    _fold(torso, 980, 720, 980, 770, 1320)
    blanket = [(1100, 700), (1520, 700), (1540, 780), (1100, 780)]
    _poly(torso, blanket, 1322, 70, 60)
    for bx in (1200, 1320, 1440):
        _fold(torso, bx, 715, bx + 10, 765, 1323 + bx)
    feet = [(1520, 700), (1560, 700), (1560, 780), (1520, 780)]
    solid(torso, [feet])
    stroke(torso.d, feet + [feet[0]], value=(44, 44, 48), alpha=210, width=2.4,
           wob=1.0, seed=1325)
    # 머리: 옆으로 누운 머리 — 가로 타원 + 머리카락 + 감은 눈
    skull = ellipse_poly(620, 725, 56, 42, n=24)
    solid(head, [skull])
    stroke(head.d, skull + [skull[0]], value=(40, 40, 44), alpha=225, width=3.0,
           wob=1.2, seed=1326)
    hairm = [(566, 706), (586, 672), (626, 664), (656, 684), (648, 700),
             (612, 708), (580, 712)]
    solid(head, [hairm])
    hatch(head.d, [hairm], angle=80, spacing=6, value=(70, 70, 74), alpha=120,
          seed=1327, dash=(10, 20, 6), width=1.6)
    stroke(head.d, catmull(hairm, 8), value=(40, 40, 44), alpha=220, width=2.6,
           wob=1.0, seed=1328)
    stroke(head.d, catmull([(640, 706), (652, 712), (664, 706)], 5),
           value=(48, 48, 52), alpha=215, width=2.3, wob=0.7, seed=1329)
    stroke(head.d, [(668, 736), (680, 736)], value=(84, 84, 88), alpha=165,
           width=1.7, wob=0.5, seed=1330, passes=1)
    # 팔: 한 팔은 머리 뒤로 베고, 한 팔은 배 위에
    dl.arm_tube(arm, [(700, 728), (640, 712), (580, 706)],
                [(716, 748), (652, 732), (596, 724)], 1332)
    hand1 = ellipse_poly(566, 712, 18, 13, n=14)
    solid(arm, [hand1])
    stroke(arm.d, hand1 + [hand1[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=1334)
    dl.arm_tube(arm, [(760, 730), (880, 760), (960, 752)],
                [(776, 750), (892, 778), (968, 770)], 1336)
    hand2 = ellipse_poly(972, 754, 18, 13, n=14)
    solid(arm, [hand2])
    stroke(arm.d, hand2 + [hand2[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=1338)
    # 바닥: 책 + 슬리퍼 / 오른쪽 작은 탁자 + 찻잔
    book = [(500, 960), (620, 960), (620, 990), (500, 990)]
    solid(prop, [book])
    stroke(prop.d, book + [book[0]], value=(52, 52, 56), alpha=200, width=2.0,
           wob=0.8, seed=1340)
    for sx in (700, 780):
        slip = ellipse_poly(sx, 985, 34, 12, n=16)
        stroke(prop.d, slip + [slip[0]], value=(70, 70, 74), alpha=180, width=2.0,
               wob=0.8, seed=1341 + sx, passes=1)
    table = [(1700, 830), (1880, 830), (1880, 850), (1700, 850)]
    solid(prop, [table])
    stroke(prop.d, table + [table[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=1344)
    stroke(prop.d, [(1730, 850), (1730, 950)], value=(48, 48, 52), alpha=205,
           width=2.4, wob=1.0, seed=1345)
    stroke(prop.d, [(1830, 850), (1830, 950)], value=(48, 48, 52), alpha=205,
           width=2.4, wob=1.0, seed=1346)
    cup = [(1760, 800), (1800, 800), (1796, 830), (1764, 830)]
    solid(prop, [cup])
    stroke(prop.d, cup + [cup[0]], value=(52, 52, 56), alpha=200, width=2.0,
           wob=0.8, seed=1346)
    return pl._custom_finish(L, new, bubble_c, brx, bry, trails, 0, 0)


# ------------------------------------------------------------------ 79 개 산책
def _build_d_walk_dog(bubble_c, brx, bry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, 1400, bottom=660)
    dl.sun(bg, 1700, 150, 42, 1401)
    dl.cloud_puff(bg, 1200, 120, 110, 30, 1402)
    dl.horizon(bg, 660, 1403)
    # 오솔길
    path = [(500, 1080), (1600, 1080), (1350, 905), (750, 905)]
    hatch(bg.d, [path], angle=3, spacing=34, value=(155, 155, 159), alpha=55,
          seed=1404, dash=(14, 40, 26), width=1.4)
    stroke(bg.d, [(750, 905), (500, 1080)], value=(120, 120, 124), alpha=90,
           width=1.6, wob=1.2, seed=1405, passes=1)
    stroke(bg.d, [(1350, 905), (1600, 1080)], value=(120, 120, 124), alpha=90,
           width=1.6, wob=1.2, seed=1406, passes=1)
    dl.ground_hatch(bg, 905, 1407)
    dl.tree_big(bg, 180, 890, 300, 1408)
    dl.tree_big(bg, 1780, 890, 320, 1409)
    for gx in (420, 620, 1560, 1680):
        dl.grass_tuft(bg, gx, 920, 1.0, 1410 + gx)
    # 개: 둥근 몸통 + 머리 + 귀 + 꼬리 + 다리 4개 + 점박이
    dog_body = [(1330, 772), (1400, 752), (1470, 758), (1492, 788), (1470, 816),
                (1350, 820)]
    _poly(prop, dog_body, 1412, 70, 70)
    dog_head = ellipse_poly(1495, 735, 36, 32, n=22)
    solid(prop, [dog_head])
    stroke(prop.d, dog_head + [dog_head[0]], value=(40, 40, 44), alpha=222,
           width=2.8, wob=1.2, seed=1414)
    snout = [(1522, 726), (1550, 732), (1544, 748), (1524, 746)]
    solid(prop, [snout])
    stroke(prop.d, snout + [snout[0]], value=(48, 48, 52), alpha=210, width=2.2,
           wob=1.0, seed=1415)
    nose = ellipse_poly(1548, 736, 6, 5, n=10)
    stroke(prop.d, nose + [nose[0]], value=(40, 40, 44), alpha=210, width=2.0,
           wob=0.5, seed=1416, passes=1)
    ear = [(1472, 706), (1492, 698), (1498, 726), (1478, 728)]
    solid(prop, [ear])
    stroke(prop.d, ear + [ear[0]], value=(48, 48, 52), alpha=210, width=2.2,
           wob=1.0, seed=1417)
    stroke(prop.d, catmull([(1482, 728), (1490, 732), (1500, 728)], 5),
           value=(48, 48, 52), alpha=215, width=2.3, wob=0.7, seed=1418)
    tail = catmull([(1335, 772), (1302, 745), (1282, 718)], 8)
    stroke(prop.d, tail, value=(44, 44, 48), alpha=215, width=3.5, wob=1.2,
           seed=1419)
    for lx in (1360, 1400, 1440, 1470):
        legp = [(lx - 6, 815), (lx + 6, 815), (lx + 4, 880), (lx - 8, 880)]
        solid(prop, [legp])
        stroke(prop.d, legp + [legp[0]], value=(48, 48, 52), alpha=210,
               width=2.2, wob=1.0, seed=1420 + lx)
    spot = ellipse_poly(1410, 785, 22, 16, n=14)
    hatch(prop.d, [spot], angle=62, spacing=4, value=(60, 60, 64), alpha=150,
          seed=1425, width=2.0)
    collar = [(1478, 762), (1500, 756), (1504, 772), (1482, 778)]
    solid(prop, [collar])
    stroke(prop.d, collar + [collar[0]], value=(52, 52, 56), alpha=200, width=2.0,
           wob=0.8, seed=1426)
    _shadow(prop, 1410, 890, 90, 1427)
    # 다리: 걷는 보폭, 곧은 상체 기준
    _poly(legs, [(990, 700), (1032, 706), (1090, 800), (1060, 812)], 1428, 70, 70)
    _poly(legs, [(1060, 812), (1090, 800), (1100, 868), (1068, 876)], 1430, 70, 70)
    _shoe(legs, [(1062, 862), (1132, 856), (1138, 886), (1066, 892)], 1432)
    _poly(legs, [(940, 700), (982, 706), (910, 800), (882, 782)], 1434, 70, 70)
    _poly(legs, [(882, 782), (910, 800), (900, 868), (870, 862)], 1436, 70, 70)
    _shoe(legs, [(862, 850), (930, 844), (936, 874), (866, 882)], 1438)
    _shadow(legs, 1000, 900, 120, 1440)
    # 몸통: 긴 코트, 곧은 상체
    dl.coat_long(torso, 930, 505, 1065, 715, 1442, belt=True)
    dl.neck_collar(torso, 1000, 500, 1444, collar=True)
    # 머리: 오른쪽을 보는 옆모습 + 목도리
    dl.head_profile(head, 1000, 430, 52, 1446, facing=1)
    dl.scarf(arm, 1000, 490, 1448, direction=-1)
    # 팔: 오른팔은 목줄을 잡고 앞으로, 왼팔은 뒤로
    dl.arm_tube(arm, [(1055, 520), (1130, 580), (1180, 640)],
                [(1073, 542), (1146, 602), (1192, 660)], 1450)
    hand1 = [(1174, 634), (1206, 630), (1212, 656), (1182, 660)]
    solid(arm, [hand1])
    stroke(arm.d, hand1 + [hand1[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=1452)
    dl.arm_tube(arm, [(938, 520), (880, 590), (862, 660)],
                [(956, 542), (900, 610), (882, 674)], 1454)
    hand2 = [(854, 654), (886, 650), (892, 676), (862, 680)]
    solid(arm, [hand2])
    stroke(arm.d, hand2 + [hand2[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=1456)
    # 목줄: 손에서 개 목까지
    leash = catmull([(1195, 648), (1300, 700), (1400, 740), (1485, 762)], 10)
    stroke(handprop.d, leash, value=(52, 52, 56), alpha=210, width=2.4, wob=1.0,
           seed=1458)
    return pl._custom_finish(L, new, bubble_c, brx, bry, trails, 0, 0)


# ------------------------------------------------------------------ 80 점프
def _build_d_jump(bubble_c, brx, bry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, 1500, bottom=660)
    dl.sun(bg, 1700, 150, 42, 1501)
    dl.cloud_puff(bg, 1450, 100, 90, 26, 1503)
    for gx, gy, gs in ((350, 200, 13), (600, 150, 11), (1550, 260, 12)):
        dl.gull(bg, gx, gy, gs, 1504 + gx)
    dl.horizon(bg, 660, 1505)
    dl.ground_hatch(bg, 900, 1506)
    for gx in (200, 420, 1500, 1720):
        dl.grass_tuft(bg, gx, 920, 1.1, 1507 + gx)
    # 꽃 몇 송이
    for fx, fy in ((300, 940), (600, 960), (1400, 950), (1650, 940)):
        dot = ellipse_poly(fx, fy, 8, 8, n=12)
        stroke(bg.d, dot + [dot[0]], value=(80, 80, 84), alpha=170, width=1.8,
               wob=0.6, seed=1508 + fx, passes=1)
        stroke(bg.d, [(fx, fy + 8), (fx, fy + 26)], value=(90, 90, 94), alpha=150,
               width=1.6, wob=0.6, seed=1509 + fx, passes=1)
    # 그림자: 땅에 작게 (공중에 뜬 상태)
    _shadow(bg, 950, 905, 90, 1510)
    # 다리: 한 다리는 무릎 들어 올리고, 한 다리는 아래로 굽힘 (공중)
    _poly(legs, [(930, 610), (972, 618), (1010, 690), (982, 706)], 1512, 70, 70)
    _poly(legs, [(982, 706), (1010, 690), (975, 765), (945, 752)], 1514, 70, 70)
    _shoe(legs, [(938, 745), (995, 738), (1000, 765), (942, 772)], 1516)
    _poly(legs, [(870, 610), (912, 618), (855, 695), (828, 680)], 1518, 70, 70)
    _poly(legs, [(828, 680), (855, 695), (838, 762), (808, 752)], 1520, 70, 70)
    _shoe(legs, [(800, 742), (855, 735), (860, 762), (805, 770)], 1522)
    # 몸통: 곧은 상체, 반팔 셔츠 + 반바지
    _poly(torso, [(860, 440), (985, 435), (995, 615), (855, 620)], 1524, -40, 55)
    stroke(torso.d, [(920, 450), (922, 610)], value=(90, 90, 94), alpha=130,
           width=1.8, wob=0.8, seed=1525, passes=1)
    _fold(torso, 880, 500, 875, 580, 1526)
    _fold(torso, 960, 500, 965, 580, 1527)
    shorts = [(855, 612), (995, 612), (990, 668), (940, 668), (932, 628),
              (922, 668), (860, 668)]
    _poly(torso, shorts, 1528, 70, 70)
    # 머리: 오른쪽 위를 보는 옆모습
    dl.head_profile(head, 950, 370, 52, 1530, facing=1)
    # 팔: 오른팔은 위로 활짝, 왼팔은 가슴 쪽으로 굽힘 (말풍선과 안 겹치게)
    dl.arm_tube(arm, [(980, 450), (1050, 380), (1090, 300)],
                [(998, 472), (1066, 402), (1104, 322)], 1532)
    hand1 = [(1084, 288), (1114, 272), (1128, 292), (1106, 310)]
    solid(arm, [hand1])
    stroke(arm.d, hand1 + [hand1[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=1534)
    dl.arm_tube(arm, [(868, 450), (810, 510), (828, 575)],
                [(886, 472), (830, 532), (848, 592)], 1536)
    hand2 = ellipse_poly(838, 585, 18, 14, n=14)
    solid(arm, [hand2])
    stroke(arm.d, hand2 + [hand2[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=1538)
    # 속도선: 발 아래로 짧게 (뛰어오른 느낌)
    _speed(front, [(860, 800, 120), (1000, 820, 130), (920, 850, 110)], 1540)
    return pl._custom_finish(L, new, bubble_c, brx, bry, trails, 0, 0)


# ------------------------------------------------------------------ 등록 ----
CUSTOM_BUILDERS = {
    "d_running": _build_d_running,
    "d_yoga": _build_d_yoga,
    "d_swim": _build_d_swim,
    "d_stretch": _build_d_stretch,
    "d_hike": _build_d_hike,
    "d_skateboard": _build_d_skateboard,
    "d_taiji": _build_d_taiji,
    "d_nap": _build_d_nap,
    "d_walk_dog": _build_d_walk_dog,
    "d_jump": _build_d_jump,
}

BUBBLE = {
    "running": {"bubble": (480.0, 250.0), "rx": 400.0, "ry": 190.0, "head": (980, 470)},
    "yoga": {"bubble": (1450.0, 270.0), "rx": 400.0, "ry": 190.0, "head": (950, 470)},
    "swim": {"bubble": (520.0, 280.0), "rx": 420.0, "ry": 200.0, "head": (1300, 430)},
    "stretch": {"bubble": (1450.0, 270.0), "rx": 400.0, "ry": 190.0, "head": (860, 460)},
    "hike": {"bubble": (480.0, 260.0), "rx": 400.0, "ry": 190.0, "head": (1100, 430)},
    "skateboard": {"bubble": (480.0, 260.0), "rx": 400.0, "ry": 190.0, "head": (990, 440)},
    "taiji": {"bubble": (1450.0, 270.0), "rx": 400.0, "ry": 190.0, "head": (1000, 430)},
    "nap": {"bubble": (1400.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (620, 725)},
    "walk_dog": {"bubble": (480.0, 260.0), "rx": 400.0, "ry": 190.0, "head": (1000, 430)},
    "jump": {"bubble": (480.0, 240.0), "rx": 400.0, "ry": 180.0, "head": (950, 370)},
}
