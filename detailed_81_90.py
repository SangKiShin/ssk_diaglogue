#!/usr/bin/env python3
"""81-90번 씬 세밀화 (사람·관계) — 목탄화 스타일, 처음부터 다시 그리기.

원본 템플릿(pose_lib.draw_head/draw_torso/...)은 쓰지 않는다.
detail_lib 헬퍼 + engine 원시 함수로 각 씬을 개별 구성한다.
주의: 빌더 안에서 로컬 변수명을 rx/ry로 쓰지 말 것.
"""
import math
import random

import pose_lib as pl
import detail_lib as dl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid


# ------------------------------------------------------------------ 공용 ----
def _wall(ly, seed, line_y=620, floor_y=900):
    """실내 벽선 + 바닥 해칭."""
    d = ly.d
    stroke(d, [(60, line_y), (1860, line_y)], value=(150, 150, 154), alpha=60,
           width=1.4, wob=1.2, seed=seed, passes=1)
    dl.ground_hatch(ly, floor_y, seed + 1)


def _window(ly, x0, y0, x1, y1, seed, night=False):
    """창문: 프레임 + 십자창살 + 안쪽 하늘."""
    d = ly.d
    win = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    solid(ly, [win])
    if night:
        hatch(d, [win], angle=-40, spacing=8, value=(120, 120, 124), alpha=70,
              seed=seed, dash=(16, 34, 8), width=1.5)
    else:
        hatch(d, [win], angle=-40, spacing=14, value=(150, 150, 154), alpha=40,
              seed=seed, dash=(18, 40, 10), width=1.4)
    stroke(d, win + [win[0]], value=(46, 46, 50), alpha=215, width=3.0,
           wob=1.0, seed=seed + 1)
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    stroke(d, [(mx, y0), (mx, y1)], value=(60, 60, 64), alpha=190, width=2.2,
           wob=0.8, seed=seed + 2, passes=1)
    stroke(d, [(x0, my), (x1, my)], value=(60, 60, 64), alpha=190, width=2.2,
           wob=0.8, seed=seed + 3, passes=1)
    if night:
        dl.moon(ly, x0 + (x1 - x0) // 4, y0 + (y1 - y0) // 4, 22, seed + 4)
    else:
        dl.sun(ly, x0 + (x1 - x0) * 3 // 4, y0 + (y1 - y0) // 4, 24, seed + 4, rays=False)


def _picture(ly, x0, y0, x1, y1, seed, kind="hills"):
    """벽에 걸린 작은 액자 그림."""
    d = ly.d
    fr = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    solid(ly, [fr])
    stroke(d, fr + [fr[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=seed)
    if kind == "hills":
        hills = catmull([(x0 + 8, y1 - 20), (x0 + 40, y0 + 30), (x0 + 80, y1 - 34),
                         (x0 + 120, y0 + 26), (x1 - 8, y1 - 24)], 6)
        stroke(d, hills, value=(80, 80, 84), alpha=170, width=2.0, wob=1.0,
               seed=seed + 1, passes=1)
        dl.sun(ly, x1 - 34, y0 + 26, 12, seed + 2, rays=False)
    else:  # 꽃
        for (fx, fy) in ((x0 + 40, y0 + 44), (x0 + 80, y0 + 36), (x0 + 116, y0 + 48)):
            fl = ellipse_poly(fx, fy, 10, 10, n=12)
            stroke(d, fl + [fl[0]], value=(80, 80, 84), alpha=170, width=1.8,
                   wob=0.8, seed=seed + 3 + int(fx), passes=1)
            stroke(d, [(fx, fy + 10), (fx, y1 - 14)], value=(90, 90, 94),
                   alpha=150, width=1.6, wob=0.8, seed=seed + 4 + int(fx), passes=1)


def _cat_sit(ly, cx, y_base, seed, facing=1):
    """옆모습 앉은 고양이: 삼각 귀·수염·감싼 꼬리.
    (cx, y_base)는 몸 중심 아래. facing=1이면 오른쪽을 본다."""
    d = ly.d
    f = facing
    # 몸: 앉은 덩어리 (뒤는 둥글고 앞은 곧다)
    body = [(cx - 62 * f, y_base), (cx - 66 * f, y_base - 78),
            (cx - 40 * f, y_base - 128), (cx + 6 * f, y_base - 132),
            (cx + 42 * f, y_base - 118), (cx + 52 * f, y_base - 60),
            (cx + 52 * f, y_base)]
    solid(ly, [body])
    hatch(d, [body], angle=-40, spacing=9, value=(130, 130, 134), alpha=55,
          seed=seed, dash=(14, 30, 8), width=1.4)
    stroke(d, catmull(body, 8), value=(42, 42, 46), alpha=220, width=2.8,
           wob=1.2, seed=seed + 1)
    # 앞다리: 곧게 선 두 줄
    for off in (18, 38):
        stroke(d, [(cx + off * f, y_base - 58), (cx + off * f, y_base - 2)],
               value=(52, 52, 56), alpha=200, width=2.2, wob=0.8,
               seed=seed + 2 + off, passes=1)
    # 머리: 동그란 머리 + 삼각 귀 2개
    hx, hy = cx + 22 * f, y_base - 158
    hd = ellipse_poly(hx, hy, 34, 32, n=24)
    solid(ly, [hd])
    stroke(d, hd + [hd[0]], value=(42, 42, 46), alpha=220, width=2.8,
           wob=1.0, seed=seed + 3)
    for (ex0, ey0) in ((hx - 22, hy - 26), (hx + 12, hy - 30)):
        ear = [(ex0, ey0 + 12), (ex0 + 8, ey0 - 16), (ex0 + 20, ey0 + 6)]
        solid(ly, [ear])
        stroke(d, ear + [ear[0]], value=(46, 46, 50), alpha=210, width=2.2,
               wob=0.8, seed=seed + 4 + int(ex0))
        inner = [(ex0 + 5, ey0 + 4), (ex0 + 9, ey0 - 8), (ex0 + 14, ey0 + 2)]
        stroke(d, inner + [inner[0]], value=(90, 90, 94), alpha=150, width=1.5,
               wob=0.6, seed=seed + 5 + int(ex0), passes=1)
    # 감은 눈 + 코 + 수염
    stroke(d, catmull([(hx + 8 * f - 10, hy - 4), (hx + 8 * f, hy + 2),
                       (hx + 8 * f + 10, hy - 4)], 5),
           value=(48, 48, 52), alpha=215, width=2.2, wob=0.7, seed=seed + 6)
    nose = [(hx + 26 * f - 5, hy + 8), (hx + 26 * f + 5, hy + 8), (hx + 26 * f, hy + 15)]
    stroke(d, nose + [nose[0]], value=(60, 60, 64), alpha=190, width=1.8,
           wob=0.6, seed=seed + 7, passes=1)
    for k in range(3):
        wy = hy + 4 + k * 7
        stroke(d, [(hx + 24 * f, wy), (hx + 62 * f, wy - 8 + k * 6)],
               value=(100, 100, 104), alpha=140, width=1.4, wob=0.6,
               seed=seed + 8 + k, passes=1)
    # 감싼 꼬리: 몸 앞쪽을 따라 말린 곡선
    tail = catmull([(cx - 58 * f, y_base - 6), (cx - 78 * f, y_base - 26),
                    (cx - 60 * f, y_base - 52), (cx - 30 * f, y_base - 46),
                    (cx + 6 * f, y_base - 30), (cx + 44 * f, y_base - 12)], 8)
    stroke(d, tail, value=(46, 46, 50), alpha=210, width=2.6, wob=1.0,
           seed=seed + 12)
    tip = ellipse_poly(cx + 44 * f, y_base - 12, 7, 7, n=10)
    solid(ly, [tip])
    stroke(d, tip + [tip[0]], value=(50, 50, 54), alpha=200, width=1.8,
           wob=0.5, seed=seed + 13, passes=1)


def _suitcase(ly, x, y_base, seed, big=True):
    """여행 가방: 몸통 + 손잡이 + 바퀴 + 잠금띠."""
    d = ly.d
    w, h = (120, 170) if big else (96, 130)
    box = [(x, y_base - h), (x + w, y_base - h), (x + w, y_base), (x, y_base)]
    solid(ly, [box])
    hatch(d, [box], angle=-40, spacing=10, value=(130, 130, 134), alpha=55,
          seed=seed, dash=(14, 30, 8), width=1.4)
    stroke(d, box + [box[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.0, seed=seed + 1)
    stroke(d, [(x + w // 2, y_base - h), (x + w // 2, y_base)],
           value=(90, 90, 94), alpha=150, width=1.8, wob=0.7,
           seed=seed + 2, passes=1)
    handle = [(x + w // 2 - 22, y_base - h), (x + w // 2 - 22, y_base - h - 26),
              (x + w // 2 + 22, y_base - h - 26), (x + w // 2 + 22, y_base - h)]
    stroke(d, handle, value=(52, 52, 56), alpha=200, width=2.4, wob=0.8,
           seed=seed + 3, passes=1)
    for wx in (x + 14, x + w - 14):
        wh = ellipse_poly(wx, y_base + 2, 9, 9, n=12)
        stroke(d, wh + [wh[0]], value=(50, 50, 54), alpha=200, width=2.0,
               wob=0.5, seed=seed + 4 + int(wx), passes=1)

# ------------------------------------------------------------------ 81 전화 ----
def _build_d_phone(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    sd = int(seed) + 8100
    # 실내: 저녁 창문(왼쪽) + 벽 액자 + 탁자 위 충전기
    _wall(bg, sd)
    _window(bg, 130, 150, 470, 460, sd + 10, night=True)
    dl.stars(bg, sd + 20, bubble=(bubble_c[0], bubble_c[1], rx * 1.15, ry * 1.15),
             n=18, y_max=430, avoid=[(300, 305, 130)])
    _picture(prop, 1650, 500, 1840, 640, sd + 30, kind="flower")
    # 탁자 + 휴대폰 거치대 (오른쪽 아래)
    table = [(1560, 700), (1860, 700), (1860, 726), (1560, 726)]
    solid(prop, [table])
    stroke(prop.d, table + [table[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=sd + 40)
    for lx in (1590, 1820):
        stroke(prop.d, [(lx, 726), (lx - 6, 900)], value=(50, 50, 54),
               alpha=205, width=2.4, wob=1.0, seed=sd + 41 + lx, passes=1)
    # 탁자 위 작은 시계 + 책
    clk = ellipse_poly(1640, 668, 26, 26, n=20)
    solid(prop, [clk])
    stroke(prop.d, clk + [clk[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=sd + 50)
    stroke(prop.d, [(1640, 668), (1640, 650)], value=(70, 70, 74), alpha=180,
           width=2.0, wob=0.5, seed=sd + 51, passes=1)
    stroke(prop.d, [(1640, 668), (1654, 674)], value=(70, 70, 74), alpha=180,
           width=2.0, wob=0.5, seed=sd + 52, passes=1)
    book = [(1720, 676), (1840, 676), (1840, 700), (1720, 700)]
    solid(prop, [book])
    stroke(prop.d, book + [book[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=sd + 53)
    # 인물: 오른쪽을 보는 옆모습, 머리 중심 (680, 452)
    dl.legs_boots(legs, 680, 782, 900, sd + 60)
    # 상의: 곧은 셔츠 + 주름 + 단추
    shirt = [(596, 560), (764, 560), (776, 660), (784, 790), (576, 790), (584, 660)]
    solid(torso, [shirt])
    hatch(torso.d, [shirt], angle=-40, spacing=12, value=(132, 132, 136),
          alpha=55, seed=sd + 70, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(shirt, 8), value=(40, 40, 44), alpha=222,
           width=3.0, wob=1.4, seed=sd + 71)
    stroke(torso.d, [(680, 575), (680, 790)], value=(90, 90, 94), alpha=130,
           width=1.8, wob=0.8, seed=sd + 72, passes=1)
    for by in (620, 670, 720):
        dot = ellipse_poly(680, by, 4, 4, n=10)
        stroke(torso.d, dot + [dot[0]], value=(70, 70, 74), alpha=170,
               width=1.6, wob=0.5, seed=sd + 73 + by, passes=1)
    for (fx0, fy0, fx1, fy1) in ((616, 640, 606, 780), (744, 640, 756, 780)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                                 (fx1, fy1)], 6), value=(100, 100, 104), alpha=120,
               width=1.6, wob=0.8, seed=sd + 74 + fx0, passes=1)
    dl.neck_collar(head, 680, 522, sd + 80)
    dl.head_profile(head, 680, 452, 52, sd + 82, facing=1)
    # 오른팔: 굽혀 휴대폰을 귀에 댄다 (귀는 머리 중심 왼쪽, x~667)
    dl.arm_tube(arm, [(752, 570), (766, 520), (742, 482)],
                [(770, 592), (784, 542), (758, 500)], sd + 90)
    dl.arm_tube(arm, [(742, 482), (716, 462), (692, 452)],
                [(758, 500), (732, 480), (706, 470)], sd + 100)
    hand_poly = [(676, 436), (700, 430), (708, 452), (692, 462), (676, 454)]
    solid(arm, [hand_poly])
    stroke(arm.d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=210,
           width=2.4, wob=1.0, seed=sd + 108)
    # 왼팔: 몸 옆으로 늘어짐
    dl.arm_down(arm, (606, 572), (592, 724), sd + 110)
    # 휴대폰 (손앞 레이어): 귀에 댄 직사각형 + 화면 + 전파(왼쪽으로)
    ph = [(660, 408), (688, 408), (688, 468), (660, 468)]
    solid(handprop, [ph])
    hatch(handprop.d, [ph], angle=62, spacing=4, value=(60, 60, 64), alpha=150,
          seed=sd + 120, dash=(8, 16, 5), width=1.6)
    stroke(handprop.d, ph + [ph[0]], value=(44, 44, 48), alpha=220, width=2.6,
           wob=0.8, seed=sd + 121)
    stroke(handprop.d, [(666, 416), (682, 416)], value=(90, 90, 94), alpha=160,
           width=1.6, wob=0.5, seed=sd + 122, passes=1)
    for (ar, al) in ((34, 170), (50, 130), (66, 95)):
        arc = catmull([(660 - ar * 0.7, 438 - ar * 0.7), (660 - ar, 438),
                       (660 - ar * 0.7, 438 + ar * 0.7)], 6)
        stroke(handprop.d, arc, value=(80, 80, 84), alpha=al, width=2.2,
               wob=0.8, seed=sd + 123 + ar, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 82 편지 ----
def _build_d_letter(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    sd = int(seed) + 8200
    # 실내: 낮 창문(왼쪽) + 벽시계 + 옆 탁자(봉투·스탠드)
    _wall(bg, sd)
    _window(bg, 130, 150, 470, 460, sd + 10, night=False)
    _picture(prop, 1180, 520, 1380, 660, sd + 20, kind="hills")
    # 옆 탁자
    table = [(1520, 660), (1860, 660), (1860, 686), (1520, 686)]
    solid(prop, [table])
    stroke(prop.d, table + [table[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=sd + 30)
    for lx in (1550, 1820):
        stroke(prop.d, [(lx, 686), (lx - 6, 900)], value=(50, 50, 54),
               alpha=205, width=2.4, wob=1.0, seed=sd + 31 + lx, passes=1)
    # 탁자 위 봉투 + 스탠드 램프
    env = [(1580, 600), (1700, 600), (1700, 656), (1580, 656)]
    solid(prop, [env])
    stroke(prop.d, env + [env[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=sd + 40)
    stroke(prop.d, [(1580, 600), (1640, 632), (1700, 600)], value=(80, 80, 84),
           alpha=160, width=1.8, wob=0.7, seed=sd + 41, passes=1)
    stroke(prop.d, [(1780, 660), (1780, 560)], value=(52, 52, 56), alpha=200,
           width=2.4, wob=0.8, seed=sd + 42, passes=1)
    shade = [(1748, 560), (1812, 560), (1796, 516), (1764, 516)]
    solid(prop, [shade])
    stroke(prop.d, shade + [shade[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=0.8, seed=sd + 43)
    bulb = ellipse_poly(1780, 566, 8, 8, n=12)
    fill_ink(prop.d, [bulb], angle=62, value=(60, 60, 64), alpha=150,
             seed=sd + 44, spacing=2.4, width=2.0)
    # 의자: 등받이(인물 뒤) + 좌판 + 다리
    chair_back = [(548, 560), (548, 736), (576, 736), (576, 560)]
    solid(prop, [chair_back])
    stroke(prop.d, chair_back + [chair_back[0]], value=(46, 46, 50), alpha=210,
           width=2.4, wob=1.0, seed=sd + 50)
    seat = [(548, 736), (860, 736), (860, 762), (548, 762)]
    solid(prop, [seat])
    stroke(prop.d, seat + [seat[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.0, seed=sd + 51)
    for lx in (580, 830):
        stroke(prop.d, [(lx, 762), (lx - 4, 900)], value=(50, 50, 54),
               alpha=205, width=2.4, wob=1.0, seed=sd + 52 + lx, passes=1)
    # 인물: 의자에 앉아 오른쪽을 보며 편지를 읽는다. 머리 중심 (640, 470)
    # 앉은 다리: 허벅지 앞으로 + 정강이 아래로
    for leg in ([(600, 750), (820, 750), (820, 800), (600, 800)],
                [(640, 800), (700, 800), (700, 892), (640, 892)],
                [(760, 800), (820, 800), (820, 892), (760, 892)]):
        solid(legs, [leg])
        hatch(legs.d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=sd + 60 + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=sd + 61 + int(leg[0][0]))
    for boot in ([(632, 892), (706, 892), (712, 900), (626, 900)],
                 [(752, 892), (826, 892), (832, 900), (746, 900)]):
        solid(legs, [boot])
        stroke(legs.d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.4,
               wob=1.0, seed=sd + 70 + int(boot[0][0]))
    # 앉은 상체: 곧은 등, 니트 질감
    torso_poly = [(580, 560), (700, 560), (716, 660), (720, 762), (576, 762), (568, 660)]
    solid(torso, [torso_poly])
    hatch(torso.d, [torso_poly], angle=-40, spacing=10, value=(132, 132, 136),
          alpha=55, seed=sd + 80, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(torso_poly, 8), value=(40, 40, 44), alpha=222,
           width=3.0, wob=1.4, seed=sd + 81)
    for (fx0, fy0, fx1, fy1) in ((600, 640, 594, 750), (690, 640, 698, 750)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                                 (fx1, fy1)], 6), value=(100, 100, 104), alpha=120,
               width=1.6, wob=0.8, seed=sd + 82 + fx0, passes=1)
    dl.neck_collar(head, 640, 530, sd + 90)
    dl.head_profile(head, 640, 470, 52, sd + 92, facing=1)
    # 두 팔: 앞으로 모아 편지를 잡는다
    dl.arm_tube(arm, [(592, 580), (660, 620), (730, 636)],
                [(612, 604), (674, 644), (738, 660)], sd + 100)
    dl.arm_tube(arm, [(700, 580), (760, 610), (812, 624)],
                [(714, 604), (770, 634), (818, 648)], sd + 110)
    # 편지지 (손앞 레이어): 접힌 모서리 + 글줄 + 우표
    paper = [(748, 560), (908, 560), (908, 700), (748, 700)]
    solid(handprop, [paper])
    hatch(handprop.d, [paper], angle=3, spacing=20, value=(150, 150, 154),
          alpha=45, seed=sd + 120, dash=(14, 40, 26), width=1.3)
    stroke(handprop.d, paper + [paper[0]], value=(46, 46, 50), alpha=215,
           width=2.6, wob=1.0, seed=sd + 121)
    fold = [(884, 560), (908, 560), (908, 584)]
    solid(handprop, [fold])
    stroke(handprop.d, fold + [fold[0]], value=(80, 80, 84), alpha=160,
           width=1.8, wob=0.7, seed=sd + 122)
    for ly in (596, 622, 648, 674):
        stroke(handprop.d, [(766, ly), (890, ly)], value=(90, 90, 94),
               alpha=150, width=1.6, wob=0.6, seed=sd + 123 + ly, passes=1, step=5)
    stamp = [(868, 576), (896, 576), (896, 606), (868, 606)]
    fill_ink(handprop.d, [stamp], angle=62, value=(60, 60, 64), alpha=160,
             seed=sd + 130, spacing=2.6, width=2.0)
    stroke(handprop.d, stamp + [stamp[0]], value=(56, 56, 60), alpha=190,
           width=1.8, wob=0.6, seed=sd + 131)
    # 손: 편지 양쪽 모서리를 잡는다
    for (hx, hy) in ((748, 630), (900, 636)):
        hp = [(hx - 12, hy - 10), (hx + 12, hy - 12), (hx + 16, hy + 12), (hx - 8, hy + 14)]
        solid(arm, [hp])
        stroke(arm.d, hp + [hp[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=0.9, seed=sd + 132 + int(hx))
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 83 선물 ----
def _build_d_gift(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    sd = int(seed) + 8300
    # 실내: 왼쪽 선반(선물들, 말풍선 아래) + 오른쪽 가랜드 + 바닥 러그
    _wall(bg, sd)
    shelf = [(120, 560), (760, 560), (760, 580), (120, 580)]
    solid(prop, [shelf])
    stroke(prop.d, shelf + [shelf[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=sd + 10)
    # 선반 위 작은 선물 3개
    for (gx, gy, gw, gh, s2) in ((170, 500, 90, 60, sd + 12), (300, 480, 70, 80, sd + 13),
                                 (420, 508, 110, 52, sd + 14)):
        bx = [(gx, gy), (gx + gw, gy), (gx + gw, gy + gh), (gx, gy + gh)]
        solid(prop, [bx])
        stroke(prop.d, bx + [bx[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=0.8, seed=s2)
        stroke(prop.d, [(gx + gw // 2, gy), (gx + gw // 2, gy + gh)],
               value=(90, 90, 94), alpha=150, width=1.8, wob=0.6,
               seed=s2 + 1, passes=1)
        bow = ellipse_poly(gx + gw // 2, gy - 6, 14, 8, n=12)
        stroke(prop.d, bow + [bow[0]], value=(70, 70, 74), alpha=170, width=1.8,
               wob=0.7, seed=s2 + 2, passes=1)
    # 가랜드: 오른쪽 위만 (말풍선과 안 겹치게)
    gar = catmull([(950, 130), (1200, 170), (1500, 135), (1850, 165)], 8)
    stroke(bg.d, gar, value=(90, 90, 94), alpha=150, width=1.8, wob=1.0,
           seed=sd + 30, passes=1)
    for (fx, fy) in ((1100, 152), (1400, 148), (1700, 152)):
        flag = [(fx - 16, fy), (fx + 16, fy), (fx, fy + 34)]
        solid(bg, [flag])
        stroke(bg.d, flag + [flag[0]], value=(70, 70, 74), alpha=170, width=1.8,
               wob=0.7, seed=sd + 31 + fx)
    # 러그
    rug = [(1050, 920), (1750, 920), (1750, 990), (1050, 990)]
    solid(prop, [rug])
    hatch(prop.d, [rug], angle=3, spacing=12, value=(140, 140, 144), alpha=60,
          seed=sd + 40, dash=(14, 40, 26), width=1.4)
    stroke(prop.d, rug + [rug[0]], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.0, seed=sd + 41)
    # 인물: 왼쪽을 보는 옆모습, 선물 상자를 두 손으로 앞으로 내민다. 머리 (1280, 448)
    dl.legs_boots(legs, 1280, 782, 900, sd + 50)
    dl.coat_long(torso, 1196, 560, 1364, 790, sd + 60, belt=True)
    dl.neck_collar(head, 1280, 518, sd + 70)
    dl.head_profile(head, 1280, 448, 52, sd + 72, facing=-1)
    # 두 팔: 앞으로 뻗어 상자를 받친다
    dl.arm_tube(arm, [(1212, 580), (1140, 620), (1080, 640)],
                [(1230, 604), (1156, 644), (1092, 664)], sd + 80)
    dl.arm_tube(arm, [(1352, 580), (1280, 624), (1200, 648)],
                [(1366, 604), (1292, 648), (1210, 672)], sd + 90)
    # 선물 상자 (손앞 레이어): 몸통 + 뚜껑 + 리본 십자 + 나비 매듭
    box = [(980, 600), (1140, 600), (1140, 760), (980, 760)]
    solid(handprop, [box])
    hatch(handprop.d, [box], angle=-40, spacing=10, value=(130, 130, 134),
          alpha=55, seed=sd + 100, dash=(14, 30, 8), width=1.4)
    stroke(handprop.d, box + [box[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.0, seed=sd + 101)
    lid = [(968, 566), (1152, 566), (1152, 600), (968, 600)]
    solid(handprop, [lid])
    stroke(handprop.d, lid + [lid[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=sd + 102)
    stroke(handprop.d, [(1052, 566), (1052, 760)], value=(60, 60, 64),
           alpha=190, width=2.6, wob=0.7, seed=sd + 103, passes=1)
    stroke(handprop.d, [(980, 680), (1140, 680)], value=(60, 60, 64),
           alpha=190, width=2.6, wob=0.7, seed=sd + 104, passes=1)
    for (bx, by, sgn) in ((1024, 552, -1), (1080, 552, 1)):
        loop = ellipse_poly(bx, by, 26, 14, n=16)
        solid(handprop, [loop])
        stroke(handprop.d, loop + [loop[0]], value=(52, 52, 56), alpha=205,
               width=2.2, wob=0.9, seed=sd + 105 + bx)
    knot = ellipse_poly(1052, 566, 10, 10, n=12)
    fill_ink(handprop.d, [knot], angle=62, value=(50, 50, 54), alpha=190,
             seed=sd + 110, spacing=2.4, width=2.0)
    # 손: 상자 양쪽을 받친다
    for (hx, hy) in ((992, 700), (1128, 700)):
        hp = [(hx - 12, hy - 12), (hx + 12, hy - 12), (hx + 14, hy + 12), (hx - 10, hy + 14)]
        solid(arm, [hp])
        stroke(arm.d, hp + [hp[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=0.9, seed=sd + 112 + int(hx))
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)

# ------------------------------------------------------------------ 84 파티 ----
def _build_d_party(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    sd = int(seed) + 8400
    # 실내: 가랜드 + 풍선 + 벽 액자
    _wall(bg, sd)
    gar = catmull([(950, 110), (1200, 155), (1500, 120), (1850, 150)], 8)
    stroke(bg.d, gar, value=(90, 90, 94), alpha=150, width=1.8, wob=1.0,
           seed=sd + 10, passes=1)
    for (fx, fy) in ((1100, 140), (1400, 136), (1700, 142)):
        flag = [(fx - 16, fy), (fx + 16, fy), (fx, fy + 34)]
        solid(bg, [flag])
        stroke(bg.d, flag + [flag[0]], value=(70, 70, 74), alpha=170, width=1.8,
               wob=0.7, seed=sd + 11 + fx)
    # 풍선 3개 (오른쪽 위, 말풍선과 안 겹치게)
    for (bx, by, s2) in ((1620, 240, sd + 20), (1740, 300, sd + 21), (1520, 330, sd + 22)):
        bal = ellipse_poly(bx, by, 46, 58, n=24)
        solid(bg, [bal])
        hatch(bg.d, [bal], angle=-40, spacing=9, value=(130, 130, 134), alpha=50,
              seed=s2, dash=(14, 30, 8), width=1.4)
        stroke(bg.d, bal + [bal[0]], value=(52, 52, 56), alpha=200, width=2.4,
               wob=1.0, seed=s2 + 1)
        knot = [(bx - 8, by + 58), (bx + 8, by + 58), (bx, by + 72)]
        stroke(bg.d, knot + [knot[0]], value=(60, 60, 64), alpha=180, width=1.8,
               wob=0.7, seed=s2 + 2, passes=1)
        string = catmull([(bx, by + 72), (bx - 14, by + 130), (bx + 6, by + 190),
                          (bx - 6, by + 250)], 6)
        stroke(bg.d, string, value=(100, 100, 104), alpha=140, width=1.5,
               wob=0.8, seed=s2 + 3, passes=1)
    _picture(prop, 120, 500, 300, 660, sd + 30, kind="flower")
    # 파티 테이블 (전경): 식탁보 + 다리
    table_top = [(280, 760), (1680, 760), (1680, 800), (280, 800)]
    solid(prop, [table_top])
    hatch(prop.d, [table_top], angle=3, spacing=10, value=(140, 140, 144),
          alpha=60, seed=sd + 40, dash=(14, 40, 26), width=1.4)
    stroke(prop.d, table_top + [table_top[0]], value=(44, 44, 48), alpha=220,
           width=2.8, wob=1.0, seed=sd + 41)
    cloth = [(300, 800), (1660, 800), (1660, 1000), (300, 1000)]
    solid(prop, [cloth])
    hatch(prop.d, [cloth], angle=70, spacing=16, value=(140, 140, 144), alpha=45,
          seed=sd + 42, dash=(16, 34, 8), width=1.4)
    stroke(prop.d, [(300, 800), (300, 1000)], value=(60, 60, 64), alpha=170,
           width=2.2, wob=1.0, seed=sd + 43, passes=1)
    stroke(prop.d, [(1660, 800), (1660, 1000)], value=(60, 60, 64), alpha=170,
           width=2.2, wob=1.0, seed=sd + 44, passes=1)
    # 케이크 (테이블 왼쪽): 2단 + 초 3개 + 불꽃 + 접시
    plate = ellipse_poly(620, 756, 130, 14, n=24)
    solid(prop, [plate])
    stroke(prop.d, plate + [plate[0]], value=(60, 60, 64), alpha=180, width=2.0,
           wob=0.8, seed=sd + 50)
    cake2 = [(540, 690), (700, 690), (700, 752), (540, 752)]
    cake1 = [(560, 620), (680, 620), (680, 690), (560, 690)]
    for ck, s2 in ((cake2, sd + 51), (cake1, sd + 52)):
        solid(prop, [ck])
        hatch(prop.d, [ck], angle=-40, spacing=8, value=(130, 130, 134), alpha=55,
              seed=s2, dash=(12, 26, 6), width=1.4)
        stroke(prop.d, ck + [ck[0]], value=(46, 46, 50), alpha=215, width=2.6,
               wob=1.0, seed=s2 + 1)
    for cx in (590, 620, 650):
        stroke(prop.d, [(cx, 620), (cx, 584)], value=(52, 52, 56), alpha=200,
               width=2.4, wob=0.6, seed=sd + 55 + cx, passes=1)
        fl = ellipse_poly(cx, 572, 7, 11, n=12)
        fill_ink(prop.d, [fl], angle=62, value=(56, 56, 60), alpha=180,
                 seed=sd + 56 + cx, spacing=2.2, width=2.0)
    # 잔 2개 + 접시 위 과일
    for (gx, gy) in ((900, 700), (980, 706)):
        cup = [(gx, gy), (gx + 34, gy), (gx + 30, gy + 44), (gx + 4, gy + 44)]
        solid(prop, [cup])
        stroke(prop.d, cup + [cup[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=0.8, seed=sd + 60 + gx)
        stroke(prop.d, [(gx + 2, gy + 18), (gx + 32, gy + 18)], value=(90, 90, 94),
               alpha=150, width=1.6, wob=0.6, seed=sd + 61 + gx, passes=1)
        stroke(prop.d, [(gx + 17, gy + 44), (gx + 17, gy + 58)], value=(60, 60, 64),
               alpha=180, width=2.0, wob=0.6, seed=sd + 62 + gx, passes=1)
    for (fx, fy) in ((1100, 736), (1150, 728), (1200, 738)):
        fr = ellipse_poly(fx, fy, 16, 13, n=14)
        solid(prop, [fr])
        stroke(prop.d, fr + [fr[0]], value=(60, 60, 64), alpha=180, width=1.8,
               wob=0.7, seed=sd + 70 + fx, passes=1)
    # 인물: 테이블 뒤에 서서 왼쪽을 보며 잔을 든다. 머리 (1250, 430)
    # 다리는 테이블에 가려져 보이지 않으므로 상체만 정성껏
    dl.coat_long(torso, 1166, 545, 1334, 762, sd + 80, belt=False)
    dl.neck_collar(head, 1250, 503, sd + 90)
    dl.head_profile(head, 1250, 430, 52, sd + 92, facing=-1)
    # 오른팔: 잔을 들어 올린다
    dl.arm_tube(arm, [(1178, 560), (1120, 540), (1080, 500)],
                [(1196, 584), (1136, 564), (1096, 524)], sd + 100)
    dl.arm_tube(arm, [(1080, 500), (1040, 452), (1010, 420)],
                [(1096, 524), (1058, 474), (1030, 440)], sd + 110)
    hand_poly = [(1004, 412), (1032, 404), (1042, 428), (1020, 440), (1002, 432)]
    solid(arm, [hand_poly])
    stroke(arm.d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=210,
           width=2.4, wob=1.0, seed=sd + 118)
    # 왼팔: 테이블 위에 얹는다
    dl.arm_tube(arm, [(1330, 560), (1380, 640), (1410, 730)],
                [(1348, 584), (1394, 664), (1422, 752)], sd + 120)
    hand_l = [(1400, 740), (1428, 738), (1434, 760), (1410, 764), (1398, 756)]
    solid(arm, [hand_l])
    stroke(arm.d, hand_l + [hand_l[0]], value=(48, 48, 52), alpha=205,
           width=2.2, wob=1.0, seed=sd + 128)
    # 건배 잔 (손앞 레이어): 잔 + 다리 + 반짝임
    glass = [(990, 340), (1052, 340), (1044, 396), (998, 396)]
    solid(handprop, [glass])
    stroke(handprop.d, glass + [glass[0]], value=(52, 52, 56), alpha=205,
           width=2.4, wob=0.8, seed=sd + 130)
    stroke(handprop.d, [(994, 366), (1048, 366)], value=(90, 90, 94), alpha=150,
           width=1.6, wob=0.6, seed=sd + 131, passes=1)
    stroke(handprop.d, [(1021, 396), (1021, 414)], value=(60, 60, 64), alpha=180,
           width=2.0, wob=0.6, seed=sd + 132, passes=1)
    spark = [(1004, 352), (1010, 346), (1016, 352), (1010, 358)]
    stroke(handprop.d, spark + [spark[0]], value=(90, 90, 94), alpha=160,
           width=1.6, wob=0.5, seed=sd + 133, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 85 앨범 ----
def _build_d_album(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    sd = int(seed) + 8500
    # 실내: 창문(오른쪽, 말풍선 아래) + 벽 액자 + 스탠드 램프 + 러그
    _wall(bg, sd)
    # 책장 (오른쪽): 틀 + 선반 3단 + 책등
    shelf_frame = [(1560, 480), (1860, 480), (1860, 900), (1560, 900)]
    solid(prop, [shelf_frame])
    stroke(prop.d, shelf_frame + [shelf_frame[0]], value=(44, 44, 48), alpha=220,
           width=3.0, wob=1.0, seed=sd + 10)
    for sy in (600, 720, 840):
        stroke(prop.d, [(1570, sy), (1850, sy)], value=(56, 56, 60), alpha=195,
               width=2.4, wob=0.8, seed=sd + 11 + sy, passes=1)
    rnd = random.Random(sd + 15)
    for sy in (480, 600, 720):
        bx = 1578
        while bx < 1840:
            bw = rnd.uniform(18, 30)
            bh = rnd.uniform(70, 105)
            book = [(bx, sy + 120 - bh), (bx + bw, sy + 120 - bh),
                    (bx + bw, sy + 120), (bx, sy + 120)]
            solid(prop, [book])
            stroke(prop.d, book + [book[0]], value=(64, 64, 68), alpha=180,
                   width=1.8, wob=0.7, seed=sd + 16 + int(bx))
            bx += bw + rnd.uniform(2, 8)
    # (낮 창문은 책장으로 교체함)
    _picture(prop, 120, 200, 310, 380, sd + 20, kind="hills")
    _picture(prop, 340, 240, 480, 380, sd + 21, kind="flower")
    # 스탠드 램프 (왼쪽)
    stroke(prop.d, [(240, 900), (240, 620)], value=(52, 52, 56), alpha=200,
           width=2.6, wob=0.8, seed=sd + 30, passes=1)
    shade = [(196, 620), (284, 620), (264, 560), (216, 560)]
    solid(prop, [shade])
    stroke(prop.d, shade + [shade[0]], value=(48, 48, 52), alpha=205, width=2.4,
           wob=0.8, seed=sd + 31)
    base = ellipse_poly(240, 902, 34, 10, n=16)
    stroke(prop.d, base + [base[0]], value=(56, 56, 60), alpha=190, width=2.2,
           wob=0.7, seed=sd + 32, passes=1)
    # 러그
    rug = [(420, 920), (1180, 920), (1180, 1000), (420, 1000)]
    solid(prop, [rug])
    hatch(prop.d, [rug], angle=3, spacing=12, value=(140, 140, 144), alpha=60,
          seed=sd + 40, dash=(14, 40, 26), width=1.4)
    stroke(prop.d, rug + [rug[0]], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.0, seed=sd + 41)
    # 안락의자: 등받이(인물 뒤 왼쪽) + 좌판
    chair_back = [(560, 560), (560, 760), (600, 760), (600, 560)]
    solid(prop, [chair_back])
    stroke(prop.d, chair_back + [chair_back[0]], value=(46, 46, 50), alpha=210,
           width=2.4, wob=1.0, seed=sd + 50)
    seat = [(560, 730), (980, 730), (980, 760), (560, 760)]
    solid(prop, [seat])
    stroke(prop.d, seat + [seat[0]], value=(44, 44, 48), alpha=220, width=2.6,
           wob=1.0, seed=sd + 52)
    for lx in (580, 940):
        stroke(prop.d, [(lx, 760), (lx - 4, 900)], value=(50, 50, 54),
               alpha=205, width=2.4, wob=1.0, seed=sd + 53 + lx, passes=1)
    # 인물: 안락의자에 앉아 오른쪽을 보며 앨범을 본다. 머리 (700, 480)
    for leg in ([(660, 750), (900, 750), (900, 800), (660, 800)],
                [(700, 800), (760, 800), (760, 892), (700, 892)],
                [(820, 800), (880, 800), (880, 892), (820, 892)]):
        solid(legs, [leg])
        hatch(legs.d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=sd + 60 + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=sd + 61 + int(leg[0][0]))
    for boot in ([(692, 892), (766, 892), (772, 900), (686, 900)],
                 [(812, 892), (886, 892), (892, 900), (806, 900)]):
        solid(legs, [boot])
        stroke(legs.d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.4,
               wob=1.0, seed=sd + 70 + int(boot[0][0]))
    torso_poly = [(640, 570), (760, 570), (776, 660), (780, 760), (636, 760), (628, 660)]
    solid(torso, [torso_poly])
    hatch(torso.d, [torso_poly], angle=-40, spacing=10, value=(132, 132, 136),
          alpha=55, seed=sd + 80, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(torso_poly, 8), value=(40, 40, 44), alpha=222,
           width=3.0, wob=1.4, seed=sd + 81)
    for (fx0, fy0, fx1, fy1) in ((660, 640, 654, 750), (750, 640, 758, 750)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                                 (fx1, fy1)], 6), value=(100, 100, 104), alpha=120,
               width=1.6, wob=0.8, seed=sd + 82 + fx0, passes=1)
    dl.neck_collar(head, 700, 540, sd + 90)
    dl.head_profile(head, 700, 480, 52, sd + 92, facing=1)
    # 두 팔: 무릎 위 앨범을 향해 앞으로
    dl.arm_tube(arm, [(652, 590), (720, 650), (788, 700)],
                [(672, 614), (736, 672), (800, 720)], sd + 100)
    dl.arm_tube(arm, [(758, 590), (820, 640), (878, 690)],
                [(772, 614), (832, 664), (890, 712)], sd + 110)
    # 앨범 (손앞 레이어): 펼쳐진 두 페이지 + 사진 2장 + 글줄 (무릎 위에 얹힘)
    page_l = [(640, 680), (800, 680), (800, 820), (640, 820)]
    page_r = [(800, 680), (960, 680), (960, 820), (800, 820)]
    for pg, s2 in ((page_l, sd + 120), (page_r, sd + 121)):
        solid(handprop, [pg])
        hatch(handprop.d, [pg], angle=3, spacing=18, value=(150, 150, 154),
              alpha=45, seed=s2, dash=(14, 40, 26), width=1.3)
        stroke(handprop.d, pg + [pg[0]], value=(46, 46, 50), alpha=215,
               width=2.6, wob=1.0, seed=s2 + 1)
    # 왼쪽 사진: 어린아이 (머리 + 어깨 + 배경 산)
    photo_l = [(668, 704), (772, 704), (772, 784), (668, 784)]
    solid(handprop, [photo_l])
    stroke(handprop.d, photo_l + [photo_l[0]], value=(56, 56, 60), alpha=195,
           width=2.0, wob=0.7, seed=sd + 130)
    kid_head = ellipse_poly(720, 740, 16, 16, n=16)
    stroke(handprop.d, kid_head + [kid_head[0]], value=(60, 60, 64), alpha=190,
           width=2.0, wob=0.7, seed=sd + 131, passes=1)
    kid_body = [(700, 756), (740, 756), (748, 784), (692, 784)]
    stroke(handprop.d, kid_body + [kid_body[0]], value=(70, 70, 74), alpha=175,
           width=1.8, wob=0.7, seed=sd + 132, passes=1)
    # 오른쪽 사진: 가족 세 사람 실루엣
    photo_r = [(828, 704), (932, 704), (932, 784), (828, 784)]
    solid(handprop, [photo_r])
    stroke(handprop.d, photo_r + [photo_r[0]], value=(56, 56, 60), alpha=195,
           width=2.0, wob=0.7, seed=sd + 133)
    for (px, pr) in ((856, 13), (880, 16), (906, 11)):
        ph = ellipse_poly(px, 740, pr, pr, n=14)
        stroke(handprop.d, ph + [ph[0]], value=(64, 64, 68), alpha=185,
               width=1.8, wob=0.7, seed=sd + 134 + px, passes=1)
    stroke(handprop.d, [(840, 784), (920, 784)], value=(80, 80, 84), alpha=150,
           width=1.6, wob=0.7, seed=sd + 140, passes=1)
    for ly in (802, 812):
        stroke(handprop.d, [(660, ly), (780, ly)], value=(100, 100, 104),
               alpha=140, width=1.4, wob=0.6, seed=sd + 141 + ly, passes=1, step=5)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 86 기다림 ----
def _build_d_friend_wait(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    sd = int(seed) + 8600
    # 카페 입구: 차양 + 유리문 + 간판 + 화분
    dl.sky_day(bg, sd)
    dl.cloud_puff(bg, 1700, 120, 140, 44, sd + 6)
    # 건물 벽
    wall_poly = [(980, 180), (1900, 180), (1900, 900), (980, 900)]
    solid(bg, [wall_poly])
    hatch(bg.d, [wall_poly], angle=-40, spacing=16, value=(150, 150, 154),
          alpha=35, seed=sd + 10, dash=(18, 40, 10), width=1.4)
    stroke(bg.d, wall_poly + [wall_poly[0]], value=(60, 60, 64), alpha=180,
           width=2.4, wob=1.0, seed=sd + 11)
    # 차양: 줄무늬 캐노피
    awn = [(960, 240), (1900, 240), (1900, 300), (960, 300)]
    solid(prop, [awn])
    stroke(prop.d, awn + [awn[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=sd + 20)
    for sx in range(980, 1900, 56):
        stripe = [(sx, 240), (sx + 28, 240), (sx + 28, 300), (sx, 300)]
        fill_ink(prop.d, [stripe], angle=80, value=(60, 60, 64), alpha=120,
                 seed=sd + 21 + sx, spacing=3.0, width=2.2)
    # 간판: 원 + 컵 그림
    sign = ellipse_poly(1330, 200, 52, 40, n=24)
    solid(prop, [sign])
    stroke(prop.d, sign + [sign[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=0.9, seed=sd + 30)
    cup = [(1312, 186), (1348, 186), (1344, 214), (1316, 214)]
    stroke(prop.d, cup + [cup[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=0.7, seed=sd + 31, passes=1)
    stroke(prop.d, [(1348, 194), (1360, 194), (1360, 206), (1348, 206)],
           value=(70, 70, 74), alpha=175, width=1.8, wob=0.6, seed=sd + 32, passes=1)
    # 유리문: 문틀 + 유리 + 손잡이 + 안쪽 테이블 실루엣
    door = [(1100, 300), (1560, 300), (1560, 900), (1100, 900)]
    solid(prop, [door])
    hatch(prop.d, [door], angle=-40, spacing=12, value=(140, 140, 144), alpha=45,
          seed=sd + 40, dash=(16, 34, 8), width=1.4)
    stroke(prop.d, door + [door[0]], value=(42, 42, 46), alpha=220, width=3.0,
           wob=1.0, seed=sd + 41)
    stroke(prop.d, [(1330, 300), (1330, 900)], value=(56, 56, 60), alpha=195,
           width=2.4, wob=0.8, seed=sd + 42, passes=1)
    knob = ellipse_poly(1300, 620, 8, 8, n=12)
    stroke(prop.d, knob + [knob[0]], value=(56, 56, 60), alpha=195, width=2.0,
           wob=0.6, seed=sd + 43, passes=1)
    # 문 안쪽: 작은 테이블 + 의자 실루엣
    stroke(prop.d, [(1150, 760), (1270, 760)], value=(90, 90, 94), alpha=150,
           width=2.0, wob=0.8, seed=sd + 44, passes=1)
    stroke(prop.d, [(1210, 760), (1210, 860)], value=(90, 90, 94), alpha=150,
           width=2.0, wob=0.8, seed=sd + 45, passes=1)
    # 화분 (문 왼쪽)
    for (px, s2) in ((1020, sd + 50),):
        pot = [(px, 840), (px + 70, 840), (px + 62, 900), (px + 8, 900)]
        solid(prop, [pot])
        stroke(prop.d, pot + [pot[0]], value=(50, 50, 54), alpha=205, width=2.2,
               wob=0.8, seed=s2)
        for (lx, ly) in ((px + 18, 800), (px + 35, 780), (px + 52, 800)):
            leaf = ellipse_poly(lx, ly, 11, 24, n=12)
            stroke(prop.d, leaf + [leaf[0]], value=(80, 80, 84), alpha=160,
                   width=1.6, wob=0.8, seed=s2 + 1 + lx, passes=1)
    dl.ground_hatch(bg, 900, sd + 60)
    # 보도 + 가로수 (왼쪽)
    dl.tree_big(bg, 260, 900, 420, sd + 70)
    # 인물: 문 옆 벽에 기대어 왼쪽(거리)을 보며 손목시계를 본다. 머리 (1720, 452)
    # 기대는 자세: 한쪽 다리를 꼬아 벽에 기댄다
    for leg in ([(1660, 780), (1720, 780), (1716, 900), (1664, 900)],
                [(1728, 780), (1792, 780), (1828, 900), (1764, 900)]):
        solid(legs, [leg])
        hatch(legs.d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=sd + 80 + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=sd + 81 + int(leg[0][0]))
    for boot in ([(1656, 868), (1730, 868), (1736, 900), (1650, 900)],
                 [(1756, 868), (1832, 868), (1848, 900), (1750, 900)]):
        solid(legs, [boot])
        stroke(legs.d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.4,
               wob=1.0, seed=sd + 90 + int(boot[0][0]))
    dl.coat_long(torso, 1636, 560, 1804, 790, sd + 100, belt=True)
    dl.neck_collar(head, 1720, 518, sd + 110)
    dl.head_profile(head, 1720, 452, 52, sd + 112, facing=-1)
    # 왼팔: 몸 옆으로 늘어짐 (벽에 기댄 손)
    dl.arm_down(arm, (1800, 572), (1816, 724), sd + 120)
    # 오른팔: 굽혀 손목시계를 눈앞에 든다
    dl.arm_tube(arm, [(1644, 572), (1580, 590), (1530, 620)],
                [(1662, 596), (1596, 614), (1542, 644)], sd + 130)
    dl.arm_tube(arm, [(1530, 620), (1520, 580), (1530, 540)],
                [(1542, 644), (1542, 600), (1550, 556)], sd + 140)
    hand_poly = [(1520, 530), (1556, 524), (1556, 548), (1536, 560), (1520, 552)]
    solid(arm, [hand_poly])
    stroke(arm.d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=210,
           width=2.4, wob=1.0, seed=sd + 148)
    # 손목시계 (손앞 레이어): 원형 다이얼 + 바늘 + 스트랩
    watch = ellipse_poly(1538, 596, 22, 22, n=20)
    solid(handprop, [watch])
    stroke(handprop.d, watch + [watch[0]], value=(46, 46, 50), alpha=215,
           width=2.6, wob=0.8, seed=sd + 150)
    stroke(handprop.d, [(1538, 596), (1538, 580)], value=(70, 70, 74), alpha=180,
           width=2.0, wob=0.5, seed=sd + 151, passes=1)
    stroke(handprop.d, [(1538, 596), (1550, 602)], value=(70, 70, 74), alpha=180,
           width=2.0, wob=0.5, seed=sd + 152, passes=1)
    stroke(handprop.d, [(1528, 616), (1522, 632)], value=(56, 56, 60), alpha=195,
           width=2.4, wob=0.7, seed=sd + 153, passes=1)
    stroke(handprop.d, [(1548, 616), (1554, 632)], value=(56, 56, 60), alpha=195,
           width=2.4, wob=0.7, seed=sd + 154, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)

# ------------------------------------------------------------------ 87 이별 ----
def _build_d_goodbye(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    sd = int(seed) + 8700
    # 역: 저녁 하늘 + 플랫폼 + 떠나는 기차 (오른쪽) + 역 시계
    dl.sky_night(bg, sd, bubble=(bubble_c[0], bubble_c[1], rx * 1.15, ry * 1.15), bottom=560)
    dl.stars(bg, sd + 10, bubble=(bubble_c[0], bubble_c[1], rx * 1.15, ry * 1.15),
             n=24, y_max=480, avoid=[(300, 200, 90)])
    dl.moon(bg, 430, 160, 34, sd + 20)
    dl.horizon(bg, 560, sd + 30)
    # 역 시계 (왼쪽 위, 기둥 위)
    stroke(prop.d, [(240, 300), (240, 560)], value=(52, 52, 56), alpha=200,
           width=2.6, wob=0.8, seed=sd + 40, passes=1)
    clk = ellipse_poly(240, 250, 46, 46, n=24)
    solid(prop, [clk])
    stroke(prop.d, clk + [clk[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=0.9, seed=sd + 41)
    stroke(prop.d, [(240, 250), (240, 220)], value=(70, 70, 74), alpha=180,
           width=2.2, wob=0.5, seed=sd + 42, passes=1)
    stroke(prop.d, [(240, 250), (262, 262)], value=(70, 70, 74), alpha=180,
           width=2.2, wob=0.5, seed=sd + 43, passes=1)
    # 기차: 차체 + 지붕 + 창문 4개(승객 실루엣) + 문 + 바퀴 + 전조등
    train = [(1150, 460), (1920, 460), (1920, 820), (1150, 820)]
    solid(prop, [train])
    hatch(prop.d, [train], angle=-40, spacing=12, value=(130, 130, 134), alpha=55,
          seed=sd + 50, dash=(16, 34, 8), width=1.5)
    stroke(prop.d, train + [train[0]], value=(42, 42, 46), alpha=222, width=3.0,
           wob=1.2, seed=sd + 51)
    roof = [(1150, 460), (1920, 460), (1900, 420), (1170, 420)]
    solid(prop, [roof])
    stroke(prop.d, roof + [roof[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=sd + 52)
    for (wx, s2) in ((1220, sd + 53), (1400, sd + 54), (1580, sd + 55), (1760, sd + 56)):
        win = [(wx, 520), (wx + 120, 520), (wx + 120, 640), (wx, 640)]
        fill_ink(prop.d, [win], angle=62, value=(56, 56, 60), alpha=160,
                 seed=s2, spacing=2.6, width=2.2)
        stroke(prop.d, win + [win[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=0.8, seed=s2 + 1)
        # 창문 속 승객 머리 실루엣
        ph = ellipse_poly(wx + 60, 600, 20, 20, n=16)
        stroke(prop.d, ph + [ph[0]], value=(90, 90, 94), alpha=160, width=1.8,
               wob=0.7, seed=s2 + 2, passes=1)
    door_p = [(1330, 680), (1390, 680), (1390, 820), (1330, 820)]
    stroke(prop.d, door_p + [door_p[0]], value=(70, 70, 74), alpha=180, width=2.2,
           wob=0.8, seed=sd + 60)
    for wx in (1240, 1500, 1760):
        wh = ellipse_poly(wx, 832, 26, 26, n=18)
        solid(prop, [wh])
        stroke(prop.d, wh + [wh[0]], value=(48, 48, 52), alpha=205, width=2.4,
               wob=0.8, seed=sd + 61 + wx, passes=1)
    stroke(prop.d, [(1150, 850), (1920, 850)], value=(56, 56, 60), alpha=195,
           width=2.6, wob=1.0, seed=sd + 70, passes=1)
    # 플랫폼 바닥 + 안전선
    dl.ground_hatch(bg, 880, sd + 80)
    stroke(bg.d, [(60, 880), (1100, 880)], value=(90, 90, 94), alpha=150,
           width=2.4, wob=1.0, seed=sd + 81, passes=1)
    # 인물: 플랫폼에 서서 오른쪽(기차)을 보며 손을 흔든다. 머리 (620, 452)
    dl.legs_boots(legs, 620, 782, 900, sd + 90)
    dl.coat_long(torso, 536, 560, 704, 790, sd + 100, belt=True)
    dl.neck_collar(head, 620, 518, sd + 110)
    dl.head_profile(head, 620, 452, 52, sd + 112, facing=1)
    # 오른팔: 높이 들어 손을 흔든다
    dl.arm_tube(arm, [(692, 570), (760, 520), (812, 470)],
                [(710, 594), (774, 544), (824, 494)], sd + 120)
    dl.arm_tube(arm, [(812, 470), (850, 420), (872, 372)],
                [(824, 494), (862, 440), (888, 392)], sd + 130)
    hand_poly = [(862, 356), (892, 346), (902, 370), (884, 388), (864, 380)]
    solid(arm, [hand_poly])
    stroke(arm.d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=210,
           width=2.4, wob=1.0, seed=sd + 138)
    # 흔드는 손가락 3개
    for k in range(3):
        fx = 872 + k * 10
        stroke(arm.d, [(fx, 352), (fx + 4, 330)], value=(48, 48, 52),
               alpha=205, width=2.2, wob=0.6, seed=sd + 139 + k, passes=1)
    # 왼팔: 몸 옆으로 늘어짐
    dl.arm_down(arm, (546, 572), (532, 724), sd + 150)
    # 손수건 (손앞 레이어): 흔드는 손에 들린 흰 손수건
    hank = [(884, 330), (930, 318), (946, 352), (912, 372), (886, 356)]
    solid(handprop, [hank])
    hatch(handprop.d, [hank], angle=-40, spacing=7, value=(130, 130, 134),
          alpha=55, seed=sd + 160, dash=(12, 26, 6), width=1.4)
    stroke(handprop.d, catmull(hank, 8), value=(56, 56, 60), alpha=195,
           width=2.2, wob=1.0, seed=sd + 161)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 88 재회 ----
def _build_d_reunion(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    sd = int(seed) + 8800
    # 공항 도착 게이트: 밝은 실내 + 도착 표지판 + 유리 자동문 + 군중
    dl.sky_day(bg, sd)
    _wall(bg, sd, line_y=560, floor_y=900)
    # 도착 표지판 (왼쪽 위): 화살표 + 비행기 그림
    sign = [(120, 140), (700, 140), (700, 280), (120, 280)]
    solid(prop, [sign])
    hatch(prop.d, [sign], angle=62, spacing=6, value=(70, 70, 74), alpha=100,
          seed=sd + 10, dash=(10, 22, 6), width=1.6)
    stroke(prop.d, sign + [sign[0]], value=(46, 46, 50), alpha=215, width=2.8,
           wob=1.0, seed=sd + 11)
    # 비행기 아이콘: 동체 + 날개 + 꼬리
    plane = [(240, 210), (420, 210), (440, 218), (420, 226), (240, 226)]
    solid(prop, [plane])
    stroke(prop.d, plane + [plane[0]], value=(52, 52, 56), alpha=200, width=2.0,
           wob=0.8, seed=sd + 12)
    wing = [(300, 210), (360, 168), (380, 168), (340, 210)]
    solid(prop, [wing])
    stroke(prop.d, wing + [wing[0]], value=(52, 52, 56), alpha=200, width=2.0,
           wob=0.8, seed=sd + 13)
    tail = [(240, 210), (210, 180), (226, 178), (256, 208)]
    solid(prop, [tail])
    stroke(prop.d, tail + [tail[0]], value=(56, 56, 60), alpha=195, width=1.8,
           wob=0.7, seed=sd + 14)
    # 화살표 (오른쪽을 가리킴)
    stroke(prop.d, [(500, 210), (620, 210)], value=(52, 52, 56), alpha=200,
           width=3.0, wob=0.8, seed=sd + 15, passes=1)
    arrow = [(620, 210), (590, 192), (590, 228)]
    solid(prop, [arrow])
    stroke(prop.d, arrow + [arrow[0]], value=(52, 52, 56), alpha=200, width=2.0,
           wob=0.7, seed=sd + 16)
    # 유리 자동문 (중앙): 문틀 + 유리 + 손잡이 + 밖 풍경
    door = [(760, 320), (1500, 320), (1500, 900), (760, 900)]
    solid(prop, [door])
    hatch(prop.d, [door], angle=-40, spacing=14, value=(150, 150, 154), alpha=35,
          seed=sd + 20, dash=(18, 40, 10), width=1.4)
    stroke(prop.d, door + [door[0]], value=(42, 42, 46), alpha=220, width=3.0,
           wob=1.0, seed=sd + 21)
    stroke(prop.d, [(1130, 320), (1130, 900)], value=(56, 56, 60), alpha=195,
           width=2.4, wob=0.8, seed=sd + 22, passes=1)
    for wx in (860, 1420):
        knob = ellipse_poly(wx, 620, 9, 9, n=12)
        stroke(prop.d, knob + [knob[0]], value=(56, 56, 60), alpha=195,
               width=2.0, wob=0.6, seed=sd + 23 + wx, passes=1)
    # 문 밖: 활주로 + 비행기 꼬리 실루엣
    stroke(prop.d, [(800, 780), (1460, 780)], value=(100, 100, 104), alpha=140,
           width=2.0, wob=0.8, seed=sd + 30, passes=1)
    tail2 = [(1380, 780), (1420, 700), (1440, 700), (1420, 780)]
    solid(prop, [tail2])
    stroke(prop.d, tail2 + [tail2[0]], value=(80, 80, 84), alpha=160, width=1.8,
           wob=0.7, seed=sd + 31)
    # 왼쪽 벤치 + 앉아 기다리는 사람 (빈 왼쪽 하단을 채운다)
    bench_seat = [(180, 760), (640, 760), (640, 786), (180, 786)]
    solid(prop, [bench_seat])
    stroke(prop.d, bench_seat + [bench_seat[0]], value=(44, 44, 48), alpha=220,
           width=2.8, wob=1.0, seed=sd + 35)
    bench_back = [(180, 620), (180, 760), (208, 760), (208, 620)]
    solid(prop, [bench_back])
    stroke(prop.d, bench_back + [bench_back[0]], value=(46, 46, 50), alpha=210,
           width=2.4, wob=1.0, seed=sd + 36)
    for lx in (220, 600):
        stroke(prop.d, [(lx, 786), (lx - 4, 900)], value=(50, 50, 54),
               alpha=205, width=2.4, wob=1.0, seed=sd + 37 + lx, passes=1)
    # 벤치에 앉은 사람: 머리 + 상체 + 앞으로 뻗은 다리
    sitter_head = ellipse_poly(380, 660, 26, 26, n=18)
    solid(prop, [sitter_head])
    stroke(prop.d, sitter_head + [sitter_head[0]], value=(64, 64, 68),
           alpha=185, width=2.2, wob=0.9, seed=sd + 38, passes=1)
    sitter_body = [(346, 690), (420, 690), (436, 800), (330, 800)]
    solid(prop, [sitter_body])
    hatch(prop.d, [sitter_body], angle=-40, spacing=10, value=(130, 130, 134),
          alpha=50, seed=sd + 39, dash=(14, 30, 8), width=1.4)
    stroke(prop.d, sitter_body + [sitter_body[0]], value=(64, 64, 68),
           alpha=185, width=2.2, wob=1.0, seed=sd + 40)
    sitter_thigh = [(370, 780), (450, 780), (450, 815), (370, 815)]
    solid(prop, [sitter_thigh])
    stroke(prop.d, sitter_thigh + [sitter_thigh[0]], value=(64, 64, 68),
           alpha=185, width=2.2, wob=1.0, seed=sd + 41)
    sitter_shin = [(395, 815), (445, 815), (445, 895), (395, 895)]
    solid(prop, [sitter_shin])
    stroke(prop.d, sitter_shin + [sitter_shin[0]], value=(64, 64, 68),
           alpha=185, width=2.2, wob=1.0, seed=sd + 42)
    sitter_boot = [(390, 895), (450, 895), (454, 900), (386, 900)]
    solid(prop, [sitter_boot])
    stroke(prop.d, sitter_boot + [sitter_boot[0]], value=(56, 56, 60),
           alpha=195, width=2.2, wob=0.9, seed=sd + 43)
    # 도착한 군중 실루엣 2명 (문 앞, 주인공보다 작게): 한 명은 가방을 끌고
    for (cx, s2) in ((800, sd + 40), (1400, sd + 41)):
        hd = ellipse_poly(cx, 620, 26, 26, n=16)
        solid(prop, [hd])
        stroke(prop.d, hd + [hd[0]], value=(70, 70, 74), alpha=180, width=2.2,
               wob=0.9, seed=s2, passes=1)
        body = [(cx - 34, 650), (cx + 34, 650), (cx + 42, 780), (cx - 42, 780)]
        solid(prop, [body])
        hatch(prop.d, [body], angle=-40, spacing=10, value=(130, 130, 134),
              alpha=50, seed=s2 + 1, dash=(14, 30, 8), width=1.4)
        stroke(prop.d, body + [body[0]], value=(64, 64, 68), alpha=185, width=2.2,
               wob=1.0, seed=s2 + 2)
    _suitcase(prop, 1440, 820, sd + 50, big=False)
    # 오른쪽: 수하물 카트 + 가방
    cart = [(1620, 760), (1840, 760), (1840, 780), (1620, 780)]
    solid(prop, [cart])
    stroke(prop.d, cart + [cart[0]], value=(50, 50, 54), alpha=205, width=2.4,
           wob=1.0, seed=sd + 60)
    for wx in (1660, 1800):
        wh = ellipse_poly(wx, 792, 12, 12, n=12)
        stroke(prop.d, wh + [wh[0]], value=(52, 52, 56), alpha=195, width=2.0,
               wob=0.6, seed=sd + 61 + wx, passes=1)
    _suitcase(prop, 1640, 760, sd + 70, big=False)
    _suitcase(prop, 1740, 760, sd + 71, big=True)
    # 주인공: 게이트를 등진 뒷모습, 두 팔을 벌려 맞이한다. 머리 (950, 455)
    dl.legs_boots(legs, 950, 782, 900, sd + 80)
    dl.coat_long(torso, 866, 560, 1034, 790, sd + 90, belt=True)
    dl.hair_back(head, 950, 455, 52, sd + 100)
    dl.neck_collar(head, 950, 525, sd + 110)
    # 두 팔: 좌우로 활짝 벌린다
    dl.arm_tube(arm, [(872, 575), (800, 590), (730, 620)],
                [(890, 599), (814, 614), (742, 644)], sd + 120)
    dl.arm_tube(arm, [(1028, 575), (1100, 590), (1170, 620)],
                [(1010, 599), (1086, 614), (1158, 644)], sd + 130)
    for (hx, hy, s2) in ((716, 628, sd + 140), (1184, 628, sd + 141)):
        hp = [(hx - 14, hy - 12), (hx + 12, hy - 14), (hx + 16, hy + 10), (hx - 10, hy + 12)]
        solid(arm, [hp])
        stroke(arm.d, hp + [hp[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=0.9, seed=s2)
    # 발밑 작은 가방 (손앞 레이어)
    _suitcase(handprop, 1060, 900, sd + 150, big=False)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 89 액자 ----
def _build_d_frame(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    sd = int(seed) + 8900
    # 실내: 벽 액자 2개 + 창문(오른쪽) + 탁자 위 화병
    _wall(bg, sd)
    _picture(prop, 120, 200, 300, 360, sd + 10, kind="hills")
    _picture(prop, 330, 240, 470, 360, sd + 11, kind="flower")
    # 벽시계 (오른쪽 벽, 말풍선 아래)
    wclk = ellipse_poly(1790, 560, 38, 38, n=24)
    solid(prop, [wclk])
    stroke(prop.d, wclk + [wclk[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=0.9, seed=sd + 20)
    stroke(prop.d, [(1790, 560), (1790, 534)], value=(70, 70, 74), alpha=180,
           width=2.2, wob=0.5, seed=sd + 21, passes=1)
    stroke(prop.d, [(1790, 560), (1810, 570)], value=(70, 70, 74), alpha=180,
           width=2.2, wob=0.5, seed=sd + 22, passes=1)
    table = [(1520, 700), (1860, 700), (1860, 726), (1520, 726)]
    solid(prop, [table])
    stroke(prop.d, table + [table[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=sd + 30)
    for lx in (1550, 1820):
        stroke(prop.d, [(lx, 726), (lx - 6, 900)], value=(50, 50, 54),
               alpha=205, width=2.4, wob=1.0, seed=sd + 31 + lx, passes=1)
    # 화병 + 꽃 3송이
    vase = [(1650, 620), (1700, 620), (1710, 700), (1640, 700)]
    solid(prop, [vase])
    hatch(prop.d, [vase], angle=70, spacing=8, value=(120, 120, 124), alpha=70,
          seed=sd + 40, dash=(10, 22, 6), width=1.4)
    stroke(prop.d, vase + [vase[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=0.8, seed=sd + 41)
    for (fx, fy, s2) in ((1652, 580, sd + 42), (1675, 556, sd + 43), (1698, 582, sd + 44)):
        fl = ellipse_poly(fx, fy, 13, 13, n=12)
        stroke(prop.d, fl + [fl[0]], value=(70, 70, 74), alpha=175, width=1.8,
               wob=0.7, seed=s2, passes=1)
        stroke(prop.d, [(fx, fy + 13), (fx, 620)], value=(90, 90, 94), alpha=150,
               width=1.6, wob=0.7, seed=s2 + 1, passes=1)
    # 인물: 오른쪽을 보는 옆모습, 가족사진 액자를 두 손으로 든다. 머리 (700, 448)
    dl.legs_boots(legs, 700, 782, 900, sd + 50)
    dl.coat_long(torso, 616, 560, 784, 790, sd + 60, belt=True)
    dl.neck_collar(head, 700, 518, sd + 70)
    dl.head_profile(head, 700, 448, 52, sd + 72, facing=1)
    # 두 팔: 앞으로 모아 액자를 받친다
    dl.arm_tube(arm, [(632, 580), (700, 620), (770, 640)],
                [(652, 604), (714, 644), (778, 664)], sd + 80)
    dl.arm_tube(arm, [(768, 580), (820, 610), (872, 626)],
                [(782, 604), (830, 634), (878, 650)], sd + 90)
    # 액자 (손앞 레이어): 겉틀 + 안쪽 가족사진 4명 실루엣 + 받침
    frame_o = [(820, 540), (1060, 540), (1060, 780), (820, 780)]
    solid(handprop, [frame_o])
    hatch(handprop.d, [frame_o], angle=80, spacing=7, value=(120, 120, 124),
          alpha=70, seed=sd + 100, dash=(10, 22, 6), width=1.5)
    stroke(handprop.d, frame_o + [frame_o[0]], value=(44, 44, 48), alpha=220,
           width=3.0, wob=1.0, seed=sd + 101)
    photo = [(844, 564), (1036, 564), (1036, 756), (844, 756)]
    solid(handprop, [photo])
    stroke(handprop.d, photo + [photo[0]], value=(52, 52, 56), alpha=205,
           width=2.2, wob=0.8, seed=sd + 102)
    # 사진 속 배경: 언덕 + 해
    hills = catmull([(844, 720), (900, 690), (950, 716), (1000, 692), (1036, 714)], 6)
    stroke(handprop.d, hills, value=(90, 90, 94), alpha=150, width=1.8,
           wob=0.8, seed=sd + 103, passes=1)
    dl.sun(handprop, 1000, 600, 16, sd + 104, rays=False)
    # 가족 4명: 어른 2 + 아이 2
    for (px, pr, by) in ((884, 20, 756), (940, 22, 756), (1000, 15, 756), (856, 13, 756)):
        ph = ellipse_poly(px, 700, pr, pr, n=16)
        solid(handprop, [ph])
        stroke(handprop.d, ph + [ph[0]], value=(52, 52, 56), alpha=200, width=2.2,
               wob=0.8, seed=sd + 105 + px, passes=1)
        body = [(px - pr - 4, 700 + pr), (px + pr + 4, 700 + pr),
                (px + pr + 8, by), (px - pr - 8, by)]
        solid(handprop, [body])
        stroke(handprop.d, body + [body[0]], value=(64, 64, 68), alpha=185,
               width=2.0, wob=0.8, seed=sd + 106 + px)
    # 손: 액자 양쪽을 잡는다
    for (hx, hy) in ((828, 660), (1052, 660)):
        hp = [(hx - 12, hy - 12), (hx + 12, hy - 12), (hx + 14, hy + 12), (hx - 10, hy + 14)]
        solid(arm, [hp])
        stroke(arm.d, hp + [hp[0]], value=(48, 48, 52), alpha=205, width=2.2,
               wob=0.9, seed=sd + 112 + int(hx))
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 90 고양이 ----
def _build_d_cat(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    sd = int(seed) + 9000
    # 실내: 창문(오른쪽, 낮) + 벽 액자(왼쪽, 말풍선 아래) + 화분 + 러그
    _wall(bg, sd)
    _window(bg, 1560, 150, 1860, 460, sd + 10, night=False)
    _picture(prop, 130, 520, 470, 700, sd + 20, kind="flower")
    # 화분 (오른쪽)
    pot = [(1620, 820), (1700, 820), (1690, 900), (1630, 900)]
    solid(prop, [pot])
    stroke(prop.d, pot + [pot[0]], value=(50, 50, 54), alpha=205, width=2.2,
           wob=0.8, seed=sd + 30)
    for (lx, ly) in ((1640, 780), (1660, 756), (1680, 780)):
        leaf = ellipse_poly(lx, ly, 11, 26, n=12)
        stroke(prop.d, leaf + [leaf[0]], value=(80, 80, 84), alpha=160, width=1.6,
               wob=0.8, seed=sd + 31 + lx, passes=1)
    # 러그 (바닥 중앙)
    rug = [(560, 920), (1500, 920), (1500, 1000), (560, 1000)]
    solid(prop, [rug])
    hatch(prop.d, [rug], angle=3, spacing=12, value=(140, 140, 144), alpha=60,
          seed=sd + 40, dash=(14, 40, 26), width=1.4)
    stroke(prop.d, rug + [rug[0]], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.0, seed=sd + 41)
    # 고양이 (전경, prop 레이어): 왼쪽을 보는 옆모습 앉은 고양이
    _cat_sit(prop, 850, 920, sd + 50, facing=1)
    # 고양이 밥그릇 + 사료
    bowl = [(700, 896), (770, 896), (760, 920), (710, 920)]
    solid(prop, [bowl])
    stroke(prop.d, bowl + [bowl[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=sd + 60)
    for (fx, fy) in ((722, 892), (738, 888), (754, 892)):
        dot = ellipse_poly(fx, fy, 5, 5, n=10)
        stroke(prop.d, dot + [dot[0]], value=(70, 70, 74), alpha=170, width=1.6,
               wob=0.5, seed=sd + 61 + fx, passes=1)
    # 인물: 바닥에 앉아 왼쪽(고양이)을 보며 쓰다듬는다. 머리 (1250, 470)
    # 바닥 앉기: 다리를 왼쪽(고양이 쪽)으로 뻗어 무릎을 굽힌다
    for leg in ([(1200, 790), (1000, 800), (1000, 852), (1200, 852)],
                [(960, 852), (1010, 852), (1010, 900), (960, 900)]):
        solid(legs, [leg])
        hatch(legs.d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=sd + 70 + int(leg[0][0]), dash=(12, 26, 6), width=1.4)
        stroke(legs.d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=sd + 71 + int(leg[0][0]))
    boot = [(950, 890), (1020, 890), (1024, 900), (946, 900)]
    solid(legs, [boot])
    stroke(legs.d, boot + [boot[0]], value=(42, 42, 46), alpha=220, width=2.4,
           wob=1.0, seed=sd + 75)
    # 앉은 상체: 곧은 등, 스웨터
    torso_poly = [(1190, 560), (1310, 560), (1326, 660), (1330, 820), (1186, 820), (1178, 660)]
    solid(torso, [torso_poly])
    hatch(torso.d, [torso_poly], angle=-40, spacing=10, value=(132, 132, 136),
          alpha=55, seed=sd + 80, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(torso_poly, 8), value=(40, 40, 44), alpha=222,
           width=3.0, wob=1.4, seed=sd + 81)
    for (fx0, fy0, fx1, fy1) in ((1210, 640, 1204, 810), (1300, 640, 1308, 810)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                                 (fx1, fy1)], 6), value=(100, 100, 104), alpha=120,
               width=1.6, wob=0.8, seed=sd + 82 + fx0, passes=1)
    dl.neck_collar(head, 1250, 530, sd + 90)
    dl.head_profile(head, 1250, 470, 52, sd + 92, facing=-1)
    # 왼팔: 뒤로 짚어 몸을 받친다
    dl.arm_tube(arm, [(1312, 580), (1360, 660), (1390, 760)],
                [(1330, 604), (1374, 684), (1402, 780)], sd + 100)
    # 오른팔: 고양이 머리 쪽으로 뻗어 쓰다듬는다
    dl.arm_tube(arm, [(1202, 580), (1120, 640), (1040, 700)],
                [(1220, 604), (1134, 664), (1052, 724)], sd + 110)
    dl.arm_tube(arm, [(1040, 700), (980, 730), (930, 748)],
                [(1052, 724), (992, 752), (940, 768)], sd + 120)
    hand_poly = [(912, 740), (940, 732), (950, 756), (928, 768), (910, 760)]
    solid(arm, [hand_poly])
    stroke(arm.d, hand_poly + [hand_poly[0]], value=(48, 48, 52), alpha=210,
           width=2.4, wob=1.0, seed=sd + 128)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 등록 ----
CUSTOM_BUILDERS = {
    "d_phone": _build_d_phone,
    "d_letter": _build_d_letter,
    "d_gift": _build_d_gift,
    "d_party": _build_d_party,
    "d_album": _build_d_album,
    "d_friend_wait": _build_d_friend_wait,
    "d_goodbye": _build_d_goodbye,
    "d_reunion": _build_d_reunion,
    "d_frame": _build_d_frame,
    "d_cat": _build_d_cat,
}

BUBBLE = {
    "phone": {"bubble": (1450.0, 270.0), "rx": 420.0, "ry": 190.0, "head": (680, 452)},
    "letter": {"bubble": (1450.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (640, 470)},
    "gift": {"bubble": (480.0, 270.0), "rx": 420.0, "ry": 190.0, "head": (1280, 448)},
    "party": {"bubble": (480.0, 260.0), "rx": 420.0, "ry": 190.0, "head": (1250, 430)},
    "album": {"bubble": (1450.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (700, 480)},
    "friend_wait": {"bubble": (480.0, 240.0), "rx": 400.0, "ry": 160.0, "head": (1720, 452)},
    "goodbye": {"bubble": (1450.0, 235.0), "rx": 420.0, "ry": 160.0, "head": (620, 452)},
    "reunion": {"bubble": (1480.0, 250.0), "rx": 400.0, "ry": 170.0, "head": (950, 455)},
    "frame": {"bubble": (1450.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (700, 448)},
    "cat": {"bubble": (480.0, 260.0), "rx": 420.0, "ry": 190.0, "head": (1250, 470)},
}
