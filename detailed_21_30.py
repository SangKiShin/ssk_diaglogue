#!/usr/bin/env python3
"""21~30번 세밀화 (자연·산·들) — 목탄화 스타일, 처음부터 다시 그리기.

원본 템플릿(pose_lib.draw_head/draw_torso/...)은 쓰지 않고,
detail_lib 헬퍼 + engine 원시 함수로 각 씬을 개별 구성한다.
"""
import math
import random

import pose_lib as pl
import detail_lib as dl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid


def _trails_ok():
    return None


# ------------------------------------------------------------------ 공용 ----
def _stand_back(head, torso, legs, arm, cx, hy, foot_y, seed, coat_bot=None):
    """뒷모습 서기: 머리·목·긴 코트·다리·부츠. 곧은 상체."""
    dl.hair_back(head, cx, hy, 52, seed)
    dl.neck_collar(torso, cx, hy + 52, seed + 1)
    bot = coat_bot if coat_bot is not None else hy + 300
    dl.coat_long(torso, cx - 72, hy + 88, cx + 72, bot, seed + 2)
    dl.legs_boots(legs, cx, bot, foot_y, seed + 3)
    return bot


def _sit_back(head, torso, legs, arm, cx, hy, knee_y, foot_y, seed):
    """뒷모습 앉기: 머리·목·코트(무릎까지)·아래로 내린 정강이·부츠."""
    dl.hair_back(head, cx, hy, 52, seed)
    dl.neck_collar(torso, cx, hy + 52, seed + 1)
    dl.coat_long(torso, cx - 70, hy + 88, cx + 70, knee_y, seed + 2, belt=True)
    d = legs.d
    for leg in ([(cx - 58, knee_y - 6), (cx - 4, knee_y - 6), (cx - 8, foot_y - 30), (cx - 54, foot_y - 30)],
                [(cx + 12, knee_y - 6), (cx + 66, knee_y - 6), (cx + 62, foot_y - 30), (cx + 16, foot_y - 30)]):
        solid(legs, [leg])
        stroke(d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=seed + 10 + int(leg[0][0]))
    for boot in ([(cx - 66, foot_y - 30), (cx + 2, foot_y - 30), (cx + 8, foot_y), (cx - 72, foot_y)],
                 [(cx + 14, foot_y - 30), (cx + 82, foot_y - 30), (cx + 88, foot_y), (cx + 8, foot_y)]):
        solid(legs, [boot])
        stroke(d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=seed + 20 + int(boot[0][0]))


def _ridge(ly, pts, seed, dark=False):
    """능선 한 겹: 실루엣 + 해칭 + 윤곽선."""
    d = ly.d
    poly = list(pts) + [(1920, 1080), (0, 1080)]
    solid(ly, [poly])
    hatch(d, [poly], angle=65, spacing=13, value=(120, 120, 124),
          alpha=75 if dark else 55, seed=seed, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(list(pts), 8), value=(52, 52, 56), alpha=205, width=2.6,
           wob=1.4, seed=seed + 1)


def _tree_slim(ly, x, y_base, h, seed):
    """가는 나무: 위로 좁아지며 갈라지는 줄기 + 겹친 수관 3개.
    detail_lib.tree_big의 줄기가 기둥처럼 넓어 보여 이 블록에서는 자체형을 쓴다."""
    d = ly.d
    top = y_base - h * 0.55
    trunk = [(x - 26, y_base), (x - 12, top + 60), (x - 4, top), (x + 6, top),
             (x + 14, top + 60), (x + 28, y_base)]
    solid(ly, [trunk])
    stroke(d, trunk + [trunk[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.4, seed=seed)
    hatch(d, [trunk], angle=80, spacing=8, value=(110, 110, 114), alpha=80,
          seed=seed + 1, dash=(10, 24, 6), width=1.4)
    # 가지 2개
    stroke(d, [(x - 4, top + 40), (x - 70, top - 30)], value=(50, 50, 54),
           alpha=200, width=2.4, wob=1.2, seed=seed + 2, passes=1)
    stroke(d, [(x + 4, top + 40), (x + 70, top - 30)], value=(50, 50, 54),
           alpha=200, width=2.4, wob=1.2, seed=seed + 3, passes=1)
    # 수관: detail_lib.tree_big과 같은 처리 — 겹친 blob이 구름처럼 보여서
    # 잔물결을 줄이고 잎 군집 아크 + 밑변 스캘럽을 넣는다.
    for (ccx, ccy, crx, cry, sd, ang) in ((x, top - h * 0.18, h * 0.22, h * 0.16, seed + 10, -40),
                                          (x - h * 0.16, top - h * 0.06, h * 0.18, h * 0.13, seed + 11, -25),
                                          (x + h * 0.16, top - h * 0.06, h * 0.18, h * 0.13, seed + 12, -55)):
        q = blob(ccx, ccy, crx, cry, bumps=10, seed=sd, amp=0.07)
        solid(ly, [q])
        hatch(d, [q], angle=ang, spacing=10, value=(120, 120, 124), alpha=60,
              seed=sd + 1, dash=(14, 30, 8), width=1.4)
        stroke(d, q + [q[0]], value=(60, 60, 64), alpha=195, width=2.4,
               wob=1.4, seed=sd + 2)
        rnd = random.Random(sd + 3)
        for k in range(5):
            ax = ccx + rnd.uniform(-crx * 0.6, crx * 0.6)
            ay = ccy + rnd.uniform(-cry * 0.5, cry * 0.5)
            arc = catmull([(ax - 14, ay + 6), (ax, ay - 6), (ax + 14, ay + 6)], 5)
            stroke(d, arc, value=(90, 90, 94), alpha=130, width=1.6, wob=0.7,
                   seed=sd + 10 + k, passes=1)
        for k in range(3):
            sx = ccx - crx * 0.5 + k * crx * 0.5
            sy = ccy + cry * 0.82
            sc = catmull([(sx - 16, sy), (sx, sy + 10), (sx + 16, sy)], 5)
            stroke(d, sc, value=(80, 80, 84), alpha=140, width=1.7, wob=0.7,
                   seed=sd + 20 + k, passes=1)


def _ridge_sharp(ly, pts, seed, dark=False):
    """뾰족한 능선: 직선으로 그어 산봉우리가 읽히게 한다."""
    d = ly.d
    poly = list(pts) + [(1920, 1080), (0, 1080)]
    solid(ly, [poly])
    hatch(d, [poly], angle=65, spacing=13, value=(120, 120, 124),
          alpha=75 if dark else 55, seed=seed, dash=(16, 34, 8), width=1.5)
    stroke(d, list(pts), value=(52, 52, 56), alpha=210, width=2.8,
           wob=1.2, seed=seed + 1, passes=1)


def _rock_seat(ly, x0, y_top, x1, y_bot, seed):
    """앉을 바위: 윗면 평평한 덩어리 + 금 + 음영."""
    d = ly.d
    poly = [(x0, y_bot), (x0 + 8, y_top + 40), (x0 + 60, y_top), (x1 - 60, y_top),
            (x1 - 8, y_top + 40), (x1, y_bot)]
    solid(ly, [poly])
    hatch(d, [poly], angle=70, spacing=11, value=(125, 125, 129), alpha=65,
          seed=seed, dash=(14, 30, 8), width=1.5)
    stroke(d, catmull(poly, 8), value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.4, seed=seed + 1)
    stroke(d, [(x0 + 60, y_top), (x1 - 60, y_top)], value=(60, 60, 64), alpha=190,
           width=2.4, wob=1.0, seed=seed + 2, passes=1)
    for (px, py) in ((x0 + 90, y_top + 60), (x1 - 120, y_top + 80)):
        stroke(d, [(px, py), (px + 20, py + 70)], value=(85, 85, 89), alpha=150,
               width=1.8, wob=0.8, seed=seed + 3 + int(px), passes=1)


# ------------------------------------------------------------------ 21 산정 ----
def _build_d_mountain(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(int(seed))
    d = bg.d
    dl.sky_day(bg, 210, bottom=700)
    dl.sun(bg, 1680, 150, 46, 211)
    for (gx, gy, gs) in ((1080, 170, 13), (1200, 130, 10), (1560, 260, 11)):
        dl.gull(bg, gx, gy, gs, 212 + gx)
    dl.cloud_puff(bg, 1150, 180, 130, 32, 213)
    # 먼 능선 3겹 (뾰족한 봉우리, 왼쪽→오른쪽, 점점 짙게)
    _ridge_sharp(bg, [(0, 640), (180, 520), (320, 600), (520, 500), (700, 600), (900, 520), (1080, 610), (1300, 530), (1520, 610), (1700, 540), (1920, 630)], 220)
    _ridge_sharp(bg, [(0, 720), (200, 620), (420, 700), (640, 610), (880, 700), (1120, 620), (1360, 700), (1600, 630), (1920, 720)], 224, dark=True)
    # 앞 능선 + 정상 바위 (인물이 앉을 자리, 오른쪽)
    _ridge(bg, [(0, 830), (300, 770), (620, 820), (950, 770), (1250, 830), (1600, 790), (1920, 840)], 228, dark=True)
    dl.ground_hatch(bg, 880, 230)
    # 정상 바위 + 앉은 뒷모습 인물 (능선을 바라봄)
    _rock_seat(prop, 1150, 780, 1590, 960, 240)
    _sit_back(head, torso, legs, arm, 1370, 585, 800, 900, 250)
    # 오른팔: 능선을 가리킴
    dl.arm_point(arm, (1438, 690), (1520, 640), (1600, 600), 260)
    dl.arm_down(arm, (1302, 690), (1288, 800), 265)
    # 바위 틈 풀 + 작은 돌
    for (gx, gy) in ((1220, 800), (1520, 800), (1100, 940)):
        dl.grass_tuft(bg, gx, gy, 0.9, 270 + gx)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 22 숲 ----
def _build_d_forest(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(int(seed))
    d = bg.d
    dl.sky_day(bg, 310, bottom=640)
    # 나무 4그루: 왼쪽 2, 가운데 뒤 1, 오른쪽 1 (말풍선 중심부는 비움)
    _tree_slim(bg, 200, 940, 560, 320)
    _tree_slim(bg, 480, 950, 640, 330)
    _tree_slim(prop, 1060, 930, 500, 340)
    _tree_slim(prop, 1760, 950, 560, 350)
    # 숲 바닥: 낙엽·풀·버섯
    dl.ground_hatch(bg, 880, 360)
    for (gx, gy) in ((180, 950), (420, 980), (900, 960), (1300, 990), (1650, 960)):
        dl.grass_tuft(bg, gx, gy, 1.0, 365 + gx)
    # 버섯 2개 (왼쪽 나무 밑)
    for (mx, my, ms) in ((330, 905, 1.0), (370, 915, 0.7)):
        cap = [(mx - 26 * ms, my), (mx - 20 * ms, my - 22 * ms), (mx, my - 30 * ms),
               (mx + 20 * ms, my - 22 * ms), (mx + 26 * ms, my)]
        solid(prop, [cap])
        stroke(prop.d, cap + [cap[0]], value=(50, 50, 54), alpha=205, width=2.2,
               wob=1.0, seed=370 + int(mx))
        stroke(prop.d, [(mx - 8 * ms, my), (mx - 8 * ms, my + 26 * ms)], value=(60, 60, 64),
               alpha=190, width=2.0, wob=0.8, seed=371 + int(mx), passes=1)
        stroke(prop.d, [(mx + 8 * ms, my), (mx + 8 * ms, my + 26 * ms)], value=(60, 60, 64),
               alpha=190, width=2.0, wob=0.8, seed=372 + int(mx), passes=1)
    # 서서 올려다보는 뒷모습 인물 (가운데, 고개 든 자세)
    _stand_back(head, torso, legs, arm, 760, 430, 940, 380, coat_bot=730)
    dl.arm_down(arm, (692, 525), (680, 640), 390)
    # 오른팔: 팔꿈치를 굽혀 손을 이마 옆에 (햇빛을 가리며 위를 봄)
    dl.arm_tube(arm, [(828, 520), (856, 480), (848, 452)], [(848, 540), (872, 498), (866, 470)], 395)
    handp = [(842, 440), (868, 434), (874, 452), (850, 458)]
    solid(arm, [handp])
    stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=396)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 23 초원 ----
def _build_d_meadow(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(int(seed))
    d = bg.d
    dl.sky_day(bg, 410, bottom=620)
    for (cx0, cy0, crx, cry) in ((280, 170, 150, 36), (700, 120, 120, 30), (820, 300, 130, 30)):
        dl.cloud_puff(bg, cx0, cy0, crx, cry, 411 + int(cx0))
    dl.sun(bg, 1680, 520, 44, 412)
    for (gx, gy, gs) in ((520, 260, 12), (640, 220, 10), (1500, 300, 11)):
        dl.gull(bg, gx, gy, gs, 413 + gx)
    # 먼 언덕선 + 초원 바닥
    _ridge(bg, [(0, 640), (400, 590), (900, 630), (1400, 585), (1920, 640)], 420)
    dl.ground_hatch(bg, 640, 422)
    # 꽃·풀밭 (인물 주변에 빽빽하게)
    rnd = random.Random(423)
    for i in range(46):
        fx = rnd.uniform(80, 1840)
        fy = rnd.uniform(700, 1020)
        if 480 < fx < 1250 and 700 < fy < 900:
            continue
        dl.grass_tuft(bg, int(fx), int(fy), 0.9, 424 + i)
    for (fx, fy) in ((220, 780), (420, 900), (1500, 760), (1700, 900), (1350, 980), (300, 1000)):
        for (dx0, dy0) in ((-14, -8), (14, -8), (0, -18)):
            pet = ellipse_poly(fx + dx0, fy + dy0, 7, 10, n=10)
            stroke(d, pet + [pet[0]], value=(90, 90, 94), alpha=160, width=1.6,
                   wob=0.6, seed=430 + int(fx) + int(dx0), passes=1)
        stroke(d, [(fx, fy), (fx, fy + 26)], value=(80, 80, 84), alpha=160, width=1.6,
               wob=0.8, seed=431 + int(fx), passes=1)
    # 풀밭에 누워 하늘 보는 사람 (옆모습, 머리 왼쪽·다리 오른쪽)
    # 머리: 옆모습 (오른쪽을 봄 → 하늘을 올려다보는 얼굴)
    dl.head_profile(head, 620, 770, 52, 440, facing=1)
    # 몸통: 어깨→엉덩이까지 가로로 긴 상의
    body = [(660, 800), (980, 795), (1010, 860), (680, 870)]
    solid(torso, [body])
    hatch(torso.d, [body], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=441, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(body, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=442)
    for (fx0, fy0, fx1, fy1) in ((720, 810, 740, 862), (850, 806, 862, 864), (940, 808, 930, 862)):
        stroke(torso.d, [(fx0, fy0), (fx1, fy1)], value=(100, 100, 104), alpha=120,
               width=1.6, wob=0.8, seed=443 + int(fx0), passes=1)
    # 다리: 쭉 뻗어 오른쪽으로, 발목에서 살짝 겹침
    for leg in ([(1000, 800), (1330, 810), (1330, 848), (1000, 852)],
                [(1000, 852), (1300, 858), (1300, 890), (1000, 890)]):
        solid(legs, [leg])
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=444 + int(leg[0][1]))
    for (bx0, by0) in ((1330, 806), (1300, 856)):
        boot = [(bx0, by0), (bx0 + 44, by0 - 4), (bx0 + 48, by0 + 30), (bx0, by0 + 34)]
        solid(legs, [boot])
        stroke(legs.d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=445 + int(bx0))
    # 팔: 한 팔은 가슴에 얹고, 한 팔은 배 위에
    dl.arm_tube(arm, [(680, 810), (760, 822), (830, 820)], [(686, 830), (764, 840), (832, 838)], 446)
    dl.arm_tube(arm, [(700, 830), (800, 850), (880, 845)], [(706, 852), (806, 868), (884, 864)], 447)
    handp = [(880, 838), (906, 834), (912, 854), (888, 860)]
    solid(arm, [handp])
    stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=448)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 24 개울 ----
def _build_d_stream(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(int(seed))
    d = bg.d
    dl.sky_day(bg, 510, bottom=560)
    for (cx0, cy0, crx, cry) in ((300, 150, 130, 32), (800, 110, 110, 28)):
        dl.cloud_puff(bg, cx0, cy0, crx, cry, 511 + int(cx0))
    # 먼 언덕 + 개울 둑 (왼쪽 풀둑, 오른쪽 물)
    _ridge(bg, [(0, 560), (500, 510), (1000, 550), (1500, 505), (1920, 560)], 520)
    # 개울 물결: 왼쪽 위에서 오른쪽 아래로 흐르는 물길
    water = [(700, 560), (1920, 560), (1920, 1080), (560, 1080), (480, 900), (560, 720)]
    solid(bg, [water])
    hatch(d, [water], angle=8, spacing=16, value=(140, 140, 144), alpha=50,
          seed=521, dash=(20, 44, 10), width=1.4)
    hatch(d, [water], angle=0, spacing=11, value=(120, 120, 124), alpha=75,
          seed=5210, dash=(22, 46, 10), width=1.5)
    stroke(d, catmull([(700, 560), (560, 720), (480, 900), (560, 1080)], 8),
           value=(70, 70, 74), alpha=190, width=2.4, wob=1.2, seed=522)
    dl.waves(bg, 523, [(660, 4), (760, 4), (880, 3), (980, 3)], x0=700, x1=1880)
    # 물속 돌 + 발 담근 자리 파문
    for (sx, sy, sr) in ((1150, 820, 34), (1420, 700, 26), (1600, 950, 40), (900, 980, 30)):
        stone = ellipse_poly(sx, sy, sr, int(sr * 0.6), n=16)
        solid(prop, [stone])
        stroke(prop.d, stone + [stone[0]], value=(60, 60, 64), alpha=195, width=2.2,
               wob=1.2, seed=524 + int(sx))
    for (px0, py0, pr) in ((700, 905, 70), (700, 905, 100), (700, 905, 130)):
        rip = ellipse_poly(px0, py0, pr, int(pr * 0.35), n=24)
        stroke(d, rip + [rip[0]], value=(100, 100, 104), alpha=130, width=1.8,
               wob=1.0, seed=525 + pr, passes=1)
    # 왼쪽 풀둑
    dl.ground_hatch(bg, 560, 526)
    for (gx, gy) in ((120, 700), (300, 800), (420, 950), (180, 980), (520, 650)):
        dl.grass_tuft(bg, gx, gy, 1.1, 527 + gx)
    # 개울가 바위에 앉은 옆모습 인물 (왼쪽, 발을 물에 담금)
    # 둥글둥글한 바위 (모서리가 둥근 덩어리)
    rock = [(430, 920), (440, 760), (500, 700), (620, 685), (740, 700), (800, 760),
            (810, 920)]
    solid(prop, [rock])
    hatch(prop.d, [rock], angle=70, spacing=11, value=(125, 125, 129), alpha=65,
          seed=530, dash=(14, 30, 8), width=1.5)
    stroke(prop.d, catmull(rock, 8), value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.4, seed=531)
    stroke(prop.d, [(500, 700), (740, 700)], value=(60, 60, 64), alpha=190,
           width=2.4, wob=1.0, seed=532, passes=1)
    stroke(prop.d, [(560, 760), (580, 850)], value=(85, 85, 89), alpha=150,
           width=1.8, wob=0.8, seed=533, passes=1)
    dl.head_profile(head, 640, 470, 52, 540, facing=1)
    dl.neck_collar(torso, 640, 522, 541, collar=True)
    # 상의: 어깨→무릎, 곧은 등
    coat = [(580, 560), (700, 560), (716, 660), (700, 720), (600, 720), (576, 640)]
    solid(torso, [coat])
    hatch(torso.d, [coat], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=542, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(coat, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=543)
    stroke(torso.d, [(640, 570), (640, 710)], value=(90, 90, 94), alpha=130, width=1.8,
           wob=0.8, seed=544, passes=1)
    # 다리: 무릎에서 꺾여 정강이가 물속으로
    for leg in ([(600, 710), (660, 710), (700, 890), (660, 900), (630, 890)],
                [(660, 710), (712, 710), (750, 890), (712, 900), (686, 890)]):
        solid(legs, [leg])
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=545 + int(leg[0][0]))
    # 맨발 2개 (물속, 파문 위)
    for (fx0, fy0) in ((655, 895), (710, 895)):
        foot = [(fx0, fy0), (fx0 + 34, fy0), (fx0 + 38, fy0 + 22), (fx0, fy0 + 22)]
        solid(legs, [foot])
        stroke(legs.d, foot + [foot[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=1.0, seed=546 + int(fx0))
    # 팔: 한 손은 바위를 짚고, 한 손은 무릎 위
    dl.arm_down(arm, (584, 575), (560, 660), 547)
    dl.arm_tube(arm, [(690, 575), (720, 640), (710, 690)], [(710, 590), (738, 648), (730, 692)], 548)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 25 폭포 ----
def _build_d_waterfall(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(int(seed))
    d = bg.d
    dl.sky_day(bg, 610, bottom=420)
    dl.cloud_puff(bg, 300, 150, 130, 32, 611)
    # 절벽 (오른쪽): 층층이 갈라진 바위벽
    cliff = [(1420, 120), (1920, 120), (1920, 900), (1560, 900), (1500, 600), (1460, 360)]
    solid(bg, [cliff])
    hatch(d, [cliff], angle=70, spacing=12, value=(120, 120, 124), alpha=70,
          seed=612, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(cliff, 8), value=(46, 46, 50), alpha=215, width=3.0,
           wob=1.4, seed=613)
    for yy in (260, 420, 580, 740):
        stroke(d, [(1480, yy), (1900, yy - 20)], value=(90, 90, 94), alpha=140,
               width=1.8, wob=1.0, seed=614 + yy, passes=1)
    for (px, py) in ((1620, 300), (1780, 480), (1660, 660)):
        stroke(d, [(px, py), (px + 24, py + 70)], value=(85, 85, 89), alpha=150,
               width=1.8, wob=0.8, seed=615 + int(px), passes=1)
    # 폭포: 절벽 사이로 떨어지는 물줄기 3가닥 (가닥 사이 바위 틈을 둠) + 물안개
    for (wx0, wx1, wd) in ((1540, 1580, 2.6), (1640, 1680, 3.0), (1740, 1780, 2.4)):
        fall = [(wx0, 130), (wx1, 130), (wx1 + 10, 860), (wx0 - 10, 860)]
        hatch(prop.d, [fall], angle=88, spacing=7, value=(110, 110, 114), alpha=110,
              seed=616 + wx0, dash=(12, 26, 6), width=1.6)
        stroke(prop.d, [(wx0, 130), (wx0 - 10, 860)], value=(70, 70, 74), alpha=180,
               width=wd, wob=1.2, seed=617 + wx0)
        stroke(prop.d, [(wx1, 130), (wx1 + 10, 860)], value=(70, 70, 74), alpha=180,
               width=wd, wob=1.2, seed=618 + wx0)
    # 폭포 아래 물보라 + 소 (연못)
    for (fx, fy) in ((1600, 880), (1700, 900), (1800, 880)):
        dl.foam(prop, fx, fy, 619 + fx)
    pond = [(1300, 900), (1920, 900), (1920, 1080), (1200, 1080)]
    solid(bg, [pond])
    hatch(d, [pond], angle=6, spacing=15, value=(140, 140, 144), alpha=50,
          seed=620, dash=(20, 44, 10), width=1.4)
    dl.waves(bg, 621, [(960, 4), (1020, 3)], x0=1300, x1=1900)
    # 왼쪽 숲 + 바닥
    _tree_slim(bg, 220, 940, 540, 622)
    _tree_slim(bg, 480, 950, 480, 623)
    dl.ground_hatch(bg, 880, 624)
    for (gx, gy) in ((120, 960), (600, 980), (900, 960), (1150, 1000)):
        dl.grass_tuft(bg, gx, gy, 1.0, 625 + gx)
    # 폭포 앞 바위에 앉은 뒷모습 인물 (왼쪽, 폭포를 바라봄)
    _rock_seat(prop, 560, 780, 940, 950, 630)
    _sit_back(head, torso, legs, arm, 740, 560, 780, 890, 640)
    dl.arm_down(arm, (672, 655), (660, 770), 650)
    dl.arm_down(arm, (806, 655), (824, 772), 651)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 26 언덕 ----
def _build_d_hill(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(int(seed))
    d = bg.d
    dl.sky_day(bg, 710, bottom=600)
    for (cx0, cy0, crx, cry) in ((1250, 160, 150, 34), (1450, 100, 110, 28), (1050, 230, 120, 30)):
        dl.cloud_puff(bg, cx0, cy0, crx, cry, 711 + int(cx0))
    dl.sun(bg, 1740, 150, 42, 712)
    for (gx, gy, gs) in ((1100, 300, 12), (1300, 260, 10), (1500, 330, 11)):
        dl.gull(bg, gx, gy, gs, 713 + gx)
    # 먼 들판 + 언덕 능선 (오른쪽이 높음)
    _ridge(bg, [(0, 620), (500, 580), (1000, 610), (1500, 570), (1920, 600)], 720)
    hill = [(700, 1080), (760, 900), (1000, 800), (1300, 760), (1650, 800), (1920, 880), (1920, 1080)]
    solid(bg, [hill])
    hatch(d, [hill], angle=65, spacing=13, value=(125, 125, 129), alpha=60,
          seed=721, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(hill, 8), value=(52, 52, 56), alpha=205, width=2.8,
           wob=1.4, seed=722)
    dl.ground_hatch(bg, 900, 723)
    # 언덕 풀 + 야생화
    for (gx, gy) in ((900, 860), (1150, 820), (1500, 840), (1750, 900), (800, 1000)):
        dl.grass_tuft(bg, gx, gy, 1.1, 724 + gx)
    # 언덕 위 서 있는 뒷모습 인물 (오른쪽, 바람에 목도리 날림)
    _stand_back(head, torso, legs, arm, 1330, 420, 930, 730, coat_bot=720)
    dl.arm_down(arm, (1262, 515), (1250, 630), 740)
    dl.arm_down(arm, (1398, 515), (1412, 630), 741)
    dl.scarf(arm, 1330, 500, 742, direction=-1)  # 헬퍼 코드상 -1이 오른쪽으로 날림
    # 긴 그림자 (왼쪽으로)
    sh = ellipse_poly(1240, 938, 130, 12, n=20)
    hatch(legs.d, [sh], angle=-40, spacing=6, value=(110, 110, 114), alpha=70,
          seed=743, dash=(10, 22, 6), width=1.4)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 27 나무 그늘 ----
def _build_d_tree_shade(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(int(seed))
    d = bg.d
    dl.sky_day(bg, 810, bottom=600)
    dl.sun(bg, 1650, 520, 42, 811)
    dl.cloud_puff(bg, 500, 150, 130, 30, 812)
    # 큰 나무 (왼쪽): 가는 줄기 + 넓은 수관 3개가 인물 위를 덮음
    _tree_slim(bg, 560, 950, 700, 820)
    # 수관 그늘: 옅은 해칭 타원 (바닥)
    shade = ellipse_poly(700, 930, 420, 46, n=28)
    hatch(d, [shade], angle=-40, spacing=10, value=(130, 130, 134), alpha=55,
          seed=821, dash=(16, 34, 8), width=1.5)
    # 먼 들판 + 바닥
    _ridge(bg, [(900, 620), (1300, 580), (1700, 610), (1920, 600)], 822)
    dl.ground_hatch(bg, 880, 823)
    for (gx, gy) in ((1200, 960), (1500, 980), (1750, 950), (1050, 1000)):
        dl.grass_tuft(bg, gx, gy, 1.0, 824 + gx)
    # 나무에 기대어 앉은 옆모습 인물 (줄기 오른쪽, 다리 쭉 뻗음)
    dl.head_profile(head, 760, 600, 52, 830, facing=1)
    dl.neck_collar(torso, 760, 652, 831, collar=False)
    # 상의: 줄기에 기댄 곧은 등
    coat = [(700, 690), (820, 690), (836, 800), (716, 830), (696, 760)]
    solid(torso, [coat])
    hatch(torso.d, [coat], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=832, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(coat, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=833)
    # 다리: 무릎을 세워 구부림 (허벅지 대각선 위로, 정강이 수직 아래로) ×2
    for leg in ([(720, 800), (870, 745), (895, 790), (745, 855)],
                [(745, 815), (890, 760), (912, 802), (768, 868)],
                [(865, 785), (905, 785), (900, 890), (860, 890)],
                [(888, 798), (926, 798), (920, 890), (882, 890)]):
        solid(legs, [leg])
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=834 + int(leg[0][0]))
    for (bx0, by0) in ((855, 885), (878, 885)):
        boot = [(bx0, by0), (bx0 + 44, by0), (bx0 + 48, by0 + 30), (bx0 - 4, by0 + 30)]
        solid(legs, [boot])
        stroke(legs.d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=835 + int(bx0))
    # 팔: 한 손은 무릎 위, 한 손은 땅을 짚음
    dl.arm_tube(arm, [(810, 700), (860, 770), (850, 820)], [(830, 716), (878, 782), (870, 826)], 836)
    dl.arm_down(arm, (706, 700), (690, 800), 837)
    # 떨어진 나뭇잎 3개
    for (lx0, ly0) in ((950, 940), (1150, 900), (850, 980)):
        leaf = ellipse_poly(lx0, ly0, 12, 6, n=12)
        stroke(d, leaf + [leaf[0]], value=(90, 90, 94), alpha=150, width=1.6,
               wob=0.6, seed=838 + int(lx0), passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 28 캠핑 ----
def _build_d_camping(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(int(seed))
    d = bg.d
    dl.sky_night(bg, 910, bubble=(480.0, 250.0, 420.0, 190.0), bottom=620)
    dl.stars(bg, 911, bubble=(480.0, 250.0, 420.0, 190.0), n=55, y_max=560,
             avoid=[(1650, 130, 90)])
    dl.moon(bg, 1650, 130, 38, 912)
    for (gx, gy, gs) in ((900, 180, 11), (1200, 140, 10)):
        dl.gull(bg, gx, gy, gs, 913 + gx)
    # 먼 산 실루엣 (밤)
    _ridge(bg, [(0, 620), (400, 560), (900, 610), (1400, 560), (1920, 620)], 920, dark=True)
    dl.ground_hatch(bg, 880, 921)
    # 텐트 (오른쪽): 삼각 천막 + 지퍼 + 팩·줄
    tent = [(1380, 900), (1620, 560), (1860, 900)]
    solid(prop, [tent])
    hatch(prop.d, [tent], angle=-40, spacing=13, value=(130, 130, 134), alpha=60,
          seed=922, dash=(16, 34, 8), width=1.5)
    stroke(prop.d, tent + [tent[0]], value=(42, 42, 46), alpha=222, width=3.2,
           wob=1.4, seed=923)
    # 지퍼: 꼭짓점에서 아래로
    stroke(prop.d, [(1620, 560), (1620, 900)], value=(70, 70, 74), alpha=180,
           width=2.2, wob=1.0, seed=924, passes=1)
    for yy in range(620, 880, 34):
        stroke(prop.d, [(1612, yy), (1628, yy + 12)], value=(100, 100, 104), alpha=150,
               width=1.6, wob=0.6, seed=925 + yy, passes=1)
    # 텐트 줄 + 팩
    for (tx0, ty0, tx1) in ((1440, 780, 1340), (1800, 780, 1900)):
        stroke(prop.d, [(tx0, ty0), (tx1, 900)], value=(80, 80, 84), alpha=160,
               width=1.8, wob=0.8, seed=926 + int(tx0), passes=1)
    # 모닥불 (가운데): 돌담 + 장작 + 불꽃 3겹 + 불빛
    for (sx, sy, sr) in ((1080, 880, 22), (1140, 895, 20), (1200, 880, 22), (1110, 900, 18), (1170, 900, 18)):
        stone = ellipse_poly(sx, sy, sr, int(sr * 0.6), n=14)
        solid(prop, [stone])
        stroke(prop.d, stone + [stone[0]], value=(60, 60, 64), alpha=195, width=2.2,
               wob=1.2, seed=927 + int(sx))
    for (lx0, ly0, lx1, ly1) in ((1090, 880, 1180, 830), (1180, 880, 1090, 830), (1135, 885, 1135, 820)):
        stroke(prop.d, [(lx0, ly0), (lx1, ly1)], value=(50, 50, 54), alpha=210,
               width=3.0, wob=1.0, seed=928 + int(lx0), passes=1)
    for (fl, fseed) in ([[(1100, 850), (1120, 760), (1140, 700), (1160, 760), (1180, 850)], 929],
                        [[(1115, 850), (1130, 790), (1140, 750), (1150, 790), (1165, 850)], 930]):
        solid(prop, [fl])
        stroke(prop.d, catmull(fl, 8), value=(60, 60, 64), alpha=200, width=2.4,
               wob=1.2, seed=fseed)
    # 불빛 후광
    for (rr, al) in ((70, 60), (110, 40)):
        halo = ellipse_poly(1140, 800, rr, rr, n=28)
        stroke(prop.d, halo + [halo[0]], value=(120, 120, 124), alpha=al, width=1.6,
               wob=1.0, seed=931 + rr, passes=1)
    # 통나무 의자 + 앉은 옆모습 인물 (왼쪽, 불을 바라봄)
    log = [(700, 830), (900, 830), (900, 880), (700, 880)]
    solid(prop, [log])
    hatch(prop.d, [log], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=932, dash=(18, 40, 12), width=1.3)
    stroke(prop.d, log + [log[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=933)
    dl.head_profile(head, 800, 600, 52, 940, facing=1)
    dl.neck_collar(torso, 800, 652, 941, collar=False)
    coat = [(740, 690), (860, 690), (876, 800), (756, 830), (736, 760)]
    solid(torso, [coat])
    hatch(torso.d, [coat], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=942, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(coat, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=943)
    # 무릎 세운 다리: 허벅지 대각선 + 정강이 수직
    for leg in ([(760, 820), (900, 780), (930, 830), (800, 860)],
                [(800, 860), (930, 830), (940, 900), (820, 900)]):
        solid(legs, [leg])
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=944 + int(leg[0][0]))
    boot = [(920, 890), (980, 890), (986, 922), (914, 922)]
    solid(legs, [boot])
    stroke(legs.d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=945)
    # 팔: 두 손을 불 쪽으로 내밀어 쬠
    dl.arm_tube(arm, [(850, 700), (940, 740), (1000, 770)], [(866, 718), (952, 758), (1008, 786)], 946)
    dl.arm_tube(arm, [(850, 720), (930, 770), (990, 800)], [(864, 738), (942, 786), (998, 814)], 947)
    for (hx0, hy0) in ((1000, 762), (990, 794)):
        handp = [(hx0, hy0), (hx0 + 24, hy0 - 6), (hx0 + 30, hy0 + 12), (hx0 + 6, hy0 + 18)]
        solid(arm, [handp])
        stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=1.0, seed=948 + int(hx0))
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 29 일출 ----
def _build_d_sunrise(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(int(seed))
    d = bg.d
    # 동트는 하늘: 옅은 해칭 + 수평 띠 구름
    dl.sky_day(bg, 1010, bottom=640)
    hatch(d, [[(0, 420), (1920, 420), (1920, 640), (0, 640)]], angle=3, spacing=10,
          value=(120, 120, 124), alpha=60, seed=1011, dash=(18, 40, 10), width=1.5)
    # 떠오르는 해 (왼쪽 능선 위, 반쯤)
    dl.sun(bg, 820, 600, 58, 1012, rays=True)
    for (cx0, cy0, crx, cry) in ((500, 480, 150, 26), (1150, 430, 170, 28), (1600, 500, 130, 24)):
        dl.cloud_puff(bg, cx0, cy0, crx, cry, 1013 + int(cx0))
    for (gx, gy, gs) in ((400, 300, 12), (600, 260, 10), (1400, 280, 11)):
        dl.gull(bg, gx, gy, gs, 1014 + gx)
    # 능선 2겹 + 정상 (오른쪽이 정상)
    _ridge(bg, [(0, 640), (400, 590), (800, 630), (1200, 580), (1600, 620), (1920, 600)], 1020)
    peak = [(1150, 1080), (1250, 820), (1420, 720), (1600, 820), (1700, 1080)]
    solid(bg, [peak])
    hatch(d, [peak], angle=65, spacing=13, value=(120, 120, 124), alpha=70,
          seed=1021, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(peak, 8), value=(50, 50, 54), alpha=210, width=3.0,
           wob=1.4, seed=1022)
    dl.ground_hatch(bg, 900, 1023)
    # 정상에 선 뒷모습 인물 (오른쪽, 해를 향해 팔을 벌림)
    _stand_back(head, torso, legs, arm, 1420, 470, 940, 1030, coat_bot=760)
    dl.arm_tube(arm, [(1352, 565), (1280, 540), (1220, 510)], [(1370, 585), (1300, 562), (1242, 534)], 1040)
    dl.arm_tube(arm, [(1488, 565), (1560, 540), (1620, 510)], [(1470, 585), (1540, 562), (1598, 534)], 1041)
    for (hx0, hy0) in ((1210, 500), (1612, 500)):
        handp = [(hx0, hy0), (hx0 + 22, hy0 - 8), (hx0 + 28, hy0 + 10), (hx0 + 6, hy0 + 16)]
        solid(arm, [handp])
        stroke(arm.d, handp + [handp[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=1.0, seed=1042 + int(hx0))
    # 정상 바위 틈 풀
    for (gx, gy) in ((1300, 830), (1560, 830)):
        dl.grass_tuft(bg, gx, gy, 0.9, 1043 + gx)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 30 일몰 ----
def _build_d_sunset(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(int(seed))
    d = bg.d
    # 노을 하늘: 가로 띠 해칭을 아래로 갈수록 짙게
    dl.sky_day(bg, 1110, bottom=640)
    for (y0, y1, al) in ((300, 420, 45), (420, 540, 65), (540, 640, 85)):
        hatch(d, [[(0, y0), (1920, y0), (1920, y1), (0, y1)]], angle=2, spacing=9,
              value=(110, 110, 114), alpha=al, seed=1111 + y0, dash=(20, 44, 10), width=1.5)
    for (cx0, cy0, crx, cry) in ((400, 220, 150, 28), (900, 160, 130, 26), (1500, 260, 140, 26)):
        dl.cloud_puff(bg, cx0, cy0, crx, cry, 1112 + int(cx0))
    # 지는 해 (오른쪽 수평선 위, 빛살 길게)
    dl.sun(bg, 1500, 580, 62, 1113, rays=True)
    # 먼 들판 + 해바라기 밭 (왼쪽)
    _ridge(bg, [(0, 640), (500, 600), (1000, 635), (1500, 595), (1920, 640)], 1120)
    dl.ground_hatch(bg, 640, 1121)
    # 해바라기 4송이 (왼쪽 들판)
    for (sx, sy, ss) in ((220, 760, 1.0), (380, 800, 0.85), (520, 740, 1.0), (180, 880, 0.8)):
        stroke(d, [(sx, sy + 30), (sx, sy + 170)], value=(70, 70, 74), alpha=180,
               width=2.4, wob=1.0, seed=1122 + int(sx), passes=1)
        disc = ellipse_poly(sx, sy, int(34 * ss), int(34 * ss), n=24)
        solid(prop, [disc])
        stroke(prop.d, disc + [disc[0]], value=(60, 60, 64), alpha=200, width=2.4,
               wob=1.0, seed=1123 + int(sx))
        core = ellipse_poly(sx, sy, int(14 * ss), int(14 * ss), n=16)
        fill_ink(prop.d, [core], angle=62, value=(50, 50, 54), alpha=180,
                 seed=1124 + int(sx), spacing=2.6, width=2.2)
        for k in range(8):
            a = k * math.pi / 4
            px0, py0 = sx + math.cos(a) * 34 * ss, sy + math.sin(a) * 34 * ss
            px1, py1 = sx + math.cos(a) * 48 * ss, sy + math.sin(a) * 48 * ss
            stroke(prop.d, [(px0, py0), (px1, py1)], value=(80, 80, 84), alpha=170,
                   width=2.0, wob=0.6, seed=1125 + int(sx) + k, passes=1)
    for (gx, gy) in ((700, 900), (1000, 960), (1300, 900), (1700, 980)):
        dl.grass_tuft(bg, gx, gy, 1.0, 1126 + gx)
    # 들판에 선 옆모습 인물 (왼쪽, 노을을 바라봄)
    dl.head_profile(head, 700, 460, 52, 1130, facing=1)
    dl.neck_collar(torso, 700, 512, 1131, collar=False)
    coat = [(640, 550), (760, 550), (776, 660), (788, 780), (628, 780), (624, 660)]
    solid(torso, [coat])
    hatch(torso.d, [coat], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=1132, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(coat, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=1133)
    stroke(torso.d, [(704, 565), (704, 778)], value=(90, 90, 94), alpha=130, width=1.8,
           wob=0.8, seed=1134, passes=1)
    # 벨트 + 주머니
    belt = [(626, 655), (784, 655), (784, 673), (626, 673)]
    solid(torso, [belt])
    stroke(torso.d, belt + [belt[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=1135)
    dl.legs_boots(legs, 700, 780, 930, 1136)
    # 팔: 양팔을 늘어뜨림 (든 손은 꼬리 원과 겹쳐 공을 든 것처럼 보여서 제거)
    dl.arm_down(arm, (758, 560), (772, 670), 1137)
    dl.arm_down(arm, (646, 560), (632, 670), 1139)
    # 긴 그림자 (왼쪽으로 길게)
    sh = ellipse_poly(560, 938, 170, 12, n=20)
    hatch(legs.d, [sh], angle=-40, spacing=6, value=(110, 110, 114), alpha=70,
          seed=1140, dash=(10, 22, 6), width=1.4)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS = {
    "d_mountain": _build_d_mountain,
    "d_forest": _build_d_forest,
    "d_meadow": _build_d_meadow,
    "d_stream": _build_d_stream,
    "d_waterfall": _build_d_waterfall,
    "d_hill": _build_d_hill,
    "d_tree_shade": _build_d_tree_shade,
    "d_camping": _build_d_camping,
    "d_sunrise": _build_d_sunrise,
    "d_sunset": _build_d_sunset,
}

BUBBLE = {
    "mountain": {"bubble": (480.0, 250.0), "rx": 420.0, "ry": 190.0, "head": (1370.0, 585.0)},
    "forest": {"bubble": (1450.0, 240.0), "rx": 410.0, "ry": 180.0, "head": (760.0, 430.0)},
    "meadow": {"bubble": (1400.0, 260.0), "rx": 430.0, "ry": 200.0, "head": (620.0, 770.0)},
    "stream": {"bubble": (1450.0, 280.0), "rx": 440.0, "ry": 200.0, "head": (640.0, 470.0)},
    "waterfall": {"bubble": (1150.0, 250.0), "rx": 420.0, "ry": 190.0, "head": (740.0, 560.0)},
    "hill": {"bubble": (500.0, 250.0), "rx": 420.0, "ry": 200.0, "head": (1330.0, 420.0)},
    "tree_shade": {"bubble": (1480.0, 250.0), "rx": 400.0, "ry": 190.0, "head": (760.0, 600.0)},
    "camping": {"bubble": (480.0, 250.0), "rx": 420.0, "ry": 190.0, "head": (800.0, 600.0)},
    "sunrise": {"bubble": (500.0, 260.0), "rx": 430.0, "ry": 200.0, "head": (1420.0, 470.0)},
    "sunset": {"bubble": (1450.0, 280.0), "rx": 440.0, "ry": 200.0, "head": (700.0, 460.0)},
}
