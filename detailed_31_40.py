#!/usr/bin/env python3
"""31~40번 세밀화 빌더 (물·바다·하늘 블록).

원본 미니멀 선 스타일은 버리고 목탄화 스타일만 유지해 세밀하게 다시 그린다.
등대 데모(demo_lighthouse.py)의 기법 + detail_lib 헬퍼 사용.
pose_lib의 옛 템플릿 함수(draw_head/draw_torso/...)는 쓰지 않는다.
gen_scenes.py / pose_lib.py / detail_lib.py / scene_*.py는 건드리지 않는다.
"""
import math
import random

import pose_lib as pl
import detail_lib as dl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid


# ------------------------------------------------------------------ 공용 --
def _sit_side(legs, torso, head, arm, cx, seat_y, facing, seed, jacket=True):
    """옆모습 앉은 사람 (모래/부두/배/낚시 공용 골격, 자세는 씬마다 다름).
    cx: 엉덩이 중심 x, seat_y: 앉은 면 y, facing: 1=오른쪽, -1=왼쪽.
    머리 중심은 (cx - facing*10, seat_y-185) 근처."""
    f = facing
    hd = head.d
    td = torso.d
    ld = legs.d
    ad = arm.d
    hx, hy = cx - f * 10, seat_y - 185
    dl.head_profile(head, hx, hy, 52, seed + 1, facing=f)
    # 상체: 곧은 재킷 (앞으로 숙이지 않는다)
    top = [(cx - 58, seat_y - 150), (cx + 52, seat_y - 150),
           (cx + 66, seat_y - 10), (cx - 70, seat_y - 10)]
    solid(torso, [top])
    hatch(td, [top], angle=-40, spacing=11, value=(132, 132, 136), alpha=55,
          seed=seed + 2, dash=(16, 34, 8), width=1.5)
    stroke(td, catmull(top, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.4, seed=seed + 3)
    stroke(td, [(cx + f * 30, seat_y - 140), (cx + f * 34, seat_y - 20)],
           value=(90, 90, 94), alpha=130, width=1.8, wob=0.8, seed=seed + 4, passes=1)
    for (wx, wy) in ((cx - 30, seat_y - 90), (cx + 10, seat_y - 60)):
        stroke(td, [(wx, wy), (wx + f * 26, wy + 8)], value=(100, 100, 104),
               alpha=120, width=1.6, wob=0.8, seed=seed + 5 + int(wx), passes=1)
    # 다리: 허벅지 수평 + 정강이 아래로 (앉은 자세)
    thigh = [(cx - 60, seat_y - 18), (cx + f * 150, seat_y - 22),
             (cx + f * 152, seat_y + 22), (cx - 58, seat_y + 26)]
    solid(legs, [thigh])
    hatch(ld, [thigh], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed + 6, dash=(12, 26, 6), width=1.4)
    stroke(ld, thigh + [thigh[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 7)
    shin_x = cx + f * 138
    shin = [(shin_x - 24, seat_y + 14), (shin_x + 24, seat_y + 14),
            (shin_x + 20, seat_y + 118), (shin_x - 20, seat_y + 118)]
    solid(legs, [shin])
    stroke(ld, shin + [shin[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 8)
    shoe = [(shin_x - 26, seat_y + 112), (shin_x + f * 58, seat_y + 112),
            (shin_x + f * 58, seat_y + 132), (shin_x - 26, seat_y + 132)]
    solid(legs, [shoe])
    stroke(ld, shoe + [shoe[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 9)
    # 팔: 무릎 쪽으로 늘어진 팔
    dl.arm_down(arm, (cx + f * 40, seat_y - 130), (cx + f * 95, seat_y - 30), seed + 10)
    return hx, hy


def _stand_back(legs, torso, head, arm, cx, ground_y, seed):
    """뒷모습 서 있는 사람: 머리 + 긴 코트 + 부츠. ground_y는 발바닥 y."""
    dl.hair_back(head, cx, ground_y - 385, 52, seed + 1)
    dl.neck_collar(torso, cx, ground_y - 325, seed + 2)
    dl.coat_long(torso, cx - 72, ground_y - 290, cx + 72, ground_y - 110, seed + 3)
    dl.legs_boots(legs, cx, ground_y - 110, ground_y, seed + 4)
    return cx, ground_y - 385


def _wave_band(d, y0, y1, seed, x0=40, x1=1880):
    """가로 파도 줄무늬 여러 줄."""
    rnd = random.Random(seed)
    y = y0
    k = 0
    while y < y1:
        x = x0 + rnd.uniform(0, 120)
        while x < x1:
            ln = rnd.uniform(90, 260)
            stroke(d, [(x, y), (x + ln, y - rnd.uniform(0, 3))],
                   value=(95, 95, 99), alpha=rnd.randint(90, 160), width=1.7,
                   wob=0.8, seed=seed + 100 + k, passes=1, step=5)
            x += ln + rnd.uniform(50, 150)
            k += 1
        y += 26


CUSTOM_BUILDERS = {}
BUBBLE = {}


# ------------------------------------------------------------------ 31 beach
def _build_d_beach(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=620)
    dl.sun(bg, 880, 110, 46, seed + 2)
    for (gx, gy, s) in ((300, 150, 13), (420, 105, 10), (700, 180, 12)):
        dl.gull(bg, gx, gy, s, seed + 3 + gx)
    for (cx, cy, brx, bry) in ((600, 120, 150, 34), (950, 190, 110, 26)):
        dl.cloud_puff(bg, cx, cy, brx, bry, seed + 4 + int(cx))
    dl.horizon(bg, 620, seed + 5)
    # 먼 바다 + 파도 + 해안선
    _wave_band(d, 640, 740, seed + 6, x0=40, x1=1880)
    shore = [(0, 760), (300, 738), (700, 756), (1100, 736), (1500, 754), (1920, 740),
             (1920, 780), (1500, 792), (1100, 776), (700, 794), (300, 778), (0, 796)]
    solid(bg, [shore])
    hatch(d, [shore], angle=-40, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed + 7, dash=(14, 30, 8), width=1.5)
    stroke(d, catmull(shore, 10), value=(70, 70, 74), alpha=180, width=2.2,
           wob=1.4, seed=seed + 8)
    for (fx, fy) in ((240, 770), (900, 764), (1560, 768)):
        dl.foam(bg, fx, fy, seed + 9 + fx)
    # 모래: 옅은 해칭 + 조개·돌
    dl.ground_hatch(bg, 800, seed + 10, alpha=55)
    rnd = random.Random(seed + 11)
    for i in range(8):
        sx = rnd.uniform(120, 1800)
        sy = rnd.uniform(830, 1020)
        sh = ellipse_poly(sx, sy, rnd.uniform(8, 16), rnd.uniform(5, 9), n=14)
        stroke(d, sh + [sh[0]], value=(110, 110, 114), alpha=130, width=1.6,
               wob=0.8, seed=seed + 12 + i, passes=1)
    # 모래 언덕 위에 앉은 사람 (오른쪽 바다를 본다)
    hx, hy = _sit_side(legs, torso, head, arm, 620, 830, 1, seed + 20)
    # 무릎 위 손: 손바닥을 무릎에
    # 파라솔 (왼쪽 뒤)
    pd = prop.d
    stroke(pd, [(240, 880), (240, 560)], value=(60, 60, 64), alpha=200,
           width=3.0, wob=1.2, seed=seed + 30)
    canopy = [(80, 560), (240, 470), (400, 560), (380, 590), (240, 600), (100, 590)]
    solid(prop, [canopy])
    hatch(pd, [canopy], angle=-40, spacing=12, value=(130, 130, 134), alpha=60,
          seed=seed + 31, dash=(16, 34, 8), width=1.5)
    stroke(pd, catmull(canopy, 8), value=(50, 50, 54), alpha=215, width=2.6,
           wob=1.2, seed=seed + 32)
    for (ax, ay) in ((160, 515), (320, 515)):
        stroke(pd, [(240, 470), (ax, ay)], value=(90, 90, 94), alpha=140,
               width=1.6, wob=0.8, seed=seed + 33 + ax, passes=1)
    # 양동이 + 삽 (오른쪽 모래)
    bucket = [(1500, 940), (1560, 940), (1552, 1000), (1508, 1000)]
    solid(prop, [bucket])
    stroke(pd, bucket + [bucket[0]], value=(52, 52, 56), alpha=210, width=2.4,
           wob=1.0, seed=seed + 40)
    stroke(pd, [(1496, 942), (1564, 942)], value=(60, 60, 64), alpha=190,
           width=2.0, wob=0.8, seed=seed + 41, passes=1)
    stroke(pd, [(1580, 900), (1620, 980)], value=(60, 60, 64), alpha=190,
           width=2.2, wob=0.8, seed=seed + 42)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS["d_beach"] = _build_d_beach
BUBBLE["beach"] = {"bubble": (1450.0, 250.0), "rx": 400.0, "ry": 200.0, "head": (610.0, 645.0)}


# ------------------------------------------------------------------ 32 pier
def _build_d_pier(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=600)
    dl.sun(bg, 1650, 120, 40, seed + 2)
    for (gx, gy, s) in ((900, 140, 12), (1080, 100, 10), (1300, 170, 11)):
        dl.gull(bg, gx, gy, s, seed + 3 + gx)
    dl.horizon(bg, 600, seed + 4)
    _wave_band(d, 620, 760, seed + 5, x0=40, x1=1880)
    # 먼 배
    pd = prop.d
    hull = [(1150, 630), (1270, 630), (1240, 658), (1180, 658)]
    solid(prop, [hull])
    stroke(pd, hull + [hull[0]], value=(50, 50, 54), alpha=210, width=2.4,
           wob=1.0, seed=seed + 10)
    stroke(pd, [(1210, 630), (1210, 570)], value=(60, 60, 64), alpha=200,
           width=2.4, wob=0.8, seed=seed + 11)
    sail = [(1210, 570), (1210, 626), (1260, 626)]
    solid(prop, [sail])
    stroke(pd, sail + [sail[0]], value=(70, 70, 74), alpha=190, width=2.0,
           wob=0.8, seed=seed + 12)
    # 부두: 왼쪽 육지에서 오른쪽으로 뻗는 판자 (원근: 아래쪽이 넓다)
    pier = [(0, 780), (1920, 700), (1920, 860), (0, 980)]
    solid(prop, [pier])
    hatch(pd, [pier], angle=4, spacing=10, value=(126, 126, 130), alpha=65,
          seed=seed + 13, dash=(18, 40, 12), width=1.4)
    stroke(pd, pier + [pier[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.4, seed=seed + 14)
    for k in range(7):
        x0 = 240 + k * 260
        stroke(pd, [(x0, 800 - k * 10), (x0 + 30, 950 - k * 12)],
               value=(100, 100, 104), alpha=140, width=1.8, wob=0.8,
               seed=seed + 15 + k, passes=1)
    # 부두 말뚝
    for (px, py) in ((420, 900), (900, 840), (1400, 790), (1780, 750)):
        post = [(px, py), (px + 26, py), (px + 26, py + 130), (px, py + 130)]
        solid(prop, [post])
        stroke(pd, post + [post[0]], value=(50, 50, 54), alpha=210, width=2.4,
               wob=1.0, seed=seed + 20 + px)
    # 부두 끝(오른쪽)에 앉아 다리를 흔드는 사람 — 다리는 부두 아래로
    hx, hy = _sit_side(legs, torso, head, arm, 1560, 760, 1, seed + 30)
    # 다리 흔들기: 정강이를 앞으로 쭉 뻗어 물 위에
    ld = legs.d
    shin2 = [(1680, 770), (1728, 770), (1724, 880), (1684, 880)]
    solid(legs, [shin2])
    stroke(ld, shin2 + [shin2[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 40)
    shoe2 = [(1680, 872), (1752, 872), (1752, 892), (1680, 892)]
    solid(legs, [shoe2])
    stroke(ld, shoe2 + [shoe2[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 41)
    dl.foam(bg, 1710, 905, seed + 42)
    # 낚싯줄? 아니 — 물에 닿은 발끝 물결
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS["d_pier"] = _build_d_pier
BUBBLE["pier"] = {"bubble": (500.0, 250.0), "rx": 400.0, "ry": 200.0, "head": (1550.0, 575.0)}


# ------------------------------------------------------------------ 33 boat
def _build_d_boat(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=560)
    dl.cloud_puff(bg, 1400, 130, 170, 36, seed + 2)
    dl.cloud_puff(bg, 900, 90, 130, 28, seed + 3)
    dl.sun(bg, 1700, 130, 42, seed + 4)
    for (gx, gy, s) in ((700, 160, 11), (820, 120, 9)):
        dl.gull(bg, gx, gy, s, seed + 5 + gx)
    dl.horizon(bg, 560, seed + 6)
    _wave_band(d, 580, 780, seed + 7, x0=40, x1=1880)
    # 먼 갈대밭 (왼쪽 수면 끝)
    for k in range(9):
        gx = 60 + k * 55
        stroke(d, [(gx, 600), (gx + 8, 540 - (k % 3) * 12)], value=(80, 80, 84),
               alpha=160, width=2.0, wob=1.0, seed=seed + 8 + k, passes=1)
    # 배: 중앙 아래, 옆모습 뱃머리 오른쪽
    pd = prop.d
    hull = [(700, 770), (1240, 770), (1180, 880), (780, 880)]
    solid(prop, [hull])
    hatch(pd, [hull], angle=4, spacing=9, value=(126, 126, 130), alpha=70,
          seed=seed + 10, dash=(18, 40, 12), width=1.4)
    stroke(pd, catmull(hull, 8), value=(42, 42, 46), alpha=225, width=3.0,
           wob=1.4, seed=seed + 11)
    for (px, py) in ((820, 770), (980, 770), (1120, 770)):
        stroke(pd, [(px, py), (px - 8, py + 108)], value=(100, 100, 104),
               alpha=140, width=1.8, wob=0.8, seed=seed + 12 + px, passes=1)
    stroke(pd, [(700, 770), (1240, 770)], value=(44, 44, 48), alpha=220,
           width=2.6, wob=1.0, seed=seed + 13)
    # 배에 앉은 사람 (왼쪽을 보며 노 젓기) — 배 안에 앉음
    hx, hy = _sit_side(legs, torso, head, arm, 950, 760, -1, seed + 20)
    # 노: 오른손에서 물로 — 손잡이 + 자루 + 노날
    ad = arm.d
    dl.arm_tube(arm, [(880, 620), (800, 680), (740, 740)],
                [(900, 642), (822, 702), (762, 760)], seed + 30)
    hd = handprop.d
    stroke(hd, [(750, 750), (560, 850)], value=(56, 56, 60), alpha=215,
           width=3.2, wob=1.2, seed=seed + 31)
    blade = [(560, 850), (520, 870), (500, 910), (540, 920), (580, 890)]
    solid(handprop, [blade])
    stroke(hd, blade + [blade[0]], value=(52, 52, 56), alpha=210, width=2.4,
           wob=1.0, seed=seed + 32)
    # 노가 가른 물결 + 포말
    dl.foam(bg, 520, 930, seed + 33)
    stroke(d, [(480, 920), (620, 910)], value=(90, 90, 94), alpha=150,
           width=1.8, wob=0.8, seed=seed + 34, passes=1)
    stroke(d, [(700, 905), (900, 900)], value=(100, 100, 104), alpha=130,
           width=1.8, wob=0.8, seed=seed + 35, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS["d_boat"] = _build_d_boat
BUBBLE["boat"] = {"bubble": (480.0, 250.0), "rx": 400.0, "ry": 200.0, "head": (960.0, 575.0)}


# ---------------------------------------------------------------- 34 fishing
def _build_d_fishing(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=580)
    dl.cloud_puff(bg, 500, 120, 160, 34, seed + 2)
    dl.sun(bg, 950, 120, 40, seed + 3)
    dl.horizon(bg, 580, seed + 4)
    _wave_band(d, 600, 780, seed + 5, x0=700, x1=1880)
    # 강가: 왼쪽 풀밭 둑 + 오른쪽 물
    bank = [(0, 580), (700, 580), (720, 1080), (0, 1080)]
    solid(bg, [bank])
    hatch(d, [bank], angle=3, spacing=34, value=(155, 155, 159), alpha=55,
          seed=seed + 6, dash=(14, 40, 26), width=1.4)
    stroke(d, [(0, 580), (700, 580)], value=(110, 110, 114), alpha=120,
           width=2.0, wob=1.2, seed=seed + 7, passes=1)
    for (gx, gy) in ((120, 980), (300, 1010), (520, 960), (180, 880), (420, 900)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 8 + gx)
    # 버드나무 가지 (왼쪽 위에서 늘어지는 세 가닥)
    for (bx0, bx1, by) in ((90, 150, 330), (170, 230, 360), (250, 310, 320)):
        stroke(d, catmull([(bx0, 0), (bx0 + 20, 150), (bx1, by)], 8),
               value=(70, 70, 74), alpha=180, width=2.6, wob=1.4,
               seed=seed + 9 + bx0)
        for k in range(5):
            lx = bx0 + 15 + k * 12
            ly = 120 + k * 38
            stroke(d, [(lx, ly), (lx - 8, ly + 26)], value=(90, 90, 94),
                   alpha=140, width=1.6, wob=1.0, seed=seed + 11 + lx + k, passes=1)
    # 접이식 낚시 의자 + 사람 (오른쪽 물을 본다)
    pd = prop.d
    chair = [(330, 800), (470, 800), (470, 824), (330, 824)]
    solid(prop, [chair])
    stroke(pd, chair + [chair[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=seed + 12)
    stroke(pd, [(350, 824), (330, 940)], value=(56, 56, 60), alpha=200,
           width=2.4, wob=1.0, seed=seed + 13)
    stroke(pd, [(450, 824), (470, 940)], value=(56, 56, 60), alpha=200,
           width=2.4, wob=1.0, seed=seed + 14)
    hx, hy = _sit_side(legs, torso, head, arm, 400, 800, 1, seed + 20)
    # 낚싯대: 양손에서 오른쪽 위로 길게 — 자루 + 줄 + 찌
    hd = handprop.d
    stroke(hd, [(470, 700), (1150, 420)], value=(56, 56, 60), alpha=215,
           width=3.4, wob=1.2, seed=seed + 30)
    stroke(hd, [(1150, 420), (1230, 640)], value=(100, 100, 104), alpha=130,
           width=1.4, wob=0.8, seed=seed + 31, passes=1)
    bob = ellipse_poly(1230, 660, 10, 14, n=14)
    solid(handprop, [bob])
    stroke(hd, bob + [bob[0]], value=(60, 60, 64), alpha=200, width=2.0,
           wob=0.8, seed=seed + 32, passes=1)
    for (ccx, ccy, cr) in ((1230, 700, 42), (1230, 740, 68), (1230, 780, 95)):
        arc = ellipse_poly(ccx, ccy, cr, 12, n=20)
        stroke(d, arc, value=(90, 90, 94), alpha=140, width=1.8, wob=0.8,
               seed=seed + 33 + int(ccx + cr), passes=1)
    # 낚시 통 (왼쪽)
    bucket = [(150, 920), (210, 920), (202, 990), (158, 990)]
    solid(prop, [bucket])
    stroke(pd, bucket + [bucket[0]], value=(52, 52, 56), alpha=210, width=2.4,
           wob=1.0, seed=seed + 40)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS["d_fishing"] = _build_d_fishing
BUBBLE["fishing"] = {"bubble": (1450.0, 250.0), "rx": 400.0, "ry": 200.0, "head": (390.0, 615.0)}


# ------------------------------------------------------------------- 35 rain
def _build_d_rain(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 흐린 하늘: 짙은 해칭 + 먹구름
    hatch(d, [[(0, 0), (1920, 0), (1920, 560), (0, 560)]], angle=-40, spacing=8,
          value=(125, 125, 129), alpha=75, seed=seed + 1, dash=(16, 34, 8), width=1.6)
    hatch(d, [[(0, 0), (1920, 0), (1920, 560), (0, 560)]], angle=55, spacing=12,
          value=(135, 135, 139), alpha=45, seed=seed + 2, dash=(18, 40, 10), width=1.5)
    for (cx, cy, brx, bry) in ((350, 130, 220, 60), (900, 90, 260, 66), (250, 260, 180, 50)):
        q = blob(cx, cy, brx, bry, bumps=7, seed=seed + 3 + int(cx), amp=0.12)
        solid(bg, [q])
        hatch(d, [q], angle=-40, spacing=10, value=(120, 120, 124), alpha=60,
              seed=seed + 4 + int(cx), dash=(14, 30, 8), width=1.4)
        stroke(d, q + [q[0]], value=(80, 80, 84), alpha=170, width=2.2,
               wob=1.4, seed=seed + 5 + int(cx))
    # 빗줄기 (전면, 말풍선 영역은 비운다)
    rnd = random.Random(seed + 6)
    for i in range(90):
        sx = rnd.uniform(30, 1890)
        sy = rnd.uniform(20, 900)
        if ((sx - 1450) / 430) ** 2 + ((sy - 250) / 230) ** 2 < 1.0:
            continue
        stroke(d, [(sx, sy), (sx - 14, sy + 44)], value=(110, 110, 114),
               alpha=rnd.randint(90, 160), width=1.6, wob=0.5,
               seed=seed + 7 + i, passes=1)
    # 젖은 거리: 가로 해칭 + 물웅덩이 반사
    dl.ground_hatch(bg, 880, seed + 8, alpha=60)
    for (cx, cy, brx, bry) in ((350, 950, 200, 26), (1500, 980, 260, 30), (900, 1020, 300, 28)):
        pud = ellipse_poly(cx, cy, brx, bry, n=28)
        solid(bg, [pud])
        stroke(d, pud + [pud[0]], value=(90, 90, 94), alpha=160, width=2.0,
               wob=1.0, seed=seed + 9 + int(cx), passes=1)
        stroke(d, [(cx - 120, cy), (cx + 120, cy - 4)], value=(120, 120, 124),
               alpha=120, width=1.5, wob=0.8, seed=seed + 10 + int(cx), passes=1)
    # 가로등 (오른쪽 뒤)
    pd = prop.d
    stroke(pd, [(1750, 880), (1750, 420)], value=(56, 56, 60), alpha=210,
           width=3.4, wob=1.0, seed=seed + 11)
    stroke(pd, [(1750, 420), (1660, 420)], value=(56, 56, 60), alpha=210,
           width=3.0, wob=1.0, seed=seed + 12)
    lamp = ellipse_poly(1645, 430, 22, 16, n=18)
    solid(prop, [lamp])
    stroke(pd, lamp + [lamp[0]], value=(70, 70, 74), alpha=190, width=2.2,
           wob=0.8, seed=seed + 13)
    # 우산 쓴 사람 (중앙 왼쪽, 옆모습 오른쪽을 본다)
    hx, hy = _stand_back(legs, torso, head, arm, 780, 920, seed + 20)
    # 우산: 머리 위 큰 돔 + 자루 (손잡이까지)
    canopy = [(650, 400), (830, 300), (1010, 400), (990, 420), (830, 440), (670, 420)]
    solid(handprop, [canopy])
    hatch(handprop.d, [canopy], angle=-40, spacing=12, value=(130, 130, 134),
          alpha=60, seed=seed + 30, dash=(16, 34, 8), width=1.5)
    stroke(handprop.d, catmull(canopy, 8), value=(46, 46, 50), alpha=220,
           width=3.0, wob=1.2, seed=seed + 31)
    for (ax, ay) in ((740, 350), (920, 350)):
        stroke(handprop.d, [(830, 300), (ax, ay)], value=(90, 90, 94),
               alpha=140, width=1.6, wob=0.8, seed=seed + 32 + ax, passes=1)
    stroke(handprop.d, [(830, 300), (830, 288)], value=(50, 50, 54),
           alpha=200, width=2.4, wob=0.6, seed=seed + 33, passes=1)
    # 우산 자루: 오른손이 쥔다 — 머리 옆에서 아래로
    stroke(handprop.d, [(830, 420), (830, 700)], value=(56, 56, 60),
           alpha=215, width=3.0, wob=1.0, seed=seed + 34)
    dl.arm_tube(arm, [(840, 640), (862, 680), (856, 716)],
                [(862, 646), (884, 686), (878, 720)], seed + 35)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS["d_rain"] = _build_d_rain
BUBBLE["rain"] = {"bubble": (1450.0, 250.0), "rx": 400.0, "ry": 200.0, "head": (780.0, 535.0)}


# ------------------------------------------------------------------- 36 snow
def _build_d_snow(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=560)
    # 눈 내리는 하늘: 흩뿌린 눈송이 (말풍선 안은 비운다)
    rnd = random.Random(seed + 2)
    for i in range(110):
        sx = rnd.uniform(30, 1890)
        sy = rnd.uniform(20, 900)
        if ((sx - 500) / 430) ** 2 + ((sy - 250) / 230) ** 2 < 1.0:
            continue
        r = rnd.uniform(2, 5)
        dot = ellipse_poly(sx, sy, r, r, n=10)
        stroke(d, dot + [dot[0]], value=(100, 100, 104), alpha=rnd.randint(120, 190),
               width=1.5, wob=0.4, seed=seed + 3 + i, passes=1)
        if i % 5 == 0:
            stroke(d, [(sx - r * 2, sy), (sx + r * 2, sy)], value=(110, 110, 114),
                   alpha=140, width=1.4, wob=0.4, seed=seed + 4 + i, passes=1)
    # 눈 덮인 집: 삼각 지붕 + 벽 + 창문
    roof = [(40, 560), (380, 470), (720, 560)]
    solid(bg, [roof])
    hatch(d, [roof], angle=-40, spacing=11, value=(130, 130, 134), alpha=60,
          seed=seed + 5, dash=(16, 34, 8), width=1.5)
    stroke(d, roof + [roof[0]], value=(70, 70, 74), alpha=190, width=2.4,
           wob=1.2, seed=seed + 6)
    wall = [(80, 560), (680, 560), (680, 700), (80, 700)]
    solid(bg, [wall])
    hatch(d, [wall], angle=4, spacing=10, value=(130, 130, 134), alpha=55,
          seed=seed + 6, dash=(18, 40, 12), width=1.4)
    stroke(d, wall + [wall[0]], value=(70, 70, 74), alpha=190, width=2.4,
           wob=1.2, seed=seed + 7)
    for (wx, wy) in ((140, 600), (460, 600), (580, 600)):
        win = [(wx, wy), (wx + 44, wy), (wx + 44, wy + 44), (wx, wy + 44)]
        fill_ink(d, [win], angle=62, value=(80, 80, 84), alpha=150, seed=seed + 7 + wx,
                 spacing=2.6, width=2.0)
        stroke(d, win + [win[0]], value=(70, 70, 74), alpha=180, width=2.0,
               wob=0.8, seed=seed + 8 + wx)
    dl.ground_hatch(bg, 880, seed + 9, alpha=50)
    # 눈사람 (왼쪽)
    pd = prop.d
    for (cx, cy, cr) in ((330, 830, 78), (330, 700, 58), (330, 600, 40)):
        ball = ellipse_poly(cx, cy, cr, cr, n=26)
        solid(prop, [ball])
        stroke(pd, ball + [ball[0]], value=(70, 70, 74), alpha=195, width=2.4,
               wob=1.2, seed=seed + 10 + int(cy))
    for (ex, ey) in ((316, 592), (344, 592)):
        dot = ellipse_poly(ex, ey, 4, 4, n=10)
        stroke(pd, dot + [dot[0]], value=(50, 50, 54), alpha=200, width=1.8,
               wob=0.4, seed=seed + 11 + ex, passes=1)
    stroke(pd, [(330, 600), (400, 614)], value=(70, 70, 74), alpha=190,
           width=2.4, wob=0.8, seed=seed + 12)
    for k in range(3):
        dot = ellipse_poly(330, 680 + k * 26, 4, 4, n=10)
        stroke(pd, dot + [dot[0]], value=(60, 60, 64), alpha=190, width=1.8,
               wob=0.4, seed=seed + 13 + k, passes=1)
    stroke(pd, [(290, 660), (240, 620)], value=(60, 60, 64), alpha=190,
           width=2.4, wob=0.8, seed=seed + 14)
    stroke(pd, [(370, 660), (420, 620)], value=(60, 60, 64), alpha=190,
           width=2.4, wob=0.8, seed=seed + 15)
    # 모자
    hat = [(296, 566), (364, 566), (360, 530), (300, 530)]
    solid(prop, [hat])
    stroke(pd, hat + [hat[0]], value=(50, 50, 54), alpha=210, width=2.4,
           wob=1.0, seed=seed + 16)
    # 사람 (오른쪽, 뒷모습으로 눈사람을 본다) + 목도리
    hx, hy = _stand_back(legs, torso, head, arm, 1250, 920, seed + 20)
    dl.scarf(arm, 1250, 545, seed + 30, direction=1)
    # 눈 위 발자국
    for (fx, fy) in ((1150, 950), (1210, 970), (1270, 950), (1330, 970)):
        fp = ellipse_poly(fx, fy, 14, 7, n=12)
        stroke(d, fp + [fp[0]], value=(110, 110, 114), alpha=130, width=1.6,
               wob=0.8, seed=seed + 31 + fx, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS["d_snow"] = _build_d_snow
BUBBLE["snow"] = {"bubble": (500.0, 250.0), "rx": 400.0, "ry": 200.0, "head": (1250.0, 535.0)}


# ----------------------------------------------------------------- 37 puddle
def _build_d_puddle(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=560)
    dl.sun(bg, 1000, 110, 44, seed + 2)
    dl.cloud_puff(bg, 350, 130, 180, 36, seed + 3)
    dl.cloud_puff(bg, 600, 90, 130, 28, seed + 4)
    for (gx, gy, s) in ((1150, 150, 11), (1300, 110, 9)):
        dl.gull(bg, gx, gy, s, seed + 5 + gx)
    # 젖은 보도: 지평선 + 벽돌 담장
    wall = [(0, 560), (1920, 560), (1920, 640), (0, 640)]
    solid(bg, [wall])
    hatch(d, [wall], angle=4, spacing=9, value=(130, 130, 134), alpha=60,
          seed=seed + 6, dash=(18, 40, 12), width=1.4)
    stroke(d, [(0, 560), (1920, 560)], value=(90, 90, 94), alpha=160,
           width=2.0, wob=1.2, seed=seed + 7, passes=1)
    stroke(d, [(0, 640), (1920, 640)], value=(90, 90, 94), alpha=160,
           width=2.0, wob=1.2, seed=seed + 8, passes=1)
    for yi in (580, 610):
        stroke(d, [(0, yi), (1920, yi)], value=(120, 120, 124), alpha=90,
               width=1.3, wob=0.8, seed=seed + 9 + yi, passes=1)
    dl.ground_hatch(bg, 660, seed + 10, alpha=55)
    # 큰 웅덩이 (전경 중앙): 하늘·구름·태양이 비친다
    pud = ellipse_poly(960, 930, 520, 110, n=40)
    solid(bg, [pud])
    hatch(d, [pud], angle=-40, spacing=10, value=(110, 110, 114), alpha=70,
          seed=seed + 11, dash=(14, 30, 8), width=1.5)
    stroke(d, pud + [pud[0]], value=(70, 70, 74), alpha=195, width=2.6,
           wob=1.4, seed=seed + 12)
    # 비친 태양 + 구름
    sun_r = ellipse_poly(1150, 900, 30, 12, n=20)
    stroke(d, sun_r + [sun_r[0]], value=(80, 80, 84), alpha=170, width=2.0,
           wob=0.8, seed=seed + 13, passes=1)
    for (cx, cy, brx, bry) in ((760, 950, 120, 16), (1000, 980, 150, 18)):
        q = blob(cx, cy, brx, bry, bumps=5, seed=seed + 14 + int(cx), amp=0.12)
        stroke(d, q + [q[0]], value=(110, 110, 114), alpha=130, width=1.8,
               wob=1.2, seed=seed + 15 + int(cx), passes=1)
    # 비친 인물 실루엣 (웅덩이 속 거꾸로 선 그림자)
    stroke(d, [(900, 990), (900, 1030)], value=(90, 90, 94), alpha=140,
           width=2.0, wob=1.0, seed=seed + 16, passes=1)
    stroke(d, [(860, 1010), (940, 1010)], value=(90, 90, 94), alpha=130,
           width=1.8, wob=1.0, seed=seed + 17, passes=1)
    # 웅덩이를 내려다보는 사람 (웅덩이 뒤쪽, 고개 숙인 옆모습)
    dl.head_profile(head, 850, 470, 52, seed + 20, facing=1)
    dl.neck_collar(torso, 850, 530, seed + 21)
    # 고개 숙인 상체: 어깨를 앞으로 기울인 재킷
    top = [(790, 545), (910, 545), (930, 700), (770, 700)]
    solid(torso, [top])
    hatch(torso.d, [top], angle=-40, spacing=11, value=(132, 132, 136), alpha=55,
          seed=seed + 22, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(top, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.4, seed=seed + 23)
    stroke(torso.d, [(880, 560), (895, 690)], value=(90, 90, 94), alpha=130,
           width=1.8, wob=0.8, seed=seed + 24, passes=1)
    dl.legs_boots(legs, 850, 700, 840, seed + 25)
    # 양팔을 앞으로 모아 웅덩이를 가리키듯 (엉덩이까지만 내려온다)
    dl.arm_tube(arm, [(900, 570), (940, 630), (960, 680)],
                [(920, 590), (958, 646), (976, 694)], seed + 26)
    dl.arm_tube(arm, [(800, 570), (770, 630), (750, 680)],
                [(820, 590), (792, 646), (772, 694)], seed + 27)
    # 빗방울이 만든 작은 동심원
    for (ccx, ccy, cr) in ((1250, 900, 26), (1250, 900, 44), (700, 960, 30)):
        arc = ellipse_poly(ccx, ccy, cr, 10, n=18)
        stroke(d, arc, value=(100, 100, 104), alpha=140, width=1.7,
               wob=0.8, seed=seed + 28 + int(ccx + cr), passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS["d_puddle"] = _build_d_puddle
BUBBLE["puddle"] = {"bubble": (1450.0, 250.0), "rx": 400.0, "ry": 200.0, "head": (850.0, 470.0)}


# ------------------------------------------------------------- 38 lighthouse
def _build_d_lighthouse(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(seed + 1)
    dl.sky_night(bg, seed + 2, bubble=(900, 240, 400, 190), bottom=660)
    dl.stars(bg, seed + 3, bubble=(900, 240, 400, 190), n=60, y_max=600,
             avoid=[(1650, 110, 90)])
    dl.moon(bg, 1650, 110, 42, seed + 4)
    for (gx, gy, s) in ((250, 180, 14), (380, 140, 11), (1420, 90, 12)):
        dl.gull(bg, gx, gy, s, seed + 5 + gx)
    # 먼 곶
    cape = [(0, 655), (0, 632), (120, 610), (260, 626), (420, 640), (520, 655)]
    solid(bg, [cape])
    hatch(d, [cape], angle=-40, spacing=7, value=(110, 110, 114), alpha=130,
          seed=seed + 6, dash=(12, 24, 6), width=1.6)
    stroke(d, catmull(cape, 8), value=(60, 60, 64), alpha=200, width=2.4,
           wob=1.4, seed=seed + 7)
    dl.horizon(bg, 655, seed + 8)
    dl.waves(bg, seed + 9, [(680, 5), (705, 5), (730, 4), (755, 4), (785, 4), (815, 3),
                            (845, 3), (868, 2)], x0=60, x1=1240)
    dl.waves(bg, seed + 10, [(695, 4), (740, 4), (800, 4), (845, 4)], x0=700, x1=1240)
    for (fx, fy) in ((180, 852), (320, 846), (1080, 830), (1150, 852)):
        dl.foam(bg, fx, fy, seed + 11 + fx)
    # 빛 반사 (등대 아래 물결)
    for k in range(16):
        bxx = rnd.uniform(1330, 1460)
        byy = rnd.uniform(700, 865)
        ln = rnd.uniform(14, 42)
        stroke(d, [(bxx, byy), (bxx + rnd.uniform(-6, 6), byy + ln)],
               value=(80, 80, 84), alpha=rnd.randint(110, 180), width=2.2,
               wob=0.6, seed=seed + 12 + k, passes=1)
    # 등대 (prop)
    pd = prop.d

    def _xl(y):
        return 1305 + (y - 262) * (20 / 618)

    def _xr(y):
        return 1475 - (y - 262) * (20 / 618)

    base_rock = [(1240, 880), (1230, 842), (1280, 820), (1360, 814), (1450, 820),
                 (1500, 842), (1520, 880)]
    solid(prop, [base_rock])
    hatch(pd, [base_rock], angle=70, spacing=10, value=(120, 120, 124), alpha=70,
          seed=seed + 13, dash=(14, 30, 8), width=1.5)
    stroke(pd, catmull(base_rock, 8), value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.4, seed=seed + 14)
    tower = [(1305, 262), (1475, 262), (1455, 880), (1325, 880)]
    solid(prop, [tower])
    hatch(pd, [tower], angle=-40, spacing=14, value=(140, 140, 144), alpha=55,
          seed=seed + 15, dash=(16, 34, 8), width=1.5)
    stroke(pd, tower + [tower[0]], value=(40, 40, 44), alpha=225, width=3.2,
           wob=1.2, seed=seed + 16)
    for (y0, y1) in ((360, 445), (570, 655)):
        band = [(_xl(y0), y0), (_xr(y0), y0), (_xr(y1), y1), (_xl(y1), y1)]
        fill_ink(pd, [band], angle=62, value=(52, 52, 56), alpha=170,
                 seed=seed + 17 + y0, spacing=3.0, width=2.4)
        stroke(pd, [(_xl(y0), y0), (_xr(y0), y0)], value=(60, 60, 64),
               alpha=180, width=2.0, wob=0.8, seed=seed + 18 + y0, passes=1)
        stroke(pd, [(_xl(y1), y1), (_xr(y1), y1)], value=(60, 60, 64),
               alpha=180, width=2.0, wob=0.8, seed=seed + 19 + y1, passes=1)
    for yi in range(285, 875, 28):
        stroke(pd, [(_xl(yi) + 4, yi), (_xr(yi) - 4, yi)], value=(110, 110, 114),
               alpha=85, width=1.2, wob=0.6, seed=seed + 20 + yi, passes=1, step=5)
        off = 18 if (yi // 28) % 2 else 46
        for jx in range(int(_xl(yi)) + off, int(_xr(yi)) - 10, 56):
            stroke(pd, [(jx, yi), (jx, yi + 26)], value=(120, 120, 124),
                   alpha=70, width=1.1, wob=0.5, seed=seed + 21 + yi + jx,
                   passes=1, step=4)
    for (wx, wy) in ((1362, 500), (1408, 720)):
        win = [(wx, wy + 34), (wx, wy + 8), (wx + 13, wy - 6), (wx + 26, wy + 8),
               (wx + 26, wy + 34)]
        fill_ink(pd, [win], angle=62, value=(46, 46, 50), alpha=185,
                 seed=seed + 22 + wx, spacing=2.4, width=2.2)
        stroke(pd, win + [win[0]], value=(44, 44, 48), alpha=215, width=2.2,
               wob=0.8, seed=seed + 23 + wx)
        stroke(pd, [(wx + 13, wy - 4), (wx + 13, wy + 34)], value=(90, 90, 94),
               alpha=150, width=1.4, wob=0.5, seed=seed + 24 + wx, passes=1)
    door = [(1366, 880), (1366, 812), (1378, 792), (1402, 792), (1414, 812), (1414, 880)]
    solid(prop, [door])
    hatch(pd, [door], angle=80, spacing=6, value=(120, 120, 124), alpha=90,
          seed=seed + 25, dash=(10, 22, 6), width=1.4)
    stroke(pd, door + [door[0]], value=(44, 44, 48), alpha=215, width=2.4,
           wob=1.0, seed=seed + 26)
    stroke(pd, [(1390, 796), (1390, 880)], value=(90, 90, 94), alpha=140,
           width=1.4, wob=0.5, seed=seed + 27, passes=1)
    deck = [(1285, 245), (1495, 245), (1495, 262), (1285, 262)]
    solid(prop, [deck])
    stroke(pd, deck + [deck[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 28)
    stroke(pd, [(1285, 206), (1495, 206)], value=(46, 46, 50), alpha=215,
           width=2.6, wob=1.0, seed=seed + 29)
    for bx in range(1295, 1495, 26):
        stroke(pd, [(bx, 206), (bx, 245)], value=(60, 60, 64), alpha=190,
               width=1.8, wob=0.6, seed=seed + 30 + bx, passes=1)
    lamp_room = [(1330, 150), (1450, 150), (1450, 245), (1330, 245)]
    solid(prop, [lamp_room])
    stroke(pd, lamp_room + [lamp_room[0]], value=(42, 42, 46), alpha=220,
           width=2.6, wob=1.0, seed=seed + 31)
    for mx in (1358, 1390, 1422):
        stroke(pd, [(mx, 150), (mx, 245)], value=(70, 70, 74), alpha=180,
               width=2.0, wob=0.6, seed=seed + 32 + mx, passes=1)
    lamp = ellipse_poly(1390, 198, 24, 24, n=26)
    solid(prop, [lamp])
    stroke(pd, lamp + [lamp[0]], value=(50, 50, 54), alpha=215, width=2.4,
           wob=0.8, seed=seed + 33)
    core = ellipse_poly(1390, 198, 11, 11, n=18)
    fill_ink(pd, [core], angle=62, value=(40, 40, 44), alpha=200, seed=seed + 34,
             spacing=2.2, width=2.2)
    roof = [(1315, 150), (1465, 150), (1390, 95)]
    solid(prop, [roof])
    stroke(pd, roof + [roof[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 35)
    for rr, al in ((44, 70), (66, 45)):
        halo = ellipse_poly(1390, 198, rr, rr, n=32)
        stroke(pd, halo + [halo[0]], value=(120, 120, 124), alpha=al, width=1.6,
               wob=1.0, seed=seed + 36 + rr, passes=1)
    dl.beam(prop, 1412, 231, 1915, 250, 330, seed + 37)
    # 앞쪽 바위
    dl.rock_mass(prop, [(140, 928), (260, 952), (420, 918), (560, 948), (700, 906),
                        (880, 938), (1050, 910), (1200, 942), (1360, 902), (1520, 936),
                        (1700, 906)], seed + 38)
    for (fx, fy) in ((120, 940), (560, 922), (980, 936), (1420, 916)):
        dl.foam(prop, fx, fy, seed + 39 + fx)
    # 뒷모습 인물 (등대를 가리킨다) — 데모와 같은 좌표
    dl.hair_back(head, 500, 465, 52, seed + 40)
    dl.neck_collar(torso, 500, 525, seed + 41)
    dl.coat_long(torso, 428, 565, 578, 782, seed + 42)
    dl.legs_boots(legs, 500, 782, 895, seed + 43)
    dl.arm_down(arm, (432, 575), (412, 722), seed + 44)
    dl.arm_point(arm, (574, 570), (676, 496), (792, 448), seed + 45)
    dl.scarf(arm, 500, 540, seed + 46, direction=-1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS["d_lighthouse"] = _build_d_lighthouse
BUBBLE["lighthouse"] = {"bubble": (900.0, 240.0), "rx": 400.0, "ry": 190.0, "head": (500.0, 465.0)}


# ------------------------------------------------------------------- 39 lake
def _build_d_lake(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=560)
    dl.sun(bg, 350, 120, 44, seed + 2)
    dl.cloud_puff(bg, 700, 120, 170, 34, seed + 3)
    dl.cloud_puff(bg, 950, 180, 120, 26, seed + 4)
    # 먼 산 + 호수 수평선
    for pts, al, wd, off in (
            ([(900, 560), (1100, 480), (1300, 540), (1500, 470), (1700, 540), (1920, 500)],
             120, 2.2, 10),
            ([(900, 560), (1150, 510), (1400, 555), (1650, 505), (1920, 550)],
             150, 2.2, 11)):
        stroke(d, catmull(pts, 10), value=(110, 110, 114), alpha=al, width=wd,
               wob=1.2, seed=seed + off, passes=1)
    dl.horizon(bg, 560, seed + 12)
    _wave_band(d, 580, 780, seed + 13, x0=900, x1=1880)
    # 호숫가: 왼쪽 풀밭 + 갈대
    bank = [(0, 560), (900, 560), (880, 1080), (0, 1080)]
    solid(bg, [bank])
    hatch(d, [bank], angle=3, spacing=34, value=(155, 155, 159), alpha=55,
          seed=seed + 14, dash=(14, 40, 26), width=1.4)
    for (gx, gy) in ((120, 980), (300, 1010), (520, 960), (180, 880), (420, 900), (650, 1000)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 15 + gx)
    for k in range(8):
        gx = 760 + k * 18
        stroke(d, [(gx, 640), (gx + 6, 560 - (k % 3) * 14)], value=(80, 80, 84),
               alpha=160, width=2.0, wob=1.0, seed=seed + 16 + k, passes=1)
    # 돌 던지는 사람 (왼쪽, 옆모습 오른쪽을 본다) — 팔을 뒤로 젖혀 던지기 직전
    dl.head_profile(head, 620, 470, 52, seed + 20, facing=1)
    dl.neck_collar(torso, 620, 530, seed + 21)
    top = [(560, 545), (680, 545), (700, 700), (545, 700)]
    solid(torso, [top])
    hatch(torso.d, [top], angle=-40, spacing=11, value=(132, 132, 136), alpha=55,
          seed=seed + 22, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(top, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.4, seed=seed + 23)
    dl.legs_boots(legs, 620, 700, 920, seed + 24)
    # 던지는 오른팔: 어깨 높이로 뒤로 젖힌 팔 + 손에 돌 (얼굴을 가리지 않게)
    dl.arm_tube(arm, [(660, 570), (590, 545), (520, 525)],
                [(682, 592), (614, 569), (544, 549)], seed + 25)
    stone = ellipse_poly(505, 518, 12, 10, n=12)
    solid(arm, [stone])
    stroke(arm.d, stone + [stone[0]], value=(50, 50, 54), alpha=210, width=2.2,
           wob=0.8, seed=seed + 26, passes=1)
    # 왼팔은 앞으로 균형 (몸통 밖으로 뻗는다)
    dl.arm_tube(arm, [(680, 570), (760, 640), (830, 700)],
                [(700, 592), (778, 660), (846, 718)], seed + 27)
    # 발밑 돌무더기
    pd = prop.d
    for (sx, sy, sr) in ((480, 950, 22), (530, 970, 16), (560, 940, 12), (440, 975, 13)):
        st = ellipse_poly(sx, sy, sr, int(sr * 0.7), n=14)
        solid(prop, [st])
        stroke(pd, st + [st[0]], value=(70, 70, 74), alpha=190, width=2.0,
               wob=0.8, seed=seed + 28 + sx, passes=1)
    # 이미 던져진 돌의 파문 (호수 오른쪽)
    for (ccx, ccy, cr) in ((1300, 700, 50), (1300, 700, 85), (1300, 700, 120),
                            (1550, 640, 40), (1550, 640, 70)):
        arc = ellipse_poly(ccx, ccy, cr, 13, n=22)
        stroke(d, arc, value=(90, 90, 94), alpha=150, width=1.8, wob=0.8,
               seed=seed + 29 + int(ccx + cr), passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS["d_lake"] = _build_d_lake
BUBBLE["lake"] = {"bubble": (1450.0, 250.0), "rx": 400.0, "ry": 200.0, "head": (620.0, 470.0)}


# ----------------------------------------------------------------- 40 starry
def _build_d_starry(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_night(bg, seed + 1, bubble=(1400, 260, 430, 200), bottom=700)
    dl.stars(bg, seed + 2, bubble=(1400, 260, 430, 200), n=70, y_max=640,
             avoid=[(300, 130, 80), (1650, 110, 90)])
    dl.moon(bg, 300, 130, 40, seed + 3)
    # 큰 별자리 (왼쪽 하늘): 북두칠성 느낌의 7개 별 + 연결선
    cons = [(650, 150), (720, 190), (800, 170), (860, 230), (780, 270),
            (700, 260), (620, 210)]
    for i, (sx, sy) in enumerate(cons):
        cr = ellipse_poly(sx, sy, 6, 6, n=12)
        stroke(d, cr + [cr[0]], value=(70, 70, 74), alpha=200, width=2.0,
               wob=0.4, seed=seed + 4 + i, passes=1)
        stroke(d, [(sx - 12, sy), (sx + 12, sy)], value=(70, 70, 74),
               alpha=180, width=1.6, wob=0.4, seed=seed + 5 + i, passes=1)
        stroke(d, [(sx, sy - 12), (sx, sy + 12)], value=(70, 70, 74),
               alpha=180, width=1.6, wob=0.4, seed=seed + 6 + i, passes=1)
    stroke(d, catmull(cons + [cons[0]], 6), value=(110, 110, 114), alpha=110,
           width=1.5, wob=0.8, seed=seed + 7, passes=1)
    # 별똥별
    stroke(d, [(450, 90), (570, 160)], value=(90, 90, 94), alpha=170,
           width=2.2, wob=0.6, seed=seed + 8, passes=1)
    stroke(d, [(570, 160), (600, 174)], value=(90, 90, 94), alpha=120,
           width=1.6, wob=0.6, seed=seed + 9, passes=1)
    # 먼 언덕 실루엣 + 풀밭
    hill = [(0, 700), (400, 660), (800, 690), (1200, 655), (1600, 685), (1920, 660),
            (1920, 1080), (0, 1080)]
    solid(bg, [hill])
    hatch(d, [hill], angle=-40, spacing=12, value=(125, 125, 129), alpha=60,
          seed=seed + 10, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(hill[:6], 10), value=(70, 70, 74), alpha=190, width=2.4,
           wob=1.4, seed=seed + 11)
    dl.ground_hatch(bg, 760, seed + 12, alpha=50)
    for (gx, gy) in ((150, 1000), (1700, 1010), (1850, 960), (90, 900), (1500, 940)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 13 + gx)
    # 반딧불 몇 개
    rnd = random.Random(seed + 14)
    for i in range(10):
        fx = rnd.uniform(1200, 1850)
        fy = rnd.uniform(760, 950)
        dot = ellipse_poly(fx, fy, 4, 4, n=10)
        stroke(d, dot + [dot[0]], value=(90, 90, 94), alpha=170, width=1.8,
               wob=0.4, seed=seed + 15 + i, passes=1)
    # 누운 사람 (가로로 누워 하늘을 본다): 머리 왼쪽, 발 오른쪽
    # 머리: 옆모습 위를 본다 — 머리 중심 (620, 830)
    dl.head_profile(head, 620, 830, 50, seed + 20, facing=1)
    # 몸통: 가로로 긴 재킷 (머리→발)
    top = [(640, 800), (1180, 800), (1200, 880), (640, 880)]
    solid(torso, [top])
    hatch(torso.d, [top], angle=-40, spacing=11, value=(132, 132, 136), alpha=55,
          seed=seed + 21, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, top + [top[0]], value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.4, seed=seed + 22)
    for (wx, wy) in ((760, 830), (900, 830), (1040, 830)):
        stroke(torso.d, [(wx, wy - 20), (wx, wy + 20)], value=(100, 100, 104),
               alpha=120, width=1.6, wob=0.8, seed=seed + 23 + wx, passes=1)
    # 다리: 몸통에서 이어져 오른쪽으로, 무릎 살짝 구부림
    leg1 = [(1180, 800), (1560, 810), (1560, 850), (1180, 850)]
    leg2 = [(1180, 852), (1500, 870), (1490, 900), (1180, 888)]
    for lg, sd in ((leg1, seed + 24), (leg2, seed + 25)):
        solid(legs, [lg])
        hatch(legs.d, [lg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=sd, dash=(12, 26, 6), width=1.4)
        stroke(legs.d, lg + [lg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=sd + 1)
    for sh, sd in (([(1540, 806), (1610, 806), (1610, 852), (1540, 852)], seed + 26),
                   ([(1480, 866), (1550, 872), (1544, 904), (1480, 900)], seed + 27)):
        solid(legs, [sh])
        stroke(legs.d, sh + [sh[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=sd)
    # 팔: 가슴 위에 포갠 팔 + 머리 뒤로 깍지 낀 팔
    dl.arm_tube(arm, [(700, 810), (820, 840), (900, 850)],
                [(716, 832), (830, 862), (908, 872)], seed + 28)
    dl.arm_tube(arm, [(660, 800), (580, 780), (540, 800)],
                [(676, 822), (600, 802), (560, 820)], seed + 29)
    # 담요 (몸 아래)
    blanket = [(600, 888), (1620, 888), (1620, 926), (600, 926)]
    solid(prop, [blanket])
    hatch(prop.d, [blanket], angle=4, spacing=9, value=(126, 126, 130), alpha=65,
          seed=seed + 30, dash=(18, 40, 12), width=1.4)
    stroke(prop.d, blanket + [blanket[0]], value=(60, 60, 64), alpha=195,
           width=2.4, wob=1.0, seed=seed + 31)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS["d_starry"] = _build_d_starry
BUBBLE["starry"] = {"bubble": (1400.0, 260.0), "rx": 430.0, "ry": 200.0, "head": (620.0, 830.0)}
