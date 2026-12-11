#!/usr/bin/env python3
"""ssk_diaglogue 41~50번 세밀화 (도시·이동) — 목탄화 스타일, 처음부터 다시 그리기.

등대 데모 스타일: 미니멀 선 스타일 버리고 목탄 해칭·실루엣·질감으로 세밀하게 그린다.
기존 pose_lib 템플릿 함수(draw_head/draw_torso/...)는 쓰지 않는다.
detail_lib 헬퍼 + engine 원시 함수만 사용한다.

주의: 빌더 안에서 로컬 변수명을 rx/ry로 쓰지 말 것. seed는 반드시 int.
"""
import math
import random

import pose_lib as pl
import detail_lib as dl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid


def _trails(bubble, head):
    bx, by = bubble
    hx, hy = head
    return [((hx + (bx - hx) * f, hy + (by - hy) * f), r)
            for f, r in ((0.12, 26.0), (0.22, 16.0), (0.32, 10.0))]


def _sit_profile(legs, torso, head, arm, hx, seat_y, floor_y, facing, seed, reach=None):
    """옆모습 앉은 사람. hx=엉덩이 중심 x, seat_y=좌석 y, floor_y=바닥 y.
    facing=1이면 오른쪽을, -1이면 왼쪽을 본다. reach=(wx, wy)면 손을 그리로 뻗는다."""
    f = facing
    hcx = hx + f * 10
    hcy = seat_y - 205
    dl.head_profile(head, hcx, hcy, 52, seed, facing=f)
    shy = seat_y - 158
    lean = f * 14
    poly = [(hx - 46 + lean, shy), (hx + 46 + lean, shy + 8),
            (hx + 48, seat_y + 8), (hx - 48, seat_y + 8)]
    solid(torso, [poly])
    hatch(torso.d, [poly], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=seed + 1, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(poly, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=seed + 2)
    # 앞단추·주름
    stroke(torso.d, [(hx + lean + 4, shy + 22), (hx + 4, seat_y)],
           value=(90, 90, 94), alpha=130, width=1.8, wob=0.8, seed=seed + 3, passes=1)
    for k in range(3):
        dot = ellipse_poly(hx + lean + 2, shy + 46 + k * 36, 3, 3, n=10)
        stroke(torso.d, dot + [dot[0]], value=(60, 60, 64), alpha=180, width=1.8,
               wob=0.5, seed=seed + 4 + k, passes=1)
    for (fx0, fy0, fx1, fy1) in ((hx - 30, shy + 60, hx - 36, seat_y - 6),
                                 (hx + 30, shy + 60, hx + 36, seat_y - 6)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                                 (fx1, fy1)], 6), value=(100, 100, 104), alpha=120,
               width=1.6, wob=0.8, seed=seed + 5 + int(fx0), passes=1)
    # 먼 쪽 다리 힌트 (윤곽만, 살짝 뒤)
    thigh_far = [(hx - f * 14, seat_y - 22), (hx + f * 132, seat_y - 22),
                 (hx + f * 134, seat_y + 14), (hx - f * 14, seat_y + 14)]
    stroke(legs.d, thigh_far + [thigh_far[0]], value=(110, 110, 114), alpha=130,
           width=1.8, wob=1.0, seed=seed + 6)
    # 허벅지 (수평) + 정강이 + 부츠
    thigh = [(hx + f * 2, seat_y - 34), (hx + f * 165, seat_y - 34),
             (hx + f * 167, seat_y + 24), (hx + f * 2, seat_y + 24)]
    solid(legs, [thigh])
    hatch(legs.d, [thigh], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed + 7, dash=(12, 26, 6), width=1.4)
    stroke(legs.d, thigh + [thigh[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 8)
    shin = [(hx + f * 138, seat_y + 10), (hx + f * 168, seat_y + 10),
            (hx + f * 160, floor_y - 30), (hx + f * 132, floor_y - 30)]
    solid(legs, [shin])
    hatch(legs.d, [shin], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed + 9, dash=(12, 26, 6), width=1.4)
    stroke(legs.d, shin + [shin[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 9)
    boot = [(hx + f * 124, floor_y - 30), (hx + f * 180, floor_y - 30),
            (hx + f * 184, floor_y), (hx + f * 120, floor_y)]
    solid(legs, [boot])
    hatch(legs.d, [boot], angle=70, spacing=7, value=(120, 120, 124), alpha=70,
          seed=seed + 10, dash=(10, 22, 6), width=1.4)
    stroke(legs.d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 10)
    stroke(legs.d, [(hx + f * 124, floor_y - 7), (hx + f * 180, floor_y - 7)],
           value=(80, 80, 84), alpha=160, width=1.8, wob=0.6, seed=seed + 11, passes=1)
    # 팔: 무릎에 얹거나 reach로 뻗는다
    if reach is None:
        dl.arm_down(arm, (hx + f * 28 + lean, shy + 18), (hx + f * 95, seat_y - 18),
                    seed + 20)
    else:
        dl.arm_tube(arm,
                    [(hx + f * 24 + lean, shy + 10), ((hx + f * 24 + lean + reach[0]) / 2 - 6,
                     (shy + 10 + reach[1]) / 2 - 8), (reach[0] - 4, reach[1] - 8)],
                    [(hx + f * 44 + lean, shy + 34), ((hx + f * 44 + lean + reach[0]) / 2 + 10,
                     (shy + 34 + reach[1]) / 2 + 6), (reach[0] + 14, reach[1] + 10)],
                    seed + 20)
        hand_poly = [(reach[0] - 8, reach[1] - 6), (reach[0] + 16, reach[1] - 12),
                     (reach[0] + 22, reach[1] + 8), (reach[0] - 2, reach[1] + 14)]
        solid(arm, [hand_poly])
        stroke(arm.d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=205,
               width=2.2, wob=1.0, seed=seed + 21)


def _stand_back(legs, torso, head, arm, cx, head_y, coat_top, coat_bot, floor_y, seed,
                scarf_dir=0):
    """뒷모습 서 있는 사람 (등대 데모 패턴). head_y=머리 중심 y."""
    dl.hair_back(head, cx, head_y, 52, seed)
    dl.neck_collar(head, cx, head_y + 55, seed, collar=False)
    dl.neck_collar(torso, cx, head_y + 55, seed, collar=True)
    dl.coat_long(torso, cx - 88, coat_top, cx + 88, coat_bot, seed)
    dl.legs_boots(legs, cx, coat_bot, floor_y, seed)
    dl.arm_down(arm, (cx - 78, coat_top + 30), (cx - 92, coat_top + 175), seed + 30)
    dl.arm_down(arm, (cx + 78, coat_top + 30), (cx + 92, coat_top + 175), seed + 40)
    if scarf_dir:
        dl.scarf(arm, cx, head_y + 62, seed + 50, direction=scarf_dir)


# ---------------------------------------------------------------- 41 subway --
def _build_d_subway(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 천장 + 조명 패널 (말풍선 영역은 비운다)
    ceil = [(0, 0), (1920, 0), (1920, 120), (0, 120)]
    solid(bg, [ceil])
    hatch(d, [ceil], angle=-40, spacing=10, value=(140, 140, 144), alpha=50,
          seed=seed + 1, dash=(16, 34, 8), width=1.5)
    stroke(d, [(0, 120), (1920, 120)], value=(60, 60, 64), alpha=190, width=2.4,
           wob=1.2, seed=seed + 2, passes=1)
    for (lx0, lx1) in ((240, 560), (800, 1120)):
        panel = [(lx0, 30), (lx1, 30), (lx1, 92), (lx0, 92)]
        solid(bg, [panel])
        stroke(d, panel + [panel[0]], value=(60, 60, 64), alpha=190, width=2.2,
               wob=0.8, seed=seed + 3 + int(lx0))
        hatch(d, [panel], angle=0, spacing=8, value=(120, 120, 124), alpha=60,
              seed=seed + 4 + int(lx0), dash=(12, 26, 6), width=1.4)
    # 손잡이 봉 + 매달린 손잡이 고리 (왼쪽만 — 오른쪽은 말풍선 영역)
    stroke(d, [(0, 150), (1920, 150)], value=(70, 70, 74), alpha=180, width=2.2,
           wob=1.0, seed=seed + 10, passes=1)
    for gx in (180, 420, 700, 980):
        stroke(d, [(gx, 150), (gx, 205)], value=(70, 70, 74), alpha=170, width=2.0,
               wob=0.8, seed=seed + 11 + int(gx), passes=1)
        ring = ellipse_poly(gx, 232, 16, 26, n=18)
        stroke(d, ring + [ring[0]], value=(60, 60, 64), alpha=185, width=2.2,
               wob=0.8, seed=seed + 12 + int(gx), passes=1)
    # 창문 밴드: 어두운 터널 + 지나가는 불빛 줄무늬
    win = [(80, 300), (1840, 300), (1840, 600), (80, 600)]
    fill_ink(d, [win], angle=62, value=(52, 52, 56), alpha=210, seed=seed + 20,
             spacing=2.6, width=2.4)
    stroke(d, win + [win[0]], value=(44, 44, 48), alpha=215, width=3.0,
           wob=1.2, seed=seed + 21)
    for vx in (480, 880, 1280, 1680):
        stroke(d, [(vx, 300), (vx, 600)], value=(70, 70, 74), alpha=180, width=2.4,
               wob=0.8, seed=seed + 22 + int(vx), passes=1)
    rnd = random.Random(seed + 30)
    for k in range(26):
        sx = rnd.uniform(100, 1800)
        sy = rnd.uniform(330, 570)
        ln = rnd.uniform(60, 200)
        if ((sx - 1420) / 470) ** 2 + ((sy - 235) / 235) ** 2 < 1.0:
            continue
        # 밝은 줄무늬: 거의 흰 굵은 선으로 터널 속 지나가는 불빛을 그린다
        # (solid()는 가림 마스크만 채워 이미지에는 안 보이므로 stroke만 쓴다)
        stroke(d, [(sx, sy), (sx + ln, sy)], value=(242, 242, 246),
               alpha=235, width=3.2, wob=0.5, seed=seed + 40 + k, passes=1, step=8)
    # 벽 하단 + 바닥
    stroke(d, [(0, 640), (1920, 640)], value=(90, 90, 94), alpha=150, width=1.8,
           wob=1.0, seed=seed + 60, passes=1)
    dl.ground_hatch(bg, 880, seed + 61)
    # 벤치: 등받이 + 좌판 (문 앞은 비운다)
    pd = prop.d
    back = [(80, 600), (1560, 600), (1560, 664), (80, 664)]
    solid(prop, [back])
    hatch(pd, [back], angle=4, spacing=8, value=(126, 126, 130), alpha=70,
          seed=seed + 70, dash=(18, 40, 12), width=1.3)
    stroke(pd, back + [back[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.2, seed=seed + 71)
    for yy in (622, 644):
        stroke(pd, [(80, yy), (1560, yy)], value=(92, 92, 96), alpha=150, width=1.6,
               wob=1.0, seed=seed + 72 + int(yy))
    seat = [(80, 664), (1560, 664), (1560, 700), (80, 700)]
    solid(prop, [seat])
    stroke(pd, seat + [seat[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=seed + 73)
    hatch(pd, [seat], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=seed + 74, dash=(18, 40, 12), width=1.3)
    # 수직 손잡이 봉
    stroke(pd, [(980, 150), (980, 880)], value=(58, 58, 62), alpha=200, width=3.0,
           wob=1.0, seed=seed + 75, passes=1)
    # 벤치 위 가방 (인물 왼쪽)
    bag = [(400, 606), (500, 606), (510, 664), (390, 664)]
    solid(prop, [bag])
    hatch(pd, [bag], angle=-40, spacing=9, value=(130, 130, 134), alpha=60,
          seed=seed + 76, dash=(12, 26, 6), width=1.4)
    stroke(pd, bag + [bag[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 77)
    handle = catmull([(425, 606), (450, 572), (475, 606)], 6)
    stroke(pd, handle, value=(56, 56, 60), alpha=195, width=2.2, wob=0.8,
           seed=seed + 78, passes=1)
    # 문 (오른쪽): 문틀 + 가운데 이음선 + 작은 창 2개
    door = [(1620, 300), (1840, 300), (1840, 880), (1620, 880)]
    stroke(pd, door + [door[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.2, seed=seed + 80)
    stroke(pd, [(1730, 300), (1730, 880)], value=(70, 70, 74), alpha=180, width=2.2,
           wob=0.8, seed=seed + 81, passes=1)
    for (wx0, wx1) in ((1660, 1700), (1760, 1800)):
        dwin = [(wx0, 360), (wx1, 360), (wx1, 520), (wx0, 520)]
        stroke(pd, dwin + [dwin[0]], value=(60, 60, 64), alpha=190, width=2.2,
               wob=0.8, seed=seed + 82 + int(wx0))
    # 인물: 벤치에 앉아 오른쪽(창·문 쪽)을 본다
    _sit_profile(legs, torso, head, arm, 620, 664, 880, 1, seed + 100)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------- 42 bus --
def _build_d_bus(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 천장 + 짐 선반
    ceil = [(0, 0), (1920, 0), (1920, 120), (0, 120)]
    solid(bg, [ceil])
    hatch(d, [ceil], angle=-40, spacing=10, value=(140, 140, 144), alpha=50,
          seed=seed + 1, dash=(16, 34, 8), width=1.5)
    stroke(d, [(0, 120), (1920, 120)], value=(60, 60, 64), alpha=190, width=2.4,
           wob=1.2, seed=seed + 2, passes=1)
    stroke(d, [(0, 210), (1920, 210)], value=(70, 70, 74), alpha=175, width=2.2,
           wob=1.0, seed=seed + 3, passes=1)
    for sx in (300, 700, 1100, 1500, 1800):
        stroke(d, [(sx, 120), (sx, 210)], value=(80, 80, 84), alpha=150, width=1.8,
               wob=0.8, seed=seed + 4 + int(sx), passes=1)
    # 창문 밴드: 지나가는 풍경 — 하늘·먼 산·나무·집·도로
    win = [(80, 340), (1840, 340), (1840, 640), (80, 640)]
    solid(bg, [win])
    hatch(d, [win], angle=-40, spacing=16, value=(150, 150, 154), alpha=35,
          seed=seed + 10, dash=(18, 40, 10), width=1.4)
    stroke(d, win + [win[0]], value=(44, 44, 48), alpha=215, width=3.0,
           wob=1.2, seed=seed + 11)
    for vx in (480, 880, 1280, 1680):
        stroke(d, [(vx, 340), (vx, 640)], value=(70, 70, 74), alpha=180, width=2.4,
               wob=0.8, seed=seed + 12 + int(vx), passes=1)
    # 해 (오른쪽 창문, 창틀 사이)
    dl.sun(bg, 1600, 420, 38, seed + 20)
    # 먼 산 능선
    ridge = [(80, 560), (300, 500), (520, 545), (760, 505), (1000, 550),
             (1240, 515), (1480, 555), (1840, 520), (1840, 640), (80, 640)]
    solid(bg, [ridge])
    hatch(d, [ridge], angle=-40, spacing=9, value=(130, 130, 134), alpha=55,
          seed=seed + 25, dash=(14, 30, 8), width=1.5)
    stroke(d, catmull(ridge[:8], 8), value=(70, 70, 74), alpha=180, width=2.2,
           wob=1.2, seed=seed + 26)
    # 지나가는 나무 2그루 (창문 안)
    dl.tree_big(bg, 330, 620, 150, seed + 30)
    dl.tree_big(bg, 1080, 625, 120, seed + 40)
    # 지나가는 집 2채
    for (hx0, hy0) in ((620, 545), (1420, 550)):
        house = [(hx0, hy0), (hx0 + 110, hy0), (hx0 + 110, hy0 + 80), (hx0, hy0 + 80)]
        solid(bg, [house])
        stroke(d, house + [house[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=1.0, seed=seed + 50 + int(hx0))
        roof = [(hx0 - 8, hy0), (hx0 + 118, hy0), (hx0 + 55, hy0 - 34)]
        solid(bg, [roof])
        stroke(d, roof + [roof[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=1.0, seed=seed + 51 + int(hx0))
        for wx in (hx0 + 18, hx0 + 66):
            wpoly = [(wx, hy0 + 22), (wx + 22, hy0 + 22), (wx + 22, hy0 + 48), (wx, hy0 + 48)]
            stroke(d, wpoly + [wpoly[0]], value=(80, 80, 84), alpha=160, width=1.6,
                   wob=0.6, seed=seed + 52 + int(wx), passes=1)
    # 도로: 중앙선 대시 (움직임)
    for kx in range(100, 1840, 170):
        stroke(d, [(kx, 618), (kx + 90, 618)], value=(90, 90, 94), alpha=170,
               width=2.4, wob=0.8, seed=seed + 60 + kx, passes=1, step=6)
    # 바닥
    dl.ground_hatch(bg, 880, seed + 70)
    # 좌석: 등받이 + 좌판 (전면 좌석 등받이도)
    pd = prop.d
    back = [(80, 600), (1840, 600), (1840, 664), (80, 664)]
    solid(prop, [back])
    hatch(pd, [back], angle=4, spacing=8, value=(126, 126, 130), alpha=70,
          seed=seed + 80, dash=(18, 40, 12), width=1.3)
    stroke(pd, back + [back[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.2, seed=seed + 81)
    for yy in (622, 644):
        stroke(pd, [(80, yy), (1840, yy)], value=(92, 92, 96), alpha=150, width=1.6,
               wob=1.0, seed=seed + 82 + int(yy))
    seat = [(80, 664), (1840, 664), (1840, 700), (80, 700)]
    solid(prop, [seat])
    stroke(pd, seat + [seat[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=seed + 83)
    hatch(pd, [seat], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=seed + 84, dash=(18, 40, 12), width=1.3)
    # 앞좌석 등받이 (인물 앞쪽, 오른쪽)
    fseat = [(1600, 540), (1840, 540), (1840, 700), (1600, 700)]
    solid(prop, [fseat])
    hatch(pd, [fseat], angle=4, spacing=8, value=(126, 126, 130), alpha=70,
          seed=seed + 85, dash=(18, 40, 12), width=1.3)
    stroke(pd, fseat + [fseat[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.2, seed=seed + 86)
    stroke(pd, [(1600, 620), (1840, 620)], value=(92, 92, 96), alpha=150,
           width=1.6, wob=1.0, seed=seed + 86)
    hrest = [(1660, 500), (1780, 500), (1780, 540), (1660, 540)]
    solid(prop, [hrest])
    stroke(pd, hrest + [hrest[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 87)
    # 인물: 창가 자리에 앉아 오른쪽(창밖)을 본다
    _sit_profile(legs, torso, head, arm, 1330, 664, 880, 1, seed + 100)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------------- 43 station --
def _build_d_station(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=480)
    # 플랫폼 지붕: 처마 + 들보 + 기둥 (말풍선 타원 안은 비운다)
    roof = [(0, 0), (1920, 0), (1920, 130), (0, 130)]
    solid(bg, [roof])
    hatch(d, [roof], angle=-40, spacing=10, value=(140, 140, 144), alpha=50,
          seed=seed + 2, dash=(16, 34, 8), width=1.5)
    stroke(d, [(0, 130), (970, 130)], value=(52, 52, 56), alpha=200, width=2.6,
           wob=1.2, seed=seed + 3, passes=1)
    stroke(d, [(1870, 130), (1920, 130)], value=(52, 52, 56), alpha=200, width=2.6,
           wob=1.2, seed=seed + 3, passes=1)
    for bx in (120, 320, 520, 720, 920):
        stroke(d, [(bx, 0), (bx, 130)], value=(90, 90, 94), alpha=150, width=1.8,
               wob=1.0, seed=seed + 4 + bx, passes=1)
    for px in (300, 930):
        stroke(d, [(px, 130), (px, 880)], value=(58, 58, 62), alpha=200, width=3.0,
               wob=1.0, seed=seed + 5 + int(px), passes=1)
    # 안내판 (왼쪽) + 시계 (왼쪽 위)
    sign = [(180, 170), (560, 170), (560, 260), (180, 260)]
    solid(bg, [sign])
    stroke(d, sign + [sign[0]], value=(48, 48, 52), alpha=210, width=2.6,
           wob=1.0, seed=seed + 10)
    stroke(d, [(200, 190), (540, 190), (540, 240), (200, 240)],
           value=(90, 90, 94), alpha=150, width=1.6, wob=0.8, seed=seed + 11, passes=1)
    stroke(d, [(240, 215), (500, 215)], value=(70, 70, 74), alpha=170, width=2.0,
           wob=0.6, seed=seed + 12, passes=1)
    clock = ellipse_poly(700, 215, 42, 42, n=28)
    solid(bg, [clock])
    stroke(d, clock + [clock[0]], value=(52, 52, 56), alpha=205, width=2.4,
           wob=0.8, seed=seed + 13)
    stroke(d, [(700, 215), (700, 188)], value=(52, 52, 56), alpha=205, width=2.2,
           wob=0.5, seed=seed + 14, passes=1)
    stroke(d, [(700, 215), (722, 224)], value=(52, 52, 56), alpha=205, width=2.2,
           wob=0.5, seed=seed + 15, passes=1)
    # 선로 + 다가오는 기차 (오른쪽)
    stroke(d, [(0, 820), (1920, 820)], value=(90, 90, 94), alpha=160, width=2.0,
           wob=1.0, seed=seed + 20, passes=1)
    for ty in (838, 856):
        stroke(d, [(1150, ty), (1920, ty)], value=(80, 80, 84), alpha=170, width=2.2,
               wob=0.8, seed=seed + 21 + ty, passes=1)
    for tx in range(1180, 1920, 90):
        stroke(d, [(tx, 838), (tx, 856)], value=(90, 90, 94), alpha=150, width=1.8,
               wob=0.6, seed=seed + 22 + tx, passes=1)
    train = [(1480, 480), (1800, 480), (1800, 820), (1480, 820)]
    solid(bg, [train])
    hatch(d, [train], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=seed + 25, dash=(16, 34, 8), width=1.5)
    stroke(d, train + [train[0]], value=(42, 42, 46), alpha=220, width=3.0,
           wob=1.2, seed=seed + 26)
    # 앞유리 + 운전사 실루엣 + 객실 창
    shield = [(1520, 520), (1760, 520), (1760, 610), (1520, 610)]
    fill_ink(d, [shield], angle=62, value=(52, 52, 56), alpha=160, seed=seed + 27,
             spacing=3.0, width=2.4)
    stroke(d, shield + [shield[0]], value=(44, 44, 48), alpha=215, width=2.4,
           wob=0.8, seed=seed + 28)
    stroke(d, [(1640, 520), (1640, 610)], value=(90, 90, 94), alpha=150, width=1.8,
           wob=0.6, seed=seed + 28, passes=1)
    driver = ellipse_poly(1580, 568, 15, 15, n=16)
    stroke(d, driver + [driver[0]], value=(200, 200, 204), alpha=180, width=2.0,
           wob=0.6, seed=seed + 29, passes=1)
    stroke(d, [(1562, 596), (1598, 596)], value=(200, 200, 204), alpha=160,
           width=1.8, wob=0.6, seed=seed + 29, passes=1)
    for wx0 in (1520, 1600, 1680):
        wpoly = [(wx0 + 6, 640), (wx0 + 66, 640), (wx0 + 66, 700), (wx0 + 6, 700)]
        stroke(d, wpoly + [wpoly[0]], value=(70, 70, 74), alpha=175, width=2.0,
               wob=0.8, seed=seed + 29 + int(wx0))
    # 허리띠 선 + 하단 띠 (기차 전면 질감)
    stroke(d, [(1480, 720), (1800, 720)], value=(70, 70, 74), alpha=180, width=2.2,
           wob=0.8, seed=seed + 30, passes=1)
    band = [(1480, 766), (1800, 766), (1800, 820), (1480, 820)]
    fill_ink(d, [band], angle=62, value=(60, 60, 64), alpha=110, seed=seed + 30,
             spacing=3.0, width=2.2)
    # 전조등 + 빛줄기 (플랫폼 쪽으로)
    for (hx, hy) in ((1540, 760), (1740, 760)):
        lamp = ellipse_poly(hx, hy, 20, 20, n=22)
        solid(bg, [lamp])
        stroke(d, lamp + [lamp[0]], value=(52, 52, 56), alpha=205, width=2.4,
               wob=0.8, seed=seed + 30 + int(hx))
        halo = ellipse_poly(hx, hy, 34, 34, n=26)
        stroke(d, halo + [halo[0]], value=(120, 120, 124), alpha=70, width=1.6,
               wob=1.0, seed=seed + 31 + int(hx), passes=1)
    dl.beam(bg, 1560, 745, 1020, 700, 800, seed + 35)
    stroke(d, [(1560, 738), (1020, 702)], value=(80, 80, 84), alpha=190, width=2.4,
           wob=1.0, seed=seed + 36, passes=1, step=6)
    stroke(d, [(1560, 752), (1020, 796)], value=(80, 80, 84), alpha=190, width=2.4,
           wob=1.0, seed=seed + 37, passes=1, step=6)
    # 플랫폼 바닥 + 끝선
    dl.ground_hatch(bg, 880, seed + 40)
    stroke(d, [(0, 880), (1920, 880)], value=(60, 60, 64), alpha=190, width=2.6,
           wob=1.2, seed=seed + 41, passes=1)
    for ex in range(60, 1920, 120):
        stroke(d, [(ex, 868), (ex + 70, 868)], value=(110, 110, 114), alpha=150,
               width=2.2, wob=0.8, seed=seed + 42 + ex, passes=1, step=6)
    # 가로등 (플랫폼 중간 — 말풍선 왼쪽 밖)
    pd = prop.d
    stroke(pd, [(890, 220), (890, 880)], value=(52, 52, 56), alpha=205, width=3.0,
           wob=1.0, seed=seed + 50, passes=1)
    lamp_head = [(850, 190), (930, 190), (930, 220), (850, 220)]
    solid(prop, [lamp_head])
    stroke(pd, lamp_head + [lamp_head[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=0.8, seed=seed + 51)
    for (lx, ly) in ((842, 240), (890, 252), (938, 240)):
        stroke(pd, [(890, 220), (lx, ly)], value=(110, 110, 114), alpha=120,
               width=1.4, wob=0.6, seed=seed + 52 + int(lx), passes=1)
    # 벤치 (나무)
    dl.bench_wood(prop, 350, 664, 1050, seed + 60, back=True)
    # 인물: 벤치에 앉아 오른쪽(기차 쪽)을 본다
    _sit_profile(legs, torso, head, arm, 700, 664, 880, 1, seed + 100)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ----------------------------------------------------------------- 44 street --
def _build_d_street(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=300)
    # 왼쪽 건물 (창문은 말풍선 타원 밖에서만)
    bld_l = [(60, 140), (700, 140), (700, 880), (60, 880)]
    solid(bg, [bld_l])
    hatch(d, [bld_l], angle=-40, spacing=12, value=(140, 140, 144), alpha=45,
          seed=seed + 2, dash=(16, 34, 8), width=1.5)
    stroke(d, bld_l + [bld_l[0]], value=(48, 48, 52), alpha=210, width=2.6,
           wob=1.2, seed=seed + 3)
    for wy in (220, 380, 540, 700):
        for wx in (150, 330, 510):
            cx0, cy0 = wx + 45, wy + 45
            if ((cx0 - 520) / 460) ** 2 + ((cy0 - 240) / 245) ** 2 < 1.0:
                continue
            wpoly = [(wx, wy), (wx + 90, wy), (wx + 90, wy + 90), (wx, wy + 90)]
            stroke(d, wpoly + [wpoly[0]], value=(70, 70, 74), alpha=170, width=2.0,
                   wob=0.8, seed=seed + 4 + int(wx) + int(wy))
            stroke(d, [(wx + 45, wy), (wx + 45, wy + 90)], value=(100, 100, 104),
                   alpha=130, width=1.4, wob=0.6, seed=seed + 5 + int(wx) + int(wy),
                   passes=1)
    # 오른쪽 건물
    bld_r = [(1520, 220), (1860, 220), (1860, 880), (1520, 880)]
    solid(bg, [bld_r])
    hatch(d, [bld_r], angle=-40, spacing=12, value=(140, 140, 144), alpha=45,
          seed=seed + 10, dash=(16, 34, 8), width=1.5)
    stroke(d, bld_r + [bld_r[0]], value=(48, 48, 52), alpha=210, width=2.6,
           wob=1.2, seed=seed + 11)
    for wy in (300, 470, 640):
        for wx in (1590, 1720):
            wpoly = [(wx, wy), (wx + 70, wy), (wx + 70, wy + 80), (wx, wy + 80)]
            stroke(d, wpoly + [wpoly[0]], value=(70, 70, 74), alpha=170, width=2.0,
                   wob=0.8, seed=seed + 12 + int(wx) + int(wy))
    # 도로 + 중앙선
    road = [(700, 700), (1520, 700), (1520, 880), (700, 880)]
    solid(bg, [road])
    hatch(d, [road], angle=3, spacing=30, value=(150, 150, 154), alpha=45,
          seed=seed + 20, dash=(14, 40, 26), width=1.4)
    for kx in range(760, 1520, 130):
        stroke(d, [(kx, 790), (kx + 70, 790)], value=(90, 90, 94), alpha=160,
               width=2.4, wob=0.8, seed=seed + 21 + kx, passes=1, step=6)
    # 멀리 걷는 사람들 (작은 뒷모습, 도로 위에)
    for (px, py, s) in ((780, 800, 0.5), (1020, 770, 0.42)):
        sh = int(120 * s)
        body = [(px - int(22 * s), py - sh), (px + int(22 * s), py - sh),
                (px + int(26 * s), py), (px - int(26 * s), py)]
        solid(bg, [body])
        stroke(d, body + [body[0]], value=(60, 60, 64), alpha=190, width=2.0,
               wob=1.0, seed=seed + 25 + int(px))
        hcirc = ellipse_poly(px, py - sh - int(18 * s), int(20 * s), int(20 * s), n=16)
        solid(bg, [hcirc])
        stroke(d, hcirc + [hcirc[0]], value=(52, 52, 56), alpha=195, width=2.0,
               wob=0.8, seed=seed + 26 + int(px))
    # 횡단보도 줄무늬 (전경)
    for i in range(6):
        x0 = 120 + i * 300
        stripe = [(x0, 930), (x0 + 130, 930), (x0 + 180, 1080), (x0 + 50, 1080)]
        solid(bg, [stripe])
        stroke(d, stripe + [stripe[0]], value=(70, 70, 74), alpha=175, width=2.4,
               wob=1.0, seed=seed + 30 + i)
    dl.ground_hatch(bg, 880, seed + 35)
    # 신호등 (오른쪽): 기둥 + 등박스, 빨간불 켜짐
    pd = prop.d
    stroke(pd, [(1560, 240), (1560, 880)], value=(52, 52, 56), alpha=205, width=3.2,
           wob=1.0, seed=seed + 40, passes=1)
    box = [(1510, 260), (1610, 260), (1610, 470), (1510, 470)]
    solid(prop, [box])
    stroke(pd, box + [box[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.0, seed=seed + 41)
    for k, cy in enumerate((305, 365, 425)):
        circ = ellipse_poly(1560, cy, 26, 26, n=24)
        if k == 0:
            fill_ink(pd, [circ], angle=62, value=(52, 52, 56), alpha=180,
                     seed=seed + 42, spacing=2.4, width=2.2)
        stroke(pd, circ + [circ[0]], value=(48, 48, 52), alpha=210, width=2.4,
               wob=0.8, seed=seed + 43 + k)
    # 인물: 신호 앞에 선 뒷모습 (목도리는 왼쪽으로)
    _stand_back(legs, torso, head, arm, 1250, 452, 545, 790, 900, seed + 100,
                scarf_dir=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------------- 45 bicycle --
def _build_d_bicycle(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=660)
    dl.sun(bg, 1700, 180, 40, seed + 5)
    dl.cloud_puff(bg, 1250, 140, 150, 55, seed + 8)
    dl.cloud_puff(bg, 1650, 300, 120, 45, seed + 9)
    dl.gull(bg, 300, 200, 14, seed + 10)
    dl.gull(bg, 430, 160, 11, seed + 11)
    # 지나가는 나무·집 (왼쪽·오른쪽)
    dl.tree_big(bg, 330, 880, 210, seed + 15)
    dl.tree_big(bg, 1760, 880, 230, seed + 20)
    for (hx0, hy0) in ((90, 770), (1560, 770)):
        house = [(hx0, hy0), (hx0 + 130, hy0), (hx0 + 130, hy0 + 130), (hx0, hy0 + 130)]
        solid(bg, [house])
        stroke(d, house + [house[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=1.0, seed=seed + 25 + int(hx0))
        roof = [(hx0 - 10, hy0), (hx0 + 140, hy0), (hx0 + 65, hy0 - 42)]
        solid(bg, [roof])
        stroke(d, roof + [roof[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=1.0, seed=seed + 26 + int(hx0))
    # 도로 + 움직임 줄무늬 + 풀
    dl.ground_hatch(bg, 900, seed + 30)
    rnd = random.Random(seed + 31)
    for k in range(10):
        mx = rnd.uniform(80, 1840)
        my = rnd.uniform(930, 1040)
        ln = rnd.uniform(80, 220)
        stroke(d, [(mx, my), (mx + ln, my)], value=(100, 100, 104),
               alpha=rnd.randint(90, 150), width=2.0, wob=0.8,
               seed=seed + 35 + k, passes=1, step=6)
    for (gx, gy) in ((260, 895), (560, 898), (1420, 895), (1880, 898)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 40 + int(gx))
    # 자전거 바퀴 + 프레임 (prop 레이어)
    pd = prop.d
    for (wcx, wcy) in ((700, 880), (1250, 880)):
        tire = ellipse_poly(wcx, wcy, 120, 120, n=40)
        stroke(pd, tire + [tire[0]], value=(40, 40, 44), alpha=225, width=3.4,
               wob=1.2, seed=seed + 50 + int(wcx))
        inner = ellipse_poly(wcx, wcy, 104, 104, n=40)
        stroke(pd, inner + [inner[0]], value=(70, 70, 74), alpha=180, width=2.0,
               wob=1.0, seed=seed + 51 + int(wcx), passes=1)
        for k in range(8):
            a = k * math.pi / 4
            stroke(pd, [(wcx, wcy), (wcx + 100 * math.cos(a), wcy + 100 * math.sin(a))],
                   value=(90, 90, 94), alpha=140, width=1.5, wob=0.6,
                   seed=seed + 52 + int(wcx) + k, passes=1)
        hub = ellipse_poly(wcx, wcy, 10, 10, n=12)
        stroke(pd, hub + [hub[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=0.6, seed=seed + 53 + int(wcx), passes=1)
    # 프레임: 뒷바퀴—안장—헤드튜브—앞바퀴, 안장—BB—뒷바퀴
    stroke(pd, [(700, 880), (880, 640)], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.0, seed=seed + 60, passes=1)
    stroke(pd, [(880, 640), (1170, 660)], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.0, seed=seed + 61, passes=1)
    stroke(pd, [(1170, 660), (1250, 880)], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.0, seed=seed + 62, passes=1)
    stroke(pd, [(880, 640), (900, 870)], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.0, seed=seed + 63, passes=1)
    stroke(pd, [(900, 870), (700, 880)], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.0, seed=seed + 64, passes=1)
    stroke(pd, [(900, 870), (1250, 880)], value=(70, 70, 74), alpha=160, width=1.8,
           wob=0.8, seed=seed + 65, passes=1)
    saddle = [(850, 628), (920, 628), (912, 644), (862, 644)]
    solid(prop, [saddle])
    stroke(pd, saddle + [saddle[0]], value=(44, 44, 48), alpha=220, width=2.4,
           wob=0.8, seed=seed + 66)
    # 라이더 다리: 허벅지·정강이를 나눠 무릎 굽힘을 보이게 그린다
    def _seg(p0, p1, w, seed_s):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dy)
        px, py = -dy / ln * w / 2, dx / ln * w / 2
        poly = [(p0[0] + px, p0[1] + py), (p1[0] + px, p1[1] + py),
                (p1[0] - px, p1[1] - py), (p0[0] - px, p0[1] - py)]
        solid(legs, [poly])
        hatch(legs.d, [poly], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=seed_s, dash=(12, 26, 6), width=1.4)
        stroke(legs.d, poly + [poly[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=seed_s + 1)
    # 앞다리: 페달을 아래로 밟는다
    _seg((905, 635), (1000, 760), 34, seed + 70)
    _seg((1000, 760), (950, 895), 28, seed + 72)
    # 뒷다리: 페달을 위로 올린다
    _seg((895, 640), (835, 720), 32, seed + 74)
    _seg((835, 720), (848, 830), 26, seed + 76)
    for shoe in ([(928, 884), (976, 884), (980, 908), (924, 908)],
                 [(806, 818), (854, 818), (858, 842), (802, 842)]):
        solid(legs, [shoe])
        stroke(legs.d, shoe + [shoe[0]], value=(42, 42, 46), alpha=220, width=2.4,
               wob=0.8, seed=seed + 78 + int(shoe[0][0]))
    # 라이더 상체: 앞으로 숙인 옆모습
    torso_poly = [(975, 475), (1055, 530), (985, 645), (885, 640)]
    solid(torso, [torso_poly])
    hatch(torso.d, [torso_poly], angle=-40, spacing=12, value=(132, 132, 136),
          alpha=55, seed=seed + 80, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(torso_poly, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=seed + 81)
    stroke(torso.d, [(990, 500), (960, 620)], value=(100, 100, 104), alpha=120,
           width=1.6, wob=0.8, seed=seed + 82, passes=1)
    # 머리 (옆모습, 오른쪽을 본다) + 목
    dl.head_profile(head, 950, 425, 50, seed + 85, facing=1)
    # 팔: 어깨에서 핸들까지 앞으로 + 손
    dl.arm_tube(arm, [(1010, 505), (1090, 560), (1160, 615)],
                [(1032, 530), (1110, 585), (1178, 638)], seed + 90)
    hand_poly = [(1168, 610), (1196, 604), (1204, 626), (1180, 636)]
    solid(arm, [hand_poly])
    stroke(arm.d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=205,
           width=2.2, wob=1.0, seed=seed + 91)
    # 핸들·크랭크·체인링·페달 (front 레이어 — 다리 앞쪽)
    fd = front.d
    stroke(fd, [(1170, 660), (1195, 618)], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.0, seed=seed + 100, passes=1)
    stroke(fd, [(1178, 618), (1212, 610)], value=(44, 44, 48), alpha=220, width=2.6,
           wob=0.8, seed=seed + 101, passes=1)
    ring = ellipse_poly(900, 870, 42, 42, n=28)
    stroke(fd, ring + [ring[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=0.8, seed=seed + 102)
    stroke(fd, [(900, 870), (955, 905)], value=(44, 44, 48), alpha=220, width=2.6,
           wob=0.8, seed=seed + 103, passes=1)
    stroke(fd, [(900, 870), (845, 835)], value=(44, 44, 48), alpha=220, width=2.6,
           wob=0.8, seed=seed + 104, passes=1)
    for (px, py) in ((955, 905), (845, 835)):
        pedal = [(px - 22, py - 6), (px + 22, py - 6), (px + 22, py + 8), (px - 22, py + 8)]
        solid(front, [pedal])
        stroke(fd, pedal + [pedal[0]], value=(44, 44, 48), alpha=215, width=2.2,
               wob=0.6, seed=seed + 105 + int(px))
    stroke(fd, [(900, 828), (700, 800)], value=(70, 70, 74), alpha=160, width=1.8,
           wob=0.8, seed=seed + 106, passes=1)
    stroke(fd, [(900, 912), (700, 905)], value=(70, 70, 74), alpha=160, width=1.8,
           wob=0.8, seed=seed + 107, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------- 46 walk --
def _build_d_walk(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=300)
    # 골목 끝 벽 + 밝은 출입문
    end = [(560, 300), (1400, 300), (1400, 700), (560, 700)]
    solid(bg, [end])
    hatch(d, [end], angle=-40, spacing=12, value=(140, 140, 144), alpha=45,
          seed=seed + 2, dash=(16, 34, 8), width=1.5)
    stroke(d, end + [end[0]], value=(52, 52, 56), alpha=200, width=2.6,
           wob=1.2, seed=seed + 3)
    door = [(880, 420), (1040, 420), (1040, 700), (880, 700)]
    solid(bg, [door])
    hatch(d, [door], angle=80, spacing=7, value=(120, 120, 124), alpha=70,
          seed=seed + 4, dash=(10, 22, 6), width=1.4)
    stroke(d, door + [door[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=seed + 5)
    for (wx0, wy0) in ((640, 380), (1290, 470)):
        wpoly = [(wx0, wy0), (wx0 + 90, wy0), (wx0 + 90, wy0 + 110), (wx0, wy0 + 110)]
        stroke(d, wpoly + [wpoly[0]], value=(70, 70, 74), alpha=170, width=2.0,
               wob=0.8, seed=seed + 6 + int(wx0))
        stroke(d, [(wx0 + 45, wy0), (wx0 + 45, wy0 + 110)], value=(100, 100, 104),
               alpha=130, width=1.4, wob=0.6, seed=seed + 7 + int(wx0), passes=1)
    # 왼쪽 벽 (원근) + 셔터 창 + 처마선
    wall_l = [(0, 180), (560, 300), (560, 1080), (0, 1080)]
    solid(bg, [wall_l])
    hatch(d, [wall_l], angle=70, spacing=11, value=(130, 130, 134), alpha=55,
          seed=seed + 10, dash=(14, 30, 8), width=1.5)
    stroke(d, wall_l + [wall_l[0]], value=(48, 48, 52), alpha=210, width=2.8,
           wob=1.4, seed=seed + 11)
    stroke(d, [(0, 150), (560, 272)], value=(60, 60, 64), alpha=180, width=2.2,
           wob=1.0, seed=seed + 11, passes=1)
    for yy in (420, 560, 700, 840):
        stroke(d, [(0, yy), (560, yy + 40)], value=(110, 110, 114), alpha=90,
               width=1.3, wob=0.8, seed=seed + 12 + int(yy), passes=1, step=5)
    shutter = [(120, 480), (420, 520), (420, 700), (120, 700)]
    solid(bg, [shutter])
    stroke(d, shutter + [shutter[0]], value=(52, 52, 56), alpha=200, width=2.4,
           wob=1.0, seed=seed + 13)
    for sy in range(500, 690, 22):
        stroke(d, [(120, sy), (420, sy + 30)], value=(100, 100, 104), alpha=120,
               width=1.4, wob=0.6, seed=seed + 14 + sy, passes=1, step=5)
    # 오른쪽 벽 (원근) + 작은 창 + 화분 + 처마선
    wall_r = [(1920, 180), (1400, 300), (1400, 1080), (1920, 1080)]
    solid(bg, [wall_r])
    hatch(d, [wall_r], angle=70, spacing=11, value=(130, 130, 134), alpha=55,
          seed=seed + 20, dash=(14, 30, 8), width=1.5)
    stroke(d, wall_r + [wall_r[0]], value=(48, 48, 52), alpha=210, width=2.8,
           wob=1.4, seed=seed + 21)
    stroke(d, [(1920, 150), (1400, 272)], value=(60, 60, 64), alpha=180, width=2.2,
           wob=1.0, seed=seed + 21, passes=1)
    for yy in (420, 560, 700, 840):
        stroke(d, [(1920, yy), (1400, yy + 40)], value=(110, 110, 114), alpha=90,
               width=1.3, wob=0.8, seed=seed + 22 + int(yy), passes=1, step=5)
    wpoly = [(1600, 450), (1780, 450), (1780, 580), (1600, 580)]
    stroke(d, wpoly + [wpoly[0]], value=(70, 70, 74), alpha=170, width=2.0,
           wob=0.8, seed=seed + 23)
    stroke(d, [(1690, 450), (1690, 580)], value=(100, 100, 104), alpha=130,
           width=1.4, wob=0.6, seed=seed + 24, passes=1)
    # 빨랫줄 (왼쪽만, 셔터 위쪽) + 셔츠 2장
    stroke(d, [(60, 420), (540, 395)], value=(70, 70, 74), alpha=175, width=2.0,
           wob=0.8, seed=seed + 30, passes=1)
    for (sx, sy) in ((170, 412), (350, 402)):
        shirt = [(sx - 42, sy), (sx + 42, sy), (sx + 42, sy + 70), (sx - 42, sy + 70)]
        solid(bg, [shirt])
        stroke(d, shirt + [shirt[0]], value=(60, 60, 64), alpha=190, width=2.2,
               wob=1.0, seed=seed + 31 + int(sx))
        stroke(d, [(sx - 14, sy), (sx - 14, sy + 70)], value=(110, 110, 114),
               alpha=120, width=1.3, wob=0.6, seed=seed + 32 + int(sx), passes=1)
        stroke(d, [(sx + 14, sy), (sx + 14, sy + 70)], value=(110, 110, 114),
               alpha=120, width=1.3, wob=0.6, seed=seed + 33 + int(sx), passes=1)
    # 자갈 바닥
    dl.ground_hatch(bg, 700, seed + 40)
    rnd = random.Random(seed + 41)
    for k in range(26):
        cx0 = rnd.uniform(600, 1400)
        cy0 = rnd.uniform(730, 1040)
        arc = catmull([(cx0 - 42, cy0 + 10), (cx0 - 14, cy0 - 10), (cx0 + 16, cy0 - 8),
                       (cx0 + 44, cy0 + 8)], 6)
        stroke(d, arc, value=(100, 100, 104), alpha=rnd.randint(90, 140), width=1.6,
               wob=0.8, seed=seed + 42 + k, passes=1)
    # 벽 아래 고양이 (왼쪽 난간 위)
    pd = prop.d
    cat = [(250, 700), (300, 660), (330, 660), (340, 700), (340, 740), (250, 740)]
    solid(prop, [cat])
    stroke(pd, catmull(cat, 8), value=(52, 52, 56), alpha=200, width=2.4,
           wob=1.0, seed=seed + 50)
    for (ex, ey) in ((282, 664), (318, 664)):
        ear = [(ex - 8, ey), (ex, ey - 16), (ex + 8, ey)]
        stroke(pd, ear + [ear[0]], value=(52, 52, 56), alpha=195, width=2.0,
               wob=0.6, seed=seed + 51 + int(ex))
    stroke(pd, catmull([(340, 735), (380, 738), (395, 726)], 6), value=(52, 52, 56),
           alpha=195, width=2.2, wob=0.8, seed=seed + 52, passes=1)
    # 화분 (오른쪽 벽 아래)
    pot = [(1500, 820), (1600, 820), (1585, 900), (1515, 900)]
    solid(prop, [pot])
    stroke(pd, pot + [pot[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 53)
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.35
        stroke(pd, [(1550, 820), (1550 + 60 * math.cos(a), 820 + 60 * math.sin(a))],
               value=(64, 64, 68), alpha=180, width=1.8, wob=1.0,
               seed=seed + 54 + k, passes=1, step=5)
    # 인물: 골목 끝으로 걷는 뒷모습 (한 발 앞으로, 한 발 뒤로)
    dl.hair_back(head, 960, 465, 52, seed + 100)
    dl.neck_collar(head, 960, 520, seed + 101, collar=False)
    dl.neck_collar(torso, 960, 520, seed + 102, collar=True)
    dl.coat_long(torso, 872, 545, 1048, 795, seed + 103)
    for leg in ([(940, 790), (1000, 790), (1030, 850), (1052, 905), (1020, 908),
                 (990, 852), (968, 792)],
                [(920, 790), (975, 790), (940, 848), (888, 898), (862, 890),
                 (900, 840), (905, 792)]):
        solid(legs, [leg])
        hatch(legs.d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=seed + 110 + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(legs.d, catmull(leg, 8), value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=seed + 111 + int(leg[0][0]))
    for boot in ([(1010, 890), (1062, 890), (1066, 914), (1006, 914)],
                 [(852, 880), (902, 880), (906, 904), (848, 904)]):
        solid(legs, [boot])
        stroke(legs.d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=seed + 112 + int(boot[0][0]))
    dl.arm_down(arm, (882, 575), (868, 750), seed + 120)
    dl.arm_down(arm, (1038, 575), (1052, 750), seed + 121)
    dl.scarf(arm, 960, 527, seed + 122, direction=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ----------------------------------------------------------------- 47 bridge --
def _build_d_bridge(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=600)
    dl.sun(bg, 300, 180, 42, seed + 5)
    dl.cloud_puff(bg, 520, 130, 150, 55, seed + 8)
    dl.cloud_puff(bg, 900, 210, 120, 45, seed + 9)
    dl.gull(bg, 620, 260, 13, seed + 10)
    dl.gull(bg, 760, 210, 11, seed + 11)
    # 먼 강둑: 나무 + 집
    bank = [(0, 600), (1920, 600), (1920, 670), (0, 670)]
    solid(bg, [bank])
    hatch(d, [bank], angle=-40, spacing=9, value=(130, 130, 134), alpha=55,
          seed=seed + 15, dash=(14, 30, 8), width=1.5)
    stroke(d, [(0, 600), (1920, 600)], value=(70, 70, 74), alpha=180, width=2.2,
           wob=1.2, seed=seed + 16, passes=1)
    dl.tree_big(bg, 300, 610, 170, seed + 20)
    dl.tree_big(bg, 560, 610, 130, seed + 25)
    for (hx0, hy0) in ((1250, 505), (1520, 515), (1700, 510)):
        house = [(hx0, hy0), (hx0 + 110, hy0), (hx0 + 110, hy0 + 90), (hx0, hy0 + 90)]
        solid(bg, [house])
        stroke(d, house + [house[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=1.0, seed=seed + 30 + int(hx0))
        roof = [(hx0 - 8, hy0), (hx0 + 118, hy0), (hx0 + 55, hy0 - 32)]
        solid(bg, [roof])
        stroke(d, roof + [roof[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=1.0, seed=seed + 31 + int(hx0))
    # 강: 파도 + 해 반사 + 포말
    dl.waves(bg, seed + 40,
             [(720, 5), (770, 5), (820, 4), (870, 4), (930, 4), (990, 3), (1040, 3)],
             x0=60, x1=1860)
    # 파도 보강: 굵고 진한 물결 몇 줄을 더해 강을 또렷하게
    rnd_w = random.Random(seed + 44)
    for k in range(12):
        wx = rnd_w.uniform(80, 1500)
        wy = rnd_w.uniform(700, 880)
        ln = rnd_w.uniform(180, 380)
        stroke(d, [(wx, wy), (wx + ln, wy - rnd_w.uniform(0, 3))],
               value=(80, 80, 84), alpha=rnd_w.randint(150, 190), width=2.2,
               wob=0.8, seed=seed + 45 + k, passes=1, step=6)
    rnd = random.Random(seed + 45)
    for k in range(14):
        px = rnd.uniform(230, 380)
        py = rnd.uniform(700, 1000)
        ln = rnd.uniform(14, 40)
        stroke(d, [(px, py), (px + rnd.uniform(-6, 6), py + ln)], value=(80, 80, 84),
               alpha=rnd.randint(110, 170), width=2.2, wob=0.6,
               seed=seed + 46 + k, passes=1)
    for (fx, fy) in ((180, 690), (1720, 700), (900, 1010)):
        dl.foam(bg, fx, fy, seed + 50 + int(fx))
    # 다리 바닥
    dl.ground_hatch(bg, 900, seed + 55)
    # 인물: 난간에 기대어 강 보는 뒷모습 (몸은 난간 위, 팔은 난간 위로)
    dl.hair_back(head, 700, 470, 52, seed + 100)
    dl.neck_collar(head, 700, 525, seed + 101, collar=False)
    dl.neck_collar(torso, 700, 525, seed + 102, collar=True)
    dl.coat_long(torso, 612, 545, 788, 700, seed + 103)
    dl.legs_boots(legs, 700, 700, 900, seed + 104)
    # 팔: 어깨에서 앞으로 난간 위로
    dl.arm_tube(arm, [(640, 560), (622, 600), (606, 640)],
                [(662, 582), (646, 622), (632, 648)], seed + 110)
    dl.arm_tube(arm, [(760, 560), (778, 600), (794, 640)],
                [(738, 582), (754, 622), (768, 648)], seed + 111)
    for (hx, hy) in ((606, 644), (794, 644)):
        hand_poly = [(hx - 14, hy - 6), (hx + 14, hy - 6), (hx + 16, hy + 12),
                     (hx - 12, hy + 14)]
        solid(arm, [hand_poly])
        stroke(arm.d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=205,
               width=2.2, wob=1.0, seed=seed + 112 + int(hx))
    # 난간 (front 레이어 — 인물 앞쪽): 상단 레일 + 난간살 + 기둥
    fd = front.d
    rail = [(60, 640), (1860, 640), (1860, 662), (60, 662)]
    solid(front, [rail])
    stroke(fd, rail + [rail[0]], value=(42, 42, 46), alpha=220, width=3.0,
           wob=1.2, seed=seed + 120)
    for bx in range(120, 1860, 90):
        stroke(fd, [(bx, 662), (bx, 900)], value=(60, 60, 64), alpha=190, width=2.0,
               wob=0.8, seed=seed + 121 + bx, passes=1)
    for px in (300, 960, 1620):
        post = [(px - 10, 600), (px + 10, 600), (px + 10, 900), (px - 10, 900)]
        solid(front, [post])
        stroke(fd, post + [post[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.0, seed=seed + 122 + int(px))
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ----------------------------------------------------------------- 48 market --
def _build_d_market(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=420)
    # 만국기 (오른쪽 위만)
    stroke(d, [(1000, 150), (1900, 130)], value=(70, 70, 74), alpha=170, width=2.0,
           wob=0.8, seed=seed + 5, passes=1)
    for kx in range(1060, 1900, 105):
        flag = [(kx, 148), (kx + 34, 146), (kx + 17, 182)]
        solid(bg, [flag])
        stroke(d, flag + [flag[0]], value=(64, 64, 68), alpha=185, width=2.0,
               wob=0.8, seed=seed + 6 + kx)
    # 먼 가판대 실루엣 (왼쪽 뒤) + 지붕선
    for (sx0, sy0) in ((120, 480), (420, 500)):
        stall = [(sx0, sy0), (sx0 + 200, sy0), (sx0 + 200, sy0 + 150), (sx0, sy0 + 150)]
        solid(bg, [stall])
        hatch(d, [stall], angle=-40, spacing=10, value=(140, 140, 144), alpha=45,
              seed=seed + 10 + int(sx0), dash=(16, 34, 8), width=1.5)
        stroke(d, stall + [stall[0]], value=(70, 70, 74), alpha=170, width=2.2,
               wob=1.0, seed=seed + 11 + int(sx0))
        stroke(d, [(sx0 - 10, sy0), (sx0 + 210, sy0), (sx0 + 100, sy0 - 36)],
               value=(70, 70, 74), alpha=170, width=2.2, wob=1.0,
               seed=seed + 12 + int(sx0), passes=1)
    # 어닝 (오른쪽만 — 말풍선 영역 피함): 줄무늬 + 주름 가장자리
    pd = prop.d
    awn = [(950, 250), (1800, 250), (1800, 370), (950, 370)]
    solid(prop, [awn])
    stroke(pd, awn + [awn[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.2, seed=seed + 20)
    for kx in range(950, 1800, 85):
        stripe = [(kx, 250), (kx + 42, 250), (kx + 42, 370), (kx, 370)]
        fill_ink(pd, [stripe], angle=62, value=(60, 60, 64), alpha=120,
                 seed=seed + 21 + kx, spacing=3.0, width=2.2)
    for kx in range(950, 1800, 42):
        arc = catmull([(kx, 370), (kx + 21, 392), (kx + 42, 370)], 5)
        stroke(pd, arc, value=(52, 52, 56), alpha=200, width=2.2, wob=0.8,
               seed=seed + 22 + kx, passes=1)
    # 어닝 기둥
    for px in (980, 1770):
        stroke(pd, [(px, 370), (px, 880)], value=(52, 52, 56), alpha=205, width=3.0,
               wob=1.0, seed=seed + 25 + int(px), passes=1)
    # 가판대 카운터 + 판자
    counter = [(150, 700), (1800, 700), (1800, 880), (150, 880)]
    solid(prop, [counter])
    hatch(pd, [counter], angle=4, spacing=9, value=(126, 126, 130), alpha=70,
          seed=seed + 30, dash=(18, 40, 12), width=1.3)
    stroke(pd, counter + [counter[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=seed + 31)
    top = [(140, 688), (1810, 688), (1810, 712), (140, 712)]
    solid(prop, [top])
    stroke(pd, top + [top[0]], value=(42, 42, 46), alpha=220, width=2.8,
           wob=1.0, seed=seed + 32)
    for vx in range(350, 1800, 220):
        stroke(pd, [(vx, 712), (vx, 880)], value=(92, 92, 96), alpha=150, width=1.6,
               wob=0.8, seed=seed + 33 + vx, passes=1)
    # 가격표 (작은 판 3개)
    for (bx, by) in ((420, 560), (760, 560), (1080, 555)):
        stroke(pd, [(bx, by + 40), (bx, by + 92)], value=(60, 60, 64), alpha=185,
               width=2.0, wob=0.6, seed=seed + 35 + int(bx), passes=1)
        board = [(bx - 46, by), (bx + 46, by), (bx + 46, by + 40), (bx - 46, by + 40)]
        solid(prop, [board])
        stroke(pd, board + [board[0]], value=(48, 48, 52), alpha=210, width=2.2,
               wob=0.8, seed=seed + 36 + int(bx))
        stroke(pd, [(bx - 30, by + 20), (bx + 30, by + 20)], value=(90, 90, 94),
               alpha=150, width=1.6, wob=0.6, seed=seed + 37 + int(bx), passes=1)
    # 과일·채소 더미 (카운터 위)
    def _mound(cx, cy, r, n, seed_m):
        rnd = random.Random(seed_m)
        for k in range(n):
            ox = rnd.uniform(-62, 62)
            oy = rnd.uniform(-34, 6)
            rr = rnd.uniform(r * 0.7, r)
            circ = ellipse_poly(cx + ox, cy + oy, rr, rr, n=14)
            solid(prop, [circ])
            stroke(pd, circ + [circ[0]], value=(56, 56, 60), alpha=190, width=2.0,
                   wob=0.8, seed=seed_m + k)
    _mound(500, 660, 20, 9, seed + 40)
    _mound(830, 660, 19, 9, seed + 50)
    # 채소: 잎사귀 덩어리
    for (gx, gy) in ((1120, 650), (1180, 640), (1150, 665)):
        q = blob(gx, gy, 42, 26, bumps=6, seed=seed + 60 + int(gx), amp=0.18)
        solid(prop, [q])
        hatch(pd, [q], angle=-40, spacing=8, value=(120, 120, 124), alpha=65,
              seed=seed + 61 + int(gx), dash=(12, 26, 6), width=1.4)
        stroke(pd, q + [q[0]], value=(56, 56, 60), alpha=190, width=2.2,
               wob=1.2, seed=seed + 62 + int(gx))
    # 저울 (카운터 오른쪽, 인물 옆)
    stroke(pd, [(1580, 688), (1580, 620)], value=(52, 52, 56), alpha=200, width=2.4,
           wob=0.8, seed=seed + 70, passes=1)
    stroke(pd, [(1530, 620), (1630, 620)], value=(52, 52, 56), alpha=200, width=2.4,
           wob=0.8, seed=seed + 71, passes=1)
    for (px, py) in ((1540, 640), (1620, 640)):
        pan = catmull([(px - 30, py), (px, py + 18), (px + 30, py)], 5)
        stroke(pd, pan, value=(56, 56, 60), alpha=195, width=2.2, wob=0.8,
               seed=seed + 72 + int(px), passes=1)
        stroke(pd, [(px, 620), (px - 28, py)], value=(70, 70, 74), alpha=170,
               width=1.6, wob=0.6, seed=seed + 73 + int(px), passes=1)
        stroke(pd, [(px, 620), (px + 28, py)], value=(70, 70, 74), alpha=170,
               width=1.6, wob=0.6, seed=seed + 74 + int(px), passes=1)
    # 상자 (카운터 아래)
    for (cx0, cy0) in ((250, 900), (1450, 900)):
        crate = [(cx0, cy0), (cx0 + 220, cy0), (cx0 + 220, cy0 + 90), (cx0, cy0 + 90)]
        solid(prop, [crate])
        stroke(pd, crate + [crate[0]], value=(48, 48, 52), alpha=210, width=2.4,
               wob=1.0, seed=seed + 80 + int(cx0))
        stroke(pd, [(cx0, cy0 + 45), (cx0 + 220, cy0 + 45)], value=(90, 90, 94),
               alpha=150, width=1.6, wob=0.8, seed=seed + 81 + int(cx0), passes=1)
        stroke(pd, [(cx0 + 110, cy0), (cx0 + 110, cy0 + 90)], value=(90, 90, 94),
               alpha=150, width=1.6, wob=0.8, seed=seed + 82 + int(cx0), passes=1)
    dl.ground_hatch(bg, 880, seed + 90)
    # 인물: 가판대 앞에 선 뒷모습, 오른팔을 뻗어 물건을 고른다
    dl.hair_back(head, 1300, 460, 52, seed + 100)
    dl.neck_collar(head, 1300, 515, seed + 101, collar=False)
    dl.neck_collar(torso, 1300, 515, seed + 102, collar=True)
    dl.coat_long(torso, 1212, 545, 1388, 790, seed + 103)
    dl.legs_boots(legs, 1300, 790, 900, seed + 104)
    dl.arm_down(arm, (1378, 575), (1392, 750), seed + 110)
    # 오른팔(보는 사람 기준 왼쪽 어깨)에서 채소 쪽으로 뻗는다 — 등을 가로지르지 않게
    dl.arm_tube(arm, [(1222, 575), (1185, 620), (1150, 660)],
                [(1244, 600), (1205, 645), (1170, 682)], seed + 111)
    hand_poly = [(1138, 652), (1166, 644), (1176, 664), (1152, 674)]
    solid(arm, [hand_poly])
    stroke(arm.d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=205,
           width=2.2, wob=1.0, seed=seed + 112)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# -------------------------------------------------------------- 49 bookstore --
def _build_d_bookstore(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 벽
    wall = [(0, 0), (1920, 0), (1920, 880), (0, 880)]
    solid(bg, [wall])
    hatch(d, [wall], angle=-40, spacing=16, value=(150, 150, 154), alpha=32,
          seed=seed + 1, dash=(18, 40, 10), width=1.4)
    # 책장 (왼쪽): 틀 + 4단 선반 + 책등
    pd = prop.d
    shelf = [(60, 280), (980, 280), (980, 880), (60, 880)]
    solid(prop, [shelf])
    stroke(pd, shelf + [shelf[0]], value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.2, seed=seed + 10)
    rnd = random.Random(seed + 11)
    for row_y in (400, 530, 660, 790):
        stroke(pd, [(60, row_y), (980, row_y)], value=(48, 48, 52), alpha=210,
               width=2.6, wob=1.0, seed=seed + 12 + int(row_y), passes=1)
        x = 78
        while x < 950:
            bw = rnd.uniform(18, 34)
            bh = rnd.uniform(62, 108)
            top = row_y - bh
            lean = rnd.uniform(-8, 8) if rnd.random() < 0.18 else 0
            spine = [(x, top), (x + bw + lean, top), (x + bw, row_y), (x, row_y)]
            if rnd.random() < 0.45:
                fill_ink(pd, [spine], angle=62, value=(60, 60, 64), alpha=110,
                         seed=seed + 13 + int(x) + int(row_y), spacing=3.0, width=2.2)
            else:
                solid(prop, [spine])
            stroke(pd, spine + [spine[0]], value=(56, 56, 60), alpha=190, width=1.9,
                   wob=0.8, seed=seed + 14 + int(x) + int(row_y))
            stroke(pd, [(x + 4, top + 16), (x + bw + lean - 2, top + 16)],
                   value=(100, 100, 104), alpha=120, width=1.3, wob=0.5,
                   seed=seed + 15 + int(x) + int(row_y), passes=1)
            x += bw + rnd.uniform(2, 7)
        # 눕힌 책 더미
        if row_y in (530, 790):
            bx0 = 830 if row_y == 530 else 700
            for k in range(3):
                stack = [(bx0, row_y - 14 - k * 15), (bx0 + 110, row_y - 14 - k * 15),
                         (bx0 + 110, row_y - 2 - k * 15), (bx0, row_y - 2 - k * 15)]
                solid(prop, [stack])
                stroke(pd, stack + [stack[0]], value=(56, 56, 60), alpha=190,
                       width=1.9, wob=0.8, seed=seed + 16 + int(row_y) + k)
    # 사다리 (책장 오른쪽에 기대어)
    stroke(pd, [(850, 300), (800, 880)], value=(48, 48, 52), alpha=210, width=2.6,
           wob=1.0, seed=seed + 20, passes=1)
    stroke(pd, [(950, 300), (920, 880)], value=(48, 48, 52), alpha=210, width=2.6,
           wob=1.0, seed=seed + 21, passes=1)
    for k in range(6):
        yy = 380 + k * 82
        t = (yy - 300) / 580
        x0 = 850 + (800 - 850) * t
        x1 = 950 + (920 - 950) * t
        stroke(pd, [(x0, yy), (x1, yy)], value=(64, 64, 68), alpha=185, width=2.0,
               wob=0.8, seed=seed + 22 + k, passes=1)
    # 오른쪽 벽: 액자 그림 + 벽등
    frame = [(1300, 480), (1700, 480), (1700, 700), (1300, 700)]
    solid(prop, [frame])
    stroke(pd, frame + [frame[0]], value=(46, 46, 50), alpha=215, width=2.8,
           wob=1.0, seed=seed + 30)
    stroke(pd, [(1330, 510), (1670, 510), (1670, 670), (1330, 670)],
           value=(80, 80, 84), alpha=160, width=1.6, wob=0.8, seed=seed + 31, passes=1)
    stroke(pd, [(1330, 620), (1500, 560), (1670, 620)], value=(80, 80, 84),
           alpha=160, width=1.8, wob=0.8, seed=seed + 32, passes=1)
    dl.sun(prop, 1600, 545, 18, seed + 33, rays=False)
    dl.gull(prop, 1420, 560, 8, seed + 34)
    lamp = [(1190, 470), (1230, 470), (1222, 500), (1198, 500)]
    solid(prop, [lamp])
    stroke(pd, lamp + [lamp[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=seed + 35)
    stroke(pd, [(1210, 500), (1210, 540)], value=(60, 60, 64), alpha=185, width=2.0,
           wob=0.6, seed=seed + 36, passes=1)
    # 바닥: 러그 + 쌓인 책
    rug = ellipse_poly(650, 920, 260, 34, n=28)
    stroke(d, rug + [rug[0]], value=(90, 90, 94), alpha=140, width=1.8,
           wob=1.2, seed=seed + 40, passes=1)
    for k in range(4):
        stack = [(200, 880 - k * 24 - 22), (200 + 150 - k * 8, 880 - k * 24 - 22),
                 (200 + 150 - k * 8, 880 - k * 24), (200, 880 - k * 24)]
        solid(prop, [stack])
        stroke(pd, stack + [stack[0]], value=(56, 56, 60), alpha=190, width=2.0,
               wob=0.8, seed=seed + 41 + k)
    dl.ground_hatch(bg, 880, seed + 45)
    # 인물: 책장 앞 뒷모습, 오른팔을 들어 책을 고른다
    dl.hair_back(head, 650, 460, 52, seed + 100)
    dl.neck_collar(head, 650, 515, seed + 101, collar=False)
    dl.neck_collar(torso, 650, 515, seed + 102, collar=True)
    dl.coat_long(torso, 562, 545, 738, 790, seed + 103)
    dl.legs_boots(legs, 650, 790, 900, seed + 104)
    dl.arm_down(arm, (572, 575), (558, 750), seed + 110)
    dl.arm_point(arm, (700, 560), (770, 480), (830, 415), seed + 111)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------ 50 street_cafe --
def _build_d_street_cafe(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed + 1, bottom=440)
    # 전등 줄 (오른쪽 위만)
    stroke(d, [(1050, 170), (1900, 140)], value=(70, 70, 74), alpha=170, width=2.0,
           wob=0.8, seed=seed + 5, passes=1)
    for kx in range(1120, 1900, 130):
        bulb = ellipse_poly(kx, 168, 7, 10, n=12)
        stroke(d, bulb + [bulb[0]], value=(70, 70, 74), alpha=175, width=1.8,
               wob=0.6, seed=seed + 6 + kx, passes=1)
        stroke(d, [(kx, 160), (kx, 148)], value=(90, 90, 94), alpha=140, width=1.4,
               wob=0.5, seed=seed + 7 + kx, passes=1)
    # 상점 (왼쪽, 말풍선 아래부터): 처마 + 쇼윈도 + 문
    shop = [(60, 440), (900, 440), (900, 880), (60, 880)]
    solid(bg, [shop])
    hatch(d, [shop], angle=-40, spacing=12, value=(140, 140, 144), alpha=45,
          seed=seed + 10, dash=(16, 34, 8), width=1.5)
    stroke(d, shop + [shop[0]], value=(48, 48, 52), alpha=210, width=2.6,
           wob=1.2, seed=seed + 11)
    awn = [(80, 480), (880, 480), (880, 540), (80, 540)]
    solid(bg, [awn])
    stroke(d, awn + [awn[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.0, seed=seed + 12)
    for kx in range(80, 880, 80):
        stripe = [(kx, 480), (kx + 40, 480), (kx + 40, 540), (kx, 540)]
        fill_ink(d, [stripe], angle=62, value=(60, 60, 64), alpha=110,
                 seed=seed + 13 + kx, spacing=3.0, width=2.2)
    win = [(120, 580), (620, 580), (620, 800), (120, 800)]
    stroke(d, win + [win[0]], value=(56, 56, 60), alpha=195, width=2.4,
           wob=1.0, seed=seed + 14)
    # 쇼윈도 안 물건: 항아리·컵 실루엣
    for (jx, jy, jw, jh) in ((180, 700, 60, 90), (300, 720, 50, 70), (420, 710, 66, 80)):
        jar = [(jx, jy), (jx + jw, jy), (jx + jw, jy + jh), (jx, jy + jh)]
        solid(bg, [jar])
        stroke(d, jar + [jar[0]], value=(64, 64, 68), alpha=180, width=2.0,
               wob=0.8, seed=seed + 15 + int(jx))
    door = [(700, 580), (860, 580), (860, 880), (700, 880)]
    stroke(d, door + [door[0]], value=(52, 52, 56), alpha=205, width=2.6,
           wob=1.0, seed=seed + 16)
    dot = ellipse_poly(840, 730, 4, 4, n=10)
    stroke(d, dot + [dot[0]], value=(52, 52, 56), alpha=195, width=1.8,
           wob=0.5, seed=seed + 17, passes=1)
    # 멀리 걷는 사람 (작은 뒷모습, 상점과 테이블 사이 길 위)
    px, py, s = 1000, 810, 0.5
    sh = int(120 * s)
    body = [(px - 11, py - sh), (px + 11, py - sh), (px + 13, py), (px - 13, py)]
    solid(bg, [body])
    stroke(d, body + [body[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=1.0, seed=seed + 18)
    hcirc = ellipse_poly(px, py - sh - 9, 10, 10, n=14)
    solid(bg, [hcirc])
    stroke(d, hcirc + [hcirc[0]], value=(52, 52, 56), alpha=195, width=2.0,
           wob=0.8, seed=seed + 19)
    dl.ground_hatch(bg, 880, seed + 20)
    # 파라솔 (prop): 주름 캐노피 + 기둥
    pd = prop.d
    canopy = [(950, 320), (1010, 230), (1180, 190), (1375, 175), (1570, 190),
              (1740, 230), (1800, 320), (1720, 320), (1640, 300), (1560, 320),
              (1480, 300), (1400, 320), (1320, 300), (1240, 320), (1160, 300),
              (1080, 320), (1000, 300)]
    solid(prop, [canopy])
    hatch(pd, [canopy], angle=-40, spacing=11, value=(132, 132, 136), alpha=55,
          seed=seed + 30, dash=(16, 34, 8), width=1.5)
    stroke(pd, catmull(canopy, 10), value=(44, 44, 48), alpha=220, width=3.0,
           wob=1.4, seed=seed + 31)
    for ex in (1010, 1180, 1570, 1740):
        stroke(pd, [(1375, 185), (ex, 300)], value=(90, 90, 94), alpha=140,
               width=1.6, wob=0.8, seed=seed + 32 + int(ex), passes=1)
    stroke(pd, [(1375, 320), (1375, 700)], value=(52, 52, 56), alpha=205, width=3.0,
           wob=1.0, seed=seed + 33, passes=1)
    # 테이블 + 의자
    table = [(1180, 690), (1600, 690), (1600, 718), (1180, 718)]
    solid(prop, [table])
    stroke(pd, table + [table[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.0, seed=seed + 40)
    hatch(pd, [table], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=seed + 41, dash=(18, 40, 12), width=1.3)
    stroke(pd, [(1380, 718), (1380, 880)], value=(52, 52, 56), alpha=205, width=3.0,
           wob=1.0, seed=seed + 42, passes=1)
    base = ellipse_poly(1390, 882, 70, 12, n=20)
    stroke(pd, base + [base[0]], value=(56, 56, 60), alpha=190, width=2.2,
           wob=1.0, seed=seed + 43, passes=1)
    chair = [(1100, 520), (1140, 520), (1140, 664), (1100, 664)]
    solid(prop, [chair])
    stroke(pd, chair + [chair[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 44)
    # 컵 + 김 (handprop 레이어)
    cup = [(1455, 648), (1505, 648), (1498, 690), (1462, 690)]
    solid(handprop, [cup])
    stroke(handprop.d, cup + [cup[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=0.8, seed=seed + 50)
    stroke(handprop.d, [(1505, 658), (1522, 662), (1520, 676)],
           value=(60, 60, 64), alpha=185, width=2.0, wob=0.6, seed=seed + 51, passes=1)
    saucer = ellipse_poly(1480, 692, 42, 8, n=18)
    stroke(handprop.d, saucer + [saucer[0]], value=(60, 60, 64), alpha=185,
           width=2.0, wob=0.8, seed=seed + 52, passes=1)
    for (sx0, sy0) in ((1468, 640), (1492, 636)):
        steam = catmull([(sx0, sy0), (sx0 + 8, sy0 - 16), (sx0 - 4, sy0 - 32),
                         (sx0 + 6, sy0 - 48)], 6)
        stroke(handprop.d, steam, value=(90, 90, 94), alpha=150, width=1.8,
               wob=0.8, seed=seed + 53 + int(sx0), passes=1)
    # 화분 (오른쪽)
    pot = [(1720, 820), (1820, 820), (1805, 900), (1735, 900)]
    solid(prop, [pot])
    stroke(pd, pot + [pot[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 60)
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.35
        stroke(pd, [(1770, 820), (1770 + 55 * math.cos(a), 820 + 55 * math.sin(a))],
               value=(64, 64, 68), alpha=180, width=1.8, wob=1.0,
               seed=seed + 61 + k, passes=1, step=5)
        fl = ellipse_poly(1770 + 55 * math.cos(a), 820 + 55 * math.sin(a), 7, 7, n=12)
        stroke(pd, fl + [fl[0]], value=(70, 70, 74), alpha=175, width=1.8,
               wob=0.6, seed=seed + 62 + k, passes=1)
    # 인물: 테이블에 앉아 오른쪽을 보며 커피컵에 손을 뻗는다
    _sit_profile(legs, torso, head, arm, 1300, 664, 880, 1, seed + 100,
                 reach=(1452, 656))
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 등록 ----
CUSTOM_BUILDERS = {
    "d_subway": _build_d_subway,
    "d_bus": _build_d_bus,
    "d_station": _build_d_station,
    "d_street": _build_d_street,
    "d_bicycle": _build_d_bicycle,
    "d_walk": _build_d_walk,
    "d_bridge": _build_d_bridge,
    "d_market": _build_d_market,
    "d_bookstore": _build_d_bookstore,
    "d_street_cafe": _build_d_street_cafe,
}

BUBBLE = {
    "subway": {"bubble": (1420.0, 235.0), "rx": 400.0, "ry": 185.0, "head": (630, 459)},
    "bus": {"bubble": (500.0, 240.0), "rx": 400.0, "ry": 185.0, "head": (1340, 459)},
    "station": {"bubble": (1420.0, 245.0), "rx": 400.0, "ry": 185.0, "head": (710, 459)},
    "street": {"bubble": (520.0, 240.0), "rx": 400.0, "ry": 185.0, "head": (1250, 452)},
    "bicycle": {"bubble": (500.0, 235.0), "rx": 400.0, "ry": 185.0, "head": (950, 425)},
    "walk": {"bubble": (1420.0, 245.0), "rx": 400.0, "ry": 185.0, "head": (960, 465)},
    "bridge": {"bubble": (1420.0, 240.0), "rx": 400.0, "ry": 185.0, "head": (700, 470)},
    "market": {"bubble": (520.0, 240.0), "rx": 400.0, "ry": 185.0, "head": (1300, 460)},
    "bookstore": {"bubble": (1400.0, 245.0), "rx": 400.0, "ry": 185.0, "head": (650, 460)},
    "street_cafe": {"bubble": (500.0, 240.0), "rx": 400.0, "ry": 185.0, "head": (1310, 459)},
}
