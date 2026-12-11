#!/usr/bin/env python3
"""1~10번 세밀화 빌더 (목탄화 스타일, 템플릿 재사용 없음).

등대 데모 스타일: 원본 미니멀 선 스타일을 버리고 목탄 해칭·실루엣·
질감으로 각 씬을 처음부터 다시 그린다. 인물은 표준 좌표가 아니라
씬마다 절대좌표로 그린다. _custom_finish에는 dx=dy=0을 넘긴다.
1~3번은 scene_*.py가 ORDER_SIT을 쓰므로 SIT 레이어(bg/prop/legs/torso/
head/arm/handprop/prop_front)만 쓴다: 벤치·스탠드·스툴은 prop, 기타는
arm, 기타 팔은 handprop, reading 책은 handprop에 그린다.
"""
import math
import random

import pose_lib as pl
import detail_lib as dl
from engine import catmull, stroke, hatch, fill_ink, ellipse_poly, blob, solid


def _outl(ly, poly, seed, value=(40, 40, 44), alpha=222, width=3.0, wob=1.2):
    """닫힌 다각형 윤곽선."""
    stroke(ly.d, poly + [poly[0]], value=value, alpha=alpha, width=width,
           wob=wob, seed=seed)


def _fill(ly, poly, seed, hatch_angle=None, hatch_alpha=55):
    """실루엣 채움 + (선택) 한 방향 옅은 해칭 + 윤곽선."""
    solid(ly, [poly])
    if hatch_angle is not None:
        hatch(ly.d, [poly], angle=hatch_angle, spacing=12,
              value=(132, 132, 136), alpha=hatch_alpha, seed=seed + 1,
              dash=(16, 34, 8), width=1.5)
    _outl(ly, poly, seed + 2)


def _book_open(ly, cx, cy, w, h, seed):
    """펼친 책: 척추를 공유하는 두 페이지 + 글자 줄."""
    spine = [(cx, cy - h // 2), (cx, cy + h // 2)]
    lp = [(cx, cy - h // 2), (cx - w // 2, cy - h // 2 + 14), (cx - w // 2, cy + h // 2),
          (cx, cy + h // 2)]
    rp = [(cx, cy - h // 2), (cx + w // 2, cy - h // 2 + 14), (cx + w // 2, cy + h // 2),
          (cx, cy + h // 2)]
    solid(ly, [lp, rp])
    _outl(ly, lp, seed, width=2.4)
    _outl(ly, rp, seed + 1, width=2.4)
    stroke(ly.d, spine, value=(50, 50, 55), alpha=200, width=2.0, wob=0.5,
           seed=seed + 2, passes=1)
    for k in range(4):
        yy = cy - h // 2 + 26 + k * 18
        stroke(ly.d, [(cx - w // 2 + 16, yy), (cx - 14, yy - 3)],
               value=(100, 100, 105), alpha=150, width=1.4, wob=0.4,
               seed=seed + 10 + k, passes=1, step=4)
        stroke(ly.d, [(cx + 14, yy - 3), (cx + w // 2 - 16, yy)],
               value=(100, 100, 105), alpha=150, width=1.4, wob=0.4,
               seed=seed + 20 + k, passes=1, step=4)


def _tree(ly, x, y_base, h, seed):
    """가는 줄기 + 수관 3개 나무. tree_big은 줄기가 판자처럼 넓어 보인다."""
    d = ly.d
    trunk = [(x - 16, y_base), (x - 10, y_base - h * 0.45), (x + 10, y_base - h * 0.45),
             (x + 16, y_base)]
    solid(ly, [trunk])
    stroke(d, trunk + [trunk[0]], value=(46, 46, 50), alpha=215, width=2.6,
           wob=1.4, seed=seed)
    hatch(d, [trunk], angle=80, spacing=8, value=(110, 110, 114), alpha=80,
          seed=seed + 1, dash=(10, 24, 6), width=1.4)
    top = y_base - h * 0.45
    for (ccx, ccy, crx, cry, sd) in ((x, top - h * 0.28, h * 0.30, h * 0.22, seed + 10),
                                     (x - h * 0.22, top - h * 0.12, h * 0.24, h * 0.17, seed + 11),
                                     (x + h * 0.22, top - h * 0.12, h * 0.24, h * 0.17, seed + 12)):
        q = blob(ccx, ccy, crx, cry, bumps=7, seed=sd, amp=0.12)
        solid(ly, [q])
        hatch(d, [q], angle=-40, spacing=11, value=(120, 120, 124), alpha=60,
              seed=sd + 1, dash=(14, 30, 8), width=1.4)
        stroke(d, q + [q[0]], value=(60, 60, 64), alpha=195, width=2.4,
               wob=1.4, seed=sd + 2)


def _build_d_bench(bubble_c, rx, ry, trails, seed):
    # 1번: 공원 벤치에 앉아 왼쪽을 보는 사람(옆모습). 머리 (1230,430).
    # 말풍선은 왼쪽 상단, 오른쪽에 큰 나무, 바닥에 낙엽·잔디.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=620)
    dl.sun(bg, 1650, 130, 46, seed + 5)
    dl.cloud_puff(bg, 300, 150, 130, 42, seed + 8)
    dl.cloud_puff(bg, 620, 110, 100, 34, seed + 9)
    for (gx, gy, s) in ((700, 180, 13), (820, 140, 11)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 큰 나무 (오른쪽, 말풍선 밖): 줄기 + 수관 3개
    _tree(bg, 1780, 900, 460, seed + 20)
    # 바닥: 지평선 + 해칭 + 잔디 + 낙엽
    stroke(d, [(60, 700), (600, 692), (1150, 704), (1830, 694)],
           value=(150, 150, 154), alpha=55, width=1.4, wob=1.4, seed=seed + 30,
           passes=1, skip=0.16)
    dl.ground_hatch(bg, 760, seed + 31)
    for (gx, gy) in ((300, 920), (520, 950), (900, 940), (1500, 930), (1700, 960)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 40 + gx)
    for (lx, ly_, sd) in ((420, 950, 50), (980, 980, 51), (1420, 960, 52), (700, 1000, 53)):
        leaf = ellipse_poly(lx, ly_, 16, 9, n=16, rot=-0.4)
        stroke(d, leaf + [leaf[0]], value=(86, 86, 90), alpha=150, width=1.4,
               wob=0.9, seed=seed + sd, passes=1, step=5)
    # 벤치 (prop 레이어 — ORDER_SIT에 "bench"는 없다): 좌판 + 등받이 슬랫 + 다리.
    # 인물은 좌판 위 오른쪽.
    bd = prop.d
    seat = [(980, 700), (1560, 700), (1560, 730), (980, 730)]
    _fill(prop, seat, seed + 61, hatch_angle=4)
    # 등받이: 인물 등 뒤(오른쪽) 기둥 2개 + 가로 슬랫 2개 (등에 바짝 붙인다)
    for yy in (545, 620):
        slat = [(1360, yy), (1520, yy), (1520, yy + 20), (1360, yy + 20)]
        _fill(prop, slat, seed + 62 + yy, hatch_angle=86)
    stroke(bd, [(1520, 545), (1520, 700)], value=(44, 44, 48), alpha=215,
           width=2.6, wob=1.4, seed=seed + 70)
    stroke(bd, [(1360, 545), (1360, 700)], value=(70, 70, 74), alpha=170,
           width=2.0, wob=1.4, seed=seed + 71)
    for (lx0, lx1) in ((1020, 1050), (1480, 1510)):
        stroke(bd, [(lx0, 730), (lx0 - 6, 902)], value=(48, 48, 52), alpha=208,
               width=2.4, wob=1.4, seed=seed + 72 + lx0)
        stroke(bd, [(lx1, 730), (lx1 + 6, 902)], value=(70, 70, 74), alpha=165,
               width=1.9, wob=1.4, seed=seed + 73 + lx0)
    sh = ellipse_poly(1270, 908, 330, 16, n=26)
    fill_ink(bd, [sh], angle=3, value=(110, 110, 114), alpha=60, seed=seed + 80,
             spacing=3.2, width=2.0)
    # 인물: 옆모습(왼쪽 보기). 곧은 상체, 허벅지는 앞으로, 정강이는 아래로.
    dl.head_profile(head, 1230, 430, 56, seed + 90, facing=-1)
    # 목덜미~어깨: 머리 아래 목은 head_profile이 그림. 상체(재킷, 곧고 좁게)
    torso_poly = [(1190, 500), (1300, 494), (1330, 570), (1340, 700), (1210, 700),
                  (1180, 600)]
    _fill(torso, torso_poly, seed + 100, hatch_angle=-40)
    # 재킷 단추 + 주름 + 옷깃
    for (bx, by) in ((1268, 560), (1272, 620)):
        dot = ellipse_poly(bx, by, 5, 5, n=10)
        stroke(torso.d, dot + [dot[0]], value=(60, 60, 64), alpha=190, width=1.8,
               wob=0.5, seed=seed + 101 + by, passes=1)
    stroke(torso.d, catmull([(1210, 520), (1224, 600), (1230, 680)], 6),
           value=(100, 100, 104), alpha=120, width=1.6, wob=0.8,
           seed=seed + 105, passes=1)
    stroke(torso.d, catmull([(1310, 520), (1322, 590), (1326, 660)], 6),
           value=(100, 100, 104), alpha=120, width=1.6, wob=0.8,
           seed=seed + 106, passes=1)
    # 다리: 허벅지(엉덩이→무릎 왼쪽, 수평 띠) + 정강이(무릎→발목) + 구두
    thigh = [(1340, 688), (1105, 700), (1085, 748), (1210, 748)]
    _fill(legs, thigh, seed + 110, hatch_angle=80)
    shin = [(1085, 700), (1125, 700), (1115, 862), (1075, 862)]
    _fill(legs, shin, seed + 111, hatch_angle=80)
    shoe = [(1040, 862), (1115, 862), (1125, 892), (1030, 892)]
    _fill(legs, shoe, seed + 112)
    stroke(legs.d, [(1030, 888), (1130, 888)], value=(80, 80, 84), alpha=160,
           width=1.8, wob=0.6, seed=seed + 113, passes=1)
    # 먼 다리(옅게, 뒤쪽)
    far = [(1220, 700), (1160, 706), (1140, 860), (1170, 860)]
    stroke(legs.d, far + [far[0]], value=(124, 124, 128), alpha=145, width=2.2,
           wob=1.6, seed=seed + 114, passes=1)
    # 팔: 어깨에서 무릎 위로 늘어져 손이 무릎을 감싼다
    dl.arm_tube(arm, [(1196, 520), (1150, 600), (1120, 668)],
                [(1224, 528), (1180, 606), (1152, 672)], seed + 120)
    hand_poly = [(1110, 660), (1088, 648), (1068, 656), (1064, 676), (1084, 688),
                 (1112, 682)]
    solid(arm, [hand_poly])
    _outl(arm, hand_poly, seed + 121, width=2.5)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_d_reading(bubble_c, rx, ry, trails, seed):
    # 2번: 풀밭에 무릎 세우고 책 읽는 사람(옆모습, 왼쪽 아래 보기). 머리 (920,420).
    # 말풍선은 오른쪽 상단, 오른쪽 멀리 나무, 언덕 풀밭.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=640)
    dl.sun(bg, 300, 120, 44, seed + 5)
    dl.cloud_puff(bg, 1500, 130, 140, 44, seed + 8)
    for (gx, gy, s) in ((620, 170, 12), (740, 210, 10)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 언덕 라인 + 풀밭
    hill = catmull([(-50, 750), (400, 780), (960, 850), (1500, 820), (1950, 760)], 10)
    stroke(d, hill, value=(120, 120, 124), alpha=130, width=2.0, wob=1.5, seed=seed + 20)
    dl.ground_hatch(bg, 760, seed + 21)
    for (gx, gy) in ((200, 930), (450, 960), (1250, 940), (1600, 920), (1800, 960)):
        dl.grass_tuft(bg, gx, gy, 1.1, seed + 30 + gx)
    # 꽃 대신 풀 포기 (줄기 위 동그라미 꽃은 막대사탕처럼 보였다)
    for (gx, gy) in ((300, 960), (380, 990), (1550, 980)):
        dl.grass_tuft(bg, gx, gy, 1.2, seed + 40 + gx)
    # 멀리 나무 (오른쪽)
    _tree(bg, 1680, 900, 480, seed + 50)
    # 인물: 무릎 세운 앉기. 머리 숙여 책을 본다.
    dl.head_profile(head, 920, 420, 56, seed + 60, facing=-1)
    # 상체: 곧게 서되 책 쪽으로만 살짝 기울임 (자크처럼 숙이지 않음)
    torso_poly = [(880, 490), (990, 486), (1020, 580), (1030, 760), (900, 760),
                  (868, 600)]
    _fill(torso, torso_poly, seed + 70, hatch_angle=-35)
    stroke(torso.d, catmull([(900, 520), (920, 620), (930, 720)], 6),
           value=(100, 100, 104), alpha=120, width=1.6, wob=0.8,
           seed=seed + 71, passes=1)
    # 다리: 세운 무릎(삼각형) + 바닥에 닿은 발
    knee_leg = [(900, 750), (1030, 750), (860, 640), (820, 660), (800, 760)]
    _fill(legs, knee_leg, seed + 80, hatch_angle=70)
    # 무릎 위쪽 둥근 윤곽 강조
    stroke(legs.d, catmull([(860, 640), (830, 620), (800, 650), (795, 700)], 6),
           value=(40, 40, 44), alpha=222, width=3.0, wob=1.2, seed=seed + 81)
    # 뻗은 다리(앞쪽, 책 아래) + 신발
    stretch = [(900, 760), (1030, 760), (780, 830), (740, 880), (880, 880)]
    _fill(legs, stretch, seed + 82, hatch_angle=70)
    shoe = [(700, 872), (780, 872), (790, 898), (690, 898)]
    _fill(legs, shoe, seed + 83)
    # 팔: 어깨→무릎→책. 손이 책 아래를 잡는다
    dl.arm_tube(arm, [(900, 520), (860, 600), (820, 660)],
                [(928, 530), (890, 606), (852, 666)], seed + 90)
    hand_poly = [(812, 652), (788, 640), (766, 650), (764, 670), (784, 682),
                 (810, 676)]
    solid(arm, [hand_poly])
    _outl(arm, hand_poly, seed + 91, width=2.5)
    # 책 (handprop 레이어 — ORDER_SIT에 "book"은 없다): 세운 무릎 위에 올려놓은 책.
    # 손이 오른쪽을 잡는다.
    _book_open(handprop, 820, 700, 200, 100, seed + 101)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_d_guitar(bubble_c, rx, ry, trails, seed):
    # 3번: 스툴에 앉아 클래식 기타 연주(옆모습, 왼쪽 보기). 머리 (1050,400).
    # 말풍선은 오른쪽 상단, 왼쪽에 악보 스탠드, 오른쪽에 화분.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=600)
    dl.cloud_puff(bg, 350, 140, 120, 38, seed + 5)
    # 벽 + 바닥
    stroke(d, [(60, 620), (1860, 620)], value=(150, 150, 154), alpha=60,
           width=1.4, wob=1.2, seed=seed + 10, passes=1)
    dl.ground_hatch(bg, 820, seed + 11)
    # 화분 (오른쪽, bg 레이어 — 기타 ORDER에 prop이 없어 bg에 그린다): 잎 + 화분
    pot = [(1700, 820), (1800, 820), (1790, 900), (1710, 900)]
    _fill(bg, pot, seed + 15, hatch_angle=80)
    for (lx0, ly0, lx1, ly1) in ((1720, 820, 1680, 720), (1750, 820, 1750, 700),
                                 (1780, 820, 1820, 720)):
        stroke(d, [(lx0, ly0), (lx1, ly1)], value=(72, 72, 76), alpha=180,
               width=2.2, wob=1.0, seed=seed + 16 + lx0, passes=1)
        leaf = [(lx1, ly1 - 44), (lx1 + 11, ly1 - 10), (lx1, ly1 + 2),
                (lx1 - 11, ly1 - 10)]
        solid(bg, [leaf])
        _outl(bg, leaf, seed + 17 + lx0, width=1.8)
    # 뮤직 스탠드 (prop 레이어 — ORDER_SIT에 "stand"는 없다): 기둥 + 다리 + 악보판 + 오선
    sd = prop.d
    stroke(sd, [(560, 906), (562, 620)], value=(58, 58, 62), alpha=200, width=3.0,
           wob=1.2, seed=seed + 21)
    for (x0, y0, x1, y1) in ((562, 862, 500, 906), (562, 862, 624, 906)):
        stroke(sd, [(x0, y0), (x1, y1)], value=(70, 70, 74), alpha=170, width=2.2,
               wob=1.1, seed=seed + 22 + x0, passes=1)
    board = [(452, 540), (668, 512), (682, 588), (466, 616)]
    solid(prop, [board])
    _outl(prop, board, seed + 23, width=2.8)
    for k in range(5):
        yy = 552 + k * 9
        stroke(sd, [(470, yy), (652, yy - 14)], value=(96, 96, 100), alpha=140,
               width=1.2, wob=0.4, seed=seed + 24 + k, passes=1, step=4)
    for (nx, ny) in ((520, 556), (560, 548), (600, 540), (630, 566)):
        dot = ellipse_poly(nx, ny, 5, 4, n=12)
        stroke(sd, dot + [dot[0]], value=(60, 60, 64), alpha=200, width=1.6,
               wob=0.4, seed=seed + 30 + nx, passes=1, step=4)
    # 스툴 (prop 레이어)
    seat = [(950, 716), (1230, 716), (1230, 742), (950, 742)]
    _fill(prop, seat, seed + 36, hatch_angle=84)
    for (xa, xb) in ((984, 1010), (1170, 1196)):
        stroke(prop.d, [(xa, 742), (xb - 6, 902)], value=(48, 48, 52), alpha=200,
               width=2.4, wob=1.5, seed=seed + 37 + xa)
        stroke(prop.d, [(xb, 742), (xa + 8, 902)], value=(70, 70, 74), alpha=160,
               width=1.9, wob=1.5, seed=seed + 38 + xa)
    # 인물
    dl.head_profile(head, 1050, 400, 56, seed + 45, facing=-1)
    torso_poly = [(1000, 470), (1120, 462), (1150, 560), (1160, 716), (1020, 716),
                  (990, 580)]
    _fill(torso, torso_poly, seed + 50, hatch_angle=-40)
    stroke(torso.d, catmull([(1030, 500), (1050, 600), (1060, 700)], 6),
           value=(100, 100, 104), alpha=120, width=1.6, wob=0.8,
           seed=seed + 51, passes=1)
    # 다리: 앉아 무릎 앞으로 + 발
    thigh = [(1020, 706), (1160, 706), (920, 740), (880, 780), (1000, 780)]
    _fill(legs, thigh, seed + 55, hatch_angle=78)
    shin = [(880, 740), (920, 740), (900, 868), (862, 868)]
    _fill(legs, shin, seed + 56, hatch_angle=78)
    shoe = [(830, 868), (906, 868), (916, 896), (820, 896)]
    _fill(legs, shoe, seed + 57)
    # 기타 (arm 레이어 — 몸통이 몸통 위에 오도록 ORDER_SIT의 arm에 그린다.
    # 팔은 handprop에 그려 기타 위에 온다.)
    gd = arm.d
    body = [(880, 640), (860, 600), (880, 560), (930, 540), (990, 550), (1030, 580),
            (1050, 630), (1040, 700), (1010, 760), (950, 790), (890, 770),
            (860, 720), (862, 680)]
    solid(arm, [body])
    hatch(gd, [body], angle=38, spacing=14, value=(140, 140, 144), alpha=50,
          seed=seed + 66, dash=(18, 44, 12), width=1.3)
    _outl(arm, body, seed + 67, width=3.2)
    # 사운드홀 + 로제트 + 브리지
    hole = ellipse_poly(950, 660, 34, 36, n=26)
    fill_ink(gd, [hole], angle=62, value=(44, 44, 48), alpha=170, seed=seed + 68,
             spacing=2.6, width=2.4)
    stroke(gd, hole + [hole[0]], value=(34, 34, 38), alpha=225, width=2.6,
           wob=0.8, seed=seed + 69)
    ring = ellipse_poly(950, 660, 46, 48, n=26)
    stroke(gd, ring + [ring[0]], value=(110, 110, 114), alpha=130, width=1.5,
           wob=0.6, seed=seed + 70, passes=1)
    bridge = [(910, 742), (990, 742), (984, 762), (916, 762)]
    solid(arm, [bridge])
    _outl(arm, bridge, seed + 71, width=2.2)
    # 넥 + 헤드스톡 (왼쪽 위로)
    neck = [(930, 560), (760, 420), (772, 400), (942, 540)]
    solid(arm, [neck])
    _outl(arm, neck, seed + 72, width=2.4)
    headstock = [(760, 420), (700, 372), (716, 352), (776, 400)]
    solid(arm, [headstock])
    _outl(arm, headstock, seed + 73, width=2.6)
    for fy in range(0, 5):
        fx = 900 - fy * 34
        fy2 = 530 - fy * 26
        stroke(gd, [(fx, fy2), (fx + 12, fy2 + 18)], value=(96, 96, 100),
               alpha=140, width=1.3, wob=0.4, seed=seed + 74 + fy, passes=1, step=4)
    # 줄 6개: 헤드스톡→브리지
    for k, off in enumerate((-10, -6, -2, 2, 6, 10)):
        stroke(gd, [(730 + off, 385 + off), (950 + off, 750)], value=(90, 90, 94),
               alpha=150, width=1.0, wob=0.3, seed=seed + 80 + k, passes=1, step=5)
    # 왼팔 (handprop 레이어 — 기타 위에 오게): 어깨→넥 짚는 손
    dl.arm_tube(handprop, [(1010, 480), (950, 520), (860, 470)],
                [(1038, 496), (978, 534), (888, 492)], seed + 91)
    hand_l = [(838, 448), (812, 438), (788, 450), (792, 474), (820, 480), (842, 466)]
    solid(handprop, [hand_l])
    _outl(handprop, hand_l, seed + 92, width=2.5)
    # 오른팔 (handprop 레이어): 어깨→기타 몸통 위 스트럼 손
    dl.arm_tube(handprop, [(1120, 480), (1100, 580), (1040, 660)],
                [(1148, 496), (1128, 590), (1068, 672)], seed + 101)
    hand_r = [(1052, 640), (1030, 630), (1006, 638), (1004, 660), (1026, 670),
              (1050, 660)]
    solid(handprop, [hand_r])
    _outl(handprop, hand_r, seed + 102, width=2.5)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_d_window(bubble_c, rx, ry, trails, seed):
    # 4번: 창틀에 앉아 빗방울 보는 사람(옆모습, 오른쪽 보기). 머리 (1280,430).
    # 말풍선은 왼쪽 상단, 오른쪽 큰 창에 비 + 먼 지붕, 실내 왼쪽에 책꽂이.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 실내 벽 + 바닥
    stroke(d, [(60, 640), (1860, 640)], value=(150, 150, 154), alpha=60,
           width=1.4, wob=1.2, seed=seed + 5, passes=1)
    dl.ground_hatch(bg, 900, seed + 6)
    # 책꽂이 (왼쪽): 판 3단 + 책등
    shelf = [(120, 300), (420, 300), (420, 880), (120, 880)]
    solid(bg, [shelf])
    _outl(bg, shelf, seed + 10, width=2.6)
    for yy in (440, 580, 720):
        stroke(d, [(120, yy), (420, yy)], value=(70, 70, 74), alpha=190,
               width=2.2, wob=0.8, seed=seed + 11 + yy, passes=1)
    rnd = random.Random(seed + 12)
    for yy in (300, 440, 580, 720):
        x = 132
        while x < 400:
            w = rnd.uniform(18, 30)
            stroke(d, [(x, yy), (x, yy + 128)], value=(80, 80, 84), alpha=170,
                   width=1.6, wob=0.6, seed=seed + 13 + int(x + yy), passes=1)
            x += w + 4
    # 큰 창 (prop 레이어): 프레임 + 창살 + 빗방울 + 먼 지붕·나무
    frame = [(980, 140), (1860, 140), (1860, 820), (980, 820)]
    solid(prop, [frame])
    _outl(prop, frame, seed + 20, width=3.2)
    # 창밖 하늘 (창 안쪽을 옅게 해칭)
    hatch(prop.d, [frame], angle=-40, spacing=14, value=(150, 150, 154),
          alpha=38, seed=seed + 21, dash=(18, 40, 10), width=1.4)
    stroke(prop.d, [(1420, 140), (1420, 820)], value=(60, 60, 64), alpha=200,
           width=2.4, wob=0.8, seed=seed + 22, passes=1)
    stroke(prop.d, [(980, 480), (1860, 480)], value=(60, 60, 64), alpha=200,
           width=2.4, wob=0.8, seed=seed + 23, passes=1)
    # 먼 지붕 + 나무 (창밖, 오른쪽 칸 — 왼쪽 칸은 인물에 가려진다)
    roof = [(1500, 700), (1660, 620), (1820, 700)]
    solid(prop, [roof])
    _outl(prop, roof, seed + 24, width=2.2)
    stroke(prop.d, [(1700, 660), (1700, 560)], value=(70, 70, 74), alpha=190,
           width=3.0, wob=1.0, seed=seed + 25)
    can = blob(1700, 520, 70, 55, bumps=6, seed=seed + 26, amp=0.12)
    solid(prop, [can])
    stroke(prop.d, can + [can[0]], value=(84, 84, 88), alpha=180, width=2.2,
           wob=1.2, seed=seed + 27, passes=1)
    # 빗방울: 창 위쪽에 맺힌 물방울 + 흘러내리는 줄기
    rnd2 = random.Random(seed + 28)
    for i in range(26):
        dx = rnd2.uniform(1010, 1830)
        dy = rnd2.uniform(170, 450)
        if 1380 < dx < 1460:
            continue
        drop = ellipse_poly(dx, dy, 5, 7, n=12)
        stroke(prop.d, drop + [drop[0]], value=(90, 90, 94), alpha=170,
               width=1.6, wob=0.4, seed=seed + 30 + i, passes=1)
    for (tx, ty, ln) in ((1100, 300, 90), (1560, 260, 120), (1700, 320, 80),
                         (1300, 380, 70)):
        stroke(prop.d, [(tx, ty), (tx - 6, ty + ln)], value=(110, 110, 114),
               alpha=150, width=1.8, wob=0.8, seed=seed + 60 + tx, passes=1, step=5)
    # 창틀 (앉는 자리): 넓은 턱 + 아래 벽
    sill = [(960, 820), (1880, 820), (1880, 862), (960, 862)]
    _fill(prop, sill, seed + 70, hatch_angle=4)
    # 커튼 (왼쪽 가장자리): 접힌 천
    curtain = [(920, 120), (980, 120), (990, 820), (910, 820)]
    solid(prop, [curtain])
    hatch(prop.d, [curtain], angle=80, spacing=9, value=(120, 120, 124),
          alpha=80, seed=seed + 71, dash=(10, 24, 6), width=1.4)
    _outl(prop, curtain, seed + 72, width=2.4)
    # 인물: 창틀에 앉아 오른쪽 창밖을 본다. 엉덩이는 창틀(820)에 닿고
    # 다리는 창틀 위로 왼쪽으로 뻗는다.
    dl.head_profile(head, 1280, 430, 56, seed + 80, facing=1)
    torso_poly = [(1240, 500), (1360, 494), (1390, 580), (1400, 820), (1270, 820),
                  (1230, 600)]
    _fill(torso, torso_poly, seed + 85, hatch_angle=-40)
    stroke(torso.d, catmull([(1270, 530), (1288, 620), (1296, 720)], 6),
           value=(100, 100, 104), alpha=120, width=1.6, wob=0.8,
           seed=seed + 86, passes=1)
    # 다리: 창틀 위로 뻗은 다리 + 발
    thigh = [(1280, 782), (1395, 782), (1130, 800), (1110, 828)]
    _fill(legs, thigh, seed + 90, hatch_angle=70)
    shin = [(1110, 798), (1150, 798), (1140, 826), (1100, 826)]
    _fill(legs, shin, seed + 91, hatch_angle=70)
    shoe = [(1020, 800), (1110, 800), (1120, 828), (1010, 828)]
    _fill(legs, shoe, seed + 92)
    # 팔: 무릎 쪽으로 늘어져 다리 위에 손을 얹는다
    dl.arm_tube(arm, [(1360, 520), (1300, 640), (1200, 770)],
                [(1388, 530), (1330, 646), (1230, 776)], seed + 95)
    hand_poly = [(1190, 762), (1168, 752), (1148, 762), (1146, 782), (1166, 794),
                 (1190, 786)]
    solid(arm, [hand_poly])
    _outl(arm, hand_poly, seed + 96, width=2.5)
    # 창틀 위 머그컵 (손 앞쪽)
    mug = [(1450, 780), (1490, 780), (1490, 820), (1450, 820)]
    solid(front, [mug])
    _outl(front, mug, seed + 100, width=2.2)
    stroke(front.d, [(1490, 792), (1510, 792), (1510, 810), (1490, 810)],
           value=(60, 60, 64), alpha=190, width=1.8, wob=0.6, seed=seed + 101,
           passes=1)
    for (sx, sy) in ((1462, 770), (1474, 766)):
        stroke(front.d, catmull([(sx, sy), (sx + 4, sy - 12), (sx - 2, sy - 22)], 5),
               value=(110, 110, 114), alpha=140, width=1.5, wob=0.6,
               seed=seed + 102 + sx, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_d_coffee(bubble_c, rx, ry, trails, seed):
    # 5번: 카페 테이블에 커피 컵을 쥔 사람(옆모습, 왼쪽 보기). 머리 (1300,420).
    # 말풍선은 왼쪽 상단, 뒤에 카페 창 + 펜던트 조명, 앞에 테이블·컵.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 카페 창 (오른쪽 뒤 — 말풍선은 왼쪽 상단 빈 벽 위에 둔다)
    win = [(1560, 200), (1880, 200), (1880, 620), (1560, 620)]
    solid(bg, [win])
    _outl(bg, win, seed + 5, width=3.0)
    hatch(d, [win], angle=-40, spacing=14, value=(150, 150, 154), alpha=38,
          seed=seed + 6, dash=(18, 40, 10), width=1.4)
    stroke(d, [(1720, 200), (1720, 620)], value=(60, 60, 64), alpha=200, width=2.4,
           wob=0.8, seed=seed + 7, passes=1)
    stroke(d, [(1560, 410), (1880, 410)], value=(60, 60, 64), alpha=200, width=2.4,
           wob=0.8, seed=seed + 8, passes=1)
    # 창밖 거리: 건물 + 가로등
    for (bx0, bx1, by) in ((1600, 1690, 620), (1750, 1840, 620)):
        bld = [(bx0, by), (bx1, by), (bx1, by - 150), (bx0, by - 150)]
        solid(bg, [bld])
        _outl(bg, bld, seed + 9 + bx0, width=2.0)
    stroke(d, [(1700, 620), (1700, 540)], value=(70, 70, 74), alpha=180, width=2.4,
           wob=0.8, seed=seed + 12)
    lamp = ellipse_poly(1700, 530, 12, 12, n=16)
    stroke(d, lamp + [lamp[0]], value=(80, 80, 84), alpha=180, width=2.0,
           wob=0.8, seed=seed + 13, passes=1)
    # 펜던트 조명 2개 (위에서 내려오는 줄 + 갓)
    for (px, sd) in ((950, 15), (1250, 16)):
        stroke(d, [(px, 60), (px, 190)], value=(70, 70, 74), alpha=190, width=2.2,
               wob=0.6, seed=seed + sd, passes=1)
        shade = [(px - 55, 190), (px + 55, 190), (px + 30, 240), (px - 30, 240)]
        solid(bg, [shade])
        _outl(bg, shade, seed + sd + 1, width=2.4)
        bulb = ellipse_poly(px, 248, 10, 12, n=14)
        stroke(d, bulb + [bulb[0]], value=(80, 80, 84), alpha=180, width=1.8,
               wob=0.6, seed=seed + sd + 2, passes=1)
    # 벽 + 바닥
    stroke(d, [(60, 660), (1860, 660)], value=(150, 150, 154), alpha=60,
           width=1.4, wob=1.2, seed=seed + 20, passes=1)
    dl.ground_hatch(bg, 900, seed + 21)
    # 테이블 (prop 레이어): 상판 + 다리. 인물은 테이블 뒤 오른쪽에 앉는다.
    table = [(700, 720), (1560, 720), (1560, 752), (700, 752)]
    _fill(prop, table, seed + 25, hatch_angle=4)
    stroke(prop.d, [(1120, 752), (1120, 900)], value=(48, 48, 52), alpha=200,
           width=3.0, wob=1.2, seed=seed + 26)
    stroke(prop.d, [(1020, 900), (1220, 900)], value=(48, 48, 52), alpha=200,
           width=2.6, wob=1.0, seed=seed + 27)
    # 의자 등받이 (인물 뒤)
    for yy in (560, 610):
        slat = [(1400, yy), (1540, yy), (1540, yy + 20), (1400, yy + 20)]
        _fill(prop, slat, seed + 28 + yy, hatch_angle=86)
    stroke(prop.d, [(1540, 560), (1540, 720)], value=(44, 44, 48), alpha=215,
           width=2.6, wob=1.2, seed=seed + 30)
    # 인물
    dl.head_profile(head, 1300, 420, 56, seed + 35, facing=-1)
    torso_poly = [(1250, 490), (1370, 484), (1400, 580), (1410, 720), (1280, 720),
                  (1240, 600)]
    _fill(torso, torso_poly, seed + 40, hatch_angle=-40)
    # 스웨터 목 + 주름
    stroke(torso.d, catmull([(1270, 500), (1300, 516), (1330, 502)], 6),
           value=(52, 52, 56), alpha=200, width=2.4, wob=1.0, seed=seed + 41)
    stroke(torso.d, catmull([(1300, 540), (1312, 620), (1316, 700)], 6),
           value=(100, 100, 104), alpha=120, width=1.6, wob=0.8,
           seed=seed + 42, passes=1)
    # 다리: 테이블 아래, 무릎 앞으로
    thigh = [(1280, 710), (1410, 710), (1180, 740), (1150, 780), (1270, 780)]
    _fill(legs, thigh, seed + 45, hatch_angle=78)
    shin = [(1150, 740), (1190, 740), (1178, 890), (1140, 890)]
    _fill(legs, shin, seed + 46, hatch_angle=78)
    shoe = [(1110, 884), (1186, 884), (1194, 906), (1102, 906)]
    _fill(legs, shoe, seed + 47)
    # 팔: 테이블 위로 뻗어 컵을 쥔다
    dl.arm_tube(arm, [(1260, 520), (1180, 620), (1080, 700)],
                [(1290, 532), (1210, 630), (1112, 706)], seed + 50)
    hand_poly = [(1072, 690), (1048, 678), (1026, 688), (1024, 710), (1046, 722),
                 (1072, 714)]
    solid(arm, [hand_poly])
    _outl(arm, hand_poly, seed + 51, width=2.5)
    # 커피 컵 (handprop 레이어): 손 앞 테이블 위, 김 + 받침
    cup = [(960, 660), (1020, 660), (1014, 720), (966, 720)]
    solid(handprop, [cup])
    _outl(handprop, cup, seed + 55, width=2.4)
    stroke(handprop.d, [(1020, 676), (1040, 676), (1040, 700), (1020, 700)],
           value=(60, 60, 64), alpha=190, width=1.8, wob=0.6, seed=seed + 56,
           passes=1)
    saucer = [(940, 720), (1044, 720), (1036, 732), (948, 732)]
    solid(handprop, [saucer])
    _outl(handprop, saucer, seed + 57, width=2.0)
    for (sx, sy) in ((978, 652), (994, 648)):
        stroke(handprop.d, catmull([(sx, sy), (sx + 4, sy - 14), (sx - 2, sy - 26)], 5),
               value=(110, 110, 114), alpha=150, width=1.5, wob=0.6,
               seed=seed + 58 + sx, passes=1)
    # 테이블 위 작은 화병 + 꽃 (꽃잎 5장)
    stroke(front.d, [(830, 720), (830, 660)], value=(90, 90, 94), alpha=170,
           width=2.0, wob=0.8, seed=seed + 60, passes=1)
    for k in range(5):
        a = k * math.pi * 2 / 5 - math.pi / 2
        petal = ellipse_poly(830 + int(11 * math.cos(a)), 646 + int(11 * math.sin(a)),
                             7, 7, n=10)
        stroke(front.d, petal + [petal[0]], value=(80, 80, 84), alpha=170,
               width=1.6, wob=0.5, seed=seed + 61 + k, passes=1)
    core = ellipse_poly(830, 646, 4, 4, n=10)
    stroke(front.d, core + [core[0]], value=(60, 60, 64), alpha=190, width=1.6,
           wob=0.4, seed=seed + 67, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_d_hammock(bubble_c, rx, ry, trails, seed):
    # 6번: 해먹에 누워 하늘 보는 사람(뒷모습·위보기). 머리 (620,580).
    # 말풍선은 오른쪽 상단, 양쪽 나무 사이 해먹, 낮 하늘·구름·새.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_day(bg, seed, bottom=640)
    dl.sun(bg, 1800, 110, 48, seed + 5)
    dl.cloud_puff(bg, 900, 150, 150, 46, seed + 8)
    dl.cloud_puff(bg, 1250, 110, 100, 34, seed + 9)
    for (gx, gy, s) in ((350, 200, 13), (480, 160, 11), (1500, 220, 12)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 양쪽 나무 (수관이 화면 안에 들어오게)
    _tree(bg, 240, 900, 500, seed + 20)
    _tree(bg, 1680, 900, 520, seed + 21)
    # 바닥: 풀밭
    stroke(d, [(60, 700), (600, 692), (1150, 704), (1830, 694)],
           value=(150, 150, 154), alpha=55, width=1.4, wob=1.4, seed=seed + 30,
           passes=1, skip=0.16)
    dl.ground_hatch(bg, 760, seed + 31)
    for (gx, gy) in ((500, 940), (900, 960), (1300, 940), (1550, 960)):
        dl.grass_tuft(bg, gx, gy, 1.0, seed + 35 + gx)
    # 해먹 (prop 레이어): 양쪽 나무에 묶인 줄 + 처진 천
    stroke(prop.d, [(300, 560), (560, 620)], value=(60, 60, 64), alpha=200,
           width=2.6, wob=1.0, seed=seed + 40)
    stroke(prop.d, [(1640, 560), (1380, 620)], value=(60, 60, 64), alpha=200,
           width=2.6, wob=1.0, seed=seed + 41)
    hammock = [(560, 620), (1380, 620), (1300, 700), (1150, 740), (800, 740),
               (640, 700)]
    solid(prop, [hammock])
    hatch(prop.d, [hammock], angle=10, spacing=10, value=(130, 130, 134),
          alpha=60, seed=seed + 42, dash=(14, 30, 8), width=1.4)
    stroke(prop.d, catmull(hammock, 10), value=(44, 44, 48), alpha=215,
           width=3.0, wob=1.4, seed=seed + 43)
    # 해먹 그물 결
    for gx in range(650, 1300, 90):
        stroke(prop.d, [(gx, 640), (gx - 10, 725)], value=(110, 110, 114),
               alpha=110, width=1.3, wob=0.6, seed=seed + 44 + gx, passes=1, step=5)
    # 인물: 해먹 위에 누움. 머리 왼쪽, 몸은 오른쪽으로 길게.
    # 머리: 위를 보는 옆모습 (베개는 상자처럼 보여 빼고 해먹 천에 바로 눕힌다)
    dl.head_profile(head, 620, 580, 52, seed + 50, facing=1)
    # 몸: 해먹 천 위에 담요처럼 덮인 긴 몸통 (가운데가 살짝 처짐)
    body_poly = [(640, 620), (700, 600), (1100, 610), (1300, 640), (1310, 690),
                 (1250, 725), (800, 735), (660, 700)]
    _fill(torso, body_poly, seed + 55, hatch_angle=-40)
    # 담요 주름
    for (fx0, fy0, fx1, fy1) in ((800, 640, 790, 710), (1000, 640, 1010, 715),
                                 (1200, 650, 1190, 705)):
        stroke(torso.d, catmull([(fx0, fy0), ((fx0 + fx1) // 2, (fy0 + fy1) // 2),
                                 (fx1, fy1)], 6), value=(100, 100, 104), alpha=120,
               width=1.6, wob=0.8, seed=seed + 56 + fx0, passes=1)
    # 다리: 몸통 끝에서 살짝 구부러진 발 (해먹 끝)
    foot_poly = [(1300, 640), (1360, 650), (1350, 700), (1300, 700)]
    _fill(legs, foot_poly, seed + 60, hatch_angle=70)
    # 팔: 한 팔은 머리 뒤로 (손은 머리 바로 옆에 붙인다)
    dl.arm_tube(arm, [(660, 620), (600, 600), (560, 580)],
                [(686, 636), (626, 616), (588, 598)], seed + 65)
    hand_poly = [(540, 568), (562, 560), (580, 572), (576, 590), (556, 596),
                 (542, 584)]
    solid(arm, [hand_poly])
    _outl(arm, hand_poly, seed + 66, width=2.4)
    # 해먹 아래 그림자 + 바구니 (오른쪽 바닥)
    sh = ellipse_poly(970, 880, 320, 16, n=26)
    fill_ink(prop.d, [sh], angle=3, value=(110, 110, 114), alpha=60, seed=seed + 70,
             spacing=3.2, width=2.0)
    basket = [(1500, 860), (1580, 860), (1572, 906), (1508, 906)]
    solid(front, [basket])
    _outl(front, basket, seed + 71, width=2.4)
    stroke(front.d, [(1500, 880), (1580, 880)], value=(90, 90, 94), alpha=150,
           width=1.6, wob=0.6, seed=seed + 72, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_d_fireplace(bubble_c, rx, ry, trails, seed):
    # 7번: 벽난로 앞 안락의자에 앉아 불 보는 사람(옆모습, 왼쪽 보기). 머리 (1280,430).
    # 말풍선은 왼쪽 상단, 왼쪽 벽난로에 불, 오른쪽 책장, 바닥 러그.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 실내 벽 + 바닥 (밤 실내: 옅은 해칭만)
    stroke(d, [(60, 640), (1860, 640)], value=(150, 150, 154), alpha=60,
           width=1.4, wob=1.2, seed=seed + 5, passes=1)
    dl.ground_hatch(bg, 900, seed + 6)
    # 책장 (오른쪽): 판 + 책등
    shelf = [(1620, 240), (1860, 240), (1860, 880), (1620, 880)]
    solid(bg, [shelf])
    _outl(bg, shelf, seed + 10, width=2.6)
    for yy in (400, 560, 720):
        stroke(d, [(1620, yy), (1860, yy)], value=(70, 70, 74), alpha=190,
               width=2.2, wob=0.8, seed=seed + 11 + yy, passes=1)
    rnd = random.Random(seed + 12)
    for yy in (240, 400, 560, 720):
        x = 1632
        while x < 1840:
            w = rnd.uniform(18, 30)
            stroke(d, [(x, yy), (x, yy + 148)], value=(80, 80, 84), alpha=170,
                   width=1.6, wob=0.6, seed=seed + 13 + int(x + yy), passes=1)
            x += w + 4
    # 벽난로 (prop 레이어): 벽돌 맨틀 + 화구 + 불꽃 + 장작
    mantle = [(120, 300), (700, 300), (700, 880), (120, 880)]
    solid(prop, [mantle])
    _outl(prop, mantle, seed + 20, width=3.0)
    # 벽돌 결
    for yy in range(340, 870, 44):
        stroke(prop.d, [(124, yy), (696, yy)], value=(110, 110, 114), alpha=85,
               width=1.2, wob=0.6, seed=seed + 21 + yy, passes=1, step=5)
        off = 30 if (yy // 44) % 2 else 60
        for jx in range(124 + off, 690, 60):
            stroke(prop.d, [(jx, yy), (jx, yy + 42)], value=(120, 120, 124),
                   alpha=70, width=1.1, wob=0.5, seed=seed + 22 + yy + jx,
                   passes=1, step=4)
    # 맨틀 선반 + 위 촛대 (말풍선과 안 겹치는 왼쪽 하나만)
    shelf_top = [(100, 280), (720, 280), (720, 300), (100, 300)]
    _fill(prop, shelf_top, seed + 30, hatch_angle=4)
    cx = 250
    stroke(prop.d, [(cx, 280), (cx, 220)], value=(70, 70, 74), alpha=190,
           width=2.2, wob=0.6, seed=seed + 31 + cx, passes=1)
    fl = ellipse_poly(cx, 208, 7, 11, n=12)
    stroke(prop.d, fl + [fl[0]], value=(80, 80, 84), alpha=180, width=1.8,
           wob=0.6, seed=seed + 32 + cx, passes=1)
    # 화구 (어두운 아치 — 너무 진하면 불꽃이 안 보이므로 옅게) + 장작 + 불꽃
    firebox = [(220, 880), (220, 640), (280, 580), (540, 580), (600, 640),
               (600, 880)]
    solid(prop, [firebox])
    hatch(prop.d, [firebox], angle=62, spacing=8, value=(110, 110, 114),
          alpha=70, seed=seed + 35, dash=(12, 26, 6), width=1.6)
    _outl(prop, firebox, seed + 36, width=2.4)
    for (lx0, ly0, lx1, ly1) in ((260, 850, 560, 820), (280, 820, 540, 855)):
        stroke(prop.d, [(lx0, ly0), (lx1, ly1)], value=(60, 60, 64), alpha=200,
               width=5.0, wob=1.0, seed=seed + 37 + lx0)
    flame = blob(410, 760, 70, 95, bumps=5, seed=seed + 40, amp=0.15)
    solid(prop, [flame])
    hatch(prop.d, [flame], angle=62, spacing=6, value=(100, 100, 104),
          alpha=110, seed=seed + 41, dash=(10, 22, 6), width=1.6)
    _outl(prop, flame, seed + 42, width=2.4)
    inner = blob(410, 790, 34, 48, bumps=4, seed=seed + 42, amp=0.12)
    stroke(prop.d, inner + [inner[0]], value=(90, 90, 94), alpha=150, width=1.8,
           wob=1.0, seed=seed + 43, passes=1)
    # 불빛: 화구에서 바닥으로 번지는 옅은 해칭
    hatch(prop.d, [[(600, 860), (1100, 860), (1100, 900), (600, 900)]], angle=0,
          spacing=8, value=(120, 120, 124), alpha=60, seed=seed + 44,
          dash=(14, 30, 8), width=1.4)
    # 안락의자 (prop 레이어): 등받이 + 좌판 + 팔걸이. 인물은 의자 위.
    chair_back = [(1180, 480), (1560, 480), (1560, 700), (1180, 700)]
    _fill(prop, chair_back, seed + 50, hatch_angle=86)
    chair_seat = [(1140, 700), (1560, 700), (1560, 740), (1140, 740)]
    _fill(prop, chair_seat, seed + 51, hatch_angle=4)
    armrest = [(1140, 640), (1240, 640), (1240, 700), (1140, 700)]
    _fill(prop, armrest, seed + 52, hatch_angle=80)
    for (lx0, lx1) in ((1180, 1210), (1500, 1530)):
        stroke(prop.d, [(lx0, 740), (lx0 - 6, 900)], value=(48, 48, 52),
               alpha=208, width=2.4, wob=1.4, seed=seed + 53 + lx0)
        stroke(prop.d, [(lx1, 740), (lx1 + 6, 900)], value=(70, 70, 74),
               alpha=165, width=1.9, wob=1.4, seed=seed + 54 + lx0)
    # 러그
    rug = [(850, 900), (1500, 900), (1500, 960), (850, 960)]
    solid(prop, [rug])
    hatch(prop.d, [rug], angle=0, spacing=10, value=(130, 130, 134), alpha=55,
          seed=seed + 55, dash=(14, 30, 8), width=1.4)
    _outl(prop, rug, seed + 56, width=2.2)
    # 인물: 의자에 앉아 왼쪽 불을 본다
    dl.head_profile(head, 1280, 430, 56, seed + 60, facing=-1)
    torso_poly = [(1230, 500), (1350, 494), (1380, 580), (1390, 700), (1260, 700),
                  (1220, 600)]
    _fill(torso, torso_poly, seed + 65, hatch_angle=-40)
    # 담요: 무릎 위에 덮인 격자 담요 (몸통 폭 안에 둔다)
    blanket = [(1210, 695), (1390, 695), (1370, 775), (1230, 775)]
    solid(torso, [blanket])
    hatch(torso.d, [blanket], angle=45, spacing=12, value=(120, 120, 124),
          alpha=80, seed=seed + 66, dash=(12, 24, 6), width=1.4)
    _outl(torso, blanket, seed + 67, width=2.2)
    # 다리: 의자 앞, 발은 러그 위
    shin = [(1200, 740), (1260, 740), (1250, 890), (1190, 890)]
    _fill(legs, shin, seed + 70, hatch_angle=78)
    shoe = [(1160, 884), (1260, 884), (1268, 908), (1152, 908)]
    _fill(legs, shoe, seed + 71)
    # 팔: 팔걸이 위에 늘어짐
    dl.arm_tube(arm, [(1240, 520), (1200, 600), (1180, 660)],
                [(1268, 530), (1228, 606), (1210, 666)], seed + 75)
    hand_poly = [(1170, 652), (1148, 642), (1128, 652), (1126, 672), (1146, 684),
                 (1170, 676)]
    solid(arm, [hand_poly])
    _outl(arm, hand_poly, seed + 76, width=2.5)
    # 옆 탁자 위 책 + 찻잔 (front)
    side = [(1580, 760), (1720, 760), (1720, 780), (1580, 780)]
    _fill(front, side, seed + 80, hatch_angle=4)
    stroke(front.d, [(1640, 780), (1640, 900)], value=(48, 48, 52), alpha=200,
           width=2.6, wob=1.0, seed=seed + 81)
    _book_open(front, 1650, 730, 110, 40, seed + 82)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_d_rooftop(bubble_c, rx, ry, trails, seed):
    # 8번: 옥상 난간에 기대어 야경 보는 사람(뒷모습). 머리 (960,450).
    # 말풍선은 왼쪽 상단, 밤하늘·달·별, 아래 도시 불빛, 난간 앞.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_night(bg, seed, bubble=(450, 230, 400, 190), bottom=660)
    dl.stars(bg, seed + 5, bubble=(450, 230, 400, 190), n=55, y_max=600,
             avoid=[(1650, 120, 90)])
    dl.moon(bg, 1650, 120, 42, seed + 8)
    for (gx, gy, s) in ((700, 180, 13), (850, 140, 11)):
        dl.gull(bg, gx, gy, s, seed + 10 + gx)
    # 도시 스카이라인: 건물 6채 + 켜진 창문 (꼭대기는 말풍선 아래로)
    buildings = [(60, 660, 260, 500), (300, 660, 520, 470), (560, 660, 760, 520),
                 (1200, 660, 1420, 480), (1460, 660, 1660, 500),
                 (1700, 660, 1880, 470)]
    for i, (x0, y1, x1, y0) in enumerate(buildings):
        bld = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]
        solid(bg, [bld])
        hatch(d, [bld], angle=-40, spacing=12, value=(130, 130, 134), alpha=55,
              seed=seed + 20 + i, dash=(16, 34, 8), width=1.5)
        _outl(bg, bld, seed + 21 + i, width=2.6)
        rnd = random.Random(seed + 30 + i)
        for wy in range(y0 + 40, y1 - 30, 44):
            for wx in range(x0 + 24, x1 - 24, 44):
                if rnd.random() < 0.5:
                    win = [(wx, wy), (wx + 18, wy), (wx + 18, wy + 24), (wx, wy + 24)]
                    fill_ink(d, [win], angle=62, value=(90, 90, 94), alpha=170,
                             seed=seed + 40 + wx + wy, spacing=2.4, width=2.2)
    dl.horizon(bg, 660, seed + 60)
    # 옥상 바닥
    dl.ground_hatch(bg, 880, seed + 61)
    # 난간 (front 레이어, 인물 앞): 가로대 + 세로대
    stroke(front.d, [(60, 700), (1860, 700)], value=(46, 46, 50), alpha=215,
           width=3.0, wob=1.0, seed=seed + 65)
    stroke(front.d, [(60, 780), (1860, 780)], value=(60, 60, 64), alpha=190,
           width=2.4, wob=1.0, seed=seed + 66)
    for bx in range(120, 1860, 90):
        if 880 < bx < 1060:
            continue
        stroke(front.d, [(bx, 700), (bx, 880)], value=(60, 60, 64), alpha=180,
               width=2.0, wob=0.8, seed=seed + 67 + bx, passes=1)
    # 인물: 뒷모습, 난간에 기대어 선다. 코트 + 목도리.
    dl.hair_back(head, 960, 450, 54, seed + 70)
    dl.neck_collar(head, 960, 505, seed + 71)
    dl.coat_long(torso, 880, 545, 1040, 790, seed + 72, belt=True)
    dl.legs_boots(legs, 960, 790, 900, seed + 73)
    # 팔: 난간 위에 얹은 팔 (양쪽)
    dl.arm_tube(arm, [(884, 560), (860, 640), (850, 700)],
                [(912, 566), (888, 646), (880, 702)], seed + 75)
    dl.arm_tube(arm, [(1036, 560), (1060, 640), (1070, 700)],
                [(1008, 566), (1032, 646), (1040, 702)], seed + 76)
    # 손: 난간을 감싼 손
    for (hx, hy, sd) in ((848, 700, 77), (1068, 700, 78)):
        hand_poly = [(hx - 14, hy), (hx + 14, hy), (hx + 18, hy + 22), (hx - 10, hy + 24)]
        solid(arm, [hand_poly])
        _outl(arm, hand_poly, seed + sd, width=2.4)
    # 목도리는 뒷모습에서 등에 띠처럼 걸려 빼고, 칼라만 남긴다.
    # 옥상 환풍구 (오른쪽) + 안테나
    vent = [(1500, 780), (1640, 780), (1640, 880), (1500, 880)]
    solid(prop, [vent])
    _outl(prop, vent, seed + 85, width=2.6)
    stroke(prop.d, [(1570, 780), (1570, 700)], value=(60, 60, 64), alpha=200,
           width=2.6, wob=0.8, seed=seed + 86)
    ant = ellipse_poly(1570, 690, 6, 6, n=10)
    stroke(prop.d, ant + [ant[0]], value=(60, 60, 64), alpha=200, width=2.0,
           wob=0.4, seed=seed + 87, passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_d_library(bubble_c, rx, ry, trails, seed):
    # 9번: 도서관 책상 위 책더미 사이에서 읽는 사람(옆모습, 왼쪽 아래 보기). 머리 (1120,420).
    # 말풍선은 왼쪽 상단, 뒤에 높은 책장, 책상 위 책더미·스탠드, 창 햇살.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    # 높은 책장 (말풍선 아래쪽에만 — 위는 빈 벽 + 오른쪽 높은 창)
    for x0 in (60, 660, 1260):
        col = [(x0, 430), (x0 + 560, 430), (x0 + 560, 640), (x0, 640)]
        solid(bg, [col])
        _outl(bg, col, seed + 5 + x0, width=2.4)
        stroke(d, [(x0, 530), (x0 + 560, 530)], value=(70, 70, 74), alpha=180,
               width=2.0, wob=0.8, seed=seed + 6 + x0, passes=1)
    rnd = random.Random(seed + 10)
    for x0 in (60, 660, 1260):
        for yy in (430, 530):
            x = x0 + 12
            while x < x0 + 540:
                w = rnd.uniform(16, 28)
                stroke(d, [(x, yy), (x, yy + 88)], value=(84, 84, 88), alpha=160,
                       width=1.5, wob=0.6, seed=seed + 11 + int(x + yy), passes=1)
                x += w + 4
    # 높은 창 (오른쪽 위): 프레임 + 창살 + 책상까지 닿는 햇살
    win = [(1500, 120), (1860, 120), (1860, 340), (1500, 340)]
    solid(bg, [win])
    _outl(bg, win, seed + 20, width=3.0)
    stroke(d, [(1680, 120), (1680, 340)], value=(60, 60, 64), alpha=200,
           width=2.4, wob=0.8, seed=seed + 21, passes=1)
    stroke(d, [(1500, 230), (1860, 230)], value=(60, 60, 64), alpha=200,
           width=2.4, wob=0.8, seed=seed + 22, passes=1)
    for (x0, y0, x1, y1) in ((1600, 340, 1380, 760), (1760, 340, 1560, 760)):
        stroke(d, [(x0, y0), (x1, y1)], value=(120, 120, 124), alpha=70,
               width=1.6, wob=0.8, seed=seed + 23 + x0, passes=1, step=6)
    # 벽 + 바닥
    stroke(d, [(60, 640), (1860, 640)], value=(150, 150, 154), alpha=60,
           width=1.4, wob=1.2, seed=seed + 25, passes=1)
    dl.ground_hatch(bg, 900, seed + 26)
    # 책상 (prop 레이어): 넓은 상판 + 다리
    desk = [(560, 760), (1760, 760), (1760, 792), (560, 792)]
    _fill(prop, desk, seed + 30, hatch_angle=4)
    for (lx0, lx1) in ((620, 650), (1660, 1690)):
        stroke(prop.d, [(lx0, 792), (lx0, 920)], value=(48, 48, 52), alpha=200,
               width=2.6, wob=1.2, seed=seed + 31 + lx0)
        stroke(prop.d, [(lx1, 792), (lx1, 920)], value=(70, 70, 74), alpha=165,
               width=1.9, wob=1.2, seed=seed + 32 + lx0)
    # 책더미 (책상 위 양쪽): 쌓인 책 3권씩
    for (bx, base_y) in ((600, 760), (1500, 760)):
        for k in range(3):
            yy = base_y - k * 34
            bk = [(bx, yy - 30), (bx + 170, yy - 30), (bx + 170, yy), (bx, yy)]
            solid(prop, [bk])
            _outl(prop, bk, seed + 35 + bx + k, width=2.2)
            stroke(prop.d, [(bx + 12, yy - 15), (bx + 158, yy - 15)],
                   value=(90, 90, 94), alpha=140, width=1.4, wob=0.5,
                   seed=seed + 36 + bx + k, passes=1)
    # 스탠드 (오른쪽 책더미 옆): 기둥 + 갓 + 빛
    stroke(prop.d, [(1420, 760), (1420, 620)], value=(58, 58, 62), alpha=200,
           width=3.0, wob=1.0, seed=seed + 45)
    shade = [(1380, 620), (1460, 620), (1440, 580), (1400, 580)]
    solid(prop, [shade])
    _outl(prop, shade, seed + 46, width=2.4)
    for (x0, y0, x1, y1) in ((1420, 620, 1300, 760), (1420, 620, 1540, 760)):
        stroke(prop.d, [(x0, y0), (x1, y1)], value=(120, 120, 124), alpha=70,
               width=1.6, wob=0.8, seed=seed + 47 + x0 + x1, passes=1, step=6)
    # 인물: 책상 뒤에 앉아 책을 읽는다
    dl.head_profile(head, 1120, 420, 56, seed + 50, facing=-1)
    torso_poly = [(1070, 490), (1190, 484), (1220, 580), (1230, 760), (1100, 760),
                  (1060, 600)]
    _fill(torso, torso_poly, seed + 55, hatch_angle=-40)
    stroke(torso.d, catmull([(1100, 520), (1118, 620), (1126, 720)], 6),
           value=(100, 100, 104), alpha=120, width=1.6, wob=0.8,
           seed=seed + 56, passes=1)
    # 다리: 책상 아래
    thigh = [(1100, 750), (1230, 750), (1010, 780), (980, 820), (1100, 820)]
    _fill(legs, thigh, seed + 60, hatch_angle=78)
    shin = [(980, 780), (1020, 780), (1008, 900), (970, 900)]
    _fill(legs, shin, seed + 61, hatch_angle=78)
    shoe = [(940, 894), (1016, 894), (1024, 916), (932, 916)]
    _fill(legs, shoe, seed + 62)
    # 팔: 책상 위 책으로 뻗는다
    dl.arm_tube(arm, [(1080, 520), (1010, 620), (940, 700)],
                [(1110, 532), (1040, 630), (972, 706)], seed + 65)
    hand_poly = [(930, 690), (906, 678), (884, 688), (882, 710), (904, 722),
                 (930, 714)]
    solid(arm, [hand_poly])
    _outl(arm, hand_poly, seed + 66, width=2.5)
    # 읽는 책 (handprop 레이어): 책상 위, 손 앞
    _book_open(handprop, 950, 720, 200, 90, seed + 70)
    # 책상 위 연필 + 메모지 (front) — 책상 위에 닿게
    stroke(front.d, [(1230, 748), (1290, 742)], value=(70, 70, 74), alpha=180,
           width=2.2, wob=0.5, seed=seed + 75, passes=1)
    memo = [(1300, 720), (1370, 720), (1370, 758), (1300, 758)]
    solid(front, [memo])
    _outl(front, memo, seed + 76, width=1.8)
    for k in range(3):
        yy = 730 + k * 9
        stroke(front.d, [(1310, yy), (1360, yy)], value=(100, 100, 105),
               alpha=140, width=1.3, wob=0.4, seed=seed + 77 + k, passes=1, step=4)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_d_meditation(bubble_c, rx, ry, trails, seed):
    # 10번: 바닥에 가부좌로 앉아 눈 감은 사람(옆모습, 왼쪽 보기). 머리 (960,420).
    # 말풍선은 위 가운데, 왼쪽 촛불, 오른쪽 화분, 뒤에 둥근 창 + 달빛.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = pl._custom_base(seed)
    d = bg.d
    dl.sky_night(bg, seed, bubble=(960, 210, 400, 180), bottom=620)
    dl.stars(bg, seed + 5, bubble=(960, 210, 400, 180), n=40, y_max=560,
             avoid=[(400, 380, 130)])
    # 둥근 창 (배경 왼쪽): 원형 프레임 + 달 (말풍선·머리와 안 겹치게 왼쪽으로)
    ring = ellipse_poly(400, 380, 120, 120, n=36)
    solid(bg, [ring])
    _outl(bg, ring, seed + 10, width=3.0)
    dl.moon(bg, 400, 380, 46, seed + 11)
    # 벽 + 바닥
    stroke(d, [(60, 640), (1860, 640)], value=(150, 150, 154), alpha=60,
           width=1.4, wob=1.2, seed=seed + 15, passes=1)
    dl.ground_hatch(bg, 880, seed + 16)
    # 매트 (prop 레이어): 타원 매트 + 테두리
    mat = ellipse_poly(960, 900, 380, 46, n=36)
    solid(prop, [mat])
    hatch(prop.d, [mat], angle=0, spacing=10, value=(130, 130, 134), alpha=55,
          seed=seed + 20, dash=(14, 30, 8), width=1.4)
    _outl(prop, mat, seed + 21, width=2.4)
    mat2 = ellipse_poly(960, 900, 300, 34, n=32)
    stroke(prop.d, mat2 + [mat2[0]], value=(100, 100, 104), alpha=130, width=1.6,
           wob=1.0, seed=seed + 22, passes=1)
    # 촛불 (왼쪽): 받침 + 촛대 + 불꽃 (불꽃은 심지 바로 위에)
    candle = [(420, 820), (460, 820), (460, 880), (420, 880)]
    solid(prop, [candle])
    _outl(prop, candle, seed + 25, width=2.2)
    stroke(prop.d, [(440, 820), (440, 792)], value=(70, 70, 74), alpha=190,
           width=3.0, wob=0.6, seed=seed + 26)
    flame = blob(440, 772, 13, 20, bumps=4, seed=seed + 27, amp=0.12)
    stroke(prop.d, flame + [flame[0]], value=(80, 80, 84), alpha=180, width=1.8,
           wob=0.8, seed=seed + 28, passes=1)
    # 화분 (오른쪽): 뾰족한 잎 + 화분
    pot = [(1460, 820), (1560, 820), (1550, 900), (1470, 900)]
    _fill(prop, pot, seed + 30, hatch_angle=80)
    for (lx0, ly0, lx1, ly1) in ((1480, 820, 1440, 720), (1510, 820, 1510, 700),
                                 (1540, 820, 1580, 720)):
        stroke(prop.d, [(lx0, ly0), (lx1, ly1)], value=(72, 72, 76), alpha=180,
               width=2.2, wob=1.0, seed=seed + 31 + lx0, passes=1)
        leaf = [(lx1, ly1 - 44), (lx1 + 11, ly1 - 10), (lx1, ly1 + 2),
                (lx1 - 11, ly1 - 10)]
        solid(prop, [leaf])
        _outl(prop, leaf, seed + 32 + lx0, width=1.8)
    # 인물: 가부좌. 곧은 상체, 감은 눈(옆모습), 손은 무릎 위.
    dl.head_profile(head, 960, 420, 56, seed + 40, facing=-1)
    torso_poly = [(910, 490), (1010, 484), (1040, 580), (1050, 760), (920, 760),
                  (900, 600)]
    _fill(torso, torso_poly, seed + 45, hatch_angle=-40)
    # 옷 주름 + 목선
    stroke(torso.d, catmull([(930, 520), (950, 620), (958, 720)], 6),
           value=(100, 100, 104), alpha=120, width=1.6, wob=0.8,
           seed=seed + 46, passes=1)
    stroke(torso.d, catmull([(980, 500), (1010, 516), (1030, 502)], 6),
           value=(52, 52, 56), alpha=200, width=2.4, wob=1.0, seed=seed + 47)
    # 가부좌 다리: 교차한 다리 덩어리 (위쪽이 둥글게 굽은 납작한 형태)
    lotus = catmull([(770, 780), (850, 725), (1070, 725), (1150, 780), (1130, 840),
                     (1030, 875), (890, 875), (790, 840)], 8)
    solid(legs, [lotus])
    hatch(legs.d, [lotus], angle=70, spacing=12, value=(130, 130, 134),
          alpha=55, seed=seed + 50, dash=(16, 34, 8), width=1.5)
    _outl(legs, lotus, seed + 51, width=3.0)
    # 다리 교차선: 가운데 X자 주름
    stroke(legs.d, catmull([(860, 740), (960, 800), (1060, 740)], 6),
           value=(80, 80, 84), alpha=160, width=2.0, wob=1.0, seed=seed + 51,
           passes=1)
    stroke(legs.d, catmull([(880, 830), (960, 780), (1040, 830)], 6),
           value=(80, 80, 84), alpha=160, width=2.0, wob=1.0, seed=seed + 52,
           passes=1)
    # 팔: 어깨에서 무릎 위로, 손바닥을 위로 한 손
    dl.arm_tube(arm, [(920, 520), (870, 620), (840, 720)],
                [(948, 530), (898, 626), (870, 726)], seed + 60)
    hand_poly = [(830, 716), (808, 706), (788, 716), (786, 736), (806, 748),
                 (830, 740)]
    solid(arm, [hand_poly])
    _outl(arm, hand_poly, seed + 61, width=2.5)
    # 오른손 (무릎 위, 손바닥 위로)
    dl.arm_tube(arm, [(1020, 520), (1070, 620), (1100, 720)],
                [(992, 530), (1042, 626), (1070, 726)], seed + 62)
    hand2 = [(1090, 716), (1112, 706), (1132, 716), (1134, 736), (1114, 748),
             (1090, 740)]
    solid(arm, [hand2])
    _outl(arm, hand2, seed + 63, width=2.5)
    # 명상 향 (front): 향꽂이 + 연기
    stick = [(620, 860), (624, 800)]
    stroke(front.d, stick, value=(70, 70, 74), alpha=190, width=2.2, wob=0.5,
           seed=seed + 70, passes=1)
    stroke(front.d, catmull([(622, 800), (630, 760), (618, 720), (628, 680)], 6),
           value=(110, 110, 114), alpha=130, width=1.6, wob=0.8, seed=seed + 71,
           passes=1)
    return pl._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


CUSTOM_BUILDERS = {
    "d_bench": _build_d_bench,
    "d_reading": _build_d_reading,
    "d_guitar": _build_d_guitar,
    "d_window": _build_d_window,
    "d_coffee": _build_d_coffee,
    "d_hammock": _build_d_hammock,
    "d_fireplace": _build_d_fireplace,
    "d_rooftop": _build_d_rooftop,
    "d_library": _build_d_library,
    "d_meditation": _build_d_meditation,
}

BUBBLE = {
    "bench": {"bubble": (480.0, 260.0), "rx": 420.0, "ry": 200.0, "head": (1230.0, 430.0)},
    "reading": {"bubble": (1450.0, 240.0), "rx": 430.0, "ry": 190.0, "head": (920.0, 420.0)},
    "guitar": {"bubble": (1480.0, 250.0), "rx": 420.0, "ry": 190.0, "head": (1050.0, 400.0)},
    "window": {"bubble": (470.0, 240.0), "rx": 400.0, "ry": 190.0, "head": (1280.0, 430.0)},
    "coffee": {"bubble": (470.0, 240.0), "rx": 400.0, "ry": 190.0, "head": (1300.0, 420.0)},
    "hammock": {"bubble": (1280.0, 220.0), "rx": 400.0, "ry": 190.0, "head": (620.0, 580.0)},
    "fireplace": {"bubble": (760.0, 220.0), "rx": 380.0, "ry": 190.0, "head": (1280.0, 430.0)},
    "rooftop": {"bubble": (450.0, 230.0), "rx": 400.0, "ry": 190.0, "head": (960.0, 450.0)},
    "library": {"bubble": (450.0, 230.0), "rx": 400.0, "ry": 190.0, "head": (1120.0, 420.0)},
    "meditation": {"bubble": (960.0, 210.0), "rx": 400.0, "ry": 180.0, "head": (960.0, 420.0)},
}
