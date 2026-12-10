#!/usr/bin/env python3
"""81~90번 맞춤 빌더 (통합 전 임시 모듈 — pose_lib.py / gen_scenes.py /
scene_*.py는 건드리지 않는다. 통합은 코디네이터가 한다).

규약: 각 빌더는 (bubble_c, rx, ry, trails, seed)를 받아 L을 반환한다.
인물은 표준 좌표로 그린 뒤 _custom_finish가 (dx, dy)만큼 옮긴다.
배경·가구(prop 레이어)는 절대좌표 그대로. `from pose_lib import ...` 금지 —
pose_lib이 이 모듈을 import할 때 순환 참조가 되므로 `import pose_lib as _P`
하나만 쓰고 헬퍼는 _P.속성으로 참조한다.
"""
import pose_lib as _P


def _build_phone(bubble_c, rx, ry, trails, seed):
    # 81번: 왼쪽에 서서 휴대폰을 귀에 대고 통화. 오른팔을 위로 든다(up).
    # 오른쪽 벽에는 큰 책장, 왼쪽 벽에는 작은 풍경 액자, 발밑 러그.
    # template(서서 정면 forward + phone)과 다르게 팔을 귀까지 올리고
    # 인물을 왼쪽으로 옮겼다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 왼쪽 벽 풍경 액자.
    pic = [(120, 280), (320, 280), (320, 480), (120, 480)]
    _P._rect_solid(bg, pic, seed + 2)
    _P.stroke(d, [(140, 420), (300, 420)], value=(100, 100, 104), alpha=140, width=1.6, wob=0.8, seed=seed + 3, passes=1)
    _P.stroke(d, [(160, 420), (210, 360), (260, 420)], value=(90, 90, 94), alpha=160, width=1.8, wob=0.8, seed=seed + 4, passes=1)
    sun = _P.ellipse_poly(265, 330, 16, 16, n=18)
    _P.stroke(d, sun + [sun[0]], value=(90, 90, 94), alpha=160, width=1.8, wob=0.8, seed=seed + 5, passes=1)
    # 오른쪽 큰 책장 (말풍선 아래쪽에만: 상단 y 480).
    _P._rect_solid(prop, [(1450, 480), (1800, 480), (1800, 900), (1450, 900)], seed + 10)
    for sy in (620, 760):
        _P.stroke(prop.d, [(1460, sy), (1790, sy)], value=(70, 70, 74), alpha=180, width=2.0, wob=0.8, seed=seed + sy, passes=1)
    import random as _rnd
    _rr = _rnd.Random(81)
    for sy in (620, 760, 900):
        bx = 1470
        while bx < 1780:
            bw = _rr.randint(18, 34)
            bh = _rr.randint(55, 105)
            _P.stroke(prop.d, [(bx, sy), (bx, sy - bh)], value=(60, 60, 64), alpha=180, width=1.8, wob=0.5, seed=seed + bx + sy, passes=1)
            bx += bw
    # 발밑 러그.
    rug = _P.ellipse_poly(700, 950, 300, 18, n=28)
    _P.stroke(d, rug + [rug[0]], value=(120, 120, 124), alpha=80, width=1.6, wob=1.0, seed=seed + 20, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "up", (1000, 336), -11.0, seed,
                      handprop_kind="phone", hand=_P.HAND_POS["up"])
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -300, 0)


def _build_letter(bubble_c, rx, ry, trails, seed):
    # 82번: 왼쪽에 앉아 편지를 읽는다. 등받이 있는 벤치 + 왼쪽 바닥 화분 +
    # 오른쪽 협탁 위 편지 더미와 봉투. diary(침대+스탠드)와 다르게 벤치·화분·
    # 협탁 구성, 머리를 살짝 숙여 읽는 자세.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 벤치: 좌판 + 등받이 + 다리.
    _P._rect_solid(prop, [(540, 706), (1020, 706), (1020, 742), (540, 742)], seed + 10)
    _P._rect_solid(prop, [(940, 500), (1020, 500), (1020, 706), (940, 706)], seed + 11)
    for lx in (600, 960):
        _P.stroke(prop.d, [(lx, 742), (lx, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + lx)
    # 왼쪽 바닥 화분: 뾰족한 잎 3장.
    pot = [(180, 800), (300, 800), (285, 900), (195, 900)]
    _P.solid(prop, [pot])
    _P.stroke(prop.d, pot + [pot[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.2, seed=seed + 12)
    for (lx, ly_, r, lry, lean) in ((215, 730, 30, 70, -18), (240, 700, 34, 85, 4), (268, 735, 28, 62, 20)):
        pts = [(lx, ly_ + lry), (lx + r, ly_ + lry * 0.15), (lx + lean, ly_ - lry), (lx - r, ly_ + lry * 0.15)]
        leaf = _P.catmull(pts + [pts[0]], 10)
        _P.solid(prop, [leaf])
        _P.stroke(prop.d, leaf + [leaf[0]], value=(70, 70, 74), alpha=180, width=2.2, wob=1.0, seed=seed + lx)
        _P.stroke(prop.d, [(lx, ly_ + 70), (240, 800)], value=(80, 80, 84), alpha=150, width=1.8, wob=0.8, seed=seed + lx + 1, passes=1)
    # 오른쪽 협탁 + 편지 더미 + 봉투.
    _P._rect_solid(prop, [(1250, 700), (1550, 700), (1550, 730), (1250, 730)], seed + 14)
    for lx in (1300, 1500):
        _P.stroke(prop.d, [(lx, 730), (lx, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + lx)
    stack = [(1300, 650), (1420, 650), (1420, 700), (1300, 700)]
    _P.stroke(prop.d, stack + [stack[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + 15, passes=1)
    _P.stroke(prop.d, [(1312, 668), (1408, 668)], value=(110, 110, 114), alpha=130, width=1.4, wob=0.5, seed=seed + 16, passes=1, step=4)
    env = [(1440, 650), (1540, 650), (1540, 700), (1440, 700)]
    _P.solid(prop, [env])
    _P.stroke(prop.d, env + [env[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + 17)
    _P.stroke(prop.d, [(1440, 650), (1490, 682), (1540, 650)], value=(80, 80, 84), alpha=170, width=1.8, wob=0.6, seed=seed + 18, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -18.0, seed,
                      handprop_kind="letter", hand=_P.HAND_POS["forward"])
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -250, 0)


def _build_gift(bubble_c, rx, ry, trails, seed):
    # 83번: 오른쪽에 서서 큰 선물 상자를 두 손으로 앞으로 내민다.
    # 상자는 front 레이어에 크게 직접 그린다(손잡이 소품은 작다).
    # 왼쪽 바닥에는 선물 더미 3개 + 발밑 러그.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 왼쪽 선물 더미.
    _P._rect_solid(prop, [(220, 740), (420, 740), (420, 900), (220, 900)], seed + 10)
    _P.stroke(prop.d, [(320, 740), (320, 900)], value=(80, 80, 84), alpha=170, width=2.0, wob=0.6, seed=seed + 11, passes=1)
    _P._rect_solid(prop, [(250, 650), (390, 650), (390, 740), (250, 740)], seed + 12)
    _P.stroke(prop.d, [(320, 650), (320, 740)], value=(80, 80, 84), alpha=170, width=2.0, wob=0.6, seed=seed + 13, passes=1)
    bow1 = _P.ellipse_poly(320, 640, 24, 12, n=16)
    _P.stroke(prop.d, bow1 + [bow1[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.6, seed=seed + 14, passes=1)
    _P._rect_solid(prop, [(450, 800), (560, 800), (560, 900), (450, 900)], seed + 15)
    # 발밑 러그.
    rug = _P.ellipse_poly(1300, 950, 320, 18, n=28)
    _P.stroke(d, rug + [rug[0]], value=(120, 120, 124), alpha=80, width=1.6, wob=1.0, seed=seed + 16, passes=1)
    # 앞으로 내민 큰 선물 상자 (front, 인물과 함께 이동).
    box = [(780, 520), (970, 520), (970, 700), (780, 700)]
    _P.solid(front, [box])
    _P.hatch(front.d, [box], angle=-40, spacing=12, value=(132, 132, 136), alpha=50, seed=seed + 17,
             dash=(16, 34, 8), width=1.5)
    _P.stroke(front.d, box + [box[0]], value=(44, 44, 48), alpha=220, width=2.8, wob=1.0, seed=seed + 18)
    _P.stroke(front.d, [(875, 520), (875, 700)], value=(70, 70, 74), alpha=180, width=2.0, wob=0.6, seed=seed + 19, passes=1)
    _P.stroke(front.d, [(780, 610), (970, 610)], value=(70, 70, 74), alpha=180, width=2.0, wob=0.6, seed=seed + 20, passes=1)
    for (bcx, bcy) in ((848, 508), (902, 508)):
        loop = _P.ellipse_poly(bcx, bcy, 28, 14, n=16)
        _P.stroke(front.d, loop + [loop[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + bcx, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 300, 0)


def _build_party(bubble_c, rx, ry, trails, seed):
    # 84번: 왼쪽에 서서 잔을 높이 들어 건배. 오른쪽 긴 파티 테이블 위에
    # 2단 케이크(촛불 3개) + 샴페인 잔 3개, 공중에 색종이 조각.
    # template(탁자 앞 forward + cup)과 다르게 잔을 든 팔을 위로 올렸다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 긴 파티 테이블.
    _P._rect_solid(prop, [(1000, 720), (1750, 720), (1750, 760), (1000, 760)], seed + 10)
    _P.hatch(prop.d, [[(1000, 760), (1750, 760), (1750, 900), (1000, 900)]], angle=-40, spacing=12,
             value=(132, 132, 136), alpha=45, seed=seed + 11, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, [(1000, 760), (1750, 760)], value=(70, 70, 74), alpha=170, width=2.0, wob=0.8, seed=seed + 12, passes=1)
    for lx in (1080, 1670):
        _P.stroke(prop.d, [(lx, 760), (lx, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + lx)
    # 2단 케이크 + 촛불.
    _P._rect_solid(prop, [(1300, 640), (1500, 640), (1500, 720), (1300, 720)], seed + 14)
    _P._rect_solid(prop, [(1340, 580), (1460, 580), (1460, 640), (1340, 640)], seed + 15)
    for cx in (1370, 1400, 1430):
        _P.stroke(prop.d, [(cx, 580), (cx, 548)], value=(50, 50, 54), alpha=210, width=2.2, wob=0.6, seed=seed + cx)
        fl = _P.ellipse_poly(cx, 536, 7, 12, n=14)
        _P.stroke(prop.d, fl + [fl[0]], value=(60, 60, 64), alpha=190, width=1.8, wob=0.6, seed=seed + cx + 1, passes=1)
    # 샴페인 잔 3개.
    for (gx, gy) in ((1100, 660), (1600, 660), (1680, 665)):
        bowl = [(gx - 16, gy), (gx + 16, gy), (gx + 8, gy + 34), (gx - 8, gy + 34)]
        _P.solid(prop, [bowl])
        _P.stroke(prop.d, bowl + [bowl[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + gx)
        _P.stroke(prop.d, [(gx, gy + 34), (gx, gy + 56)], value=(50, 50, 54), alpha=200, width=2.0, wob=0.6, seed=seed + gx + 1, passes=1)
        _P.stroke(prop.d, [(gx - 14, gy + 56), (gx + 14, gy + 56)], value=(50, 50, 54), alpha=200, width=2.0, wob=0.6, seed=seed + gx + 2, passes=1)
    # 색종이 조각 (말풍선 아래쪽에만).
    import random as _rnd2
    _rr2 = _rnd2.Random(84)
    for _i in range(14):
        cx = _rr2.uniform(1050, 1750)
        cy = _rr2.uniform(420, 620)
        _P.stroke(prop.d, [(cx, cy), (cx + 12, cy + 5)], value=(90, 90, 94), alpha=140, width=1.6, wob=0.5, seed=seed + 30 + _i, passes=1, step=4)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "up", (1000, 336), -11.0, seed,
                      handprop_kind="cup", hand=_P.HAND_POS["up"])
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -350, 0)


def _build_album(bubble_c, rx, ry, trails, seed):
    # 85번: 오른쪽 안락의자에 앉아 앨범을 본다. 왼쪽 협탁 위 앨범 더미 +
    # 세워 둔 작은 액자, 발밑 러그. letter(벤치+편지)와 좌우가 뒤집힌
    # 배치이고 의자도 안락의자로 다르다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 안락의자: 넓은 좌판 + 등받이 + 다리 + 쿠션선.
    _P._rect_solid(prop, [(1040, 706), (1500, 706), (1500, 742), (1040, 742)], seed + 10)
    _P._rect_solid(prop, [(1430, 500), (1500, 500), (1500, 706), (1430, 706)], seed + 11)
    for lx in (1100, 1440):
        _P.stroke(prop.d, [(lx, 742), (lx, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + lx)
    _P.stroke(prop.d, [(1080, 720), (1460, 720)], value=(100, 100, 104), alpha=130, width=1.5, wob=0.6, seed=seed + 12, passes=1)
    # 발밑 러그.
    rug = _P.ellipse_poly(1270, 950, 320, 18, n=28)
    _P.stroke(d, rug + [rug[0]], value=(120, 120, 124), alpha=80, width=1.6, wob=1.0, seed=seed + 13, passes=1)
    # 왼쪽 협탁 + 앨범 더미 + 세워 둔 작은 액자.
    _P._rect_solid(prop, [(250, 700), (550, 700), (550, 730), (250, 730)], seed + 14)
    for lx in (300, 500):
        _P.stroke(prop.d, [(lx, 730), (lx, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + lx)
    alb1 = [(280, 650), (430, 650), (430, 700), (280, 700)]
    _P.solid(prop, [alb1])
    _P.stroke(prop.d, alb1 + [alb1[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + 15)
    alb2 = [(295, 615), (415, 615), (415, 650), (295, 650)]
    _P.solid(prop, [alb2])
    _P.stroke(prop.d, alb2 + [alb2[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + 16)
    fr = [(460, 600), (540, 600), (540, 700), (460, 700)]
    _P.solid(prop, [fr])
    _P.stroke(prop.d, fr + [fr[0]], value=(46, 46, 50), alpha=215, width=2.4, wob=0.8, seed=seed + 17)
    inner = [(472, 612), (528, 612), (528, 688), (472, 688)]
    _P.stroke(prop.d, inner + [inner[0]], value=(90, 90, 94), alpha=160, width=1.6, wob=0.6, seed=seed + 18, passes=1)
    fhead = _P.ellipse_poly(500, 640, 11, 12, n=14)
    _P.stroke(prop.d, fhead + [fhead[0]], value=(70, 70, 74), alpha=180, width=1.8, wob=0.6, seed=seed + 19, passes=1)
    _P.stroke(prop.d, [(484, 668), (516, 668)], value=(80, 80, 84), alpha=160, width=1.6, wob=0.6, seed=seed + 20, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -11.0, seed,
                      handprop_kind="album", hand=_P.HAND_POS["forward"])
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 250, 0)


def _build_friend_wait(bubble_c, rx, ry, trails, seed):
    # 86번: 오른쪽에 서서 카페 입구 앞에서 친구를 기다린다. 손목시계를 본다.
    # 왼쪽에 어닝 + 유리문 카페 전면, 문과 인물 사이에 A형 입간판.
    # template(도시 배경 + down)과 다르게 카페 전면이 배경이다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P.draw_bg(bg, "city", seed, (300, 0))
    # 어닝.
    awn = [(150, 420), (760, 420), (730, 490), (180, 490)]
    _P.solid(bg, [awn])
    _P.stroke(d, awn + [awn[0]], value=(46, 46, 50), alpha=220, width=2.8, wob=1.0, seed=seed + 2)
    for lx in (300, 450, 600):
        _P.stroke(d, [(lx, 420), (lx - 6, 490)], value=(80, 80, 84), alpha=160, width=1.8, wob=0.6, seed=seed + lx, passes=1)
    # 유리문: 유리(solid로 뒤 건물 가림) + 가운데 바 + 컵 그림 + 손잡이.
    glass = [(200, 510), (710, 510), (710, 900), (200, 900)]
    _P.solid(prop, [glass])
    _P.stroke(prop.d, glass + [glass[0]], value=(46, 46, 50), alpha=220, width=3.0, wob=1.0, seed=seed + 10)
    _P.stroke(prop.d, [(200, 670), (710, 670)], value=(90, 90, 94), alpha=150, width=1.8, wob=0.8, seed=seed + 11, passes=1)
    cup = [(420, 600), (480, 600), (472, 660), (428, 660)]
    _P.solid(prop, [cup])
    _P.stroke(prop.d, cup + [cup[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 12)
    _P.stroke(prop.d, [(480, 616), (502, 626), (496, 646)], value=(50, 50, 54), alpha=200, width=2.0, wob=0.6, seed=seed + 13, passes=1)
    _P.stroke(prop.d, _P.catmull([(440, 588), (434, 572), (442, 558)], 6),
              value=(120, 120, 124), alpha=130, width=1.6, wob=0.8, seed=seed + 14, passes=1)
    knob = _P.ellipse_poly(680, 720, 9, 9, n=14)
    _P.stroke(prop.d, knob + [knob[0]], value=(60, 60, 64), alpha=200, width=2.0, wob=0.5, seed=seed + 15, passes=1)
    # A형 입간판.
    board = [(860, 700), (960, 700), (990, 900), (830, 900)]
    _P.solid(prop, [board])
    _P.stroke(prop.d, board + [board[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + 16)
    bcup = [(895, 760), (935, 760), (930, 800), (900, 800)]
    _P.stroke(prop.d, bcup + [bcup[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 17, passes=1)
    _P.stroke(prop.d, [(870, 830), (950, 830)], value=(100, 100, 104), alpha=140, width=1.4, wob=0.5, seed=seed + 18, passes=1, step=4)
    _P.stroke(prop.d, [(870, 856), (950, 856)], value=(100, 100, 104), alpha=140, width=1.4, wob=0.5, seed=seed + 19, passes=1, step=4)
    # 손목시계 (front, 손목에 닿게).
    watch = _P.ellipse_poly(1000, 712, 13, 13, n=16)
    _P.stroke(front.d, watch + [watch[0]], value=(50, 50, 54), alpha=215, width=2.4, wob=0.6, seed=seed + 20, passes=1)
    _P.stroke(front.d, [(1000, 699), (1000, 690)], value=(50, 50, 54), alpha=200, width=2.2, wob=0.5, seed=seed + 21, passes=1)
    _P.stroke(front.d, [(1000, 725), (1000, 734)], value=(50, 50, 54), alpha=200, width=2.2, wob=0.5, seed=seed + 22, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1000, 336), -18.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 300, 0)


def _build_goodbye(bubble_c, rx, ry, trails, seed):
    # 87번: 오른쪽 역 플랫폼에서 손을 흔들며 배웅. 왼쪽에 창문 3개짜리
    # 기차 + 바퀴, 오른쪽에 역 간판 기둥. template(도시 + up)과 다르게
    # 기차가 배경 전면을 차지한다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P.draw_bg(bg, "city", seed, (300, 0))
    # 기차 몸통.
    _P._rect_solid(prop, [(80, 520), (950, 520), (950, 780), (80, 780)], seed + 10)
    _P.hatch(prop.d, [[(80, 520), (950, 520), (950, 780), (80, 780)]], angle=-40, spacing=14,
             value=(132, 132, 136), alpha=45, seed=seed + 11, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, [(80, 700), (950, 700)], value=(90, 90, 94), alpha=150, width=1.8, wob=0.8, seed=seed + 12, passes=1)
    for (wx0, wx1) in ((150, 300), (380, 530), (610, 760)):
        win = [(wx0, 580), (wx1, 580), (wx1, 660), (wx0, 660)]
        _P.stroke(prop.d, win + [win[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=0.8, seed=seed + wx0, passes=1)
    door = [(830, 580), (920, 580), (920, 780), (830, 780)]
    _P.stroke(prop.d, door + [door[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=0.8, seed=seed + 13, passes=1)
    for (wx, wy) in ((250, 800), (700, 800)):
        wh = _P.ellipse_poly(wx, wy, 28, 28, n=24)
        _P.stroke(prop.d, wh + [wh[0]], value=(50, 50, 54), alpha=210, width=2.6, wob=0.8, seed=seed + wx)
    # 역 간판 기둥 + 팻말(작은 기차 그림).
    _P.stroke(prop.d, [(1670, 450), (1670, 900)], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + 20)
    _P._rect_solid(prop, [(1580, 330), (1760, 330), (1760, 430), (1580, 430)], seed + 21)
    _P.stroke(prop.d, [(1620, 370), (1720, 370), (1720, 400), (1620, 400), (1620, 370)],
              value=(60, 60, 64), alpha=190, width=2.0, wob=0.6, seed=seed + 22, passes=1)
    _P.stroke(prop.d, [(1670, 370), (1670, 400)], value=(80, 80, 84), alpha=160, width=1.6, wob=0.5, seed=seed + 23, passes=1)
    _P.stroke(prop.d, [(1640, 408), (1640, 414)], value=(60, 60, 64), alpha=190, width=1.8, wob=0.5, seed=seed + 24, passes=1)
    _P.stroke(prop.d, [(1700, 408), (1700, 414)], value=(60, 60, 64), alpha=190, width=1.8, wob=0.5, seed=seed + 25, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "up", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 300, 0)


def _build_reunion(bubble_c, rx, ry, trails, seed):
    # 88번: 오른쪽에 서서 도착 게이트 쪽(왼쪽)을 가리킨다.
    # 왼쪽에 슬라이딩 게이트 문 + 문 안 실루엣 3명, 오른쪽 벽에 도착 안내판,
    # 바닥에 여행 가방. template(도시 + down)과 다르게 실내 공항이다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 게이트 문: 헤더 + 틀 + 패널선 + 문 안 사람들(옅은 실루엣).
    # 말풍선 하단과 안 겹치게 문을 아래로 내렸다(헤더 y 470~).
    _P._rect_solid(prop, [(150, 470), (900, 470), (900, 510), (150, 510)], seed + 10)
    gate = [(150, 510), (900, 510), (900, 900), (150, 900)]
    _P.solid(prop, [gate])
    _P.stroke(prop.d, gate + [gate[0]], value=(46, 46, 50), alpha=220, width=3.0, wob=1.0, seed=seed + 11)
    for lx in (350, 550, 750):
        _P.stroke(prop.d, [(lx, 510), (lx, 900)], value=(70, 70, 74), alpha=180, width=2.0, wob=0.8, seed=seed + lx, passes=1)
    for (px, py) in ((280, 720), (480, 710), (680, 730)):
        ph = _P.ellipse_poly(px, py, 22, 24, n=18)
        _P.stroke(prop.d, ph + [ph[0]], value=(100, 100, 104), alpha=150, width=2.0, wob=0.8, seed=seed + px, passes=1)
        _P.stroke(prop.d, _P.catmull([(px - 34, py + 90), (px - 20, py + 46), (px + 20, py + 46), (px + 34, py + 90)], 8),
                  value=(100, 100, 104), alpha=150, width=2.0, wob=0.8, seed=seed + px + 1, passes=1)
    # 오른쪽 도착 안내판 + 작은 비행기 그림.
    _P._rect_solid(prop, [(1450, 300), (1800, 300), (1800, 560), (1450, 560)], seed + 14)
    for yy in (380, 440, 500):
        _P.stroke(prop.d, [(1480, yy), (1770, yy)], value=(100, 100, 104), alpha=140, width=1.5, wob=0.5, seed=seed + yy, passes=1, step=5)
    fus = _P.ellipse_poly(1560, 340, 34, 10, n=18, rot=0.15)
    _P.stroke(prop.d, fus + [fus[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=0.6, seed=seed + 15, passes=1)
    _P.stroke(prop.d, [(1540, 336), (1500, 322)], value=(70, 70, 74), alpha=180, width=2.0, wob=0.6, seed=seed + 16, passes=1)
    _P.stroke(prop.d, [(1580, 344), (1560, 358)], value=(70, 70, 74), alpha=180, width=2.0, wob=0.6, seed=seed + 17, passes=1)
    # 여행 가방.
    _P._rect_solid(prop, [(1560, 770), (1700, 770), (1700, 900), (1560, 900)], seed + 18)
    _P.stroke(prop.d, [(1600, 770), (1600, 740), (1660, 740), (1660, 770)],
              value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 19, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 300, 0)


def _build_frame(bubble_c, rx, ry, trails, seed):
    # 89번: 왼쪽에 서서 가족사진이 든 큰 액자를 앞으로 내민다.
    # 액자는 front 레이어에 크게 직접 그린다(안에 4명 실루엣 + 지평선).
    # 오른쪽에 서랍장 + 작은 액자 2개 + 꽃병.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 서랍장 + 서랍선 + 손잡이.
    _P._rect_solid(prop, [(1150, 720), (1750, 720), (1750, 900), (1150, 900)], seed + 10)
    _P._rect_solid(prop, [(1130, 700), (1770, 700), (1770, 720), (1130, 720)], seed + 11)
    _P.stroke(prop.d, [(1150, 790), (1750, 790)], value=(90, 90, 94), alpha=150, width=1.8, wob=0.8, seed=seed + 12, passes=1)
    for lx in (1350, 1550):
        _P.stroke(prop.d, [(lx, 720), (lx, 900)], value=(90, 90, 94), alpha=140, width=1.6, wob=0.8, seed=seed + lx, passes=1)
    for (kx, ky) in ((1250, 755), (1450, 755), (1650, 755), (1250, 845), (1450, 845), (1650, 845)):
        knob = _P.ellipse_poly(kx, ky, 6, 6, n=12)
        _P.stroke(prop.d, knob + [knob[0]], value=(80, 80, 84), alpha=170, width=1.6, wob=0.5, seed=seed + kx + ky, passes=1)
    # 서랍장 위 작은 액자 2개 + 꽃병.
    for (fx0, fx1, fy0, fy1) in ((1250, 1360, 600, 700), (1420, 1510, 620, 700)):
        fr = [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)]
        _P.solid(prop, [fr])
        _P.stroke(prop.d, fr + [fr[0]], value=(48, 48, 52), alpha=215, width=2.4, wob=0.8, seed=seed + fx0)
        inner = [(fx0 + 10, fy0 + 10), (fx1 - 10, fy0 + 10), (fx1 - 10, fy1 - 10), (fx0 + 10, fy1 - 10)]
        _P.stroke(prop.d, inner + [inner[0]], value=(90, 90, 94), alpha=160, width=1.6, wob=0.6, seed=seed + fx0 + 1, passes=1)
    vase = [(1600, 620), (1680, 620), (1670, 700), (1610, 700)]
    _P.solid(prop, [vase])
    _P.stroke(prop.d, vase + [vase[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 20)
    for (sx, sy, ex, ey) in ((1620, 620, 1600, 560), (1640, 620, 1640, 550), (1660, 620, 1680, 565)):
        _P.stroke(prop.d, [(sx, sy), (ex, ey)], value=(70, 70, 74), alpha=180, width=1.8, wob=0.8, seed=seed + ex, passes=1)
        fl = _P.ellipse_poly(ex, ey - 8, 9, 9, n=12)
        _P.stroke(prop.d, fl + [fl[0]], value=(70, 70, 74), alpha=180, width=1.8, wob=0.6, seed=seed + ey, passes=1)
    # 앞으로 내민 큰 가족사진 액자 (front, 인물과 함께 이동).
    big = [(720, 480), (1050, 480), (1050, 740), (720, 740)]
    _P.solid(front, [big])
    _P.stroke(front.d, big + [big[0]], value=(44, 44, 48), alpha=220, width=3.0, wob=1.0, seed=seed + 22)
    inner = [(760, 520), (1010, 520), (1010, 700), (760, 700)]
    _P.stroke(front.d, inner + [inner[0]], value=(80, 80, 84), alpha=180, width=2.0, wob=0.8, seed=seed + 23, passes=1)
    _P.stroke(front.d, [(770, 640), (1000, 640)], value=(110, 110, 114), alpha=130, width=1.5, wob=0.6, seed=seed + 24, passes=1)
    for (hx, hy, hr) in ((810, 585, 18), (875, 575, 20), (935, 585, 18), (985, 592, 15)):
        fhd = _P.ellipse_poly(hx, hy, hr, hr + 2, n=18)
        _P.stroke(front.d, fhd + [fhd[0]], value=(60, 60, 64), alpha=200, width=2.0, wob=0.8, seed=seed + hx, passes=1)
        _P.stroke(front.d, _P.catmull([(hx - hr - 4, hy + 52), (hx - hr, hy + 26), (hx + hr, hy + 26), (hx + hr + 4, hy + 52)], 8),
                  value=(70, 70, 74), alpha=180, width=1.8, wob=0.8, seed=seed + hx + 1, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -250, 0)


def _build_cat(bubble_c, rx, ry, trails, seed):
    # 90번: 무릎 세우고 앉은 사람 옆에 고양이가 앉아 있다.
    # pose_lib draw_prop cat의 옆모습 앉은 고양이 아이디어를 재활용하되
    # 사람을 오른쪽(dx=+150)에 두고 고양이를 왼쪽에 사람을 향하게(오른쪽을
    # 보게) 새로 그렸다 — template(사람 왼쪽·고양이 오른쪽)과 좌우 반대.
    # 고양이 머리가 사람 무릎에 닿고, 손이 고양이 쪽으로 뻗는다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 러그.
    rug = _P.ellipse_poly(1000, 950, 420, 18, n=28)
    _P.stroke(d, rug + [rug[0]], value=(120, 120, 124), alpha=80, width=1.6, wob=1.0, seed=seed + 2, passes=1)
    # 고양이 밥그릇 + 사료.
    bowl = [(620, 860), (740, 860), (730, 900), (630, 900)]
    _P.solid(prop, [bowl])
    _P.stroke(prop.d, bowl + [bowl[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 10)
    for (kx, ky) in ((660, 872), (682, 868), (704, 874)):
        dot = _P.ellipse_poly(kx, ky, 5, 4, n=10)
        _P.stroke(prop.d, dot + [dot[0]], value=(80, 80, 84), alpha=170, width=1.5, wob=0.5, seed=seed + kx, passes=1)
    # 털실 공 (오른쪽 바닥).
    yarn = _P.ellipse_poly(1400, 862, 30, 28, n=22)
    _P.solid(prop, [yarn])
    _P.stroke(prop.d, yarn + [yarn[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 12)
    _P.stroke(prop.d, _P.catmull([(1400, 888), (1450, 884), (1490, 892), (1530, 884)], 8),
              value=(80, 80, 84), alpha=160, width=1.8, wob=0.8, seed=seed + 13, passes=1)
    # 고양이: 옆모습으로 앉아 오른쪽(사람)을 본다.
    # front 레이어에 그려 다리 앞에 보이게 한다 — prop에 그리면 다리에
    # 가려 몸통이 반쯤 숨었다. front 좌표는 절대좌표에서 x -150.
    body = [(630, 900), (626, 800), (642, 748), (670, 726), (720, 722),
            (770, 748), (796, 800), (802, 900)]
    ear_l = [(730, 668), (720, 622), (758, 652)]
    ear_r = [(778, 652), (796, 618), (814, 660)]
    chead = _P.ellipse_poly(755, 692, 52, 46, n=24)
    _P.solid(front, [body, chead, ear_l, ear_r])
    _P.hatch(front.d, [body], angle=-40, spacing=12, value=(130, 130, 134), alpha=50,
             seed=seed + 14, dash=(16, 34, 8), width=1.5)
    _P.stroke(front.d, _P.catmull(body, 8), value=(48, 48, 52), alpha=215, width=2.6, wob=1.2, seed=seed + 15)
    _P.stroke(front.d, chead + [chead[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + 16)
    _P.stroke(front.d, ear_l + [ear_l[0]], value=(48, 48, 52), alpha=210, width=2.4, wob=0.8, seed=seed + 17)
    _P.stroke(front.d, ear_r + [ear_r[0]], value=(48, 48, 52), alpha=210, width=2.4, wob=0.8, seed=seed + 18)
    # 눈·코·수염 (오른쪽 = 사람 쪽).
    _P.stroke(front.d, _P.catmull([(772, 684), (780, 690), (788, 684)], 5),
              value=(40, 40, 44), alpha=220, width=2.2, wob=0.6, seed=seed + 19)
    _P.stroke(front.d, [(806, 706), (798, 712), (806, 716)], value=(40, 40, 44),
              alpha=200, width=2.0, wob=0.6, seed=seed + 20, passes=1)
    for (wy, dy_) in ((700, -8), (714, 6)):
        _P.stroke(front.d, [(804, wy), (842, wy + dy_)], value=(90, 90, 94), alpha=150,
                  width=1.5, wob=0.6, seed=seed + 21 + wy, passes=1, step=4)
    # 앞발 + 사람을 향해 감기는 꼬리.
    paw = _P.ellipse_poly(660, 892, 26, 12, n=16)
    _P.stroke(front.d, paw + [paw[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 22, passes=1)
    _P.stroke(front.d, _P.catmull([(796, 880), (842, 878), (860, 848), (852, 812)], 8),
              value=(50, 50, 54), alpha=200, width=3.0, wob=1.0, seed=seed + 23)
    _P._custom_person(legs, torso, head, arm, handprop, "sit_knee", "forward", (980, 410), -22.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 150, 0)


CUSTOM_BUILDERS = {
    "phone": _build_phone,
    "letter": _build_letter,
    "gift": _build_gift,
    "party": _build_party,
    "album": _build_album,
    "friend_wait": _build_friend_wait,
    "goodbye": _build_goodbye,
    "reunion": _build_reunion,
    "frame": _build_frame,
    "cat": _build_cat,
}
