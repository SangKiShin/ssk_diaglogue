#!/usr/bin/env python3
"""101~110번 세밀화 빌더 (음악·연습).

등대 데모 스타일: 원본 미니멀 선 스타일을 버리고 목탄화 질감만 유지해
세밀하게 다시 그린다. 각 씬은 처음부터 새로 그린 맞춤 구성이다.
인물은 절대좌표로 그리고 _custom_finish에는 dx=dy=0을 넘긴다.
레이어: bg=배경, prop=가구·소품, legs/torso/head/arm=인물,
handprop=손에 든 것·기타, front=전경 디테일(음표·관객석 등).
"""
import math
import random

import pose_lib as pl
import detail_lib as dl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid

INK = (40, 40, 44)
MID = (70, 70, 74)
SOFT = (110, 110, 114)


def _outl(ly, poly, seed, value=INK, alpha=222, width=3.0, wob=1.2, smooth=False):
    """닫힌 다각형 윤곽선."""
    pts = catmull(poly + [poly[0]], 8) if smooth else poly + [poly[0]]
    stroke(ly.d, pts, value=value, alpha=alpha, width=width, wob=wob, seed=seed)


def _fill(ly, poly, seed, hatch_angle=None, hatch_alpha=55, smooth=False):
    """실루엣 채움 + (선택) 한 방향 옅은 해칭 + 윤곽선."""
    solid(ly, [poly])
    if hatch_angle is not None:
        hatch(ly.d, [poly], angle=hatch_angle, spacing=12,
              value=(132, 132, 136), alpha=hatch_alpha, seed=seed + 1,
              dash=(16, 34, 8), width=1.5)
    _outl(ly, poly, seed + 2, smooth=smooth)


def _note(ly, x, y, s, seed):
    """음표 한 개: 기울어진 타원 머리 + 줄기 + 깃발. (x, y)는 머리 중심,
    s는 배율(머리 가로 반지름 15*s, 줄기 길이 72*s)."""
    d = ly.d
    head = ellipse_poly(x, y, 15 * s, 11 * s, n=20, rot=-0.35)
    solid(ly, [head])
    _outl(ly, head, seed, width=2.2)
    sx = x + 13 * s
    stroke(d, [(sx, y - 2 * s), (sx, y - 72 * s)], value=INK, alpha=218,
           width=2.6, wob=0.7, seed=seed + 1, passes=1)
    flag = [(sx, y - 72 * s), (sx + 24 * s, y - 60 * s),
            (sx + 19 * s, y - 38 * s), (sx, y - 28 * s)]
    solid(ly, [flag])
    _outl(ly, flag, seed + 2, width=2.0, smooth=True)


def _shadow(ly, cx, cy, rw, seed):
    """바닥 그림자 타원."""
    sh = ellipse_poly(cx, cy, rw, 15, n=26)
    fill_ink(ly.d, [sh], angle=3, value=(110, 110, 114), alpha=58, seed=seed,
             spacing=3.2, width=2.0)


def _room(ly, seed, wall_y=650):
    """실내 기본: 옅은 벽 해칭 + 벽/바닥 경계선 + 걸레받이 + 바닥 해칭."""
    dl.sky_day(ly, seed, bottom=wall_y)
    stroke(ly.d, [(50, wall_y), (1870, wall_y)], value=(150, 150, 154),
           alpha=62, width=1.5, wob=1.2, seed=seed + 3, passes=1)
    stroke(ly.d, [(50, wall_y + 22), (1870, wall_y + 22)], value=(160, 160, 164),
           alpha=42, width=1.3, wob=1.0, seed=seed + 4, passes=1)
    dl.ground_hatch(ly, wall_y + 190, seed + 5)


def _rug(ly, cx, cy, rw, seed):
    """러그: 겹타원 + 짧은 술."""
    outer = ellipse_poly(cx, cy, rw, 42, n=36)
    solid(ly, [outer])
    hatch(ly.d, [outer], angle=4, spacing=16, value=(140, 140, 144), alpha=42,
          seed=seed, dash=(16, 36, 10), width=1.4)
    _outl(ly, outer, seed + 1, value=MID, alpha=175, width=2.2)
    inner = ellipse_poly(cx, cy, rw - 46, 30, n=32)
    stroke(ly.d, inner + [inner[0]], value=SOFT, alpha=130, width=1.7,
           wob=1.0, seed=seed + 2, passes=1)


def _hand(ly, cx, cy, seed, w=27, h=20):
    """단순한 손 덩어리."""
    poly = [(cx - w, cy - h // 2), (cx - w // 3, cy - h), (cx + w // 2, cy - h),
            (cx + w, cy - h // 3), (cx + w - 4, cy + h // 2),
            (cx - w // 3, cy + h), (cx - w, cy + h // 2)]
    solid(ly, [poly])
    _outl(ly, poly, seed, width=2.5)


def _staff_lines(d, x0, x1, y_top, seed, gap=8, slope=0.0, alpha=140):
    """오선 5줄."""
    for k in range(5):
        yy = y_top + k * gap
        stroke(d, [(x0, yy), (x1, yy + slope)], value=(96, 96, 100),
               alpha=alpha, width=1.3, wob=0.4, seed=seed + k, passes=1, step=4)


def _note_dots(d, pts, seed, s=1.0):
    """악보 위 음표 머리 점들."""
    for i, (nx, ny) in enumerate(pts):
        dot = ellipse_poly(nx, ny, 6 * s, 4.5 * s, n=12, rot=-0.3)
        solid_pts = dot
        stroke(d, solid_pts + [solid_pts[0]], value=(58, 58, 62), alpha=205,
               width=1.7, wob=0.4, seed=seed + i * 3, passes=1, step=4)
        stroke(d, [(nx + 5 * s, ny - 2), (nx + 5 * s, ny - 26 * s)],
               value=(70, 70, 74), alpha=175, width=1.5, wob=0.4,
               seed=seed + i * 3 + 1, passes=1)


# ---------------------------------------------------------- 101 metronome
def _build_d_metronome(bubble_c, rx, ry, trails, seed):
    # 101번: 의자에 앉아 탁자 위 메트로놈을 보는 사람(옆모습, 오른쪽 보기).
    # 머리 (650,450), 말풍선은 오른쪽 상단, 메트로놈은 탁자 위 가운데-오른쪽.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _room(bg, seed, wall_y=640)
    # 벽 그림: 언덕과 해가 그려진 액자 (왼쪽 벽)
    frame = [(205, 295), (465, 295), (465, 495), (205, 495)]
    _fill(bg, frame, seed + 10)
    inner = [(228, 318), (442, 318), (442, 472), (228, 472)]
    _outl(bg, inner, seed + 12, value=MID, alpha=180, width=2.0)
    stroke(d, catmull([(228, 440), (300, 385), (370, 425), (442, 395)], 6),
           value=SOFT, alpha=150, width=1.8, wob=0.8, seed=seed + 13, passes=1)
    pic_sun = ellipse_poly(385, 355, 17, 17, n=18)
    _outl(bg, pic_sun, seed + 14, value=MID, alpha=180, width=1.9)
    # 바닥 왼쪽 화분
    pot = [(255, 838), (345, 838), (332, 908), (268, 908)]
    _fill(bg, pot, seed + 18, hatch_angle=80)
    for (lx0, ly0, lx1, ly1) in ((282, 838, 248, 748), (300, 838, 300, 728),
                                 (320, 838, 354, 752)):
        stroke(d, [(lx0, ly0), (lx1, ly1)], value=(72, 72, 76), alpha=178,
               width=2.1, wob=1.0, seed=seed + 19 + lx0, passes=1)
        leaf = [(lx1, ly1 - 42), (lx1 + 11, ly1 - 10), (lx1, ly1 + 2),
                (lx1 - 11, ly1 - 10)]
        solid(bg, [leaf])
        _outl(bg, leaf, seed + 20 + lx0, width=1.8)
    # 러그
    _rug(prop, 950, 922, 540, seed + 25)
    # 의자: 등받이(왼쪽) + 좌판 + 다리
    pd = prop.d
    back = [(502, 528), (548, 528), (548, 714), (502, 714)]
    _fill(prop, back, seed + 30, hatch_angle=84)
    for yy in (578, 640):
        stroke(pd, [(502, yy), (548, yy)], value=SOFT, alpha=130, width=1.6,
               wob=0.7, seed=seed + 32 + yy, passes=1)
    seat = [(520, 700), (795, 700), (795, 730), (520, 730)]
    _fill(prop, seat, seed + 35, hatch_angle=4)
    for (lx0, lx1) in ((552, 578), (740, 766)):
        stroke(pd, [(lx0, 730), (lx0 - 5, 904)], value=(48, 48, 52), alpha=205,
               width=2.5, wob=1.4, seed=seed + 37 + lx0)
        stroke(pd, [(lx1, 730), (lx1 + 5, 904)], value=MID, alpha=168,
               width=1.9, wob=1.4, seed=seed + 38 + lx0)
    stroke(pd, [(548, 825), (762, 825)], value=SOFT, alpha=140, width=1.8,
           wob=0.8, seed=seed + 39, passes=1)
    # 탁자: 상판 y680 + 다리 + 아래 선반
    top = [(1000, 680), (1405, 680), (1405, 710), (1000, 710)]
    _fill(prop, top, seed + 42, hatch_angle=4)
    for (lx0, lx1) in ((1032, 1058), (1348, 1374)):
        stroke(pd, [(lx0, 710), (lx0 - 5, 904)], value=(48, 48, 52), alpha=205,
               width=2.5, wob=1.4, seed=seed + 44 + lx0)
        stroke(pd, [(lx1, 710), (lx1 + 5, 904)], value=MID, alpha=168,
               width=1.9, wob=1.4, seed=seed + 45 + lx0)
    stroke(pd, [(1032, 838), (1374, 838)], value=SOFT, alpha=135, width=1.8,
           wob=0.8, seed=seed + 46, passes=1)
    _shadow(prop, 1200, 912, 300, seed + 47)
    # 메트로놈: 피라미드 몸통 (밑변 220, 윗변 90, y420~680, 중심 x1200)
    body = [(1090, 680), (1155, 420), (1245, 420), (1310, 680)]
    _fill(prop, body, seed + 50, hatch_angle=80, hatch_alpha=48)
    cap = [(1148, 420), (1252, 420), (1245, 398), (1155, 398)]
    _fill(prop, cap, seed + 53)
    # 앞판
    panel = [(1114, 664), (1168, 442), (1232, 442), (1286, 664)]
    _outl(prop, panel, seed + 55, value=MID, alpha=190, width=2.2)
    hatch(pd, [panel], angle=86, spacing=13, value=(145, 145, 149), alpha=40,
          seed=seed + 56, dash=(14, 32, 8), width=1.3)
    # 눈금: 가운데 세로 열
    for k in range(9):
        yy = 472 + k * 19
        half = 15 if k % 2 == 0 else 9
        stroke(pd, [(1200 - half, yy), (1200 + half, yy)], value=SOFT,
               alpha=150, width=1.6, wob=0.5, seed=seed + 58 + k, passes=1)
    stroke(pd, [(1200, 458), (1200, 632)], value=(130, 130, 134), alpha=110,
           width=1.4, wob=0.5, seed=seed + 68, passes=1)
    # 추 막대: 피벗 (1200,640)에서 오른쪽 위로 기울어짐 + 슬라이딩 추
    stroke(pd, [(1200, 640), (1298, 452)], value=INK, alpha=225, width=3.2,
           wob=0.7, seed=seed + 70, passes=1)
    weight = [(1252, 512), (1286, 500), (1298, 532), (1264, 544)]
    _fill(prop, weight, seed + 71)
    pivot = ellipse_poly(1200, 640, 9, 9, n=14)
    solid(prop, [pivot])
    _outl(prop, pivot, seed + 74, width=2.0)
    # 아래쪽 조절 나사 + 밑단 띠
    stroke(pd, [(1140, 656), (1260, 656)], value=MID, alpha=170, width=1.8,
           wob=0.6, seed=seed + 75, passes=1)
    # 탁자 위 악보 종이 한 장 (메트로놈 왼쪽)
    paper = [(1008, 672), (1082, 663), (1092, 680), (1018, 689)]
    solid(prop, [paper])
    _outl(prop, paper, seed + 77, value=MID, alpha=190, width=1.9)
    _staff_lines(pd, 1022, 1080, 670, seed + 78, gap=3, slope=-6, alpha=130)
    # 인물: 옆모습(오른쪽 보기)
    dl.head_profile(head, 650, 450, 56, seed + 90, facing=1)
    torso_poly = [(598, 522), (718, 514), (744, 602), (740, 712), (608, 712),
                  (584, 602)]
    _fill(torso, torso_poly, seed + 100, hatch_angle=-40)
    stroke(torso.d, catmull([(632, 545), (646, 625), (652, 700)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 105, passes=1)
    for (bx, by) in ((690, 578), (694, 638)):
        dot = ellipse_poly(bx, by, 5, 5, n=10)
        stroke(torso.d, dot + [dot[0]], value=(60, 60, 64), alpha=188,
               width=1.8, wob=0.5, seed=seed + 106 + by, passes=1)
    # 다리: 허벅지 앞으로 + 정강이 + 구두, 먼 다리는 옅게
    thigh = [(700, 686), (905, 698), (898, 752), (762, 750)]
    _fill(legs, thigh, seed + 110, hatch_angle=80)
    shin = [(862, 712), (906, 712), (898, 876), (856, 876)]
    _fill(legs, shin, seed + 111, hatch_angle=80)
    shoe = [(842, 876), (906, 876), (920, 906), (836, 906)]
    _fill(legs, shoe, seed + 112)
    far = [(800, 712), (838, 712), (846, 876), (812, 876)]
    stroke(legs.d, far + [far[0]], value=(124, 124, 128), alpha=142, width=2.1,
           wob=1.5, seed=seed + 114, passes=1)
    # 먼 팔: 허벅지 위로 늘어짐
    dl.arm_tube(arm, [(648, 545), (700, 635), (778, 692)],
                [(676, 553), (728, 643), (802, 696)], seed + 118)
    _hand(arm, 800, 696, seed + 119, w=24, h=17)
    # 가까운 팔: 탁자 쪽으로 뻗어 상판 가장자리에 손
    dl.arm_tube(arm, [(706, 538), (828, 612), (948, 658)],
                [(734, 548), (852, 634), (968, 674)], seed + 122)
    _hand(arm, 972, 668, seed + 123, w=26, h=18)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# -------------------------------------------------------- 102 sheet_music
def _build_d_sheet_music(bubble_c, rx, ry, trails, seed):
    # 102번: 뮤직 스탠드 악보를 넘기는 사람(옆모습, 왼쪽 보기).
    # 머리 (1250,440), 말풍선은 왼쪽 상단, 악보판은 가운데-왼쪽.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    _room(bg, seed, wall_y=660)
    # 오른쪽 벽 액자: 오선과 음표
    frame = [(1525, 285), (1785, 285), (1785, 475), (1525, 475)]
    _fill(bg, frame, seed + 10)
    inner = [(1548, 308), (1762, 308), (1762, 452), (1548, 452)]
    _outl(bg, inner, seed + 12, value=MID, alpha=180, width=2.0)
    _staff_lines(bg.d, 1575, 1735, 352, seed + 13, gap=9, alpha=150)
    _note(bg, 1620, 398, 0.85, seed + 20)
    _note(bg, 1695, 385, 0.75, seed + 24)
    # 러그
    _rug(prop, 1030, 925, 500, seed + 28)
    pd = prop.d
    # 뮤직 스탠드 기둥 + 삼각 다리
    stroke(pd, [(752, 690), (752, 872)], value=(56, 56, 60), alpha=205,
           width=3.2, wob=1.1, seed=seed + 32)
    knob = ellipse_poly(752, 778, 10, 10, n=14)
    solid(prop, [knob])
    _outl(prop, knob, seed + 33, width=2.0)
    for (x1, y1) in ((648, 912), (856, 912), (752, 922)):
        stroke(pd, [(752, 845), (x1, y1)], value=MID, alpha=185, width=2.6,
               wob=1.2, seed=seed + 34 + int(x1), passes=1)
    _shadow(prop, 752, 918, 190, seed + 38)
    # 악보판 (기울어진 사다리꼴) + 아래 받침 턱
    board = [(540, 432), (960, 408), (960, 668), (540, 700)]
    _fill(prop, board, seed + 40, hatch_angle=84, hatch_alpha=42)
    lip = [(540, 700), (960, 668), (960, 690), (540, 722)]
    _fill(prop, lip, seed + 43)
    # 두 페이지 악보
    left_page = [(566, 448), (746, 436), (746, 660), (566, 684)]
    solid(prop, [left_page])
    _outl(prop, left_page, seed + 46, value=MID, alpha=195, width=2.1)
    right_page = [(758, 436), (936, 424), (936, 650), (758, 660)]
    solid(prop, [right_page])
    _outl(prop, right_page, seed + 48, value=MID, alpha=195, width=2.1)
    stroke(pd, [(752, 436), (752, 662)], value=SOFT, alpha=150, width=1.8,
           wob=0.6, seed=seed + 50, passes=1)
    # 페이지마다 오선 3단 + 음표 점
    for page_i, (px0, px1, py0, slope) in enumerate(
            ((586, 728, 478, -8), (778, 918, 466, -8))):
        for sys_i in range(3):
            yy = py0 + sys_i * 62
            _staff_lines(pd, px0, px1, yy, seed + 52 + page_i * 20 + sys_i * 6,
                         gap=7, slope=slope, alpha=135)
            dots = [(px0 + 26 + k * 34, yy + 12 + (k % 3) * 8 + slope * (26 + k * 34) / (px1 - px0))
                    for k in range(4)]
            _note_dots(pd, dots, seed + 56 + page_i * 20 + sys_i * 6, s=0.9)
    # 오른쪽 페이지 모서리 접힘: 넘어가는 삼각형
    fold = [(936, 424), (868, 434), (930, 492)]
    solid(prop, [fold])
    hatch(pd, [fold], angle=-40, spacing=9, value=(140, 140, 144), alpha=60,
          seed=seed + 95, dash=(12, 26, 7), width=1.4)
    _outl(prop, fold, seed + 96, value=MID, alpha=200, width=2.1)
    stroke(pd, [(868, 434), (930, 492)], value=SOFT, alpha=150, width=1.7,
           wob=0.7, seed=seed + 97, passes=1)
    # 인물: 서서 왼쪽 보기
    dl.head_profile(head, 1250, 440, 56, seed + 100, facing=-1)
    torso_poly = [(1188, 520), (1312, 512), (1338, 642), (1348, 802),
                  (1184, 802), (1172, 642)]
    _fill(torso, torso_poly, seed + 110, hatch_angle=-40)
    stroke(torso.d, catmull([(1224, 545), (1238, 660), (1244, 790)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 115, passes=1)
    for (bx, by) in ((1282, 580), (1286, 645), (1290, 710)):
        dot = ellipse_poly(bx, by, 5, 5, n=10)
        stroke(torso.d, dot + [dot[0]], value=(60, 60, 64), alpha=188,
               width=1.8, wob=0.5, seed=seed + 116 + by, passes=1)
    # 다리: 곧게 서고 구두는 왼쪽으로
    leg_f = [(1206, 795), (1252, 795), (1246, 882), (1202, 882)]
    _fill(legs, leg_f, seed + 120, hatch_angle=80)
    leg_b = [(1278, 795), (1324, 795), (1332, 882), (1288, 882)]
    _fill(legs, leg_b, seed + 121, hatch_angle=80)
    shoe_f = [(1162, 882), (1250, 882), (1256, 910), (1156, 910)]
    _fill(legs, shoe_f, seed + 122)
    shoe_b = [(1252, 882), (1336, 882), (1342, 910), (1246, 910)]
    _fill(legs, shoe_b, seed + 123)
    _shadow(legs, 1252, 916, 150, seed + 124)
    # 먼 팔: 몸 옆으로 늘어짐
    dl.arm_tube(arm, [(1306, 545), (1332, 645), (1342, 732)],
                [(1332, 553), (1358, 650), (1366, 734)], seed + 128)
    _hand(arm, 1352, 748, seed + 129, w=22, h=18)
    # 가까운 팔: 페이지 모서리로 뻗음
    dl.arm_tube(arm, [(1208, 540), (1078, 548), (962, 478)],
                [(1234, 558), (1102, 574), (980, 502)], seed + 132)
    _hand(arm, 950, 468, seed + 133, w=25, h=19)
    # 손가락 두 개가 모서리를 집음
    stroke(arm.d, [(932, 452), (916, 438)], value=INK, alpha=205, width=2.3,
           wob=0.6, seed=seed + 134, passes=1)
    stroke(arm.d, [(940, 484), (922, 492)], value=INK, alpha=205, width=2.3,
           wob=0.6, seed=seed + 135, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------ 103 string_change
def _build_d_string_change(bubble_c, rx, ry, trails, seed):
    # 103번: 앉아서 무릎 위 기타 줄을 가는 사람(옆모습, 왼쪽 보기).
    # 머리 (1050,430), 말풍선은 왼쪽 상단, 기타는 무릎 위에 수평으로.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    _room(bg, seed, wall_y=650)
    # 왼쪽 창: 틀 + 커튼 + 밖 언덕
    win = [(235, 465), (515, 465), (515, 725), (235, 725)]
    _fill(bg, win, seed + 10)
    win_in = [(258, 488), (492, 488), (492, 702), (258, 702)]
    _outl(bg, win_in, seed + 12, value=MID, alpha=180, width=2.0)
    stroke(bg.d, [(375, 488), (375, 702)], value=SOFT, alpha=140, width=1.8,
           wob=0.7, seed=seed + 13, passes=1)
    stroke(bg.d, catmull([(258, 660), (340, 600), (430, 640), (492, 615)], 6),
           value=SOFT, alpha=145, width=1.8, wob=0.8, seed=seed + 14, passes=1)
    for cx0 in (235, 470):
        curt = [(cx0, 465), (cx0 + 45, 465), (cx0 + 38, 725), (cx0 + 6, 725)]
        hatch(bg.d, [curt], angle=82, spacing=8, value=(125, 125, 129),
              alpha=75, seed=seed + 15 + cx0, dash=(12, 26, 7), width=1.5)
        _outl(bg, curt, seed + 16 + cx0, value=MID, alpha=185, width=2.0)
    # 러그
    _rug(prop, 1050, 925, 520, seed + 22)
    pd = prop.d
    # 스툴
    seat = [(925, 712), (1215, 712), (1215, 740), (925, 740)]
    _fill(prop, seat, seed + 26, hatch_angle=84)
    for (xa, xb) in ((958, 986), (1152, 1180)):
        stroke(pd, [(xa, 740), (xb - 8, 904)], value=(48, 48, 52), alpha=202,
               width=2.5, wob=1.5, seed=seed + 28 + xa)
        stroke(pd, [(xb, 740), (xa + 10, 904)], value=MID, alpha=165,
               width=1.9, wob=1.5, seed=seed + 29 + xa)
    stroke(pd, [(962, 832), (1178, 832)], value=SOFT, alpha=135, width=1.8,
           wob=0.8, seed=seed + 30, passes=1)
    # 바닥 오른쪽 여분 줄 코일 + 니퍼
    for i, (crw, crh) in enumerate(((98, 31), (72, 23), (46, 15))):
        coil = ellipse_poly(1590, 888, crw, crh, n=30)
        stroke(pd, coil + [coil[0]], value=MID, alpha=195 - i * 22, width=2.4,
               wob=1.0, seed=seed + 33 + i)
    stroke(pd, catmull([(1500, 880), (1445, 862), (1408, 878)], 6),
           value=SOFT, alpha=160, width=1.9, wob=0.8, seed=seed + 37, passes=1)
    stroke(pd, [(1382, 892), (1448, 918)], value=INK, alpha=210, width=3.0,
           wob=0.8, seed=seed + 38, passes=1)
    stroke(pd, [(1388, 922), (1452, 894)], value=INK, alpha=210, width=3.0,
           wob=0.8, seed=seed + 39, passes=1)
    jaw = [(1448, 894), (1480, 888), (1476, 902), (1450, 908)]
    solid(prop, [jaw])
    _outl(prop, jaw, seed + 40, width=2.0)
    _shadow(prop, 1070, 912, 280, seed + 42)
    # 인물
    dl.head_profile(head, 1050, 430, 56, seed + 50, facing=-1)
    torso_poly = [(988, 500), (1116, 492), (1146, 602), (1152, 718),
                  (998, 718), (974, 592)]
    _fill(torso, torso_poly, seed + 60, hatch_angle=-40)
    stroke(torso.d, catmull([(1024, 525), (1038, 620), (1044, 705)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 65, passes=1)
    # 다리: 허벅지 왼쪽 앞으로 + 정강이 + 구두
    thigh = [(1125, 688), (882, 700), (876, 756), (1048, 752)]
    _fill(legs, thigh, seed + 70, hatch_angle=80)
    shin = [(848, 718), (894, 718), (888, 878), (844, 878)]
    _fill(legs, shin, seed + 71, hatch_angle=80)
    shoe = [(808, 878), (894, 878), (902, 906), (802, 906)]
    _fill(legs, shoe, seed + 72)
    far = [(950, 718), (990, 718), (996, 878), (960, 878)]
    stroke(legs.d, far + [far[0]], value=(124, 124, 128), alpha=140, width=2.1,
           wob=1.5, seed=seed + 74, passes=1)
    # 기타 (handprop): 몸통 오른쪽, 넥 왼쪽으로 수평.
    # 몸통은 타원이 아니라 허리가 들어간 기타 실루엣(작은 윗몸통-허리-큰
    # 아랫몸통)으로 그린다. 중심선은 넥 축을 따라 오른쪽으로 살짝 내려간다.
    gd = handprop.d
    body = [(1112, 632), (1150, 594), (1195, 587), (1245, 612), (1290, 631),
            (1345, 602), (1385, 600), (1418, 651), (1432, 717), (1418, 779),
            (1385, 820), (1345, 806), (1290, 759), (1245, 764), (1195, 777),
            (1150, 754), (1112, 704)]
    _fill(handprop, body, seed + 80, hatch_angle=38, hatch_alpha=46, smooth=True)
    hole = ellipse_poly(1210, 684, 38, 40, n=26)
    fill_ink(gd, [hole], angle=62, value=(44, 44, 48), alpha=168, seed=seed + 83,
             spacing=2.6, width=2.4)
    stroke(gd, hole + [hole[0]], value=(34, 34, 38), alpha=222, width=2.6,
           wob=0.8, seed=seed + 84)
    ring = ellipse_poly(1210, 684, 50, 52, n=26)
    stroke(gd, ring + [ring[0]], value=SOFT, alpha=128, width=1.5,
           wob=0.6, seed=seed + 85, passes=1)
    bridge = [(1316, 664), (1340, 666), (1338, 744), (1314, 742)]
    solid(handprop, [bridge])
    _outl(handprop, bridge, seed + 86, width=2.2)
    # 넥 + 프렛 + 헤드스톡
    neck = [(1122, 642), (708, 584), (702, 626), (1118, 696)]
    solid(handprop, [neck])
    _outl(handprop, neck, seed + 88, width=2.4)
    for k in range(6):
        fx = 1062 - k * 58
        fy = 632 + k * 8
        stroke(gd, [(fx, fy), (fx - 4, fy + 48)], value=(96, 96, 100),
               alpha=140, width=1.4, wob=0.4, seed=seed + 90 + k, passes=1, step=4)
    headstock = [(618, 576), (708, 584), (702, 642), (624, 650)]
    solid(handprop, [headstock])
    _outl(handprop, headstock, seed + 97, width=2.6)
    for k in range(3):
        px = 640 + k * 26
        for py in (572, 654):
            peg = ellipse_poly(px, py, 8, 8, n=12)
            solid(handprop, [peg])
            _outl(handprop, peg, seed + 98 + k * 2 + (py > 600), width=1.8)
    # 줄: 헤드스톡에서 브리지까지 + 풀린 줄 한 가닥
    for k, off in enumerate((-14, -7, 0, 7, 14)):
        stroke(gd, [(648, 612 + off), (1330, 704 + off)], value=(90, 90, 94),
               alpha=148, width=1.0, wob=0.3, seed=seed + 105 + k, passes=1, step=5)
    stroke(gd, catmull([(632, 640), (592, 668), (566, 640), (578, 606),
                        (612, 600)], 8),
           value=SOFT, alpha=165, width=1.7, wob=0.7, seed=seed + 111, passes=1)
    # 팔: 왼팔은 헤드스톡 페그로, 오른팔은 줄을 잡음
    dl.arm_tube(arm, [(1008, 518), (852, 572), (692, 598)],
                [(1036, 536), (878, 596), (712, 622)], seed + 115)
    _hand(arm, 672, 606, seed + 116, w=25, h=19)
    stroke(arm.d, [(652, 590), (636, 576)], value=INK, alpha=200, width=2.2,
           wob=0.6, seed=seed + 117, passes=1)
    # 오른팔은 handprop 레이어에 그려 기타 몸통 위에 오게 한다
    # (arm 레이어에 그리면 몸통 뒤에 가려진다).
    dl.arm_tube(handprop, [(1104, 518), (1182, 608), (1188, 662)],
                [(1140, 540), (1224, 626), (1224, 676)], seed + 120)
    _hand(handprop, 1204, 680, seed + 121, w=27, h=20)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------- 104 headphones
def _build_d_headphones(bubble_c, rx, ry, trails, seed):
    # 104번: 안락의자에 앉아 헤드폰으로 음악 듣는 뒷모습. 머리 (960,430),
    # 말풍선은 오른쪽 상단, 왼쪽에 스탠드 조명, 오른쪽에 책꽂이.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    _room(bg, seed, wall_y=660)
    pd = prop.d
    # 스탠드 조명 (왼쪽): 갓 + 빛 해칭 + 기둥 + 받침
    cone = [(360, 500), (505, 500), (585, 880), (285, 880)]
    hatch(bg.d, [cone], angle=84, spacing=11, value=(150, 150, 154), alpha=44,
          seed=seed + 10, dash=(16, 36, 10), width=1.4)
    shade = [(352, 392), (492, 392), (518, 502), (326, 502)]
    _fill(bg, shade, seed + 12, hatch_angle=80, hatch_alpha=60)
    stroke(bg.d, [(422, 502), (422, 892)], value=(56, 56, 60), alpha=202,
           width=3.0, wob=1.1, seed=seed + 15)
    base = ellipse_poly(422, 900, 62, 13, n=22)
    solid(bg, [base])
    _outl(bg, base, seed + 16, width=2.2)
    # 책꽂이 (오른쪽): 틀 + 선반 3단 + 책등
    shelf = [(1520, 498), (1812, 498), (1812, 902), (1520, 902)]
    _fill(prop, shelf, seed + 20, hatch_angle=84, hatch_alpha=40)
    rnd = random.Random(seed + 22)
    for row, sy in enumerate((618, 748, 878)):
        stroke(pd, [(1536, sy), (1796, sy)], value=MID, alpha=185, width=2.6,
               wob=0.9, seed=seed + 23 + row, passes=1)
        bx = 1552
        while bx < 1745:
            bw = rnd.randint(20, 34)
            bh = rnd.randint(78, 104)
            book = [(bx, sy - bh), (bx + bw, sy - bh), (bx + bw, sy), (bx, sy)]
            solid(prop, [book])
            _outl(prop, book, seed + 26 + int(bx), value=MID, alpha=185, width=1.9)
            stroke(pd, [(bx + 4, sy - bh + 16), (bx + bw - 4, sy - bh + 16)],
                   value=SOFT, alpha=140, width=1.4, wob=0.5,
                   seed=seed + 27 + int(bx), passes=1)
            bx += bw + rnd.randint(3, 9)
    # 러그
    _rug(prop, 960, 928, 480, seed + 30)
    # 안락의자: 등받이 + 팔걸이 + 좌석 앞판 + 다리
    back = [(748, 802), (748, 602), (784, 546), (1136, 546), (1172, 602),
            (1172, 802)]
    _fill(prop, back, seed + 34, hatch_angle=80, hatch_alpha=48, smooth=True)
    cushion = [(792, 770), (792, 612), (820, 582), (1100, 582), (1128, 612),
               (1128, 770)]
    _outl(prop, cushion, seed + 37, value=SOFT, alpha=145, width=2.0, smooth=True)
    for armrest in ([(698, 802), (698, 692), (730, 664), (808, 664), (808, 802)],
                    [(1112, 802), (1112, 664), (1190, 664), (1222, 692),
                     (1222, 802)]):
        _fill(prop, armrest, seed + 39 + int(armrest[0][0]), hatch_angle=80,
              hatch_alpha=48)
    front_band = [(748, 762), (1172, 762), (1172, 818), (748, 818)]
    _fill(prop, front_band, seed + 42, hatch_angle=4, hatch_alpha=48)
    for lx in (782, 1138):
        stroke(pd, [(lx, 818), (lx - 4, 894)], value=(48, 48, 52), alpha=202,
               width=2.6, wob=1.2, seed=seed + 44 + lx)
    # 다리: 좌석 앞 아래로 정강이 + 부츠
    for (x0, x1) in ((852, 926), (994, 1068)):
        shin = [(x0, 792), (x1, 792), (x1 - 4, 886), (x0 - 4, 886)]
        _fill(legs, shin, seed + 50 + x0, hatch_angle=80)
        boot = [(x0 - 12, 886), (x1 + 2, 886), (x1 + 10, 914), (x0 - 18, 914)]
        _fill(legs, boot, seed + 51 + x0)
    _shadow(legs, 960, 920, 240, seed + 54)
    # 어깨·코트: 등받이 위로 보임
    shoulders = [(842, 628), (856, 532), (918, 500), (1002, 500), (1064, 532),
                 (1078, 628)]
    _fill(torso, shoulders, seed + 58, hatch_angle=-40, smooth=True)
    stroke(torso.d, [(960, 512), (960, 622)], value=(100, 100, 104), alpha=120,
           width=1.7, wob=0.7, seed=seed + 61, passes=1)
    # 팔걸이 위 팔 (양쪽, 옅게)
    for (sx, wx) in ((862, 762), (1058, 1158)):
        dl.arm_tube(arm, [(sx, 548), ((sx + wx) // 2, 612), (wx, 668)],
                    [(sx + (18 if sx < 960 else -18), 562),
                     ((sx + wx) // 2 + (16 if sx < 960 else -16), 628),
                     (wx + (14 if sx < 960 else -14), 682)], seed + 64 + sx)
        _hand(arm, wx, 682, seed + 65 + sx, w=23, h=16)
    # 머리 뒷모습 + 목
    dl.hair_back(head, 960, 430, 58, seed + 70)
    dl.neck_collar(head, 960, 484, seed + 71)
    # 헤드폰 (handprop): 밴드 호 + 이어컵 + 케이블
    hd = handprop.d
    band = []
    for deg in range(180, -1, -10):
        a = math.radians(deg)
        band.append((960 + 84 * math.cos(a), 440 - 90 * math.sin(a)))
    stroke(hd, catmull(band, 6), value=INK, alpha=225, width=5.0, wob=0.8,
           seed=seed + 75)
    band_in = [(960 + 74 * math.cos(math.radians(deg)),
                440 - 80 * math.sin(math.radians(deg))) for deg in range(180, -1, -12)]
    stroke(hd, catmull(band_in, 6), value=MID, alpha=190, width=2.4, wob=0.8,
           seed=seed + 76, passes=1)
    for cx_cup in (880, 1040):
        cup = [(cx_cup - 24, 420), (cx_cup + 24, 420), (cx_cup + 28, 452),
               (cx_cup + 24, 490), (cx_cup - 24, 490), (cx_cup - 28, 452)]
        _fill(handprop, cup, seed + 78 + cx_cup, hatch_angle=80, hatch_alpha=62)
        pad = ellipse_poly(cx_cup, 455, 14, 24, n=18)
        _outl(handprop, pad, seed + 80 + cx_cup, value=MID, alpha=180, width=1.9)
    stroke(hd, catmull([(1046, 490), (1112, 590), (1078, 716), (1130, 812)], 8),
           value=MID, alpha=185, width=2.2, wob=0.9, seed=seed + 82, passes=1)
    # 머리 왼쪽 위 음표 3개 (front)
    _note(front, 662, 462, 0.9, seed + 86)
    _note(front, 742, 384, 1.1, seed + 90)
    _note(front, 802, 474, 0.8, seed + 94)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ---------------------------------------------------------- 105 recording
def _build_d_recording(bubble_c, rx, ry, trails, seed):
    # 105번: 삼각대 폰으로 연주를 녹음하는 사람(옆모습, 왼쪽 보기).
    # 머리 (1300,430), 말풍선은 왼쪽 상단, 폰은 왼쪽, 인물은 오른쪽.
    # 3번 guitar(인물 가운데·스탠드 왼쪽)와 구도가 겹치지 않게 했다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    _room(bg, seed, wall_y=650)
    # 오른쪽 벽 액자: 원과 선의 추상 그림
    frame = [(1565, 300), (1805, 300), (1805, 482), (1565, 482)]
    _fill(bg, frame, seed + 10)
    inner = [(1588, 323), (1782, 323), (1782, 459), (1588, 459)]
    _outl(bg, inner, seed + 12, value=MID, alpha=180, width=2.0)
    circ = ellipse_poly(1685, 392, 46, 46, n=26)
    _outl(bg, circ, seed + 13, value=MID, alpha=185, width=2.1)
    stroke(bg.d, [(1615, 438), (1755, 352)], value=SOFT, alpha=150, width=1.8,
           wob=0.7, seed=seed + 14, passes=1)
    # 러그
    _rug(prop, 1040, 925, 560, seed + 18)
    pd = prop.d
    # 삼각대 + 스마트폰 (왼쪽)
    for (x1, y1) in ((392, 906), (568, 906), (480, 916)):
        stroke(pd, [(480, 752), (x1, y1)], value=(56, 56, 60), alpha=202,
               width=3.0, wob=1.1, seed=seed + 22 + int(x1))
    stroke(pd, [(480, 662), (480, 790)], value=(56, 56, 60), alpha=208,
           width=3.4, wob=1.0, seed=seed + 26)
    joint = ellipse_poly(480, 758, 11, 11, n=14)
    solid(prop, [joint])
    _outl(prop, joint, seed + 27, width=2.0)
    clamp = [(452, 640), (508, 640), (502, 668), (458, 668)]
    _fill(prop, clamp, seed + 28)
    phone = [(434, 482), (526, 482), (530, 512), (530, 616), (526, 644),
             (434, 644), (430, 616), (430, 512)]
    _fill(prop, phone, seed + 31, hatch_angle=84, hatch_alpha=44)
    screen = [(446, 500), (514, 500), (514, 618), (446, 618)]
    solid(prop, [screen])
    _outl(prop, screen, seed + 34, value=MID, alpha=190, width=1.9)
    rec = ellipse_poly(480, 534, 13, 13, n=16)
    fill_ink(pd, [rec], angle=60, value=(40, 40, 44), alpha=190, seed=seed + 36,
             spacing=2.4, width=2.2)
    stroke(pd, rec + [rec[0]], value=INK, alpha=222, width=2.0, wob=0.6,
           seed=seed + 37)
    wave = [(452, 584), (464, 568), (476, 596), (488, 562), (500, 590),
            (510, 578)]
    stroke(pd, wave, value=MID, alpha=195, width=2.2, wob=0.5, seed=seed + 38,
           passes=1, step=3)
    stroke(pd, [(458, 606), (502, 606)], value=SOFT, alpha=140, width=1.6,
           wob=0.5, seed=seed + 39, passes=1)
    lens = ellipse_poly(480, 491, 4, 4, n=10)
    stroke(pd, lens + [lens[0]], value=MID, alpha=190, width=1.6, wob=0.4,
           seed=seed + 40, passes=1)
    _shadow(prop, 480, 914, 150, seed + 42)
    # 스툴
    seat = [(1168, 712), (1448, 712), (1448, 740), (1168, 740)]
    _fill(prop, seat, seed + 45, hatch_angle=84)
    for (xa, xb) in ((1202, 1230), (1388, 1416)):
        stroke(pd, [(xa, 740), (xb - 8, 904)], value=(48, 48, 52), alpha=202,
               width=2.5, wob=1.5, seed=seed + 47 + xa)
        stroke(pd, [(xb, 740), (xa + 10, 904)], value=MID, alpha=165,
               width=1.9, wob=1.5, seed=seed + 48 + xa)
    stroke(pd, [(1206, 832), (1412, 832)], value=SOFT, alpha=135, width=1.8,
           wob=0.8, seed=seed + 49, passes=1)
    _shadow(prop, 1310, 912, 260, seed + 50)
    # 인물
    dl.head_profile(head, 1300, 430, 56, seed + 55, facing=-1)
    torso_poly = [(1238, 500), (1366, 492), (1396, 602), (1402, 718),
                  (1248, 718), (1224, 592)]
    _fill(torso, torso_poly, seed + 65, hatch_angle=-40)
    stroke(torso.d, catmull([(1274, 525), (1288, 620), (1294, 705)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 70, passes=1)
    thigh = [(1375, 688), (1122, 700), (1116, 756), (1292, 752)]
    _fill(legs, thigh, seed + 75, hatch_angle=80)
    shin = [(1088, 718), (1136, 718), (1130, 878), (1086, 878)]
    _fill(legs, shin, seed + 76, hatch_angle=80)
    shoe = [(1052, 878), (1136, 878), (1144, 906), (1046, 906)]
    _fill(legs, shoe, seed + 77)
    far = [(1192, 718), (1232, 718), (1238, 878), (1202, 878)]
    stroke(legs.d, far + [far[0]], value=(124, 124, 128), alpha=140, width=2.1,
           wob=1.5, seed=seed + 79, passes=1)
    # 기타 (handprop): 몸통 오른쪽, 넥 왼쪽 위로.
    # 몸통은 허리가 들어간 기타 실루엣(작은 윗몸통-허리-큰 아랫몸통),
    # 넥은 몸통 쪽으로 당겨 길이를 줄였다.
    gd = handprop.d
    body = [(1054, 592), (1018, 624), (1008, 656), (1026, 696), (1022, 724),
            (992, 762), (1016, 796), (1060, 814), (1100, 820), (1140, 814),
            (1184, 796), (1208, 762), (1178, 724), (1174, 696), (1192, 656),
            (1182, 624), (1146, 592)]
    _fill(handprop, body, seed + 85, hatch_angle=38, hatch_alpha=46, smooth=True)
    hole = ellipse_poly(1100, 672, 36, 38, n=26)
    fill_ink(gd, [hole], angle=62, value=(44, 44, 48), alpha=168, seed=seed + 88,
             spacing=2.6, width=2.4)
    stroke(gd, hole + [hole[0]], value=(34, 34, 38), alpha=222, width=2.6,
           wob=0.8, seed=seed + 89)
    ring = ellipse_poly(1100, 672, 48, 50, n=26)
    stroke(gd, ring + [ring[0]], value=SOFT, alpha=128, width=1.5,
           wob=0.6, seed=seed + 90, passes=1)
    bridge = [(1058, 742), (1142, 742), (1138, 762), (1062, 762)]
    solid(handprop, [bridge])
    _outl(handprop, bridge, seed + 91, width=2.2)
    neck = [(1071, 627), (885, 503), (899, 481), (1089, 597)]
    solid(handprop, [neck])
    _outl(handprop, neck, seed + 93, width=2.4)
    for k in range(5):
        t = 0.2 + k * 0.16
        fx = 1080 - 188 * t
        fy = 612 - 120 * t
        stroke(gd, [(fx - 8, fy + 13), (fx + 8, fy - 13)], value=(96, 96, 100),
               alpha=140, width=1.4, wob=0.4, seed=seed + 95 + k, passes=1, step=4)
    headstock = [(885, 503), (812, 468), (838, 436), (899, 481)]
    solid(handprop, [headstock])
    _outl(handprop, headstock, seed + 101, width=2.6)
    for k, off in enumerate((-9, -5, 0, 5, 9)):
        stroke(gd, [(845 + off, 455 + off * 0.6), (1100 + off, 750)],
               value=(90, 90, 94), alpha=148, width=1.0, wob=0.3,
               seed=seed + 103 + k, passes=1, step=5)
    # 팔: 왼손 넥(arm 레이어, 넥 뒤에서 잡는 모양),
    # 오른손은 handprop 레이어에 그려 몸통 위에 오게 한다.
    dl.arm_tube(arm, [(1258, 518), (1102, 552), (934, 514)],
                [(1286, 536), (1128, 578), (956, 538)], seed + 110)
    _hand(arm, 918, 518, seed + 111, w=25, h=19)
    dl.arm_tube(handprop, [(1358, 522), (1332, 632), (1140, 644)],
                [(1386, 536), (1360, 648), (1160, 666)], seed + 115)
    _hand(handprop, 1124, 654, seed + 116, w=26, h=19)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------- 106 humming
def _build_d_humming(bubble_c, rx, ry, trails, seed):
    # 106번: 콧노래 부르며 길 걷는 사람(옆모습, 오른쪽 보기). 머리 (1000,440),
    # 말풍선은 왼쪽 상단, 머리 앞쪽 위로 음표 3개.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=640)
    dl.sun(bg, 1715, 148, 44, seed + 5)
    dl.cloud_puff(bg, 1420, 128, 118, 36, seed + 8)
    dl.cloud_puff(bg, 1060, 102, 96, 30, seed + 9)
    for (gx, gy, s) in ((1245, 215, 12), (1375, 175, 10)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 먼 언덕 + 지평선
    stroke(d, catmull([(40, 648), (420, 596), (820, 632), (1250, 600),
                       (1880, 640)], 8),
           value=(140, 140, 144), alpha=95, width=1.7, wob=1.3, seed=seed + 14,
           passes=1)
    dl.ground_hatch(bg, 780, seed + 15)
    # 원근 길: 아래 넓고 지평선으로 좁아짐
    path = [(600, 1080), (1210, 1080), (1052, 652), (902, 652)]
    hatch(d, [path], angle=4, spacing=26, value=(150, 150, 154), alpha=46,
          seed=seed + 17, dash=(16, 40, 14), width=1.4)
    stroke(d, [(600, 1080), (902, 652)], value=(120, 120, 124), alpha=150,
           width=2.0, wob=1.2, seed=seed + 18, passes=1)
    stone = [(1210, 1080), (1052, 652)]
    stroke(d, stone, value=(120, 120, 124), alpha=150, width=2.0, wob=1.2,
           seed=seed + 19, passes=1)
    for (sx, sy, sw) in ((905, 1010, 120), (935, 905, 84), (955, 810, 56),
                         (968, 735, 38)):
        st = ellipse_poly(sx, sy, sw, sw * 0.16, n=22)
        stroke(d, st + [st[0]], value=SOFT, alpha=135, width=1.7, wob=0.9,
               seed=seed + 20 + int(sy), passes=1)
    # 양쪽 나무 + 잔디
    dl.tree_big(bg, 252, 892, 430, seed + 24)
    dl.tree_big(bg, 1692, 905, 478, seed + 28)
    for (gx, gy) in ((430, 945), (560, 990), (1330, 960), (1480, 1010),
                     (330, 1015), (1560, 925)):
        dl.grass_tuft(bg, gx, gy, 1.05, seed + 34 + gx)
    # 인물: 걷는 옆모습
    dl.head_profile(head, 1000, 440, 56, seed + 45, facing=1)
    torso_poly = [(934, 520), (1056, 512), (1082, 652), (1088, 802),
                  (928, 802), (916, 642)]
    _fill(torso, torso_poly, seed + 55, hatch_angle=-40)
    stroke(torso.d, catmull([(968, 545), (982, 665), (988, 792)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 60, passes=1)
    belt = [(926, 668), (1084, 668), (1086, 690), (924, 690)]
    solid(torso, [belt])
    _outl(torso, belt, seed + 61, value=MID, alpha=190, width=2.0)
    # 다리: 앞다리 굽혀 앞으로, 뒷다리 뒤로 뻗음
    thigh_b = [(952, 795), (1018, 795), (928, 878), (866, 858)]
    _fill(legs, thigh_b, seed + 65, hatch_angle=80)
    shin_b = [(866, 858), (928, 878), (884, 946), (844, 932)]
    _fill(legs, shin_b, seed + 66, hatch_angle=80)
    shoe_b = [(840, 930), (892, 950), (888, 976), (834, 958)]
    _fill(legs, shoe_b, seed + 67)
    thigh_f = [(992, 795), (1062, 795), (1118, 862), (1052, 888)]
    _fill(legs, thigh_f, seed + 69, hatch_angle=80)
    shin_f = [(1052, 862), (1118, 862), (1108, 940), (1058, 940)]
    _fill(legs, shin_f, seed + 70, hatch_angle=80)
    shoe_f = [(1046, 940), (1132, 940), (1142, 968), (1040, 968)]
    _fill(legs, shoe_f, seed + 71)
    _shadow(legs, 1005, 978, 215, seed + 73)
    # 목도리 끝: 가늘고 긴 두 가닥이 물결치며 뒤로 흐름 (arm 레이어).
    # 덩어리처럼 보이지 않게 두께를 줄이고 길이를 늘렸다.
    scarf_a = [(962, 506), (884, 510), (812, 530), (748, 522), (698, 538),
               (754, 556), (830, 548), (906, 534), (958, 530)]
    _fill(arm, scarf_a, seed + 76, hatch_angle=-40, hatch_alpha=62,
          smooth=True)
    scarf_b = [(956, 528), (886, 542), (820, 568), (764, 570), (724, 588),
               (780, 600), (852, 588), (922, 564), (954, 550)]
    _fill(arm, scarf_b, seed + 77, hatch_angle=-40, hatch_alpha=56,
          smooth=True)
    for (fx, fy) in ((700, 540), (712, 530), (726, 590), (738, 580)):
        stroke(arm.d, [(fx, fy), (fx - 20, fy + 10)], value=SOFT,
               alpha=160, width=1.7, wob=0.6, seed=seed + 79 + int(fx),
               passes=1)
    wrap = [(950, 502), (1018, 498), (1022, 528), (952, 532)]
    solid(arm, [wrap])
    _outl(arm, wrap, seed + 82, width=2.2)
    # 팔: 앞뒤로 흔들림
    dl.arm_tube(arm, [(952, 542), (922, 648), (902, 742)],
                [(978, 550), (948, 654), (928, 746)], seed + 85)
    _hand(arm, 912, 758, seed + 86, w=22, h=18)
    dl.arm_tube(arm, [(1042, 538), (1022, 648), (1062, 748)],
                [(1070, 546), (1050, 654), (1088, 750)], seed + 89)
    _hand(arm, 1074, 762, seed + 90, w=22, h=18)
    # 머리 앞쪽 위 음표 3개 (front)
    _note(front, 1152, 382, 1.0, seed + 94)
    _note(front, 1264, 318, 1.2, seed + 98)
    _note(front, 1384, 388, 0.9, seed + 102)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ---------------------------------------------------------- 107 rhythm_tap
def _build_d_rhythm_tap(bubble_c, rx, ry, trails, seed):
    # 107번: 책상을 손가락으로 두드리는 사람(옆모습, 오른쪽 보기).
    # 머리 (750,450), 말풍선은 오른쪽 상단, 책상은 오른쪽.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    _room(bg, seed, wall_y=650)
    # 왼쪽 벽 액자: 오선이 그려진 그림
    frame = [(248, 298), (502, 298), (502, 482), (248, 482)]
    _fill(bg, frame, seed + 10)
    inner = [(271, 321), (479, 321), (479, 459), (271, 459)]
    _outl(bg, inner, seed + 12, value=MID, alpha=180, width=2.0)
    _staff_lines(bg.d, 298, 452, 368, seed + 13, gap=9, alpha=150)
    _note(bg, 345, 416, 0.85, seed + 20)
    _note(bg, 420, 402, 0.75, seed + 24)
    # 러그
    _rug(prop, 1010, 925, 530, seed + 28)
    pd = prop.d
    # 의자
    back = [(598, 528), (644, 528), (644, 714), (598, 714)]
    _fill(prop, back, seed + 32, hatch_angle=84)
    for yy in (578, 640):
        stroke(pd, [(598, yy), (644, yy)], value=SOFT, alpha=130, width=1.6,
               wob=0.7, seed=seed + 34 + yy, passes=1)
    seat = [(616, 700), (892, 700), (892, 730), (616, 730)]
    _fill(prop, seat, seed + 37, hatch_angle=4)
    for (lx0, lx1) in ((648, 674), (836, 862)):
        stroke(pd, [(lx0, 730), (lx0 - 5, 904)], value=(48, 48, 52), alpha=205,
               width=2.5, wob=1.4, seed=seed + 39 + lx0)
        stroke(pd, [(lx1, 730), (lx1 + 5, 904)], value=MID, alpha=168,
               width=1.9, wob=1.4, seed=seed + 40 + lx0)
    stroke(pd, [(644, 825), (858, 825)], value=SOFT, alpha=140, width=1.8,
           wob=0.8, seed=seed + 41, passes=1)
    # 책상: 상판 y665 + 서랍 + 다리
    top = [(950, 665), (1462, 665), (1462, 695), (950, 695)]
    _fill(prop, top, seed + 44, hatch_angle=4)
    drawer = [(1178, 695), (1428, 695), (1428, 764), (1178, 764)]
    _fill(prop, drawer, seed + 47, hatch_angle=84, hatch_alpha=44)
    knob = ellipse_poly(1303, 730, 9, 9, n=14)
    solid(prop, [knob])
    _outl(prop, knob, seed + 50, width=1.9)
    for (lx0, lx1) in ((984, 1010), (1402, 1428)):
        stroke(pd, [(lx0, 695), (lx0 - 5, 904)], value=(48, 48, 52), alpha=205,
               width=2.5, wob=1.4, seed=seed + 52 + lx0)
        stroke(pd, [(lx1, 695), (lx1 + 5, 904)], value=MID, alpha=168,
               width=1.9, wob=1.4, seed=seed + 53 + lx0)
    _shadow(prop, 1210, 912, 320, seed + 54)
    # 책상 위 노트: 빔 음표 리듬 표시
    note_book = [(1068, 646), (1252, 638), (1284, 672), (1100, 680)]
    solid(prop, [note_book])
    _outl(prop, note_book, seed + 56, value=MID, alpha=195, width=2.0)
    _staff_lines(pd, 1088, 1262, 650, seed + 57, gap=4, slope=-6, alpha=140)
    # 빔으로 이은 음표 4개
    for k in range(4):
        nx = 1112 + k * 38
        ny = 662 - k * 2
        dot = ellipse_poly(nx, ny, 7, 5, n=12, rot=-0.3)
        solid(prop, [dot])
        _outl(prop, dot, seed + 63 + k, width=1.6)
        stroke(pd, [(nx + 6, ny - 2), (nx + 6, ny - 30)], value=MID,
               alpha=190, width=1.8, wob=0.5, seed=seed + 67 + k, passes=1)
    stroke(pd, [(1118, 632), (1232, 626)], value=INK, alpha=215, width=4.2,
           wob=0.6, seed=seed + 72, passes=1)
    # 연필 + 머그컵
    stroke(pd, [(1312, 662), (1392, 642)], value=INK, alpha=208, width=3.4,
           wob=0.7, seed=seed + 74, passes=1)
    stroke(pd, [(1392, 642), (1408, 638)], value=MID, alpha=190, width=2.2,
           wob=0.5, seed=seed + 75, passes=1)
    mug = [(1358, 602), (1428, 602), (1422, 665), (1364, 665)]
    _fill(prop, mug, seed + 77, hatch_angle=80, hatch_alpha=52)
    handle = catmull([(1426, 616), (1458, 622), (1456, 646), (1424, 650)], 6)
    stroke(pd, handle, value=MID, alpha=195, width=2.6, wob=0.8,
           seed=seed + 80, passes=1)
    for sx in (1380, 1406):
        stroke(pd, catmull([(sx, 588), (sx - 8, 566), (sx + 4, 544)], 6),
               value=SOFT, alpha=145, width=1.8, wob=0.8, seed=seed + 81 + sx,
               passes=1)
    # 인물
    dl.head_profile(head, 750, 450, 56, seed + 86, facing=1)
    torso_poly = [(684, 522), (812, 514), (838, 612), (842, 712), (694, 712),
                  (670, 602)]
    _fill(torso, torso_poly, seed + 96, hatch_angle=-40)
    stroke(torso.d, catmull([(720, 545), (734, 625), (740, 700)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 101, passes=1)
    thigh = [(792, 686), (988, 698), (982, 752), (852, 750)]
    _fill(legs, thigh, seed + 105, hatch_angle=80)
    shin = [(950, 712), (996, 712), (990, 878), (948, 878)]
    _fill(legs, shin, seed + 106, hatch_angle=80)
    shoe = [(938, 878), (1006, 878), (1020, 906), (932, 906)]
    _fill(legs, shoe, seed + 107)
    far = [(884, 712), (922, 712), (930, 878), (896, 878)]
    stroke(legs.d, far + [far[0]], value=(124, 124, 128), alpha=142, width=2.1,
           wob=1.5, seed=seed + 109, passes=1)
    # 먼 팔: 허벅지 위
    dl.arm_tube(arm, [(724, 545), (782, 635), (862, 692)],
                [(752, 553), (810, 643), (886, 696)], seed + 112)
    _hand(arm, 884, 696, seed + 113, w=24, h=17)
    # 가까운 팔: 책상 위 큰 손, 손가락 두 개를 높이 들어 올림.
    # 손가락과 움직임 호가 또렷이 보이게 키우고 진하게 그린다.
    dl.arm_tube(arm, [(798, 538), (896, 612), (992, 642)],
                [(826, 550), (922, 636), (1010, 664)], seed + 116)
    palm = [(986, 672), (1076, 672), (1084, 636), (1000, 628)]
    solid(arm, [palm])
    _outl(arm, palm, seed + 117, width=2.8)
    for (fx0, fx1, fy) in ((1010, 1030, 572), (1042, 1064, 562)):
        finger = [(fx0, 638), (fx0 + 2, fy), ((fx0 + fx1) // 2, fy - 8),
                  (fx1 - 2, fy), (fx1, 638)]
        solid(arm, [finger])
        _outl(arm, finger, seed + 118 + fx0, width=2.6, smooth=True)
    bump = ellipse_poly(1078, 640, 12, 10, n=14)
    solid(arm, [bump])
    _outl(arm, bump, seed + 120, width=2.2)
    thumb = ellipse_poly(992, 652, 11, 9, n=14)
    solid(arm, [thumb])
    _outl(arm, thumb, seed + 121, width=2.2)
    # 손끝 위 움직임 호 3개: 크고 진하게
    for (ax0, ay0, ax1, ay1, sd) in ((978, 548, 1098, 548, 122),
                                     (962, 512, 1114, 512, 123),
                                     (946, 476, 1130, 476, 124)):
        arc = catmull([(ax0, ay0), ((ax0 + ax1) // 2, ay0 - 34), (ax1, ay1)], 6)
        stroke(arm.d, arc, value=MID, alpha=205, width=2.9, wob=0.7,
               seed=seed + sd, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------- 108 guitar_case
def _build_d_guitar_case(bubble_c, rx, ry, trails, seed):
    # 108번: 기타 케이스를 메고 걸어가는 뒷모습. 머리 (960,420),
    # 말풍선은 왼쪽 상단, 케이스는 등 뒤, 길은 원근으로 좁아진다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=620)
    dl.sun(bg, 1705, 142, 42, seed + 5)
    dl.cloud_puff(bg, 1240, 118, 110, 34, seed + 8)
    dl.cloud_puff(bg, 1520, 185, 92, 28, seed + 9)
    # 먼 건물 윤곽 + 지평선
    stroke(d, [(40, 628), (1880, 628)], value=(140, 140, 144), alpha=85,
           width=1.6, wob=1.2, seed=seed + 12, passes=1)
    dl.ground_hatch(bg, 800, seed + 13)
    # 길: 원근으로 좁아지는 포장길 + 가운데 점선
    road = [(500, 1080), (1420, 1080), (1068, 632), (852, 632)]
    hatch(d, [road], angle=4, spacing=28, value=(150, 150, 154), alpha=44,
          seed=seed + 15, dash=(16, 42, 14), width=1.4)
    stroke(d, [(500, 1080), (852, 632)], value=(118, 118, 122), alpha=155,
           width=2.1, wob=1.2, seed=seed + 16, passes=1)
    stroke(d, [(1420, 1080), (1068, 632)], value=(118, 118, 122), alpha=155,
           width=2.1, wob=1.2, seed=seed + 17, passes=1)
    for (dy, dw) in ((1015, 15), (915, 11), (835, 8), (770, 6), (720, 4)):
        stroke(d, [(960 - dw, dy), (960 + dw, dy)], value=SOFT, alpha=150,
               width=2.2, wob=0.7, seed=seed + 18 + int(dy), passes=1)
    # 양쪽 집 실루엣 (작게, 거리감)
    for (hx0, hy0, hx1, hy1, sd) in ((118, 478, 332, 706, 24),
                                     (388, 545, 548, 694, 28),
                                     (1592, 478, 1806, 706, 32),
                                     (1378, 545, 1538, 694, 36)):
        house = [(hx0, hy1), (hx0, hy0 + 52), ((hx0 + hx1) // 2, hy0),
                 (hx1, hy0 + 52), (hx1, hy1)]
        _fill(bg, house, seed + sd, hatch_angle=80, hatch_alpha=42)
        for wx in (hx0 + 34, hx1 - 74):
            win = [(wx, hy0 + 92), (wx + 40, hy0 + 92), (wx + 40, hy0 + 142),
                   (wx, hy0 + 142)]
            _outl(bg, win, seed + sd + 2 + int(wx), value=MID, alpha=175,
                  width=1.9)
        door = [((hx0 + hx1) // 2 - 20, hy1), ((hx0 + hx1) // 2 - 20, hy1 - 72),
                ((hx0 + hx1) // 2 + 20, hy1 - 72), ((hx0 + hx1) // 2 + 20, hy1)]
        _outl(bg, door, seed + sd + 3, value=MID, alpha=180, width=1.9)
    # 가로등 (오른쪽)
    stroke(d, [(1502, 452), (1502, 782)], value=(56, 56, 60), alpha=200,
           width=3.0, wob=1.1, seed=seed + 42)
    stroke(d, catmull([(1502, 452), (1452, 430), (1418, 442)], 6),
           value=(56, 56, 60), alpha=200, width=2.8, wob=0.9, seed=seed + 43,
           passes=1)
    lamp = [(1392, 442), (1446, 442), (1436, 478), (1402, 478)]
    _fill(bg, lamp, seed + 44, hatch_angle=80, hatch_alpha=58)
    glow = ellipse_poly(1419, 492, 52, 30, n=22)
    hatch(d, [glow], angle=-40, spacing=8, value=(145, 145, 149), alpha=52,
          seed=seed + 46, dash=(12, 28, 8), width=1.3)
    for (gx, gy) in ((420, 955), (1520, 965), (300, 1010), (1640, 1020)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 50 + gx)
    # 다리: 걷는 뒷모습 (왼다리 앞, 오른다리 뒤)
    thigh_l = [(902, 798), (966, 798), (952, 890), (894, 884)]
    _fill(legs, thigh_l, seed + 56, hatch_angle=80)
    shin_l = [(898, 884), (950, 890), (946, 960), (902, 960)]
    _fill(legs, shin_l, seed + 57, hatch_angle=80)
    boot_l = [(886, 960), (958, 960), (966, 988), (880, 988)]
    _fill(legs, boot_l, seed + 58)
    thigh_r = [(974, 798), (1038, 798), (1058, 876), (1000, 886)]
    _fill(legs, thigh_r, seed + 60, hatch_angle=80)
    shin_r = [(1004, 880), (1054, 872), (1078, 944), (1034, 954)]
    _fill(legs, shin_r, seed + 61, hatch_angle=80)
    boot_r = [(1030, 950), (1096, 958), (1094, 986), (1026, 978)]
    _fill(legs, boot_r, seed + 62)
    _shadow(legs, 988, 994, 218, seed + 64)
    # 코트 (케이스 양옆으로 자락이 보이게)
    dl.coat_long(torso, 852, 508, 1068, 818, seed + 68)
    # 팔: 몸 옆으로 늘어짐 (케이스 바깥쪽으로 보이게)
    dl.arm_down(arm, (850, 542), (796, 750), seed + 72)
    dl.arm_down(arm, (1070, 542), (1128, 750), seed + 76)
    # 머리 뒷모습 + 목
    dl.hair_back(head, 960, 420, 56, seed + 80)
    dl.neck_collar(head, 960, 474, seed + 81)
    # 기타 케이스 (handprop): 한 단계 줄인 몸통 + 오른쪽 어깨 위로 올라가는
    # 넥 부분. 넥은 머리(960,420) 오른쪽으로 비켜 머리가 완전히 드러나고,
    # 양쪽으로 팔·코트 자락이 보인다.
    cd = handprop.d
    case = [(1042, 378), (1068, 366), (1084, 392), (1090, 520), (1094, 652),
            (1082, 742), (1090, 820), (1044, 860), (970, 868), (906, 852),
            (874, 802), (868, 698), (878, 590), (902, 520), (966, 500),
            (1016, 462)]
    _fill(handprop, case, seed + 85, hatch_angle=-40, hatch_alpha=50,
          smooth=True)
    # 지퍼선: 오른쪽 가장자리 안쪽을 따라
    zipper = catmull([(1066, 396), (1080, 520), (1084, 652), (1072, 756),
                      (1036, 838)], 8)
    stroke(cd, zipper, value=MID, alpha=180, width=2.0, wob=0.8,
           seed=seed + 88, passes=1)
    for k in range(7):
        zy = 452 + k * 56
        zx = 1078 - (k * k) * 0.55
        stroke(cd, [(zx - 7, zy), (zx + 7, zy)], value=SOFT, alpha=150,
               width=1.6, wob=0.5, seed=seed + 89 + k, passes=1)
    # 손잡이 (오른쪽 옆)
    handle = catmull([(1094, 600), (1138, 616), (1136, 662), (1092, 676)], 6)
    stroke(cd, handle, value=INK, alpha=212, width=3.0, wob=0.9,
           seed=seed + 97, passes=1)
    # 어깨끈: 케이스 위쪽에서 양쪽 어깨로
    stroke(cd, [(972, 492), (886, 526)], value=MID, alpha=195, width=4.2,
           wob=0.9, seed=seed + 99, passes=1)
    stroke(cd, [(1052, 470), (1042, 524)], value=MID, alpha=195, width=4.2,
           wob=0.9, seed=seed + 100, passes=1)
    # 앞주머니 + 패치
    pocket = [(912, 700), (1018, 700), (1026, 790), (966, 814), (906, 790)]
    _outl(handprop, pocket, seed + 102, value=MID, alpha=190, width=2.1,
          smooth=True)
    patch = ellipse_poly(966, 754, 16, 16, n=16)
    _outl(handprop, patch, seed + 103, value=MID, alpha=185, width=1.9)
    _note(handprop, 966, 760, 0.5, seed + 104)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------- 109 tuning
def _build_d_tuning(bubble_c, rx, ry, trails, seed):
    # 109번: 튜닝 포크를 귀에 대고 기타를 조율하는 사람(옆모습, 오른쪽 보기).
    # 머리 (900,420), 말풍선은 왼쪽 상단, 기타는 무릎 사이에 세움.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    _room(bg, seed, wall_y=650)
    # 왼쪽 벽 선반: 책 몇 권 + 작은 화분
    stroke(bg.d, [(198, 548), (528, 548)], value=(56, 56, 60), alpha=202,
           width=3.4, wob=1.0, seed=seed + 10)
    for (lx, ly) in ((238, 548), (488, 548)):
        stroke(bg.d, [(lx, 548), (lx + 26, 592)], value=MID, alpha=180,
               width=2.4, wob=0.9, seed=seed + 11 + lx, passes=1)
    rnd = random.Random(seed + 13)
    bx = 222
    while bx < 408:
        bw = rnd.randint(22, 34)
        bh = rnd.randint(82, 112)
        book = [(bx, 548 - bh), (bx + bw, 548 - bh), (bx + bw, 548), (bx, 548)]
        solid(bg, [book])
        _outl(bg, book, seed + 14 + int(bx), value=MID, alpha=185, width=1.9)
        bx += bw + rnd.randint(3, 8)
    pot = [(442, 502), (502, 502), (494, 548), (450, 548)]
    _fill(bg, pot, seed + 16, hatch_angle=80)
    for (lx0, ly0, lx1, ly1) in ((460, 502, 438, 448), (472, 502, 472, 438),
                                 (486, 502, 508, 452)):
        stroke(bg.d, [(lx0, ly0), (lx1, ly1)], value=(72, 72, 76), alpha=178,
               width=2.0, wob=1.0, seed=seed + 17 + lx0, passes=1)
        leaf = [(lx1, ly1 - 36), (lx1 + 10, ly1 - 8), (lx1, ly1 + 2),
                (lx1 - 10, ly1 - 8)]
        solid(bg, [leaf])
        _outl(bg, leaf, seed + 18 + lx0, width=1.7)
    # 러그
    _rug(prop, 1010, 928, 500, seed + 24)
    pd = prop.d
    # 스툴
    seat = [(758, 712), (1042, 712), (1042, 740), (758, 740)]
    _fill(prop, seat, seed + 28, hatch_angle=84)
    for (xa, xb) in ((792, 820), (982, 1010)):
        stroke(pd, [(xa, 740), (xb - 8, 904)], value=(48, 48, 52), alpha=202,
               width=2.5, wob=1.5, seed=seed + 30 + xa)
        stroke(pd, [(xb, 740), (xa + 10, 904)], value=MID, alpha=165,
               width=1.9, wob=1.5, seed=seed + 31 + xa)
    stroke(pd, [(796, 832), (1006, 832)], value=SOFT, alpha=135, width=1.8,
           wob=0.8, seed=seed + 32, passes=1)
    _shadow(prop, 1010, 914, 300, seed + 34)
    # 인물
    dl.head_profile(head, 900, 420, 56, seed + 40, facing=1)
    torso_poly = [(834, 496), (962, 488), (992, 600), (994, 718), (844, 718),
                  (820, 592)]
    _fill(torso, torso_poly, seed + 50, hatch_angle=-40)
    stroke(torso.d, catmull([(870, 520), (884, 620), (890, 705)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 55, passes=1)
    # 다리: 무릎 벌려 기타를 사이에 둠
    thigh_f = [(924, 690), (1108, 706), (1102, 760), (984, 752)]
    _fill(legs, thigh_f, seed + 60, hatch_angle=80)
    shin_f = [(1068, 724), (1116, 724), (1110, 882), (1066, 882)]
    _fill(legs, shin_f, seed + 61, hatch_angle=80)
    shoe_f = [(1062, 882), (1148, 882), (1158, 910), (1056, 910)]
    _fill(legs, shoe_f, seed + 62)
    thigh_b = [(920, 700), (1186, 700), (1180, 748), (980, 748)]
    stroke(legs.d, thigh_b + [thigh_b[0]], value=(124, 124, 128), alpha=138,
           width=2.1, wob=1.5, seed=seed + 64, passes=1)
    shin_b = [(1148, 716), (1192, 716), (1198, 878), (1156, 878)]
    stroke(legs.d, shin_b + [shin_b[0]], value=(124, 124, 128), alpha=138,
           width=2.1, wob=1.5, seed=seed + 65, passes=1)
    # 기타 (handprop): 무릎 사이에 세움, 몸통 아래·넥 위로
    gd = handprop.d
    body = [(1046, 682), (1102, 646), (1178, 650), (1248, 692), (1282, 762),
            (1256, 842), (1182, 882), (1092, 876), (1016, 826), (986, 752)]
    _fill(handprop, body, seed + 70, hatch_angle=38, hatch_alpha=46, smooth=True)
    hole = ellipse_poly(1136, 748, 40, 42, n=26)
    fill_ink(gd, [hole], angle=62, value=(44, 44, 48), alpha=168, seed=seed + 73,
             spacing=2.6, width=2.4)
    stroke(gd, hole + [hole[0]], value=(34, 34, 38), alpha=222, width=2.6,
           wob=0.8, seed=seed + 74)
    ring = ellipse_poly(1136, 748, 52, 54, n=26)
    stroke(gd, ring + [ring[0]], value=SOFT, alpha=128, width=1.5,
           wob=0.6, seed=seed + 75, passes=1)
    bridge = [(1096, 818), (1176, 818), (1172, 838), (1100, 838)]
    solid(handprop, [bridge])
    _outl(handprop, bridge, seed + 76, width=2.2)
    neck = [(1106, 662), (1136, 458), (1178, 458), (1168, 662)]
    solid(handprop, [neck])
    _outl(handprop, neck, seed + 78, width=2.4)
    for k in range(5):
        fy = 618 - k * 36
        stroke(gd, [(1112 + k * 2, fy), (1164 - k, fy)], value=(96, 96, 100),
               alpha=140, width=1.4, wob=0.4, seed=seed + 80 + k, passes=1, step=4)
    headstock = [(1132, 462), (1138, 364), (1198, 364), (1182, 462)]
    solid(handprop, [headstock])
    _outl(handprop, headstock, seed + 86, width=2.6)
    for k in range(3):
        py = 392 + k * 28
        for px in (1126, 1204):
            peg = ellipse_poly(px, py, 8, 8, n=12)
            solid(handprop, [peg])
            _outl(handprop, peg, seed + 87 + k * 2 + (px > 1160), width=1.8)
    for k, off in enumerate((-13, -7, 0, 7, 13)):
        stroke(gd, [(1164 + off, 392), (1136 + off, 826)], value=(90, 90, 94),
               alpha=148, width=1.0, wob=0.3, seed=seed + 94 + k, passes=1, step=5)
    # 팔: 먼 팔은 튜닝 페그로, 가까운 팔은 포크를 귀 쪽으로
    dl.arm_tube(arm, [(948, 502), (1078, 478), (1142, 428)],
                [(974, 520), (1098, 502), (1158, 452)], seed + 100)
    _hand(arm, 1152, 432, seed + 101, w=24, h=19)
    dl.arm_tube(arm, [(882, 516), (798, 622), (852, 552)],
                [(908, 530), (828, 640), (878, 564)], seed + 104)
    _hand(arm, 868, 552, seed + 105, w=23, h=18)
    # 튜닝 포크 (handprop): U자 갈래는 귀 높이, 자루를 길게 잡아 손은 가슴 앞
    stroke(gd, [(852, 366), (852, 446)], value=INK, alpha=222, width=3.6,
           wob=0.6, seed=seed + 108, passes=1)
    stroke(gd, [(882, 366), (882, 446)], value=INK, alpha=222, width=3.6,
           wob=0.6, seed=seed + 109, passes=1)
    stroke(gd, catmull([(852, 440), (867, 462), (882, 440)], 6), value=INK,
           alpha=222, width=3.6, wob=0.6, seed=seed + 110, passes=1)
    stroke(gd, [(867, 458), (867, 552)], value=INK, alpha=222, width=3.8,
           wob=0.6, seed=seed + 111, passes=1)
    # 포크 소리 파동: 갈래 왼쪽 작은 호 2개
    for (ax, ay, sd) in ((830, 404, 113), (814, 400, 114)):
        arc = catmull([(ax, ay - 20), (ax - 11, ay), (ax, ay + 20)], 6)
        stroke(gd, arc, value=SOFT, alpha=160, width=1.9, wob=0.7,
               seed=seed + sd, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------------- 110 stage
def _build_d_stage(bubble_c, rx, ry, trails, seed):
    # 110번: 무대 조명 아래 선 사람(뒷모습, 작게). 머리 (960,520),
    # 말풍선은 왼쪽 상단, 양쪽 커튼, 스포트라이트 원뿔, 아래 관객석 실루엣.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 어두운 무대 배경: 교차 해칭 워시
    hatch(d, [[(0, 0), (1920, 0), (1920, 884), (0, 884)]], angle=-40,
          spacing=10, value=(128, 128, 132), alpha=62, seed=seed,
          dash=(16, 34, 8), width=1.6)
    hatch(d, [[(0, 0), (1920, 0), (1920, 884), (0, 884)]], angle=55,
          spacing=14, value=(138, 138, 142), alpha=40, seed=seed + 1,
          dash=(18, 40, 10), width=1.5)
    # 무대 바닥 판자 (y884 아래)
    hatch(d, [[(0, 884), (1920, 884), (1920, 1080), (0, 1080)]], angle=3,
          spacing=30, value=(150, 150, 154), alpha=48, seed=seed + 2,
          dash=(16, 42, 18), width=1.4)
    for yy in (884, 918, 956, 1000, 1052):
        stroke(d, [(0, yy), (1920, yy)], value=(110, 110, 114), alpha=120,
               width=1.8, wob=1.0, seed=seed + 3 + yy, passes=1)
    for vx in (240, 560, 960, 1360, 1680):
        stroke(d, [(960 + (vx - 960) * 0.42, 884), (vx, 1080)],
               value=(130, 130, 134), alpha=85, width=1.5, wob=0.9,
               seed=seed + 4 + vx, passes=1)
    pd = prop.d
    # 스포트라이트 원뿔: 꼭짓점 (960,70)에서 바닥 타원으로
    cone = [(960, 70), (700, 884), (1220, 884)]
    solid(prop, [cone])
    hatch(pd, [cone], angle=88, spacing=12, value=(155, 155, 159), alpha=38,
          seed=seed + 10, dash=(16, 38, 12), width=1.4)
    stroke(pd, [(960, 70), (700, 884)], value=(96, 96, 100), alpha=170,
           width=2.4, wob=1.0, seed=seed + 11, passes=1)
    stroke(pd, [(960, 70), (1220, 884)], value=(96, 96, 100), alpha=170,
           width=2.4, wob=1.0, seed=seed + 12, passes=1)
    pool = ellipse_poly(960, 888, 272, 30, n=36)
    solid(prop, [pool])
    _outl(prop, pool, seed + 13, value=SOFT, alpha=150, width=2.0)
    # 조명 기구: 꼭짓점 위 작은 하우징
    housing = [(928, 70), (992, 70), (982, 34), (938, 34)]
    _fill(prop, housing, seed + 15)
    # 양쪽 커튼: 세로 주름 + 묶인 허리
    for side, (cx0, cx1) in enumerate(((45, 192), (1728, 1875))):
        curtain = [(cx0, 0), (cx1, 0), (cx1 - 34, 430), (cx1 - 52, 640),
                   (cx1 - 18, 884), (cx0, 884)]
        if side == 1:
            curtain = [(cx0, 0), (cx1, 0), (cx1, 884), (cx0 + 18, 884),
                       (cx0 + 52, 640), (cx0 + 34, 430)]
        _fill(prop, curtain, seed + 18 + side * 8, hatch_angle=82,
              hatch_alpha=72)
        for k in range(4):
            fx = cx0 + 26 + k * 34
            fold = catmull([(fx, 6), (fx + (10 if side == 0 else -10), 300),
                            (fx + (22 if side == 0 else -22), 620),
                            (fx + (8 if side == 0 else -8), 878)], 8)
            stroke(pd, fold, value=(88, 88, 92), alpha=165, width=2.0,
                   wob=1.0, seed=seed + 21 + side * 8 + k, passes=1)
        tie_y = 640
        tie_x = cx1 - 52 if side == 0 else cx0 + 52
        stroke(pd, [(cx0 + 4, tie_y), (tie_x, tie_y + 14)], value=MID,
               alpha=185, width=2.6, wob=0.8, seed=seed + 26 + side * 8,
               passes=1)
    # 위쪽 발란스: 얕은 물결 밑단
    valance = [(0, 0), (1920, 0), (1920, 52)]
    for vx in range(1920, -1, -160):
        valance.append((vx - 80, 84))
        valance.append((vx - 160, 52))
    _fill(prop, valance, seed + 36, hatch_angle=82, hatch_alpha=66)
    # 인물: 작은 뒷모습
    for (x0, x1) in ((914, 956), (966, 1008)):
        leg = [(x0, 792), (x1, 792), (x1 - 3, 858), (x0 - 3, 858)]
        _fill(legs, leg, seed + 42 + x0, hatch_angle=80)
        boot = [(x0 - 8, 858), (x1 + 2, 858), (x1 + 7, 886), (x0 - 12, 886)]
        _fill(legs, boot, seed + 43 + x0)
    _shadow(legs, 962, 892, 130, seed + 46)
    dl.coat_long(torso, 876, 580, 1044, 804, seed + 50)
    dl.arm_down(arm, (886, 602), (856, 718), seed + 54)
    dl.arm_down(arm, (1034, 602), (1066, 672), seed + 58)
    dl.hair_back(head, 960, 520, 48, seed + 62)
    dl.neck_collar(head, 960, 562, seed + 63)
    # 옆에 넥을 잡고 늘어뜨린 기타 (handprop)
    gd = handprop.d
    body = [(1066, 736), (1112, 712), (1166, 726), (1196, 772), (1186, 836),
            (1136, 870), (1080, 856), (1052, 800)]
    _fill(handprop, body, seed + 66, hatch_angle=38, hatch_alpha=46, smooth=True)
    hole = ellipse_poly(1124, 790, 26, 28, n=22)
    fill_ink(gd, [hole], angle=62, value=(44, 44, 48), alpha=168, seed=seed + 69,
             spacing=2.4, width=2.2)
    stroke(gd, hole + [hole[0]], value=(34, 34, 38), alpha=222, width=2.4,
           wob=0.8, seed=seed + 70)
    neck = [(1086, 732), (1054, 642), (1080, 630), (1110, 720)]
    solid(handprop, [neck])
    _outl(handprop, neck, seed + 72, width=2.3)
    headstock = [(1054, 642), (1034, 602), (1058, 590), (1080, 630)]
    solid(handprop, [headstock])
    _outl(handprop, headstock, seed + 74, width=2.4)
    stroke(gd, [(1058, 616), (1124, 818)], value=(90, 90, 94), alpha=148,
           width=1.1, wob=0.3, seed=seed + 76, passes=1, step=5)
    _hand(handprop, 1068, 664, seed + 77, w=22, h=17)
    # 관객석 실루엣: 아래 양쪽 모서리 머리 행 (front)
    fd = front.d
    rnd = random.Random(seed + 80)
    for base_x in (40, 1330):
        for k in range(6):
            hx = base_x + k * 92 + rnd.randint(-8, 8)
            hy = 1028 + rnd.randint(-10, 10)
            hr = rnd.randint(40, 52)
            head_c = ellipse_poly(hx, hy, hr, hr, n=22)
            fill_ink(fd, [head_c], angle=-40, value=(52, 52, 56), alpha=165,
                     seed=seed + 81 + int(hx), spacing=3.0, width=2.4)
            _outl(front, head_c, seed + 82 + int(hx), value=(44, 44, 48),
                  alpha=200, width=2.4)
            shoulder = [(hx - hr - 16, 1080), (hx - hr, hy + hr - 6),
                        (hx + hr, hy + hr - 6), (hx + hr + 16, 1080)]
            fill_ink(fd, [shoulder], angle=-40, value=(52, 52, 56), alpha=165,
                     seed=seed + 83 + int(hx), spacing=3.0, width=2.4)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS = {
    "d_metronome": _build_d_metronome,
    "d_sheet_music": _build_d_sheet_music,
    "d_string_change": _build_d_string_change,
    "d_headphones": _build_d_headphones,
    "d_recording": _build_d_recording,
    "d_humming": _build_d_humming,
    "d_rhythm_tap": _build_d_rhythm_tap,
    "d_guitar_case": _build_d_guitar_case,
    "d_tuning": _build_d_tuning,
    "d_stage": _build_d_stage,
}
