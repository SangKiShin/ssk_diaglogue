#!/usr/bin/env python3
"""91~100번 세밀화 빌더 (마음·상상).

등대 데모 스타일: 원본 미니멀 선 스타일은 버리고 목탄화 질감만 유지해
세밀하게 다시 그린다. 각 씬은 처음부터 새로 그린 맞춤 구성이다.
gen_scenes.py / pose_lib.py / scene_*.py는 건드리지 않는다.
"""
import math
import random

import pose_lib as pl
import detail_lib as dl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid

INK = (40, 40, 44)
MID = (70, 70, 74)
SOFT = (110, 110, 114)


def _balloon_shape(ly, cx, cy, bw, bh, seed):
    """풍선 한 개: 타원 몸통 + 세로 결 + 아래 매듭 + 줄 고리."""
    d = ly.d
    body = ellipse_poly(cx, cy, bw, bh, n=28)
    solid(ly, [body])
    hatch(d, [body], angle=-40, spacing=10, value=(130, 130, 134), alpha=55,
          seed=seed, dash=(14, 30, 8), width=1.4)
    stroke(d, body + [body[0]], value=INK, alpha=220, width=2.6, wob=1.2, seed=seed + 1)
    stroke(d, [(cx, cy - bh + 8), (cx, cy + bh - 8)], value=SOFT, alpha=120,
           width=1.5, wob=0.8, seed=seed + 2, passes=1)
    stroke(d, [(cx - bw * 0.55, cy - bh * 0.4), (cx - bw * 0.55, cy + bh * 0.4)],
           value=SOFT, alpha=100, width=1.4, wob=0.8, seed=seed + 3, passes=1)
    stroke(d, [(cx + bw * 0.55, cy - bh * 0.4), (cx + bw * 0.55, cy + bh * 0.4)],
           value=SOFT, alpha=100, width=1.4, wob=0.8, seed=seed + 4, passes=1)
    knot = [(cx - 10, cy + bh), (cx + 10, cy + bh), (cx, cy + bh + 16)]
    solid(ly, [knot])
    stroke(d, knot + [knot[0]], value=MID, alpha=200, width=2.0, wob=0.8, seed=seed + 5)
    return (cx, cy + bh + 16)


def _paper_plane(ly, cx, cy, s, seed, tilt=0.0):
    """종이비행기 한 대: 접힌 삼각 날개 + 가운데 접은 선 + 꼬리."""
    d = ly.d
    c, sn = math.cos(tilt), math.sin(tilt)

    def rot(px, py):
        return (cx + (px - cx) * c - (py - cy) * sn,
                cy + (px - cx) * sn + (py - cy) * c)

    nose = rot(cx + 70 * s, cy)
    top = rot(cx - 50 * s, cy - 26 * s)
    bot = rot(cx - 50 * s, cy + 26 * s)
    mid = rot(cx - 10 * s, cy)
    wing = [nose, top, mid]
    solid(ly, [wing])
    hatch(d, [wing], angle=-40, spacing=7, value=(120, 120, 124), alpha=70,
          seed=seed, dash=(10, 22, 6), width=1.3)
    stroke(d, wing + [wing[0]], value=INK, alpha=220, width=2.4, wob=1.0, seed=seed + 1)
    wing2 = [nose, mid, bot]
    solid(ly, [wing2])
    stroke(d, wing2 + [wing2[0]], value=MID, alpha=200, width=2.2, wob=1.0, seed=seed + 2)
    stroke(d, [nose, rot(cx - 50 * s, cy)], value=SOFT, alpha=150, width=1.6,
           wob=0.6, seed=seed + 3, passes=1)


def _shooting_star(ly, x0, y0, x1, y1, seed):
    """별똥별 한 개: 머리 별 + 길게 갈라지는 꼬리 3줄."""
    d = ly.d
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    px, py = -uy, ux
    for k, (off, al, wd) in enumerate(((0, 210, 3.0), (10, 160, 2.2), (-10, 130, 1.8))):
        ex = x1 - ux * ln * 0.55 + px * off
        ey = y1 - uy * ln * 0.55 + py * off
        stroke(d, [(x0 + px * off * 0.4, y0 + py * off * 0.4), (ex, ey)],
               value=MID, alpha=al, width=wd, wob=0.8, seed=seed + k, passes=1, step=6)
    for (sx, sy) in ((x0 - 10, y0), (x0 + 10, y0), (x0, y0 - 10), (x0, y0 + 10)):
        stroke(d, [(x0, y0), (sx, sy)], value=MID, alpha=220, width=2.0,
               wob=0.4, seed=seed + 10, passes=1)
    dot = ellipse_poly(x0, y0, 6, 6, n=12)
    solid(ly, [dot])
    stroke(d, dot + [dot[0]], value=INK, alpha=210, width=2.0, wob=0.4, seed=seed + 11)


def _lantern(ly, cx, cy, s, seed):
    """물 위 등불 한 개: 배 모양 몸통 + 촛불 + 불꽃 + 물 위 반사."""
    d = ly.d
    body = [(cx - 46 * s, cy), (cx + 46 * s, cy), (cx + 34 * s, cy + 26 * s),
            (cx - 34 * s, cy + 26 * s)]
    solid(ly, [body])
    hatch(d, [body], angle=80, spacing=6, value=(120, 120, 124), alpha=80,
          seed=seed, dash=(10, 22, 6), width=1.4)
    stroke(d, body + [body[0]], value=INK, alpha=215, width=2.4, wob=1.0, seed=seed + 1)
    stroke(d, [(cx - 40 * s, cy + 8 * s), (cx + 40 * s, cy + 8 * s)],
           value=SOFT, alpha=130, width=1.5, wob=0.6, seed=seed + 2, passes=1)
    shade = [(cx - 26 * s, cy - 4), (cx + 26 * s, cy - 4), (cx + 20 * s, cy - 34 * s),
             (cx - 20 * s, cy - 34 * s)]
    solid(ly, [shade])
    stroke(d, shade + [shade[0]], value=MID, alpha=200, width=2.0, wob=0.8, seed=seed + 3)
    flame = [(cx, cy - 58 * s), (cx + 9 * s, cy - 38 * s), (cx, cy - 28 * s),
             (cx - 9 * s, cy - 38 * s)]
    fill_ink(d, [flame], angle=62, value=(46, 46, 50), alpha=200, seed=seed + 4,
             spacing=2.2, width=2.2)
    stroke(d, flame + [flame[0]], value=INK, alpha=215, width=2.0, wob=0.8, seed=seed + 5)
    for k in range(3):
        yy = cy + 34 * s + k * 12
        ln = 30 - k * 7
        stroke(d, [(cx - ln, yy), (cx + ln, yy)], value=(100, 100, 104),
               alpha=150 - k * 30, width=1.8, wob=0.8, seed=seed + 6 + k, passes=1, step=5)


def _sitting_cat(ly, cx, y_base, s, seed):
    """앉은 고양이 옆모습: 몸통 + 머리 + 삼각 귀 + 감싼 꼬리 + 수염."""
    d = ly.d
    # 앉은 고양이: 곧은 가슴 + 뒤쪽으로 볼록한 엉덩이 + 바닥에 감긴 꼬리
    body = [(cx - 30 * s, y_base), (cx - 38 * s, y_base - 58 * s),
            (cx - 20 * s, y_base - 88 * s), (cx + 14 * s, y_base - 88 * s),
            (cx + 30 * s, y_base - 66 * s), (cx + 40 * s, y_base - 30 * s),
            (cx + 36 * s, y_base)]
    solid(ly, [body])
    hatch(d, [body], angle=-40, spacing=8, value=(120, 120, 124), alpha=70,
          seed=seed, dash=(12, 26, 6), width=1.4)
    stroke(d, catmull(body, 8), value=INK, alpha=220, width=2.6, wob=1.2, seed=seed + 1)
    # 앞가슴 세로선 (앉은 자세의 가슴)
    stroke(d, [(cx + 8 * s, y_base - 80 * s), (cx + 12 * s, y_base - 12 * s)],
           value=SOFT, alpha=120, width=1.5, wob=0.8, seed=seed + 8, passes=1)
    head_c = ellipse_poly(cx - 6 * s, y_base - 104 * s, 24 * s, 22 * s, n=20)
    solid(ly, [head_c])
    stroke(d, head_c + [head_c[0]], value=INK, alpha=220, width=2.4, wob=1.0, seed=seed + 2)
    for ex in (-16, 6):
        ear = [(cx + (ex - 9) * s, y_base - 118 * s), (cx + (ex + 9) * s, y_base - 118 * s),
               (cx + ex * s, y_base - 142 * s)]
        solid(ly, [ear])
        stroke(d, ear + [ear[0]], value=INK, alpha=215, width=2.0, wob=0.8, seed=seed + 3 + ex)
    stroke(d, [(cx + 10 * s, y_base - 108 * s), (cx + 26 * s, y_base - 104 * s)],
           value=MID, alpha=170, width=1.6, wob=0.5, seed=seed + 5, passes=1)
    stroke(d, [(cx + 10 * s, y_base - 100 * s), (cx + 26 * s, y_base - 98 * s)],
           value=MID, alpha=140, width=1.5, wob=0.5, seed=seed + 6, passes=1)
    tail = catmull([(cx + 34 * s, y_base - 10), (cx + 60 * s, y_base - 6),
                    (cx + 68 * s, y_base - 26), (cx + 54 * s, y_base - 42)], 6)
    stroke(d, tail, value=MID, alpha=200, width=3.2, wob=1.0, seed=seed + 7)


# ------------------------------------------------------------------ 91 dream
def _build_d_dream(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    bub = (bubble_c[0], bubble_c[1], rx, ry)
    dl.sky_night(bg, seed + 1, bubble=bub, bottom=660)
    dl.stars(bg, seed + 2, bubble=bub, n=46, y_max=560)
    dl.moon(bg, 190, 130, 40, seed + 3)
    dl.gull(bg, 700, 150, 12, seed + 4)
    # 벽 + 바닥
    wall = [(0, 660), (1920, 660), (1920, 880), (0, 880)]
    solid(bg, [wall])
    hatch(bg.d, [wall], angle=4, spacing=30, value=(150, 150, 154), alpha=40,
          seed=seed + 5, dash=(16, 40, 12), width=1.3)
    stroke(bg.d, [(0, 660), (1920, 660)], value=SOFT, alpha=80, width=1.6,
           wob=1.2, seed=seed + 6, passes=1)
    dl.ground_hatch(bg, 880, seed + 7)
    # 침대: 헤드보드 + 프레임 + 다리
    hb = [(250, 560), (292, 560), (292, 800), (250, 800)]
    solid(prop, [hb])
    stroke(prop.d, hb + [hb[0]], value=INK, alpha=215, width=2.6, wob=1.2, seed=seed + 10)
    hatch(prop.d, [hb], angle=86, spacing=9, value=(122, 122, 126), alpha=75,
          seed=seed + 11, dash=(18, 40, 8), width=1.3)
    frame = [(250, 800), (1180, 800), (1180, 848), (250, 848)]
    solid(prop, [frame])
    stroke(prop.d, frame + [frame[0]], value=INK, alpha=220, width=3.0, wob=1.2, seed=seed + 12)
    hatch(prop.d, [frame], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=seed + 13, dash=(18, 40, 12), width=1.3)
    for lx in (300, 1120):
        stroke(prop.d, [(lx, 848), (lx, 920)], value=(48, 48, 52), alpha=210,
               width=2.4, wob=1.0, seed=seed + 14 + lx)
    # 베개 + 누운 사람 머리(옆모습, 오른쪽을 봄)
    pillow = [(330, 730), (480, 712), (500, 760), (340, 772)]
    solid(prop, [pillow])
    stroke(prop.d, pillow + [pillow[0]], value=MID, alpha=200, width=2.2, wob=1.2, seed=seed + 20)
    dl.head_profile(head, 430, 700, 52, seed + 21, facing=1)
    # 이불: 몸을 덮은 언덕 + 접힌 주름 + 발끝 봉우리
    blanket = [(470, 760), (620, 736), (800, 748), (980, 730), (1120, 748),
               (1160, 800), (1160, 848), (470, 848)]
    solid(torso, [blanket])
    hatch(torso.d, [blanket], angle=-40, spacing=11, value=(132, 132, 136), alpha=55,
          seed=seed + 22, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(blanket, 8), value=INK, alpha=222, width=3.0, wob=1.6, seed=seed + 23)
    for (fx0, fy0, fx1, fy1) in ((560, 756, 600, 830), (760, 758, 790, 836),
                                  (950, 752, 920, 834), (1080, 760, 1100, 830)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2 + 10), (fx1, fy1)], 6),
               value=(100, 100, 104), alpha=120, width=1.6, wob=0.8, seed=seed + 24 + fx0, passes=1)
    # 이불 위로 나온 팔: 가슴 위에 포갠 손
    dl.arm_tube(arm, [(500, 760), (560, 776), (620, 780)], [(516, 782), (570, 796), (632, 798)], seed + 30)
    handp = [(616, 772), (648, 770), (656, 792), (624, 796)]
    solid(arm, [handp])
    stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=seed + 31)
    # 꿈 구름: 머리 위 작은 구름 + 별 + 날개 (꼬리 원과 안 겹치게 오른쪽으로)
    cloud = blob(1020, 590, 170, 56, bumps=7, seed=seed + 40, amp=0.13)
    solid(bg, [cloud])
    hatch(bg.d, [cloud], angle=-40, spacing=9, value=(120, 120, 124), alpha=60,
          seed=seed + 41, dash=(14, 30, 8), width=1.4)
    stroke(bg.d, cloud + [cloud[0]], value=MID, alpha=200, width=2.4, wob=1.4, seed=seed + 42)
    cloud2 = blob(1150, 545, 95, 40, bumps=6, seed=seed + 43, amp=0.13)
    solid(bg, [cloud2])
    stroke(bg.d, cloud2 + [cloud2[0]], value=MID, alpha=190, width=2.2, wob=1.4, seed=seed + 44)
    for (sx, sy, sr) in ((980, 560, 10), (1060, 530, 7), (1130, 585, 8), (900, 600, 7)):
        stroke(bg.d, [(sx - sr, sy), (sx + sr, sy)], value=MID, alpha=200, width=1.8,
               wob=0.4, seed=seed + 45 + int(sx), passes=1)
        stroke(bg.d, [(sx, sy - sr), (sx, sy + sr)], value=MID, alpha=200, width=1.8,
               wob=0.4, seed=seed + 46 + int(sx), passes=1)
    wing = catmull([(880, 620), (830, 580), (806, 534), (846, 552), (872, 582)], 6)
    stroke(bg.d, wing, value=MID, alpha=200, width=2.2, wob=1.0, seed=seed + 50)
    wing2 = catmull([(880, 632), (846, 598), (832, 560), (866, 580), (884, 606)], 6)
    stroke(bg.d, wing2, value=SOFT, alpha=170, width=2.0, wob=1.0, seed=seed + 51)
    # 협탁 + 스탠드 + 책
    table = [(1330, 780), (1560, 780), (1560, 806), (1330, 806)]
    solid(prop, [table])
    stroke(prop.d, table + [table[0]], value=INK, alpha=215, width=2.6, wob=1.0, seed=seed + 60)
    for lx in (1370, 1520):
        stroke(prop.d, [(lx, 806), (lx, 920)], value=(48, 48, 52), alpha=210,
               width=2.2, wob=1.0, seed=seed + 61 + lx)
    stroke(prop.d, [(1445, 780), (1445, 690)], value=MID, alpha=190, width=2.2,
           wob=0.8, seed=seed + 62, passes=1)
    lamp = [(1415, 690), (1475, 690), (1465, 640), (1425, 640)]
    solid(prop, [lamp])
    stroke(prop.d, lamp + [lamp[0]], value=MID, alpha=200, width=2.2, wob=1.0, seed=seed + 63)
    book = [(1360, 780), (1420, 780), (1420, 762), (1360, 762)]
    solid(prop, [book])
    stroke(prop.d, book + [book[0]], value=MID, alpha=190, width=2.0, wob=0.8, seed=seed + 64)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ---------------------------------------------------------------- 92 balloon
def _build_d_balloon(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, seed + 1, bottom=660)
    dl.sun(bg, 1020, 150, 42, seed + 2)
    dl.cloud_puff(bg, 1050, 420, 130, 40, seed + 3)
    dl.cloud_puff(bg, 1750, 380, 110, 36, seed + 4)
    dl.cloud_puff(bg, 1350, 560, 90, 30, seed + 5)
    dl.ground_hatch(bg, 900, seed + 6)
    for (gx, gy) in ((1080, 920), (1250, 940), (1650, 930), (1800, 945)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 7 + int(gx))
    # 풍선 3개 + 손으로 모이는 줄
    hand = (1560, 400)
    knots = []
    for (bx, by, bw, bh, sd) in ((1180, 170, 68, 88, seed + 10),
                                 (1420, 110, 80, 100, seed + 11),
                                 (1660, 200, 64, 84, seed + 12)):
        knots.append(_balloon_shape(prop, bx, by, bw, bh, sd))
    for (kx, ky, sd) in zip([k[0] for k in knots], [k[1] for k in knots],
                            (seed + 20, seed + 21, seed + 22)):
        stroke(handprop.d, catmull([(kx, ky), ((kx + hand[0]) // 2 + 20, (ky + hand[1]) // 2),
                                    hand], 8), value=MID, alpha=190, width=1.8,
               wob=1.0, seed=sd, passes=1)
    # 뒷모습 인물: 하늘을 올려다봄
    dl.hair_back(head, 1450, 450, 55, seed + 30)
    dl.neck_collar(head, 1450, 505, seed + 31)
    dl.coat_long(torso, 1380, 540, 1520, 790, seed + 32)
    dl.legs_boots(legs, 1450, 790, 905, seed + 33)
    dl.scarf(arm, 1450, 540, seed + 34, direction=1)
    # 오른팔을 들어 줄을 쥠
    dl.arm_tube(arm, [(1520, 560), (1560, 500), (1568, 420)],
                [(1542, 580), (1580, 516), (1588, 428)], seed + 35)
    handp = [(1550, 392), (1580, 388), (1590, 414), (1560, 420)]
    solid(arm, [handp])
    stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 36)
    # 왼팔은 몸 옆으로
    dl.arm_down(arm, (1390, 560), (1368, 720), seed + 37)
    # 멀리 작은 새 2마리
    dl.gull(bg, 1000, 300, 11, seed + 40)
    dl.gull(bg, 1080, 260, 9, seed + 41)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# -------------------------------------------------------------------- 93 kite
def _build_d_kite(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, seed + 1, bottom=660)
    dl.sun(bg, 1050, 140, 40, seed + 2)
    dl.cloud_puff(bg, 1150, 480, 120, 38, seed + 3)
    dl.cloud_puff(bg, 1650, 560, 100, 34, seed + 4)
    dl.ground_hatch(bg, 900, seed + 5)
    for (gx, gy) in ((150, 930), (900, 940), (1200, 930), (1750, 945)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 6 + int(gx))
    dl.tree_big(prop, 1720, 905, 300, seed + 7)
    # 연: 마름모 + 십자 살 + 꼬리 리본 3개 (머리 위가 아닌 왼쪽 위 먼 곳)
    kite = [(800, 120), (905, 225), (800, 330), (695, 225)]
    solid(prop, [kite])
    hatch(prop.d, [kite], angle=62, spacing=8, value=(120, 120, 124), alpha=80,
          seed=seed + 10, dash=(12, 26, 6), width=1.5)
    stroke(prop.d, kite + [kite[0]], value=INK, alpha=220, width=2.8, wob=1.2, seed=seed + 11)
    stroke(prop.d, [(800, 120), (800, 330)], value=MID, alpha=190, width=2.0,
           wob=0.8, seed=seed + 12, passes=1)
    stroke(prop.d, [(695, 225), (905, 225)], value=MID, alpha=190, width=2.0,
           wob=0.8, seed=seed + 13, passes=1)
    for (tx, ty) in ((800, 330), (800, 330)):
        pass
    tail = catmull([(800, 330), (770, 400), (800, 470), (770, 540), (800, 600)], 8)
    stroke(prop.d, tail, value=MID, alpha=190, width=2.0, wob=1.0, seed=seed + 14, passes=1)
    for (bx, by, sd) in ((775, 395, seed + 15), (795, 465, seed + 16), (775, 535, seed + 17)):
        bow = [(bx - 16, by - 8), (bx + 16, by - 8), (bx, by + 14)]
        solid(prop, [bow])
        stroke(prop.d, bow + [bow[0]], value=MID, alpha=195, width=2.0, wob=0.8, seed=sd)
    # 연줄: 연 아래에서 손까지 곡선으로
    stroke(handprop.d, catmull([(800, 330), (720, 420), (660, 480), (610, 510)], 8),
           value=MID, alpha=195, width=2.0, wob=1.0, seed=seed + 20, passes=1)
    # 옆모습 인물: 연을 올려다보며 줄을 쥠
    dl.head_profile(head, 450, 460, 55, seed + 30, facing=1)
    dl.neck_collar(head, 450, 515, seed + 31)
    dl.coat_long(torso, 380, 550, 520, 790, seed + 32)
    dl.legs_boots(legs, 450, 790, 905, seed + 33)
    dl.scarf(arm, 450, 550, seed + 34, direction=1)
    # 오른팔을 들어 줄을 쥠 (손이 줄 끝에 닿는다)
    dl.arm_tube(arm, [(516, 570), (560, 540), (600, 516)],
                [(534, 592), (578, 560), (616, 534)], seed + 35)
    handp = [(596, 500), (624, 496), (632, 520), (604, 526)]
    solid(arm, [handp])
    stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 36)
    dl.arm_down(arm, (392, 570), (372, 720), seed + 37)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------- 94 paper_plane
def _build_d_paper_plane(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, seed + 1, bottom=660)
    dl.sun(bg, 1000, 130, 38, seed + 2)
    dl.cloud_puff(bg, 700, 150, 110, 34, seed + 3)
    dl.cloud_puff(bg, 1250, 500, 100, 32, seed + 4)
    dl.ground_hatch(bg, 900, seed + 5)
    for (gx, gy) in ((150, 930), (900, 940), (1500, 930), (1800, 945)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 6 + int(gx))
    dl.tree_big(prop, 1750, 905, 280, seed + 7)
    # 점선 궤적 + 종이비행기 3대
    traj = catmull([(620, 400), (700, 330), (800, 290), (900, 250)], 10)
    for i in range(len(traj) - 1):
        if i % 2 == 0:
            stroke(handprop.d, [traj[i], traj[i + 1]], value=SOFT, alpha=150,
                   width=1.8, wob=0.6, seed=seed + 10 + i, passes=1)
    traj2 = catmull([(900, 250), (960, 320), (1000, 380)], 8)
    for i in range(len(traj2) - 1):
        if i % 2 == 0:
            stroke(handprop.d, [traj2[i], traj2[i + 1]], value=SOFT, alpha=130,
                   width=1.8, wob=0.6, seed=seed + 20 + i, passes=1)
    _paper_plane(prop, 700, 300, 1.0, seed + 30, tilt=-0.25)
    _paper_plane(prop, 900, 230, 0.85, seed + 31, tilt=-0.1)
    _paper_plane(prop, 1010, 385, 0.7, seed + 32, tilt=0.5)
    # 옆모습 인물: 방금 비행기를 던진 자세
    dl.head_profile(head, 420, 470, 55, seed + 40, facing=1)
    dl.neck_collar(head, 420, 525, seed + 41)
    dl.coat_long(torso, 350, 560, 490, 790, seed + 42)
    dl.legs_boots(legs, 420, 790, 905, seed + 43)
    dl.arm_tube(arm, [(486, 580), (560, 500), (610, 420)],
                [(504, 602), (576, 522), (626, 442)], seed + 44)
    handp = [(600, 404), (630, 398), (640, 424), (610, 430)]
    solid(arm, [handp])
    stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 45)
    dl.arm_down(arm, (362, 580), (342, 720), seed + 46)
    # 손에 남은 종이비행기 한 장 (접힌 종이, 왼손 위치에)
    sheet = [(296, 690), (356, 690), (356, 750), (296, 750)]
    solid(handprop, [sheet])
    stroke(handprop.d, sheet + [sheet[0]], value=MID, alpha=190, width=2.0,
           wob=0.8, seed=seed + 47)
    stroke(handprop.d, [(296, 720), (356, 720)], value=SOFT, alpha=130, width=1.5,
           wob=0.6, seed=seed + 48, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ----------------------------------------------------------------- 95 lantern
def _build_d_lantern(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    bub = (bubble_c[0], bubble_c[1], rx, ry)
    dl.sky_night(bg, seed + 1, bubble=bub, bottom=660)
    dl.stars(bg, seed + 2, bubble=bub, n=50, y_max=560)
    dl.moon(bg, 300, 130, 38, seed + 3)
    dl.horizon(bg, 660, seed + 4)
    # 강: 어두운 물면 + 파도 + 먼 기슭
    water = [(0, 660), (1920, 660), (1920, 960), (0, 960)]
    hatch(bg.d, [water], angle=3, spacing=26, value=(140, 140, 144), alpha=45,
          seed=seed + 5, dash=(16, 40, 12), width=1.4)
    dl.waves(bg, seed + 6, [(700, 5), (730, 5), (770, 4), (820, 4), (880, 3)], x0=60, x1=1860)
    bank = [(0, 660), (700, 660), (780, 720), (820, 960), (0, 960)]
    solid(bg, [bank])
    hatch(bg.d, [bank], angle=70, spacing=10, value=(125, 125, 129), alpha=95,
          seed=seed + 7, dash=(16, 34, 8), width=1.5)
    stroke(bg.d, catmull([(0, 660), (700, 660), (780, 720), (820, 960)], 8),
           value=INK, alpha=215, width=2.6, wob=1.4, seed=seed + 8)
    for (gx, gy) in ((120, 680), (300, 690), (420, 720), (650, 700)):
        dl.grass_tuft(bg, gx, gy, 0.9, seed + 9 + int(gx))
    # 물 위 등불 3개 + 반사
    _lantern(prop, 900, 760, 1.0, seed + 20)
    _lantern(prop, 1180, 830, 1.15, seed + 21)
    _lantern(prop, 1450, 770, 0.9, seed + 22)
    # 강가에 무릎 꿇고 등불을 띄우는 옆모습 인물
    dl.head_profile(head, 480, 520, 52, seed + 30, facing=1)
    dl.neck_collar(head, 480, 575, seed + 31)
    # 무릎 꿇은 몸통: 곧은 상체 + 무릎으로 접힌 하체
    coat = [(420, 610), (545, 610), (560, 740), (540, 856), (430, 856), (415, 740)]
    solid(torso, [coat])
    hatch(torso.d, [coat], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=seed + 32, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(coat, 8), value=INK, alpha=222, width=3.0, wob=1.6, seed=seed + 33)
    stroke(torso.d, [(482, 625), (482, 850)], value=(90, 90, 94), alpha=130, width=1.8,
           wob=0.8, seed=seed + 34, passes=1)
    for (fx0, fy0, fx1, fy1) in ((440, 700, 432, 840), (525, 700, 532, 840)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2), (fx1, fy1)], 6),
               value=(100, 100, 104), alpha=120, width=1.6, wob=0.8, seed=seed + 35 + fx0, passes=1)
    knee = ellipse_poly(545, 848, 52, 22, n=18)
    solid(legs, [knee])
    stroke(legs.d, knee + [knee[0]], value=INK, alpha=215, width=2.4, wob=1.0, seed=seed + 36)
    # 두 팔을 앞으로 뻗어 등불을 물에 띄움 (위·아래 팔을 벌려 겹치지 않게)
    dl.arm_tube(arm, [(540, 630), (620, 668), (690, 700)],
                [(556, 654), (632, 690), (700, 720)], seed + 37)
    dl.arm_tube(arm, [(520, 700), (590, 736), (650, 772)],
                [(534, 722), (600, 756), (658, 790)], seed + 38)
    for (hx, hy, sd) in ((688, 700, seed + 39), (648, 770, seed + 40)):
        handp = [(hx, hy), (hx + 26, hy - 4), (hx + 32, hy + 18), (hx + 4, hy + 22)]
        solid(arm, [handp])
        stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=1.0, seed=sd)
    # 손에 든 작은 등불 하나
    _lantern(handprop, 700, 700, 0.55, seed + 41)
    # 강가 나무
    dl.tree_big(prop, 180, 700, 240, seed + 42)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------ 96 shooting_star
def _build_d_shooting_star(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    bub = (bubble_c[0], bubble_c[1], rx, ry)
    dl.sky_night(bg, seed + 1, bubble=bub, bottom=700)
    dl.stars(bg, seed + 2, bubble=bub, n=55, y_max=600)
    dl.moon(bg, 150, 130, 36, seed + 3)
    # 별똥별 3개: 긴 꼬리
    _shooting_star(bg, 620, 140, 820, 260, seed + 10)
    _shooting_star(bg, 900, 100, 1060, 230, seed + 11)
    _shooting_star(bg, 760, 300, 940, 410, seed + 12)
    # 언덕: 완만한 능선 + 풀
    hill = [(0, 1080), (0, 900), (300, 820), (700, 780), (1100, 800), (1500, 860),
            (1920, 900), (1920, 1080)]
    solid(bg, [hill])
    hatch(bg.d, [hill], angle=70, spacing=12, value=(130, 130, 134), alpha=55,
          seed=seed + 13, dash=(16, 34, 8), width=1.5)
    stroke(bg.d, catmull(hill, 10), value=INK, alpha=220, width=3.0, wob=1.6, seed=seed + 14)
    for (gx, gy) in ((120, 880), (1200, 830), (1500, 870), (1750, 900)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 15 + int(gx))
    # 풀밭에 누워 하늘을 보는 사람: 머리 + 이불처럼 덮인 몸
    pillow = [(392, 800), (508, 800), (516, 830), (384, 830)]
    solid(prop, [pillow])
    stroke(prop.d, pillow + [pillow[0]], value=MID, alpha=200, width=2.2, wob=1.2, seed=seed + 19)
    dl.hair_back(head, 450, 760, 55, seed + 20)
    dl.neck_collar(head, 450, 815, seed + 21, collar=False)
    body = [(500, 795), (600, 770), (750, 776), (900, 800), (1000, 828),
            (1020, 872), (1010, 918), (520, 918), (480, 858)]
    solid(torso, [body])
    hatch(torso.d, [body], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=seed + 22, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(body, 8), value=INK, alpha=222, width=3.0, wob=1.6, seed=seed + 23)
    for (fx0, fy0, fx1, fy1) in ((600, 790, 620, 910), (760, 792, 750, 912), (900, 812, 910, 908)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2), (fx1, fy1)], 6),
               value=(100, 100, 104), alpha=120, width=1.6, wob=0.8, seed=seed + 24 + fx0, passes=1)
    # 가슴 위에 포갠 두 손
    for (hx, hy, sd) in ((700, 830, seed + 25), (740, 838, seed + 26)):
        handp = [(hx, hy), (hx + 28, hy - 4), (hx + 34, hy + 18), (hx + 4, hy + 22)]
        solid(arm, [handp])
        stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=1.0, seed=sd)
    # 발끝 신발 두 개 (몸통 끝 밖으로 삐져나오게)
    for (bx, by, sd) in ((1000, 888, seed + 27), (1040, 896, seed + 28)):
        boot = [(bx, by), (bx + 38, by), (bx + 44, by + 22), (bx - 4, by + 22)]
        solid(legs, [boot])
        stroke(legs.d, boot + [boot[0]], value=INK, alpha=215, width=2.4, wob=1.0, seed=sd)
        stroke(legs.d, [(bx, by + 16), (bx + 40, by + 16)], value=SOFT, alpha=150,
               width=1.6, wob=0.6, seed=sd + 1, passes=1)
    # 머리맡 풀꽃
    for (fx, fy, sd) in ((330, 800, seed + 29), (370, 820, seed + 30)):
        stroke(bg.d, [(fx, fy + 20), (fx, fy)], value=MID, alpha=170, width=1.6,
               wob=0.8, seed=sd, passes=1)
        dot = ellipse_poly(fx, fy - 6, 5, 5, n=10)
        stroke(bg.d, dot + [dot[0]], value=MID, alpha=180, width=1.6, wob=0.4, seed=sd + 1, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------------------- 97 clock
def _build_d_clock(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, seed + 1, bottom=660)
    dl.cloud_puff(bg, 300, 420, 110, 34, seed + 2)
    dl.cloud_puff(bg, 1750, 300, 100, 32, seed + 3)
    dl.ground_hatch(bg, 900, seed + 4)
    for (gx, gy) in ((150, 930), (900, 940), (1750, 945)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 5 + int(gx))
    # 시계탑: 기둥 + 지붕 + 큰 원형 시계 (지름 410, 기둥보다 작게)
    tower = [(1180, 380), (1720, 380), (1720, 920), (1180, 920)]
    solid(prop, [tower])
    hatch(prop.d, [tower], angle=-40, spacing=13, value=(140, 140, 144), alpha=50,
          seed=seed + 10, dash=(16, 34, 8), width=1.5)
    stroke(prop.d, tower + [tower[0]], value=INK, alpha=220, width=3.0, wob=1.2, seed=seed + 11)
    for by in (480, 700, 840):
        stroke(prop.d, [(1180, by), (1720, by)], value=SOFT, alpha=90, width=1.4,
               wob=0.8, seed=seed + 12 + by, passes=1)
    roof = [(1150, 380), (1750, 380), (1450, 300)]
    solid(prop, [roof])
    stroke(prop.d, roof + [roof[0]], value=INK, alpha=220, width=2.8, wob=1.0, seed=seed + 13)
    fin = ellipse_poly(1450, 292, 5, 5, n=10)
    stroke(prop.d, fin + [fin[0]], value=MID, alpha=200, width=2.0, wob=0.4, seed=seed + 14, passes=1)
    # 시계판
    face = ellipse_poly(1450, 600, 205, 205, n=48)
    solid(prop, [face])
    stroke(prop.d, face + [face[0]], value=INK, alpha=225, width=3.4, wob=1.2, seed=seed + 15)
    inner = ellipse_poly(1450, 600, 182, 182, n=48)
    stroke(prop.d, inner + [inner[0]], value=MID, alpha=180, width=2.0, wob=1.0, seed=seed + 16, passes=1)
    for k in range(12):
        a = k * math.pi / 6 - math.pi / 2
        x0 = 1450 + math.cos(a) * 163
        y0 = 600 + math.sin(a) * 163
        x1 = 1450 + math.cos(a) * 182
        y1 = 600 + math.sin(a) * 182
        stroke(prop.d, [(x0, y0), (x1, y1)], value=MID, alpha=200, width=2.6,
               wob=0.5, seed=seed + 17 + k, passes=1)
    for k in range(60):
        if k % 5 == 0:
            continue
        a = k * math.pi / 30 - math.pi / 2
        x0 = 1450 + math.cos(a) * 175
        y0 = 600 + math.sin(a) * 175
        x1 = 1450 + math.cos(a) * 182
        y1 = 600 + math.sin(a) * 182
        stroke(prop.d, [(x0, y0), (x1, y1)], value=SOFT, alpha=120, width=1.3,
               wob=0.5, seed=seed + 18 + k, passes=1)
    # 바늘: 10시 10분
    stroke(prop.d, [(1450, 600), (1345, 508)], value=INK, alpha=225, width=5.0,
           wob=0.8, seed=seed + 80, passes=1)
    stroke(prop.d, [(1450, 600), (1565, 500)], value=INK, alpha=225, width=4.0,
           wob=0.8, seed=seed + 81, passes=1)
    stroke(prop.d, [(1450, 600), (1450, 730)], value=SOFT, alpha=150, width=2.0,
           wob=0.8, seed=seed + 82, passes=1)
    hub = ellipse_poly(1450, 600, 12, 12, n=16)
    solid(prop, [hub])
    stroke(prop.d, hub + [hub[0]], value=INK, alpha=220, width=2.2, wob=0.6, seed=seed + 83)
    # 탑 아래 작은 문
    door = [(1410, 920), (1410, 830), (1422, 812), (1478, 812), (1490, 830), (1490, 920)]
    solid(prop, [door])
    stroke(prop.d, door + [door[0]], value=INK, alpha=215, width=2.4, wob=1.0, seed=seed + 84)
    stroke(prop.d, [(1450, 816), (1450, 920)], value=SOFT, alpha=140, width=1.4,
           wob=0.5, seed=seed + 85, passes=1)
    # 시계를 올려다보는 뒷모습 인물
    dl.hair_back(head, 500, 460, 55, seed + 30)
    dl.neck_collar(head, 500, 515, seed + 31)
    dl.coat_long(torso, 430, 550, 570, 790, seed + 32)
    dl.legs_boots(legs, 500, 790, 905, seed + 33)
    dl.scarf(arm, 500, 550, seed + 34, direction=1)
    dl.arm_point(arm, (566, 570), (660, 520), (740, 470), seed + 35)
    dl.arm_down(arm, (440, 570), (418, 720), seed + 36)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ---------------------------------------------------------------------- 98 door
def _build_d_door(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, seed + 1, bottom=660)
    dl.cloud_puff(bg, 350, 480, 110, 34, seed + 2)
    dl.ground_hatch(bg, 900, seed + 3)
    for (gx, gy) in ((150, 930), (600, 940), (1800, 945)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 4 + int(gx))
    # 집 벽 + 열린 문: 문틈 사이 햇살과 길
    wall = [(1150, 380), (1800, 380), (1800, 920), (1150, 920)]
    solid(prop, [wall])
    hatch(prop.d, [wall], angle=-40, spacing=13, value=(140, 140, 144), alpha=50,
          seed=seed + 10, dash=(16, 34, 8), width=1.5)
    stroke(prop.d, wall + [wall[0]], value=INK, alpha=220, width=3.0, wob=1.2, seed=seed + 11)
    for by in (480, 620, 780):
        stroke(prop.d, [(1150, by), (1800, by)], value=SOFT, alpha=90, width=1.4,
               wob=0.8, seed=seed + 12 + by, passes=1)
    roof = [(1120, 380), (1830, 380), (1475, 280)]
    solid(prop, [roof])
    stroke(prop.d, roof + [roof[0]], value=INK, alpha=220, width=2.8, wob=1.0, seed=seed + 13)
    # 열린 문짝 (왼쪽으로 젖혀짐) + 밝은 문 안
    opening = [(1330, 440), (1620, 440), (1620, 920), (1330, 920)]
    solid(prop, [opening])
    hatch(prop.d, [opening], angle=55, spacing=9, value=(150, 150, 154), alpha=45,
          seed=seed + 14, dash=(14, 30, 8), width=1.4)
    stroke(prop.d, opening + [opening[0]], value=INK, alpha=225, width=3.2, wob=1.2, seed=seed + 15)
    dl.sun(prop, 1475, 620, 52, seed + 16)
    # 문 안 길: 안쪽으로 좁아지는 길 + 나무 2그루
    path_in = [(1400, 920), (1550, 920), (1510, 760), (1440, 760)]
    solid(prop, [path_in])
    stroke(prop.d, path_in + [path_in[0]], value=MID, alpha=170, width=2.0, wob=1.0, seed=seed + 17)
    dl.tree_big(prop, 1420, 780, 130, seed + 18)
    dl.tree_big(prop, 1540, 780, 110, seed + 19)
    # 열린 문짝
    leaf = [(1330, 440), (1230, 470), (1230, 890), (1330, 920)]
    solid(prop, [leaf])
    hatch(prop.d, [leaf], angle=80, spacing=8, value=(120, 120, 124), alpha=80,
          seed=seed + 20, dash=(12, 26, 6), width=1.4)
    stroke(prop.d, leaf + [leaf[0]], value=INK, alpha=220, width=2.8, wob=1.2, seed=seed + 21)
    for py in (560, 680, 800):
        stroke(prop.d, [(1320, py), (1240, py + 6)], value=SOFT, alpha=130, width=1.5,
               wob=0.6, seed=seed + 22 + py, passes=1)
    knob = ellipse_poly(1312, 690, 5, 5, n=10)
    stroke(prop.d, knob + [knob[0]], value=MID, alpha=200, width=2.0, wob=0.4, seed=seed + 23, passes=1)
    # 문턱에서 쏟아지는 햇살: 문 밖 바닥으로 번지는 밝은 사다리꼴
    spill = [(1330, 920), (1620, 920), (1720, 1010), (1230, 1010)]
    hatch(front.d, [spill], angle=0, spacing=7, value=(110, 110, 114), alpha=55,
          seed=seed + 24, dash=(14, 30, 8), width=1.4)
    stroke(front.d, [(1330, 920), (1230, 1010)], value=SOFT, alpha=140, width=1.8,
           wob=1.0, seed=seed + 25, passes=1)
    stroke(front.d, [(1620, 920), (1720, 1010)], value=SOFT, alpha=140, width=1.8,
           wob=1.0, seed=seed + 26, passes=1)
    # 문 밖으로 이어지는 돌길
    stones = [(1000, 940), (1150, 920), (1300, 920), (1450, 920), (1600, 920),
              (1750, 940), (1750, 1000), (1000, 1000)]
    solid(bg, [stones])
    stroke(bg.d, stones + [stones[0]], value=MID, alpha=170, width=2.0, wob=1.2, seed=seed + 25)
    for (sx, sy) in ((1100, 960), (1300, 955), (1500, 960), (1680, 960)):
        st = ellipse_poly(sx, sy, 46, 12, n=16)
        stroke(bg.d, st + [st[0]], value=SOFT, alpha=130, width=1.5, wob=0.8, seed=seed + 26 + sx, passes=1)
    # 문을 향해 걷는 뒷모습 인물
    dl.hair_back(head, 950, 470, 55, seed + 30)
    dl.neck_collar(head, 950, 525, seed + 31)
    dl.coat_long(torso, 880, 560, 1020, 790, seed + 32)
    dl.legs_boots(legs, 950, 790, 905, seed + 33)
    dl.scarf(arm, 950, 560, seed + 34, direction=1)
    dl.arm_down(arm, (890, 580), (868, 720), seed + 35)
    dl.arm_down(arm, (1010, 580), (1032, 720), seed + 36)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------------- 99 crossroads
def _build_d_crossroads(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, seed + 1, bottom=660)
    dl.sun(bg, 1650, 140, 40, seed + 2)
    dl.cloud_puff(bg, 1250, 300, 110, 34, seed + 3)
    dl.cloud_puff(bg, 750, 560, 100, 32, seed + 4)
    dl.ground_hatch(bg, 900, seed + 5)
    dl.tree_big(prop, 250, 905, 300, seed + 6)
    dl.tree_big(prop, 1700, 905, 280, seed + 7)
    # 갈라진 길: 아래 가운데에서 양쪽으로 벌어지는 두 갈래
    path_l = [(940, 1080), (1080, 1080), (1020, 900), (700, 820), (560, 860), (620, 1080)]
    solid(bg, [path_l])
    stroke(bg.d, catmull(path_l, 8), value=MID, alpha=180, width=2.2, wob=1.2, seed=seed + 10)
    path_r = [(1080, 1080), (1220, 1080), (1380, 900), (1560, 830), (1620, 880), (1300, 1080)]
    solid(bg, [path_r])
    stroke(bg.d, catmull(path_r, 8), value=MID, alpha=180, width=2.2, wob=1.2, seed=seed + 11)
    for (sx, sy) in ((700, 980), (850, 900), (1350, 950), (1500, 880)):
        st = ellipse_poly(sx, sy, 34, 10, n=14)
        stroke(bg.d, st + [st[0]], value=SOFT, alpha=130, width=1.5, wob=0.8, seed=seed + 12 + sx, passes=1)
    # 이정표: 기둥 + 왼쪽/오른쪽 화살판
    stroke(prop.d, [(1300, 900), (1300, 560)], value=INK, alpha=220, width=4.0,
           wob=1.0, seed=seed + 20, passes=1)
    cap = ellipse_poly(1300, 552, 8, 8, n=12)
    solid(prop, [cap])
    stroke(prop.d, cap + [cap[0]], value=INK, alpha=215, width=2.0, wob=0.5, seed=seed + 21)
    sign_l = [(1300, 600), (1140, 600), (1100, 628), (1140, 656), (1300, 656)]
    solid(prop, [sign_l])
    stroke(prop.d, sign_l + [sign_l[0]], value=INK, alpha=220, width=2.6, wob=1.0, seed=seed + 22)
    hatch(prop.d, [sign_l], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=seed + 23, dash=(16, 36, 10), width=1.3)
    sign_r = [(1300, 680), (1460, 680), (1500, 708), (1460, 736), (1300, 736)]
    solid(prop, [sign_r])
    stroke(prop.d, sign_r + [sign_r[0]], value=INK, alpha=220, width=2.6, wob=1.0, seed=seed + 24)
    hatch(prop.d, [sign_r], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=seed + 25, dash=(16, 36, 10), width=1.3)
    # 이정표 아래 작은 풀과 돌
    dl.grass_tuft(prop, 1260, 905, 1.0, seed + 26)
    dl.grass_tuft(prop, 1350, 905, 0.9, seed + 27)
    # 갈림길에 선 뒷모습 인물: 한 팔로 왼쪽 길을 가리킴
    dl.hair_back(head, 1000, 470, 55, seed + 30)
    dl.neck_collar(head, 1000, 525, seed + 31)
    dl.coat_long(torso, 930, 560, 1070, 790, seed + 32)
    dl.legs_boots(legs, 1000, 790, 905, seed + 33)
    # 목도리 없음: 왼팔 가리키기와 이정표와 겹치기 때문이다. 칼라만으로 마무리.
    dl.arm_point(arm, (936, 580), (850, 540), (770, 500), seed + 35)
    dl.arm_down(arm, (1064, 580), (1086, 720), seed + 36)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------------- 100 homecoming
def _build_d_homecoming(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    dl.sky_day(bg, seed + 1, bottom=560)
    dl.sun(bg, 1700, 180, 36, seed + 2)
    dl.cloud_puff(bg, 1250, 280, 110, 34, seed + 3)
    dl.cloud_puff(bg, 1050, 480, 90, 30, seed + 4)
    # 골목: 양쪽 담벼락 + 골목 바닥
    wall_l = [(0, 380), (330, 380), (330, 920), (0, 920)]
    solid(bg, [wall_l])
    hatch(bg.d, [wall_l], angle=-40, spacing=13, value=(140, 140, 144), alpha=50,
          seed=seed + 10, dash=(16, 34, 8), width=1.5)
    stroke(bg.d, wall_l + [wall_l[0]], value=INK, alpha=220, width=3.0, wob=1.2, seed=seed + 11)
    for by in (500, 640, 780):
        stroke(bg.d, [(0, by), (330, by)], value=SOFT, alpha=90, width=1.4,
               wob=0.8, seed=seed + 12 + by, passes=1)
    wall_r = [(1620, 380), (1920, 380), (1920, 920), (1620, 920)]
    solid(bg, [wall_r])
    hatch(bg.d, [wall_r], angle=-40, spacing=13, value=(140, 140, 144), alpha=50,
          seed=seed + 13, dash=(16, 34, 8), width=1.5)
    stroke(bg.d, wall_r + [wall_r[0]], value=INK, alpha=220, width=3.0, wob=1.2, seed=seed + 14)
    for by in (500, 640, 780):
        stroke(bg.d, [(1620, by), (1920, by)], value=SOFT, alpha=90, width=1.4,
               wob=0.8, seed=seed + 15 + by, passes=1)
    dl.ground_hatch(bg, 920, seed + 16)
    # 골목 끝 집 앞면 + 문 + 처마 + 등불
    house = [(1180, 460), (1620, 460), (1620, 920), (1180, 920)]
    solid(prop, [house])
    hatch(prop.d, [house], angle=-40, spacing=13, value=(140, 140, 144), alpha=50,
          seed=seed + 20, dash=(16, 34, 8), width=1.5)
    stroke(prop.d, house + [house[0]], value=INK, alpha=220, width=3.0, wob=1.2, seed=seed + 21)
    roof_h = [(1150, 460), (1650, 460), (1400, 360)]
    solid(prop, [roof_h])
    stroke(prop.d, roof_h + [roof_h[0]], value=INK, alpha=220, width=2.8, wob=1.0, seed=seed + 22)
    door = [(1350, 920), (1350, 640), (1362, 622), (1438, 622), (1450, 640), (1450, 920)]
    solid(prop, [door])
    hatch(prop.d, [door], angle=80, spacing=6, value=(120, 120, 124), alpha=90,
          seed=seed + 23, dash=(10, 22, 6), width=1.4)
    stroke(prop.d, door + [door[0]], value=INK, alpha=215, width=2.6, wob=1.0, seed=seed + 24)
    stroke(prop.d, [(1400, 626), (1400, 920)], value=SOFT, alpha=140, width=1.4,
           wob=0.5, seed=seed + 25, passes=1)
    knob = ellipse_poly(1432, 780, 4, 4, n=10)
    stroke(prop.d, knob + [knob[0]], value=MID, alpha=200, width=1.8, wob=0.4, seed=seed + 26, passes=1)
    # 문 위 작은 창 + 등
    win = [(1330, 500), (1380, 500), (1380, 560), (1330, 560)]
    solid(prop, [win])
    stroke(prop.d, win + [win[0]], value=MID, alpha=200, width=2.2, wob=0.8, seed=seed + 27)
    stroke(prop.d, [(1355, 500), (1355, 560)], value=SOFT, alpha=140, width=1.4,
           wob=0.5, seed=seed + 28, passes=1)
    lamp = [(1470, 560), (1520, 560), (1512, 600), (1478, 600)]
    solid(prop, [lamp])
    stroke(prop.d, lamp + [lamp[0]], value=MID, alpha=200, width=2.2, wob=1.0, seed=seed + 29)
    for halo_r, al in ((26, 70), (40, 45)):
        halo = ellipse_poly(1495, 606, halo_r, halo_r, n=24)
        stroke(prop.d, halo + [halo[0]], value=SOFT, alpha=al, width=1.5,
               wob=1.0, seed=seed + 30 + halo_r, passes=1)
    # 문 앞 앉은 고양이 + 화분
    _sitting_cat(prop, 1260, 918, 1.0, seed + 31)
    pot = [(1560, 860), (1600, 860), (1592, 918), (1568, 918)]
    solid(prop, [pot])
    stroke(prop.d, pot + [pot[0]], value=INK, alpha=215, width=2.4, wob=1.0, seed=seed + 32)
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.28
        stroke(prop.d, [(1580, 862), (1580 + 44 * math.cos(a), 862 + 44 * math.sin(a))],
               value=MID, alpha=170, width=1.6, wob=1.0, seed=seed + 33 + k, passes=1)
    # 골목으로 들어서는 뒷모습 인물 (걷는 자세: 한 다리 앞)
    dl.hair_back(head, 1050, 470, 55, seed + 40)
    dl.neck_collar(head, 1050, 525, seed + 41)
    dl.coat_long(torso, 980, 560, 1120, 790, seed + 42)
    # 걷는 다리: 왼다리 뒤로, 오른다리 앞으로 벌려 걷는 자세
    for leg in ([(1000, 790), (1052, 790), (1030, 872), (980, 872)],
                [(1062, 790), (1114, 790), (1142, 872), (1094, 872)]):
        solid(legs, [leg])
        stroke(legs.d, leg + [leg[0]], value=INK, alpha=215, width=2.6, wob=1.2,
               seed=seed + 43 + int(leg[0][0]))
    for boot in ([(974, 872), (1036, 872), (1042, 900), (968, 900)],
                 [(1088, 872), (1148, 872), (1160, 900), (1096, 900)]):
        solid(legs, [boot])
        stroke(legs.d, boot + [boot[0]], value=INK, alpha=220, width=2.6, wob=1.0,
               seed=seed + 44 + int(boot[0][0]))
    sh = ellipse_poly(1058, 908, 120, 12, n=20)
    hatch(legs.d, [sh], angle=-40, spacing=6, value=(110, 110, 114), alpha=70,
          seed=seed + 45, dash=(10, 22, 6), width=1.4)
    dl.scarf(arm, 1050, 560, seed + 46, direction=1)
    dl.arm_down(arm, (990, 580), (968, 720), seed + 47)
    dl.arm_down(arm, (1110, 580), (1132, 720), seed + 48)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS = {
    "d_dream": _build_d_dream,
    "d_balloon": _build_d_balloon,
    "d_kite": _build_d_kite,
    "d_paper_plane": _build_d_paper_plane,
    "d_lantern": _build_d_lantern,
    "d_shooting_star": _build_d_shooting_star,
    "d_clock": _build_d_clock,
    "d_door": _build_d_door,
    "d_crossroads": _build_d_crossroads,
    "d_homecoming": _build_d_homecoming,
}

BUBBLE = {
    "dream": {"bubble": (1420.0, 270.0), "rx": 430.0, "ry": 200.0, "head": (430.0, 700.0)},
    "balloon": {"bubble": (480.0, 280.0), "rx": 430.0, "ry": 210.0, "head": (1450.0, 450.0)},
    "kite": {"bubble": (1450.0, 280.0), "rx": 440.0, "ry": 210.0, "head": (450.0, 460.0)},
    "paper_plane": {"bubble": (1450.0, 260.0), "rx": 430.0, "ry": 200.0, "head": (420.0, 470.0)},
    "lantern": {"bubble": (1450.0, 270.0), "rx": 430.0, "ry": 200.0, "head": (480.0, 520.0)},
    "shooting_star": {"bubble": (1400.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (450.0, 760.0)},
    "clock": {"bubble": (1050.0, 180.0), "rx": 380.0, "ry": 130.0, "head": (500.0, 460.0)},
    "door": {"bubble": (430.0, 230.0), "rx": 380.0, "ry": 170.0, "head": (950.0, 470.0)},
    "crossroads": {"bubble": (480.0, 250.0), "rx": 420.0, "ry": 200.0, "head": (1000.0, 470.0)},
    "homecoming": {"bubble": (480.0, 240.0), "rx": 420.0, "ry": 190.0, "head": (1050.0, 470.0)},
}
