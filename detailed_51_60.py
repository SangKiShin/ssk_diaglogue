#!/usr/bin/env python3
"""51~60번 씬 세밀화 (계절·날씨) — 목탄화 스타일로 처음부터 다시 그리기.

등대 데모 스타일: 원본 미니멀 선 스타일 버리고 목탄 워시(교차 해칭) +
소품 질감 + 뒷모습/옆모습 인물로 주제가 한눈에 읽히게 그린다.
pose_lib 옛 템플릿(draw_head/draw_torso/draw_legs/draw_arm 등)은 쓰지 않고
detail_lib 헬퍼 + engine 원시 함수로 직접 그린다.
"""
import math
import random

import pose_lib as pl
import detail_lib as dl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid


# ------------------------------------------------------------------ 공용 ----
def _petal(d, x, y, s, seed):
    """벚꽃잎 한 장: 5개 타원 꽃잎 + 중심점."""
    for k in range(5):
        a = k * math.pi * 2 / 5 - math.pi / 2
        px = x + math.cos(a) * s * 0.55
        py = y + math.sin(a) * s * 0.55
        q = ellipse_poly(px, py, s * 0.45, s * 0.30, n=10, rot=a)
        stroke(d, q + [q[0]], value=(90, 90, 94), alpha=165, width=1.5,
               wob=0.5, seed=seed + k, passes=1)
    dot = ellipse_poly(x, y, 2.2, 2.2, n=8)
    stroke(d, dot + [dot[0]], value=(70, 70, 74), alpha=180, width=1.5,
           wob=0.4, seed=seed + 9, passes=1)


def _leaf(d, x, y, s, seed, rot=0.0):
    """낙엽 한 장: 타원 잎 + 잎맥 + 자루."""
    q = ellipse_poly(x, y, s, s * 0.55, n=14, rot=rot)
    solid_q = q
    stroke(d, q + [q[0]], value=(80, 80, 84), alpha=175, width=1.7,
           wob=0.8, seed=seed, passes=1)
    stroke(d, [(x - s * 0.8, y), (x + s * 0.8, y)], value=(110, 110, 114),
           alpha=130, width=1.3, wob=0.5, seed=seed + 1, passes=1)
    stroke(d, [(x + s * 0.9, y), (x + s * 1.3, y + s * 0.3)],
           value=(90, 90, 94), alpha=150, width=1.5, wob=0.5, seed=seed + 2, passes=1)
    return solid_q


def _snowflake(d, x, y, s, seed):
    """눈송이: 3방향 교차선 + 중심점."""
    for k in range(3):
        a = k * math.pi / 3
        stroke(d, [(x - math.cos(a) * s, y - math.sin(a) * s),
                   (x + math.cos(a) * s, y + math.sin(a) * s)],
               value=(90, 90, 94), alpha=170, width=1.6, wob=0.5,
               seed=seed + k, passes=1)
    dot = ellipse_poly(x, y, 2.0, 2.0, n=8)
    stroke(d, dot + [dot[0]], value=(80, 80, 84), alpha=170, width=1.5,
           wob=0.4, seed=seed + 9, passes=1)


def _firefly(d, x, y, s, seed):
    """반딧불 한 마리: 후광 원 2개 + 밝은 몸통 점."""
    for rr, al in ((int(s * 2.6), 60), (int(s * 1.6), 110)):
        halo = ellipse_poly(x, y, rr, rr, n=18)
        stroke(d, halo + [halo[0]], value=(120, 120, 124), alpha=al,
               width=1.4, wob=0.8, seed=seed + rr, passes=1)
    body = ellipse_poly(x, y, s, s * 0.7, n=12)
    solid_dot = body
    stroke(d, body + [body[0]], value=(60, 60, 64), alpha=200, width=2.0,
           wob=0.5, seed=seed, passes=1)
    return solid_dot


def _torso_seat(ly, cx, y_sh, w, y_hip, seed):
    """앉은 사람 상체: 어깨→엉덩이 사다리꼴 + 앞솔기 + 주름. 곧은 상체."""
    d = ly.d
    flare = w * 0.14
    poly = [(cx - w, y_sh), (cx + w, y_sh),
            (cx + w + flare, y_hip), (cx - w - flare, y_hip)]
    solid(ly, [poly])
    hatch(d, [poly], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=seed, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(poly, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=seed + 1)
    stroke(d, [(cx, y_sh + 12), (cx, y_hip)], value=(90, 90, 94), alpha=130,
           width=1.8, wob=0.8, seed=seed + 2, passes=1)
    for (fx0, fy0, fx1, fy1) in (
            (cx - w + 14, y_sh + 60, cx - w - 4, y_hip - 12),
            (cx + w - 14, y_sh + 60, cx + w + 4, y_hip - 12)):
        stroke(d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                           (fx1, fy1)], 6), value=(100, 100, 104), alpha=120,
               width=1.6, wob=0.8, seed=seed + 3 + int(fx0), passes=1)


def _legs_bench(ly, cx, y_hip, knee_x, y_ground, seed, facing=1):
    """벤치에 앉은 다리: 허벅지(수평)→무릎→정강이(수직)→구두.
    facing=1이면 오른쪽, -1이면 왼쪽을 향한다."""
    d = ly.d
    f = facing
    hip_x = cx + f * 10
    # 허벅지 (두 다리, 앞뒤로 살짝 어긋나게)
    for off in (0, 24):
        thigh = [(hip_x - f * 8, y_hip + off), (knee_x, y_hip - 6 + off),
                 (knee_x, y_hip + 26 + off), (hip_x - f * 8, y_hip + 30 + off)]
        solid(ly, [thigh])
        hatch(d, [thigh], angle=70, spacing=9, value=(120, 120, 124),
              alpha=70, seed=seed + off, dash=(12, 26, 6), width=1.4)
        stroke(d, thigh + [thigh[0]], value=(44, 44, 48), alpha=215,
               width=2.6, wob=1.2, seed=seed + 1 + off)
    # 정강이 + 구두
    for off in (0, 26):
        kx = knee_x + off * f
        shin = [(kx - 16, y_hip + 8 + off), (kx + 16, y_hip + 8 + off),
                (kx + 14, y_ground - 28), (kx - 18, y_ground - 28)]
        solid(ly, [shin])
        stroke(d, shin + [shin[0]], value=(44, 44, 48), alpha=215,
               width=2.6, wob=1.2, seed=seed + 10 + off)
        shoe = [(kx - 20, y_ground - 28), (kx + f * 34, y_ground - 28),
                (kx + f * 40, y_ground - 6), (kx - 20, y_ground - 6)]
        solid(ly, [shoe])
        stroke(d, shoe + [shoe[0]], value=(42, 42, 46), alpha=220,
               width=2.6, wob=1.0, seed=seed + 20 + off)
    sh = ellipse_poly(knee_x + f * 10, y_ground + 6, 110, 11, n=20)
    hatch(d, [sh], angle=-40, spacing=6, value=(110, 110, 114), alpha=70,
          seed=seed + 30, dash=(10, 22, 6), width=1.4)


def _legs_crossed(ly, cx, y_hip, y_ground, seed):
    """가부좌: 넓게 퍼진 무릎 + 겹친 정강이 + 양쪽 발."""
    d = ly.d
    lap = [(cx - 150, y_hip + 26), (cx - 120, y_hip - 6), (cx + 120, y_hip - 6),
           (cx + 150, y_hip + 26), (cx + 110, y_hip + 58), (cx - 110, y_hip + 58)]
    solid(ly, [lap])
    hatch(d, [lap], angle=70, spacing=10, value=(120, 120, 124), alpha=70,
          seed=seed, dash=(12, 26, 6), width=1.4)
    stroke(d, catmull(lap, 8), value=(44, 44, 48), alpha=215, width=2.8,
           wob=1.4, seed=seed + 1)
    # 겹친 정강이 선 2개
    stroke(d, catmull([(cx - 130, y_hip + 30), (cx - 20, y_hip + 46),
                       (cx + 110, y_hip + 20)], 6), value=(70, 70, 74),
           alpha=170, width=2.2, wob=1.0, seed=seed + 2, passes=1)
    stroke(d, catmull([(cx + 130, y_hip + 30), (cx + 10, y_hip + 48),
                       (cx - 110, y_hip + 24)], 6), value=(80, 80, 84),
           alpha=150, width=2.0, wob=1.0, seed=seed + 3, passes=1)
    # 양쪽 발 (버선/양말 끝)
    for (fx, fdir) in ((cx - 152, -1), (cx + 152, 1)):
        foot = [(fx, y_hip + 18), (fx + fdir * 34, y_hip + 10),
                (fx + fdir * 40, y_hip + 32), (fx, y_hip + 36)]
        solid(ly, [foot])
        stroke(d, foot + [foot[0]], value=(48, 48, 52), alpha=205,
               width=2.2, wob=1.0, seed=seed + 4 + int(fx))
    sh = ellipse_poly(cx, y_ground + 6, 170, 13, n=22)
    hatch(d, [sh], angle=-40, spacing=6, value=(110, 110, 114), alpha=70,
          seed=seed + 5, dash=(10, 22, 6), width=1.4)


def _knit_hat(ly, cx, cy, r, seed):
    """털모자: 돔 + 접은 챙 + 방울."""
    d = ly.d
    dome = [(cx - r, cy + 6), (cx - r * 0.92, cy - r * 0.55),
            (cx - r * 0.5, cy - r * 0.95), (cx, cy - r),
            (cx + r * 0.5, cy - r * 0.95), (cx + r * 0.92, cy - r * 0.55),
            (cx + r, cy + 6)]
    solid(ly, [dome])
    hatch(d, [dome], angle=80, spacing=6, value=(90, 90, 94), alpha=110,
          seed=seed, dash=(10, 20, 6), width=1.6)
    stroke(d, catmull(dome, 8), value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 1)
    for k in range(5):
        x0 = cx - r * 0.7 + k * r * 0.35
        stroke(d, [(x0, cy - r * 0.75), (x0 + 4, cy + 4)], value=(80, 80, 84),
               alpha=130, width=1.5, wob=0.7, seed=seed + 2 + k, passes=1)
    brim = [(cx - r - 6, cy + 2), (cx + r + 6, cy + 2), (cx + r + 6, cy + 26),
            (cx - r - 6, cy + 26)]
    solid(ly, [brim])
    stroke(d, brim + [brim[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 10)
    for k in range(7):
        x0 = cx - r + k * (2 * r / 6)
        stroke(d, [(x0, cy + 4), (x0, cy + 24)], value=(90, 90, 94),
               alpha=140, width=1.4, wob=0.5, seed=seed + 11 + k, passes=1)
    pom = ellipse_poly(cx, cy - r - 8, 11, 11, n=14)
    stroke(d, pom + [pom[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=0.8, seed=seed + 20, passes=1)


# ------------------------------------------------------------------ 51 ----
def _build_d_cherry(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(5101)
    dl.sky_day(bg, 5100, bottom=700)
    dl.sun(bg, 1060, 150, 46, 5105)
    # 멀리 낮은 언덕 + 지평선
    hill = [(0, 700), (300, 668), (700, 690), (1100, 664), (1500, 688), (1920, 672),
            (1920, 1080), (0, 1080)]
    solid(bg, [hill])
    hatch(d, [hill], angle=-40, spacing=16, value=(150, 150, 154), alpha=40,
          seed=5110, dash=(18, 40, 10), width=1.4)
    stroke(d, catmull(hill[:6], 8), value=(120, 120, 124), alpha=90, width=1.6,
           wob=1.4, seed=5111)
    dl.ground_hatch(bg, 880, 5112, alpha=45)
    # 벚꽃잎 흩날림 (말풍선 타원 안은 비운다)
    for i in range(26):
        px = rnd.uniform(80, 1840)
        py = rnd.uniform(90, 820)
        if ((px - 480) / 430) ** 2 + ((py - 210) / 200) ** 2 < 1.0:
            continue
        _petal(d, px, py, rnd.uniform(9, 15), 5120 + i)
    # 벚나무: 오른쪽 큰 나무 (prop) + 가지
    dl.tree_big(prop, 1560, 920, 660, 5130)
    for (bx0, by0, bx1, by1) in ((1560, 640, 1400, 480), (1560, 640, 1700, 460),
                                 (1560, 620, 1560, 420), (1480, 560, 1330, 430)):
        stroke(prop.d, catmull([(bx0, by0), ((bx0 + bx1) // 2, (by0 + by1) // 2 - 20),
                                (bx1, by1)], 6), value=(46, 46, 50), alpha=205,
               width=2.6, wob=1.2, seed=5135 + bx1, passes=1)
        stroke(prop.d, [(bx1, by1), (bx1 + 30, by1 - 40)], value=(60, 60, 64),
               alpha=170, width=2.0, wob=0.8, seed=5136 + bx1, passes=1)
    # 수관에 꽃잎 점 + 꽃송이 뭉치
    for i in range(34):
        px = rnd.uniform(1230, 1890)
        py = rnd.uniform(120, 480)
        if ((px - 1560) / 330) ** 2 + ((py - 300) / 190) ** 2 > 1.0:
            continue
        _petal(prop.d, px, py, rnd.uniform(7, 12), 5140 + i)
    # 떨어진 꽃잎 무더기 (나무 아래)
    for i in range(16):
        px = rnd.uniform(1330, 1820)
        py = rnd.uniform(900, 1010)
        _petal(prop.d, px, py, rnd.uniform(7, 11), 5160 + i)
    # 잔디 포기
    for (gx, gy, gs) in ((300, 930, 1.0), (620, 960, 0.9), (1020, 950, 1.0),
                         (1180, 1000, 0.8), (1860, 960, 0.9)):
        dl.grass_tuft(bg, gx, gy, gs, 5180 + gx)
    # ---- 앉은 사람: 나무 아래 가부좌, 뒷모습, 위를 올려다봄 ----
    cx, y_hip = 780, 700
    _legs_crossed(legs, cx, y_hip, 900, 5190)
    _torso_seat(torso, cx, 540, 78, y_hip, 5200)
    dl.neck_collar(head, cx, 512, 5205, collar=False)
    stroke(head.d, [(cx - 26, 540), (cx, 562), (cx + 26, 540)],
           value=(60, 60, 64), alpha=180, width=2.0, wob=0.8, seed=5206, passes=1)
    dl.hair_back(head, cx, 462, 52, 5210)
    # 왼팔: 무릎 위에 늘어짐
    dl.arm_down(arm, (cx - 74, 552), (cx - 138, 700), 5220)
    # 오른팔: 위로 뻗어 꽃잎을 받으려 함 (팔통을 두 겹으로 두껍게)
    dl.arm_point(arm, (cx + 74, 552), (cx + 146, 484), (cx + 196, 420), 5230)
    stroke(arm.d, catmull([(cx + 74, 566), (cx + 140, 500), (cx + 190, 434)], 6),
           value=(60, 60, 64), alpha=180, width=2.2, wob=1.0, seed=5235, passes=1)
    # 손바닥 위 꽃잎 한 장
    _petal(handprop.d, cx + 202, 412, 11, 5240)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 52 ----
def _build_d_summer_shade(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(5201)
    dl.sky_day(bg, 5200, bottom=620)
    dl.sun(bg, 980, 150, 50, 5205)
    for (gx, gy, gs) in ((240, 170, 12), (420, 120, 10)):
        dl.gull(bg, gx, gy, gs, 5210 + gx)
    dl.cloud_puff(bg, 1560, 140, 150, 42, 5215)
    dl.cloud_puff(bg, 1740, 260, 110, 34, 5216)
    # 집: 왼쪽 벽 + 처마 지붕 (prop)
    wall = [(0, 1080), (0, 300), (700, 300), (700, 1080)]
    solid(prop, [wall])
    hatch(prop.d, [wall], angle=86, spacing=12, value=(150, 150, 154), alpha=45,
          seed=5220, dash=(16, 40, 10), width=1.4)
    stroke(prop.d, [(700, 300), (700, 1080)], value=(70, 70, 74), alpha=170,
           width=2.4, wob=1.2, seed=5221)
    # 왼쪽 벽에 미닫이문(쇼지) 격자
    for gx in range(90, 660, 95):
        stroke(prop.d, [(gx, 360), (gx, 830)], value=(90, 90, 94), alpha=140,
               width=1.6, wob=1.0, seed=5222 + gx, passes=1)
    for gy in (440, 560, 680):
        stroke(prop.d, [(60, gy), (690, gy)], value=(90, 90, 94), alpha=140,
               width=1.6, wob=1.0, seed=5223 + gy, passes=1)
    stroke(prop.d, [(60, 360), (690, 360)], value=(70, 70, 74), alpha=170,
           width=2.2, wob=1.0, seed=5224, passes=1)
    # 처마에 매단 풍경 (여름 소품): 고리 + 종 + 종이
    stroke(prop.d, [(1010, 330), (1010, 372)], value=(70, 70, 74), alpha=180,
           width=2.0, wob=0.6, seed=5225, passes=1)
    bell = [(986, 372), (1034, 372), (1028, 402), (992, 402)]
    solid(prop, [bell])
    stroke(prop.d, bell + [bell[0]], value=(52, 52, 56), alpha=205, width=2.2,
           wob=1.0, seed=5226)
    stroke(prop.d, [(1010, 402), (1010, 424)], value=(70, 70, 74), alpha=170,
           width=1.8, wob=0.6, seed=5227, passes=1)
    paper = [(996, 424), (1024, 424), (1020, 462), (1000, 462)]
    solid(prop, [paper])
    stroke(prop.d, paper + [paper[0]], value=(80, 80, 84), alpha=170, width=1.8,
           wob=0.8, seed=5228)
    roof = [(0, 300), (1920, 210), (1920, 300), (0, 392)]
    solid(prop, [roof])
    hatch(prop.d, [roof], angle=80, spacing=9, value=(110, 110, 114), alpha=90,
          seed=5222, dash=(10, 22, 6), width=1.5)
    stroke(prop.d, roof + [roof[0]], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.4, seed=5223)
    for k in range(14):
        x0 = 60 + k * 140
        stroke(prop.d, [(x0, 296), (x0 - 14, 388)], value=(90, 90, 94),
               alpha=130, width=1.6, wob=0.8, seed=5224 + k, passes=1)
    # 처마 끝 기둥 2개
    for px in (760, 1880):
        post = [(px, 300), (px + 26, 300), (px + 26, 880), (px, 880)]
        solid(prop, [post])
        stroke(prop.d, post + [post[0]], value=(48, 48, 52), alpha=210,
               width=2.4, wob=1.0, seed=5225 + px)
    # 툇마루(engawa): 나무 마루
    porch = [(700, 830), (1920, 830), (1920, 880), (700, 880)]
    solid(prop, [porch])
    hatch(prop.d, [porch], angle=4, spacing=8, value=(126, 126, 130), alpha=75,
          seed=5230, dash=(18, 40, 12), width=1.4)
    stroke(prop.d, porch + [porch[0]], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.2, seed=5231)
    for k in range(9):
        x0 = 760 + k * 140
        stroke(prop.d, [(x0, 832), (x0, 878)], value=(90, 90, 94), alpha=140,
               width=1.5, wob=0.6, seed=5232 + k, passes=1)
    # 마당: 돌길 + 풀
    dl.ground_hatch(bg, 880, 5235, alpha=45)
    for (sx, sy) in ((820, 960), (980, 1010), (1160, 950), (1340, 1000)):
        stone = ellipse_poly(sx, sy, 70, 22, n=18)
        solid(bg, [stone])
        stroke(d, stone + [stone[0]], value=(90, 90, 94), alpha=150, width=1.8,
               wob=1.2, seed=5236 + sx, passes=1)
    for (gx, gy, gs) in ((420, 950, 1.0), (560, 1010, 0.9), (1700, 980, 0.9)):
        dl.grass_tuft(bg, gx, gy, gs, 5240 + gx)
    # 발치에 놓인 부채 하나 (접은 부채)
    # 마루 위 낮은 탁자 + 냉차 잔 (사람 왼쪽)
    table = [(900, 780), (1060, 780), (1060, 800), (900, 800)]
    solid(prop, [table])
    stroke(prop.d, table + [table[0]], value=(46, 46, 50), alpha=215, width=2.4,
           wob=1.0, seed=5245)
    stroke(prop.d, [(920, 800), (916, 830)], value=(48, 48, 52), alpha=200,
           width=2.2, wob=1.0, seed=5246, passes=1)
    stroke(prop.d, [(1040, 800), (1044, 830)], value=(48, 48, 52), alpha=200,
           width=2.2, wob=1.0, seed=5247, passes=1)
    cup = [(962, 748), (998, 748), (994, 780), (966, 780)]
    solid(prop, [cup])
    stroke(prop.d, cup + [cup[0]], value=(52, 52, 56), alpha=205, width=2.2,
           wob=1.0, seed=5248)
    stroke(prop.d, [(998, 756), (1012, 756), (1010, 772), (997, 772)],
           value=(80, 80, 84), alpha=160, width=1.7, wob=0.6, seed=5249, passes=1)
    for (sx0, sy0, sx1, sy1) in ((972, 744, 968, 726), (982, 742, 982, 722),
                                 (992, 744, 996, 726)):
        stroke(prop.d, catmull([(sx0, sy0), ((sx0 + sx1) // 2, (sy0 + sy1) // 2),
                                (sx1, sy1)], 4), value=(110, 110, 114), alpha=130,
               width=1.5, wob=0.8, seed=5250 + sx0, passes=1)
    # ---- 앉은 사람: 마루 끝에 앉아 부채 부침, 옆모습(오른쪽을 봄) ----
    cx, y_hip = 1250, 740
    _legs_crossed(legs, cx, y_hip, 830, 5250)
    _torso_seat(torso, cx, 580, 80, y_hip, 5260)
    dl.neck_collar(head, cx, 552, 5265, collar=False)
    stroke(head.d, [(cx - 26, 580), (cx, 602), (cx + 26, 580)],
           value=(60, 60, 64), alpha=180, width=2.0, wob=0.8, seed=5266, passes=1)
    dl.head_profile(head, cx, 502, 52, 5270, facing=1)
    # 왼팔: 무릎 위에
    dl.arm_down(arm, (cx - 76, 592), (cx - 140, 736), 5280)
    # 오른팔: 부채를 들고 얼굴 앞에서 부침
    dl.arm_tube(arm, [(cx + 74, 596), (cx + 130, 580), (cx + 168, 556)],
                [(cx + 96, 616), (cx + 150, 600), (cx + 186, 578)], 5290)
    # 접부채: 반원 + 살대
    fx, fy = cx + 196, 540
    fan = blob(fx, fy, 58, 46, bumps=5, seed=5295, amp=0.10)
    solid(handprop, [fan])
    stroke(handprop.d, fan + [fan[0]], value=(48, 48, 52), alpha=210,
           width=2.4, wob=1.2, seed=5296)
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.30
        stroke(handprop.d, [(fx, fy + 18), (fx + math.cos(a) * 56, fy + math.sin(a) * 44)],
               value=(80, 80, 84), alpha=160, width=1.6, wob=0.6,
               seed=5297 + k, passes=1)
    stroke(handprop.d, [(fx - 6, fy + 18), (fx - 10, fy + 44)],
           value=(48, 48, 52), alpha=200, width=2.4, wob=0.6, seed=5304, passes=1)
    # 부채 바람: 얼굴 앞에 곡선 3개
    for (wy, wal) in ((470, 150), (510, 120), (550, 90)):
        arc = catmull([(cx + 210, wy), (cx + 260, wy - 8), (cx + 310, wy + 4)], 5)
        stroke(handprop.d, arc, value=(110, 110, 114), alpha=wal, width=1.7,
               wob=1.0, seed=5305 + wy, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 53 ----
def _build_d_autumn_leaves(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(5301)
    dl.sky_day(bg, 5300, bottom=660)
    dl.cloud_puff(bg, 1620, 130, 150, 40, 5305)
    dl.cloud_puff(bg, 1820, 250, 100, 32, 5306)
    for (gx, gy, gs) in ((1560, 190, 12), (1720, 150, 10)):
        dl.gull(bg, gx, gy, gs, 5310 + gx)
    # 단풍나무: 왼쪽 큰 나무 (prop)
    dl.tree_big(prop, 330, 920, 560, 5315)
    for (bx0, by0, bx1, by1) in ((330, 650, 190, 480), (330, 650, 480, 470),
                                 (330, 630, 330, 420)):
        stroke(prop.d, catmull([(bx0, by0), ((bx0 + bx1) // 2, (by0 + by1) // 2 - 20),
                                (bx1, by1)], 6), value=(46, 46, 50), alpha=205,
               width=2.6, wob=1.2, seed=5320 + bx1, passes=1)
    # 수관에 단풍잎 점
    for i in range(30):
        px = rnd.uniform(60, 620)
        py = rnd.uniform(220, 500)
        if ((px - 330) / 280) ** 2 + ((py - 350) / 170) ** 2 > 1.0:
            continue
        _leaf(prop.d, px, py, rnd.uniform(8, 13), 5330 + i, rot=rnd.uniform(0, 3))
    # 낙엽 흩날림 (말풍선 안은 비운다)
    for i in range(22):
        px = rnd.uniform(80, 1840)
        py = rnd.uniform(120, 800)
        if ((px - 480) / 430) ** 2 + ((py - 200) / 190) ** 2 < 1.0:
            continue
        _leaf(d, px, py, rnd.uniform(9, 14), 5350 + i, rot=rnd.uniform(0, 3))
    # 벤치: 가운데-오른쪽 (prop)
    dl.bench_wood(prop, 950, 780, 1560, 5370, back=True)
    # 벤치 위에 쌓인 낙엽 무더기
    for i in range(10):
        px = rnd.uniform(1400, 1530)
        py = rnd.uniform(758, 782)
        _leaf(prop.d, px, py, rnd.uniform(8, 12), 5380 + i, rot=rnd.uniform(0, 3))
    # 바닥: 낙엽 더미 + 풀
    dl.ground_hatch(bg, 900, 5390, alpha=45)
    for i in range(26):
        px = rnd.uniform(60, 1860)
        py = rnd.uniform(910, 1030)
        _leaf(d, px, py, rnd.uniform(8, 13), 5400 + i, rot=rnd.uniform(0, 3))
    # 벤치 앞 낙엽 무더기 (타원 뭉치 + 잎)
    pile = ellipse_poly(1250, 950, 210, 34, n=22)
    solid(bg, [pile])
    hatch(d, [pile], angle=-40, spacing=9, value=(120, 120, 124), alpha=65,
          seed=5430, dash=(14, 30, 8), width=1.4)
    stroke(d, pile + [pile[0]], value=(90, 90, 94), alpha=150, width=1.8,
           wob=1.4, seed=5431, passes=1)
    for i in range(8):
        px = rnd.uniform(1080, 1420)
        py = rnd.uniform(928, 962)
        _leaf(d, px, py, rnd.uniform(8, 12), 5440 + i, rot=rnd.uniform(0, 3))
    for (gx, gy, gs) in ((180, 980, 1.0), (700, 1010, 0.9), (1800, 960, 0.9)):
        dl.grass_tuft(bg, gx, gy, gs, 5450 + gx)
    # ---- 앉은 사람: 벤치 왼쪽 끝, 옆모습(오른쪽을 봄), 목도리 ----
    cx, y_seat = 1080, 780
    _torso_seat(torso, cx, 560, 78, y_seat - 20, 5460)
    dl.neck_collar(head, cx, 532, 5465, collar=False)
    dl.head_profile(head, cx, 482, 52, 5470, facing=1)
    # 목도리: 목에 감고 뒤(왼쪽)로 살짝 날림
    dl.scarf(arm, cx, 540, 5475, direction=1)
    # 왼팔: 벤치 등받이에 기대듯 뒤로
    dl.arm_tube(arm, [(cx - 74, 572), (cx - 130, 600), (cx - 168, 640)],
                [(cx - 54, 592), (cx - 108, 622), (cx - 146, 660)], 5480)
    # 오른팔: 무릎 위에, 손에 낙엽 한 장
    dl.arm_down(arm, (cx + 74, 572), (cx + 128, 724), 5490)
    _leaf(handprop.d, cx + 132, 742, 13, 5500, rot=0.6)
    _legs_bench(legs, cx, y_seat - 40, cx + 165, 950, 5510, facing=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 54 ----
def _build_d_winter_coat(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(5401)
    dl.sky_day(bg, 5400, bottom=660)
    # 눈 내림 (말풍선 안은 비운다 — 말풍선이 오른쪽 위)
    for i in range(46):
        px = rnd.uniform(60, 1860)
        py = rnd.uniform(40, 900)
        if ((px - 1420) / 450) ** 2 + ((py - 230) / 210) ** 2 < 1.0:
            continue
        _snowflake(d, px, py, rnd.uniform(5, 9), 5410 + i)
    # 눈 덮인 바닥 + 발자국
    snow = [(0, 1080), (0, 900), (200, 884), (600, 900), (1000, 884), (1400, 900),
            (1920, 886), (1920, 1080)]
    solid(bg, [snow])
    hatch(d, [snow], angle=3, spacing=30, value=(150, 150, 154), alpha=45,
          seed=5450, dash=(16, 40, 12), width=1.4)
    stroke(d, catmull(snow[1:-1], 8), value=(120, 120, 124), alpha=90, width=1.6,
           wob=1.4, seed=5451)
    for (fx0, fy0) in ((300, 960), (380, 990), (470, 960), (1560, 980), (1650, 950)):
        fp = ellipse_poly(fx0, fy0, 16, 9, n=12)
        stroke(d, fp + [fp[0]], value=(110, 110, 114), alpha=130, width=1.5,
               wob=0.8, seed=5452 + fx0, passes=1)
    # 앙상한 나무: 오른쪽, 눈 쌓인 가지 (prop)
    for (bx0, by0, bx1, by1) in ((1620, 900, 1620, 420), (1620, 700, 1480, 520),
                                 (1620, 700, 1760, 540), (1620, 560, 1540, 400),
                                 (1620, 560, 1700, 410), (1480, 520, 1420, 430),
                                 (1760, 540, 1820, 440)):
        stroke(prop.d, catmull([(bx0, by0), ((bx0 + bx1) // 2, (by0 + by1) // 2),
                                (bx1, by1)], 6), value=(46, 46, 50), alpha=210,
               width=2.6, wob=1.2, seed=5460 + bx1, passes=1)
    # 가지 위 눈: 가지 방향을 따라 짧게
    for (sx0, sy0, sx1, sy1) in ((1520, 640, 1580, 580), (1660, 650, 1720, 590),
                                 (1560, 510, 1600, 450), (1640, 515, 1680, 455),
                                 (1435, 500, 1465, 450), (1775, 515, 1805, 465)):
        stroke(prop.d, [(sx0, sy0), (sx1, sy1)], value=(110, 110, 114),
               alpha=150, width=3.2, wob=0.8, seed=5470 + sx0, passes=1)
    # 벤치: 왼쪽 (prop) + 눈 덮인 등받이·좌판
    dl.bench_wood(prop, 260, 780, 870, 5480, back=True)
    snow_back = [(268, 594), (862, 594), (862, 612), (268, 612)]
    solid(prop, [snow_back])
    stroke(prop.d, snow_back + [snow_back[0]], value=(110, 110, 114), alpha=140,
           width=1.8, wob=1.0, seed=5490)
    snow_seat = [(700, 762), (870, 762), (870, 780), (700, 780)]
    solid(prop, [snow_seat])
    stroke(prop.d, snow_seat + [snow_seat[0]], value=(110, 110, 114), alpha=140,
           width=1.8, wob=1.0, seed=5491)
    # ---- 앉은 사람: 벤치 왼쪽 끝, 두꺼운 코트 + 털모자 + 목도리 ----
    cx, y_seat = 520, 780
    # 긴 코트 (앉은 자세용: 어깨→무릎까지)
    dl.coat_long(torso, cx - 85, 560, cx + 85, y_seat + 10, 5500, belt=True)
    dl.neck_collar(head, cx, 532, 5510, collar=False)
    dl.hair_back(head, cx, 498, 50, 5512)
    _knit_hat(head, cx, 482, 54, 5515)
    dl.scarf(arm, cx, 542, 5520, direction=1)
    # 왼팔: 코트 옆으로
    dl.arm_down(arm, (cx - 80, 572), (cx - 132, 730), 5530)
    # 오른팔: 무릎 위에, 장갑 낀 손
    dl.arm_down(arm, (cx + 80, 572), (cx + 130, 726), 5540)
    # 어깨·모자 위 눈
    for (sx, sy, sl) in ((cx - 60, 566, 40), (cx + 30, 562, 46), (cx - 20, 428, 34)):
        stroke(head.d if sy < 500 else torso.d, [(sx, sy), (sx + sl, sy + 4)],
               value=(110, 110, 114), alpha=150, width=2.6, wob=0.8,
               seed=5550 + sx, passes=1)
    _legs_bench(legs, cx, y_seat - 40, cx + 165, 950, 5560, facing=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 55 ----
def _build_d_fog(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(5501)
    # 안개 낀 하늘: 옅은 해칭만, 지평선은 흐릿하게
    hatch(d, [[(0, 0), (1920, 0), (1920, 700), (0, 700)]], angle=-40, spacing=20,
          value=(155, 155, 159), alpha=30, seed=5500, dash=(20, 44, 12), width=1.3)
    # 멀리 흐릿한 나무 실루엣 2그루 (옅게)
    for (tx, th, tal) in ((250, 300, 90), (1720, 260, 80)):
        trunk = [(tx - 14, 700), (tx - 8, 700 - th * 0.5), (tx + 8, 700 - th * 0.5),
                 (tx + 14, 700)]
        solid(bg, [trunk])
        stroke(d, trunk + [trunk[0]], value=(140, 140, 144), alpha=tal, width=2.0,
               wob=1.2, seed=5505 + tx)
        can = blob(tx, 700 - th * 0.62, 120, 80, bumps=6, seed=5506 + tx, amp=0.12)
        stroke(d, can + [can[0]], value=(140, 140, 144), alpha=tal, width=1.8,
               wob=1.4, seed=5507 + tx, passes=1)
    # 안개 띠 3개: 가로로 흐르는 옅은 해칭 밴드
    for (fy0, fy1, fal) in ((470, 560, 55), (600, 700, 70), (740, 830, 85)):
        band = [(0, fy0), (1920, fy0), (1920, fy1), (0, fy1)]
        hatch(d, [band], angle=2, spacing=10, value=(150, 150, 154), alpha=fal,
              seed=5510 + fy0, dash=(30, 60, 20), width=1.5)
        stroke(d, [(0, fy0 + 8), (1920, fy0 + 8)], value=(150, 150, 154),
               alpha=fal - 10, width=1.5, wob=2.0, seed=5511 + fy0, passes=1)
        stroke(d, [(0, fy1 - 6), (1920, fy1 - 6)], value=(150, 150, 154),
               alpha=fal - 10, width=1.5, wob=2.0, seed=5512 + fy0, passes=1)
    # 바닥: 풀잎만 희미하게
    dl.ground_hatch(bg, 900, 5520, alpha=35)
    for (gx, gy, gs) in ((300, 960, 0.9), (700, 1000, 0.8), (1500, 970, 0.9),
                         (1750, 1010, 0.8)):
        dl.grass_tuft(bg, gx, gy, gs, 5525 + gx)
    # ---- 서 있는 사람: 들판 한가운데 뒷모습, 긴 코트 ----
    cx = 1150
    dl.legs_boots(legs, cx, 782, 950, 5530)
    dl.coat_long(torso, cx - 82, 560, cx + 82, 790, 5540, belt=True)
    dl.neck_collar(head, cx, 505, 5550, collar=True)
    dl.hair_back(head, cx, 468, 52, 5560)
    # 왼팔: 옆으로 늘어짐
    dl.arm_down(arm, (cx - 78, 572), (cx - 128, 730), 5570)
    # 오른팔: 앞을 더듬듯 살짝 들어 올림 (안개 속)
    dl.arm_tube(arm, [(cx + 78, 572), (cx + 140, 620), (cx + 186, 668)],
                [(cx + 98, 592), (cx + 158, 638), (cx + 200, 688)], 5580)
    stroke(arm.d, catmull([(cx + 88, 582), (cx + 149, 629), (cx + 193, 678)], 6),
           value=(60, 60, 64), alpha=180, width=2.2, wob=1.0, seed=5585, passes=1)
    hand = [(cx + 182, 660), (cx + 208, 652), (cx + 218, 672), (cx + 196, 682)]
    solid(arm, [hand])
    stroke(arm.d, hand + [hand[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=5590)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 56 ----
def _build_d_wind(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(5601)
    dl.sky_day(bg, 5600, bottom=640)
    # 빠르게 흐르는 구름 (가로로 찢긴 형태)
    for (ccx, ccy, clen) in ((400, 160, 260), (900, 110, 200), (1500, 200, 300)):
        for k in range(3):
            stroke(d, [(ccx - clen // 2, ccy + k * 16), (ccx + clen // 2, ccy + k * 16 - 6)],
                   value=(120, 120, 124), alpha=120 - k * 25, width=2.0,
                   wob=2.0, seed=5605 + ccx + k, passes=1)
    # 바람 선: 휘어진 가로 획 여러 개
    for (wy, wl, wal) in ((300, 500, 130), (380, 420, 110), (520, 600, 140),
                          (620, 380, 100), (240, 350, 110)):
        wx = rnd.uniform(100, 1400)
        arc = catmull([(wx, wy), (wx + wl * 0.4, wy - 14), (wx + wl, wy + 6)], 6)
        stroke(d, arc, value=(110, 110, 114), alpha=wal, width=1.8, wob=1.4,
               seed=5610 + int(wy), passes=1)
    for (gx, gy, gs) in ((300, 180, 13), (520, 240, 11), (1300, 150, 12)):
        dl.gull(bg, gx, gy, gs, 5620 + gx)
    # 언덕: 왼쪽 낮고 오른쪽으로 오르는 능선
    hill = [(0, 1080), (0, 940), (300, 910), (700, 880), (1100, 840), (1500, 800),
            (1920, 780), (1920, 1080)]
    solid(bg, [hill])
    hatch(d, [hill], angle=-40, spacing=16, value=(150, 150, 154), alpha=40,
          seed=5630, dash=(18, 40, 10), width=1.4)
    stroke(d, catmull(hill[1:-1], 8), value=(110, 110, 124), alpha=110, width=2.0,
           wob=1.6, seed=5631)
    # 바람에 눕는 풀
    for (gx, gy, gs) in ((200, 980, 1.0), (500, 950, 0.9), (900, 910, 1.0),
                         (1300, 880, 0.9), (1700, 830, 1.0)):
        for k in range(5):
            a = -math.pi / 2 + (k - 2) * 0.30 + 0.55  # 오른쪽으로 눕힘
            ln = (30 + 8 * (2 - abs(k - 2))) * gs
            stroke(d, [(gx, gy), (gx + ln * math.cos(a) * 0.6, gy + ln * math.sin(a))],
                   value=(72, 72, 76), alpha=170, width=1.5, wob=1.0,
                   seed=5640 + gx * 10 + k, passes=1, step=5)
    # 멀리 작은 나무 한 그루 (바람에 기울어짐)
    stroke(d, catmull([(1760, 800), (1770, 700), (1800, 620)], 6),
           value=(70, 70, 74), alpha=170, width=2.4, wob=1.2, seed=5650)
    tc = blob(1810, 580, 90, 60, bumps=6, seed=5651, amp=0.12)
    stroke(d, tc + [tc[0]], value=(90, 90, 94), alpha=160, width=2.0,
           wob=1.4, seed=5652, passes=1)
    # ---- 서 있는 사람: 언덕 위, 코트 자락·목도리·머리카락이 오른쪽으로 날림 ----
    cx = 700
    dl.legs_boots(legs, cx, 782, 950, 5660)
    # 코트: 오른쪽 자락이 바람에 들림 (비대칭 밑단)
    coat = [(cx - 82, 560), (cx + 82, 560), (cx + 96, 660), (cx + 150, 770),
            (cx + 120, 800), (cx - 92, 800), (cx - 88, 660)]
    solid(torso, [coat])
    hatch(torso.d, [coat], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=5670, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(coat, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=5671)
    for (fx0, fy0, fx1, fy1) in ((cx - 60, 680, cx - 70, 780), (cx + 20, 680, cx + 60, 770),
                                 (cx + 60, 670, cx + 110, 750)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                                 (fx1, fy1)], 6), value=(100, 100, 104), alpha=120,
               width=1.6, wob=0.8, seed=5672 + fx0, passes=1)
    belt = [(cx - 88, 652), (cx + 90, 652), (cx + 92, 670), (cx - 88, 670)]
    solid(torso, [belt])
    stroke(torso.d, belt + [belt[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=5675)
    dl.neck_collar(head, cx, 505, 5680, collar=True)
    dl.hair_back(head, cx, 470, 52, 5690)
    # 바람에 날리는 머리카락 가닥 (오른쪽으로)
    for k in range(5):
        y0 = 420 + k * 14
        strand = catmull([(cx + 40, y0), (cx + 80, y0 - 6), (cx + 120, y0 + 4),
                          (cx + 150, y0 + 14)], 6)
        stroke(head.d, strand, value=(70, 70, 74), alpha=160, width=1.8,
               wob=1.0, seed=5695 + k, passes=1)
    # 목도리: 오른쪽으로 길게 날림 (direction=-1이 오른쪽)
    dl.scarf(arm, cx, 542, 5700, direction=-1)
    # 왼팔: 코트를 움켜쥐듯 몸 앞으로
    dl.arm_tube(arm, [(cx - 78, 572), (cx - 110, 640), (cx - 96, 700)],
                [(cx - 58, 592), (cx - 88, 656), (cx - 74, 712)], 5710)
    # 오른팔: 바람을 향해 뻗음
    dl.arm_point(arm, (cx + 78, 572), (cx + 150, 540), (cx + 216, 500), 5720)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 57 ----
def _build_d_rainbow(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(5701)
    dl.sky_day(bg, 5700, bottom=660)
    # 비 갠 뒤 구름: 오른쪽 위 옅은 구름
    dl.cloud_puff(bg, 1750, 130, 140, 38, 5706)
    # 해: 무지개 위 맑은 하늘에
    dl.sun(bg, 1050, 130, 40, 5707, rays=True)
    # 무지개: 3중 아치 (중심 (1300, 920), 반지름 640/570/500)
    ccx, ccy = 1300, 920
    for (brad, bal, bwd) in ((640, 200, 3.4), (570, 170, 3.0), (500, 140, 2.6)):
        arc = []
        for k in range(41):
            a = math.pi * (1 - k / 40)
            arc.append((ccx + brad * math.cos(a), ccy - brad * math.sin(a)))
        stroke(d, arc, value=(70, 70, 74), alpha=bal, width=bwd, wob=1.2,
               seed=5710 + int(brad), passes=1)
        # 아치 사이 옅은 해칭
        arc2 = []
        for k in range(41):
            a = math.pi * (1 - k / 40)
            arc2.append((ccx + (brad - 18) * math.cos(a), ccy - (brad - 18) * math.sin(a)))
        stroke(d, arc2, value=(130, 130, 134), alpha=60, width=1.4, wob=1.0,
               seed=5711 + int(brad), passes=1)
    # 들판: 지평선 + 젖은 땅 + 웅덩이(무지개 반사)
    dl.horizon(bg, 700, 5720, alpha=90)
    dl.ground_hatch(bg, 880, 5721, alpha=45)
    for (gx, gy, gs) in ((200, 950, 1.0), (500, 1010, 0.9), (1500, 960, 1.0),
                         (1800, 1000, 0.9)):
        dl.grass_tuft(bg, gx, gy, gs, 5722 + gx)
    # 웅덩이 2개: 무지개 아치 반사 (작은 아치 선)
    for (px, py, pw) in ((1000, 980, 130), (1500, 1010, 100)):
        pud = ellipse_poly(px, py, pw, 20, n=22)
        solid(bg, [pud])
        stroke(d, pud + [pud[0]], value=(100, 100, 104), alpha=150, width=1.8,
               wob=1.2, seed=5725 + px, passes=1)
        for (ar, aal) in ((pw * 0.55, 120), (pw * 0.35, 100)):
            arc = []
            for k in range(13):
                a = math.pi * (1 - k / 12)
                arc.append((px + ar * math.cos(a), py - ar * 0.55 * math.sin(a)))
            stroke(d, arc, value=(90, 90, 94), alpha=aal, width=1.6, wob=0.8,
                   seed=5726 + px + int(ar), passes=1)
    # 풀잎에 남은 빗방울
    for (dx, dy) in ((420, 920), (760, 980), (1180, 940), (1620, 920)):
        drop = ellipse_poly(dx, dy, 6, 9, n=10)
        stroke(d, drop + [drop[0]], value=(90, 90, 94), alpha=160, width=1.6,
               wob=0.5, seed=5730 + dx, passes=1)
    # ---- 서 있는 사람: 들판 한가운데 뒷모습, 무지개를 올려다보며 가리킴 ----
    cx = 620
    dl.legs_boots(legs, cx, 782, 950, 5740)
    dl.coat_long(torso, cx - 82, 560, cx + 82, 790, 5750, belt=True)
    dl.neck_collar(head, cx, 505, 5760, collar=True)
    dl.hair_back(head, cx, 468, 52, 5770)
    dl.arm_down(arm, (cx - 78, 572), (cx - 128, 730), 5780)
    # 오른팔: 무지개를 향해 들어 올림 (중간선으로 팔통을 두껍게)
    dl.arm_point(arm, (cx + 78, 572), (cx + 150, 490), (cx + 214, 410), 5790)
    stroke(arm.d, catmull([(cx + 88, 582), (cx + 156, 500), (cx + 218, 420)], 6),
           value=(60, 60, 64), alpha=180, width=2.2, wob=1.0, seed=5795, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 58 ----
def _build_d_moon(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(5801)
    dl.sky_night(bg, 5800, bubble=(1420, 230, 400, 180), bottom=660)
    dl.stars(bg, 5810, bubble=(1420, 230, 400, 180), n=55, y_max=580,
             avoid=[(330, 170, 110)])
    dl.moon(bg, 330, 170, 64, 5820)
    for (gx, gy, gs) in ((1500, 180, 13), (1680, 130, 11), (1620, 260, 10)):
        dl.gull(bg, gx, gy, gs, 5830 + gx)
    # 달빛 받는 들판: 지평선 + 달빛 길 (물결 대시)
    dl.horizon(bg, 680, 5840, alpha=90)
    dl.ground_hatch(bg, 880, 5841, alpha=45)
    # 달빛 길: 달 아래 땅에 가로로 늘어진 밝은 대시
    for (ly, ln) in ((740, 60), (770, 90), (800, 70), (830, 100), (860, 60)):
        lx = 330 + rnd.uniform(-110, 110)
        stroke(d, [(lx, ly), (lx + ln, ly - rnd.uniform(0, 3))],
               value=(110, 110, 114), alpha=rnd.randint(90, 150), width=2.0,
               wob=0.8, seed=5850 + int(ly), passes=1, step=5)
    for (gx, gy, gs) in ((200, 950, 1.0), (520, 1010, 0.9), (1500, 960, 1.0),
                         (1800, 1000, 0.9)):
        dl.grass_tuft(bg, gx, gy, gs, 5860 + gx)
    # 길가의 작은 돌무더기 + 이정표
    rocks = [(1560, 940), (1580, 910), (1620, 900), (1660, 916), (1670, 940)]
    solid(prop, [rocks])
    stroke(prop.d, catmull(rocks, 6), value=(70, 70, 74), alpha=180, width=2.2,
           wob=1.2, seed=5870)
    post = [(1460, 800), (1476, 800), (1476, 940), (1460, 940)]
    solid(prop, [post])
    stroke(prop.d, post + [post[0]], value=(60, 60, 64), alpha=190, width=2.2,
           wob=1.0, seed=5871)
    sign = [(1420, 740), (1516, 740), (1516, 800), (1420, 800)]
    solid(prop, [sign])
    stroke(prop.d, sign + [sign[0]], value=(56, 56, 60), alpha=200, width=2.4,
           wob=1.0, seed=5872)
    stroke(prop.d, [(1440, 770), (1496, 770)], value=(90, 90, 94), alpha=150,
           width=1.7, wob=0.7, seed=5873, passes=1)
    # ---- 서 있는 사람: 달빛 아래 뒷모습, 긴 그림자 ----
    cx = 900
    # 그림자: 오른쪽으로 길게
    sh = [(cx - 60, 952), (cx + 60, 952), (cx + 420, 1000), (cx + 300, 1000)]
    hatch(legs.d, [sh], angle=-40, spacing=7, value=(120, 120, 124), alpha=70,
           seed=5880, dash=(12, 26, 6), width=1.4)
    stroke(legs.d, sh + [sh[0]], value=(130, 130, 134), alpha=80, width=1.5,
           wob=1.2, seed=5881, passes=1)
    dl.legs_boots(legs, cx, 782, 950, 5890)
    dl.coat_long(torso, cx - 82, 560, cx + 82, 790, 5900, belt=True)
    dl.neck_collar(head, cx, 505, 5910, collar=True)
    dl.hair_back(head, cx, 468, 52, 5920)
    dl.arm_down(arm, (cx - 78, 572), (cx - 128, 730), 5930)
    # 오른팔: 달을 향해 살짝 들어 올림 + 손
    dl.arm_tube(arm, [(cx + 78, 572), (cx + 140, 540), (cx + 186, 500)],
                [(cx + 98, 592), (cx + 158, 560), (cx + 202, 522)], 5940)
    hand = [(cx + 182, 492), (cx + 208, 482), (cx + 222, 496), (cx + 206, 516),
            (cx + 188, 512)]
    solid(arm, [hand])
    stroke(arm.d, hand + [hand[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=5945)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 59 ----
def _build_d_firefly(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(5901)
    dl.sky_night(bg, 5900, bubble=(1400, 230, 400, 180), bottom=620)
    dl.stars(bg, 5910, bubble=(1400, 230, 400, 180), n=40, y_max=500,
             avoid=[(300, 140, 80)])
    # 작은 달 (왼쪽 위, 말풍선 반대편)
    dl.moon(bg, 300, 140, 30, 5920)
    # 풀밭: 키 큰 풀 + 풀잎
    dl.ground_hatch(bg, 860, 5925, alpha=40)
    for (gx, gy, gs) in ((180, 950, 1.2), (420, 1010, 1.1), (900, 980, 1.2),
                         (1300, 1000, 1.1), (1650, 960, 1.2), (1850, 1010, 1.0)):
        dl.grass_tuft(bg, gx, gy, gs, 5930 + gx)
    for (gx, gy, gs) in ((300, 900, 1.0), (700, 880, 0.9), (1150, 890, 1.0),
                         (1500, 880, 0.9)):
        dl.grass_tuft(bg, gx, gy, gs, 5940 + gx)
    # 반딧불 무리 (말풍선 안은 비운다)
    for i in range(22):
        fx = rnd.uniform(150, 1800)
        fy = rnd.uniform(420, 780)
        if ((fx - 1400) / 450) ** 2 + ((fy - 230) / 210) ** 2 < 1.0:
            continue
        _firefly(d, fx, fy, rnd.uniform(4, 7), 5950 + i)
    # 사람 근처 반딧불 3마리 (손끝·얼굴 앞)
    for (fx, fy) in ((980, 640), (1120, 600), (860, 560)):
        _firefly(handprop.d, fx, fy, 6, 5980 + int(fx))
    # ---- 앉은 사람: 풀밭에 앉아 뒤로 기대며 반딧불을 올려다봄 ----
    cx, y_hip = 700, 790
    # 다리: 앞으로 쭉 뻗은 다리 2개 + 발
    for off in (0, 30):
        thigh = [(cx - 10, y_hip + off), (cx + 300, y_hip - 14 + off),
                 (cx + 300, y_hip + 22 + off), (cx - 10, y_hip + 34 + off)]
        solid(legs, [thigh])
        hatch(legs.d, [thigh], angle=70, spacing=9, value=(120, 120, 124),
              alpha=70, seed=6000 + off, dash=(12, 26, 6), width=1.4)
        stroke(legs.d, thigh + [thigh[0]], value=(44, 44, 48), alpha=215,
               width=2.6, wob=1.2, seed=6001 + off)
        shin = [(cx + 290, y_hip - 10 + off), (cx + 580, y_hip - 4 + off),
                (cx + 580, y_hip + 30 + off), (cx + 290, y_hip + 26 + off)]
        solid(legs, [shin])
        stroke(legs.d, shin + [shin[0]], value=(44, 44, 48), alpha=215,
               width=2.6, wob=1.2, seed=6002 + off)
        shoe = [(cx + 570, y_hip - 6 + off), (cx + 630, y_hip - 10 + off),
                (cx + 640, y_hip + 22 + off), (cx + 570, y_hip + 28 + off)]
        solid(legs, [shoe])
        stroke(legs.d, shoe + [shoe[0]], value=(42, 42, 46), alpha=220,
               width=2.6, wob=1.0, seed=6003 + off)
    # 상체: 뒤로 살짝 기댄 곧은 상체
    body = [(cx - 78, 620), (cx + 62, 620), (cx + 96, y_hip), (cx - 110, y_hip)]
    solid(torso, [body])
    hatch(torso.d, [body], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=6010, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(body, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=6011)
    stroke(torso.d, [(cx - 8, 640), (cx - 4, y_hip)], value=(90, 90, 94),
           alpha=130, width=1.8, wob=0.8, seed=6012, passes=1)
    dl.neck_collar(head, cx - 8, 592, 6015, collar=False)
    dl.head_profile(head, cx - 8, 542, 52, 6020, facing=1)
    # 왼팔: 뒤쪽 땅을 짚고 기대기
    dl.arm_tube(arm, [(cx - 74, 632), (cx - 140, 700), (cx - 178, 780)],
                [(cx - 54, 652), (cx - 118, 718), (cx - 156, 792)], 6030)
    # 오른팔: 무릎 위에 늘어짐
    dl.arm_down(arm, (cx + 58, 632), (cx + 130, 770), 6040)
    sh = ellipse_poly(cx + 260, 880, 320, 14, n=24)
    hatch(legs.d, [sh], angle=-40, spacing=6, value=(110, 110, 114), alpha=60,
          seed=6050, dash=(10, 22, 6), width=1.4)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 60 ----
def _build_d_frost(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    rnd = random.Random(6001)
    # 실내: 벽선 + 바닥
    stroke(d, [(60, 620), (1860, 620)], value=(150, 150, 154), alpha=60,
           width=1.4, wob=1.2, seed=6000, passes=1)
    hatch(d, [[(0, 900), (1920, 900), (1920, 1080), (0, 1080)]], angle=3,
          spacing=36, value=(158, 158, 162), alpha=50, seed=6001,
          dash=(14, 40, 26), width=1.4)
    dl.sky_night(bg, 6005, bubble=None, bottom=300)
    # 창문: 오른쪽 큰 창 (prop) — 밖은 눈 내리는 밤
    win = [(1150, 140), (1860, 140), (1860, 720), (1150, 720)]
    solid(prop, [win])
    hatch(prop.d, [win], angle=-40, spacing=9, value=(120, 120, 124), alpha=60,
          seed=6010, dash=(14, 30, 8), width=1.5)
    stroke(prop.d, win + [win[0]], value=(44, 44, 48), alpha=220, width=3.2,
           wob=1.2, seed=6011)
    # 창틀: 십자 + 가운데 창살
    stroke(prop.d, [(1505, 140), (1505, 720)], value=(48, 48, 52), alpha=210,
           width=2.8, wob=1.0, seed=6012)
    stroke(prop.d, [(1150, 430), (1860, 430)], value=(48, 48, 52), alpha=210,
           width=2.8, wob=1.0, seed=6013)
    # 창밖: 달 + 눈송이 + 먼 지붕선
    dl.moon(prop, 1750, 240, 34, 6015)
    for i in range(18):
        px = rnd.uniform(1180, 1830)
        py = rnd.uniform(170, 690)
        _snowflake(prop.d, px, py, rnd.uniform(4, 7), 6020 + i)
    stroke(prop.d, [(1180, 660), (1400, 620), (1620, 650), (1830, 625)],
           value=(110, 110, 114), alpha=130, width=2.0, wob=1.4, seed=6040, passes=1)
    # 서리 결정: 창 모서리에서 자라는 나뭇가지무늬 (4개 모서리)
    for (ox, oy, sdx, sdy) in ((1150, 140, 1, 1), (1860, 140, -1, 1),
                               (1150, 720, 1, -1), (1860, 720, -1, -1)):
        for k in range(4):
            bx = ox + sdx * (40 + k * 46)
            by = oy + sdy * (30 + k * 34)
            stroke(prop.d, [(ox + sdx * k * 30, oy + sdy * k * 22), (bx, by)],
                   value=(100, 100, 104), alpha=150, width=1.8, wob=1.0,
                   seed=6045 + ox + k * 7, passes=1)
            stroke(prop.d, [(bx, by), (bx + sdx * 26, by - sdy * 8)],
                   value=(120, 120, 124), alpha=120, width=1.4, wob=0.8,
                   seed=6046 + ox + k * 7, passes=1)
            stroke(prop.d, [(bx, by), (bx + sdx * 8, by - sdy * 26)],
                   value=(120, 120, 124), alpha=120, width=1.4, wob=0.8,
                   seed=6047 + ox + k * 7, passes=1)
    # 커튼: 창 양쪽
    for (ccx, cdir) in ((1120, -1), (1840, 1)):
        curt = [(ccx - 34, 120), (ccx + 34, 120), (ccx + 26, 740), (ccx - 26, 740)]
        solid(prop, [curt])
        hatch(prop.d, [curt], angle=80, spacing=9, value=(120, 120, 124), alpha=70,
              seed=6050 + ccx, dash=(12, 26, 6), width=1.4)
        stroke(prop.d, curt + [curt[0]], value=(60, 60, 64), alpha=190, width=2.4,
               wob=1.2, seed=6051 + ccx)
        for k in range(4):
            fx = ccx - 20 + k * 13
            stroke(prop.d, [(fx, 130), (fx - 4, 730)], value=(100, 100, 104),
                   alpha=120, width=1.5, wob=0.8, seed=6052 + ccx + k, passes=1)
    # 러그: 창 앞 바닥
    rug = ellipse_poly(1500, 980, 330, 52, n=26)
    solid(bg, [rug])
    hatch(d, [rug], angle=-40, spacing=11, value=(130, 130, 134), alpha=55,
          seed=6060, dash=(14, 30, 8), width=1.4)
    stroke(d, rug + [rug[0]], value=(90, 90, 94), alpha=150, width=1.8,
           wob=1.2, seed=6061, passes=1)
    # 스탠드: 왼쪽, 따뜻한 빛
    stroke(prop.d, [(180, 1080), (180, 640)], value=(48, 48, 52), alpha=210,
           width=2.6, wob=1.2, seed=6065)
    lamp = [(120, 560), (240, 560), (210, 640), (150, 640)]
    solid(prop, [lamp])
    hatch(prop.d, [lamp], angle=62, value=(110, 110, 114), alpha=90, seed=6066,
          spacing=4.0, width=2.0)
    stroke(prop.d, lamp + [lamp[0]], value=(52, 52, 56), alpha=205, width=2.4,
           wob=1.0, seed=6067)
    for (lx, ly) in ((150, 700), (210, 700)):
        stroke(prop.d, [(lx, ly), (lx + 60, ly + 130)], value=(120, 120, 124),
               alpha=70, width=1.6, wob=1.0, seed=6068 + lx, passes=1)
    # ---- 앉은 사람: 의자에 앉아 창밖을 봄, 옆모습(오른쪽) + 따뜻한 찻잔 ----
    cx, y_seat = 700, 780
    # 의자: 등받이 기둥 2개 + 상단 레일 + 좌판 + 다리 (사람 뒤)
    for (px0, px1) in ((cx - 150, cx - 128), (cx - 112, cx - 90)):
        post = [(px0, 590), (px1, 590), (px1, y_seat), (px0, y_seat)]
        solid(prop, [post])
        stroke(prop.d, post + [post[0]], value=(46, 46, 50), alpha=210,
               width=2.4, wob=1.2, seed=6070 + px0)
    rail = [(cx - 150, 580), (cx - 90, 580), (cx - 90, 606), (cx - 150, 606)]
    solid(prop, [rail])
    stroke(prop.d, rail + [rail[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.2, seed=6071)
    stroke(prop.d, [(cx - 150, 680), (cx - 90, 680)], value=(80, 80, 84),
           alpha=160, width=1.8, wob=0.8, seed=6072, passes=1)
    seat = [(cx - 140, y_seat), (cx + 60, y_seat), (cx + 60, y_seat + 26),
            (cx - 140, y_seat + 26)]
    solid(prop, [seat])
    stroke(prop.d, seat + [seat[0]], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.2, seed=6073)
    for (lx0, lx1) in ((cx - 120, cx - 100), (cx + 30, cx + 50)):
        stroke(prop.d, [(lx0, y_seat + 26), (lx0 - 4, y_seat + 140)],
               value=(48, 48, 52), alpha=208, width=2.4, wob=1.4, seed=6074 + lx0)
        stroke(prop.d, [(lx1, y_seat + 26), (lx1 + 4, y_seat + 140)],
               value=(70, 70, 74), alpha=165, width=1.9, wob=1.4, seed=6075 + lx0)
    _torso_seat(torso, cx, 560, 78, y_seat - 20, 6080)
    dl.neck_collar(head, cx, 532, 6085, collar=False)
    dl.head_profile(head, cx, 482, 52, 6090, facing=1)
    # 어깨에 두른 담요 (쇼올)
    shawl = [(cx - 84, 566), (cx + 84, 566), (cx + 96, 640), (cx - 96, 640)]
    solid(torso, [shawl])
    hatch(torso.d, [shawl], angle=70, spacing=8, value=(110, 110, 114), alpha=80,
          seed=6095, dash=(12, 26, 6), width=1.4)
    stroke(torso.d, shawl + [shawl[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=1.0, seed=6096)
    # 왼팔: 무릎 위
    dl.arm_down(arm, (cx - 74, 572), (cx - 128, 724), 6100)
    # 오른팔: 찻잔을 들고 가슴 앞으로
    dl.arm_tube(arm, [(cx + 74, 572), (cx + 130, 600), (cx + 168, 640)],
                [(cx + 96, 592), (cx + 150, 620), (cx + 186, 662)], 6110)
    cup = [(cx + 164, 606), (cx + 204, 606), (cx + 200, 646), (cx + 168, 646)]
    solid(handprop, [cup])
    stroke(handprop.d, cup + [cup[0]], value=(52, 52, 56), alpha=205, width=2.2,
           wob=1.0, seed=6120)
    stroke(handprop.d, [(cx + 204, 614), (cx + 218, 614), (cx + 216, 632),
                        (cx + 203, 632)], value=(80, 80, 84), alpha=160,
           width=1.7, wob=0.6, seed=6121, passes=1)
    # 찻잔 김
    for (sx0, sy0, sx1, sy1) in ((cx + 176, 600, cx + 172, 580),
                                 (cx + 186, 598, cx + 186, 576),
                                 (cx + 196, 600, cx + 200, 580)):
        stroke(handprop.d, catmull([(sx0, sy0), ((sx0 + sx1) // 2, (sy0 + sy1) // 2),
                                    (sx1, sy1)], 4), value=(110, 110, 114),
               alpha=130, width=1.5, wob=0.8, seed=6122 + sx0, passes=1)
    _legs_bench(legs, cx, y_seat - 40, cx + 165, 920, 6130, facing=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS = {
    "d_cherry": _build_d_cherry,
    "d_summer_shade": _build_d_summer_shade,
    "d_autumn_leaves": _build_d_autumn_leaves,
    "d_winter_coat": _build_d_winter_coat,
    "d_fog": _build_d_fog,
    "d_wind": _build_d_wind,
    "d_rainbow": _build_d_rainbow,
    "d_moon": _build_d_moon,
    "d_firefly": _build_d_firefly,
    "d_frost": _build_d_frost,
}

BUBBLE = {
    "cherry": {"bubble": (480.0, 210.0), "rx": 380.0, "ry": 170.0, "head": (780, 462)},
    "summer_shade": {"bubble": (500.0, 230.0), "rx": 380.0, "ry": 180.0, "head": (1250, 502)},
    "autumn_leaves": {"bubble": (480.0, 200.0), "rx": 380.0, "ry": 170.0, "head": (1080, 482)},
    "winter_coat": {"bubble": (1420.0, 230.0), "rx": 400.0, "ry": 180.0, "head": (520, 482)},
    "fog": {"bubble": (480.0, 230.0), "rx": 400.0, "ry": 180.0, "head": (1150, 468)},
    "wind": {"bubble": (1450.0, 230.0), "rx": 400.0, "ry": 180.0, "head": (700, 470)},
    "rainbow": {"bubble": (430.0, 210.0), "rx": 360.0, "ry": 170.0, "head": (620, 468)},
    "moon": {"bubble": (1420.0, 230.0), "rx": 400.0, "ry": 180.0, "head": (900, 468)},
    "firefly": {"bubble": (1400.0, 230.0), "rx": 400.0, "ry": 180.0, "head": (692, 542)},
    "frost": {"bubble": (450.0, 210.0), "rx": 380.0, "ry": 170.0, "head": (700, 482)},
}
