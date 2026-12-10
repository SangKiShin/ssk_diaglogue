#!/usr/bin/env python3
"""씬: 풀밭에 무릎 세우고 앉아 책 읽는 사람.

make_motion2.py(단일 스크립트 시절)의 씬 부분을 모듈로 옮긴 것.
지오메트리·레이어·모션 정의만 담는다. 프레임 합성·질감·인코딩은 engine.py.
계약은 engine.py 모듈 독스트링 참고.
"""
import math
import random

from PIL import Image

from engine import (W, H, catmull, stroke, hatch, fill_ink, ellipse_poly, blob,
                    Layer, smoothstep, solid)

# 캐릭터 자세: 앞으로 살짝 숙여 책을 보는 각도
P_DY = 0


def _dy(pts, d=P_DY):
    return [(x, y + d) for x, y in pts]


def rot_pts(pts, c, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa,
             c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]


BACK = _dy([(1120, 850), (1160, 720), (1150, 580), (1090, 480), (1060, 460)])
CHEST = _dy([(1000, 820), (1030, 680), (1030, 560), (1040, 500), (1050, 480)])
SHOULDER = (1060, 500)

# 머리: 책을 보는 각도로 살짝 숙임. -35°는 너무 숙여 얼굴이 가려졌다.
HEAD_C = (980, 410)
HEAD_TILT = -22.0

HAIR = rot_pts(_dy([(958, 352), (960, 324), (976, 308), (998, 302), (1020, 306), (1038, 318),
                    (1050, 336), (1054, 360), (1048, 388), (1036, 410), (1022, 426),
                    (1006, 434), (992, 428), (984, 412), (980, 392), (972, 372),
                    (962, 358), (954, 356)]), HEAD_C, HEAD_TILT)
FACE = rot_pts(_dy([(954, 346), (946, 360), (940, 372), (932, 384), (938, 392), (936, 400),
                    (940, 408), (944, 420), (954, 432), (968, 440), (982, 444)]), HEAD_C, HEAD_TILT)
NECKLINE = _dy([(1010, 450), (1030, 470)])
NECK_POLY = _dy([(980, 422), (1006, 430), (1024, 482), (994, 486)])

# 다리: 무릎을 세운 형태 (삼각형 구도)
HIP_PT = (1100, 830)
KNEE_PT = (830, 610)
FOOT_PT = (740, 870)

# 인물·책 그룹을 우하단으로 밀어 말풍선을 강조한다 (좌표 개별 수정 없이 그룹 이동)
SX, SY = 56, 40

# 생각풍선 위치 (책 읽는 캐릭터 위쪽)
BUBBLE_C = (480.0, 252.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 205.0
TRAILS = [((940, 420), 24.0), ((886, 394), 14.0), ((844, 378), 8.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ("종이 위 작은 활자 속에", "끝없는 우주가 담겨 있다")
TEXT_SIZE = 58
TEXT_DY = (-52, 54)

DESC = "풀밭에 앉아 책 읽는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_reading.mp4"
POSTER_PNG = "reading_poster.png"
POSTER_T = 12.2


# ------------------------------------------------------------- motion funcs --
def person_bob(t):
    w = smoothstep((t - 5.6) / 1.6)
    ph = 2 * math.pi * 0.30 * (t - 5.6)
    return (0.0, w * 1.15 * math.sin(ph))


def head_bob(t):
    w = smoothstep((t - 5.6) / 1.6)
    ph = 2 * math.pi * 0.30 * (t - 5.6)
    return (w * 1.2 * math.sin(2 * math.pi * 0.17 * t + 0.6),
            w * (1.15 * math.sin(ph) + 0.9 * math.sin(ph + 1.1)))


def book_bob(t):
    dx, dy = person_bob(t)
    return (dx * 0.2, dy * 0.8)  # 호흡에 맞춰 책도 미세하게 위아래로 흔들림


# 합성 순서 + 프레임 내 이동 함수 (다리는 앉은 자세라 고정)
ORDER = (("bg", None), ("legs", None), ("torso", person_bob), ("head", head_bob),
         ("arm", person_bob), ("book", book_bob))


# ------------------------------------------------------------ scene builder --
def build_scene():
    L = {}

    def new(name, **kw):
        ly = Layer(name, kw.pop("seed", abs(hash(name)) % 9999), **kw)
        L[name] = ly
        return ly

    # ---- 배경 (언덕 형태의 풀밭)
    bg = new("bg", seed=11, reveal=(0.7, 2.1), direction=(1.0, -0.2), blur=0.6)
    d = bg.d

    # 완만한 언덕 라인
    hill = catmull([(-50, 750), (400, 780), (960, 850), (1500, 820), (1950, 760)], 10)
    stroke(d, hill, value=(120, 120, 124), alpha=130, width=2.0, wob=1.5, seed=3)

    # 바닥 전체 해칭 (잔디 느낌) — 전에 교차 해칭이 바닥을 더럽게 했다.
    hatch(d, [[(0, 760), (1920, 740), (1920, 1080), (0, 1080)]], angle=15, spacing=30,
          value=(155, 155, 159), alpha=50, seed=5, dash=(10, 30, 15), width=1.4)

    # 흩뿌려진 잔디들
    rnd = random.Random(21)
    for i in range(150):
        x = rnd.uniform(10, 1910)
        y = rnd.uniform(780, 1060)
        ln = rnd.uniform(10, 30)
        angle = rnd.uniform(-1.8, -1.2)
        stroke(d, [(x, y), (x + ln * math.cos(angle), y + ln * math.sin(angle))],
               value=(100, 100, 104), alpha=rnd.randint(80, 140), width=1.5, wob=0.8,
               seed=200 + i, passes=1, step=6)

    # 멀리 있는 나무 — 전에 수관이 너무 커서 유령처럼 떠 보였다.
    # 수관을 줄이고 줄기를 수관 아래까지 길게 이어 땅에 닿게 한다.
    tree = blob(1600, 640, 88, 118, bumps=6, seed=76, amp=0.12)
    solid(bg, [tree])
    stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2, seed=77, passes=2, step=5)
    hatch(d, [tree], angle=25, spacing=13, value=(120, 120, 124), alpha=55, seed=78,
          dash=(10, 24, 10), width=1.2)
    stroke(d, [(1596, 750), (1600, 884)], value=(70, 70, 74), alpha=210, width=5.0, wob=1.0, seed=80)
    stroke(d, [(1600, 800), (1572, 762)], value=(84, 84, 88), alpha=170, width=2.2, wob=1.0, seed=81, passes=1)

    # ---- 사람 (다리 → 몸통 → 머리 → 팔)
    legs = new("legs", seed=31, reveal=(1.8, 2.7), direction=(1.0, 0.2), blur=0.5, gain=1.16)
    d = legs.d

    # 먼 쪽 다리 (살짝 보임): 무릎을 세운 두 번째 다리 윤곽만 옅게.
    FAR_LEG = [(1060, 840), (980, 800), (920, 700), (880, 640), (860, 700), (880, 840)]
    far_poly = catmull(FAR_LEG, 8)
    solid(legs, [far_poly])
    stroke(d, far_poly, value=(124, 124, 128), alpha=145, width=2.2, wob=1.6, seed=32, passes=1)

    # 가까운 다리 (무릎 굽힘) — 전에는 허벅지→무릎→발 순서가 꼬여
    # 다리 안쪽이 통째로 채워져 돛처럼 보였다. 바깥쪽은 엉덩이→무릎→
    # 발목→발, 안쪽은 발목→무릎 안쪽→엉덩이로 꺾어 무릎 아래 빈 공간을 남긴다.
    OUT_LEG = [HIP_PT, (990, 800), (880, 690), KNEE_PT, (800, 660), (760, 780), (742, 862)]
    IN_LEG = [(1090, 796), (960, 730), (872, 652), (848, 700), (800, 800), (788, 856)]
    trouser = catmull(OUT_LEG, 8) + list(reversed(catmull(IN_LEG, 8)))
    solid(legs, [trouser])
    hatch(d, [trouser], angle=70, spacing=12, value=(130, 130, 134), alpha=55, seed=39,
          dash=(16, 34, 8), width=1.5)
    stroke(d, catmull(OUT_LEG, 8), value=(42, 42, 46), alpha=222, width=3.2, wob=1.6, seed=34)
    stroke(d, catmull(IN_LEG, 8), value=(76, 76, 80), alpha=170, width=2.0, wob=1.3, seed=35, passes=1)

    # 신발 — 정강이 끝에 닿게. 전에 발이 다리에서 떨어져 있었다.
    SHOE = [(742, 862), (730, 888), (668, 896), (652, 880), (700, 858), (744, 852)]
    solid(legs, [SHOE + [SHOE[0]]])
    stroke(d, SHOE + [SHOE[0]], value=(46, 46, 50), alpha=222, width=3.0, wob=1.3, seed=41)
    fill_ink(d, [SHOE + [SHOE[0]]], angle=-24, value=(88, 88, 92), alpha=95, seed=87,
             spacing=3.6, width=2.2)

    torso = new("torso", seed=41, reveal=(2.5, 3.4), direction=(0.15, 1.0), blur=0.5, gain=1.16)
    d = torso.d
    solid(torso, [BACK + list(reversed(CHEST))])
    stroke(d, catmull(BACK, 12), value=(40, 40, 44), alpha=218, width=3.0, wob=1.9, seed=42)
    stroke(d, catmull(CHEST, 10), value=(58, 58, 62), alpha=190, width=2.3, wob=1.7, seed=43)
    hatch(d, [BACK + list(reversed(CHEST))], angle=-35, spacing=12, value=(132, 132, 136),
          alpha=55, seed=46, dash=(16, 34, 8), width=1.5)

    # 옷 주름
    stroke(d, catmull([(1090, 480), (1050, 550), (1030, 680)], 6), value=(112, 112, 116),
           alpha=110, width=1.6, wob=1.1, seed=91, passes=1)

    head = new("head", seed=51, reveal=(3.2, 3.9), direction=(0.25, 1.0), blur=0.45, gain=1.16)
    d = head.d
    HP = lambda pts: rot_pts(_dy(pts), HEAD_C, HEAD_TILT)
    solid(head, [HAIR, ellipse_poly(972, 394, 38, 50, n=24, rot=-0.2), NECK_POLY])
    stroke(d, catmull(FACE, 9), value=(40, 40, 44), alpha=225, width=3.0, wob=1.2, seed=54)
    stroke(d, [NECK_POLY[0], NECK_POLY[3]], value=(54, 54, 58), alpha=195, width=2.2, wob=1.0, seed=55)
    stroke(d, [NECK_POLY[1], NECK_POLY[2]], value=(54, 54, 58), alpha=195, width=2.2, wob=1.0, seed=56)
    fill_ink(d, [HAIR], angle=72, value=(58, 58, 62), alpha=120, seed=61, spacing=3.0, width=2.4)
    fill_ink(d, [HAIR], angle=12, value=(72, 72, 76), alpha=55, seed=62, spacing=4.4, width=2.0)
    stroke(d, HAIR + [HAIR[0]], value=(40, 40, 44), alpha=225, width=3.0, wob=1.3, seed=52)
    # 눈 (아래를 향해 감은 형태)
    stroke(d, HP([(950, 380), (965, 385), (975, 380)]), value=(48, 48, 52), alpha=215,
           width=2.3, wob=0.7, seed=58)
    stroke(d, catmull(NECKLINE, 6), value=(54, 54, 58), alpha=195, width=2.2, wob=1.0, seed=55)

    arm = new("arm", seed=71, reveal=(3.8, 4.5), direction=(0.6, 0.8), blur=0.5, gain=1.20)
    d = arm.d
    # 팔: 무릎 쪽으로 뻗어 책을 잡음
    UP_OUT = [SHOULDER, (1040, 560), (1020, 620)]
    UP_IN = [(1020, 500), (1000, 560), (990, 610)]
    FO_OUT = [(1020, 620), (970, 650), (910, 670)]
    FO_IN = [(990, 610), (950, 630), (890, 650)]

    sleeve = catmull(UP_OUT, 8) + list(reversed(catmull(UP_IN, 8)))
    fore = catmull(FO_OUT, 8) + list(reversed(catmull(FO_IN, 8)))
    solid(arm, [sleeve, fore])

    hatch(d, [sleeve], angle=-45, spacing=11, value=(132, 132, 136), alpha=55, seed=74,
          dash=(14, 32, 8), width=1.4)
    hatch(d, [fore], angle=-20, spacing=11, value=(134, 134, 138), alpha=50, seed=78,
          dash=(12, 30, 8), width=1.3)

    stroke(d, catmull(UP_OUT, 8), value=(44, 44, 48), alpha=215, width=2.8, wob=1.5, seed=72)
    stroke(d, catmull(UP_IN, 8), value=(78, 78, 82), alpha=160, width=1.9, wob=1.3, seed=73, passes=1)
    stroke(d, catmull(FO_OUT, 8), value=(42, 42, 46), alpha=215, width=2.6, wob=1.4, seed=76)
    stroke(d, catmull(FO_IN, 8), value=(84, 84, 88), alpha=150, width=1.8, wob=1.2, seed=77, passes=1)

    # 손 — 책 아래쪽을 잡는 손. 전에 손이 점처럼 작아 팔이 허공에 닿았다.
    hand_poly = [(918, 668), (892, 652), (866, 660), (862, 682), (884, 694), (912, 690)]
    solid(arm, [hand_poly])
    stroke(d, hand_poly + [hand_poly[0]], value=(40, 40, 44), alpha=215, width=2.5, wob=1.0, seed=79)

    # ---- 책 (무릎 위에 펼쳐진 상태)
    book = new("book", seed=80, reveal=(4.0, 4.8), direction=(0.0, -1.0), blur=0.4, gain=1.1)
    d = book.d

    # 책 — 펼쳐진 책. 전에 두 페이지가 따로 노는 마름모처럼 보였다.
    # 척추를 공유하는 두 페이지로 다시 그린다. 손이 아래쪽을 잡는다.
    SPINE = [(822, 638), (800, 732)]
    L_PAGE = [(822, 638), (702, 612), (686, 694), (800, 732)]
    R_PAGE = [(822, 638), (942, 618), (956, 696), (800, 732)]
    solid(book, [L_PAGE, R_PAGE])

    # 책 외곽선
    stroke(d, L_PAGE + [L_PAGE[0]], value=(30, 30, 35), alpha=230, width=2.5, wob=0.8, seed=83)
    stroke(d, R_PAGE + [R_PAGE[0]], value=(30, 30, 35), alpha=230, width=2.5, wob=0.8, seed=84)
    stroke(d, SPINE, value=(50, 50, 55), alpha=200, width=2.0, wob=0.5, seed=85)

    # 책 안의 글자: 빽빽한 해칭 대신 짧은 가로줄 4줄씩.
    for yy, xx0, xx1 in ((650, 722, 800), (668, 718, 796), (686, 714, 792), (704, 710, 788)):
        stroke(d, [(xx0, yy), (xx1, yy - 4)], value=(100, 100, 105), alpha=150, width=1.4,
               wob=0.4, seed=yy, passes=1, step=4)
    for yy, xx0, xx1 in ((648, 838, 918), (666, 842, 922), (684, 846, 926), (702, 850, 930)):
        stroke(d, [(xx0, yy), (xx1, yy - 4)], value=(100, 100, 105), alpha=150, width=1.4,
               wob=0.4, seed=yy + 100, passes=1, step=4)

    # ---- 생각풍선 꼬리 + 구름
    for i, (c, r) in enumerate(TRAILS):
        ly = new("trail%d" % i, seed=81 + i)
        q = ellipse_poly(c[0], c[1], r, r * 0.94, n=22, rot=0.3 * i)
        stroke(ly.d, q + [q[0]], value=(48, 48, 52), alpha=200, width=2.2, wob=1.0,
               seed=81 + i, passes=2)

    cloud = new("cloud", seed=91, blur=0.5)
    q = blob(BUBBLE_C[0], BUBBLE_C[1], BUBBLE_RX, BUBBLE_RY, bumps=9, seed=92)
    stroke(cloud.d, q + [q[0]], value=(40, 40, 44), alpha=222, width=3.4, wob=1.6,
           seed=93, passes=2, skip=0.03, step=6)
    q2 = blob(BUBBLE_C[0], BUBBLE_C[1] + 4, BUBBLE_RX * 0.985, BUBBLE_RY * 0.985,
              bumps=9, seed=92)
    stroke(cloud.d, q2 + [q2[0]], value=(120, 120, 124), alpha=110, width=1.8, wob=1.4,
           seed=94, passes=1, skip=0.12, step=6)

    # 인물·책 그룹을 (SX, SY)만큼 우하단으로 이동 (좌표 개별 수정 없이 그룹 이동)
    if SX or SY:
        for name in ("legs", "torso", "head", "arm", "book"):
            L[name].move(SX, SY)

    for ly in L.values():
        ly.prep()
    return L
