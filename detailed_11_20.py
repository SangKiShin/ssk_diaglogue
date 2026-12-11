#!/usr/bin/env python3
"""ssk_diaglogue 11~20번 세밀화 빌더 (목탄화 스타일, 처음부터 다시 그리기).

등대 데모(demo_lighthouse.py) 스타일: 원본 미니멀 선 스타일은 버리고
목탄 해칭·실루엣·소품 질감으로 주제가 한눈에 읽히게 그린다.
pose_lib 옛 템플릿(draw_head/draw_torso/...)은 쓰지 않고,
detail_lib 헬퍼 + engine 원시 함수로 씬마다 개별 구성한다.

계약: CUSTOM_BUILDERS["d_<id>"], BUBBLE[<id>] (head는 실제 머리 중심).
"""
import math
import random

import detail_lib as dl
import pose_lib as pl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid


# ------------------------------------------------------------------ 공용 ----
def _wall_floor(ly, seed, floor_y=900, wall_y=None):
    """실내 벽·바닥: 벽/바닥 경계선 + 바닥 옅은 해칭 + 흩뿌린 짧은 선."""
    d = ly.d
    if wall_y is not None:
        stroke(d, [(60, wall_y), (1860, wall_y)], value=(150, 150, 154), alpha=60,
               width=1.4, wob=1.2, seed=seed, passes=1)
    hatch(d, [[(0, floor_y), (1920, floor_y), (1920, 1080), (0, 1080)]],
          angle=3, spacing=36, value=(158, 158, 162), alpha=50, seed=seed + 1,
          dash=(14, 40, 26), width=1.4)
    rnd = random.Random(seed + 2)
    for i in range(50):
        x = rnd.uniform(10, 1910)
        y = rnd.uniform(floor_y + 12, 1060)
        ln = rnd.uniform(6, 26)
        stroke(d, [(x, y), (x + ln, y + rnd.uniform(-3, 3))],
               value=(120, 120, 124), alpha=rnd.randint(50, 100), width=1.3,
               wob=0.8, seed=seed + 100 + i, passes=1, step=6)


def _window(ly, x0, y0, x1, y1, seed, kind="day"):
    """창문: 틀 + 십자창살 + 바깥 풍경(낮 해/밤 달·별)."""
    d = ly.d
    frame = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    solid(ly, [frame])
    stroke(d, frame + [frame[0]], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.2, seed=seed)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    stroke(d, [(mx, y0), (mx, y1)], value=(70, 70, 74), alpha=180, width=2.2,
           wob=0.8, seed=seed + 1, passes=1)
    stroke(d, [(x0, my), (x1, my)], value=(70, 70, 74), alpha=180, width=2.2,
           wob=0.8, seed=seed + 2, passes=1)
    stroke(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)],
           value=(60, 60, 64), alpha=160, width=1.6, wob=1.0, seed=seed + 3, passes=1)
    if kind == "day":
        dl.sun(ly, int(x0 + (x1 - x0) * 0.32), int(y0 + (y1 - y0) * 0.30), 34, seed + 10)
        dl.cloud_puff(ly, int(x0 + (x1 - x0) * 0.68), int(y0 + (y1 - y0) * 0.62), 62, 22, seed + 20)
    elif kind == "night":
        dl.moon(ly, int(x0 + (x1 - x0) * 0.68), int(y0 + (y1 - y0) * 0.30), 30, seed + 10)
        dl.stars(ly, seed + 20, bubble=None, n=14, y_max=int(y1 - 20),
                 avoid=[(int(x0 + (x1 - x0) * 0.68), int(y0 + (y1 - y0) * 0.30), 60)])
    elif kind == "sunrise":
        dl.sun(ly, int(x0 + (x1 - x0) * 0.35), int(y0 + (y1 - y0) * 0.42), 40, seed + 10)
        for k in range(4):
            yy = y1 - 24 - k * 18
            stroke(d, [(x0 + 24, yy), (x1 - 24, yy)], value=(120, 120, 124),
                   alpha=90, width=1.5, wob=0.8, seed=seed + 30 + k, passes=1, step=5)


def _steam(ly, x, y_top, y_bot, seed, n=3):
    """김/증기: 위로 올라가며 흔들리는 곡선 3개."""
    d = ly.d
    for k in range(n):
        xx = x + (k - 1) * 26
        pts = [(xx, y_bot), (xx + 18, y_bot - (y_bot - y_top) * 0.35),
               (xx - 14, y_bot - (y_bot - y_top) * 0.7), (xx + 8, y_top)]
        stroke(d, catmull(pts, 8), value=(110, 110, 114), alpha=150, width=2.0,
               wob=1.0, seed=seed + k, passes=1)


def _shirt_torso(ly, hx, hy_top, y_bot, seed, half_w=62, buttons=True):
    """앉거나 선 자세의 옆모습 상의: 어깨→허리 폴리곤 + 단추·주름."""
    d = ly.d
    poly = [(hx - half_w, hy_top), (hx + half_w, hy_top),
            (hx + half_w + 10, y_bot), (hx - half_w - 10, y_bot)]
    solid(ly, [poly])
    hatch(d, [poly], angle=-40, spacing=13, value=(132, 132, 136), alpha=55,
          seed=seed, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(poly, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=seed + 1)
    if buttons:
        for k in range(3):
            by = hy_top + 40 + k * 44
            dot = ellipse_poly(hx + 6, by, 4, 4, n=10)
            stroke(d, dot + [dot[0]], value=(70, 70, 74), alpha=180, width=1.8,
                   wob=0.5, seed=seed + 2 + k, passes=1)
    for (fx0, fy0, fx1, fy1) in ((hx - half_w + 16, hy_top + 60, hx - half_w + 8, y_bot - 12),
                                 (hx + half_w - 16, hy_top + 60, hx + half_w + 2, y_bot - 12)):
        stroke(d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2), (fx1, fy1)], 6),
               value=(100, 100, 104), alpha=120, width=1.6, wob=0.8,
               seed=seed + 3 + int(fx0), passes=1)


# ------------------------------------------------------------------ 11 ----
def _build_d_morning_bed(bubble_c, rx, ry, trails, seed):
    # 11 morning_bed: 왼쪽 창문 아침 햇살 + 침대 끝에 앉아 기지개.
    # 인물은 침대 왼쪽 끝(x~700)에 앉아 오른쪽을 본다. 두 팔을 머리 위로.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _wall_floor(bg, seed + 5, floor_y=920)
    # 왼쪽 창문 + 아침 해 + 빛살
    _window(bg, 90, 130, 430, 500, seed + 10, kind="sunrise")
    for k in range(4):
        stroke(d, [(430, 200 + k * 70), (760, 300 + k * 70)],
               value=(130, 130, 134), alpha=70, width=2.0, wob=1.2,
               seed=seed + 40 + k, passes=1, step=6)
    # 러그 (침대 앞 바닥)
    rug = [(520, 960), (1150, 960), (1150, 1020), (520, 1020)]
    solid(bg, [rug])
    hatch(bg.d, [rug], angle=0, spacing=9, value=(130, 130, 134), alpha=60,
          seed=seed + 50, dash=(16, 34, 8), width=1.4)
    stroke(bg.d, rug + [rug[0]], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.0, seed=seed + 51)

    # ---- 침대 (prop) ----
    pd = prop.d
    headboard = [(470, 560), (530, 560), (530, 830), (470, 830)]
    solid(prop, [headboard])
    hatch(pd, [headboard], angle=86, spacing=9, value=(122, 122, 126), alpha=75,
          seed=seed + 60, dash=(18, 40, 8), width=1.3)
    stroke(pd, headboard + [headboard[0]], value=(46, 46, 50), alpha=215,
           width=2.6, wob=1.2, seed=seed + 61)
    # 베개
    pillow = [(560, 690), (760, 690), (790, 745), (760, 800), (560, 800), (530, 745)]
    solid(prop, [pillow])
    stroke(pd, catmull(pillow, 8), value=(60, 60, 64), alpha=195, width=2.4,
           wob=1.2, seed=seed + 62)
    hatch(pd, [pillow], angle=-40, spacing=10, value=(130, 130, 134), alpha=55,
          seed=seed + 63, dash=(14, 30, 8), width=1.4)
    # 매트리스 + 이불 (접힌 이불선)
    mattress = [(470, 780), (1330, 780), (1330, 860), (470, 860)]
    solid(prop, [mattress])
    stroke(pd, mattress + [mattress[0]], value=(44, 44, 48), alpha=220,
           width=3.0, wob=1.2, seed=seed + 64)
    hatch(pd, [mattress], angle=4, spacing=9, value=(126, 126, 130), alpha=60,
          seed=seed + 65, dash=(18, 40, 12), width=1.3)
    for fy in (800, 822, 844):
        stroke(pd, [(480, fy), (1320, fy)], value=(110, 110, 114), alpha=90,
               width=1.4, wob=0.8, seed=seed + 66 + fy, passes=1, step=5)
    # 침대 다리 + 침대 밑 그림자
    for lx in (520, 1280):
        stroke(pd, [(lx, 860), (lx, 920)], value=(48, 48, 52), alpha=208,
               width=2.6, wob=1.2, seed=seed + 70 + lx)
    sh = ellipse_poly(900, 928, 420, 12, n=24)
    hatch(pd, [sh], angle=-40, spacing=6, value=(110, 110, 114), alpha=70,
          seed=seed + 75, dash=(10, 22, 6), width=1.4)
    # 슬리퍼 한 켤레 (바닥, 침대 앞)
    for (sx0, sa) in ((700, 0), (790, 6)):
        slip = [(sx0, 940), (sx0 + 66, 940), (sx0 + 74, 962), (sx0 - 6, 962)]
        solid(prop, [slip])
        stroke(pd, slip + [slip[0]], value=(60, 60, 64), alpha=190, width=2.2,
               wob=0.8, seed=seed + 80 + sx0)
        stroke(pd, [(sx0 + 18, 940), (sx0 + 30, 928), (sx0 + 48, 940)],
               value=(70, 70, 74), alpha=180, width=2.0, wob=0.6,
               seed=seed + 81 + sx0, passes=1)

    # ---- 인물: 침대 끝에 앉아 기지개 (옆모습, 오른쪽을 봄) ----
    hx, hy = 700, 480
    dl.head_profile(head, hx, hy, 52, seed + 100, facing=1)
    _shirt_torso(torso, hx, hy + 62, 772, seed + 110, half_w=60)
    # 앉은 다리: 허벅지 앞으로, 정강이 아래로
    thigh = [(hx - 52, 748), (hx + 168, 742), (hx + 172, 796), (hx - 48, 800)]
    solid(legs, [thigh])
    hatch(legs.d, [thigh], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed + 120, dash=(12, 26, 6), width=1.4)
    stroke(legs.d, thigh + [thigh[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 121)
    shin = [(hx + 122, 790), (hx + 168, 790), (hx + 168, 896), (hx + 122, 896)]
    solid(legs, [shin])
    stroke(legs.d, shin + [shin[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 122)
    foot = [(hx + 116, 894), (hx + 172, 894), (hx + 196, 912), (hx + 110, 912)]
    solid(legs, [foot])
    stroke(legs.d, foot + [foot[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 123)
    # 기지개: 두 팔을 머리 위로 쭉 뻗는다 (팔꿈치 살짝 굽힘)
    dl.arm_tube(arm, [(hx - 52, hy + 78), (hx - 96, hy - 20), (hx - 78, hy - 118)],
                [(hx - 30, hy + 84), (hx - 70, hy - 14), (hx - 52, hy - 112)],
                seed + 130)
    dl.arm_tube(arm, [(hx + 52, hy + 78), (hx + 96, hy - 20), (hx + 80, hy - 118)],
                [(hx + 30, hy + 84), (hx + 70, hy - 14), (hx + 54, hy - 112)],
                seed + 140)
    for (handx, handy, sgn) in ((hx - 66, hy - 118, -1), (hx + 66, hy - 118, 1)):
        handp = [(handx - 18, handy - 6), (handx + 16, handy - 14), (handx + 24, handy + 10),
                 (handx + 4, handy + 22), (handx - 12, handy + 18)]
        solid(arm, [handp])
        stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=210,
               width=2.4, wob=1.0, seed=seed + 150 + int(handx))
        for fk in range(3):
            stroke(arm.d, [(handx - 10 + fk * 10, handy - 10), (handx - 8 + fk * 10, handy - 22)],
                   value=(60, 60, 64), alpha=190, width=1.8, wob=0.5,
                   seed=seed + 160 + fk * 7 + int(handx), passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 12 ----
def _build_d_kitchen(bubble_c, rx, ry, trails, seed):
    # 12 kitchen: 부엌 카운터에서 주전자로 차를 따르는 사람.
    # 인물은 오른쪽에 서서 왼쪽(카운터)을 본다. 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _wall_floor(bg, seed + 5, floor_y=920, wall_y=620)
    # 타일 백스플래시 (카운터 위 벽)
    for ty in range(620, 760, 46):
        stroke(d, [(480, ty), (1560, ty)], value=(140, 140, 144), alpha=70,
               width=1.3, wob=0.8, seed=seed + 10 + ty, passes=1, step=5)
    for tx in range(480, 1560, 92):
        stroke(d, [(tx, 620), (tx, 760)], value=(140, 140, 144), alpha=60,
               width=1.3, wob=0.8, seed=seed + 20 + tx, passes=1, step=5)
    # 오른쪽 창문 (아침)
    _window(bg, 1600, 150, 1860, 480, seed + 30, kind="day")
    # 왼쪽 선반 + 컵 3개 (말풍선 아래, y 518~576)
    shelf = [(520, 560), (980, 560), (980, 576), (520, 576)]
    solid(bg, [shelf])
    stroke(d, shelf + [shelf[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 40)
    for (cx0, cw) in ((560, 52), (660, 44), (760, 58)):
        cup = [(cx0, 518), (cx0 + cw, 518), (cx0 + cw - 4, 560), (cx0 + 4, 560)]
        solid(bg, [cup])
        stroke(d, cup + [cup[0]], value=(60, 60, 64), alpha=190, width=2.0,
               wob=0.8, seed=seed + 41 + cx0)
        stroke(d, [(cx0 + cw, 528), (cx0 + cw + 16, 536), (cx0 + cw, 548)],
               value=(70, 70, 74), alpha=170, width=1.8, wob=0.6,
               seed=seed + 42 + cx0, passes=1)

    # ---- 카운터 (prop) ----
    pd = prop.d
    counter = [(480, 760), (1560, 760), (1560, 800), (480, 800)]
    solid(prop, [counter])
    stroke(pd, counter + [counter[0]], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.2, seed=seed + 50)
    hatch(pd, [counter], angle=4, spacing=8, value=(126, 126, 130), alpha=65,
          seed=seed + 51, dash=(18, 40, 12), width=1.3)
    cabinet = [(500, 800), (1540, 800), (1540, 920), (500, 920)]
    solid(prop, [cabinet])
    stroke(pd, cabinet + [cabinet[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.2, seed=seed + 52)
    hatch(pd, [cabinet], angle=86, spacing=11, value=(124, 124, 128), alpha=60,
          seed=seed + 53, dash=(16, 34, 8), width=1.4)
    for dx0 in (500, 800, 1100):
        stroke(pd, [(dx0, 800), (dx0, 920)], value=(80, 80, 84), alpha=150,
               width=1.8, wob=0.8, seed=seed + 54 + dx0, passes=1)
        stroke(pd, [(dx0 + 120, 852), (dx0 + 150, 852)], value=(70, 70, 74),
               alpha=170, width=2.0, wob=0.6, seed=seed + 55 + dx0, passes=1)
    # 도마 + 작은 화분 (카운터 위)
    board = [(620, 742), (820, 742), (820, 760), (620, 760)]
    solid(prop, [board])
    stroke(pd, board + [board[0]], value=(70, 70, 74), alpha=180, width=2.0,
           wob=0.8, seed=seed + 60)
    potp = [(1420, 716), (1470, 716), (1464, 760), (1426, 760)]
    solid(prop, [potp])
    stroke(pd, potp + [potp[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=seed + 61)
    for (lx0, ly0, lx1, ly1) in ((1445, 716, 1430, 668), (1445, 716, 1445, 656),
                                 (1445, 716, 1462, 668), (1445, 716, 1476, 686)):
        stroke(pd, catmull([(lx0, ly0), ((lx0 + lx1) // 2, (ly0 + ly1) // 2 - 8),
                            (lx1, ly1)], 5), value=(72, 72, 76), alpha=175,
               width=1.8, wob=0.8, seed=seed + 62 + lx1, passes=1)

    # ---- 찻잔 (카운터 위, 차를 받는 잔) ----
    cupx, cupy = 1010, 700
    cup = [(cupx, cupy), (cupx + 64, cupy), (cupx + 58, 760), (cupx + 6, 760)]
    solid(prop, [cup])
    stroke(pd, cup + [cup[0]], value=(50, 50, 54), alpha=205, width=2.2,
           wob=0.8, seed=seed + 70)
    stroke(pd, [(cupx + 64, 712), (cupx + 84, 722), (cupx + 64, 736)],
           value=(70, 70, 74), alpha=175, width=1.8, wob=0.6, seed=seed + 71, passes=1)
    _steam(prop, 1030, 664, 700, seed + 72, n=2)

    # ---- 인물: 오른쪽에 서서 왼쪽을 보며 주전자를 기울인다 ----
    hx, hy = 1250, 440
    dl.head_profile(head, hx, hy, 52, seed + 100, facing=-1)
    _shirt_torso(torso, hx, hy + 62, 722, seed + 110, half_w=60)
    # 바지 다리 2개
    for leg in ([(hx - 60, 715), (hx - 8, 715), (hx - 12, 898), (hx - 64, 898)],
                [(hx + 8, 715), (hx + 60, 715), (hx + 64, 898), (hx + 12, 898)]):
        solid(legs, [leg])
        hatch(legs.d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=seed + 120 + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=seed + 121 + int(leg[0][0]))
    for shoe in ([(hx - 72, 896), (hx - 6, 896), (hx + 2, 914), (hx - 80, 914)],
                 [(hx + 6, 896), (hx + 72, 896), (hx + 80, 914), (hx - 2, 914)]):
        solid(legs, [shoe])
        stroke(legs.d, shoe + [shoe[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=seed + 130 + int(shoe[0][0]))
    # 왼팔: 앞으로 뻗어 주전자를 잡는다 (손은 찻잔 위)
    dl.arm_tube(arm, [(hx - 52, hy + 80), (hx - 130, hy + 130), (hx - 176, hy + 190)],
                [(hx - 30, hy + 88), (hx - 112, hy + 146), (hx - 158, hy + 204)],
                seed + 140)
    # 오른팔: 몸 옆으로 늘어짐
    dl.arm_down(arm, (hx + 52, hy + 80), (hx + 66, hy + 268), seed + 150)
    # 주전자 (handprop): 기울어진 몸통 + 주둥이 + 손잡이
    hd = handprop.d
    kettle = [(1052, 634), (1108, 618), (1132, 652), (1112, 690), (1056, 692)]
    solid(handprop, [kettle])
    hatch(hd, [kettle], angle=-40, spacing=8, value=(120, 120, 124), alpha=70,
          seed=seed + 160, dash=(12, 26, 6), width=1.4)
    stroke(hd, catmull(kettle, 8), value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=seed + 161)
    stroke(hd, [(1052, 634), (1018, 660), (1006, 676)], value=(46, 46, 50),
           alpha=210, width=2.6, wob=0.8, seed=seed + 162, passes=1)
    stroke(hd, [(1108, 618), (1136, 606), (1146, 630)], value=(60, 60, 64),
           alpha=190, width=2.2, wob=0.8, seed=seed + 163, passes=1)
    # 주둥이 끝에서 찻잔으로 떨어지는 차 줄기
    stroke(hd, [(1008, 676), (1012, 692)], value=(80, 80, 84), alpha=170,
           width=2.0, wob=0.5, seed=seed + 164, passes=1)
    stroke(hd, [(1014, 686), (1030, 692)], value=(80, 80, 84), alpha=150,
           width=1.8, wob=0.5, seed=seed + 165, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 13 ----
def _build_d_cooking(bubble_c, rx, ry, trails, seed):
    # 13 cooking: 왼쪽에 선 사람이 오른쪽 스토브 냄비를 젓는다.
    # 앞치마 + 김 + 걸린 냄비·프라이팬. 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _wall_floor(bg, seed + 5, floor_y=920, wall_y=620)
    # 오른쪽 창문 (낮)
    _window(bg, 1600, 150, 1860, 480, seed + 10, kind="day")
    # 오른쪽 위 걸이 + 냄비·프라이팬 3개 (말풍선 밖, 후드 위)
    stroke(d, [(1080, 300), (1500, 300)], value=(50, 50, 54), alpha=200, width=2.6,
           wob=1.0, seed=seed + 20)
    for (px0, pw, ph) in ((1120, 90, 60), (1250, 110, 30), (1400, 80, 70)):
        pan = [(px0, 306), (px0 + pw, 306), (px0 + pw - 6, 306 + ph), (px0 + 6, 306 + ph)]
        solid(bg, [pan])
        stroke(d, pan + [pan[0]], value=(56, 56, 60), alpha=195, width=2.2,
               wob=0.8, seed=seed + 21 + px0)
        stroke(d, [(px0 + pw // 2, 300), (px0 + pw // 2, 306)], value=(70, 70, 74),
               alpha=180, width=1.8, wob=0.5, seed=seed + 22 + px0, passes=1)
    # 후드 (스토브 위)
    hood = [(1020, 470), (1420, 470), (1460, 540), (980, 540)]
    solid(bg, [hood])
    stroke(d, hood + [hood[0]], value=(46, 46, 50), alpha=210, width=2.6,
           wob=1.2, seed=seed + 30)
    hatch(d, [hood], angle=-40, spacing=11, value=(128, 128, 132), alpha=60,
          seed=seed + 31, dash=(14, 30, 8), width=1.4)

    # ---- 스토브 (prop) ----
    pd = prop.d
    stove = [(980, 760), (1460, 760), (1460, 920), (980, 920)]
    solid(prop, [stove])
    stroke(pd, stove + [stove[0]], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.2, seed=seed + 40)
    hatch(pd, [stove], angle=86, spacing=12, value=(124, 124, 128), alpha=55,
          seed=seed + 41, dash=(16, 34, 8), width=1.4)
    # 오븐 문 + 손잡이 + 다이얼
    oven = [(1010, 800), (1430, 800), (1430, 900), (1010, 900)]
    stroke(pd, oven + [oven[0]], value=(60, 60, 64), alpha=190, width=2.2,
           wob=1.0, seed=seed + 42)
    stroke(pd, [(1030, 812), (1410, 812)], value=(70, 70, 74), alpha=180,
           width=2.4, wob=0.8, seed=seed + 43, passes=1)
    for dx0 in (1060, 1140, 1220):
        dot = ellipse_poly(dx0, 780, 7, 7, n=12)
        stroke(pd, dot + [dot[0]], value=(70, 70, 74), alpha=180, width=1.8,
               wob=0.5, seed=seed + 44 + dx0, passes=1)
    # 버너 2개
    for (bx0, bx1) in ((1030, 1130), (1300, 1400)):
        ring = ellipse_poly((bx0 + bx1) // 2, 760, (bx1 - bx0) // 2, 10, n=20)
        stroke(pd, ring + [ring[0]], value=(70, 70, 74), alpha=180, width=2.0,
               wob=0.8, seed=seed + 45 + bx0, passes=1)
    # 냄비 (왼쪽 버너 위) + 김
    pot = [(1020, 640), (1180, 640), (1172, 760), (1028, 760)]
    solid(prop, [pot])
    hatch(pd, [pot], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed + 50, dash=(12, 26, 6), width=1.4)
    stroke(pd, pot + [pot[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.2, seed=seed + 51)
    stroke(pd, [(1020, 640), (1180, 640)], value=(40, 40, 44), alpha=225,
           width=3.2, wob=1.0, seed=seed + 52, passes=1)
    stroke(pd, [(1006, 668), (1020, 664)], value=(60, 60, 64), alpha=190,
           width=2.2, wob=0.6, seed=seed + 53, passes=1)
    stroke(pd, [(1180, 664), (1194, 668)], value=(60, 60, 64), alpha=190,
           width=2.2, wob=0.6, seed=seed + 54, passes=1)
    _steam(prop, 1100, 500, 640, seed + 55)
    # 작은 프라이팬 (오른쪽 버너)
    fry = [(1300, 700), (1400, 700), (1394, 760), (1306, 760)]
    solid(prop, [fry])
    stroke(pd, fry + [fry[0]], value=(52, 52, 56), alpha=205, width=2.4,
           wob=1.0, seed=seed + 56)
    stroke(pd, [(1400, 716), (1452, 700)], value=(52, 52, 56), alpha=200,
           width=2.4, wob=0.8, seed=seed + 57, passes=1)

    # ---- 인물: 왼쪽에 서서 오른쪽 냄비를 젓는다 ----
    hx, hy = 700, 440
    dl.head_profile(head, hx, hy, 52, seed + 100, facing=1)
    _shirt_torso(torso, hx, hy + 62, 722, seed + 110, half_w=60, buttons=False)
    # 앞치마: 가슴→허리 + 어깨 끈 + 허리 매듭
    td = torso.d
    apron = [(hx - 44, hy + 96), (hx + 44, hy + 96), (hx + 56, 722), (hx - 56, 722)]
    solid(torso, [apron])
    hatch(td, [apron], angle=-40, spacing=12, value=(132, 132, 136), alpha=50,
          seed=seed + 115, dash=(16, 34, 8), width=1.5)
    stroke(td, apron + [apron[0]], value=(48, 48, 52), alpha=205, width=2.4,
           wob=1.2, seed=seed + 116)
    stroke(td, [(hx - 40, hy + 96), (hx - 56, hy + 66)], value=(60, 60, 64),
           alpha=190, width=2.0, wob=0.8, seed=seed + 117, passes=1)
    stroke(td, [(hx + 40, hy + 96), (hx + 56, hy + 66)], value=(60, 60, 64),
           alpha=190, width=2.0, wob=0.8, seed=seed + 118, passes=1)
    stroke(td, [(hx - 54, 660), (hx + 54, 660)], value=(80, 80, 84), alpha=160,
           width=1.8, wob=0.8, seed=seed + 119, passes=1)
    stroke(td, [(hx + 54, 660), (hx + 82, 648), (hx + 84, 672)], value=(80, 80, 84),
           alpha=160, width=1.8, wob=0.8, seed=seed + 120, passes=1)
    # 앞치마 주머니
    pocket = [(hx - 30, 668), (hx + 30, 668), (hx + 30, 706), (hx - 30, 706)]
    stroke(td, pocket + [pocket[0]], value=(80, 80, 84), alpha=160, width=1.8,
           wob=0.6, seed=seed + 121, passes=1)
    # 바지 다리 2개
    for leg in ([(hx - 60, 715), (hx - 8, 715), (hx - 12, 898), (hx - 64, 898)],
                [(hx + 8, 715), (hx + 60, 715), (hx + 64, 898), (hx + 12, 898)]):
        solid(legs, [leg])
        hatch(legs.d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=seed + 130 + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=seed + 131 + int(leg[0][0]))
    for shoe in ([(hx - 72, 896), (hx - 6, 896), (hx + 2, 914), (hx - 80, 914)],
                 [(hx + 6, 896), (hx + 72, 896), (hx + 80, 914), (hx - 2, 914)]):
        solid(legs, [shoe])
        stroke(legs.d, shoe + [shoe[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=seed + 140 + int(shoe[0][0]))
    # 오른팔: 앞으로 뻗어 냄비 안을 젓는다
    dl.arm_tube(arm, [(hx + 52, hy + 80), (hx + 150, hy + 130), (hx + 210, hy + 190)],
                [(hx + 30, hy + 88), (hx + 132, hy + 146), (hx + 192, hy + 204)],
                seed + 150)
    # 왼팔: 몸 옆으로 늘어짐
    dl.arm_down(arm, (hx - 52, hy + 80), (hx - 66, hy + 268), seed + 160)
    # 국자 (handprop): 손에서 냄비 안으로 들어간 자루 + 둥근 국자
    hd = handprop.d
    stroke(hd, [(hx + 218, hy + 196), (1080, 668)], value=(52, 52, 56),
           alpha=210, width=2.6, wob=0.8, seed=seed + 170, passes=1)
    ladle = ellipse_poly(1086, 664, 20, 14, n=18)
    solid(handprop, [ladle])
    stroke(hd, ladle + [ladle[0]], value=(50, 50, 54), alpha=205, width=2.2,
           wob=0.8, seed=seed + 171)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 14 ----
def _build_d_balcony(bubble_c, rx, ry, trails, seed):
    # 14 balcony: 베란다 난간에서 화분에 물 주는 사람.
    # 왼쪽 하늘·도시 스카이라인, 난간 가로지름, 오른쪽 화분 3개.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 5, bottom=640)
    dl.sun(bg, 260, 150, 44, seed + 8)
    dl.cloud_puff(bg, 750, 120, 110, 30, seed + 12)
    dl.cloud_puff(bg, 1000, 120, 90, 26, seed + 14)
    # 도시 스카이라인 (먼 건물 실루엣 + 창문): 직선 윤곽으로 그려야
    # 계단 모양이 뭉개지지 않는다.
    skyline = [(0, 880), (0, 700), (120, 700), (120, 640), (260, 640), (260, 720),
               (420, 720), (420, 660), (560, 660), (560, 740), (720, 740),
               (720, 680), (900, 680), (900, 760), (1080, 760), (1080, 700),
               (1240, 700), (1240, 640), (1400, 640), (1400, 730), (1560, 730),
               (1560, 660), (1720, 660), (1720, 740), (1920, 740), (1920, 880)]
    solid(bg, [skyline])
    hatch(d, [skyline], angle=70, spacing=10, value=(120, 120, 124), alpha=90,
          seed=seed + 20, dash=(14, 30, 8), width=1.5)
    stroke(d, skyline + [skyline[0]], value=(52, 52, 56), alpha=210, width=2.6,
           wob=1.2, seed=seed + 21)
    rnd = random.Random(seed + 22)
    for i in range(40):
        wx = rnd.uniform(40, 1880)
        wy = rnd.uniform(680, 860)
        stroke(d, [(wx, wy), (wx + 14, wy)], value=(90, 90, 94), alpha=150,
               width=1.8, wob=0.5, seed=seed + 30 + i, passes=1, step=4)
    # 베란다 바닥
    _wall_floor(bg, seed + 35, floor_y=880)

    # ---- 난간 (prop) ----
    pd = prop.d
    stroke(pd, [(0, 700), (1920, 700)], value=(46, 46, 50), alpha=215, width=3.2,
           wob=1.2, seed=seed + 40)
    stroke(pd, [(0, 716), (1920, 716)], value=(60, 60, 64), alpha=180, width=2.0,
           wob=1.0, seed=seed + 41, passes=1)
    for bx in range(40, 1920, 90):
        stroke(pd, [(bx, 716), (bx, 880)], value=(70, 70, 74), alpha=170,
               width=2.0, wob=0.8, seed=seed + 42 + bx, passes=1)
    # 난간에 걸린 화분 2개 (오른쪽)
    for (px0, pw) in ((1180, 150), (1420, 150)):
        hang = [(px0, 716), (px0 + pw, 716), (px0 + pw - 8, 800), (px0 + 8, 800)]
        solid(prop, [hang])
        hatch(pd, [hang], angle=70, spacing=8, value=(120, 120, 124), alpha=70,
              seed=seed + 50 + px0, dash=(12, 26, 6), width=1.4)
        stroke(pd, hang + [hang[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=0.8, seed=seed + 51 + px0)
        for (lx0, ly0, lx1, ly1) in ((px0 + pw // 2, 716, px0 + pw // 2 - 34, 664),
                                     (px0 + pw // 2, 716, px0 + pw // 2, 652),
                                     (px0 + pw // 2, 716, px0 + pw // 2 + 34, 664)):
            stroke(pd, catmull([(lx0, ly0), ((lx0 + lx1) // 2, (ly0 + ly1) // 2 - 6),
                                (lx1, ly1)], 5), value=(72, 72, 76), alpha=175,
                   width=1.8, wob=0.8, seed=seed + 52 + lx1, passes=1)
    # 바닥에 큰 화분 1개 (오른쪽 끝, 물을 받는 화분)
    bigpot = [(1640, 800), (1800, 800), (1788, 920), (1652, 920)]
    solid(prop, [bigpot])
    hatch(pd, [bigpot], angle=80, spacing=8, value=(120, 120, 124), alpha=75,
          seed=seed + 60, dash=(12, 26, 6), width=1.4)
    stroke(pd, bigpot + [bigpot[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=seed + 61)
    stroke(pd, [(1640, 800), (1800, 800)], value=(40, 40, 44), alpha=220,
           width=3.0, wob=0.8, seed=seed + 62, passes=1)
    for (lx0, ly0, lx1, ly1) in ((1720, 800, 1680, 700), (1720, 800, 1720, 676),
                                 (1720, 800, 1762, 700), (1720, 800, 1800, 736),
                                 (1720, 800, 1650, 736)):
        stroke(pd, catmull([(lx0, ly0), ((lx0 + lx1) // 2, (ly0 + ly1) // 2 - 10),
                            (lx1, ly1)], 6), value=(68, 68, 72), alpha=180,
               width=2.0, wob=0.9, seed=seed + 63 + lx1, passes=1)

    # ---- 인물: 왼쪽에 서서 오른쪽 화분에 물 준다 ----
    hx, hy = 650, 450
    dl.head_profile(head, hx, hy, 52, seed + 100, facing=1)
    _shirt_torso(torso, hx, hy + 62, 722, seed + 110, half_w=60)
    for leg in ([(hx - 60, 715), (hx - 8, 715), (hx - 12, 878), (hx - 64, 878)],
                [(hx + 8, 715), (hx + 60, 715), (hx + 64, 878), (hx + 12, 878)]):
        solid(legs, [leg])
        hatch(legs.d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=seed + 120 + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=seed + 121 + int(leg[0][0]))
    for shoe in ([(hx - 72, 876), (hx - 6, 876), (hx + 2, 894), (hx - 80, 894)],
                 [(hx + 6, 876), (hx + 72, 876), (hx + 80, 894), (hx - 2, 894)]):
        solid(legs, [shoe])
        stroke(legs.d, shoe + [shoe[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=seed + 130 + int(shoe[0][0]))
    # 오른팔: 물뿌리개를 들고 앞으로 기울인다 (난간 위로)
    dl.arm_tube(arm, [(hx + 52, hy + 80), (hx + 140, hy + 120), (hx + 190, hy + 160)],
                [(hx + 30, hy + 88), (hx + 122, hy + 136), (hx + 172, hy + 174)],
                seed + 140)
    # 왼팔: 몸 옆으로 늘어짐
    dl.arm_down(arm, (hx - 52, hy + 80), (hx - 66, hy + 268), seed + 150)
    # 물뿌리개 (handprop): 몸통 + 아래로 향한 주둥이 + 손잡이
    hd = handprop.d
    can = [(hx + 196, hy + 166), (hx + 272, hy + 150), (hx + 292, hy + 186),
           (hx + 272, hy + 222), (hx + 206, hy + 222)]
    solid(handprop, [can])
    hatch(hd, [can], angle=-40, spacing=8, value=(120, 120, 124), alpha=70,
          seed=seed + 160, dash=(12, 26, 6), width=1.4)
    stroke(hd, catmull(can, 8), value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=seed + 161)
    stroke(hd, [(hx + 272, hy + 150), (hx + 332, hy + 128), (hx + 352, hy + 140)],
           value=(46, 46, 50), alpha=210, width=2.6, wob=0.8, seed=seed + 162, passes=1)
    stroke(hd, [(hx + 206, hy + 170), (hx + 186, hy + 146), (hx + 196, hy + 132)],
           value=(60, 60, 64), alpha=190, width=2.2, wob=0.8, seed=seed + 163, passes=1)
    # 주둥이 끝에서 걸린 화분으로 떨어지는 물줄기 (짧은 아크)
    rnd2 = random.Random(seed + 170)
    for k in range(8):
        t = k / 7.0
        dx = hx + 360 + t * 150 + rnd2.uniform(-4, 4)
        dy = hy + 150 + t * t * 120 + rnd2.uniform(-3, 3)
        dot = ellipse_poly(dx, dy, 4, 5, n=10)
        stroke(hd, dot + [dot[0]], value=(90, 90, 94), alpha=175, width=1.6,
               wob=0.4, seed=seed + 171 + k, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 15 ----
def _build_d_desk_home(bubble_c, rx, ry, trails, seed):
    # 15 desk_home: 책상 오른쪽, 노트북 앞에 앉은 사람.
    # 인물은 왼쪽에 앉아 오른쪽(책상)을 본다. 램프·책더미·벽 선반.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _wall_floor(bg, seed + 5, floor_y=920, wall_y=620)
    # 벽 시계 (오른쪽 벽, 선반 위)
    clock = ellipse_poly(1620, 290, 56, 56, n=28)
    solid(bg, [clock])
    stroke(d, clock + [clock[0]], value=(52, 52, 56), alpha=200, width=2.4,
           wob=0.8, seed=seed + 10)
    stroke(d, [(1620, 290), (1620, 248)], value=(60, 60, 64), alpha=190, width=2.2,
           wob=0.5, seed=seed + 11, passes=1)
    stroke(d, [(1620, 290), (1648, 301)], value=(60, 60, 64), alpha=190, width=2.2,
           wob=0.5, seed=seed + 12, passes=1)
    for k in range(12):
        a = k * math.pi / 6
        stroke(d, [(1620 + math.cos(a) * 47, 290 + math.sin(a) * 47),
                   (1620 + math.cos(a) * 52, 290 + math.sin(a) * 52)],
               value=(90, 90, 94), alpha=150, width=1.6, wob=0.4,
               seed=seed + 13 + k, passes=1)
    # 벽 선반 + 책 5권 (책상 위)
    shelf = [(1200, 430), (1760, 430), (1760, 446), (1200, 446)]
    solid(bg, [shelf])
    stroke(d, shelf + [shelf[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 20)
    bx = 1230
    for k, bw in enumerate((44, 52, 40, 58, 46)):
        book = [(bx, 348), (bx + bw, 348), (bx + bw, 430), (bx, 430)]
        solid(bg, [book])
        hatch(d, [book], angle=86, spacing=7, value=(120, 120, 124), alpha=70,
              seed=seed + 21 + k, dash=(12, 26, 6), width=1.3)
        stroke(d, book + [book[0]], value=(56, 56, 60), alpha=195, width=2.0,
               wob=0.8, seed=seed + 22 + k)
        bx += bw + 6
    # 메모지 (벽에 붙은 포스트잇 2장)
    for (nx, ny, tilt) in ((1080, 500, -6), (1140, 540, 8)):
        note = [(nx, ny), (nx + 64, ny + tilt), (nx + 64, ny + 64 + tilt), (nx, ny + 64)]
        solid(bg, [note])
        stroke(d, note + [note[0]], value=(90, 90, 94), alpha=160, width=1.8,
               wob=0.8, seed=seed + 30 + nx)
        for ly0 in (ny + 18, ny + 34, ny + 50):
            stroke(d, [(nx + 10, ly0), (nx + 54, ly0 + tilt)], value=(120, 120, 124),
                   alpha=130, width=1.4, wob=0.5, seed=seed + 31 + nx + ly0, passes=1, step=4)

    # ---- 책상 (prop) ----
    pd = prop.d
    desk = [(1050, 760), (1780, 760), (1780, 800), (1050, 800)]
    solid(prop, [desk])
    stroke(pd, desk + [desk[0]], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.2, seed=seed + 40)
    hatch(pd, [desk], angle=4, spacing=8, value=(126, 126, 130), alpha=65,
          seed=seed + 41, dash=(18, 40, 12), width=1.3)
    for lx in (1100, 1730):
        stroke(pd, [(lx, 800), (lx, 920)], value=(48, 48, 52), alpha=208,
               width=2.6, wob=1.2, seed=seed + 42 + lx)
    # 서랍 (오른쪽 다리 위)
    drawer = [(1560, 800), (1730, 800), (1730, 920), (1560, 920)]
    solid(prop, [drawer])
    stroke(pd, drawer + [drawer[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 44)
    stroke(pd, [(1560, 860), (1730, 860)], value=(80, 80, 84), alpha=150,
           width=1.8, wob=0.8, seed=seed + 45, passes=1)
    stroke(pd, [(1630, 828), (1660, 828)], value=(70, 70, 74), alpha=170,
           width=2.0, wob=0.6, seed=seed + 46, passes=1)
    stroke(pd, [(1630, 888), (1660, 888)], value=(70, 70, 74), alpha=170,
           width=2.0, wob=0.6, seed=seed + 47, passes=1)
    # 책 더미 (책상 오른쪽, 노트북 옆)
    for k, (bw2, bh) in enumerate(((150, 26), (132, 24), (144, 26))):
        by = 760 - sum(h for _, h in ((150, 26), (132, 24), (144, 26))[:k + 1])
        bk = [(1520, by), (1520 + bw2, by), (1520 + bw2, by + bh), (1520, by + bh)]
        solid(prop, [bk])
        stroke(pd, bk + [bk[0]], value=(56, 56, 60), alpha=195, width=2.0,
               wob=0.8, seed=seed + 50 + k)
        hatch(pd, [bk], angle=4, spacing=6, value=(128, 128, 132), alpha=60,
              seed=seed + 51 + k, dash=(14, 30, 8), width=1.3)
    # 머그컵 (책상 오른쪽 끝)
    mug = [(1700, 706), (1752, 706), (1748, 760), (1704, 760)]
    solid(prop, [mug])
    stroke(pd, mug + [mug[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=seed + 56)
    stroke(pd, [(1752, 716), (1772, 726), (1752, 740)], value=(70, 70, 74),
           alpha=175, width=1.8, wob=0.6, seed=seed + 57, passes=1)
    _steam(prop, 1726, 660, 706, seed + 58, n=2)
    # 노트북 (화면은 사람을 향해 열림 — 뒤에서 본 화면 + 키보드 받침)
    lap_base = [(1180, 742), (1380, 742), (1380, 760), (1180, 760)]
    solid(prop, [lap_base])
    stroke(pd, lap_base + [lap_base[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=0.8, seed=seed + 60)
    screen = [(1192, 742), (1206, 640), (1354, 640), (1340, 742)]
    solid(prop, [screen])
    hatch(pd, [screen], angle=-40, spacing=10, value=(120, 120, 124), alpha=70,
          seed=seed + 61, dash=(14, 30, 8), width=1.4)
    stroke(pd, screen + [screen[0]], value=(42, 42, 46), alpha=220, width=2.8,
           wob=1.0, seed=seed + 62)
    # 화면 안쪽 빛나는 면 (뒤에서 살짝 보이는 화면 빛)
    glow = [(1212, 654), (1338, 654), (1328, 728), (1222, 728)]
    hatch(pd, [glow], angle=62, spacing=7, value=(110, 110, 114), alpha=90,
          seed=seed + 63, dash=(12, 26, 6), width=1.5)

    # ---- 의자 (prop, 인물 뒤) ----
    chair_back = [(770, 560), (812, 560), (812, 780), (770, 780)]
    solid(prop, [chair_back])
    hatch(pd, [chair_back], angle=86, spacing=9, value=(122, 122, 126), alpha=70,
          seed=seed + 69, dash=(18, 40, 8), width=1.3)
    stroke(pd, chair_back + [chair_back[0]], value=(48, 48, 52), alpha=210,
           width=2.4, wob=1.0, seed=seed + 70)
    chair_seat = [(700, 780), (920, 780), (920, 806), (700, 806)]
    solid(prop, [chair_seat])
    stroke(pd, chair_seat + [chair_seat[0]], value=(46, 46, 50), alpha=215,
           width=2.6, wob=1.0, seed=seed + 71)
    for lx in (730, 890):
        stroke(pd, [(lx, 806), (lx, 920)], value=(48, 48, 52), alpha=208,
               width=2.4, wob=1.2, seed=seed + 72 + lx)

    # ---- 인물: 의자에 앉아 노트북을 본다 (옆모습, 오른쪽을 봄) ----
    hx, hy = 900, 480
    dl.head_profile(head, hx, hy, 52, seed + 100, facing=1)
    _shirt_torso(torso, hx, hy + 62, 772, seed + 110, half_w=60)
    # 앉은 다리: 허벅지 앞으로, 정강이 아래로
    thigh = [(hx - 52, 748), (hx + 150, 742), (hx + 154, 796), (hx - 48, 800)]
    solid(legs, [thigh])
    hatch(legs.d, [thigh], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed + 120, dash=(12, 26, 6), width=1.4)
    stroke(legs.d, thigh + [thigh[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 121)
    shin = [(hx + 106, 790), (hx + 150, 790), (hx + 150, 896), (hx + 106, 896)]
    solid(legs, [shin])
    stroke(legs.d, shin + [shin[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 122)
    foot = [(hx + 100, 894), (hx + 154, 894), (hx + 178, 912), (hx + 94, 912)]
    solid(legs, [foot])
    stroke(legs.d, foot + [foot[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 123)
    # 양팔 앞으로: 손이 노트북 키보드 위에
    dl.arm_tube(arm, [(hx + 52, hy + 80), (hx + 130, hy + 140), (hx + 280, hy + 235)],
                [(hx + 30, hy + 88), (hx + 112, hy + 154), (hx + 262, hy + 247)],
                seed + 130)
    dl.arm_tube(arm, [(hx - 52, hy + 80), (hx + 40, hy + 145), (hx + 180, hy + 235)],
                [(hx - 30, hy + 88), (hx + 22, hy + 159), (hx + 162, hy + 247)],
                seed + 140)
    for (handx, handy) in ((hx + 298, hy + 248), (hx + 178, hy + 248)):
        handp = [(handx - 16, handy - 6), (handx + 12, handy - 10), (handx + 18, handy + 8),
                 (handx - 10, handy + 12)]
        solid(arm, [handp])
        stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=210,
               width=2.2, wob=1.0, seed=seed + 150 + int(handx))
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 16 ----
def _build_d_sewing(bubble_c, rx, ry, trails, seed):
    # 16 sewing: 의자에 앉아 무릎 위 천을 꿰매는 사람.
    # 왼쪽 창문, 오른쪽 작은 탁자(실타래·가위), 바늘에서 탁자까지 실선.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _wall_floor(bg, seed + 5, floor_y=920, wall_y=620)
    # 왼쪽 창문 (낮) + 커튼
    _window(bg, 90, 140, 420, 500, seed + 10, kind="day")
    for (cx0, cx1) in ((60, 96), (418, 454)):
        curt = [(cx0, 120), (cx1, 120), (cx1 + 8, 520), (cx0 - 8, 520)]
        solid(bg, [curt])
        hatch(d, [curt], angle=80, spacing=8, value=(120, 120, 124), alpha=70,
              seed=seed + 20 + cx0, dash=(12, 26, 6), width=1.4)
        stroke(d, catmull(curt, 8), value=(60, 60, 64), alpha=185, width=2.2,
               wob=1.2, seed=seed + 21 + cx0)
    # 바구니 (왼쪽 바닥, 실타래 담김)
    basket = [(180, 830), (340, 830), (326, 920), (194, 920)]
    solid(bg, [basket])
    hatch(d, [basket], angle=0, spacing=8, value=(128, 128, 132), alpha=65,
          seed=seed + 30, dash=(14, 30, 8), width=1.4)
    stroke(d, basket + [basket[0]], value=(50, 50, 54), alpha=205, width=2.4,
           wob=1.0, seed=seed + 31)
    for by in (856, 882, 906):
        stroke(d, [(188, by), (332, by)], value=(110, 110, 114), alpha=90,
               width=1.4, wob=0.8, seed=seed + 32 + by, passes=1, step=5)
    for (sx0, sy0) in ((220, 830), (270, 830), (310, 830)):
        ball = ellipse_poly(sx0, sy0 - 12, 20, 20, n=16)
        stroke(d, ball + [ball[0]], value=(80, 80, 84), alpha=160, width=1.8,
               wob=0.8, seed=seed + 33 + sx0, passes=1)

    # ---- 작은 탁자 (prop, 오른쪽) ----
    pd = prop.d
    table = [(1120, 720), (1480, 720), (1480, 748), (1120, 748)]
    solid(prop, [table])
    stroke(pd, table + [table[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.2, seed=seed + 40)
    hatch(pd, [table], angle=4, spacing=8, value=(126, 126, 130), alpha=65,
          seed=seed + 41, dash=(18, 40, 12), width=1.3)
    for lx in (1150, 1450):
        stroke(pd, [(lx, 748), (lx, 920)], value=(48, 48, 52), alpha=208,
               width=2.4, wob=1.2, seed=seed + 42 + lx)
    # 실타래 3개 (탁자 위)
    for (sx0, sc) in ((1170, 0), (1260, 1), (1340, 2)):
        spool = [(sx0, 690), (sx0 + 44, 690), (sx0 + 44, 720), (sx0, 720)]
        solid(prop, [spool])
        stroke(pd, spool + [spool[0]], value=(56, 56, 60), alpha=195, width=2.0,
               wob=0.8, seed=seed + 50 + sx0)
        for ly0 in (696, 704, 712):
            stroke(pd, [(sx0 + 3, ly0), (sx0 + 41, ly0)], value=(110, 110, 114),
                   alpha=110, width=1.3, wob=0.5, seed=seed + 51 + sx0 + ly0, passes=1, step=4)
    # 가위 (탁자 위)
    stroke(pd, [(1400, 700), (1430, 718)], value=(60, 60, 64), alpha=190,
           width=2.2, wob=0.6, seed=seed + 60, passes=1)
    stroke(pd, [(1430, 700), (1400, 718)], value=(60, 60, 64), alpha=190,
           width=2.2, wob=0.6, seed=seed + 61, passes=1)
    for (ex, ey) in ((1396, 696), (1434, 696)):
        ring = ellipse_poly(ex, ey, 7, 7, n=12)
        stroke(pd, ring + [ring[0]], value=(70, 70, 74), alpha=180, width=1.8,
               wob=0.5, seed=seed + 62 + ex, passes=1)
    # 핀쿠션
    pinc = [(1240, 700), (1290, 700), (1282, 720), (1248, 720)]
    solid(prop, [pinc])
    stroke(pd, pinc + [pinc[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=0.8, seed=seed + 65)
    for (px0, py0) in ((1252, 696), (1266, 690), (1280, 696)):
        stroke(pd, [(px0, py0), (px0, py0 - 14)], value=(80, 80, 84), alpha=170,
               width=1.6, wob=0.5, seed=seed + 66 + px0, passes=1)

    # ---- 의자 (prop, 인물 뒤) ----
    chair_back = [(600, 560), (640, 560), (640, 780), (600, 780)]
    solid(prop, [chair_back])
    hatch(pd, [chair_back], angle=86, spacing=9, value=(122, 122, 126), alpha=70,
          seed=seed + 69, dash=(18, 40, 8), width=1.3)
    stroke(pd, chair_back + [chair_back[0]], value=(48, 48, 52), alpha=210,
           width=2.4, wob=1.0, seed=seed + 70)
    chair_seat = [(560, 780), (780, 780), (780, 806), (560, 806)]
    solid(prop, [chair_seat])
    stroke(pd, chair_seat + [chair_seat[0]], value=(46, 46, 50), alpha=215,
           width=2.6, wob=1.0, seed=seed + 71)
    for lx in (590, 750):
        stroke(pd, [(lx, 806), (lx, 920)], value=(48, 48, 52), alpha=208,
               width=2.4, wob=1.2, seed=seed + 72 + lx)

    # ---- 인물: 의자에 앉아 무릎 위 천을 꿰맨다 ----
    hx, hy = 700, 480
    dl.head_profile(head, hx, hy, 52, seed + 100, facing=1)
    _shirt_torso(torso, hx, hy + 62, 772, seed + 110, half_w=60)
    # 앉은 다리
    thigh = [(hx - 52, 748), (hx + 168, 742), (hx + 172, 796), (hx - 48, 800)]
    solid(legs, [thigh])
    hatch(legs.d, [thigh], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed + 120, dash=(12, 26, 6), width=1.4)
    stroke(legs.d, thigh + [thigh[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 121)
    shin = [(hx + 122, 790), (hx + 168, 790), (hx + 168, 896), (hx + 122, 896)]
    solid(legs, [shin])
    stroke(legs.d, shin + [shin[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 122)
    foot = [(hx + 116, 894), (hx + 172, 894), (hx + 196, 912), (hx + 110, 912)]
    solid(legs, [foot])
    stroke(legs.d, foot + [foot[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 123)
    # 무릎 위 천 (front 레이어): 접힌 천 + 꿰매는 선
    cloth = [(hx + 60, 720), (hx + 220, 712), (hx + 240, 780), (hx + 80, 792)]
    solid(front, [cloth])
    hatch(front.d, [cloth], angle=-40, spacing=10, value=(128, 128, 132), alpha=60,
          seed=seed + 130, dash=(14, 30, 8), width=1.4)
    stroke(front.d, cloth + [cloth[0]], value=(56, 56, 60), alpha=195, width=2.2,
           wob=1.0, seed=seed + 131)
    for k in range(5):
        xx = hx + 100 + k * 28
        stroke(front.d, [(xx, 726), (xx + 12, 736)], value=(90, 90, 94), alpha=160,
               width=1.6, wob=0.5, seed=seed + 132 + k, passes=1)
    # 양팔 아래로: 손이 무릎 위 천에 닿는다
    dl.arm_tube(arm, [(hx + 52, hy + 80), (hx + 130, hy + 150), (hx + 178, hy + 216)],
                [(hx + 30, hy + 88), (hx + 112, hy + 164), (hx + 160, hy + 228)],
                seed + 140)
    dl.arm_tube(arm, [(hx - 52, hy + 80), (hx + 40, hy + 150), (hx + 90, hy + 220)],
                [(hx - 30, hy + 88), (hx + 24, hy + 162), (hx + 74, hy + 232)],
                seed + 150)
    for (handx, handy) in ((hx + 176, hy + 228), (hx + 88, hy + 232)):
        handp = [(handx - 14, handy - 4), (handx + 12, handy - 8), (handx + 16, handy + 10),
                 (handx - 8, handy + 14)]
        solid(arm, [handp])
        stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=210,
               width=2.2, wob=1.0, seed=seed + 160 + int(handx))
    # 바늘 + 실선: 오른손 바늘에서 탁자 실타래까지 길게 늘어진다
    hd = handprop.d
    stroke(hd, [(hx + 182, hy + 224), (hx + 196, hy + 216)], value=(60, 60, 64),
           alpha=200, width=2.2, wob=0.5, seed=seed + 170, passes=1)
    thread = catmull([(hx + 196, hy + 216), (hx + 320, hy + 300), (hx + 420, hy + 250),
                      (hx + 500, hy + 250), (1180, 700)], 12)
    stroke(hd, thread, value=(100, 100, 104), alpha=140, width=1.6, wob=1.0,
           seed=seed + 171, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 17 ----
def _build_d_laundry(bubble_c, rx, ry, trails, seed):
    # 17 laundry: 야외 빨랫줄에 옷을 거는 사람.
    # 빨랫줄은 y 400 가로지름, 옷 3벌은 왼쪽, 인물은 오른쪽에서 셔츠를 건다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 5, bottom=640)
    dl.sun(bg, 1650, 140, 44, seed + 8)
    dl.cloud_puff(bg, 1100, 100, 90, 26, seed + 12)
    dl.cloud_puff(bg, 950, 90, 80, 24, seed + 14)
    dl.ground_hatch(bg, 900, seed + 16)
    for (gx, gy, gs) in ((200, 940, 1.0), (420, 980, 0.8), (1760, 950, 1.0),
                         (1560, 1000, 0.8), (80, 1020, 0.9)):
        dl.grass_tuft(bg, gx, gy, gs, seed + 20 + gx)

    # ---- 빨랫줄 기둥 2개 + 줄 (prop) ----
    pd = prop.d
    for px0 in (220, 1740):
        stroke(pd, [(px0, 400), (px0, 920)], value=(46, 46, 50), alpha=215,
               width=3.0, wob=1.2, seed=seed + 30 + px0)
        stroke(pd, [(px0 - 14, 400), (px0 + 14, 400)], value=(46, 46, 50),
               alpha=200, width=2.4, wob=0.8, seed=seed + 31 + px0, passes=1)
    stroke(pd, [(220, 400), (1740, 400)], value=(60, 60, 64), alpha=190,
           width=2.2, wob=1.0, seed=seed + 32, passes=1)
    # 줄에 걸린 옷 3벌 (왼쪽): 셔츠·수건·양말
    def _hang(x0, w, h, kind):
        cloth = [(x0, 400), (x0 + w, 400), (x0 + w, 400 + h), (x0, 400 + h)]
        solid(prop, [cloth])
        hatch(pd, [cloth], angle=-40, spacing=10, value=(130, 130, 134), alpha=55,
              seed=seed + 40 + int(x0), dash=(14, 30, 8), width=1.4)
        stroke(pd, cloth + [cloth[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=0.9, seed=seed + 41 + int(x0))
        if kind == "shirt":
            stroke(pd, [(x0, 400), (x0 - 26, 430), (x0 - 20, 470), (x0, 440)],
                   value=(56, 56, 60), alpha=195, width=2.0, wob=0.8,
                   seed=seed + 42 + int(x0), passes=1)
            stroke(pd, [(x0 + w, 400), (x0 + w + 26, 430), (x0 + w + 20, 470),
                        (x0 + w, 440)], value=(56, 56, 60), alpha=195, width=2.0,
                   wob=0.8, seed=seed + 43 + int(x0), passes=1)
            for fy in (470, 520, 570):
                stroke(pd, [(x0 + 10, fy), (x0 + w - 10, fy)], value=(110, 110, 114),
                       alpha=90, width=1.3, wob=0.7, seed=seed + 44 + int(x0) + fy,
                       passes=1, step=5)
        elif kind == "towel":
            for fy in (450, 500, 550):
                stroke(pd, [(x0 + 8, fy), (x0 + w - 8, fy)], value=(110, 110, 114),
                       alpha=90, width=1.3, wob=0.7, seed=seed + 45 + int(x0) + fy,
                       passes=1, step=5)
        # 빨래집게 2개
        for pinx in (x0 + 12, x0 + w - 12):
            stroke(pd, [(pinx, 388), (pinx, 404)], value=(60, 60, 64), alpha=190,
                   width=2.4, wob=0.5, seed=seed + 46 + int(pinx), passes=1)
    _hang(330, 150, 190, "shirt")
    _hang(560, 110, 160, "towel")
    _hang(720, 60, 110, "sock")
    # 빨래 바구니 (오른쪽 바닥)
    basket = [(1480, 830), (1660, 830), (1644, 920), (1496, 920)]
    solid(prop, [basket])
    hatch(pd, [basket], angle=0, spacing=8, value=(128, 128, 132), alpha=65,
          seed=seed + 60, dash=(14, 30, 8), width=1.4)
    stroke(pd, basket + [basket[0]], value=(50, 50, 54), alpha=205, width=2.4,
           wob=1.0, seed=seed + 61)
    for by in (856, 882, 906):
        stroke(pd, [(1488, by), (1652, by)], value=(110, 110, 114), alpha=90,
               width=1.4, wob=0.8, seed=seed + 62 + by, passes=1, step=5)
    for (sx0, sy0) in ((1520, 830), (1570, 830), (1620, 830)):
        ball = ellipse_poly(sx0, sy0 - 10, 18, 18, n=16)
        stroke(pd, ball + [ball[0]], value=(80, 80, 84), alpha=160, width=1.8,
               wob=0.8, seed=seed + 63 + sx0, passes=1)

    # ---- 인물: 오른쪽에 서서 양팔을 들어 셔츠를 건다 ----
    hx, hy = 1150, 470
    dl.head_profile(head, hx, hy, 52, seed + 100, facing=1)
    _shirt_torso(torso, hx, hy + 62, 722, seed + 110, half_w=60)
    for leg in ([(hx - 60, 715), (hx - 8, 715), (hx - 12, 898), (hx - 64, 898)],
                [(hx + 8, 715), (hx + 60, 715), (hx + 64, 898), (hx + 12, 898)]):
        solid(legs, [leg])
        hatch(legs.d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=seed + 120 + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=seed + 121 + int(leg[0][0]))
    for shoe in ([(hx - 72, 896), (hx - 6, 896), (hx + 2, 914), (hx - 80, 914)],
                 [(hx + 6, 896), (hx + 72, 896), (hx + 80, 914), (hx - 2, 914)]):
        solid(legs, [shoe])
        stroke(legs.d, shoe + [shoe[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=seed + 130 + int(shoe[0][0]))
    # 양팔 위로: 손이 빨랫줄에 닿는다 (셔츠는 머리 오른쪽 옆에 건다)
    dl.arm_tube(arm, [(hx - 52, hy + 78), (hx + 0, hy + 0), (hx + 102, hy - 78)],
                [(hx - 30, hy + 84), (hx + 22, hy + 6), (hx + 128, hy - 72)],
                seed + 140)
    dl.arm_tube(arm, [(hx + 52, hy + 78), (hx + 150, hy + 0), (hx + 222, hy - 78)],
                [(hx + 30, hy + 84), (hx + 128, hy + 6), (hx + 196, hy - 72)],
                seed + 150)
    for (handx, handy) in ((hx + 110, hy - 84), (hx + 230, hy - 84)):
        handp = [(handx - 14, handy), (handx + 14, handy - 6), (handx + 18, handy + 12),
                 (handx - 8, handy + 16)]
        solid(arm, [handp])
        stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=210,
               width=2.4, wob=1.0, seed=seed + 160 + int(handx))
    # 손에 들린 셔츠 (front): 줄에 걸리는 중, 바람에 펄럭이는 아랫단.
    # 머리(1150, 470)를 가리지 않게 오른쪽 옆에 건다.
    shirt = [(hx + 96, 396), (hx + 246, 396), (hx + 252, 560), (hx + 210, 588),
             (hx + 130, 588), (hx + 88, 560)]
    solid(front, [shirt])
    hatch(front.d, [shirt], angle=-40, spacing=10, value=(130, 130, 134), alpha=55,
          seed=seed + 170, dash=(14, 30, 8), width=1.4)
    stroke(front.d, catmull(shirt, 8), value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.2, seed=seed + 171)
    for fy in (460, 510, 556):
        stroke(front.d, [(hx + 104, fy), (hx + 236, fy)], value=(110, 110, 114),
               alpha=90, width=1.3, wob=0.7, seed=seed + 172 + fy, passes=1, step=5)
    for pinx in (hx + 112, hx + 228):
        stroke(front.d, [(pinx, 388), (pinx, 404)], value=(60, 60, 64), alpha=190,
               width=2.4, wob=0.5, seed=seed + 173 + int(pinx), passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 18 ----
def _build_d_plant(bubble_c, rx, ry, trails, seed):
    # 18 plant: 무릎 꿇고 큰 화분을 가꾸는 사람.
    # 왼쪽 창문, 오른쪽 큰 화분(잎은 말풍선 아래까지만), 바닥 작은 물뿌리개.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _wall_floor(bg, seed + 5, floor_y=920, wall_y=620)
    # 왼쪽 창문 (낮)
    _window(bg, 90, 140, 420, 500, seed + 10, kind="day")
    # 러그 (무릎 아래)
    rug = [(480, 950), (1050, 950), (1050, 1010), (480, 1010)]
    solid(bg, [rug])
    hatch(d, [rug], angle=0, spacing=9, value=(130, 130, 134), alpha=60,
          seed=seed + 20, dash=(16, 34, 8), width=1.4)
    stroke(d, rug + [rug[0]], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.0, seed=seed + 21)

    # ---- 큰 화분 (prop, 오른쪽) ----
    pd = prop.d
    bigpot = [(1120, 760), (1440, 760), (1424, 920), (1136, 920)]
    solid(prop, [bigpot])
    hatch(pd, [bigpot], angle=80, spacing=9, value=(120, 120, 124), alpha=75,
          seed=seed + 30, dash=(12, 26, 6), width=1.4)
    stroke(pd, bigpot + [bigpot[0]], value=(46, 46, 50), alpha=215, width=2.8,
           wob=1.0, seed=seed + 31)
    stroke(pd, [(1120, 760), (1440, 760)], value=(40, 40, 44), alpha=220,
           width=3.0, wob=0.8, seed=seed + 32, passes=1)
    stroke(pd, [(1130, 800), (1430, 800)], value=(90, 90, 94), alpha=130,
           width=1.6, wob=0.8, seed=seed + 33, passes=1)
    # 잎: 화분에서 위로 — 끝은 y 540까지만 (말풍선 아래).
    # 뾰족한 잎 모양 + 중심 잎맥 (작은 타원은 풍선처럼 보인다).
    for (lx0, ly0, lx1, ly1) in ((1280, 760, 1200, 590), (1280, 760, 1280, 575),
                                 (1280, 760, 1360, 590), (1280, 760, 1140, 620),
                                 (1280, 760, 1420, 620), (1280, 760, 1240, 660),
                                 (1280, 760, 1330, 650)):
        stroke(pd, catmull([(lx0, ly0), ((lx0 + lx1) // 2, (ly0 + ly1) // 2 - 12),
                            (lx1, ly1)], 6), value=(68, 68, 72), alpha=180,
               width=2.2, wob=1.0, seed=seed + 34 + lx1, passes=1)
        leaf = [(lx1 - 18, ly1 + 8), (lx1 - 28, ly1 - 22), (lx1, ly1 - 54),
                (lx1 + 28, ly1 - 22), (lx1 + 18, ly1 + 8)]
        solid(prop, [leaf])
        stroke(pd, leaf + [leaf[0]], value=(64, 64, 68), alpha=190, width=2.0,
               wob=0.9, seed=seed + 35 + lx1, passes=1)
        stroke(pd, [(lx1, ly1 + 4), (lx1, ly1 - 48)], value=(110, 110, 114),
               alpha=130, width=1.4, wob=0.5, seed=seed + 36 + lx1, passes=1)
    # 새 잎 2개 (돋아나는 작은 잎)
    for (nx0, ny0) in ((1240, 700), (1330, 690)):
        sprout = catmull([(nx0, ny0), (nx0 - 6, ny0 - 26), (nx0 + 4, ny0 - 44)], 5)
        stroke(pd, sprout, value=(76, 76, 80), alpha=180, width=2.0, wob=0.8,
               seed=seed + 40 + nx0, passes=1)
    # 작은 화분 (왼쪽 바닥)
    smallpot = [(480, 820), (600, 820), (592, 920), (488, 920)]
    solid(prop, [smallpot])
    stroke(pd, smallpot + [smallpot[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=seed + 45)
    for (lx0, ly0, lx1, ly1) in ((540, 820, 510, 740), (540, 820, 540, 720),
                                 (540, 820, 575, 745)):
        stroke(pd, catmull([(lx0, ly0), ((lx0 + lx1) // 2, (ly0 + ly1) // 2 - 8),
                            (lx1, ly1)], 5), value=(72, 72, 76), alpha=175,
               width=1.8, wob=0.8, seed=seed + 46 + lx1, passes=1)
    # 물뿌리개 (바닥, 인물 옆): 몸통을 키워 주둥이·손잡이가 읽히게
    can = [(920, 848), (1004, 848), (1014, 906), (930, 912), (914, 896)]
    solid(prop, [can])
    hatch(pd, [can], angle=-40, spacing=8, value=(120, 120, 124), alpha=70,
          seed=seed + 49, dash=(12, 26, 6), width=1.4)
    stroke(pd, catmull(can, 8), value=(52, 52, 56), alpha=200, width=2.4,
           wob=0.8, seed=seed + 50)
    stroke(pd, [(1004, 852), (1044, 830), (1056, 842)], value=(52, 52, 56),
           alpha=195, width=2.4, wob=0.6, seed=seed + 51, passes=1)
    stroke(pd, [(920, 852), (902, 832), (914, 824)], value=(60, 60, 64),
           alpha=185, width=2.2, wob=0.6, seed=seed + 52, passes=1)

    # ---- 인물: 무릎 꿇고 화분을 향해 손을 뻗는다 ----
    hx, hy = 700, 520
    dl.head_profile(head, hx, hy, 52, seed + 100, facing=1)
    # 무릎 꿇은 상체: 곧게 선 몸통, 허리는 무릎 위
    _shirt_torso(torso, hx, hy + 62, 800, seed + 110, half_w=62)
    # 무릎 꿇은 다리: 허벅지 아래로 → 무릎(바닥) → 정강이는 바닥 뒤로
    thigh = [(hx - 50, 780), (hx + 50, 780), (hx + 62, 884), (hx - 38, 884)]
    solid(legs, [thigh])
    hatch(legs.d, [thigh], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed + 120, dash=(12, 26, 6), width=1.4)
    stroke(legs.d, thigh + [thigh[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 121)
    # 엉덩이 접힘선 (몸통과 허벅지 구분)
    stroke(legs.d, [(hx - 50, 800), (hx + 50, 800)], value=(80, 80, 84),
           alpha=150, width=1.8, wob=0.8, seed=seed + 124, passes=1)
    shin = [(hx - 46, 884), (hx + 78, 884), (hx + 60, 912), (hx - 120, 912)]
    solid(legs, [shin])
    stroke(legs.d, shin + [shin[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 122)
    # 무릎 보호대 느낌의 무릎선
    stroke(legs.d, [(hx + 60, 884), (hx + 78, 884)], value=(80, 80, 84),
           alpha=160, width=1.8, wob=0.6, seed=seed + 123, passes=1)
    # 양팔 앞으로: 오른손은 흙을 만지고 왼손은 작은 삽을 든다
    dl.arm_tube(arm, [(hx + 54, hy + 80), (hx + 150, hy + 130), (hx + 210, hy + 190)],
                [(hx + 32, hy + 88), (hx + 132, hy + 146), (hx + 192, hy + 204)],
                seed + 130)
    dl.arm_tube(arm, [(hx - 54, hy + 80), (hx + 60, hy + 140), (hx + 130, hy + 200)],
                [(hx - 32, hy + 88), (hx + 44, hy + 152), (hx + 114, hy + 214)],
                seed + 140)
    for (handx, handy) in ((hx + 208, hy + 202), (hx + 128, hy + 212)):
        handp = [(handx - 14, handy - 4), (handx + 12, handy - 8), (handx + 16, handy + 10),
                 (handx - 8, handy + 14)]
        solid(arm, [handp])
        stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=210,
               width=2.2, wob=1.0, seed=seed + 150 + int(handx))
    # 작은 삽 (handprop): 왼손에 쥔 짧은 삽 (화분까지 긴 자루는 실처럼 보인다)
    hd = handprop.d
    stroke(hd, [(hx + 128, hy + 212), (hx + 168, hy + 246)], value=(56, 56, 60),
           alpha=205, width=2.6, wob=0.8, seed=seed + 160, passes=1)
    spade = [(hx + 162, hy + 240), (hx + 188, hy + 236), (hx + 196, hy + 262),
             (hx + 172, hy + 270)]
    solid(handprop, [spade])
    stroke(hd, spade + [spade[0]], value=(52, 52, 56), alpha=200, width=2.0,
           wob=0.8, seed=seed + 161)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 19 ----
def _build_d_mirror(bubble_c, rx, ry, trails, seed):
    # 19 mirror: 오른쪽 전신거울 앞에 서서 빗으로 머리를 빗는 사람.
    # 거울 속에는 옅은 뒷모습 반사가 보인다. 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _wall_floor(bg, seed + 5, floor_y=920, wall_y=620)
    # 러그
    rug = [(480, 950), (1020, 950), (1020, 1010), (480, 1010)]
    solid(bg, [rug])
    hatch(d, [rug], angle=0, spacing=9, value=(130, 130, 134), alpha=60,
          seed=seed + 20, dash=(16, 34, 8), width=1.4)
    stroke(d, rug + [rug[0]], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.0, seed=seed + 21)

    # ---- 전신거울 (prop, 오른쪽) ----
    pd = prop.d
    mirror = [(1250, 200), (1750, 200), (1750, 920), (1250, 920)]
    solid(prop, [mirror])
    stroke(pd, mirror + [mirror[0]], value=(42, 42, 46), alpha=220, width=3.2,
           wob=1.2, seed=seed + 30)
    inner = [(1270, 220), (1730, 220), (1730, 900), (1270, 900)]
    stroke(pd, inner + [inner[0]], value=(80, 80, 84), alpha=170, width=2.0,
           wob=1.0, seed=seed + 31, passes=1)
    # 거울 속 옅은 반사: 뒷모습 머리 + 어깨 + 팔 (옅은 선만)
    refl_head = ellipse_poly(1500, 470, 52, 56, n=24)
    stroke(pd, refl_head + [refl_head[0]], value=(130, 130, 134), alpha=110,
           width=1.8, wob=1.2, seed=seed + 32, passes=1)
    for k in range(5):
        xx = 1462 + k * 16
        stroke(pd, catmull([(xx, 420), (xx + 6, 460), (xx - 3, 500)], 5),
               value=(140, 140, 144), alpha=90, width=1.4, wob=0.8,
               seed=seed + 33 + k, passes=1)
    stroke(pd, [(1430, 560), (1570, 560)], value=(130, 130, 134), alpha=110,
           width=1.8, wob=1.0, seed=seed + 40, passes=1)
    stroke(pd, catmull([(1430, 560), (1420, 660), (1428, 780)], 8),
           value=(130, 130, 134), alpha=100, width=1.8, wob=1.0, seed=seed + 41, passes=1)
    stroke(pd, catmull([(1570, 560), (1580, 660), (1572, 780)], 8),
           value=(130, 130, 134), alpha=100, width=1.8, wob=1.0, seed=seed + 42, passes=1)
    # 반사 속 들어 올린 팔 (빗질하는 팔)
    stroke(pd, catmull([(1560, 570), (1600, 500), (1580, 430)], 8),
           value=(130, 130, 134), alpha=100, width=1.8, wob=1.0, seed=seed + 43, passes=1)
    # 거울 받침 다리
    for lx in (1300, 1700):
        stroke(pd, [(lx, 920), (lx - 16, 950)], value=(48, 48, 52), alpha=200,
               width=2.4, wob=1.0, seed=seed + 44 + lx)
        stroke(pd, [(lx, 920), (lx + 16, 950)], value=(48, 48, 52), alpha=200,
               width=2.4, wob=1.0, seed=seed + 45 + lx)
    # 오른쪽 구석 작은 화분
    corner_pot = [(1800, 830), (1900, 830), (1892, 920), (1808, 920)]
    solid(prop, [corner_pot])
    stroke(pd, corner_pot + [corner_pot[0]], value=(52, 52, 56), alpha=200,
           width=2.2, wob=0.8, seed=seed + 50)
    for (lx0, ly0, lx1, ly1) in ((1850, 830, 1820, 750), (1850, 830, 1850, 730),
                                 (1850, 830, 1880, 750)):
        stroke(pd, catmull([(lx0, ly0), ((lx0 + lx1) // 2, (ly0 + ly1) // 2 - 8),
                            (lx1, ly1)], 5), value=(72, 72, 76), alpha=175,
               width=1.8, wob=0.8, seed=seed + 51 + lx1, passes=1)

    # ---- 인물: 왼쪽에 서서 오른쪽 거울을 보며 빗질한다 ----
    hx, hy = 700, 470
    dl.head_profile(head, hx, hy, 52, seed + 100, facing=1)
    _shirt_torso(torso, hx, hy + 62, 722, seed + 110, half_w=60)
    for leg in ([(hx - 60, 715), (hx - 8, 715), (hx - 12, 898), (hx - 64, 898)],
                [(hx + 8, 715), (hx + 60, 715), (hx + 64, 898), (hx + 12, 898)]):
        solid(legs, [leg])
        hatch(legs.d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=seed + 120 + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=seed + 121 + int(leg[0][0]))
    for shoe in ([(hx - 72, 896), (hx - 6, 896), (hx + 2, 914), (hx - 80, 914)],
                 [(hx + 6, 896), (hx + 72, 896), (hx + 80, 914), (hx - 2, 914)]):
        solid(legs, [shoe])
        stroke(legs.d, shoe + [shoe[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=seed + 130 + int(shoe[0][0]))
    # 오른팔: 위로 들어 머리 옆에서 빗질한다
    dl.arm_tube(arm, [(hx + 52, hy + 80), (hx + 96, hy + 10), (hx + 78, hy - 52)],
                [(hx + 30, hy + 88), (hx + 72, hy + 16), (hx + 54, hy - 46)],
                seed + 140)
    # 왼팔: 몸 옆으로 늘어짐
    dl.arm_down(arm, (hx - 52, hy + 80), (hx - 66, hy + 268), seed + 150)
    # 빗 (handprop): 머리 옆에 댄 빗 + 빗살
    hd = handprop.d
    comb = [(hx + 62, hy - 58), (hx + 96, hy - 66), (hx + 100, hy - 46),
            (hx + 66, hy - 38)]
    solid(handprop, [comb])
    stroke(hd, comb + [comb[0]], value=(50, 50, 54), alpha=205, width=2.2,
           wob=0.8, seed=seed + 160)
    for k in range(5):
        tx = hx + 68 + k * 6
        stroke(hd, [(tx, hy - 40), (tx + 2, hy - 26)], value=(70, 70, 74),
               alpha=180, width=1.6, wob=0.5, seed=seed + 161 + k, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 20 ----
def _build_d_diary(bubble_c, rx, ry, trails, seed):
    # 20 diary: 밤, 침대 끝에 앉아 스탠드 불빛 아래 일기를 쓴다.
    # 오른쪽 협탁 + 스탠드(빛 원뿔) + 창문 속 달·별. 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 밤 벽: 위쪽 교차 해칭 워시
    hatch(d, [[(0, 0), (1920, 0), (1920, 620), (0, 620)]], angle=-40, spacing=10,
          value=(130, 130, 134), alpha=55, seed=seed + 5, dash=(16, 34, 8), width=1.5)
    hatch(d, [[(0, 0), (1920, 0), (1920, 620), (0, 620)]], angle=55, spacing=14,
          value=(140, 140, 144), alpha=35, seed=seed + 6, dash=(18, 40, 10), width=1.4)
    _wall_floor(bg, seed + 8, floor_y=920, wall_y=620)
    # 오른쪽 창문 (밤: 달·별)
    _window(bg, 1620, 120, 1880, 400, seed + 10, kind="night")
    # 러그
    rug = [(420, 950), (1100, 950), (1100, 1010), (420, 1010)]
    solid(bg, [rug])
    hatch(d, [rug], angle=0, spacing=9, value=(130, 130, 134), alpha=60,
          seed=seed + 20, dash=(16, 34, 8), width=1.4)
    stroke(d, rug + [rug[0]], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.0, seed=seed + 21)

    # ---- 침대 (prop) ----
    pd = prop.d
    headboard = [(350, 560), (400, 560), (400, 830), (350, 830)]
    solid(prop, [headboard])
    hatch(pd, [headboard], angle=86, spacing=9, value=(122, 122, 126), alpha=75,
          seed=seed + 30, dash=(18, 40, 8), width=1.3)
    stroke(pd, headboard + [headboard[0]], value=(46, 46, 50), alpha=215,
           width=2.6, wob=1.2, seed=seed + 31)
    pillow = [(430, 690), (620, 690), (650, 745), (620, 800), (430, 800), (400, 745)]
    solid(prop, [pillow])
    stroke(pd, catmull(pillow, 8), value=(60, 60, 64), alpha=195, width=2.4,
           wob=1.2, seed=seed + 32)
    hatch(pd, [pillow], angle=-40, spacing=10, value=(130, 130, 134), alpha=55,
          seed=seed + 33, dash=(14, 30, 8), width=1.4)
    mattress = [(350, 780), (1150, 780), (1150, 860), (350, 860)]
    solid(prop, [mattress])
    stroke(pd, mattress + [mattress[0]], value=(44, 44, 48), alpha=220,
           width=3.0, wob=1.2, seed=seed + 34)
    hatch(pd, [mattress], angle=4, spacing=9, value=(126, 126, 130), alpha=60,
          seed=seed + 35, dash=(18, 40, 12), width=1.3)
    for fy in (800, 822, 844):
        stroke(pd, [(360, fy), (1140, fy)], value=(110, 110, 114), alpha=90,
               width=1.4, wob=0.8, seed=seed + 36 + fy, passes=1, step=5)
    for lx in (400, 1100):
        stroke(pd, [(lx, 860), (lx, 920)], value=(48, 48, 52), alpha=208,
               width=2.6, wob=1.2, seed=seed + 40 + lx)

    # ---- 협탁 + 스탠드 (prop, 오른쪽) ----
    nightstand = [(1280, 780), (1560, 780), (1560, 920), (1280, 920)]
    solid(prop, [nightstand])
    stroke(pd, nightstand + [nightstand[0]], value=(46, 46, 50), alpha=215,
           width=2.6, wob=1.2, seed=seed + 45)
    hatch(pd, [nightstand], angle=86, spacing=11, value=(124, 124, 128), alpha=60,
          seed=seed + 46, dash=(16, 34, 8), width=1.4)
    stroke(pd, [(1280, 850), (1560, 850)], value=(80, 80, 84), alpha=150,
           width=1.8, wob=0.8, seed=seed + 47, passes=1)
    stroke(pd, [(1400, 814), (1430, 814)], value=(70, 70, 74), alpha=170,
           width=2.0, wob=0.6, seed=seed + 48, passes=1)
    # 스탠드: 받침 + 기둥 + 갓
    lamp_base = ellipse_poly(1420, 780, 34, 10, n=18)
    solid(prop, [lamp_base])
    stroke(pd, lamp_base + [lamp_base[0]], value=(52, 52, 56), alpha=200,
           width=2.2, wob=0.8, seed=seed + 50, passes=1)
    stroke(pd, [(1420, 776), (1420, 660)], value=(56, 56, 60), alpha=200,
           width=2.4, wob=0.8, seed=seed + 51, passes=1)
    shade = [(1370, 660), (1470, 660), (1490, 590), (1350, 590)]
    solid(prop, [shade])
    hatch(pd, [shade], angle=-40, spacing=7, value=(120, 120, 124), alpha=80,
          seed=seed + 52, dash=(12, 26, 6), width=1.4)
    stroke(pd, shade + [shade[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 53)
    # 빛 원뿔: 갓에서 왼쪽 아래(침대·일기 쪽)로 비스듬히 떨어진다
    dl.beam(prop, 1400, 630, 1050, 780, 860, seed + 55)
    # 협탁 위 책 한 권
    book = [(1310, 748), (1390, 748), (1390, 780), (1310, 780)]
    solid(prop, [book])
    stroke(pd, book + [book[0]], value=(56, 56, 60), alpha=195, width=2.0,
           wob=0.8, seed=seed + 60)

    # ---- 인물: 침대 끝에 앉아 일기를 쓴다 (옆모습, 오른쪽을 봄) ----
    hx, hy = 780, 530
    dl.head_profile(head, hx, hy, 52, seed + 100, facing=1)
    _shirt_torso(torso, hx, hy + 62, 772, seed + 110, half_w=60)
    # 앉은 다리: 허벅지 앞으로, 정강이 아래로
    thigh = [(hx - 52, 748), (hx + 168, 742), (hx + 172, 796), (hx - 48, 800)]
    solid(legs, [thigh])
    hatch(legs.d, [thigh], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed + 120, dash=(12, 26, 6), width=1.4)
    stroke(legs.d, thigh + [thigh[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 121)
    shin = [(hx + 122, 790), (hx + 168, 790), (hx + 168, 896), (hx + 122, 896)]
    solid(legs, [shin])
    stroke(legs.d, shin + [shin[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 122)
    foot = [(hx + 116, 894), (hx + 172, 894), (hx + 196, 912), (hx + 110, 912)]
    solid(legs, [foot])
    stroke(legs.d, foot + [foot[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 123)
    # 펼친 일기 (front, 무릎 위): 왼쪽·오른쪽 페이지 + 글줄
    diary = [(hx + 60, 716), (hx + 240, 710), (hx + 252, 782), (hx + 72, 790)]
    solid(front, [diary])
    stroke(front.d, diary + [diary[0]], value=(56, 56, 60), alpha=195, width=2.2,
           wob=1.0, seed=seed + 130)
    stroke(front.d, [(hx + 152, 712), (hx + 160, 786)], value=(80, 80, 84),
           alpha=160, width=1.8, wob=0.6, seed=seed + 131, passes=1)
    for k, ly0 in enumerate((730, 746, 762, 776)):
        stroke(front.d, [(hx + 76, ly0), (hx + 144, ly0 - 2)], value=(110, 110, 114),
               alpha=130, width=1.4, wob=0.5, seed=seed + 132 + k, passes=1, step=4)
        stroke(front.d, [(hx + 168, ly0 - 2), (hx + 236, ly0 - 4)], value=(110, 110, 114),
               alpha=130, width=1.4, wob=0.5, seed=seed + 136 + k, passes=1, step=4)
    # 양팔 아래로: 오른손은 펜을 쥐고 일기 위에
    dl.arm_tube(arm, [(hx + 52, hy + 80), (hx + 130, hy + 150), (hx + 178, hy + 216)],
                [(hx + 30, hy + 88), (hx + 112, hy + 164), (hx + 160, hy + 228)],
                seed + 140)
    dl.arm_tube(arm, [(hx - 52, hy + 80), (hx + 40, hy + 150), (hx + 90, hy + 220)],
                [(hx - 30, hy + 88), (hx + 24, hy + 162), (hx + 74, hy + 232)],
                seed + 150)
    for (handx, handy) in ((hx + 176, hy + 228), (hx + 88, hy + 232)):
        handp = [(handx - 14, handy - 4), (handx + 12, handy - 8), (handx + 16, handy + 10),
                 (handx - 8, handy + 14)]
        solid(arm, [handp])
        stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=210,
               width=2.2, wob=1.0, seed=seed + 160 + int(handx))
    # 펜 (handprop): 오른손에서 일기 페이지로
    hd = handprop.d
    stroke(hd, [(hx + 182, hy + 224), (hx + 206, hy + 244)], value=(48, 48, 52),
           alpha=210, width=2.4, wob=0.5, seed=seed + 170, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 계약 ----
CUSTOM_BUILDERS = {
    "d_morning_bed": _build_d_morning_bed,
    "d_kitchen": _build_d_kitchen,
    "d_cooking": _build_d_cooking,
    "d_balcony": _build_d_balcony,
    "d_desk_home": _build_d_desk_home,
    "d_sewing": _build_d_sewing,
    "d_laundry": _build_d_laundry,
    "d_plant": _build_d_plant,
    "d_mirror": _build_d_mirror,
    "d_diary": _build_d_diary,
}

BUBBLE = {
    "morning_bed": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (700, 480)},
    "kitchen": {"bubble": (500.0, 300.0), "rx": 420.0, "ry": 210.0, "head": (1250, 440)},
    "cooking": {"bubble": (540.0, 320.0), "rx": 460.0, "ry": 250.0, "head": (700, 440)},
    "balcony": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (650, 450)},
    "desk_home": {"bubble": (540.0, 280.0), "rx": 440.0, "ry": 200.0, "head": (900, 480)},
    "sewing": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (700, 480)},
    "laundry": {"bubble": (450.0, 200.0), "rx": 380.0, "ry": 150.0, "head": (1150, 470)},
    "plant": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (700, 520)},
    "mirror": {"bubble": (500.0, 250.0), "rx": 440.0, "ry": 180.0, "head": (700, 470)},
    "diary": {"bubble": (540.0, 280.0), "rx": 460.0, "ry": 230.0, "head": (780, 530)},
}
