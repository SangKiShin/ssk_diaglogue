#!/usr/bin/env python3
"""111~120번 세밀화 빌더 (여정·길).

등대 데모 스타일: 원본 미니멀 선 스타일은 버리고 목탄화 질감만 유지해
세밀하게 다시 그린다. 각 씬은 처음부터 새로 그린 맞춤 구성이다.
인물은 절대좌표로 그리고 _custom_finish에는 dx=dy=0을 넘긴다.
레이어: bg=배경, prop=가구·소품, legs/torso/head/arm=인물,
handprop=손에 든 것, front=전경 디테일.
E. 도시·이동(출퇴근·이동)과 겹치지 않게 여행·떠남 쪽으로 잡았다.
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


def _shadow(ly, cx, cy, rw, seed):
    """바닥 그림자 타원."""
    sh = ellipse_poly(cx, cy, rw, 15, n=26)
    fill_ink(ly.d, [sh], angle=3, value=(110, 110, 114), alpha=58, seed=seed,
             spacing=3.2, width=2.0)


def _hand(ly, cx, cy, seed, w=27, h=20):
    """단순한 손 덩어리."""
    poly = [(cx - w, cy - h // 2), (cx - w // 3, cy - h), (cx + w // 2, cy - h),
            (cx + w, cy - h // 3), (cx + w - 4, cy + h // 2),
            (cx - w // 3, cy + h), (cx - w, cy + h // 2)]
    solid(ly, [poly])
    _outl(ly, poly, seed, width=2.5)


def _suitcase(ly, x0, y0, x1, y1, seed):
    """여행 가방: 몸통 + 모서리 띠 + 손잡이 + 스티커."""
    body = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    _fill(ly, body, seed, hatch_angle=84, hatch_alpha=46)
    d = ly.d
    for fx in (x0 + (x1 - x0) * 0.22, x0 + (x1 - x0) * 0.78):
        stroke(d, [(fx, y0 + 4), (fx, y1 - 4)], value=MID, alpha=185,
               width=2.2, wob=0.7, seed=seed + 3 + int(fx), passes=1)
    stroke(d, [(x0 + 6, y0 + (y1 - y0) * 0.5), (x1 - 6, y0 + (y1 - y0) * 0.5)],
           value=SOFT, alpha=140, width=1.7, wob=0.7, seed=seed + 5, passes=1)
    cx = (x0 + x1) // 2
    handle = catmull([(cx - 42, y0), (cx - 40, y0 - 26), (cx + 40, y0 - 26),
                      (cx + 42, y0)], 6)
    stroke(d, handle, value=INK, alpha=215, width=3.0, wob=0.8, seed=seed + 6,
           passes=1)
    sticker = ellipse_poly(x0 + (x1 - x0) * 0.5, y0 + (y1 - y0) * 0.3, 17, 13,
                           n=16, rot=-0.3)
    solid(ly, [sticker])
    _outl(ly, sticker, seed + 7, value=MID, alpha=190, width=1.8)


def _backpack_ground(ly, cx, y_base, s, seed):
    """바닥에 내려놓은 배낭: 둥근 팩 + 덮개 + 앞주머니 + 어깨끈."""
    body = [(cx - 78 * s, y_base), (cx - 84 * s, y_base - 120 * s),
            (cx - 52 * s, y_base - 178 * s), (cx + 52 * s, y_base - 178 * s),
            (cx + 84 * s, y_base - 120 * s), (cx + 78 * s, y_base)]
    _fill(ly, body, seed, hatch_angle=80, hatch_alpha=50, smooth=True)
    lid = [(cx - 62 * s, y_base - 138 * s), (cx + 62 * s, y_base - 138 * s),
           (cx + 56 * s, y_base - 104 * s), (cx - 56 * s, y_base - 104 * s)]
    _outl(ly, lid, seed + 3, value=MID, alpha=190, width=2.1)
    pocket = [(cx - 42 * s, y_base - 88 * s), (cx + 42 * s, y_base - 88 * s),
              (cx + 38 * s, y_base - 22 * s), (cx - 38 * s, y_base - 22 * s)]
    _outl(ly, pocket, seed + 4, value=MID, alpha=185, width=2.0)
    stroke(ly.d, catmull([(cx - 70 * s, y_base - 160 * s),
                          (cx - 108 * s, y_base - 92 * s),
                          (cx - 82 * s, y_base - 18 * s)], 6),
           value=MID, alpha=185, width=2.6, wob=0.9, seed=seed + 5, passes=1)
    stroke(ly.d, catmull([(cx + 70 * s, y_base - 160 * s),
                          (cx + 108 * s, y_base - 92 * s),
                          (cx + 82 * s, y_base - 18 * s)], 6),
           value=MID, alpha=185, width=2.6, wob=0.9, seed=seed + 6, passes=1)


# ------------------------------------------------------- 111 train_window
def _build_d_train_window(bubble_c, rx, ry, trails, seed):
    # 111번: 기차 좌석에 앉아 큰 창밖을 보는 사람(옆모습, 오른쪽 보기).
    # 머리 (650,450), 말풍선은 왼쪽 상단, 창은 화면 오른쪽 절반.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=880)
    # 벽 패널 세로선 + 바닥
    for px in (150, 950, 1830):
        stroke(d, [(px, 90), (px, 880)], value=(155, 155, 159), alpha=55,
               width=1.4, wob=1.0, seed=seed + 3 + px, passes=1)
    stroke(d, [(50, 880), (1870, 880)], value=(140, 140, 144), alpha=80,
           width=1.8, wob=1.0, seed=seed + 5, passes=1)
    dl.ground_hatch(bg, 940, seed + 6)
    # 왼쪽 벽 노선도 액자 (말풍선 아래)
    frame = [(185, 475), (400, 475), (400, 628), (185, 628)]
    _fill(bg, frame, seed + 10)
    inner = [(206, 496), (379, 496), (379, 607), (206, 607)]
    _outl(bg, inner, seed + 12, value=MID, alpha=180, width=2.0)
    stroke(d, catmull([(228, 578), (278, 532), (322, 556), (360, 520)], 6),
           value=MID, alpha=190, width=2.2, wob=0.7, seed=seed + 13, passes=1)
    for (sx, sy) in ((228, 578), (292, 545), (360, 520)):
        dot = ellipse_poly(sx, sy, 7, 7, n=12)
        solid(bg, [dot])
        _outl(bg, dot, seed + 14 + int(sx), width=1.8)
    # 창밖 풍경 (창틀보다 먼저 그려 틀에 가려지게)
    view = [(1060, 262), (1742, 262), (1742, 692), (1060, 692)]
    solid(bg, [view])
    hatch(d, [view], angle=86, spacing=15, value=(150, 150, 154), alpha=36,
          seed=seed + 18, dash=(16, 38, 10), width=1.4)
    dl.sun(bg, 1585, 352, 40, seed + 20)
    dl.cloud_puff(bg, 1230, 330, 92, 27, seed + 23)
    # 먼 능선 두 겹
    stroke(d, catmull([(1060, 500), (1240, 438), (1440, 488), (1600, 452),
                       (1742, 492)], 8),
           value=(125, 125, 129), alpha=150, width=2.0, wob=1.0, seed=seed + 25,
           passes=1)
    ridge = [(1060, 692), (1060, 548), (1260, 500), (1480, 548), (1640, 518),
             (1742, 552), (1742, 692)]
    hatch(d, [ridge], angle=-40, spacing=13, value=(140, 140, 144), alpha=52,
          seed=seed + 26, dash=(14, 32, 9), width=1.4)
    stroke(d, catmull(ridge[1:6], 8), value=MID, alpha=190, width=2.4,
           wob=1.0, seed=seed + 27, passes=1)
    # 밭줄: 아래쪽 수렴선
    for k in range(5):
        x_top = 1160 + k * 130
        stroke(d, [(x_top, 586), (x_top - 90 + k * 46, 692)],
               value=(130, 130, 134), alpha=125, width=1.7, wob=0.8,
               seed=seed + 29 + k, passes=1)
    stroke(d, [(1060, 612), (1742, 600)], value=(130, 130, 134), alpha=110,
           width=1.6, wob=0.8, seed=seed + 35, passes=1)
    # 전신주 3개 + 처진 전선
    pole_tops = []
    for px in (1185, 1430, 1675):
        stroke(d, [(px, 692), (px, 428)], value=(58, 58, 62), alpha=208,
               width=3.4, wob=0.9, seed=seed + 37 + px)
        stroke(d, [(px - 42, 452), (px + 42, 452)], value=(58, 58, 62),
               alpha=205, width=2.8, wob=0.8, seed=seed + 38 + px, passes=1)
        pole_tops.append((px - 42, 452))
        pole_tops.append((px + 42, 452))
    for (x0, y0), (x1, y1) in zip(pole_tops[::2], pole_tops[2::2]):
        stroke(d, catmull([(x0, y0), ((x0 + x1) // 2, y0 + 34), (x1, y1)], 6),
               value=(80, 80, 84), alpha=170, width=1.8, wob=0.7,
               seed=seed + 40 + int(x0), passes=1)
    for (x0, y0), (x1, y1) in zip(pole_tops[1::2], pole_tops[3::2]):
        stroke(d, catmull([(x0, y0), ((x0 + x1) // 2, y0 + 30), (x1, y1)], 6),
               value=(80, 80, 84), alpha=160, width=1.8, wob=0.7,
               seed=seed + 41 + int(x0), passes=1)
    # 창틀: 바깥 틀 + 안쪽 선 + 창턱 + 왼쪽 위 커튼 뭉치
    pd = prop.d
    outer = [(1032, 232), (1770, 232), (1770, 720), (1032, 720)]
    _outl(prop, outer, seed + 46, width=4.2)
    inner_w = [(1060, 262), (1742, 262), (1742, 692), (1060, 692)]
    _outl(prop, inner_w, seed + 47, value=MID, alpha=195, width=2.4)
    stroke(pd, [(1401, 262), (1401, 692)], value=SOFT, alpha=130, width=1.8,
           wob=0.7, seed=seed + 48, passes=1)
    sill = [(1012, 720), (1790, 720), (1790, 750), (1012, 750)]
    _fill(prop, sill, seed + 49, hatch_angle=4, hatch_alpha=48)
    curt = [(1032, 232), (1132, 232), (1112, 430), (1096, 560), (1046, 560),
            (1038, 400)]
    _fill(prop, curt, seed + 52, hatch_angle=82, hatch_alpha=66, smooth=True)
    stroke(pd, [(1032, 268), (1122, 268)], value=MID, alpha=180, width=2.2,
           wob=0.7, seed=seed + 55, passes=1)
    # 짐 선반(창 위) + 가방
    stroke(pd, [(1100, 208), (1710, 208)], value=(56, 56, 60), alpha=205,
           width=3.2, wob=0.9, seed=seed + 57, passes=1)
    for bx in (1160, 1640):
        stroke(pd, [(bx, 208), (bx - 34, 160)], value=MID, alpha=180,
               width=2.4, wob=0.8, seed=seed + 58 + bx, passes=1)
    _suitcase(prop, 1290, 122, 1530, 206, seed + 60)
    # 좌석: 등받이 + 쿠션 + 팔걸이 + 받침
    back = [(428, 760), (428, 548), (462, 508), (528, 508), (548, 548),
            (548, 760)]
    _fill(prop, back, seed + 66, hatch_angle=80, hatch_alpha=50, smooth=True)
    cushion = [(500, 700), (812, 700), (826, 748), (500, 748)]
    _fill(prop, cushion, seed + 69, hatch_angle=4, hatch_alpha=50)
    armrest = [(636, 618), (828, 618), (828, 646), (636, 646)]
    _fill(prop, armrest, seed + 72, hatch_angle=4, hatch_alpha=52)
    stroke(pd, [(796, 646), (796, 712)], value=(56, 56, 60), alpha=200,
           width=2.8, wob=1.0, seed=seed + 75)
    base = [(520, 748), (780, 748), (806, 905), (494, 905)]
    _fill(prop, base, seed + 76, hatch_angle=84, hatch_alpha=42)
    _shadow(prop, 660, 912, 240, seed + 79)
    # 발밑 작은 가방
    _suitcase(prop, 892, 812, 1032, 902, seed + 81)
    # 인물: 앉아서 창밖 보기
    dl.head_profile(head, 650, 450, 56, seed + 88, facing=1)
    torso_poly = [(588, 522), (716, 514), (742, 610), (738, 716), (600, 716),
                  (576, 602)]
    _fill(torso, torso_poly, seed + 98, hatch_angle=-40)
    stroke(torso.d, catmull([(624, 545), (638, 628), (644, 705)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 103, passes=1)
    thigh = [(688, 688), (898, 700), (892, 756), (752, 752)]
    _fill(legs, thigh, seed + 107, hatch_angle=80)
    shin = [(852, 718), (898, 718), (892, 880), (850, 880)]
    _fill(legs, shin, seed + 108, hatch_angle=80)
    shoe = [(840, 880), (904, 880), (918, 908), (834, 908)]
    _fill(legs, shoe, seed + 109)
    far = [(786, 718), (824, 718), (830, 880), (796, 880)]
    stroke(legs.d, far + [far[0]], value=(124, 124, 128), alpha=140, width=2.1,
           wob=1.5, seed=seed + 111, passes=1)
    # 먼 팔 허벅지 위, 가까운 팔 팔걸이 위
    dl.arm_tube(arm, [(640, 548), (700, 638), (782, 694)],
                [(668, 556), (728, 646), (806, 698)], seed + 114)
    _hand(arm, 802, 698, seed + 115, w=24, h=17)
    dl.arm_tube(arm, [(700, 540), (762, 590), (792, 606)],
                [(726, 554), (786, 612), (812, 622)], seed + 118)
    _hand(arm, 806, 612, seed + 119, w=25, h=17)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 112 map
def _build_d_map(bubble_c, rx, ry, trails, seed):
    # 112번: 서서 큰 지도를 펼치고 보는 사람. 머리 (960,400),
    # 말풍선은 왼쪽 상단, 지도는 몸통 앞을 가린다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=640)
    dl.sun(bg, 1690, 158, 44, seed + 5)
    dl.cloud_puff(bg, 1370, 122, 108, 33, seed + 8)
    dl.cloud_puff(bg, 1050, 98, 88, 27, seed + 9)
    for (gx, gy, s) in ((1230, 215, 12), (1355, 178, 10)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 먼 능선 + 들판 + 길
    stroke(d, catmull([(40, 650), (430, 592), (840, 636), (1280, 598),
                       (1880, 644)], 8),
           value=(140, 140, 144), alpha=95, width=1.7, wob=1.3, seed=seed + 14,
           passes=1)
    dl.ground_hatch(bg, 800, seed + 15)
    path = [(760, 1080), (1180, 1080), (1035, 668), (895, 668)]
    hatch(d, [path], angle=4, spacing=26, value=(150, 150, 154), alpha=44,
          seed=seed + 17, dash=(16, 40, 14), width=1.4)
    stroke(d, [(760, 1080), (895, 668)], value=(120, 120, 124), alpha=145,
           width=2.0, wob=1.2, seed=seed + 18, passes=1)
    stroke(d, [(1180, 1080), (1035, 668)], value=(120, 120, 124), alpha=145,
           width=2.0, wob=1.2, seed=seed + 19, passes=1)
    dl.tree_big(bg, 262, 900, 440, seed + 22)
    dl.tree_big(bg, 1672, 908, 472, seed + 26)
    for (gx, gy) in ((470, 950), (590, 1005), (1360, 965), (1500, 1015),
                     (380, 1020)):
        dl.grass_tuft(bg, gx, gy, 1.05, seed + 32 + gx)
    # 발밑 배낭 (왼쪽)
    _backpack_ground(prop, 705, 912, 1.0, seed + 38)
    _shadow(prop, 965, 918, 230, seed + 44)
    # 인물 몸통 (지도 뒤)
    dl.head_profile(head, 960, 400, 56, seed + 48, facing=1)
    torso_poly = [(888, 478), (1032, 470), (1058, 600), (1052, 760),
                  (876, 760), (864, 592)]
    _fill(torso, torso_poly, seed + 58, hatch_angle=-40)
    # 다리: 지도 아래로 보임
    leg_l = [(892, 752), (942, 752), (938, 880), (890, 880)]
    _fill(legs, leg_l, seed + 63, hatch_angle=80)
    leg_r = [(978, 752), (1028, 752), (1036, 880), (986, 880)]
    _fill(legs, leg_r, seed + 64, hatch_angle=80)
    shoe_l = [(856, 880), (944, 880), (952, 908), (850, 908)]
    _fill(legs, shoe_l, seed + 65)
    shoe_r = [(980, 880), (1068, 880), (1076, 908), (974, 908)]
    _fill(legs, shoe_r, seed + 66)
    # 팔: 어깨에서 지도 위 모서리로 (지도보다 먼저 그려 손만 위에)
    dl.arm_tube(arm, [(900, 500), (770, 512), (662, 508)],
                [(926, 522), (796, 540), (684, 532)], seed + 70)
    dl.arm_tube(arm, [(1024, 498), (1150, 508), (1258, 504)],
                [(1048, 520), (1172, 536), (1276, 528)], seed + 74)
    # 지도 (handprop): 살짝 기울어진 큰 종이
    md = handprop.d
    sheet = [(624, 492), (1296, 472), (1308, 752), (636, 772)]
    _fill(handprop, sheet, seed + 78, hatch_angle=86, hatch_alpha=30)
    # 접힌 자국 세로선
    for fx in (792, 960, 1128):
        stroke(md, [(fx, 488 - (fx - 624) * 0.03), (fx + 10, 764 - (fx - 624) * 0.03)],
               value=SOFT, alpha=135, width=1.7, wob=0.7, seed=seed + 82 + fx,
               passes=1)
    # 등고선 곡선 (왼쪽 위)
    for k, (ccx, ccy, crw, crh) in enumerate(
            ((742, 582, 86, 52), (742, 582, 60, 36), (742, 582, 34, 20))):
        ring = ellipse_poly(ccx, ccy, crw, crh, n=30)
        stroke(md, ring + [ring[0]], value=(125, 125, 129), alpha=150,
               width=1.7, wob=1.0, seed=seed + 85 + k, passes=1)
    # 강 곡선 (오른쪽)
    stroke(md, catmull([(1218, 500), (1152, 578), (1224, 648), (1172, 738)], 8),
           value=(105, 105, 109), alpha=175, width=2.4, wob=0.9, seed=seed + 89,
           passes=1)
    stroke(md, catmull([(1238, 502), (1174, 580), (1244, 650), (1194, 740)], 8),
           value=(130, 130, 134), alpha=140, width=1.8, wob=0.9, seed=seed + 90,
           passes=1)
    # 경로 점선: 아래 왼쪽에서 × 표시까지
    route = [(688, 726), (790, 668), (884, 700), (972, 622), (1072, 640),
             (1168, 562)]
    for (x0, y0), (x1, y1) in zip(route, route[1:]):
        seg_len = math.hypot(x1 - x0, y1 - y0)
        steps = int(seg_len // 26)
        for s_i in range(steps):
            f0 = s_i / max(steps, 1)
            f1 = f0 + 0.45 / max(steps, 1)
            stroke(md, [(x0 + (x1 - x0) * f0, y0 + (y1 - y0) * f0),
                        (x0 + (x1 - x0) * f1, y0 + (y1 - y0) * f1)],
                   value=MID, alpha=200, width=2.4, wob=0.5,
                   seed=seed + 92 + int(x0) + s_i, passes=1)
    for (sx, sy) in route[:-1]:
        dot = ellipse_poly(sx, sy, 6, 6, n=12)
        solid(handprop, [dot])
        _outl(handprop, dot, seed + 96 + int(sx), width=1.7)
    # × 표시 + 작은 산 삼각형들
    stroke(md, [(1152, 544), (1186, 578)], value=INK, alpha=222, width=3.2,
           wob=0.6, seed=seed + 102, passes=1)
    stroke(md, [(1186, 544), (1152, 578)], value=INK, alpha=222, width=3.2,
           wob=0.6, seed=seed + 103, passes=1)
    for (tx, ty) in ((866, 556), (920, 540), (1008, 560)):
        tri = [(tx - 20, ty + 14), (tx, ty - 16), (tx + 20, ty + 14)]
        _outl(handprop, tri, seed + 104 + tx, value=MID, alpha=190, width=2.0)
    # 나침반 장미 (지도 오른쪽 아래 구석)
    rose = ellipse_poly(1236, 700, 26, 26, n=22)
    _outl(handprop, rose, seed + 108, value=MID, alpha=185, width=1.9)
    stroke(md, [(1236, 678), (1236, 722)], value=MID, alpha=190, width=1.9,
           wob=0.5, seed=seed + 109, passes=1)
    stroke(md, [(1214, 700), (1258, 700)], value=MID, alpha=190, width=1.9,
           wob=0.5, seed=seed + 110, passes=1)
    # 지도 모서리를 잡은 손 (front)
    _hand(front, 648, 502, seed + 113, w=25, h=19)
    _hand(front, 1274, 498, seed + 114, w=25, h=19)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ----------------------------------------------------------- 113 signpost
def _build_d_signpost(bubble_c, rx, ry, trails, seed):
    # 113번: 나무 이정표 앞에 서서 올려다보는 사람(옆모습, 왼쪽 보기).
    # 머리 (1150,450), 말풍선은 오른쪽 상단, 이정표는 가운데-왼쪽.
    # 99 crossroads(갈림길 자체)와 다르게 표지판이 주인공이다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=640)
    dl.sun(bg, 272, 158, 44, seed + 5)
    dl.cloud_puff(bg, 520, 118, 100, 31, seed + 8)
    for (gx, gy, s) in ((760, 205, 12), (880, 168, 10)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 먼 능선 + 들판
    stroke(d, catmull([(40, 652), (460, 596), (900, 640), (1340, 600),
                       (1880, 646)], 8),
           value=(140, 140, 144), alpha=95, width=1.7, wob=1.3, seed=seed + 14,
           passes=1)
    dl.ground_hatch(bg, 800, seed + 15)
    # 갈림길: 아래에서 와서 이정표 밑에서 두 갈래로
    stroke(d, [(820, 1080), (700, 760), (430, 668)], value=(120, 120, 124),
           alpha=150, width=2.0, wob=1.2, seed=seed + 17, passes=1)
    stroke(d, [(1120, 1080), (760, 770), (1240, 676)], value=(120, 120, 124),
           alpha=150, width=2.0, wob=1.2, seed=seed + 18, passes=1)
    stroke(d, [(700, 760), (760, 770)], value=(120, 120, 124), alpha=140,
           width=1.8, wob=1.0, seed=seed + 19, passes=1)
    dl.tree_big(bg, 250, 905, 452, seed + 22)
    dl.tree_big(bg, 1712, 912, 486, seed + 26)
    for (gx, gy) in ((470, 955), (560, 1010), (1380, 965), (1520, 1018),
                     (360, 1025)):
        dl.grass_tuft(bg, gx, gy, 1.05, seed + 32 + gx)
    pd = prop.d
    # 이정표 기둥 + 꼭대기 공 + 밑동 돌
    post = [(686, 905), (686, 356), (716, 356), (716, 905)]
    _fill(prop, post, seed + 38, hatch_angle=82, hatch_alpha=52)
    stroke(pd, [(701, 380), (701, 890)], value=SOFT, alpha=120, width=1.6,
           wob=0.8, seed=seed + 41, passes=1)
    ball = ellipse_poly(701, 338, 17, 17, n=18)
    solid(prop, [ball])
    _outl(prop, ball, seed + 42, width=2.3)
    for (sx, sy, sw) in ((648, 902, 44), (716, 908, 52), (778, 900, 38)):
        stone = ellipse_poly(sx, sy, sw, 17, n=20)
        _fill(prop, stone, seed + 44 + int(sx), hatch_angle=80, hatch_alpha=50)
    _shadow(prop, 712, 916, 150, seed + 47)
    # 화살표 판 3개: 왼쪽 위 / 오른쪽 / 왼쪽 아래 (글자 대신 줄)
    boards = [
        ([(701, 388), (462, 344), (420, 372), (466, 404), (701, 444)], -1),
        ([(701, 462), (948, 462), (992, 490), (948, 518), (701, 518)], 1),
        ([(701, 536), (486, 578), (448, 550), (490, 520), (701, 492)], -1),
    ]
    # 아래 판이 가운데 판과 겹치지 않게 순서대로 그림 (위→아래)
    for bi, (board, direc) in enumerate(boards):
        _fill(prop, board, seed + 50 + bi * 6, hatch_angle=4, hatch_alpha=48)
        ys = [p[1] for p in board]
        cy_b = (min(ys) + max(ys)) / 2
        if direc < 0:
            lx0, lx1 = 500, 668
        else:
            lx0, lx1 = 736, 916
        for li in range(2):
            yy = cy_b - 9 + li * 18
            slope = (board[1][1] - board[0][1]) * 0.55
            stroke(pd, [(lx0, yy + (slope if direc < 0 else 0)),
                        (lx1, yy + (0 if direc < 0 else slope))],
                   value=MID, alpha=185, width=2.2, wob=0.6,
                   seed=seed + 53 + bi * 6 + li, passes=1)
        nail = ellipse_poly(701, cy_b, 6, 6, n=12)
        solid(prop, [nail])
        _outl(prop, nail, seed + 55 + bi * 6, width=1.7)
    # 인물: 서서 왼쪽 이정표 올려다보기 + 배낭
    dl.head_profile(head, 1150, 450, 56, seed + 70, facing=-1)
    torso_poly = [(1092, 530), (1218, 522), (1244, 652), (1250, 802),
                  (1096, 802), (1082, 642)]
    _fill(torso, torso_poly, seed + 80, hatch_angle=-40)
    stroke(torso.d, catmull([(1128, 555), (1142, 668), (1148, 792)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 85, passes=1)
    # 배낭 (등 뒤 오른쪽)
    pack = [(1218, 790), (1224, 592), (1262, 540), (1322, 540), (1352, 592),
            (1350, 790)]
    _fill(handprop, pack, seed + 88, hatch_angle=80, hatch_alpha=50, smooth=True)
    flap = [(1236, 632), (1338, 632), (1334, 592), (1240, 592)]
    _outl(handprop, flap, seed + 91, value=MID, alpha=188, width=2.0)
    pocket = [(1252, 748), (1322, 748), (1318, 682), (1256, 682)]
    _outl(handprop, pocket, seed + 92, value=MID, alpha=185, width=2.0)
    stroke(handprop.d, catmull([(1224, 560), (1168, 548), (1136, 596)], 6),
           value=MID, alpha=190, width=3.0, wob=0.8, seed=seed + 93, passes=1)
    # 다리
    leg_f = [(1110, 795), (1158, 795), (1152, 882), (1108, 882)]
    _fill(legs, leg_f, seed + 96, hatch_angle=80)
    leg_b = [(1182, 795), (1230, 795), (1238, 882), (1194, 882)]
    _fill(legs, leg_b, seed + 97, hatch_angle=80)
    shoe_f = [(1068, 882), (1156, 882), (1162, 910), (1062, 910)]
    _fill(legs, shoe_f, seed + 98)
    shoe_b = [(1158, 882), (1242, 882), (1248, 910), (1152, 910)]
    _fill(legs, shoe_b, seed + 99)
    _shadow(legs, 1156, 916, 155, seed + 100)
    # 먼 팔 늘어뜨리고, 가까운 팔은 이마에 손 그늘
    dl.arm_tube(arm, [(1212, 555), (1242, 655), (1254, 740)],
                [(1238, 563), (1266, 660), (1278, 742)], seed + 103)
    _hand(arm, 1264, 754, seed + 104, w=22, h=18)
    dl.arm_tube(arm, [(1112, 550), (1052, 540), (1042, 468)],
                [(1138, 568), (1080, 562), (1070, 482)], seed + 107)
    _hand(arm, 1052, 452, seed + 108, w=24, h=17)
    stroke(arm.d, [(1032, 438), (1006, 430)], value=INK, alpha=205, width=2.3,
           wob=0.6, seed=seed + 109, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ----------------------------------------------------------- 114 backpack
def _build_d_backpack(bubble_c, rx, ry, trails, seed):
    # 114번: 큰 배낭을 메고 걷는 사람(옆모습, 오른쪽 보기). 머리 (950,430),
    # 말풍선은 왼쪽 상단. 75 hike(지팡이)·108 guitar_case(뒷모습)와 다르게
    # 옆모습 + 등 뒤 배낭 + 매트 롤이 주인공이다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=630)
    dl.sun(bg, 1705, 150, 44, seed + 5)
    dl.cloud_puff(bg, 1400, 120, 110, 34, seed + 8)
    dl.cloud_puff(bg, 1105, 96, 90, 28, seed + 9)
    # 산 능선 두 겹
    stroke(d, catmull([(40, 618), (380, 500), (720, 578), (1080, 498),
                       (1460, 572), (1880, 540)], 8),
           value=(135, 135, 139), alpha=130, width=1.9, wob=1.2, seed=seed + 13,
           passes=1)
    ridge = [(40, 1080), (40, 700), (420, 612), (820, 678), (1240, 618),
             (1620, 672), (1880, 640), (1880, 1080)]
    hatch(d, [ridge], angle=-40, spacing=16, value=(145, 145, 149), alpha=40,
          seed=seed + 14, dash=(16, 38, 10), width=1.4)
    stroke(d, catmull(ridge[1:7], 8), value=(120, 120, 124), alpha=160,
           width=2.1, wob=1.2, seed=seed + 15, passes=1)
    dl.ground_hatch(bg, 830, seed + 16)
    # 길
    path = [(560, 1080), (1240, 1080), (1068, 700), (880, 700)]
    hatch(d, [path], angle=4, spacing=26, value=(150, 150, 154), alpha=44,
          seed=seed + 18, dash=(16, 40, 14), width=1.4)
    stroke(d, [(560, 1080), (880, 700)], value=(120, 120, 124), alpha=145,
           width=2.0, wob=1.2, seed=seed + 19, passes=1)
    stroke(d, [(1240, 1080), (1068, 700)], value=(120, 120, 124), alpha=145,
           width=2.0, wob=1.2, seed=seed + 20, passes=1)
    dl.tree_big(bg, 1682, 905, 470, seed + 23)
    dl.tree_big(bg, 238, 895, 420, seed + 27)
    for (gx, gy) in ((450, 955), (580, 1012), (1360, 968), (1505, 1020),
                     (350, 1025)):
        dl.grass_tuft(bg, gx, gy, 1.05, seed + 33 + gx)
    # 배낭 (handprop, 몸통 뒤): 큰 팩 + 덮개 + 옆주머니 + 물병
    pack = [(716, 792), (704, 590), (742, 502), (862, 488), (912, 548),
            (916, 792)]
    _fill(handprop, pack, seed + 40, hatch_angle=80, hatch_alpha=50, smooth=True)
    lid = [(728, 586), (902, 572), (906, 524), (858, 494), (760, 500),
           (724, 538)]
    _outl(handprop, lid, seed + 43, value=MID, alpha=190, width=2.1, smooth=True)
    pocket = [(742, 756), (842, 756), (838, 660), (746, 660)]
    _outl(handprop, pocket, seed + 44, value=MID, alpha=185, width=2.0)
    bottle = [(852, 742), (896, 742), (894, 664), (854, 664)]
    _fill(handprop, bottle, seed + 45, hatch_angle=80, hatch_alpha=56)
    stroke(handprop.d, [(866, 664), (866, 646), (884, 646), (884, 664)],
           value=MID, alpha=190, width=2.2, wob=0.7, seed=seed + 48, passes=1)
    # 매트 롤: 팩 위 가로 원통 + 끈 두 줄
    mat = [(716, 500), (726, 448), (776, 430), (876, 432), (908, 456),
           (904, 502)]
    _fill(handprop, mat, seed + 50, hatch_angle=4, hatch_alpha=52, smooth=True)
    for mx in (764, 852):
        stroke(handprop.d, [(mx, 434), (mx - 2, 500)], value=MID, alpha=190,
               width=2.6, wob=0.7, seed=seed + 53 + mx, passes=1)
    roll_end = ellipse_poly(726, 472, 17, 30, n=20)
    _outl(handprop, roll_end, seed + 55, value=MID, alpha=190, width=2.1)
    spiral = ellipse_poly(726, 472, 8, 16, n=16)
    _outl(handprop, spiral, seed + 56, value=SOFT, alpha=160, width=1.7)
    # 인물: 걷는 옆모습
    dl.head_profile(head, 950, 430, 56, seed + 60, facing=1)
    torso_poly = [(886, 512), (1012, 504), (1040, 648), (1044, 802),
                  (884, 802), (872, 640)]
    _fill(torso, torso_poly, seed + 70, hatch_angle=-40)
    stroke(torso.d, catmull([(922, 538), (936, 660), (942, 792)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 75, passes=1)
    belt = [(882, 700), (1042, 700), (1044, 726), (880, 726)]
    solid(torso, [belt])
    _outl(torso, belt, seed + 76, value=MID, alpha=190, width=2.0)
    buckle = [(952, 704), (982, 704), (982, 722), (952, 722)]
    _outl(torso, buckle, seed + 77, value=MID, alpha=190, width=1.9)
    # 어깨끈: 팩 위에서 어깨를 넘어 가슴으로
    stroke(torso.d, catmull([(896, 512), (948, 512), (982, 576), (986, 648)], 6),
           value=MID, alpha=205, width=5.0, wob=0.8, seed=seed + 78, passes=1)
    # 다리: 앞다리 굽혀 앞으로, 뒷다리 뒤로
    thigh_b = [(908, 795), (974, 795), (884, 880), (822, 860)]
    _fill(legs, thigh_b, seed + 82, hatch_angle=80)
    shin_b = [(822, 860), (884, 880), (842, 948), (800, 934)]
    _fill(legs, shin_b, seed + 83, hatch_angle=80)
    shoe_b = [(796, 932), (850, 952), (846, 978), (790, 960)]
    _fill(legs, shoe_b, seed + 84)
    thigh_f = [(950, 795), (1020, 795), (1076, 862), (1010, 888)]
    _fill(legs, thigh_f, seed + 86, hatch_angle=80)
    shin_f = [(1010, 862), (1076, 862), (1066, 942), (1016, 942)]
    _fill(legs, shin_f, seed + 87, hatch_angle=80)
    shoe_f = [(1004, 942), (1092, 942), (1102, 970), (998, 970)]
    _fill(legs, shoe_f, seed + 88)
    _shadow(legs, 960, 982, 225, seed + 90)
    # 목도리 끝 뒤로 날림
    scarf_tail = [(912, 506), (832, 524), (786, 560), (802, 588), (902, 548)]
    _fill(arm, scarf_tail, seed + 93, hatch_angle=-40, hatch_alpha=62,
          smooth=True)
    wrap = [(904, 494), (974, 490), (978, 520), (906, 524)]
    solid(arm, [wrap])
    _outl(arm, wrap, seed + 96, width=2.2)
    # 팔: 가까운 팔은 어깨끈을 잡고, 먼 팔은 뒤로 흔들림
    dl.arm_tube(arm, [(1002, 538), (1032, 632), (996, 664)],
                [(1030, 546), (1058, 640), (1022, 680)], seed + 99)
    _hand(arm, 992, 656, seed + 100, w=24, h=19)
    dl.arm_tube(arm, [(906, 545), (876, 648), (856, 742)],
                [(932, 553), (902, 654), (882, 746)], seed + 103)
    _hand(arm, 866, 756, seed + 104, w=22, h=18)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# -------------------------------------------------------- 115 harbor_wait
def _build_d_harbor_wait(bubble_c, rx, ry, trails, seed):
    # 115번: 항구에서 가방 위에 앉아 배를 기다리는 사람(옆모습, 오른쪽 보기).
    # 머리 (650,470), 말풍선은 왼쪽 상단, 배는 오른쪽 바다 위.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=545)
    dl.sun(bg, 1635, 152, 42, seed + 5)
    dl.cloud_puff(bg, 1180, 128, 104, 32, seed + 8)
    dl.cloud_puff(bg, 920, 98, 84, 26, seed + 9)
    for (gx, gy, s) in ((1145, 300, 13), (1335, 252, 11), (1525, 322, 12)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 바다: 수평선 + 파도
    dl.horizon(bg, 545, seed + 14, alpha=110)
    dl.waves(bg, seed + 15, [(612, 3), (700, 3), (800, 3), (905, 2)],
             x0=930, x1=1890)
    # 배 (prop): 선체 + 상부 구조 + 굴뚝 + 돛대 + 현창
    pd = prop.d
    hull = [(1072, 560), (1662, 560), (1768, 606), (1708, 656), (1132, 656),
            (1072, 612)]
    _fill(prop, hull, seed + 20, hatch_angle=4, hatch_alpha=50)
    stroke(pd, [(1086, 592), (1728, 592)], value=MID, alpha=185, width=2.2,
           wob=0.8, seed=seed + 23, passes=1)
    for px in range(1160, 1660, 62):
        port = ellipse_poly(px, 622, 11, 11, n=14)
        _outl(prop, port, seed + 24 + px, value=MID, alpha=190, width=1.9)
    deck = [(1172, 560), (1172, 478), (1448, 478), (1448, 560)]
    _fill(prop, deck, seed + 26, hatch_angle=84, hatch_alpha=44)
    for wx in range(1202, 1410, 52):
        win = [(wx, 502), (wx + 34, 502), (wx + 34, 534), (wx, 534)]
        _outl(prop, win, seed + 29 + wx, value=MID, alpha=190, width=1.9)
    bridge_top = [(1248, 478), (1248, 438), (1408, 438), (1408, 478)]
    _fill(prop, bridge_top, seed + 31, hatch_angle=84, hatch_alpha=44)
    for wx in range(1272, 1370, 36):
        win = [(wx, 450), (wx + 24, 450), (wx + 24, 468), (wx, 468)]
        _outl(prop, win, seed + 34 + wx, value=MID, alpha=190, width=1.8)
    funnel = [(1318, 438), (1326, 368), (1386, 368), (1394, 438)]
    _fill(prop, funnel, seed + 36, hatch_angle=80, hatch_alpha=56)
    stroke(pd, [(1324, 392), (1388, 392)], value=MID, alpha=185, width=2.4,
           wob=0.7, seed=seed + 39, passes=1)
    for (sx, sy, sr) in ((1388, 338, 26), (1448, 312, 34), (1522, 292, 42)):
        puff = blob(sx, sy, sr, sr * 0.62, bumps=7, seed=seed + 40 + int(sx),
                    amp=0.14)
        hatch(pd, [puff], angle=-40, spacing=9, value=(140, 140, 144),
              alpha=58, seed=seed + 41 + int(sx), dash=(12, 28, 8), width=1.4)
        stroke(pd, puff + [puff[0]], value=SOFT, alpha=150, width=1.9,
               wob=1.1, seed=seed + 42 + int(sx), passes=1)
    # 돛대 + 삭구 + 깃발
    stroke(pd, [(1562, 560), (1562, 398)], value=(56, 56, 60), alpha=208,
           width=3.2, wob=0.9, seed=seed + 44)
    stroke(pd, [(1506, 452), (1618, 452)], value=(56, 56, 60), alpha=200,
           width=2.6, wob=0.8, seed=seed + 45, passes=1)
    stroke(pd, [(1562, 404), (1736, 580)], value=SOFT, alpha=155, width=1.8,
           wob=0.8, seed=seed + 46, passes=1)
    stroke(pd, [(1562, 404), (1452, 560)], value=SOFT, alpha=145, width=1.8,
           wob=0.8, seed=seed + 47, passes=1)
    flag = [(1562, 398), (1628, 410), (1562, 428)]
    solid(prop, [flag])
    _outl(prop, flag, seed + 48, width=2.1, smooth=True)
    # 선수 물거품
    for (fx, fy) in ((1120, 664), (1240, 672), (1400, 666), (1580, 672),
                     (1710, 662)):
        dl.foam(prop, fx, fy, seed + 50 + int(fx))
    # 부두: 판자 바닥 + 가장자리 + 볼라드 + 로프
    dock = [(40, 1080), (40, 872), (980, 842), (1180, 1080)]
    hatch(d, [dock], angle=4, spacing=24, value=(148, 148, 152), alpha=46,
          seed=seed + 54, dash=(16, 40, 14), width=1.4)
    stroke(d, [(40, 872), (980, 842)], value=(105, 105, 109), alpha=185,
           width=2.6, wob=1.0, seed=seed + 55, passes=1)
    for k in range(4):
        yy = 905 + k * 44
        stroke(d, [(60, yy), (1010 - k * 30, yy - 26)], value=(140, 140, 144),
               alpha=105, width=1.6, wob=0.9, seed=seed + 56 + k, passes=1)
    bollard = [(918, 856), (918, 786), (946, 766), (984, 766), (1002, 786),
               (1002, 856)]
    _fill(prop, bollard, seed + 61, hatch_angle=80, hatch_alpha=56, smooth=True)
    for i, (crw, crh) in enumerate(((86, 24), (62, 18), (40, 12))):
        coil = ellipse_poly(1062, 868, crw, crh, n=28)
        stroke(pd, coil + [coil[0]], value=MID, alpha=192 - i * 24, width=2.4,
               wob=1.0, seed=seed + 64 + i)
    stroke(pd, catmull([(1002, 800), (1032, 836), (1048, 858)], 6),
           value=MID, alpha=185, width=2.4, wob=0.8, seed=seed + 67, passes=1)
    # 상자 더미 (왼쪽)
    crate1 = [(150, 762), (382, 762), (382, 902), (150, 902)]
    _fill(prop, crate1, seed + 69, hatch_angle=80, hatch_alpha=44)
    stroke(pd, [(150, 762), (382, 902)], value=SOFT, alpha=140, width=1.9,
           wob=0.8, seed=seed + 72, passes=1)
    stroke(pd, [(382, 762), (150, 902)], value=SOFT, alpha=140, width=1.9,
           wob=0.8, seed=seed + 73, passes=1)
    crate2 = [(196, 648), (356, 648), (356, 762), (196, 762)]
    _fill(prop, crate2, seed + 74, hatch_angle=84, hatch_alpha=44)
    stroke(pd, [(196, 705), (356, 705)], value=SOFT, alpha=140, width=1.8,
           wob=0.8, seed=seed + 77, passes=1)
    # 앉은 가방 + 발밑 작은 가방
    _suitcase(prop, 512, 748, 792, 902, seed + 79)
    _suitcase(prop, 812, 826, 922, 902, seed + 84)
    _shadow(prop, 652, 910, 210, seed + 87)
    # 인물: 가방 위에 앉아 바다 보기
    dl.head_profile(head, 650, 470, 56, seed + 90, facing=1)
    torso_poly = [(588, 542), (716, 534), (742, 640), (738, 756), (600, 756),
                  (576, 632)]
    _fill(torso, torso_poly, seed + 100, hatch_angle=-40)
    stroke(torso.d, catmull([(624, 565), (638, 658), (644, 745)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 105, passes=1)
    thigh = [(688, 724), (892, 736), (886, 790), (750, 788)]
    _fill(legs, thigh, seed + 109, hatch_angle=80)
    shin = [(846, 752), (892, 752), (886, 888), (844, 888)]
    _fill(legs, shin, seed + 110, hatch_angle=80)
    shoe = [(834, 888), (898, 888), (912, 914), (828, 914)]
    _fill(legs, shoe, seed + 111)
    far = [(780, 752), (818, 752), (824, 888), (790, 888)]
    stroke(legs.d, far + [far[0]], value=(124, 124, 128), alpha=140, width=2.1,
           wob=1.5, seed=seed + 113, passes=1)
    # 팔: 무릎 위에 얹음
    dl.arm_tube(arm, [(700, 562), (782, 662), (846, 724)],
                [(728, 572), (808, 678), (868, 734)], seed + 116)
    _hand(arm, 852, 730, seed + 117, w=25, h=18)
    dl.arm_tube(arm, [(640, 568), (700, 668), (772, 726)],
                [(668, 576), (726, 678), (794, 732)], seed + 120)
    _hand(arm, 780, 730, seed + 121, w=24, h=17)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------- 116 rest_stop
def _build_d_rest_stop(bubble_c, rx, ry, trails, seed):
    # 116번: 휴게소 피크닉 탁자에서 쉬는 사람(옆모습, 오른쪽 보기).
    # 머리 (800,460), 말풍선은 오른쪽 상단, 뒤쪽 도로에 자동차 한 대.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=560)
    dl.cloud_puff(bg, 1180, 118, 104, 32, seed + 5)
    dl.cloud_puff(bg, 1500, 168, 88, 27, seed + 6)
    for (gx, gy, s) in ((1060, 205, 12), (1185, 168, 10)):
        dl.gull(bg, gx, gy, s, seed + 8 + gx)
    # 먼 산
    stroke(d, catmull([(40, 568), (420, 478), (800, 545), (1200, 482),
                       (1600, 542), (1880, 510)], 8),
           value=(135, 135, 139), alpha=130, width=1.9, wob=1.2, seed=seed + 12,
           passes=1)
    ridge = [(40, 700), (40, 600), (460, 530), (900, 588), (1340, 536),
             (1720, 584), (1880, 562), (1880, 700)]
    hatch(d, [ridge], angle=-40, spacing=16, value=(145, 145, 149), alpha=38,
          seed=seed + 13, dash=(16, 38, 10), width=1.4)
    # 도로 띠 + 가운데 점선
    road = [(40, 578), (1880, 578), (1880, 682), (40, 682)]
    hatch(d, [road], angle=4, spacing=20, value=(148, 148, 152), alpha=50,
          seed=seed + 15, dash=(16, 40, 12), width=1.4)
    stroke(d, [(40, 578), (1880, 578)], value=(115, 115, 119), alpha=170,
           width=2.2, wob=1.0, seed=seed + 16, passes=1)
    stroke(d, [(40, 682), (1880, 682)], value=(115, 115, 119), alpha=170,
           width=2.2, wob=1.0, seed=seed + 17, passes=1)
    for dx in range(120, 1840, 150):
        if 1240 < dx < 1820:
            continue  # 자동차 자리
        stroke(d, [(dx, 630), (dx + 72, 630)], value=SOFT, alpha=150,
               width=2.6, wob=0.7, seed=seed + 18 + dx, passes=1)
    dl.ground_hatch(bg, 800, seed + 20)
    pd = prop.d
    # 자동차 (오른쪽 도로 위): 약 1.6배 키우고 비례를 자동차답게.
    # 차체 + 캐빈(지붕·창 2개) + 바퀴 + 문·손잡이·전조등.
    car_body = [(1306, 648), (1312, 596), (1360, 578), (1560, 574),
                (1684, 586), (1736, 604), (1756, 630), (1752, 648)]
    _fill(prop, car_body, seed + 24, hatch_angle=80, hatch_alpha=50, smooth=True)
    cabin = [(1396, 580), (1436, 512), (1596, 508), (1652, 580)]
    _fill(prop, cabin, seed + 27, hatch_angle=80, hatch_alpha=44, smooth=True)
    for win in ([(1418, 578), (1448, 526), (1510, 524), (1512, 578)],
                [(1526, 578), (1528, 524), (1588, 524), (1628, 578)]):
        _outl(prop, win, seed + 30 + int(win[0][0]), value=MID, alpha=190,
              width=1.9)
    # 옆면 벨트선 + 문 윤곽 + 손잡이 + 사이드미러
    stroke(pd, [(1320, 614), (1752, 614)], value=MID, alpha=180, width=2.0,
           wob=0.7, seed=seed + 32, passes=1)
    door = [(1452, 584), (1596, 582), (1598, 644), (1454, 644)]
    _outl(prop, door, seed + 33, value=MID, alpha=175, width=1.9)
    stroke(pd, [(1546, 600), (1582, 600)], value=INK, alpha=200, width=2.6,
           wob=0.6, seed=seed + 34, passes=1)
    mirror = [(1640, 556), (1672, 552), (1674, 576), (1644, 578)]
    solid(prop, [mirror])
    _outl(prop, mirror, seed + 35, value=MID, alpha=190, width=1.9)
    # 전조등(오른쪽) + 후미등(왼쪽) + 범퍼선
    lamp_f = ellipse_poly(1742, 622, 13, 10, n=14)
    solid(prop, [lamp_f])
    _outl(prop, lamp_f, seed + 36, value=MID, alpha=195, width=1.9)
    lamp_r = [(1312, 612), (1330, 612), (1330, 630), (1312, 630)]
    _outl(prop, lamp_r, seed + 37, value=MID, alpha=190, width=1.9)
    stroke(pd, [(1308, 640), (1360, 640)], value=MID, alpha=175, width=2.2,
           wob=0.6, seed=seed + 38, passes=1)
    stroke(pd, [(1708, 640), (1758, 640)], value=MID, alpha=175, width=2.2,
           wob=0.6, seed=seed + 39, passes=1)
    for wx in (1412, 1648):
        wheel = ellipse_poly(wx, 646, 38, 38, n=24)
        solid(prop, [wheel])
        _outl(prop, wheel, seed + 40 + wx, width=2.6)
        hub = ellipse_poly(wx, 646, 15, 15, n=16)
        _outl(prop, hub, seed + 41 + wx, value=MID, alpha=190, width=1.9)
        for (hx, hy) in ((wx - 15, 646), (wx + 15, 646), (wx, 631), (wx, 661)):
            stroke(pd, [(wx, 646), (hx, hy)], value=SOFT, alpha=150, width=1.6,
                   wob=0.5, seed=seed + 42 + wx + int(hx), passes=1)
    _shadow(prop, 1530, 690, 270, seed + 43)
    # 도로 표지판 (왼쪽)
    stroke(pd, [(196, 512), (196, 812)], value=(56, 56, 60), alpha=202,
           width=3.2, wob=1.0, seed=seed + 38)
    sign = [(104, 428), (288, 428), (288, 516), (104, 516)]
    _fill(prop, sign, seed + 39, hatch_angle=84, hatch_alpha=46)
    stroke(pd, [(132, 472), (228, 472)], value=MID, alpha=195, width=3.0,
           wob=0.7, seed=seed + 42, passes=1)
    stroke(pd, [(228, 472), (206, 452)], value=MID, alpha=195, width=3.0,
           wob=0.7, seed=seed + 43, passes=1)
    stroke(pd, [(228, 472), (206, 492)], value=MID, alpha=195, width=3.0,
           wob=0.7, seed=seed + 44, passes=1)
    stroke(pd, [(132, 496), (196, 496)], value=SOFT, alpha=160, width=2.2,
           wob=0.6, seed=seed + 45, passes=1)
    # 큰 나무 그늘 (왼쪽 뒤)
    dl.tree_big(bg, 408, 912, 520, seed + 47)
    for (gx, gy) in ((560, 960), (1420, 955), (1560, 1012), (300, 1018)):
        dl.grass_tuft(bg, gx, gy, 1.05, seed + 51 + gx)
    # 피크닉 탁자: 상판 + A자 다리 + 양쪽 벤치
    top = [(892, 652), (1292, 652), (1292, 682), (892, 682)]
    _fill(prop, top, seed + 55, hatch_angle=4, hatch_alpha=52)
    for yy in (662,):
        stroke(pd, [(900, yy), (1284, yy)], value=SOFT, alpha=130, width=1.6,
               wob=0.7, seed=seed + 58, passes=1)
    for (x0, x1) in ((948, 1052), (1132, 1236)):
        stroke(pd, [(x0, 682), (x0 - 58, 902)], value=(48, 48, 52), alpha=202,
               width=2.8, wob=1.3, seed=seed + 59 + x0)
        stroke(pd, [(x1, 682), (x1 + 58, 902)], value=MID, alpha=170,
               width=2.2, wob=1.3, seed=seed + 60 + x0)
    bench_near = [(648, 748), (1010, 748), (1010, 776), (648, 776)]
    _fill(prop, bench_near, seed + 62, hatch_angle=4, hatch_alpha=50)
    bench_far = [(1174, 748), (1448, 748), (1448, 776), (1174, 776)]
    _fill(prop, bench_far, seed + 65, hatch_angle=4, hatch_alpha=44)
    _shadow(prop, 1050, 912, 380, seed + 68)
    # 탁자 위 컵 + 펼친 지도
    mug = [(1002, 598), (1066, 598), (1060, 652), (1008, 652)]
    _fill(prop, mug, seed + 70, hatch_angle=80, hatch_alpha=52)
    handle = catmull([(1064, 612), (1094, 618), (1092, 640), (1062, 644)], 6)
    stroke(pd, handle, value=MID, alpha=195, width=2.6, wob=0.8,
           seed=seed + 73, passes=1)
    for sx in (1022, 1046):
        stroke(pd, catmull([(sx, 584), (sx - 8, 562), (sx + 4, 540)], 6),
               value=SOFT, alpha=145, width=1.8, wob=0.8, seed=seed + 74 + sx,
               passes=1)
    sheet = [(1112, 624), (1268, 616), (1288, 650), (1132, 658)]
    solid(prop, [sheet])
    _outl(prop, sheet, seed + 76, value=MID, alpha=192, width=2.0)
    stroke(pd, [(1200, 620), (1210, 654)], value=SOFT, alpha=140, width=1.6,
           wob=0.6, seed=seed + 77, passes=1)
    stroke(pd, catmull([(1136, 646), (1178, 630), (1224, 642), (1262, 628)], 6),
           value=MID, alpha=180, width=1.9, wob=0.7, seed=seed + 78, passes=1)
    # 인물: 벤치에 앉아 오른쪽 보기
    dl.head_profile(head, 800, 460, 56, seed + 82, facing=1)
    torso_poly = [(736, 532), (864, 524), (890, 642), (886, 756), (748, 756),
                  (724, 632)]
    _fill(torso, torso_poly, seed + 92, hatch_angle=-40)
    stroke(torso.d, catmull([(772, 555), (786, 652), (792, 745)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 97, passes=1)
    thigh = [(842, 722), (1032, 734), (1026, 786), (896, 784)]
    _fill(legs, thigh, seed + 101, hatch_angle=80)
    shin = [(988, 750), (1034, 750), (1028, 888), (986, 888)]
    _fill(legs, shin, seed + 102, hatch_angle=80)
    shoe = [(976, 888), (1042, 888), (1056, 914), (970, 914)]
    _fill(legs, shoe, seed + 103)
    far = [(922, 750), (960, 750), (966, 888), (932, 888)]
    stroke(legs.d, far + [far[0]], value=(124, 124, 128), alpha=140, width=2.1,
           wob=1.5, seed=seed + 105, passes=1)
    # 팔: 가까운 팔 탁자 위 컵 쪽, 먼 팔 허벅지 위
    dl.arm_tube(arm, [(850, 552), (932, 622), (986, 636)],
                [(878, 562), (956, 646), (1002, 654)], seed + 108)
    _hand(arm, 990, 640, seed + 109, w=24, h=18)
    dl.arm_tube(arm, [(788, 558), (848, 658), (922, 720)],
                [(816, 566), (874, 668), (946, 726)], seed + 112)
    _hand(arm, 934, 724, seed + 113, w=24, h=17)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# -------------------------------------------------------- 117 night_train
def _build_d_night_train(bubble_c, rx, ry, trails, seed):
    # 117번: 밤 기차 침대칸에서 자는 사람. 머리 (620,640),
    # 말풍선은 오른쪽 상단, 창은 왼쪽 위, 침대는 가로로 길게.
    # 91 dream(집 침대)·78 nap(소파)과 다르게 칸막이·창틀·사다리를 강조.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_night(bg, seed, bubble=(1400, 260, 430, 200), bottom=945)
    # 벽 패널 가로선 + 바닥
    stroke(d, [(50, 560), (1870, 560)], value=(120, 120, 124), alpha=70,
           width=1.5, wob=1.0, seed=seed + 4, passes=1)
    stroke(d, [(50, 945), (1870, 945)], value=(120, 120, 124), alpha=90,
           width=1.8, wob=1.0, seed=seed + 5, passes=1)
    dl.ground_hatch(bg, 985, seed + 6)
    pd = prop.d
    # 창 (왼쪽 위): 틀 + 달 + 별 + 먼 언덕
    win = [(356, 266), (748, 266), (748, 536), (356, 536)]
    _fill(bg, win, seed + 10, hatch_angle=86, hatch_alpha=34)
    win_in = [(384, 294), (720, 294), (720, 508), (384, 508)]
    _outl(bg, win_in, seed + 13, value=MID, alpha=195, width=2.3)
    dl.moon(bg, 612, 382, 38, seed + 15)
    dl.stars(bg, seed + 17, bubble=None, n=16, y_max=470,
             avoid=((612, 382, 70),))
    stroke(d, catmull([(384, 508), (384, 462), (500, 428), (620, 458),
                       (720, 438), (720, 508)], 6),
           value=(105, 105, 109), alpha=175, width=2.2, wob=0.9, seed=seed + 19,
           passes=1)
    hatch(d, [[(384, 508), (384, 462), (500, 428), (620, 458), (720, 438),
               (720, 508)]],
          angle=-40, spacing=12, value=(125, 125, 129), alpha=60,
          seed=seed + 20, dash=(14, 32, 9), width=1.4)
    stroke(pd, [(552, 294), (552, 508)], value=SOFT, alpha=135, width=1.8,
           wob=0.7, seed=seed + 21, passes=1)
    # 커튼: 창 위쪽에 걷어 올린 천
    curt = [(356, 266), (748, 266), (736, 330), (640, 308), (520, 332),
            (420, 310), (368, 332)]
    _fill(prop, curt, seed + 23, hatch_angle=82, hatch_alpha=62, smooth=True)
    # 매달린 등 (창과 말풍선 사이)
    stroke(pd, [(838, 110), (838, 300)], value=MID, alpha=190, width=2.4,
           wob=0.8, seed=seed + 27, passes=1)
    shade = [(786, 300), (890, 300), (916, 372), (760, 372)]
    _fill(prop, shade, seed + 28, hatch_angle=80, hatch_alpha=58)
    bulb = ellipse_poly(838, 384, 15, 15, n=16)
    solid(prop, [bulb])
    _outl(prop, bulb, seed + 31, value=MID, alpha=200, width=2.0)
    cone = [(772, 388), (904, 388), (992, 700), (692, 700)]
    hatch(pd, [cone], angle=84, spacing=12, value=(150, 150, 154), alpha=40,
          seed=seed + 32, dash=(16, 36, 10), width=1.4)
    # 짐 선반 (오른쪽 위) + 가방. 말풍선 윤곽에 걸치지 않게 내리고 줄였다.
    stroke(pd, [(1052, 556), (1568, 556)], value=(70, 70, 74), alpha=200,
           width=3.2, wob=0.9, seed=seed + 35, passes=1)
    for bx in (1110, 1510):
        stroke(pd, [(bx, 556), (bx - 30, 510)], value=MID, alpha=180,
               width=2.4, wob=0.8, seed=seed + 36 + bx, passes=1)
    _suitcase(prop, 1100, 486, 1292, 554, seed + 38)
    # 침대 틀: 기둥 + 매트리스 받침 + 사다리
    for px in (292, 1568):
        post = [(px, 556), (px + 26, 556), (px + 26, 945), (px, 945)]
        _fill(prop, post, seed + 43 + px, hatch_angle=82, hatch_alpha=50)
    platform = [(292, 706), (1594, 706), (1594, 748), (292, 748)]
    _fill(prop, platform, seed + 46, hatch_angle=4, hatch_alpha=50)
    for ry_ in (600, 668, 736, 804, 872):
        stroke(pd, [(1502, ry_), (1568, ry_)], value=MID, alpha=195, width=3.0,
               wob=0.8, seed=seed + 49 + ry_, passes=1)
    stroke(pd, [(1502, 556), (1502, 945)], value=(70, 70, 74), alpha=198,
           width=3.0, wob=0.9, seed=seed + 50)
    # 침대 아래 가방 + 신발 한 켤레
    _suitcase(prop, 692, 812, 912, 938, seed + 52)
    for (sx, sy) in ((1152, 912), (1246, 918)):
        shoe = [(sx, sy), (sx + 76, sy), (sx + 84, sy + 24), (sx - 6, sy + 24)]
        _fill(prop, shoe, seed + 57 + sx, hatch_angle=80, hatch_alpha=52)
    _shadow(prop, 945, 948, 560, seed + 59)
    # 베개 (키움)
    pillow = [(356, 706), (356, 640), (412, 612), (584, 612), (632, 642),
              (632, 706)]
    _fill(prop, pillow, seed + 62, hatch_angle=80, hatch_alpha=42, smooth=True)
    stroke(pd, catmull([(412, 644), (494, 630), (580, 644)], 6),
           value=SOFT, alpha=140, width=1.7, wob=0.8, seed=seed + 65, passes=1)
    # 담요 덮인 몸통 (torso): 가슴·무릎·발 봉긋함으로 볼륨을 살림
    blanket = [(668, 706), (676, 618), (760, 578), (900, 590), (1040, 596),
               (1160, 578), (1290, 594), (1400, 600), (1462, 572), (1512, 632),
               (1514, 706)]
    _fill(torso, blanket, seed + 68, hatch_angle=-40, hatch_alpha=52,
          smooth=True)
    for (fx, fy) in ((830, 590), (1010, 598), (1190, 586)):
        stroke(torso.d, catmull([(fx, fy), (fx - 14, 652), (fx - 6, 702)], 6),
               value=(105, 105, 109), alpha=135, width=1.7, wob=0.8,
               seed=seed + 71 + fx, passes=1)
    stroke(torso.d, [(668, 682), (1512, 682)], value=SOFT, alpha=125,
           width=1.7, wob=0.8, seed=seed + 72, passes=1)
    # 머리: 베개 위 옆얼굴 (감은 눈) + 머리카락. 조금 키웠다.
    hd = head.d
    face = ellipse_poly(624, 632, 62, 57, n=30)
    solid(head, [face])
    _outl(head, face, seed + 75, width=2.8)
    hair = [(568, 600), (596, 570), (656, 568), (688, 600), (678, 640),
            (642, 612), (596, 614), (572, 636)]
    _fill(head, hair, seed + 77, hatch_angle=80, hatch_alpha=85, smooth=True)
    stroke(hd, catmull([(634, 640), (650, 647), (666, 640)], 5),
           value=INK, alpha=215, width=2.3, wob=0.6, seed=seed + 80, passes=1)
    stroke(hd, [(674, 652), (688, 663), (674, 670)], value=MID, alpha=190,
           width=2.0, wob=0.6, seed=seed + 81, passes=1)
    stroke(hd, [(648, 680), (668, 680)], value=SOFT, alpha=165, width=1.8,
           wob=0.6, seed=seed + 82, passes=1)
    ear = ellipse_poly(608, 646, 11, 14, n=14)
    _outl(head, ear, seed + 83, value=MID, alpha=175, width=1.8)
    # 담요 위 팔: 굽혀서 손이 가슴께
    dl.arm_tube(arm, [(712, 630), (806, 606), (884, 634)],
                [(718, 658), (812, 636), (882, 658)], seed + 86)
    _hand(arm, 894, 640, seed + 87, w=25, h=18)
    # 머리맡 책 한 권
    book = [(430, 706), (526, 698), (534, 722), (438, 730)]
    solid(front, [book])
    _outl(front, book, seed + 90, value=MID, alpha=192, width=2.0)
    stroke(front.d, [(482, 702), (488, 726)], value=SOFT, alpha=150, width=1.6,
           wob=0.6, seed=seed + 91, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------ 118 compass
def _build_d_compass(bubble_c, rx, ry, trails, seed):
    # 118번: 들판에서 나침반을 들여다보는 사람(옆모습, 오른쪽 보기).
    # 머리 (900,440), 말풍선은 왼쪽 상단, 나침반은 손 앞 (1086,612).
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=620)
    dl.sun(bg, 1688, 156, 44, seed + 5)
    dl.cloud_puff(bg, 1385, 120, 106, 33, seed + 8)
    for (gx, gy, s) in ((1210, 212, 12), (1332, 175, 10)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 산 능선 두 겹 + 들판 + 길
    stroke(d, catmull([(40, 612), (400, 492), (760, 570), (1140, 490),
                       (1520, 566), (1880, 532)], 8),
           value=(135, 135, 139), alpha=130, width=1.9, wob=1.2, seed=seed + 13,
           passes=1)
    ridge = [(40, 1080), (40, 692), (460, 606), (900, 672), (1340, 612),
             (1720, 666), (1880, 636), (1880, 1080)]
    hatch(d, [ridge], angle=-40, spacing=16, value=(145, 145, 149), alpha=38,
          seed=seed + 14, dash=(16, 38, 10), width=1.4)
    stroke(d, catmull(ridge[1:7], 8), value=(120, 120, 124), alpha=160,
           width=2.1, wob=1.2, seed=seed + 15, passes=1)
    dl.ground_hatch(bg, 840, seed + 16)
    path = [(700, 1080), (1220, 1080), (1058, 716), (912, 716)]
    hatch(d, [path], angle=4, spacing=26, value=(150, 150, 154), alpha=42,
          seed=seed + 18, dash=(16, 40, 14), width=1.4)
    stroke(d, [(700, 1080), (912, 716)], value=(120, 120, 124), alpha=145,
           width=2.0, wob=1.2, seed=seed + 19, passes=1)
    stroke(d, [(1220, 1080), (1058, 716)], value=(120, 120, 124), alpha=145,
           width=2.0, wob=1.2, seed=seed + 20, passes=1)
    dl.tree_big(bg, 262, 905, 452, seed + 23)
    dl.tree_big(bg, 1692, 912, 484, seed + 27)
    for (gx, gy) in ((480, 955), (600, 1012), (1370, 968), (1515, 1018),
                     (370, 1025)):
        dl.grass_tuft(bg, gx, gy, 1.05, seed + 33 + gx)
    # 인물: 서서 고개를 푹 숙임. head_profile을 그대로 쓰면 고개 숙인
    # 표현이 약해서, 옆얼굴 윤곽을 38도쯤 기울인 맞춤 머리로 그린다.
    # 머리 중심은 (900,440) 그대로, 얼굴은 아래쪽 나침반을 향한다.
    hd = head.d
    neck = [(866, 462), (900, 484), (906, 524), (862, 524)]
    solid(head, [neck])
    stroke(hd, [(866, 462), (862, 524)], value=(54, 54, 58), alpha=195,
           width=2.2, wob=1.0, seed=seed + 40, passes=1)
    stroke(hd, [(900, 484), (906, 524)], value=(54, 54, 58), alpha=195,
           width=2.2, wob=1.0, seed=seed + 41, passes=1)
    face = [(902, 388), (945, 415), (949, 446), (933, 455), (936, 469),
            (923, 467), (921, 474), (912, 476), (892, 478), (861, 463),
            (850, 454)]
    solid(head, [face + [face[0]]])
    stroke(hd, catmull(face, 9), value=(40, 40, 44), alpha=225, width=3.0,
           wob=1.2, seed=seed + 42)
    hair = [(902, 388), (945, 415), (949, 446), (944, 435), (920, 405),
            (882, 394), (855, 412), (845, 437), (850, 454), (865, 434),
            (876, 407)]
    solid(head, [hair])
    hatch(hd, [hair], angle=80, spacing=6, value=(70, 70, 74), alpha=120,
          seed=seed + 43, dash=(10, 20, 6), width=1.8)
    stroke(hd, catmull(hair, 10), value=(40, 40, 44), alpha=225, width=3.0,
           wob=1.2, seed=seed + 44)
    # 감은 눈: 아래를 향한 기울기로
    stroke(hd, catmull([(906, 444), (918, 452), (930, 456)], 5),
           value=(48, 48, 52), alpha=215, width=2.3, wob=0.7, seed=seed + 45)
    # 귀 + 입
    ear_arc = []
    for deg in (100, 140, 180, 220, 260):
        a = math.radians(deg)
        ear_arc.append((876 + 8 * math.cos(a), 425 + 12 * math.sin(a)))
    stroke(hd, catmull(ear_arc, 6), value=(70, 70, 74), alpha=150, width=1.8,
           wob=0.7, seed=seed + 46, passes=1)
    stroke(hd, [(908, 468), (916, 474)], value=(84, 84, 88), alpha=165,
           width=1.7, wob=0.5, seed=seed + 47, passes=1)
    torso_poly = [(836, 520), (962, 512), (990, 652), (994, 802),
                  (838, 802), (824, 642)]
    _fill(torso, torso_poly, seed + 50, hatch_angle=-40)
    stroke(torso.d, catmull([(874, 545), (888, 665), (894, 792)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 55, passes=1)
    belt = [(836, 692), (992, 692), (994, 718), (834, 718)]
    solid(torso, [belt])
    _outl(torso, belt, seed + 56, value=MID, alpha=190, width=2.0)
    # 작은 배낭 (등 뒤 왼쪽)
    pack = [(748, 748), (742, 588), (778, 538), (848, 534), (874, 584),
            (872, 748)]
    _fill(handprop, pack, seed + 58, hatch_angle=80, hatch_alpha=50, smooth=True)
    flap = [(762, 626), (858, 622), (854, 584), (766, 586)]
    _outl(handprop, flap, seed + 61, value=MID, alpha=188, width=2.0)
    stroke(handprop.d, catmull([(852, 556), (906, 548), (934, 592)], 6),
           value=MID, alpha=190, width=3.0, wob=0.8, seed=seed + 62, passes=1)
    # 다리
    leg_l = [(858, 795), (908, 795), (904, 882), (856, 882)]
    _fill(legs, leg_l, seed + 65, hatch_angle=80)
    leg_r = [(930, 795), (980, 795), (988, 882), (940, 882)]
    _fill(legs, leg_r, seed + 66, hatch_angle=80)
    shoe_l = [(824, 882), (910, 882), (918, 910), (818, 910)]
    _fill(legs, shoe_l, seed + 67)
    shoe_r = [(934, 882), (1020, 882), (1028, 910), (928, 910)]
    _fill(legs, shoe_r, seed + 68)
    _shadow(legs, 925, 916, 160, seed + 70)
    # 목도리 끝 뒤로
    scarf_tail = [(868, 514), (792, 532), (750, 566), (764, 592), (858, 554)]
    _fill(arm, scarf_tail, seed + 73, hatch_angle=-40, hatch_alpha=62,
          smooth=True)
    wrap = [(860, 502), (928, 498), (932, 528), (862, 532)]
    solid(arm, [wrap])
    _outl(arm, wrap, seed + 76, width=2.2)
    # 팔: 양팔 굽혀 나침반 받침 (나침반을 얼굴 쪽으로 올려 시선이 닿게)
    dl.arm_tube(arm, [(952, 548), (1028, 606), (1048, 660)],
                [(980, 560), (1054, 624), (1074, 668)], seed + 79)
    dl.arm_tube(arm, [(868, 556), (958, 632), (1024, 676)],
                [(894, 570), (982, 652), (1044, 688)], seed + 83)
    _hand(arm, 1058, 682, seed + 84, w=25, h=18)
    _hand(arm, 1114, 686, seed + 85, w=25, h=18)
    # 나침반 (front): 큰 원 + 바늘 + 방위 눈금 + 고리. 중심 (1086,612).
    cd = front.d
    ccx, ccy = 1086, 612
    outer = ellipse_poly(ccx, ccy, 74, 74, n=36)
    solid(front, [outer])
    hatch(cd, [outer], angle=-40, spacing=12, value=(145, 145, 149), alpha=42,
          seed=seed + 88, dash=(14, 32, 9), width=1.4)
    _outl(front, outer, seed + 89, width=3.2)
    inner = ellipse_poly(ccx, ccy, 58, 58, n=32)
    _outl(front, inner, seed + 90, value=MID, alpha=190, width=2.1)
    for deg in range(0, 360, 30):
        a = math.radians(deg)
        ln = 13 if deg % 90 == 0 else 8
        stroke(cd, [(ccx + 58 * math.cos(a), ccy + 58 * math.sin(a)),
                    (ccx + (58 - ln) * math.cos(a),
                     ccy + (58 - ln) * math.sin(a))],
               value=MID, alpha=195, width=2.2, wob=0.5, seed=seed + 91 + deg,
               passes=1)
    # 북쪽 화살표 표시
    stroke(cd, [(ccx, ccy - 52), (ccx - 12, ccy - 30), (ccx + 12, ccy - 30)],
           value=INK, alpha=218, width=2.6, wob=0.6, seed=seed + 94, passes=1)
    # 바늘: 북동쪽 진한 절반 + 남서쪽 옅은 절반
    needle_ne = [(ccx, ccy), (ccx + 22, ccy - 18), (ccx + 46, ccy - 46),
                 (ccx + 18, ccy - 8)]
    fill_ink(cd, [needle_ne], angle=50, value=(42, 42, 46), alpha=185,
             seed=seed + 95, spacing=2.6, width=2.4)
    _outl(front, needle_ne, seed + 96, width=2.1)
    needle_sw = [(ccx, ccy), (ccx - 22, ccy + 18), (ccx - 46, ccy + 46),
                 (ccx - 18, ccy + 8)]
    solid(front, [needle_sw])
    _outl(front, needle_sw, seed + 97, value=MID, alpha=200, width=2.1)
    hub = ellipse_poly(ccx, ccy, 9, 9, n=14)
    solid(front, [hub])
    _outl(front, hub, seed + 98, width=2.0)
    ring = ellipse_poly(ccx, ccy - 88, 15, 17, n=18)
    _outl(front, ring, seed + 99, value=MID, alpha=200, width=2.4)
    stroke(cd, [(ccx, ccy - 72), (ccx, ccy - 58)], value=MID, alpha=200,
           width=2.6, wob=0.6, seed=seed + 100, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# -------------------------------------------------------- 119 tunnel_exit
def _build_d_tunnel_exit(bubble_c, rx, ry, trails, seed):
    # 119번: 어두운 터널 아치를 빠져나와 빛 쪽으로 걷는 뒷모습.
    # 머리 (1150,480), 말풍선은 왼쪽 상단 밝은 하늘 위.
    # 어둠(오른쪽 터널) → 빛(왼쪽 풍경) 대비가 핵심이다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=640)
    dl.sun(bg, 905, 175, 42, seed + 5)
    dl.cloud_puff(bg, 640, 128, 96, 29, seed + 8)
    for (gx, gy, s) in ((760, 268, 12), (862, 232, 10)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 밝은 쪽 언덕 + 들판 + 나무
    stroke(d, catmull([(40, 655), (360, 588), (700, 640), (1020, 606)], 8),
           value=(140, 140, 144), alpha=100, width=1.8, wob=1.3, seed=seed + 14,
           passes=1)
    dl.ground_hatch(bg, 820, seed + 15)
    dl.tree_big(bg, 282, 892, 430, seed + 18)
    for (gx, gy) in ((480, 955), (600, 1012), (360, 1022)):
        dl.grass_tuft(bg, gx, gy, 1.05, seed + 23 + gx)
    # 길: 터널 입구에서 왼쪽 아래로
    path = [(430, 1080), (1230, 1080), (1180, 880), (1010, 880)]
    hatch(d, [path], angle=4, spacing=26, value=(150, 150, 154), alpha=42,
          seed=seed + 27, dash=(16, 40, 14), width=1.4)
    stroke(d, [(430, 1080), (1010, 880)], value=(120, 120, 124), alpha=145,
           width=2.0, wob=1.2, seed=seed + 28, passes=1)
    for (sx, sy, sw) in ((880, 1018, 105), (952, 958, 76), (1002, 912, 52)):
        st = ellipse_poly(sx, sy, sw, sw * 0.16, n=22)
        stroke(d, st + [st[0]], value=SOFT, alpha=135, width=1.7, wob=0.9,
               seed=seed + 29 + int(sy), passes=1)
    pd = prop.d
    # 바위벽 (오른쪽): 불규칙한 왼쪽 가장자리. 아치 왼쪽 경계(x1145)가
    # 인물 몸통 가운데를 지나도록 벽과 아치를 오른쪽으로 밀었다.
    # 인물 왼쪽 절반은 밝은 풍경 쪽, 오른쪽 절반은 어둠 안에 걸친다.
    rock = [(1120, 1080), (1130, 760), (1140, 470), (1180, 230), (1300, 60),
            (1450, 0), (1920, 0), (1920, 1080)]
    _fill(prop, rock, seed + 33, hatch_angle=-40, hatch_alpha=62)
    # 바위 결: 짧은 사선들
    rnd = random.Random(seed + 36)
    for k in range(26):
        rx0 = rnd.randint(1200, 1860)
        ry0 = rnd.randint(60, 980)
        stroke(pd, [(rx0, ry0), (rx0 + rnd.randint(28, 74), ry0 + rnd.randint(14, 40))],
               value=(105, 105, 109), alpha=120, width=1.7, wob=0.9,
               seed=seed + 37 + k, passes=1)
    # 터널 아치 입구: 어두운 내부
    def arch_pts(cx, cy, rw_, rh, y_bot):
        pts = [(cx - rw_, y_bot), (cx - rw_, cy)]
        for deg in range(180, -1, -9):
            a = math.radians(deg)
            pts.append((cx + rw_ * math.cos(a), cy - rh * math.sin(a)))
        pts.append((cx + rw_, y_bot))
        return pts
    arch = arch_pts(1505, 470, 360, 285, 1080)
    solid(prop, [arch])
    hatch(pd, [arch], angle=80, spacing=10, value=(52, 52, 56), alpha=150,
          seed=seed + 40, dash=(14, 34, 9), width=2.0)
    hatch(pd, [arch], angle=-35, spacing=14, value=(66, 66, 70), alpha=105,
          seed=seed + 41, dash=(14, 34, 9), width=1.7)
    _outl(prop, arch, seed + 42, width=3.6)
    # 안쪽 아치 링 두 겹 (깊이감)
    for (rw_, rh, al) in ((315, 248, 150), (272, 212, 115)):
        ring = arch_pts(1505, 470, rw_, rh, 1080)
        stroke(pd, ring, value=(96, 96, 100), alpha=al, width=2.4, wob=1.0,
               seed=seed + 43 + int(rw_), passes=1)
    # 터널 안 벽등 두 개
    for (lx, ly_) in ((1700, 450), (1810, 600)):
        glow = ellipse_poly(lx, ly_, 54, 40, n=22)
        hatch(pd, [glow], angle=-40, spacing=8, value=(140, 140, 144),
              alpha=70, seed=seed + 46 + int(lx), dash=(12, 28, 8), width=1.3)
        lamp = ellipse_poly(lx, ly_, 11, 11, n=14)
        solid(prop, [lamp])
        _outl(prop, lamp, seed + 47 + int(lx), value=MID, alpha=205, width=2.0)
    # 긴 그림자: 발밑에서 빛 쪽(왼쪽 아래)으로 길고 진하게
    shadow = [(1085, 984), (1245, 984), (700, 1064), (530, 1042)]
    fill_ink(front.d, [shadow], angle=3, value=(88, 88, 92), alpha=118,
             seed=seed + 50, spacing=3.0, width=2.2)
    # 인물: 아치 경계에서 빛 쪽으로 걷는 뒷모습
    thigh_l = [(1098, 822), (1160, 822), (1142, 908), (1088, 902)]
    _fill(legs, thigh_l, seed + 54, hatch_angle=80)
    shin_l = [(1092, 902), (1140, 908), (1136, 962), (1096, 962)]
    _fill(legs, shin_l, seed + 55, hatch_angle=80)
    boot_l = [(1082, 962), (1150, 962), (1158, 988), (1076, 988)]
    _fill(legs, boot_l, seed + 56)
    thigh_r = [(1168, 822), (1228, 822), (1250, 898), (1196, 906)]
    _fill(legs, thigh_r, seed + 58, hatch_angle=80)
    shin_r = [(1200, 900), (1248, 894), (1270, 956), (1230, 964)]
    _fill(legs, shin_r, seed + 59, hatch_angle=80)
    boot_r = [(1224, 958), (1290, 966), (1288, 992), (1220, 984)]
    _fill(legs, boot_r, seed + 60)
    dl.coat_long(torso, 1072, 548, 1232, 842, seed + 63)
    dl.arm_down(arm, (1082, 582), (1032, 772), seed + 67)
    dl.arm_down(arm, (1222, 582), (1276, 772), seed + 71)
    dl.hair_back(head, 1150, 480, 54, seed + 75)
    dl.neck_collar(head, 1150, 532, seed + 76)
    # 빛 받는 왼쪽 가장자리 림 라이트: 머리·코트·팔·다리까지
    stroke(torso.d, catmull([(1086, 580), (1076, 700), (1082, 828)], 6),
           value=(158, 158, 162), alpha=185, width=3.0, wob=0.9, seed=seed + 78,
           passes=1)
    stroke(head.d, catmull([(1106, 448), (1098, 492), (1112, 526)], 6),
           value=(158, 158, 162), alpha=180, width=2.8, wob=0.9, seed=seed + 79,
           passes=1)
    stroke(arm.d, catmull([(1074, 592), (1048, 682), (1028, 766)], 6),
           value=(158, 158, 162), alpha=175, width=2.6, wob=0.9, seed=seed + 80,
           passes=1)
    stroke(legs.d, catmull([(1094, 836), (1088, 906), (1092, 958)], 6),
           value=(158, 158, 162), alpha=170, width=2.6, wob=0.9, seed=seed + 81,
           passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------- 120 summit_flag
def _build_d_summit_flag(bubble_c, rx, ry, trails, seed):
    # 120번: 산 정상 바위 위에 깃발을 꽂는 사람(옆모습, 오른쪽 보기).
    # 머리 (900,420), 말풍선은 왼쪽 상단, 깃발 꼭대기 (1088,300),
    # 아래쪽은 구름 바다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=700)
    dl.sun(bg, 1688, 162, 44, seed + 5)
    dl.cloud_puff(bg, 1405, 118, 102, 31, seed + 8)
    dl.cloud_puff(bg, 1150, 92, 82, 25, seed + 9)
    for (gx, gy, s) in ((1285, 215, 12), (1405, 180, 10)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 먼 능선 (구름 바다 위로 솟은 봉우리들)
    stroke(d, catmull([(40, 668), (330, 572), (560, 640), (1420, 630),
                       (1640, 562), (1880, 640)], 8),
           value=(135, 135, 139), alpha=125, width=1.9, wob=1.2, seed=seed + 14,
           passes=1)
    # 구름 바다 띠: 뭉게 구름 두 줄
    for (cx, cy, crw, crh) in ((180, 742, 210, 52), (520, 722, 240, 58),
                               (880, 738, 230, 54), (1240, 720, 245, 58),
                               (1600, 740, 235, 54), (1860, 724, 170, 48)):
        dl.cloud_puff(bg, cx, cy, crw, crh, seed + 16 + int(cx))
    for (cx, cy, crw, crh) in ((320, 828, 260, 60), (760, 812, 250, 56),
                               (1200, 830, 265, 60), (1640, 814, 255, 56)):
        dl.cloud_puff(bg, cx, cy, crw, crh, seed + 18 + int(cx))
    dl.ground_hatch(bg, 940, seed + 20)
    pd = prop.d
    # 정상 바위 (가운데 앞쪽)
    dl.rock_mass(prop, [(598, 918), (772, 838), (948, 816), (1128, 842),
                        (1318, 918)], seed + 24)
    for (cx0, cy0, cx1, cy1) in ((820, 856, 862, 928), (1042, 852, 1012, 936),
                                 (930, 838, 946, 912)):
        stroke(pd, [(cx0, cy0), (cx1, cy1)], value=(95, 95, 99), alpha=150,
               width=1.9, wob=0.9, seed=seed + 27 + int(cx0), passes=1)
    for (sx, sy, sw) in ((700, 902, 46), (1218, 898, 52), (860, 936, 40)):
        stone = ellipse_poly(sx, sy, sw, 17, n=20)
        _fill(prop, stone, seed + 29 + int(sx), hatch_angle=80, hatch_alpha=50)
    # 인물: 바위 위에 서서 오른쪽 보기
    dl.head_profile(head, 900, 420, 56, seed + 34, facing=1)
    # 코트: 왼쪽 밑단이 바람에 날림
    torso_poly = [(838, 500), (964, 492), (992, 632), (986, 716), (884, 724),
                  (812, 756), (796, 700), (822, 596)]
    _fill(torso, torso_poly, seed + 44, hatch_angle=-40, smooth=True)
    stroke(torso.d, catmull([(874, 525), (888, 645), (894, 714)], 6),
           value=(100, 100, 104), alpha=118, width=1.6, wob=0.8,
           seed=seed + 49, passes=1)
    belt = [(832, 652), (990, 648), (992, 674), (830, 678)]
    solid(torso, [belt])
    _outl(torso, belt, seed + 50, value=MID, alpha=190, width=2.0)
    # 다리: 바위 위에 버티고 서기
    leg_l = [(852, 712), (904, 712), (900, 800), (850, 800)]
    _fill(legs, leg_l, seed + 53, hatch_angle=80)
    leg_r = [(928, 712), (980, 712), (992, 796), (942, 800)]
    _fill(legs, leg_r, seed + 54, hatch_angle=80)
    boot_l = [(820, 800), (908, 800), (916, 828), (814, 828)]
    _fill(legs, boot_l, seed + 55)
    boot_r = [(938, 796), (1024, 800), (1032, 826), (932, 824)]
    _fill(legs, boot_r, seed + 56)
    _shadow(legs, 925, 834, 170, seed + 58)
    # 목도리 끝 바람에 날림
    scarf_tail = [(866, 500), (778, 492), (722, 522), (736, 552), (852, 540)]
    _fill(arm, scarf_tail, seed + 61, hatch_angle=-40, hatch_alpha=62,
          smooth=True)
    for k in range(3):
        fx = 728 + k * 9
        stroke(arm.d, [(fx, 538 + k * 4), (fx - 12, 552 + k * 4)], value=SOFT,
               alpha=155, width=1.6, wob=0.6, seed=seed + 64 + k, passes=1)
    wrap = [(858, 488), (928, 484), (932, 514), (860, 518)]
    solid(arm, [wrap])
    _outl(arm, wrap, seed + 67, width=2.2)
    # 팔: 가까운 팔 깃대 잡고, 먼 팔 뒤로 균형
    dl.arm_tube(arm, [(954, 522), (1024, 502), (1064, 452)],
                [(980, 540), (1048, 528), (1086, 474)], seed + 70)
    _hand(arm, 1074, 448, seed + 71, w=24, h=19)
    dl.arm_tube(arm, [(852, 532), (806, 628), (782, 716)],
                [(878, 542), (834, 636), (808, 720)], seed + 74)
    _hand(arm, 792, 728, seed + 75, w=22, h=18)
    # 깃대 + 삼각 깃발 (handprop): 바위에 꽂힘, 바람에 오른쪽으로
    gd = handprop.d
    stroke(gd, [(1088, 296), (1062, 806)], value=INK, alpha=228, width=4.2,
           wob=0.7, seed=seed + 78)
    knob = ellipse_poly(1089, 290, 9, 9, n=14)
    solid(handprop, [knob])
    _outl(handprop, knob, seed + 79, width=2.0)
    flag = [(1087, 302), (1206, 318), (1292, 298), (1276, 352), (1158, 370),
            (1083, 364)]
    _fill(handprop, flag, seed + 80, hatch_angle=-40, hatch_alpha=58,
          smooth=True)
    emblem = ellipse_poly(1178, 334, 18, 18, n=20)
    _outl(handprop, emblem, seed + 83, value=MID, alpha=195, width=2.1)
    stroke(gd, catmull([(1090, 332), (1178, 342), (1272, 326)], 6),
           value=SOFT, alpha=150, width=1.8, wob=0.8, seed=seed + 84, passes=1)
    # 발밑 작은 돌무더기 (케른)
    for i, (kw, ky) in enumerate(((64, 856), (50, 832), (36, 812))):
        cairn = ellipse_poly(1152, ky, kw // 2, 13, n=20)
        _fill(front, cairn, seed + 87 + i, hatch_angle=80, hatch_alpha=52)
    # 전경 구름 두 덩이 (아래 모서리, 깊이감)
    dl.cloud_puff(front, 210, 992, 300, 72, seed + 91)
    dl.cloud_puff(front, 1720, 1002, 310, 74, seed + 92)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS = {
    "d_train_window": _build_d_train_window,
    "d_map": _build_d_map,
    "d_signpost": _build_d_signpost,
    "d_backpack": _build_d_backpack,
    "d_harbor_wait": _build_d_harbor_wait,
    "d_rest_stop": _build_d_rest_stop,
    "d_night_train": _build_d_night_train,
    "d_compass": _build_d_compass,
    "d_tunnel_exit": _build_d_tunnel_exit,
    "d_summit_flag": _build_d_summit_flag,
}
