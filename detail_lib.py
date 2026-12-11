#!/usr/bin/env python3
"""세밀 목탄화 스타일 공용 헬퍼 — 100개 씬 다시 그리기용.

등대 데모(demo_lighthouse.py)에서 검증된 기법을 공용화했다.
원본 템플릿(pose_lib.draw_head/draw_torso/draw_legs/draw_arm)은 쓰지 않는다.
모든 헬퍼는 Layer(ly)를 받아 그린다. ly.d가 ImageDraw다.

주의: 헬퍼 안에서 로컬 변수명을 rx/ry로 쓰지 말 것 — 말풍선 인자를 덮는다.
"""
import math
import random

from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid


def _in_bubble(x, y, bubble, margin=1.15):
    """말풍선 타원 안에 있으면 True. bubble=(cx, cy, brx, bry)."""
    if bubble is None:
        return False
    cx, cy, brx, bry = bubble
    return ((x - cx) / (brx * margin)) ** 2 + ((y - cy) / (bry * margin)) ** 2 < 1.0


# ------------------------------------------------------------------ 하늘 ----
def sky_night(ly, seed, bubble=None, bottom=660):
    """밤하늘: 두 방향 교차 해칭 워시 + 위쪽 더 어둡게."""
    d = ly.d
    hatch(d, [[(0, 0), (1920, 0), (1920, bottom), (0, bottom)]], angle=-40, spacing=8,
          value=(120, 120, 124), alpha=70, seed=seed, dash=(16, 34, 8), width=1.6)
    hatch(d, [[(0, 0), (1920, 0), (1920, bottom), (0, bottom)]], angle=55, spacing=12,
          value=(130, 130, 134), alpha=42, seed=seed + 1, dash=(18, 40, 10), width=1.5)
    hatch(d, [[(0, 0), (1920, 0), (1920, 200), (0, 200)]], angle=-40, spacing=6,
          value=(100, 100, 104), alpha=80, seed=seed + 2, dash=(14, 30, 8), width=1.6)


def sky_day(ly, seed, bottom=660):
    """낮 하늘: 옅은 한 방향 해칭만. 밝은 장면용."""
    d = ly.d
    hatch(d, [[(0, 0), (1920, 0), (1920, bottom), (0, bottom)]], angle=-40, spacing=14,
          value=(150, 150, 154), alpha=38, seed=seed, dash=(18, 40, 10), width=1.4)


def stars(ly, seed, bubble=None, n=50, y_max=600, avoid=()):
    """별: 십자/점. 말풍선 타원 안과 avoid 원 안은 비운다.
    avoid=[(x, y, r), ...]."""
    d = ly.d
    rnd = random.Random(seed)
    for i in range(n):
        sx = rnd.uniform(60, 1860)
        sy = rnd.uniform(40, y_max)
        if _in_bubble(sx, sy, bubble):
            continue
        if any(math.hypot(sx - ax, sy - ay) < ar for ax, ay, ar in avoid):
            continue
        r = rnd.uniform(2, 5)
        if rnd.random() < 0.5:
            stroke(d, [(sx - r * 2, sy), (sx + r * 2, sy)], value=(70, 70, 74),
                   alpha=180, width=1.6, wob=0.4, seed=seed + 10 + i, passes=1)
            stroke(d, [(sx, sy - r * 2), (sx, sy + r * 2)], value=(70, 70, 74),
                   alpha=180, width=1.6, wob=0.4, seed=seed + 20 + i, passes=1)
        else:
            dot = ellipse_poly(sx, sy, r, r, n=12)
            stroke(d, dot + [dot[0]], value=(80, 80, 84), alpha=170, width=1.6,
                   wob=0.4, seed=seed + 30 + i, passes=1)


def moon(ly, x, y, r, seed):
    """달: 실루엣 + 후광 2개 + 분화구."""
    d = ly.d
    disc = ellipse_poly(x, y, r, r, n=28)
    solid(ly, [disc])
    stroke(d, disc + [disc[0]], value=(70, 70, 74), alpha=200, width=2.2, wob=0.8, seed=seed)
    for rr, al in ((int(r * 1.38), 70), (int(r * 1.8), 45)):
        halo = ellipse_poly(x, y, rr, rr, n=32)
        stroke(d, halo + [halo[0]], value=(120, 120, 124), alpha=al, width=1.6,
               wob=1.0, seed=seed + 1 + rr, passes=1)
    for (dx, dy, cr) in ((-14, -10, 7), (12, 12, 5), (-2, 18, 4)):
        crat = ellipse_poly(x + dx, y + dy, cr, cr, n=12)
        stroke(d, crat + [crat[0]], value=(110, 110, 114), alpha=120, width=1.4,
               wob=0.5, seed=seed + 2 + int(x + dx), passes=1)


def sun(ly, x, y, r, seed, rays=True):
    """해: 실루엣 + 테두리 + 빛살."""
    d = ly.d
    disc = ellipse_poly(x, y, r, r, n=28)
    solid(ly, [disc])
    stroke(d, disc + [disc[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed)
    if rays:
        for k in range(12):
            a = k * math.pi / 6
            x0, y0 = x + math.cos(a) * (r + 8), y + math.sin(a) * (r + 8)
            x1, y1 = x + math.cos(a) * (r + 26), y + math.sin(a) * (r + 26)
            stroke(d, [(x0, y0), (x1, y1)], value=(110, 110, 114), alpha=130,
                   width=1.6, wob=0.6, seed=seed + 3 + k, passes=1)


def gull(ly, x, y, s, seed):
    """갈매기 한 마리: ^ 모양 두 획."""
    stroke(ly.d, [(x - s, y + 6), (x, y), (x + s, y + 6)], value=(70, 70, 74),
           alpha=180, width=2.0, wob=0.8, seed=seed, passes=1)


def cloud_puff(ly, x, y, rx, ry, seed):
    """구름 한 덩이: blob 윤곽만 옅게."""
    d = ly.d
    q = blob(x, y, rx, ry, bumps=6, seed=seed, amp=0.14)
    stroke(d, q + [q[0]], value=(110, 110, 114), alpha=120, width=1.8, wob=1.4,
           seed=seed + 1, passes=1)


# ------------------------------------------------------------------ 물/땅 ----
def horizon(ly, y, seed, alpha=80):
    stroke(ly.d, [(0, y), (1920, y)], value=(120, 120, 124), alpha=alpha,
           width=1.6, wob=1.2, seed=seed, passes=1)


def waves(ly, seed, rows, x0=60, x1=1240):
    """파도: rows=[(y, 개수)]마다 가로 획을 랜덤 길이로 나열한다."""
    d = ly.d
    rnd = random.Random(seed)
    for yi, nseg in rows:
        x = x0
        for k in range(nseg):
            ln = rnd.uniform(110, 320)
            stroke(d, [(x, yi), (x + ln, yi - rnd.uniform(0, 4))],
                   value=(90, 90, 94), alpha=rnd.randint(100, 175), width=1.8,
                   wob=0.8, seed=seed + yi + k, passes=1, step=5)
            x += ln + rnd.uniform(60, 160)
            if x > x1:
                break


def foam(ly, x, y, seed):
    """포말: 작은 물결 아크."""
    arc = catmull([(x - 34, y + 8), (x - 12, y - 8), (x + 14, y - 6), (x + 36, y + 6)], 6)
    stroke(ly.d, arc, value=(80, 80, 84), alpha=160, width=2.0, wob=0.8,
           seed=seed, passes=1)


def rock_mass(ly, top_pts, seed, y_bottom=1080):
    """앞쪽 바위 덩어리: top_pts=[(x, y), ...]는 들쭉날쭉한 윗변.
    실루엣 + 해칭 + 아랫부분 음영 + 면 나누기 금을 그린다."""
    d = ly.d
    rnd = random.Random(seed)
    poly = [(0, y_bottom)] + list(top_pts) + [(1920, y_bottom)]
    solid(ly, [poly])
    hatch(d, [poly], angle=70, spacing=12, value=(130, 130, 134), alpha=55,
          seed=seed + 1, dash=(16, 34, 8), width=1.5)
    hatch(d, [[(0, 1000), (1920, 1000), (1920, y_bottom), (0, y_bottom)]],
          angle=-40, spacing=9, value=(120, 120, 124), alpha=70, seed=seed + 2,
          dash=(14, 30, 8), width=1.5)
    stroke(d, catmull(poly, 10), value=(40, 40, 44), alpha=225, width=3.2,
           wob=1.6, seed=seed + 3)
    for (px, py) in top_pts[1:-1]:
        stroke(d, [(px, py), (px + rnd.uniform(-30, 30), py + rnd.uniform(60, 110))],
               value=(80, 80, 84), alpha=160, width=2.0, wob=0.8,
               seed=seed + 4 + int(px), passes=1)


def beam(ly, x0, y0, x1, y_top, y_bot, seed):
    """빛줄기 원뿔: (x0, y0)에서 (x1, y_top)~(x1, y_bot)으로.
    옅은 해칭 원뿔 + 가장자리 선 3개."""
    d = ly.d
    cone = [(x0, y0 - 8), (x1, y_top), (x1, y_bot), (x0, y0 + 8)]
    hatch(d, [cone], angle=0, spacing=7, value=(110, 110, 114), alpha=55,
          seed=seed, dash=(14, 30, 8), width=1.4)
    mid_top = (y0 + y_top) / 2
    mid_bot = (y0 + y_bot) / 2
    for (ya, yb, al, wd) in ((y0 - 8, y_top, 200, 3.0), ((y0 + mid_top) / 2 + 4, (y_top + mid_bot) / 2, 165, 2.6),
                             (y0 + 8, y_bot, 140, 2.2)):
        stroke(d, [(x0, ya), (x1, yb)], value=(80, 80, 84), alpha=al, width=wd,
               wob=1.2, seed=seed + 1 + int(ya), passes=1, step=6)


def grass_tuft(ly, x, y, s, seed):
    """풀 포기: 5개 잎."""
    d = ly.d
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.30
        ln = (30 + 8 * (2 - abs(k - 2))) * s
        stroke(d, [(x, y), (x + ln * math.cos(a) * 0.6, y + ln * math.sin(a))],
               value=(72, 72, 76), alpha=170, width=1.5, wob=1.0,
               seed=seed * 10 + k, passes=1, step=5)


def ground_hatch(ly, y0, seed, alpha=50):
    """바닥: 옅은 가로 해칭 + 흩뿌린 짧은 선."""
    d = ly.d
    hatch(d, [[(0, y0), (1920, y0), (1920, 1080), (0, 1080)]], angle=3, spacing=34,
          value=(155, 155, 159), alpha=alpha, seed=seed, dash=(14, 40, 26), width=1.4)
    rnd = random.Random(seed + 1)
    for i in range(80):
        x = rnd.uniform(10, 1910)
        y = rnd.uniform(y0 + 10, 1060)
        ln = rnd.uniform(6, 26)
        stroke(d, [(x, y), (x + ln, y + rnd.uniform(-3, 3))], value=(120, 120, 124),
               alpha=rnd.randint(50, 105), width=1.3, wob=0.8,
               seed=seed + 100 + i, passes=1, step=6)


# ------------------------------------------------------------------ 인물 ----
def hair_back(ly, cx, cy, r, seed, variant=None):
    """뒷모습 머리카락: 매끈한 돔형 + 목덜미까지 내려오는 끝 + 결선.
    (cx, cy)는 머리 중심, r은 반지름.
    variant가 None이면 seed % 3으로 정한다: 0 돔(기본), 1 묶음머리,
    2 짧은 머리(옆이 안으로 모이고 결이 짧다). 코트와 함께 쓰이는
    뒷모습 실루엣이 다 똑같아 보이는 것을 완화한다."""
    d = ly.d
    if variant is None:
        variant = seed % 3
    if variant == 2:
        poly = [(cx - r * 0.78, cy + 5), (cx - r * 0.78, cy - r * 0.42),
                (cx - r * 0.57, cy - r * 0.83), (cx, cy - r),
                (cx + r * 0.57, cy - r * 0.83), (cx + r * 0.78, cy - r * 0.42),
                (cx + r * 0.78, cy + 5), (cx + r * 0.58, cy + r * 0.45),
                (cx + r * 0.42, cy + r * 0.92), (cx - r * 0.42, cy + r * 0.92),
                (cx - r * 0.58, cy + r * 0.45)]
        n_strand = 4
    else:
        poly = [(cx - r * 0.87, cy + 5), (cx - r * 0.87, cy - r * 0.42),
                (cx - r * 0.57, cy - r * 0.83), (cx, cy - r),
                (cx + r * 0.57, cy - r * 0.83), (cx + r * 0.87, cy - r * 0.42),
                (cx + r * 0.87, cy + 5), (cx + r * 0.67, cy + r * 0.72),
                (cx + r * 0.4, cy + r * 0.95), (cx - r * 0.4, cy + r * 0.95),
                (cx - r * 0.67, cy + r * 0.72)]
        n_strand = 6
    solid(ly, [poly])
    hatch(d, [poly], angle=80, spacing=6, value=(70, 70, 74), alpha=120,
          seed=seed, dash=(10, 20, 6), width=1.8)
    stroke(d, catmull(poly, 10), value=(40, 40, 44), alpha=225, width=3.0,
           wob=1.2, seed=seed + 1)
    for k in range(n_strand):
        x0 = cx - r * 0.63 + k * r * (1.26 / max(n_strand - 1, 1))
        strand = catmull([(x0, cy - r * 0.85), (x0 + 6, cy - r * 0.2),
                          (x0 - 3, cy + r * 0.5), (x0 + 4, cy + r * 0.85)], 6)
        stroke(d, strand, value=(80, 80, 84), alpha=130, width=1.6, wob=0.8,
               seed=seed + 2 + k, passes=1)
    if variant == 1:
        # 묶음: 돔 위에 작은 동그란 묶음
        bun = ellipse_poly(cx, cy - r * 1.02, int(r * 0.28), int(r * 0.26), n=18)
        solid(ly, [bun])
        hatch(d, [bun], angle=80, spacing=5, value=(70, 70, 74), alpha=120,
              seed=seed + 8, dash=(8, 16, 5), width=1.6)
        stroke(d, bun + [bun[0]], value=(40, 40, 44), alpha=220, width=2.6,
               wob=1.0, seed=seed + 9)


def neck_collar(ly, cx, y_top, seed, collar=True):
    """목 + (선택) 코트 칼라. y_top은 목 위쪽 y."""
    d = ly.d
    neck = [(cx - 22, y_top), (cx + 22, y_top), (cx + 22, y_top + 37), (cx - 22, y_top + 37)]
    solid(ly, [neck])
    stroke(d, [(cx - 22, y_top), (cx - 22, y_top + 37)], value=(54, 54, 58),
           alpha=195, width=2.2, wob=1.0, seed=seed, passes=1)
    stroke(d, [(cx + 22, y_top), (cx + 22, y_top + 37)], value=(54, 54, 58),
           alpha=195, width=2.2, wob=1.0, seed=seed + 1, passes=1)
    if collar:
        for flap in ([(cx - 40, y_top + 16), (cx, y_top + 4), (cx, y_top + 36), (cx - 46, y_top + 42)],
                     [(cx + 40, y_top + 16), (cx, y_top + 4), (cx, y_top + 36), (cx + 46, y_top + 42)]):
            solid(ly, [flap])
            stroke(d, flap + [flap[0]], value=(48, 48, 52), alpha=205, width=2.2,
                   wob=1.0, seed=seed + 2 + int(flap[0][0]))


def coat_long(ly, x0, y_top, x1, y_bot, seed, belt=True, variant=None):
    """곧게 떨어지는 긴 코트: 등 솔기·주름·벨트·주머니·밑단 트임.
    (x0, y_top)=왼쪽 어깨, (x1, y_bot)=오른쪽 밑단.
    variant가 None이면 seed % 3으로 정한다: 0 벨트형(기본),
    1 더블 브레스트(단추 두 줄), 2 A라인(퍼짐 넓고 요크 솔기).
    서 있는 뒷모습 실루엣이 다 똑같아 보이는 것을 완화한다."""
    d = ly.d
    if variant is None:
        variant = seed % 3
    if variant == 2:
        flare = (x1 - x0) * 0.12
    elif variant == 1:
        flare = (x1 - x0) * 0.04
    else:
        flare = (x1 - x0) * 0.06
    poly = [(x0, y_top), (x1, y_top), (x1 + flare, (y_top + y_bot) / 2),
            (x1 + flare * 1.4, y_bot), (x0 - flare * 1.4, y_bot),
            (x0 - flare, (y_top + y_bot) / 2)]
    solid(ly, [poly])
    hatch(d, [poly], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=seed, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(poly, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=seed + 1)
    cxm = (x0 + x1) // 2
    stroke(d, [(cxm, y_top + 15), (cxm, y_bot)], value=(90, 90, 94), alpha=130,
           width=1.8, wob=0.8, seed=seed + 2, passes=1)
    jit = (seed % 5 - 2) * 3
    for (fx0, fy0, fx1, fy1) in (
            (x0 + 20 + jit, y_top + 115, x0 + 10 + jit, y_bot - 15),
            (x1 - 20 + jit, y_top + 115, x1 + 10 + jit, y_bot - 15),
            (cxm - 28 + jit, y_top + 125, cxm - 36 + jit, y_bot - 10),
            (cxm + 28 + jit, y_top + 125, cxm + 36 + jit, y_bot - 10)):
        stroke(d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2), (fx1, fy1)], 6),
               value=(100, 100, 104), alpha=120, width=1.6, wob=0.8,
               seed=seed + 3 + int(fx0), passes=1)
    if variant == 1:
        # 더블 브레스트: 중심 솔기 양쪽 단추 두 줄
        for by in range(y_top + 100, y_bot - 30, 45):
            for bx in (cxm - 16, cxm + 16):
                btn = ellipse_poly(bx, by, 4, 4, n=10)
                stroke(d, btn + [btn[0]], value=(70, 70, 74), alpha=180,
                       width=1.6, wob=0.5, seed=seed + 14 + by + bx, passes=1)
    elif variant == 2:
        # A라인: 가슴 요크 솔기 + 가슴 주머니
        stroke(d, [(x0 + 6, y_top + 70), (x1 - 6, y_top + 70)], value=(90, 90, 94),
               alpha=140, width=1.8, wob=0.8, seed=seed + 15, passes=1)
        pk = [(x0 + 14, y_top + 86), (x0 + 48, y_top + 86),
              (x0 + 48, y_top + 102), (x0 + 14, y_top + 102)]
        stroke(d, pk + [pk[0]], value=(80, 80, 84), alpha=160, width=1.8,
               wob=0.6, seed=seed + 16, passes=1)
    elif belt:
        by = y_top + (y_bot - y_top) * 0.42
        belt_poly = [(x0 - flare * 0.5, by), (x1 + flare * 0.5, by),
                     (x1 + flare * 0.5, by + 18), (x0 - flare * 0.5, by + 18)]
        solid(ly, [belt_poly])
        stroke(d, belt_poly + [belt_poly[0]], value=(52, 52, 56), alpha=200,
               width=2.2, wob=0.8, seed=seed + 10)
        buck = [(cxm - 12, by), (cxm + 12, by), (cxm + 12, by + 18), (cxm - 12, by + 18)]
        stroke(d, buck + [buck[0]], value=(60, 60, 64), alpha=190, width=2.0,
               wob=0.6, seed=seed + 11, passes=1)
        for (px, py) in ((x0 + 12, by + 48), (x1 - 46, by + 48)):
            flap = [(px, py), (px + 34, py), (px + 34, py + 16), (px, py + 16)]
            stroke(d, flap + [flap[0]], value=(80, 80, 84), alpha=160, width=1.8,
                   wob=0.6, seed=seed + 12 + int(px), passes=1)
    stroke(d, [(cxm, y_bot - 42), (cxm, y_bot)], value=(70, 70, 74), alpha=160,
           width=2.0, wob=0.6, seed=seed + 13, passes=1)


def legs_boots(ly, cx, y_top, y_bot, seed):
    """코트 아래 다리 2개 + 부츠 + 그림자. cx는 몸 중심 x."""
    d = ly.d
    for leg in ([(cx - 60, y_top), (cx - 2, y_top), (cx - 6, y_bot - 33), (cx - 56, y_bot - 33)],
                [(cx + 18, y_top), (cx + 76, y_top), (cx + 72, y_bot - 33), (cx + 22, y_bot - 33)]):
        solid(ly, [leg])
        hatch(d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=seed + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=seed + 1 + int(leg[0][0]))
    for boot in ([(cx - 70, y_bot - 33), (cx + 4, y_bot - 33), (cx + 10, y_bot), (cx - 76, y_bot)],
                 [(cx + 16, y_bot - 33), (cx + 88, y_bot - 33), (cx + 94, y_bot), (cx + 10, y_bot)]):
        solid(ly, [boot])
        stroke(d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=seed + 2 + int(boot[0][0]))
        stroke(d, [(boot[0][0], y_bot - 7), (boot[1][0], y_bot - 7)], value=(80, 80, 84),
               alpha=160, width=1.8, wob=0.6, seed=seed + 3 + int(boot[0][0]), passes=1)
    sh = ellipse_poly(cx + 8, y_bot + 7, 120, 12, n=20)
    hatch(d, [sh], angle=-40, spacing=6, value=(110, 110, 114), alpha=70,
          seed=seed + 4, dash=(10, 22, 6), width=1.4)


def arm_tube(ly, pts_out, pts_in, seed):
    """두 곡선 사이를 팔통 실루엣으로 채우고 양쪽 변을 그린다.
    전에는 흰 채움만 있어 두 줄 선처럼 보였다. 안에 옅은 해칭을 넣어
    팔이 통통한 실루엣으로 읽히게 한다."""
    d = ly.d
    out = catmull(pts_out, 8)
    inn = catmull(pts_in, 8)
    poly = out + list(reversed(inn))
    solid(ly, [poly])
    hatch(d, [poly], angle=-40, spacing=10, value=(132, 132, 136), alpha=55,
          seed=seed + 5, dash=(14, 30, 8), width=1.4)
    stroke(d, out, value=(44, 44, 48), alpha=215, width=3.0, wob=1.2, seed=seed)
    stroke(d, inn, value=(60, 60, 64), alpha=190, width=2.4, wob=1.0, seed=seed + 1)


def arm_point(ly, shoulder, elbow, hand, seed):
    """가리키는 오른팔: 어깨→팔꿈치→손 + 손 + 뻗은 검지.
    shoulder/elbow/hand는 (x, y). 손끝 방향으로 검지가 24px 뻗는다."""
    d = ly.d
    sx, sy = shoulder
    ex, ey = elbow
    hx, hy = hand
    arm_tube(ly, [(sx - 4, sy - 5), ((sx + ex) / 2 - 4, (sy + ey) / 2 - 4), (ex - 4, ey - 9)],
             [(sx + 18, sy + 15), ((sx + ex) / 2 + 18, (sy + ey) / 2 + 15), (ex + 18, ey + 11)],
             seed)
    arm_tube(ly, [(ex - 4, ey - 9), ((ex + hx) / 2 - 2, (ey + hy) / 2 - 8), (hx - 4, hy - 7)],
             [(ex + 18, ey + 11), ((ex + hx) / 2 + 16, (ey + hy) / 2 + 10), (hx + 12, hy + 13)],
             seed + 10)
    hand_poly = [(hx - 4, hy - 7), (hx + 22, hy - 19), (hx + 36, hy - 5),
                 (hx + 20, hy + 15), (hx + 2, hy + 13)]
    solid(ly, [hand_poly])
    stroke(d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=210,
           width=2.4, wob=1.0, seed=seed + 20)
    dx, dy = hx + 36 - (hx - 4), hy - 5 - (hy - 7)
    ln = math.hypot(dx, dy)
    stroke(d, [(hx + 34, hy - 7), (hx + 34 + dx / ln * 24, hy - 7 + dy / ln * 24)],
           value=(48, 48, 52), alpha=210, width=2.4, wob=0.6, seed=seed + 21, passes=1)


def arm_down(ly, shoulder, wrist, seed):
    """몸 옆으로 늘어진 팔: 어깨→손목 + 손."""
    d = ly.d
    sx, sy = shoulder
    wx, wy = wrist
    arm_tube(ly, [(sx - 6, sy), ((sx + wx) / 2 - 10, (sy + wy) / 2), (wx - 6, wy)],
             [(sx + 14, sy + 6), ((sx + wx) / 2 + 8, (sy + wy) / 2 + 4), (wx + 14, wy + 2)],
             seed)
    hand_poly = [(wx - 10, wy), (wx + 14, wy - 2), (wx + 20, wy + 20), (wx - 4, wy + 24)]
    solid(ly, [hand_poly])
    stroke(d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=205,
           width=2.2, wob=1.0, seed=seed + 10)


def scarf(ly, cx, cy, seed, direction=-1):
    """목도리: 목에 감긴 매듭 + 바람에 날리는 끝. direction=-1이면 왼쪽으로."""
    d = ly.d
    knot = [(cx - 18, cy), (cx + 20, cy), (cx + 22, cy + 26), (cx - 20, cy + 26)]
    solid(ly, [knot])
    stroke(d, knot + [knot[0]], value=(52, 52, 56), alpha=205, width=2.2,
           wob=1.0, seed=seed)
    s = direction
    end = [(cx - 14 * s, cy + 22), (cx - 60 * s, cy + 32), (cx - 108 * s, cy + 56),
           (cx - 132 * s, cy + 86), (cx - 108 * s, cy + 100), (cx - 68 * s, cy + 80),
           (cx - 28 * s, cy + 52), (cx - 2 * s, cy + 32)]
    solid(ly, [end])
    hatch(d, [end], angle=-40, spacing=8, value=(120, 120, 124), alpha=70,
          seed=seed + 1, dash=(12, 26, 6), width=1.4)
    stroke(d, catmull(end, 8), value=(52, 52, 56), alpha=205, width=2.4,
           wob=1.2, seed=seed + 2)
    for k in range(4):
        fx = cx - 124 * s + k * 7 * s
        stroke(d, [(fx, cy + 88), (fx - 4 * s, cy + 104)], value=(80, 80, 84),
               alpha=160, width=1.6, wob=0.6, seed=seed + 3 + k, passes=1)


def head_profile(ly, cx, cy, r, seed, facing=1):
    """옆모습 머리: 얼굴 옆선 + 머리카락 + 감은 눈 + 귀 + 목.
    facing=1이면 오른쪽을, -1이면 왼쪽을 본다. (cx, cy)는 머리 중심."""
    d = ly.d
    f = facing
    # 얼굴 윤곽: 이마→코→입술→턱→목 (facing 방향으로)
    face = [(cx - f * r * 0.55, cy - r * 0.75), (cx + f * r * 0.35, cy - r * 0.85),
            (cx + f * r * 0.75, cy - r * 0.45), (cx + f * r * 0.62, cy - r * 0.15),
            (cx + f * r * 0.82, cy + r * 0.02), (cx + f * r * 0.62, cy + r * 0.12),
            (cx + f * r * 0.68, cy + r * 0.25), (cx + f * r * 0.55, cy + r * 0.38),
            (cx + f * r * 0.30, cy + r * 0.62), (cx - f * r * 0.30, cy + r * 0.75),
            (cx - f * r * 0.55, cy + r * 0.75)]
    face_poly = face + [(cx - f * r * 0.55, cy - r * 0.75)]
    solid(ly, [face_poly])
    stroke(d, catmull(face, 9), value=(40, 40, 44), alpha=225, width=3.0,
           wob=1.2, seed=seed)
    # 머리카락: 뒤통수 쪽을 덮는 캡
    hair = [(cx - f * r * 0.55, cy - r * 0.75), (cx + f * r * 0.35, cy - r * 0.85),
            (cx + f * r * 0.75, cy - r * 0.45), (cx + f * r * 0.55, cy - r * 0.55),
            (cx - f * r * 0.10, cy - r * 0.72), (cx - f * r * 0.75, cy - r * 0.45),
            (cx - f * r * 0.95, cy + r * 0.10), (cx - f * r * 0.80, cy + r * 0.55),
            (cx - f * r * 0.55, cy + r * 0.75), (cx - f * r * 0.55, cy + r * 0.30),
            (cx - f * r * 0.70, cy - r * 0.20)]
    solid(ly, [hair])
    hatch(d, [hair], angle=80, spacing=6, value=(70, 70, 74), alpha=120,
          seed=seed + 1, dash=(10, 20, 6), width=1.8)
    stroke(d, catmull(hair, 10), value=(40, 40, 44), alpha=225, width=3.0,
           wob=1.2, seed=seed + 2)
    # 감은 눈 (얼굴 앞쪽)
    ex, ey = cx + f * r * 0.35, cy - r * 0.05
    stroke(d, catmull([(ex - 14, ey), (ex, ey + 6), (ex + 14, ey)], 5),
           value=(48, 48, 52), alpha=215, width=2.3, wob=0.7, seed=seed + 3)
    # 귀: 얼굴 뒤쪽 가장자리에 열린 호로 옅게 그린다. 닫힌 타원은
    # 얼굴 한가운데 동그란 원처럼 보인다.
    ecx, ecy = cx - f * r * 0.50, cy + r * 0.05
    ear_arc = []
    for deg in (100, 140, 180, 220, 260):
        a = math.radians(deg)
        ear_arc.append((ecx + f * 8 * math.cos(a), ecy + 12 * math.sin(a)))
    stroke(d, catmull(ear_arc, 6), value=(70, 70, 74), alpha=150, width=1.8,
           wob=0.7, seed=seed + 4, passes=1)
    inner = []
    for deg in (130, 180, 230):
        a = math.radians(deg)
        inner.append((ecx + f * 4 * math.cos(a), ecy + 7 * math.sin(a)))
    stroke(d, catmull(inner, 4), value=(90, 90, 94), alpha=120, width=1.5,
           wob=0.6, seed=seed + 5, passes=1)
    # 입
    stroke(d, [(cx + f * r * 0.45, cy + r * 0.30), (cx + f * r * 0.58, cy + r * 0.30)],
           value=(84, 84, 88), alpha=165, width=1.7, wob=0.5, seed=seed + 5, passes=1)
    # 목
    neck = [(cx - f * r * 0.30, cy + r * 0.70), (cx + f * r * 0.10, cy + r * 0.70),
            (cx + f * r * 0.15, cy + r * 1.05), (cx - f * r * 0.35, cy + r * 1.05)]
    solid(ly, [neck])
    stroke(d, [(neck[0][0], neck[0][1]), (neck[3][0], neck[3][1])],
           value=(54, 54, 58), alpha=195, width=2.2, wob=1.0, seed=seed + 6, passes=1)
    stroke(d, [(neck[1][0], neck[1][1]), (neck[2][0], neck[2][1])],
           value=(54, 54, 58), alpha=195, width=2.2, wob=1.0, seed=seed + 7, passes=1)


# ------------------------------------------------------------------ 소품 ----
def tree_big(ly, x, y_base, h, seed):
    """큰 나무: 좁은 줄기 + 껍질 결 + 뿌리 퍼짐, 층 있는 잎 덩어리 3개.
    전에는 줄기가 밑 넓은 사다리꼴(화분 같음), 수관이 겹친 blob(구름 같음)."""
    d = ly.d
    wb = h * 0.055   # 밑단 반너비
    wt = h * 0.038   # 윗단 반너비
    trunk_h = h * 0.45
    trunk = [(x - wb * 1.7, y_base), (x - wb, y_base - h * 0.06),
             (x - wt, y_base - trunk_h), (x + wt, y_base - trunk_h),
             (x + wb, y_base - h * 0.06), (x + wb * 1.7, y_base)]
    solid(ly, [trunk])
    hatch(d, [trunk], angle=80, spacing=7, value=(110, 110, 114), alpha=80,
          seed=seed + 1, dash=(10, 24, 6), width=1.4)
    stroke(d, trunk + [trunk[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.4, seed=seed)
    # 껍질 결: 세로 물결선 3개 + 옹이 1개
    for k, off in enumerate((-0.45, 0.0, 0.45)):
        bx = x + wb * off
        bark = catmull([(bx, y_base - 6), (bx + 4, y_base - trunk_h * 0.5),
                        (bx - 3, y_base - trunk_h + 4)], 6)
        stroke(d, bark, value=(90, 90, 94), alpha=130, width=1.6, wob=0.8,
               seed=seed + 2 + k, passes=1)
    knot = ellipse_poly(x + wb * 0.3, y_base - trunk_h * 0.35, 5, 7, n=12)
    stroke(d, knot + [knot[0]], value=(90, 90, 94), alpha=130, width=1.5,
           wob=0.6, seed=seed + 5, passes=1)
    top = y_base - trunk_h
    # 수관: 크기·해칭 각도를 다르게 한 잎 덩어리 3개 + 잎 군집 아크 + 밑변 스캘럽
    for (ccx, ccy, crx, cry, sd, ang) in (
            (x, top - h * 0.30, h * 0.30, h * 0.22, seed + 10, -40),
            (x - h * 0.24, top - h * 0.13, h * 0.21, h * 0.15, seed + 11, -25),
            (x + h * 0.24, top - h * 0.13, h * 0.21, h * 0.15, seed + 12, -55)):
        q = blob(ccx, ccy, crx, cry, bumps=10, seed=sd, amp=0.07)
        solid(ly, [q])
        hatch(d, [q], angle=ang, spacing=10, value=(120, 120, 124), alpha=60,
              seed=sd + 1, dash=(14, 30, 8), width=1.4)
        stroke(d, q + [q[0]], value=(60, 60, 64), alpha=195, width=2.4,
               wob=1.4, seed=sd + 2)
        # 잎 군집: 작은 아크 5개
        rnd = random.Random(sd + 3)
        for k in range(5):
            ax = ccx + rnd.uniform(-crx * 0.6, crx * 0.6)
            ay = ccy + rnd.uniform(-cry * 0.5, cry * 0.5)
            arc = catmull([(ax - 14, ay + 6), (ax, ay - 6), (ax + 14, ay + 6)], 5)
            stroke(d, arc, value=(90, 90, 94), alpha=130, width=1.6, wob=0.7,
                   seed=sd + 10 + k, passes=1)
        # 밑변 스캘럽: 아래쪽 가장자리에 작은 반원 3개
        for k in range(3):
            sx = ccx - crx * 0.5 + k * crx * 0.5
            sy = ccy + cry * 0.82
            sc = catmull([(sx - 16, sy), (sx, sy + 10), (sx + 16, sy)], 5)
            stroke(d, sc, value=(80, 80, 84), alpha=140, width=1.7, wob=0.7,
                   seed=sd + 20 + k, passes=1)


def bench_wood(ly, x0, y_seat, x1, seed, back=True):
    """나무 벤치: 좌판 + (선택) 등받이 + 다리 + 나뭇결."""
    d = ly.d
    seat = [(x0, y_seat), (x1, y_seat), (x1, y_seat + 26), (x0, y_seat + 26)]
    solid(ly, [seat])
    stroke(d, seat + [seat[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=seed)
    hatch(d, [seat], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=seed + 1, dash=(18, 40, 12), width=1.3)
    if back:
        back_poly = [(x0 + 8, y_seat - 150), (x0 + 8, y_seat - 186), (x1 - 8, y_seat - 186),
                     (x1 - 8, y_seat - 150)]
        solid(ly, [back_poly])
        stroke(d, back_poly + [back_poly[0]], value=(46, 46, 50), alpha=210,
               width=2.4, wob=1.2, seed=seed + 2)
        hatch(d, [back_poly], angle=86, spacing=9, value=(122, 122, 126), alpha=75,
              seed=seed + 3, dash=(18, 40, 8), width=1.3)
        for yy in (y_seat - 128, y_seat - 96):
            stroke(d, [(x0 + 8, yy), (x1 - 8, yy)], value=(92, 92, 96), alpha=155,
                   width=1.6, wob=1.0, seed=seed + 4 + yy)
        stroke(d, [(x0 + 8, y_seat - 186), (x0 + 8, y_seat)], value=(44, 44, 48),
               alpha=215, width=2.6, wob=1.4, seed=seed + 5)
        stroke(d, [(x1 - 8, y_seat - 186), (x1 - 8, y_seat)], value=(44, 44, 48),
               alpha=215, width=2.6, wob=1.4, seed=seed + 6)
    for (lx0, lx1) in ((x0 + 30, x0 + 58), (x1 - 58, x1 - 30)):
        stroke(d, [(lx0, y_seat + 26), (lx0 - 6, y_seat + 170)], value=(48, 48, 52),
               alpha=208, width=2.4, wob=1.4, seed=seed + 7 + lx0)
        stroke(d, [(lx1, y_seat + 26), (lx1 + 6, y_seat + 170)], value=(70, 70, 74),
               alpha=165, width=1.9, wob=1.4, seed=seed + 8 + lx0)
