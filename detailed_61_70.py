#!/usr/bin/env python3
"""61~70번 (일·창작) 세밀화 빌더 — 목탄화 스타일, 각 씬 처음부터 다시 그리기.

원본 템플릿(pose_lib.draw_head/draw_torso/...)은 쓰지 않는다.
detail_lib 헬퍼 + engine 원시 함수로 직접 그린다.
"""
import math

import pose_lib as pl
import detail_lib as dl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid


def _room(bg, seed, wall_y=640):
    """실내: 벽선 + 바닥 해칭."""
    d = bg.d
    stroke(d, [(60, wall_y), (1860, wall_y)], value=(150, 150, 154), alpha=60,
           width=1.4, wob=1.2, seed=seed, passes=1)
    dl.ground_hatch(bg, 900, seed + 1)


def _floor_out(bg, seed, y0=900):
    dl.ground_hatch(bg, y0, seed)


def _arm_to(arm, shoulder, elbow, hand, seed):
    """어깨→팔꿈치→손: 두 구간 팔통 + 손."""
    dl.arm_tube(arm, [(shoulder[0] - 10, shoulder[1] - 8),
                      ((shoulder[0] + elbow[0]) / 2 - 10, (shoulder[1] + elbow[1]) / 2 - 6),
                      (elbow[0] - 10, elbow[1] - 10)],
                [(shoulder[0] + 22, shoulder[1] + 16),
                 ((shoulder[0] + elbow[0]) / 2 + 22, (shoulder[1] + elbow[1]) / 2 + 16),
                 (elbow[0] + 22, elbow[1] + 12)], seed)
    dl.arm_tube(arm, [(elbow[0] - 10, elbow[1] - 10),
                      ((elbow[0] + hand[0]) / 2 - 6, (elbow[1] + hand[1]) / 2 - 8),
                      (hand[0] - 8, hand[1] - 8)],
                [(elbow[0] + 22, elbow[1] + 12),
                 ((elbow[0] + hand[0]) / 2 + 18, (elbow[1] + hand[1]) / 2 + 10),
                 (hand[0] + 16, hand[1] + 14)], seed + 10)
    hp = [(hand[0] - 6, hand[1] - 8), (hand[0] + 18, hand[1] - 12),
          (hand[0] + 26, hand[1] + 4), (hand[0] + 8, hand[1] + 16),
          (hand[0] - 4, hand[1] + 10)]
    solid(arm, [hp])
    stroke(arm.d, hp + [hp[0]], value=(48, 48, 52), alpha=205, width=2.2,
           wob=1.0, seed=seed + 20)


def _seated_legs(legs, hip_x, hip_y, knee_x, knee_y, foot_x, foot_y, seed, spread=0):
    """앉은 다리: 허벅지(수평)→정강이(수직)→신발. 한쪽 다리."""
    d = legs.d
    thigh = [(hip_x - 14, hip_y - 16), (knee_x - 16, knee_y - 18),
             (knee_x - 14, knee_y + 14), (hip_x - 12, hip_y + 16)]
    solid(legs, [thigh])
    hatch(d, [thigh], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
          seed=seed, dash=(12, 26, 6), width=1.4)
    stroke(d, thigh + [thigh[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 1)
    shin = [(knee_x - 16, knee_y - 10), (knee_x + 12, knee_y - 10),
            (foot_x + 14, foot_y - 26), (foot_x - 14, foot_y - 26)]
    solid(legs, [shin])
    stroke(d, shin + [shin[0]], value=(44, 44, 48), alpha=215, width=2.6,
           wob=1.2, seed=seed + 2)
    shoe = [(foot_x - 16, foot_y - 26), (foot_x + 16, foot_y - 26),
            (foot_x + 34, foot_y), (foot_x - 18, foot_y)]
    solid(legs, [shoe])
    stroke(d, shoe + [shoe[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 3)


def _stand_legs(legs, cx, hip_y, foot_y, seed, wide=60):
    """선 다리 2개 + 신발 + 그림자. 곧은 상체 기준."""
    d = legs.d
    for sgn in (-1, 1):
        lx = cx + sgn * wide
        leg = [(lx - 26, hip_y), (lx + 26, hip_y), (lx + 22, foot_y - 30),
               (lx - 22, foot_y - 30)]
        solid(legs, [leg])
        hatch(d, [leg], angle=70, spacing=9, value=(120, 120, 124), alpha=70,
              seed=seed + int(lx), dash=(12, 26, 6), width=1.4)
        stroke(d, leg + [leg[0]], value=(44, 44, 48), alpha=215, width=2.6,
               wob=1.2, seed=seed + 1 + int(lx))
        shoe = [(lx - 28, foot_y - 30), (lx + 24, foot_y - 30),
                (lx + 40, foot_y), (lx - 30, foot_y)]
        solid(legs, [shoe])
        stroke(d, shoe + [shoe[0]], value=(42, 42, 46), alpha=220, width=2.6,
               wob=1.0, seed=seed + 2 + int(lx))
    sh = ellipse_poly(cx, foot_y + 8, 120, 12, n=20)
    hatch(d, [sh], angle=-40, spacing=6, value=(110, 110, 114), alpha=70,
          seed=seed + 4, dash=(10, 22, 6), width=1.4)


def _torso_block(torso, x0, y_top, x1, y_bot, seed, jacket=True):
    """곧은 상체: 어깨→허리 사각 블록 + 솔기·주름·단추."""
    d = torso.d
    poly = [(x0, y_top), (x1, y_top), (x1 + 8, y_bot), (x0 - 8, y_bot)]
    solid(torso, [poly])
    hatch(d, [poly], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
          seed=seed, dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(poly, 8), value=(40, 40, 44), alpha=222, width=3.0,
           wob=1.6, seed=seed + 1)
    cxm = (x0 + x1) // 2
    stroke(d, [(cxm, y_top + 12), (cxm, y_bot)], value=(90, 90, 94), alpha=130,
           width=1.8, wob=0.8, seed=seed + 2, passes=1)
    for (fx0, fy0, fx1, fy1) in ((x0 + 18, y_top + 60, x0 + 10, y_bot - 10),
                                 (x1 - 18, y_top + 60, x1 + 10, y_bot - 10)):
        stroke(d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                           (fx1, fy1)], 6), value=(100, 100, 104), alpha=120,
               width=1.6, wob=0.8, seed=seed + 3 + int(fx0), passes=1)
    if jacket:
        for by in (y_top + 70, y_top + 120):
            dot = ellipse_poly(cxm, by, 4, 4, n=10)
            stroke(d, dot + [dot[0]], value=(60, 60, 64), alpha=190, width=1.8,
                   wob=0.5, seed=seed + 4 + int(by), passes=1)


# ---------------------------------------------------------------- 61 piano ----
def _build_d_piano(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _room(bg, seed)
    # 벽 장식: 액자 2개 (왼쪽 벽, 말풍선 아래)
    for (fx, fy, fw, fh) in ((120, 470, 150, 110), (300, 500, 120, 90)):
        fr = [(fx, fy), (fx + fw, fy), (fx + fw, fy + fh), (fx, fy + fh)]
        solid(bg, [fr])
        stroke(d, fr + [fr[0]], value=(50, 50, 54), alpha=210, width=2.6,
               wob=1.0, seed=seed + 10 + int(fx))
        stroke(d, [(fx + 14, fy + fh - 14), (fx + fw - 14, fy + 14)],
               value=(90, 90, 94), alpha=150, width=1.6, wob=0.8,
               seed=seed + 11 + int(fx), passes=1)
    # 커튼: 오른쪽 벽
    for cx0 in (1780, 1830):
        stroke(d, catmull([(cx0, 460), (cx0 + 12, 560), (cx0 - 6, 660),
                           (cx0 + 10, 760)], 8), value=(90, 90, 94), alpha=150,
               width=2.0, wob=1.0, seed=seed + 20 + int(cx0), passes=1)
    # ---- 그랜드 피아노 (prop): 몸통·열린 뚜껑·다리 3개·건반 ----
    pd = prop.d
    body = [(1020, 560), (1560, 560), (1610, 620), (1570, 720), (1040, 720),
            (1020, 640)]
    solid(prop, [body])
    hatch(pd, [body], angle=-40, spacing=12, value=(130, 130, 134), alpha=60,
          seed=seed + 30, dash=(16, 34, 8), width=1.5)
    stroke(pd, body + [body[0]], value=(40, 40, 44), alpha=225, width=3.2,
           wob=1.2, seed=seed + 31)
    # 열린 뚜껑: 몸통 위로 세워진 판 + 받침대
    lid = [(1060, 560), (1180, 480), (1560, 480), (1500, 560)]
    solid(prop, [lid])
    hatch(pd, [lid], angle=55, spacing=11, value=(120, 120, 124), alpha=70,
          seed=seed + 32, dash=(14, 30, 8), width=1.5)
    stroke(pd, lid + [lid[0]], value=(42, 42, 46), alpha=220, width=2.8,
           wob=1.2, seed=seed + 33)
    stroke(pd, [(1360, 545), (1420, 505)], value=(60, 60, 64), alpha=190,
           width=2.4, wob=0.8, seed=seed + 34, passes=1)
    # 뚜껑 안 금빛 현: 가로줄 몇 개
    for ky in (505, 525, 545):
        stroke(pd, [(1240, ky), (1480, ky)], value=(110, 110, 114), alpha=110,
               width=1.4, wob=0.6, seed=seed + 35 + int(ky), passes=1, step=5)
    # 다리 3개 + 페달
    for lx in (1060, 1330, 1560):
        stroke(pd, [(lx, 720), (lx, 900)], value=(46, 46, 50), alpha=215,
               width=3.0, wob=1.0, seed=seed + 40 + int(lx), passes=1)
    stroke(pd, [(1290, 872), (1370, 872)], value=(60, 60, 64), alpha=190,
           width=2.2, wob=0.6, seed=seed + 41, passes=1)
    stroke(pd, [(1330, 872), (1330, 900)], value=(60, 60, 64), alpha=190,
           width=2.2, wob=0.6, seed=seed + 42, passes=1)
    # 건반대: 흰 건반 + 검은 건반
    kb = [(1020, 660), (1560, 660), (1560, 700), (1020, 700)]
    solid(prop, [kb])
    stroke(pd, kb + [kb[0]], value=(44, 44, 48), alpha=215, width=2.4,
           wob=1.0, seed=seed + 43)
    for k in range(14):
        kx = 1030 + k * 38
        stroke(pd, [(kx, 662), (kx, 698)], value=(80, 80, 84), alpha=170,
               width=1.6, wob=0.5, seed=seed + 44 + k, passes=1)
    for k in range(10):
        kx = 1052 + k * 52
        if k % 7 in (2, 6):
            continue
        bk = [(kx, 662), (kx + 20, 662), (kx + 20, 686), (kx, 686)]
        fill_ink(pd, [bk], angle=62, value=(46, 46, 50), alpha=190,
                 seed=seed + 45 + k, spacing=2.4, width=2.2)
    # 악보대 + 악보 (흰 종이 + 오선)
    stand = [(1150, 505), (1350, 505), (1350, 575), (1150, 575)]
    solid(prop, [stand])
    stroke(pd, stand + [stand[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 46)
    for sy in (525, 540, 555, 568):
        stroke(pd, [(1170, sy), (1330, sy)], value=(100, 100, 104), alpha=140,
               width=1.3, wob=0.5, seed=seed + 47 + int(sy), passes=1, step=4)
    for (nx, ny) in ((1190, 520), (1240, 536), (1290, 524)):
        dot = ellipse_poly(nx, ny, 5, 4, n=10)
        stroke(pd, dot + [dot[0]], value=(70, 70, 74), alpha=180, width=1.6,
               wob=0.5, seed=seed + 48 + int(nx), passes=1)
    # 벤치
    bench = [(620, 780), (880, 780), (880, 812), (620, 812)]
    solid(prop, [bench])
    stroke(pd, bench + [bench[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.2, seed=seed + 49)
    for lx in (650, 850):
        stroke(pd, [(lx, 812), (lx, 900)], value=(48, 48, 52), alpha=210,
               width=2.6, wob=1.0, seed=seed + 50 + int(lx), passes=1)
    # ---- 앉은 인물: 옆모습, 오른쪽(피아노)을 본다 ----
    dl.head_profile(head, 760, 480, 52, seed + 60, facing=1)
    dl.neck_collar(torso, 760, 528, seed + 61)
    _torso_block(torso, 700, 545, 820, 780, seed + 62)
    # 재킷 뒷주머니·소매 단추
    _seated_legs(legs, 760, 760, 880, 780, 880, 900, seed + 63)
    _seated_legs(legs, 800, 770, 920, 790, 920, 900, seed + 64)
    # 오른팔: 건반 위로 뻗음 (손가락이 건반에 닿음)
    _arm_to(arm, (812, 570), (920, 620), (1010, 672), seed + 65)
    # 왼팔: 건반 왼쪽 위
    _arm_to(arm, (712, 570), (820, 630), (940, 668), seed + 66)
    # 손가락: 건반 위에 작은 획 3개
    for (fx0, fy0) in ((1000, 672), (930, 668)):
        for k in range(3):
            stroke(arm.d, [(fx0 + k * 12, fy0), (fx0 + k * 12 + 6, fy0 + 10)],
                   value=(48, 48, 52), alpha=200, width=2.0, wob=0.5,
                   seed=seed + 67 + int(fx0) + k, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# --------------------------------------------------------------- 62 violin ----
def _build_d_violin(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _room(bg, seed)
    # 벽: 액자(바이올린 그림) + 벽난로 선반 위 작은 화병
    fr = [(120, 480), (300, 480), (300, 620), (120, 620)]
    solid(bg, [fr])
    stroke(d, fr + [fr[0]], value=(50, 50, 54), alpha=210, width=2.6,
           wob=1.0, seed=seed + 10)
    stroke(d, [(210, 600), (210, 500)], value=(80, 80, 84), alpha=160,
           width=1.8, wob=0.8, seed=seed + 11, passes=1)
    stroke(d, catmull([(150, 560), (190, 540), (230, 555), (270, 530)], 6),
           value=(90, 90, 94), alpha=150, width=1.6, wob=0.8, seed=seed + 12,
           passes=1)
    # 바닥 러그: 타원 + 무늬
    rug = ellipse_poly(1250, 940, 380, 46, n=28)
    hatch(d, [rug], angle=-40, spacing=10, value=(140, 140, 144), alpha=55,
          seed=seed + 13, dash=(14, 30, 8), width=1.4)
    stroke(d, rug + [rug[0]], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.2, seed=seed + 14, passes=1)
    # 악보대 (왼쪽, 인물 앞): 삼각 다리 + 악보
    pd = prop.d
    stroke(pd, [(1010, 520), (1010, 900)], value=(46, 46, 50), alpha=215,
           width=3.0, wob=1.0, seed=seed + 15, passes=1)
    stroke(pd, [(1010, 900), (950, 900)], value=(60, 60, 64), alpha=180,
           width=2.2, wob=0.8, seed=seed + 16, passes=1)
    stroke(pd, [(1010, 900), (1070, 900)], value=(60, 60, 64), alpha=180,
           width=2.2, wob=0.8, seed=seed + 17, passes=1)
    sheet = [(930, 440), (1090, 440), (1090, 530), (930, 530)]
    solid(prop, [sheet])
    stroke(pd, sheet + [sheet[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 18)
    for sy in (462, 478, 494, 510):
        stroke(pd, [(948, sy), (1072, sy)], value=(100, 100, 104), alpha=140,
               width=1.3, wob=0.5, seed=seed + 19 + int(sy), passes=1, step=4)
    # ---- 선 인물: 옆모습, 왼쪽(악보)을 본다. 곧은 상체 ----
    dl.head_profile(head, 1250, 430, 52, seed + 20, facing=-1)
    dl.neck_collar(torso, 1250, 478, seed + 21)
    _torso_block(torso, 1190, 495, 1310, 700, seed + 22)
    # 어깨에 걸친 숄
    shawl = [(1190, 500), (1310, 500), (1300, 560), (1200, 560)]
    solid(torso, [shawl])
    stroke(torso.d, shawl + [shawl[0]], value=(60, 60, 64), alpha=180,
           width=2.0, wob=1.0, seed=seed + 23)
    _stand_legs(legs, 1250, 700, 900, seed + 24, wide=55)
    # 바이올린 (handprop): 턱 아래 왼편, 몸통 + f자 구멍 + 현 + 지판
    hd = handprop.d
    # 바이올린 몸통: 허리가 들어간 8자형 다각형 (매끈하게)
    vbody = [(1118, 478), (1148, 472), (1168, 492), (1152, 514),
             (1172, 536), (1158, 566), (1128, 570), (1104, 550),
             (1098, 520), (1106, 494)]
    solid(handprop, [vbody])
    hatch(hd, [vbody], angle=-40, spacing=8, value=(120, 120, 124), alpha=80,
          seed=seed + 31, dash=(12, 26, 6), width=1.4)
    stroke(hd, catmull(vbody, 8) + [catmull(vbody, 8)[0]],
           value=(44, 44, 48), alpha=220, width=2.8, wob=1.2, seed=seed + 32)
    for (fx0, fy0, fx1, fy1) in ((1120, 505, 1112, 520), (1162, 505, 1170, 520)):
        stroke(hd, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2 - 6),
                            (fx1, fy1)], 5), value=(70, 70, 74), alpha=180,
               width=2.0, wob=0.6, seed=seed + 33 + int(fx0), passes=1)
    stroke(hd, [(1196, 512), (1262, 478)], value=(50, 50, 54), alpha=210,
           width=3.0, wob=0.8, seed=seed + 34, passes=1)
    stroke(hd, [(1140, 500), (1250, 470)], value=(90, 90, 94), alpha=150,
           width=1.4, wob=0.5, seed=seed + 35, passes=1, step=4)
    # 왼팔: 바이올린 지판을 받침 (어깨→지판 아래 손)
    _arm_to(arm, (1200, 520), (1170, 500), (1210, 486), seed + 36)
    # 활: 오른손에서 바이올린 몸통을 가로지르는 긴 막대 + 말총
    stroke(handprop.d, [(1230, 640), (1090, 500)], value=(52, 52, 56),
           alpha=215, width=3.0, wob=0.8, seed=seed + 37, passes=1)
    stroke(handprop.d, [(1226, 652), (1096, 512)], value=(100, 100, 104),
           alpha=150, width=1.6, wob=0.6, seed=seed + 38, passes=1)
    # 오른팔: 활을 쥔 손이 몸통 아래쪽으로
    _arm_to(arm, (1300, 520), (1280, 590), (1236, 640), seed + 39)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ---------------------------------------------------------------- 63 paint ----
def _build_d_paint(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _room(bg, seed)
    # 벽: 걸린 그림 2점 (오른쪽 벽, 말풍선 반대편)
    for (fx, fy, fw, fh, sd) in ((1560, 470, 170, 120, 10), (1560, 640, 130, 90, 11)):
        fr = [(fx, fy), (fx + fw, fy), (fx + fw, fy + fh), (fx, fy + fh)]
        solid(bg, [fr])
        stroke(d, fr + [fr[0]], value=(50, 50, 54), alpha=210, width=2.6,
               wob=1.0, seed=seed + sd)
        stroke(d, catmull([(fx + 14, fy + fh - 16), (fx + fw // 2, fy + 20),
                           (fx + fw - 14, fy + fh - 16)], 6),
               value=(90, 90, 94), alpha=150, width=1.8, wob=0.8,
               seed=seed + sd + 1, passes=1)
    # 바닥: 물감 묻은 헝겊 + 물감 튜브
    rag = blob(1620, 950, 90, 22, bumps=6, seed=seed + 20, amp=0.2)
    solid(bg, [rag])
    stroke(d, rag + [rag[0]], value=(80, 80, 84), alpha=160, width=2.0,
           wob=1.2, seed=seed + 21)
    for (tx, ty) in ((1560, 930), (1590, 945)):
        tube = [(tx, ty), (tx + 34, ty), (tx + 34, ty + 14), (tx, ty + 14)]
        solid(bg, [tube])
        stroke(d, tube + [tube[0]], value=(60, 60, 64), alpha=180, width=1.8,
               wob=0.6, seed=seed + 22 + int(tx), passes=1)
    # ---- 이젤 + 캔버스 (prop, 왼쪽) ----
    pd = prop.d
    # 이젤 다리 3개
    stroke(pd, [(700, 470), (620, 900)], value=(46, 46, 50), alpha=215,
           width=3.0, wob=1.2, seed=seed + 30, passes=1)
    stroke(pd, [(900, 470), (980, 900)], value=(46, 46, 50), alpha=215,
           width=3.0, wob=1.2, seed=seed + 31, passes=1)
    stroke(pd, [(800, 470), (800, 900)], value=(60, 60, 64), alpha=180,
           width=2.4, wob=1.0, seed=seed + 32, passes=1)
    stroke(pd, [(640, 760), (960, 760)], value=(60, 60, 64), alpha=180,
           width=2.2, wob=0.8, seed=seed + 33, passes=1)
    # 캔버스: 산 + 해 + 새가 그려진 그림
    cv = [(660, 480), (940, 480), (940, 760), (660, 760)]
    solid(prop, [cv])
    stroke(pd, cv + [cv[0]], value=(42, 42, 46), alpha=225, width=3.2,
           wob=1.2, seed=seed + 34)
    sun_d = ellipse_poly(880, 540, 26, 26, n=24)
    solid(prop, [sun_d])
    stroke(pd, sun_d + [sun_d[0]], value=(80, 80, 84), alpha=190, width=2.0,
           wob=0.8, seed=seed + 35)
    mtn = [(660, 760), (660, 660), (760, 580), (830, 660), (880, 610),
           (940, 680), (940, 760)]
    solid(prop, [mtn])
    hatch(pd, [mtn], angle=55, spacing=9, value=(110, 110, 114), alpha=110,
          seed=seed + 36, dash=(12, 26, 6), width=1.5)
    stroke(pd, catmull(mtn, 8), value=(60, 60, 64), alpha=200, width=2.4,
           wob=1.2, seed=seed + 37)
    stroke(pd, [(700, 700), (940, 700)], value=(100, 100, 104), alpha=130,
           width=1.6, wob=0.8, seed=seed + 38, passes=1, step=5)
    for (gx, gy, s) in ((720, 540, 10), (780, 520, 8)):
        stroke(pd, [(gx - s, gy + 5), (gx, gy), (gx + s, gy + 5)],
               value=(70, 70, 74), alpha=180, width=1.8, wob=0.7,
               seed=seed + 39 + int(gx), passes=1)
    # 팔레트 (handprop): 타원 + 물감 점 5개 + 엄지 구멍
    hd = handprop.d
    pal = ellipse_poly(1180, 700, 62, 40, n=24)
    solid(handprop, [pal])
    stroke(hd, pal + [pal[0]], value=(48, 48, 52), alpha=215, width=2.6,
           wob=1.2, seed=seed + 40)
    for (px, py, sd) in ((1150, 682, 41), (1180, 676, 42), (1210, 686, 43),
                         (1160, 716, 44), (1200, 716, 45)):
        dot = ellipse_poly(px, py, 8, 7, n=12)
        stroke(hd, dot + [dot[0]], value=(70, 70, 74), alpha=180, width=1.8,
               wob=0.5, seed=seed + sd, passes=1)
    hole = ellipse_poly(1180, 706, 10, 9, n=12)
    stroke(hd, hole + [hole[0]], value=(80, 80, 84), alpha=170, width=1.8,
           wob=0.5, seed=seed + 46, passes=1)
    # ---- 선 인물: 옆모습, 왼쪽(이젤)을 본다 ----
    dl.head_profile(head, 1300, 440, 52, seed + 50, facing=-1)
    dl.neck_collar(torso, 1300, 488, seed + 51)
    _torso_block(torso, 1240, 505, 1360, 700, seed + 52)
    # 앞치마: 가슴부터 허리까지
    ap = [(1252, 520), (1348, 520), (1360, 700), (1240, 700)]
    solid(torso, [ap])
    hatch(torso.d, [ap], angle=-40, spacing=12, value=(132, 132, 136),
          alpha=50, seed=seed + 53, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, ap + [ap[0]], value=(48, 48, 52), alpha=205, width=2.4,
           wob=1.2, seed=seed + 54)
    stroke(torso.d, [(1260, 640), (1340, 640)], value=(80, 80, 84), alpha=160,
           width=1.8, wob=0.8, seed=seed + 55, passes=1)
    _stand_legs(legs, 1300, 700, 900, seed + 56, wide=55)
    # 오른팔: 붓을 들고 캔버스 쪽으로 뻗음
    _arm_to(arm, (1252, 530), (1140, 560), (990, 600), seed + 57)
    # 붓: 손에서 캔버스까지 가는 막대 + 붓끝
    stroke(handprop.d, [(990, 600), (946, 612)], value=(52, 52, 56),
           alpha=215, width=3.0, wob=0.6, seed=seed + 58, passes=1)
    stroke(handprop.d, [(946, 612), (930, 616)], value=(70, 70, 74),
           alpha=190, width=4.0, wob=0.5, seed=seed + 59, passes=1)
    # 왼팔: 팔레트를 받침
    _arm_to(arm, (1348, 530), (1280, 620), (1180, 690), seed + 60)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ---------------------------------------------------------------- 64 write ----
def _build_d_write(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _room(bg, seed)
    # 벽: 창문 (왼쪽, 달빛이 드는) + 책장 (오른쪽 아래)
    win = [(120, 460), (380, 460), (380, 700), (120, 700)]
    solid(bg, [win])
    stroke(d, win + [win[0]], value=(50, 50, 54), alpha=215, width=3.0,
           wob=1.2, seed=seed + 10)
    stroke(d, [(250, 460), (250, 700)], value=(70, 70, 74), alpha=190,
           width=2.2, wob=0.8, seed=seed + 11, passes=1)
    stroke(d, [(120, 580), (380, 580)], value=(70, 70, 74), alpha=190,
           width=2.2, wob=0.8, seed=seed + 12, passes=1)
    dl.moon(bg, 180, 520, 26, seed + 13)
    dl.stars(bg, seed + 14, n=14, y_max=680)
    # 책장: 오른쪽 벽 아래, 책등 8권
    pd = prop.d
    shelf = [(1560, 640), (1860, 640), (1860, 660), (1560, 660)]
    solid(prop, [shelf])
    stroke(pd, shelf + [shelf[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 15)
    for k in range(8):
        bx = 1570 + k * 36
        bk = [(bx, 560 + (k % 3) * 8), (bx + 28, 560 + (k % 3) * 8),
              (bx + 28, 640), (bx, 640)]
        solid(prop, [bk])
        hatch(pd, [bk], angle=80, spacing=7, value=(120, 120, 124), alpha=70,
              seed=seed + 16 + k, dash=(10, 22, 6), width=1.3)
        stroke(pd, bk + [bk[0]], value=(60, 60, 64), alpha=180, width=1.8,
               wob=0.7, seed=seed + 17 + k, passes=1)
    # ---- 책상 (prop): 상판 + 서랍 + 다리, 왼쪽 인물 앞 ----
    desk = [(480, 700), (1180, 700), (1180, 740), (480, 740)]
    solid(prop, [desk])
    hatch(pd, [desk], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=seed + 20, dash=(18, 40, 12), width=1.3)
    stroke(pd, desk + [desk[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=seed + 21)
    drawer = [(500, 740), (700, 740), (700, 820), (500, 820)]
    solid(prop, [drawer])
    stroke(pd, drawer + [drawer[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 22)
    dot = ellipse_poly(600, 780, 6, 6, n=10)
    stroke(pd, dot + [dot[0]], value=(60, 60, 64), alpha=190, width=1.8,
           wob=0.5, seed=seed + 23, passes=1)
    for lx in (500, 1150):
        stroke(pd, [(lx, 740), (lx, 900)], value=(48, 48, 52), alpha=210,
               width=2.6, wob=1.0, seed=seed + 24 + int(lx), passes=1)
    # 스탠드: 왼쪽 책상 위, 갓 + 빛
    stroke(pd, [(560, 700), (560, 590)], value=(46, 46, 50), alpha=215,
           width=2.6, wob=0.8, seed=seed + 25, passes=1)
    lamp = [(520, 590), (600, 590), (580, 545), (540, 545)]
    solid(prop, [lamp])
    stroke(pd, lamp + [lamp[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 26)
    for k in range(5):
        stroke(pd, [(540 + k * 10, 600), (530 + k * 14, 640)],
               value=(120, 120, 124), alpha=90, width=1.4, wob=0.8,
               seed=seed + 27 + k, passes=1)
    # 열린 노트: 두 페이지 + 글줄 + 여백 낙서
    nb = [(760, 660), (1060, 660), (1060, 700), (760, 700)]
    solid(prop, [nb])
    stroke(pd, nb + [nb[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 28)
    stroke(pd, [(910, 660), (910, 700)], value=(80, 80, 84), alpha=160,
           width=1.8, wob=0.6, seed=seed + 29, passes=1)
    for ly in (672, 682, 692):
        stroke(pd, [(780, ly), (895, ly)], value=(100, 100, 104), alpha=140,
               width=1.3, wob=0.5, seed=seed + 30 + int(ly), passes=1, step=4)
        stroke(pd, [(925, ly), (1040, ly)], value=(100, 100, 104), alpha=140,
               width=1.3, wob=0.5, seed=seed + 31 + int(ly), passes=1, step=4)
    # 잉크병 + 펜꽂이
    ink = [(1090, 672), (1120, 672), (1120, 700), (1090, 700)]
    fill_ink(pd, [ink], angle=62, value=(46, 46, 50), alpha=185, seed=seed + 32,
             spacing=2.4, width=2.2)
    stroke(pd, ink + [ink[0]], value=(44, 44, 48), alpha=210, width=2.2,
           wob=0.8, seed=seed + 33)
    # 의자: 등받이 + 좌판 (인물 뒤)
    chair = [(560, 780), (820, 780), (820, 812), (560, 812)]
    solid(prop, [chair])
    stroke(pd, chair + [chair[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.2, seed=seed + 34)
    back = [(560, 620), (560, 780), (592, 780), (592, 620)]
    solid(prop, [back])
    stroke(pd, back + [back[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 35)
    for lx in (590, 790):
        stroke(pd, [(lx, 812), (lx, 900)], value=(48, 48, 52), alpha=210,
               width=2.6, wob=1.0, seed=seed + 36 + int(lx), passes=1)
    # ---- 앉은 인물: 옆모습, 오른쪽(노트)을 본다 ----
    dl.head_profile(head, 700, 470, 52, seed + 40, facing=1)
    dl.neck_collar(torso, 700, 518, seed + 41)
    _torso_block(torso, 640, 535, 760, 780, seed + 42)
    _seated_legs(legs, 700, 760, 830, 780, 830, 900, seed + 43)
    _seated_legs(legs, 740, 770, 870, 790, 870, 900, seed + 44)
    # 오른팔: 펜을 쥐고 노트 위로
    _arm_to(arm, (752, 560), (860, 620), (950, 668), seed + 45)
    # 펜: 손에서 노트까지 가는 가는 막대
    stroke(handprop.d, [(950, 668), (986, 686)], value=(50, 50, 54),
           alpha=215, width=2.6, wob=0.5, seed=seed + 46, passes=1)
    # 왼팔: 노트 왼쪽 페이지를 누름
    _arm_to(arm, (652, 560), (720, 630), (800, 672), seed + 47)
    # 턱을 괴는 듯한 왼손? 대신 노트 누르는 손으로 유지
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ---------------------------------------------------------------- 65 photo ----
def _build_d_photo(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 야외: 낮 하늘 + 먼 산 + 들판 + 큰 나무 (왼쪽)
    dl.sky_day(bg, seed, bottom=660)
    dl.cloud_puff(bg, 300, 180, 120, 34, seed + 1)
    dl.cloud_puff(bg, 1650, 140, 140, 36, seed + 2)
    dl.sun(bg, 1720, 150, 40, seed + 3)
    ridge = [(0, 660), (300, 580), (600, 640), (900, 560), (1200, 630),
             (1500, 590), (1920, 650), (1920, 660)]
    solid(bg, [ridge])
    hatch(d, [ridge], angle=-40, spacing=11, value=(130, 130, 134), alpha=55,
          seed=seed + 4, dash=(14, 30, 8), width=1.4)
    stroke(d, catmull(ridge, 8), value=(70, 70, 74), alpha=180, width=2.2,
           wob=1.4, seed=seed + 5)
    dl.horizon(bg, 660, seed + 6)
    _floor_out(bg, seed + 7, y0=900)
    # 왼쪽 큰 나무 + 풀
    dl.tree_big(bg, 220, 900, 380, seed + 8)
    for (gx, gy) in ((500, 920), (900, 940), (1500, 930), (1750, 920)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 9 + int(gx))
    # 들꽃: 줄기 + 꽃잎
    for (fx, fy, sd) in ((620, 930, 10), (980, 950, 11), (1420, 940, 12)):
        stroke(d, [(fx, fy), (fx, fy - 46)], value=(80, 80, 84), alpha=170,
               width=1.8, wob=0.8, seed=seed + sd, passes=1)
        fl = ellipse_poly(fx, fy - 52, 10, 10, n=12)
        stroke(d, fl + [fl[0]], value=(70, 70, 74), alpha=180, width=1.8,
               wob=0.6, seed=seed + sd + 1, passes=1)
    # ---- 선 인물: 옆모습, 왼쪽(풍경)을 본다. 카메라를 얼굴 앞에 ----
    dl.head_profile(head, 1250, 430, 52, seed + 20, facing=-1)
    dl.neck_collar(torso, 1250, 478, seed + 21)
    _torso_block(torso, 1190, 495, 1310, 700, seed + 22)
    # 조끼: 앞주머니 2개
    for (px, py) in ((1210, 600), (1270, 600)):
        flap = [(px, py), (px + 30, py), (px + 30, py + 16), (px, py + 16)]
        stroke(torso.d, flap + [flap[0]], value=(80, 80, 84), alpha=160,
               width=1.8, wob=0.6, seed=seed + 23 + int(px), passes=1)
    _stand_legs(legs, 1250, 700, 900, seed + 24, wide=55)
    # 카메라 (handprop): 몸통 + 렌즈 + 뷰파인더 + 셔터 + 스트랩
    hd = handprop.d
    cam = [(1110, 430), (1200, 430), (1200, 500), (1110, 500)]
    solid(handprop, [cam])
    hatch(hd, [cam], angle=-40, spacing=8, value=(120, 120, 124), alpha=80,
          seed=seed + 30, dash=(12, 26, 6), width=1.4)
    stroke(hd, cam + [cam[0]], value=(42, 42, 46), alpha=225, width=3.0,
           wob=1.0, seed=seed + 31)
    lens = ellipse_poly(1110, 465, 26, 26, n=24)
    solid(handprop, [lens])
    stroke(hd, lens + [lens[0]], value=(44, 44, 48), alpha=220, width=2.6,
           wob=0.8, seed=seed + 32)
    inner = ellipse_poly(1110, 465, 13, 13, n=18)
    fill_ink(hd, [inner], angle=62, value=(40, 40, 44), alpha=200,
             seed=seed + 33, spacing=2.2, width=2.2)
    vf = [(1160, 430), (1180, 430), (1180, 414), (1160, 414)]
    solid(handprop, [vf])
    stroke(hd, vf + [vf[0]], value=(50, 50, 54), alpha=205, width=2.2,
           wob=0.8, seed=seed + 34)
    stroke(hd, [(1190, 430), (1190, 418)], value=(60, 60, 64), alpha=190,
           width=2.2, wob=0.6, seed=seed + 35, passes=1)
    # 스트랩: 카메라 아래에서 목으로
    stroke(hd, catmull([(1120, 500), (1160, 560), (1220, 540), (1240, 500)], 8),
           value=(70, 70, 74), alpha=180, width=2.2, wob=1.0, seed=seed + 36,
           passes=1)
    # 양팔: 카메라를 받침 (오른손 아래·왼손 옆)
    _arm_to(arm, (1200, 520), (1170, 480), (1160, 500), seed + 37)
    _arm_to(arm, (1300, 520), (1260, 470), (1200, 470), seed + 38)
    # 가방: 어깨에 멘 카메라 가방 (오른쪽 옆)
    bag = [(1330, 640), (1410, 640), (1410, 720), (1330, 720)]
    solid(front, [bag])
    hatch(front.d, [bag], angle=70, spacing=8, value=(120, 120, 124),
          alpha=70, seed=seed + 39, dash=(12, 26, 6), width=1.4)
    stroke(front.d, bag + [bag[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 40)
    stroke(front.d, [(1330, 680), (1410, 680)], value=(80, 80, 84), alpha=160,
           width=1.8, wob=0.6, seed=seed + 41, passes=1)
    stroke(front.d, catmull([(1310, 500), (1340, 580), (1360, 640)], 6),
           value=(70, 70, 74), alpha=180, width=2.2, wob=1.0, seed=seed + 42,
           passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ---------------------------------------------------------------- 66 dance ----
def _build_d_dance(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _room(bg, seed)
    # 벽: 커튼 양쪽 + 전구 줄 (위쪽, 말풍선 아래쪽은 비움)
    for cx0 in (120, 1800):
        for k in range(4):
            yy = 480 + k * 70
            stroke(d, catmull([(cx0, yy), (cx0 + 14, yy + 34), (cx0 - 6, yy + 68)],
                              6), value=(90, 90, 94), alpha=140, width=1.8,
                   wob=1.0, seed=seed + 10 + int(cx0) + k, passes=1)
    # 전구 줄: 왼쪽 벽 상단에서 오른쪽으로 (y 470 선)
    stroke(d, catmull([(100, 470), (400, 500), (700, 490), (1000, 505)], 8),
           value=(100, 100, 104), alpha=130, width=1.6, wob=1.0, seed=seed + 14,
           passes=1)
    for (bx, by) in ((250, 498), (480, 502), (700, 494), (920, 503)):
        bulb = ellipse_poly(bx, by + 16, 9, 12, n=12)
        stroke(d, bulb + [bulb[0]], value=(80, 80, 84), alpha=170, width=1.8,
               wob=0.6, seed=seed + 15 + int(bx), passes=1)
        stroke(d, [(bx, by), (bx, by + 6)], value=(80, 80, 84), alpha=170,
               width=1.8, wob=0.5, seed=seed + 16 + int(bx), passes=1)
    # 바닥 러그: 큰 타원
    rug = ellipse_poly(800, 950, 420, 44, n=28)
    hatch(d, [rug], angle=-40, spacing=10, value=(140, 140, 144), alpha=55,
          seed=seed + 17, dash=(14, 30, 8), width=1.4)
    stroke(d, rug + [rug[0]], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.2, seed=seed + 18, passes=1)
    # ---- 춤추는 인물: 곧은 상체 + 펄럭이는 치마 + 들어 올린 다리 ----
    # 머리: 옆모습, 오른쪽을 본다 (머리 살짝 뒤로)
    dl.head_profile(head, 800, 420, 52, seed + 20, facing=1)
    # 머리 장식: 머리띠 + 묶은 머리
    band = [(760, 392), (840, 392), (840, 404), (760, 404)]
    solid(head, [band])
    stroke(head.d, band + [band[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=0.8, seed=seed + 21)
    bun = ellipse_poly(752, 392, 16, 16, n=14)
    solid(head, [bun])
    stroke(head.d, bun + [bun[0]], value=(50, 50, 54), alpha=205, width=2.2,
           wob=0.8, seed=seed + 22)
    dl.neck_collar(torso, 800, 468, seed + 23, collar=False)
    # 상체: 곧게 선 블라우스 + 허리띠
    _torso_block(torso, 745, 485, 855, 640, seed + 24, jacket=False)
    belt = [(740, 628), (860, 628), (860, 646), (740, 646)]
    solid(torso, [belt])
    stroke(torso.d, belt + [belt[0]], value=(52, 52, 56), alpha=200, width=2.2,
           wob=0.8, seed=seed + 25)
    # 치마: 허리에서 양쪽으로 펄럭이며 퍼지는 자락 + 주름
    skirt = [(745, 640), (855, 640), (960, 780), (900, 800), (820, 760),
             (780, 800), (700, 780), (640, 800), (600, 760), (700, 660)]
    solid(torso, [skirt])
    hatch(torso.d, [skirt], angle=-40, spacing=11, value=(130, 130, 134),
          alpha=60, seed=seed + 26, dash=(14, 30, 8), width=1.5)
    stroke(torso.d, catmull(skirt, 8), value=(44, 44, 48), alpha=220,
           width=3.0, wob=1.6, seed=seed + 27)
    for (fx0, fy0, fx1, fy1) in ((780, 650, 740, 770), (820, 650, 870, 770),
                                 (800, 650, 800, 790)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                                 (fx1, fy1)], 6), value=(100, 100, 104),
               alpha=120, width=1.6, wob=0.8, seed=seed + 28 + int(fx0), passes=1)
    # 다리: 한쪽은 딛고, 한쪽은 뒤로 들어 올림 (무릎 굽힘)
    dleg = legs.d
    stand_leg = [(770, 780), (806, 780), (802, 872), (774, 872)]
    solid(legs, [stand_leg])
    stroke(dleg, stand_leg + [stand_leg[0]], value=(44, 44, 48), alpha=215,
           width=2.6, wob=1.2, seed=seed + 29)
    shoe1 = [(762, 872), (812, 872), (822, 900), (758, 900)]
    solid(legs, [shoe1])
    stroke(dleg, shoe1 + [shoe1[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 30)
    # 들어 올린 다리: 허벅지 뒤로 + 정강이 아래로
    lift_thigh = [(830, 700), (900, 720), (890, 756), (824, 736)]
    solid(legs, [lift_thigh])
    stroke(dleg, lift_thigh + [lift_thigh[0]], value=(44, 44, 48), alpha=215,
           width=2.6, wob=1.2, seed=seed + 31)
    lift_shin = [(890, 720), (920, 730), (900, 800), (872, 792)]
    solid(legs, [lift_shin])
    stroke(dleg, lift_shin + [lift_shin[0]], value=(44, 44, 48), alpha=215,
           width=2.6, wob=1.2, seed=seed + 32)
    shoe2 = [(892, 792), (920, 800), (912, 826), (886, 818)]
    solid(legs, [shoe2])
    stroke(dleg, shoe2 + [shoe2[0]], value=(42, 42, 46), alpha=220, width=2.6,
           wob=1.0, seed=seed + 33)
    # 팔: 한쪽은 위로 곡선, 한쪽은 옆으로 곡선 (춤 궤적)
    _arm_to(arm, (850, 510), (920, 440), (960, 380), seed + 34)
    _arm_to(arm, (750, 510), (680, 470), (620, 430), seed + 35)
    # 춤 궤적: 팔 끝 주변의 호선 2개
    for (ax, ay, ar, a0, a1, sd) in ((960, 380, 70, -2.4, -0.6, 36),
                                     (620, 430, 60, -2.8, -1.2, 37)):
        pts = []
        for k in range(9):
            a = a0 + (a1 - a0) * k / 8
            pts.append((ax + ar * math.cos(a), ay + ar * math.sin(a)))
        stroke(arm.d, catmull(pts, 6), value=(110, 110, 114), alpha=130,
               width=1.8, wob=1.0, seed=seed + sd, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 67 sing ----
def _build_d_sing(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _room(bg, seed)
    # 무대 커튼: 양쪽 벽에 주름 커튼
    for cx0 in (140, 1780):
        for k in range(5):
            xx = cx0 + (k - 2) * 16
            stroke(d, catmull([(xx, 460), (xx + 10, 600), (xx - 8, 760),
                               (xx + 6, 900)], 8), value=(90, 90, 94), alpha=140,
                   width=1.8, wob=1.0, seed=seed + 10 + int(cx0) + k, passes=1)
    # 무대 조명: 오른쪽 위에 매달린 스포트라이트 2개 + 빛살
    for (lx, ly, sd) in ((1520, 500, 20), (1660, 470, 21)):
        lamp = ellipse_poly(lx, ly, 20, 16, n=16)
        solid(bg, [lamp])
        stroke(d, lamp + [lamp[0]], value=(50, 50, 54), alpha=205, width=2.4,
               wob=0.8, seed=seed + sd)
        for k in range(3):
            a = math.pi / 2 + (k - 1) * 0.35
            stroke(d, [(lx, ly + 14),
                       (lx + 60 * math.cos(a), ly + 14 + 60 * math.sin(a))],
                   value=(110, 110, 114), alpha=120, width=1.6, wob=0.6,
                   seed=seed + sd + 2 + k, passes=1)
    # 바닥: 무대 원형 마크
    stage = ellipse_poly(1250, 940, 300, 40, n=28)
    hatch(d, [stage], angle=-40, spacing=10, value=(140, 140, 144), alpha=55,
          seed=seed + 21, dash=(14, 30, 8), width=1.4)
    stroke(d, stage + [stage[0]], value=(90, 90, 94), alpha=150, width=2.0,
           wob=1.2, seed=seed + 22, passes=1)
    # ---- 마이크 스탠드 (prop): 기둥 + 마이크 + 케이블 ----
    pd = prop.d
    stroke(pd, [(1050, 560), (1050, 900)], value=(46, 46, 50), alpha=215,
           width=3.0, wob=1.0, seed=seed + 30, passes=1)
    stroke(pd, [(1050, 560), (1100, 520)], value=(50, 50, 54), alpha=210,
           width=2.6, wob=0.8, seed=seed + 31, passes=1)
    for (bx, by) in ((980, 922), (1050, 926), (1120, 922)):
        stroke(pd, [(1050, 900), (bx, by)], value=(60, 60, 64), alpha=180,
               width=2.2, wob=0.8, seed=seed + 32 + int(bx), passes=1)
    mic = ellipse_poly(1112, 505, 26, 34, n=20)
    solid(prop, [mic])
    hatch(pd, [mic], angle=55, spacing=6, value=(110, 110, 114), alpha=110,
          seed=seed + 33, dash=(10, 22, 6), width=1.5)
    stroke(pd, mic + [mic[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.0, seed=seed + 34)
    stroke(pd, [(1112, 538), (1112, 560)], value=(60, 60, 64), alpha=190,
           width=2.2, wob=0.6, seed=seed + 35, passes=1)
    # 케이블: 스탠드 아래에서 바닥으로 구불
    stroke(pd, catmull([(1050, 900), (1000, 930), (1080, 950), (1150, 940)],
                       8), value=(90, 90, 94), alpha=150, width=1.8, wob=1.0,
           seed=seed + 36, passes=1)
    # 음표: 마이크 위쪽에 떠다니는 음표 3개
    for (nx, ny, sd) in ((1140, 470, 37), (1180, 440, 38), (1120, 430, 39)):
        dot = ellipse_poly(nx, ny, 9, 7, n=12)
        stroke(pd, dot + [dot[0]], value=(70, 70, 74), alpha=180, width=1.8,
               wob=0.5, seed=seed + sd, passes=1)
        stroke(pd, [(nx + 8, ny), (nx + 8, ny - 34)], value=(70, 70, 74),
               alpha=180, width=2.0, wob=0.6, seed=seed + sd + 1, passes=1)
        flag = [(nx + 8, ny - 34), (nx + 26, ny - 26), (nx + 8, ny - 18)]
        stroke(pd, flag, value=(70, 70, 74), alpha=180, width=1.8, wob=0.6,
               seed=seed + sd + 2, passes=1)
    # ---- 선 인물: 옆모습, 왼쪽(마이크)을 본다. 입 벌림 ----
    dl.head_profile(head, 1250, 420, 52, seed + 40, facing=-1)
    # 벌린 입: 기존 입선 위에 타원 추가
    mouth = ellipse_poly(1208, 448, 10, 7, n=12)
    stroke(head.d, mouth + [mouth[0]], value=(60, 60, 64), alpha=200,
           width=2.0, wob=0.6, seed=seed + 41, passes=1)
    dl.neck_collar(torso, 1250, 468, seed + 42)
    _torso_block(torso, 1190, 485, 1310, 700, seed + 43)
    # 드레스/정장: 허리에서 아래로 퍼지는 긴 자락
    dress = [(1190, 690), (1310, 690), (1340, 880), (1160, 880)]
    solid(torso, [dress])
    hatch(torso.d, [dress], angle=-40, spacing=12, value=(132, 132, 136),
          alpha=55, seed=seed + 44, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, catmull(dress, 8), value=(40, 40, 44), alpha=222,
           width=3.0, wob=1.6, seed=seed + 45)
    for (fx0, fy0, fx1, fy1) in ((1220, 710, 1200, 870), (1280, 710, 1300, 870)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                                 (fx1, fy1)], 6), value=(100, 100, 104),
               alpha=120, width=1.6, wob=0.8, seed=seed + 46 + int(fx0), passes=1)
    _stand_legs(legs, 1250, 880, 900, seed + 47, wide=40)
    # 오른팔: 마이크 쪽으로 뻗어 스탠드를 잡음
    _arm_to(arm, (1200, 510), (1140, 540), (1090, 560), seed + 48)
    # 왼팔: 가슴에 손을 얹음
    _arm_to(arm, (1300, 510), (1290, 600), (1260, 640), seed + 49)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ---------------------------------------------------------------- 68 craft ----
def _build_d_craft(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    _room(bg, seed)
    # 벽 선반: 완성 도자기 3개 (오른쪽 벽, 말풍선 아래 y 500~)
    pd = prop.d
    for sy in (560, 700):
        shelf = [(1500, sy), (1860, sy), (1860, sy + 18), (1500, sy + 18)]
        solid(prop, [shelf])
        stroke(pd, shelf + [shelf[0]], value=(46, 46, 50), alpha=210,
               width=2.4, wob=1.0, seed=seed + 10 + int(sy))
    # 선반 위 도자기: 항아리·병·접시 (blob은 꽃처럼 되니 다각형으로)
    jar = [(1536, 500), (1584, 500), (1590, 540), (1578, 560), (1542, 560),
           (1530, 540)]
    solid(prop, [jar])
    stroke(pd, catmull(jar, 8), value=(50, 50, 54), alpha=210, width=2.4,
           wob=1.0, seed=seed + 13)
    stroke(pd, [(1552, 502), (1568, 502)], value=(60, 60, 64), alpha=180,
           width=2.0, wob=0.6, seed=seed + 14, passes=1)
    vase = [(1700, 500), (1720, 500), (1730, 560), (1690, 560)]
    solid(prop, [vase])
    stroke(pd, vase + [vase[0]], value=(50, 50, 54), alpha=210, width=2.4,
           wob=1.0, seed=seed + 15)
    plate = ellipse_poly(1800, 540, 34, 12, n=18)
    solid(prop, [plate])
    stroke(pd, plate + [plate[0]], value=(50, 50, 54), alpha=210, width=2.4,
           wob=1.0, seed=seed + 16)
    for (px, py, sd) in ((1560, 672, 17), (1680, 668, 18), (1800, 672, 19)):
        pot = [(px - 26, py - 22), (px + 26, py - 22), (px + 30, py + 12),
               (px + 18, py + 24), (px - 18, py + 24), (px - 30, py + 12)]
        solid(prop, [pot])
        stroke(pd, catmull(pot, 8), value=(50, 50, 54), alpha=210, width=2.2,
               wob=1.0, seed=seed + sd + 1)
    # 물통 + 헝겊: 작업대 왼쪽 바닥
    bucket = [(420, 820), (500, 820), (490, 900), (430, 900)]
    solid(prop, [bucket])
    stroke(pd, bucket + [bucket[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 20)
    stroke(pd, [(430, 850), (492, 850)], value=(90, 90, 94), alpha=140,
           width=1.6, wob=0.6, seed=seed + 21, passes=1)
    # ---- 물레 작업대 (prop): 탁자 + 회전판 + 빚는 도자기 ----
    table = [(560, 740), (1150, 740), (1150, 780), (560, 780)]
    solid(prop, [table])
    hatch(pd, [table], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=seed + 22, dash=(18, 40, 12), width=1.3)
    stroke(pd, table + [table[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=seed + 23)
    for lx in (600, 1110):
        stroke(pd, [(lx, 780), (lx, 900)], value=(48, 48, 52), alpha=210,
               width=2.6, wob=1.0, seed=seed + 24 + int(lx), passes=1)
    # 물레 원판 + 페달
    wheel = ellipse_poly(860, 742, 110, 16, n=28)
    solid(prop, [wheel])
    stroke(pd, wheel + [wheel[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.0, seed=seed + 25)
    stroke(pd, [(860, 742), (860, 800)], value=(60, 60, 64), alpha=180,
           width=2.2, wob=0.8, seed=seed + 26, passes=1)
    # 빚는 도자기: 원판 위 항아리 + 회전선
    pot = [(820, 742), (820, 660), (836, 640), (884, 640), (900, 660),
           (900, 742)]
    solid(prop, [pot])
    hatch(pd, [pot], angle=80, spacing=7, value=(120, 120, 124), alpha=80,
          seed=seed + 27, dash=(10, 22, 6), width=1.4)
    stroke(pd, catmull(pot, 8), value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.2, seed=seed + 28)
    for py in (676, 700, 724):
        stroke(pd, [(826, py), (894, py)], value=(100, 100, 104), alpha=130,
               width=1.5, wob=0.6, seed=seed + 29 + int(py), passes=1, step=4)
    # 흙 묻은 손자국: 작업대 위 짧은 획
    for (sx, sy, sd) in ((640, 760, 30), (1060, 762, 31)):
        stroke(pd, [(sx, sy), (sx + 40, sy + 4)], value=(110, 110, 114),
               alpha=120, width=1.6, wob=0.8, seed=seed + sd, passes=1)
    # 의자 (인물 뒤)
    chair = [(500, 780), (740, 780), (740, 812), (500, 812)]
    solid(prop, [chair])
    stroke(pd, chair + [chair[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.2, seed=seed + 32)
    back = [(500, 620), (500, 780), (532, 780), (532, 620)]
    solid(prop, [back])
    stroke(pd, back + [back[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 33)
    for lx in (530, 710):
        stroke(pd, [(lx, 812), (lx, 900)], value=(48, 48, 52), alpha=210,
               width=2.6, wob=1.0, seed=seed + 34 + int(lx), passes=1)
    # ---- 앉은 인물: 옆모습, 오른쪽(물레)을 본다. 앞치마 ----
    dl.head_profile(head, 700, 460, 52, seed + 40, facing=1)
    dl.neck_collar(torso, 700, 508, seed + 41)
    _torso_block(torso, 640, 525, 760, 780, seed + 42)
    ap = [(652, 540), (748, 540), (758, 780), (642, 780)]
    solid(torso, [ap])
    hatch(torso.d, [ap], angle=-40, spacing=12, value=(132, 132, 136),
          alpha=50, seed=seed + 43, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, ap + [ap[0]], value=(48, 48, 52), alpha=205, width=2.4,
           wob=1.2, seed=seed + 44)
    stroke(torso.d, [(660, 700), (740, 700)], value=(80, 80, 84), alpha=160,
           width=1.8, wob=0.8, seed=seed + 45, passes=1)
    # 머리수건: 머리 위로 묶은 천
    band = [(656, 428), (744, 428), (744, 442), (656, 442)]
    solid(head, [band])
    stroke(head.d, band + [band[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=0.8, seed=seed + 46)
    knot = [(656, 428), (628, 414), (624, 436), (656, 442)]
    solid(head, [knot])
    stroke(head.d, knot + [knot[0]], value=(60, 60, 64), alpha=190, width=2.0,
           wob=0.8, seed=seed + 47)
    _seated_legs(legs, 700, 760, 830, 780, 830, 900, seed + 48)
    _seated_legs(legs, 740, 770, 870, 790, 870, 900, seed + 49)
    # 양팔: 도자기 양쪽을 빚듯 감싸는 손
    _arm_to(arm, (752, 550), (830, 620), (830, 660), seed + 50)
    _arm_to(arm, (752, 580), (850, 640), (890, 660), seed + 51)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ------------------------------------------------------------------ 69 code ----
def _build_d_code(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 밤 실내: 어두운 하늘 해칭 + 별이 보이는 창문 (왼쪽)
    dl.sky_night(bg, seed, bottom=660)
    dl.stars(bg, seed + 1, n=30, y_max=600)
    win = [(120, 480), (420, 480), (420, 720), (120, 720)]
    solid(bg, [win])
    stroke(d, win + [win[0]], value=(50, 50, 54), alpha=215, width=3.0,
           wob=1.2, seed=seed + 10)
    stroke(d, [(270, 480), (270, 720)], value=(70, 70, 74), alpha=190,
           width=2.2, wob=0.8, seed=seed + 11, passes=1)
    stroke(d, [(120, 600), (420, 600)], value=(70, 70, 74), alpha=190,
           width=2.2, wob=0.8, seed=seed + 12, passes=1)
    dl.moon(bg, 180, 540, 24, seed + 13)
    # 벽선 + 바닥
    stroke(d, [(60, 640), (1860, 640)], value=(150, 150, 154), alpha=60,
           width=1.4, wob=1.2, seed=seed + 14, passes=1)
    dl.ground_hatch(bg, 900, seed + 15)
    # ---- 책상 + 모니터 + 키보드 (prop) ----
    pd = prop.d
    desk = [(880, 700), (1620, 700), (1620, 740), (880, 740)]
    solid(prop, [desk])
    hatch(pd, [desk], angle=4, spacing=7, value=(126, 126, 130), alpha=70,
          seed=seed + 20, dash=(18, 40, 12), width=1.3)
    stroke(pd, desk + [desk[0]], value=(44, 44, 48), alpha=225, width=3.0,
           wob=1.2, seed=seed + 21)
    for lx in (920, 1580):
        stroke(pd, [(lx, 740), (lx, 900)], value=(48, 48, 52), alpha=210,
               width=2.6, wob=1.0, seed=seed + 22 + int(lx), passes=1)
    # 모니터: 화면 + 빛 + 코드 줄 (인물 왼쪽에 두어 얼굴이 화면을 가리지 않게)
    mon = [(950, 470), (1250, 470), (1250, 680), (950, 680)]
    solid(prop, [mon])
    stroke(pd, mon + [mon[0]], value=(42, 42, 46), alpha=225, width=3.2,
           wob=1.2, seed=seed + 23)
    # 화면 속 코드 줄: 들여쓰기 있는 짧은 선들
    for k, (cx0, ln) in enumerate(((980, 170), (1000, 200), (1020, 130),
                                   (980, 190), (1000, 150), (980, 220))):
        cy = 500 + k * 28
        stroke(pd, [(cx0, cy), (cx0 + ln, cy)], value=(100, 100, 104),
               alpha=150, width=2.2, wob=0.5, seed=seed + 24 + k, passes=1,
               step=4)
    # 모니터 빛: 화면에서 책상·인물 쪽으로 옅은 해칭
    hatch(pd, [[(950, 680), (1250, 680), (1320, 760), (880, 760)]],
          angle=0, spacing=7, value=(120, 120, 124), alpha=45, seed=seed + 30,
          dash=(14, 30, 8), width=1.4)
    stroke(pd, [(1100, 680), (1100, 700)], value=(46, 46, 50), alpha=215,
           width=3.0, wob=0.8, seed=seed + 31, passes=1)
    stroke(pd, [(1040, 700), (1180, 700)], value=(46, 46, 50), alpha=215,
           width=3.0, wob=0.8, seed=seed + 32, passes=1)
    # 키보드: 판 + 키 줄 3개
    kb = [(950, 700), (1230, 700), (1230, 736), (950, 736)]
    solid(prop, [kb])
    stroke(pd, kb + [kb[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 33)
    for ky in (710, 720, 730):
        for k in range(10):
            kx = 962 + k * 26
            stroke(pd, [(kx, ky), (kx + 18, ky)], value=(90, 90, 94),
                   alpha=150, width=1.8, wob=0.5, seed=seed + 34 + k + int(ky),
                   passes=1)
    # 마우스 + 머그컵
    mouse = ellipse_poly(1300, 716, 22, 14, n=16)
    solid(prop, [mouse])
    stroke(pd, mouse + [mouse[0]], value=(50, 50, 54), alpha=210, width=2.2,
           wob=0.8, seed=seed + 35)
    mug = [(1440, 660), (1480, 660), (1480, 700), (1440, 700)]
    solid(prop, [mug])
    stroke(pd, mug + [mug[0]], value=(50, 50, 54), alpha=210, width=2.2,
           wob=0.8, seed=seed + 36)
    stroke(pd, [(1480, 670), (1500, 670), (1500, 692), (1480, 692)],
           value=(60, 60, 64), alpha=180, width=2.0, wob=0.6, seed=seed + 37,
           passes=1)
    # 김: 머그 위 곡선
    stroke(pd, catmull([(1455, 650), (1450, 636), (1462, 624)], 5),
           value=(100, 100, 104), alpha=140, width=1.6, wob=0.8, seed=seed + 38,
           passes=1)
    # 의자 (인물 바로 뒤: 좌판이 인물 엉덩이 아래에 오게)
    chair = [(1150, 780), (1420, 780), (1420, 812), (1150, 812)]
    solid(prop, [chair])
    stroke(pd, chair + [chair[0]], value=(44, 44, 48), alpha=220, width=2.8,
           wob=1.2, seed=seed + 39)
    back = [(1388, 600), (1388, 780), (1420, 780), (1420, 600)]
    solid(prop, [back])
    stroke(pd, back + [back[0]], value=(46, 46, 50), alpha=210, width=2.4,
           wob=1.0, seed=seed + 40)
    for lx in (1180, 1390):
        stroke(pd, [(lx, 812), (lx, 900)], value=(48, 48, 52), alpha=210,
               width=2.6, wob=1.0, seed=seed + 41 + int(lx), passes=1)
    # ---- 앉은 인물: 옆모습, 왼쪽(모니터)을 본다. 헤드폰 ----
    dl.head_profile(head, 1250, 460, 52, seed + 50, facing=-1)
    # 헤드폰: 머리 위 밴드 + 귀 덮개
    band = catmull([(1210, 440), (1220, 396), (1280, 396), (1290, 440)], 8)
    stroke(head.d, band, value=(44, 44, 48), alpha=220, width=3.2, wob=1.0,
           seed=seed + 51)
    cup = ellipse_poly(1278, 462, 14, 18, n=14)
    solid(head, [cup])
    stroke(head.d, cup + [cup[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=0.8, seed=seed + 52)
    dl.neck_collar(torso, 1250, 508, seed + 53)
    _torso_block(torso, 1190, 525, 1310, 780, seed + 54)
    # 후드티: 후드 주머니
    pocket = [(1210, 680), (1290, 680), (1290, 740), (1210, 740)]
    solid(torso, [pocket])
    stroke(torso.d, pocket + [pocket[0]], value=(70, 70, 74), alpha=180,
           width=2.0, wob=0.8, seed=seed + 55)
    _seated_legs(legs, 1250, 760, 1120, 780, 1120, 900, seed + 56)
    _seated_legs(legs, 1290, 770, 1160, 790, 1160, 900, seed + 57)
    # 양팔: 키보드 위로 (손이 키보드에 닿음)
    _arm_to(arm, (1200, 550), (1120, 640), (1080, 700), seed + 58)
    _arm_to(arm, (1200, 580), (1140, 650), (1160, 700), seed + 59)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


# ----------------------------------------------------------- 70 garden_work ----
def _build_d_garden_work(bubble_c, rx, ry, trails, seed):
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 야외: 낮 하늘 + 해 + 울타리 + 밭 이랑
    dl.sky_day(bg, seed, bottom=660)
    dl.sun(bg, 250, 150, 42, seed + 1)
    dl.cloud_puff(bg, 700, 150, 130, 32, seed + 2)
    dl.cloud_puff(bg, 1500, 120, 120, 30, seed + 3)
    # 울타리: 세로 말뚝 + 가로 판 (y 620~720)
    pd = prop.d
    for px in range(80, 1900, 120):
        stroke(pd, [(px, 620), (px, 760)], value=(60, 60, 64), alpha=190,
               width=3.0, wob=1.2, seed=seed + 10 + int(px), passes=1)
    for ry_ in (650, 710):
        stroke(pd, [(60, ry_), (1860, ry_)], value=(70, 70, 74), alpha=180,
               width=2.4, wob=1.0, seed=seed + 11 + int(ry_), passes=1)
    _floor_out(bg, seed + 12, y0=900)
    # 밭 이랑: 바닥에 곡선 줄 4개 + 모종
    for iy in (920, 950, 980, 1010):
        stroke(d, catmull([(60, iy), (600, iy - 6), (1200, iy + 4), (1860, iy)],
                          10), value=(110, 110, 114), alpha=120, width=1.8,
               wob=1.2, seed=seed + 13 + int(iy), passes=1)
    for (mx, my) in ((500, 920), (900, 950), (1400, 920), (1700, 950)):
        dl.grass_tuft(bg, mx, my, 1.2, seed + 14 + int(mx))
    # 파낸 흙무더기 (오른쪽, 삽질 지점)
    mound = blob(1080, 880, 150, 44, bumps=7, seed=seed + 15, amp=0.18)
    solid(prop, [mound])
    hatch(pd, [mound], angle=70, spacing=9, value=(120, 120, 124), alpha=80,
          seed=seed + 16, dash=(12, 26, 6), width=1.4)
    stroke(pd, mound + [mound[0]], value=(50, 50, 54), alpha=210, width=2.6,
           wob=1.2, seed=seed + 17)
    for (cx0, cy0, cx1, cy1) in ((1000, 870, 1040, 890), (1100, 860, 1140, 885),
                                 (1040, 890, 1080, 905)):
        stroke(pd, [(cx0, cy0), (cx1, cy1)], value=(80, 80, 84), alpha=150,
               width=1.8, wob=0.8, seed=seed + 18 + int(cx0), passes=1)
    # 물뿌리개 (왼쪽 바닥)
    can = [(300, 830), (390, 830), (390, 900), (300, 900)]
    solid(prop, [can])
    stroke(pd, can + [can[0]], value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 19)
    stroke(pd, [(390, 850), (450, 830)], value=(60, 60, 64), alpha=180,
           width=2.2, wob=0.8, seed=seed + 20, passes=1)
    stroke(pd, [(300, 850), (270, 830)], value=(60, 60, 64), alpha=180,
           width=2.2, wob=0.8, seed=seed + 21, passes=1)
    # ---- 선 인물: 옆모습, 오른쪽(삽질 지점)을 본다. 곧은 등, 다리 벌림 ----
    dl.head_profile(head, 700, 430, 52, seed + 30, facing=1)
    # 밀짚모자: 챙 + 돔
    brim = [(640, 400), (760, 400), (760, 412), (640, 412)]
    solid(head, [brim])
    stroke(head.d, brim + [brim[0]], value=(50, 50, 54), alpha=210, width=2.4,
           wob=1.0, seed=seed + 31)
    dome = [(664, 400), (664, 372), (700, 356), (736, 372), (736, 400)]
    solid(head, [dome])
    hatch(head.d, [dome], angle=80, spacing=6, value=(90, 90, 94), alpha=110,
          seed=seed + 32, dash=(10, 20, 6), width=1.4)
    stroke(head.d, catmull(dome, 8), value=(48, 48, 52), alpha=210, width=2.4,
           wob=1.0, seed=seed + 33)
    dl.neck_collar(torso, 700, 478, seed + 34)
    _torso_block(torso, 640, 495, 760, 700, seed + 35)
    # 작업복 앞치마 + 주머니
    ap = [(652, 520), (748, 520), (758, 700), (642, 700)]
    solid(torso, [ap])
    hatch(torso.d, [ap], angle=-40, spacing=12, value=(132, 132, 136),
          alpha=50, seed=seed + 36, dash=(16, 34, 8), width=1.5)
    stroke(torso.d, ap + [ap[0]], value=(48, 48, 52), alpha=205, width=2.4,
           wob=1.2, seed=seed + 37)
    # 다리: 넓게 벌린 자세
    _stand_legs(legs, 700, 700, 900, seed + 38, wide=75)
    # 삽 (handprop): 긴 자루 + 날, 손에서 흙무더기까지 대각선
    hd = handprop.d
    stroke(hd, [(820, 560), (1010, 850)], value=(52, 52, 56), alpha=215,
           width=3.4, wob=1.0, seed=seed + 40, passes=1)
    stroke(hd, [(820, 560), (800, 540)], value=(60, 60, 64), alpha=190,
           width=2.6, wob=0.6, seed=seed + 41, passes=1)
    blade = [(1010, 850), (1040, 830), (1050, 880), (1020, 900)]
    solid(handprop, [blade])
    hatch(hd, [blade], angle=55, spacing=6, value=(110, 110, 114), alpha=110,
          seed=seed + 42, dash=(10, 22, 6), width=1.4)
    stroke(hd, blade + [blade[0]], value=(44, 44, 48), alpha=220, width=2.6,
           wob=1.0, seed=seed + 43)
    # 양팔: 삽자루를 쥠 (위 손·아래 손)
    _arm_to(arm, (750, 520), (800, 540), (830, 565), seed + 44)
    _arm_to(arm, (750, 550), (860, 620), (920, 700), seed + 45)
    # 땀방울: 머리 옆 작은 물방울 2개
    for (dx, dy, sd) in ((770, 440, 46), (790, 470, 47)):
        drop = ellipse_poly(dx, dy, 7, 10, n=12)
        stroke(arm.d, drop + [drop[0]], value=(80, 80, 84), alpha=170,
               width=1.8, wob=0.5, seed=seed + sd, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS = {
    "d_piano": _build_d_piano,
    "d_violin": _build_d_violin,
    "d_paint": _build_d_paint,
    "d_write": _build_d_write,
    "d_photo": _build_d_photo,
    "d_dance": _build_d_dance,
    "d_sing": _build_d_sing,
    "d_craft": _build_d_craft,
    "d_code": _build_d_code,
    "d_garden_work": _build_d_garden_work,
}

BUBBLE = {
    "piano": {"bubble": (1450.0, 250.0), "rx": 380.0, "ry": 180.0, "head": (760, 480)},
    "violin": {"bubble": (480.0, 250.0), "rx": 380.0, "ry": 180.0, "head": (1250, 430)},
    "paint": {"bubble": (450.0, 240.0), "rx": 380.0, "ry": 170.0, "head": (1300, 440)},
    "write": {"bubble": (1450.0, 260.0), "rx": 400.0, "ry": 190.0, "head": (700, 470)},
    "photo": {"bubble": (480.0, 250.0), "rx": 380.0, "ry": 180.0, "head": (1250, 430)},
    "dance": {"bubble": (1480.0, 260.0), "rx": 400.0, "ry": 190.0, "head": (800, 420)},
    "sing": {"bubble": (480.0, 260.0), "rx": 380.0, "ry": 180.0, "head": (1250, 420)},
    "craft": {"bubble": (1450.0, 260.0), "rx": 400.0, "ry": 180.0, "head": (700, 460)},
    "code": {"bubble": (480.0, 250.0), "rx": 400.0, "ry": 190.0, "head": (1250, 460)},
    "garden_work": {"bubble": (1480.0, 260.0), "rx": 400.0, "ry": 190.0, "head": (700, 430)},
}
