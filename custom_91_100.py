#!/usr/bin/env python3
"""91~100번 맞춤 빌더 (coordinator 통합용).

pose_lib.py / gen_scenes.py / scene_*.py는 건드리지 않는다.
빌더 규약: def _build_<id>(bubble_c, rx, ry, trails, seed) -> L.
헬퍼는 모두 `import pose_lib as _P` 경유로 참조한다 (순환 참조 방지).
인물은 표준 좌표로 그린 뒤 _custom_finish가 (dx, dy)만큼만 옮긴다.
배경·가구는 절대좌표 그대로 둔다.
"""
import math

import pose_lib as _P


def _build_dream(bubble_c, rx, ry, trails, seed):
    # 91번: 밤, 침대에 누워 꿈꾸기. morning_bed(앉아 기지개·낮)·diary
    # (침대 끝에 앉아 일기)와 다르게 눕기(lie) 자세 + 밤 창문 + 이불.
    # 인물은 왼쪽 아래(dx=-280, dy=40)로 옮겨 머리(480, 680)가 왼쪽에 온다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "night", seed, (-280, 0))
    d = bg.d
    # 왼쪽 밤 창문 + 달 + 별 (말풍선은 오른쪽 상단이라 안 겹친다).
    frame = [(120, 140), (420, 140), (420, 400), (120, 400)]
    _P.stroke(d, frame + [frame[0]], value=(50, 50, 54), alpha=215, width=3.0, wob=1.2, seed=seed + 2)
    _P.stroke(d, [(270, 140), (270, 400)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 3, passes=1)
    _P.stroke(d, [(120, 270), (420, 270)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 4, passes=1)
    moon = _P.ellipse_poly(270, 230, 36, 36, n=28)
    _P.solid(bg, [moon])
    _P.stroke(d, moon + [moon[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 5)
    for (sx_, sy_) in ((170, 330), (350, 330)):
        _P.stroke(d, [(sx_ - 8, sy_), (sx_ + 8, sy_)], value=(90, 90, 94), alpha=170, width=1.6, wob=0.4, seed=seed + sx_, passes=1)
        _P.stroke(d, [(sx_, sy_ - 8), (sx_, sy_ + 8)], value=(90, 90, 94), alpha=170, width=1.6, wob=0.4, seed=seed + sy_, passes=1)
    # 침대: 헤드보드 + 매트리스 + 베개 (절대좌표).
    _P._rect_solid(prop, [(360, 540), (420, 540), (420, 860), (360, 860)], seed + 10)
    _P._rect_solid(prop, [(360, 820), (1500, 820), (1500, 880), (360, 880)], seed + 11)
    _P.hatch(prop.d, [[(360, 820), (900, 820), (900, 880), (360, 880)]], angle=-40, spacing=12,
             value=(132, 132, 136), alpha=55, seed=seed + 12, dash=(16, 34, 8), width=1.5)
    pillow = [(390, 770), (590, 770), (590, 830), (390, 830)]
    _P.solid(prop, [pillow])
    _P.stroke(prop.d, pillow + [pillow[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + 13)
    for xa in (420, 1440):
        _P.stroke(prop.d, [(xa, 880), (xa, 910)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    # 협탁 + 스탠드 (오른쪽, 발끝 너머).
    _P._rect_solid(prop, [(1560, 720), (1780, 720), (1780, 750), (1560, 750)], seed + 14)
    _P._rect_solid(prop, [(1580, 750), (1760, 750), (1760, 900), (1580, 900)], seed + 15)
    # 촛불 (전에는 스탠드 갓이 draw_bg night의 달(1700, 620)과 겹쳐
    # 둥근 전구처럼 보였다. 달 왼쪽에 두어 겹치지 않게 한다).
    _P._rect_solid(prop, [(1600, 685), (1620, 685), (1620, 720), (1600, 720)], seed + 16)
    flame = _P.blob(1610, 672, 8, 14, bumps=4, seed=seed + 17, amp=0.12)
    _P.stroke(prop.d, flame + [flame[0]], value=(70, 70, 74), alpha=180, width=1.8, wob=0.8, seed=seed + 18, passes=1)
    # 이불: 다리·몸통 아랫부분을 덮는다 (front, 인물과 함께 이동).
    blanket = [(1080, 760), (1520, 760), (1520, 830), (1080, 830)]
    _P.solid(front, [blanket])
    _P.hatch(front.d, [blanket], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
             seed=seed + 18, dash=(16, 34, 8), width=1.5)
    _P.stroke(front.d, blanket + [blanket[0]], value=(44, 44, 48), alpha=215, width=2.6, wob=1.2, seed=seed + 19)
    _P.stroke(front.d, [(1080, 795), (1520, 795)], value=(100, 100, 104), alpha=140, width=1.5, wob=0.6, seed=seed + 20, passes=1, step=5)
    _P._custom_person(legs, torso, head, arm, handprop, "lie", "lie", (760, 640), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -280, 40)


def _build_balloon(bubble_c, rx, ry, trails, seed):
    # 92번: 들판, 풍선을 들고 하늘 보기. 인물은 오른쪽(dx=350)에 서서
    # 위로 팔을 뻗고, 말풍선은 왼쪽 상단. 손에 든 풍선 외에 멀리 풍선 2개.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (350, 0))
    d = bg.d
    # 구름 한 점 (말풍선·풍선 줄과 안 겹치는 가운데 하늘).
    cloud = _P.blob(1050, 150, 120, 38, bumps=5, seed=seed + 1, amp=0.12)
    _P.stroke(d, cloud + [cloud[0]], value=(110, 110, 114), alpha=120, width=1.8, wob=1.0, seed=seed + 2, passes=1)
    # 멀리 떠가는 풍선 2개 (절대좌표).
    for (cx_, cy_, wr_, hr_) in ((1700, 200, 48, 60), (300, 620, 36, 44)):
        circ = _P.ellipse_poly(cx_, cy_, wr_, hr_, n=26)
        _P.solid(prop, [circ])
        _P.stroke(prop.d, circ + [circ[0]], value=(50, 50, 54), alpha=215, width=2.6, wob=1.0, seed=seed + cx_)
        _P.stroke(prop.d, _P.catmull([(cx_, cy_ + hr_), (cx_ - 10, cy_ + hr_ + 60), (cx_ + 8, cy_ + hr_ + 130)], 6),
                  value=(80, 80, 84), alpha=150, width=1.6, wob=0.8, seed=seed + cx_ + 1, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "up", (1000, 336), -11.0, seed,
                      handprop_kind="balloon", hand=_P.HAND_POS["up"])
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 350, 0)


def _build_kite(bubble_c, rx, ry, trails, seed):
    # 93번: 들판에서 연 날리기. 인물은 왼쪽(dx=-350)에 서서 위로 팔을 뻗고,
    # 연 꼬리(리본 3개)가 손 아래로 늘어진다. 말풍선은 오른쪽 상단.
    # 먼 연 하나는 말풍선 아래쪽 하늘(오른쪽 아래)에 둔다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (-350, 0))
    d = bg.d
    # 바람 결 (말풍선 왼쪽 가장자리 안쪽으로만).
    for (x0, y0, x1, y1) in ((850, 200, 1000, 180), (880, 260, 1020, 240)):
        _P.stroke(d, [(x0, y0), (x1, y1)], value=(120, 120, 124), alpha=80, width=1.6, wob=0.8, seed=seed + x0, passes=1, step=6)
    # 연 꼬리: 손에 든 연의 아래 꼭짓점(665, 285)에서 오른쪽 아래로 이어진다.
    # 전에는 꼬리가 머리·팔 뒤로 지나 리본 2개가 가려졌다. 오른쪽으로
    # 빼서 머리(우끝 ~705)·꼬리 원(아래끝 ~355)·몸통(위끝 466)을 다 피한다.
    _P.stroke(prop.d, _P.catmull([(665, 285), (710, 375), (760, 450), (785, 515)], 8),
              value=(80, 80, 84), alpha=170, width=1.8, wob=0.8, seed=seed + 10, passes=1)
    for (bx_, by_) in ((730, 390), (768, 452)):
        bow = [(bx_, by_ - 14), (bx_ + 16, by_), (bx_, by_ + 14), (bx_ - 16, by_)]
        _P.solid(prop, [bow])
        _P.stroke(prop.d, bow + [bow[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.6, seed=seed + bx_ + by_)
    # 먼 연 (오른쪽 아래 하늘).
    dia = [(1550, 540), (1610, 600), (1550, 660), (1490, 600)]
    _P.solid(prop, [dia])
    _P.stroke(prop.d, dia + [dia[0]], value=(50, 50, 54), alpha=215, width=2.6, wob=1.0, seed=seed + 20)
    _P.stroke(prop.d, [(1550, 660), (1530, 760)], value=(80, 80, 84), alpha=150, width=1.6, wob=0.8, seed=seed + 21, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "up", (1000, 336), -11.0, seed,
                      handprop_kind="kite", hand=_P.HAND_POS["up"])
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -350, 0)


def _build_paper_plane(bubble_c, rx, ry, trails, seed):
    # 94번: 종이비행기 날리기. 인물은 왼쪽(dx=-150)에 서서 앞으로 내밀고,
    # 비행 궤적(점선 곡선)을 따라 종이비행기 3대가 오른쪽 아래로 날아간다.
    # 말풍선은 오른쪽 상단, 궤적·비행기는 말풍선 아래쪽에만 둔다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (-150, 0))
    _P.stroke(prop.d, _P.catmull([(730, 600), (950, 530), (1200, 560), (1450, 610), (1620, 580)], 10),
              value=(120, 120, 124), alpha=130, width=1.6, wob=0.8, seed=seed + 10, passes=1, step=6)
    for (px_, py_) in ((1080, 545), (1330, 595), (1560, 575)):
        tri = [(px_, py_ - 18), (px_ + 70, py_ + 8), (px_, py_ + 26)]
        _P.solid(prop, [tri])
        _P.stroke(prop.d, tri + [tri[0]], value=(50, 50, 54), alpha=215, width=2.4, wob=0.8, seed=seed + px_)
        _P.stroke(prop.d, [(px_, py_ - 18), (px_ + 22, py_ + 8)], value=(90, 90, 94), alpha=150, width=1.5, wob=0.5, seed=seed + px_ + 1, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed,
                      handprop_kind="paper_plane", hand=_P.HAND_POS["forward"])
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


def _build_lantern(bubble_c, rx, ry, trails, seed):
    # 95번: 강가, 등불 띄우기. 인물은 왼쪽(dx=-300) 둑 위에 서서 앞으로
    # 등불을 내밀고, 물 위에는 등불 3개가 오른쪽으로 떠간다.
    # 말풍선은 오른쪽 상단, 물결 위 등불은 말풍선 아래쪽에만 둔다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "water", seed, (-300, 0))
    # 둑 (발밑, 절대좌표).
    bank = [(80, 905), (980, 905), (980, 1080), (80, 1080)]
    _P.solid(prop, [bank])
    _P.hatch(prop.d, [bank], angle=3, spacing=34, value=(155, 155, 159), alpha=55,
             seed=seed + 10, dash=(14, 40, 26), width=1.4)
    _P.stroke(prop.d, [(80, 905), (980, 905)], value=(120, 120, 124), alpha=150, width=2.0, wob=1.2, seed=seed + 11, passes=1)
    # 둑 위 풀잎 (발 옆, 둑이 비어 보이지 않게).
    for (gx_, gy_, lean_) in ((860, 905, -8), (872, 905, 4), (930, 905, -6), (942, 905, 6)):
        _P.stroke(prop.d, [(gx_, gy_), (gx_ + lean_, gy_ - 26)], value=(110, 110, 114), alpha=130, width=1.5, wob=0.6, seed=seed + gx_, passes=1)
    # 갈대 (왼쪽 끝).
    for (rx0, lean) in ((180, -20), (230, 10), (280, -8)):
        _P.stroke(prop.d, [(rx0, 905), (rx0 + lean, 720)], value=(80, 80, 84), alpha=170, width=2.0, wob=1.0, seed=seed + rx0)
        tip = _P.ellipse_poly(rx0 + lean, 705, 8, 18, n=14)
        _P.stroke(prop.d, tip + [tip[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.6, seed=seed + rx0 + 1, passes=1)
    # 물 위를 떠가는 등불 3개 + 불꽃 + 물결 반사.
    for (lx_, ly_) in ((1150, 790), (1400, 830), (1680, 780)):
        rect = [(lx_ - 30, ly_ - 25), (lx_ + 30, ly_ - 25), (lx_ + 30, ly_ + 25), (lx_ - 30, ly_ + 25)]
        _P.solid(prop, [rect])
        _P.stroke(prop.d, rect + [rect[0]], value=(50, 50, 54), alpha=215, width=2.4, wob=0.8, seed=seed + lx_)
        _P.stroke(prop.d, [(lx_ - 30, ly_), (lx_ + 30, ly_)], value=(110, 110, 114), alpha=130, width=1.4, wob=0.5, seed=seed + lx_ + 1, passes=1)
        flame = _P.blob(lx_, ly_ - 38, 10, 16, bumps=4, seed=seed + lx_ + 2, amp=0.12)
        _P.stroke(prop.d, flame + [flame[0]], value=(70, 70, 74), alpha=180, width=1.8, wob=0.8, seed=seed + lx_ + 3, passes=1)
        _P.stroke(prop.d, [(lx_ - 20, ly_ + 45), (lx_ + 20, ly_ + 48)], value=(130, 130, 134), alpha=100, width=1.4, wob=0.6, seed=seed + lx_ + 4, passes=1, step=5)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed,
                      handprop_kind="lantern", hand=_P.HAND_POS["forward"])
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -300, 0)


def _build_shooting_star(bubble_c, rx, ry, trails, seed):
    # 96번: 밤 언덕에 누워 별똥별 보기. dream(침대·실내)과 다르게 야외 언덕,
    # 별똥별 3줄기가 왼쪽 하늘을 가른다. 말풍선은 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "night", seed, (100, 0))
    d = bg.d
    # 별똥별 3줄기 (말풍선 왼쪽 가장자리 안쪽 하늘에만).
    for (sx0, sy0, sx1, sy1) in ((250, 150, 480, 250), (420, 320, 640, 410), (620, 130, 830, 210)):
        _P.stroke(d, [(sx0, sy0), (sx1, sy1)], value=(90, 90, 94), alpha=200, width=2.6, wob=0.6, seed=seed + sx0, passes=1)
        _P.stroke(d, [(sx0 - 10, sy0), (sx0 + 10, sy0)], value=(90, 90, 94), alpha=190, width=2.0, wob=0.4, seed=seed + sx0 + 1, passes=1)
        _P.stroke(d, [(sx0, sy0 - 10), (sx0, sy0 + 10)], value=(90, 90, 94), alpha=190, width=2.0, wob=0.4, seed=seed + sy0, passes=1)
    # 언덕 (몸 아래, 절대좌표).
    hill = [(60, 900), (450, 790), (1000, 745), (1500, 790), (1860, 900), (1860, 1080), (60, 1080)]
    _P.solid(prop, [hill])
    _P.hatch(prop.d, [hill], angle=3, spacing=34, value=(155, 155, 159), alpha=55,
             seed=seed + 10, dash=(14, 40, 26), width=1.4)
    _P.stroke(prop.d, _P.catmull([(60, 900), (450, 790), (1000, 745), (1500, 790), (1860, 900)], 10),
              value=(120, 120, 124), alpha=90, width=1.6, wob=1.2, seed=seed + 11, passes=1)
    # 왼쪽 덤불 + 풀잎.
    bush = _P.blob(180, 850, 70, 50, bumps=5, seed=seed + 12, amp=0.12)
    _P.solid(prop, [bush])
    _P.stroke(prop.d, bush + [bush[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2, seed=seed + 13, passes=2, step=5)
    for (gx_, gy_) in ((1750, 880), (1780, 895), (1720, 900)):
        _P.stroke(prop.d, [(gx_, gy_), (gx_ + 6, gy_ - 22)], value=(110, 110, 114), alpha=130, width=1.5, wob=0.6, seed=seed + gx_, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "lie", "lie", (760, 640), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 100, 60)


def _build_clock(bubble_c, rx, ry, trails, seed):
    # 97번: 큰 시계 앞에 서 있기. 인물은 왼쪽(dx=-400)에 서고, 오른쪽에
    # 얼굴 지름 440의 큰 시계(눈금·바늘·추·다리 받침)가 선다.
    # 말풍선은 가운데 상단, 시계 원 윗부분과 겹치지 않게 작게 잡았다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "room", seed, (-400, 0))
    # 시계 얼굴 + 안쪽 링 + 눈금.
    face = _P.ellipse_poly(1500, 480, 220, 220, n=36)
    _P.solid(prop, [face])
    _P.stroke(prop.d, face + [face[0]], value=(44, 44, 48), alpha=220, width=3.0, wob=1.0, seed=seed + 10)
    ring = _P.ellipse_poly(1500, 480, 185, 185, n=36)
    _P.stroke(prop.d, ring + [ring[0]], value=(90, 90, 94), alpha=160, width=1.8, wob=0.8, seed=seed + 11, passes=1)
    for k in range(12):
        ang = math.radians(k * 30.0)
        ca, sa = math.cos(ang), math.sin(ang)
        x0 = 1500 + 185 * ca
        y0 = 480 + 185 * sa
        x1 = 1500 + 205 * ca
        y1 = 480 + 205 * sa
        _P.stroke(prop.d, [(x0, y0), (x1, y1)], value=(60, 60, 64), alpha=190, width=2.2 if k % 3 == 0 else 1.6,
                  wob=0.5, seed=seed + 20 + k, passes=1)
    # 바늘 (10시 10분) + 중심점.
    _P.stroke(prop.d, [(1500, 480), (1500, 330)], value=(50, 50, 54), alpha=210, width=3.0, wob=0.6, seed=seed + 40)
    _P.stroke(prop.d, [(1500, 480), (1615, 545)], value=(50, 50, 54), alpha=210, width=3.0, wob=0.6, seed=seed + 41)
    dot = _P.ellipse_poly(1500, 480, 10, 10, n=14)
    _P.solid(prop, [dot])
    _P.stroke(prop.d, dot + [dot[0]], value=(50, 50, 54), alpha=210, width=2.0, wob=0.5, seed=seed + 42)
    # 추 + 다리 받침.
    _P.stroke(prop.d, [(1500, 700), (1500, 850)], value=(50, 50, 54), alpha=200, width=2.4, wob=0.8, seed=seed + 43)
    bob = _P.ellipse_poly(1500, 865, 42, 52, n=24)
    _P.solid(prop, [bob])
    _P.stroke(prop.d, bob + [bob[0]], value=(50, 50, 54), alpha=210, width=2.6, wob=0.8, seed=seed + 44)
    _P.stroke(prop.d, [(1300, 640), (1300, 900)], value=(50, 50, 54), alpha=200, width=2.6, wob=1.0, seed=seed + 45)
    _P.stroke(prop.d, [(1700, 640), (1700, 900)], value=(50, 50, 54), alpha=200, width=2.6, wob=1.0, seed=seed + 46)
    _P.stroke(prop.d, [(1300, 665), (1700, 665)], value=(70, 70, 74), alpha=170, width=2.0, wob=0.8, seed=seed + 47, passes=1)
    _P._rect_solid(prop, [(1270, 890), (1730, 890), (1730, 912), (1270, 912)], seed + 48)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -400, 0)


def _build_door(bubble_c, rx, ry, trails, seed):
    # 98번: 열린 문 앞에 서 있기. 인물은 문간 한가운데(dx=0)에 서고,
    # 문틈 너머로 해·언덕·나무·오솔길이 보인다. 오른쪽으로 활짝 열린
    # 문짝(판넬+손잡이)이 있다. 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "room", seed, (0, 0))
    # 문틈 너머 바깥 풍경 (문틀 안쪽, 절대좌표).
    opening = [(850, 280), (1250, 280), (1250, 900), (850, 900)]
    _P.solid(prop, [opening])
    # 해는 문틈 오른쪽 위 (전에는 왼쪽에 두어 머리에서 말풍선으로 가는
    # 꼬리 원 2개와 겹쳐 안 보였다).
    sun = _P.ellipse_poly(1200, 330, 26, 26, n=24)
    _P.solid(prop, [sun])
    _P.stroke(prop.d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 10)
    _P.stroke(prop.d, _P.catmull([(860, 660), (980, 610), (1120, 655), (1240, 625)], 8),
              value=(110, 110, 114), alpha=130, width=1.6, wob=0.8, seed=seed + 11, passes=1)
    tree = _P.blob(890, 560, 26, 38, bumps=5, seed=seed + 12, amp=0.12)
    _P.solid(prop, [tree])
    _P.stroke(prop.d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.2, wob=1.0, seed=seed + 13, passes=1)
    _P.stroke(prop.d, [(890, 600), (890, 680)], value=(70, 70, 74), alpha=200, width=2.4, wob=0.8, seed=seed + 14)
    _P.stroke(prop.d, [(1000, 905), (900, 1080)], value=(130, 130, 134), alpha=110, width=1.5, wob=0.8, seed=seed + 15, passes=1, step=5)
    _P.stroke(prop.d, [(1080, 905), (1180, 1080)], value=(130, 130, 134), alpha=110, width=1.5, wob=0.8, seed=seed + 16, passes=1, step=5)
    # 문틀 + 열린 문짝.
    _P._rect_solid(prop, [(810, 240), (1290, 240), (1290, 280), (810, 280)], seed + 20)
    _P._rect_solid(prop, [(810, 280), (850, 280), (850, 900), (810, 900)], seed + 21)
    panel = [(1250, 280), (1470, 280), (1470, 900), (1250, 900)]
    _P.solid(prop, [panel])
    _P.hatch(prop.d, [panel], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
             seed=seed + 22, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, panel + [panel[0]], value=(44, 44, 48), alpha=215, width=2.8, wob=1.0, seed=seed + 23)
    for (py0, py1) in ((340, 560), (600, 840)):
        inner = [(1290, py0), (1430, py0), (1430, py1), (1290, py1)]
        _P.stroke(prop.d, inner + [inner[0]], value=(90, 90, 94), alpha=160, width=1.6, wob=0.6, seed=seed + py0, passes=1)
    knob = _P.ellipse_poly(1285, 620, 10, 10, n=14)
    _P.stroke(prop.d, knob + [knob[0]], value=(60, 60, 64), alpha=200, width=1.8, wob=0.5, seed=seed + 24, passes=1)
    # 발밑 매트 (front, 인물과 함께 이동 — dx=0이라 절대좌표와 같다).
    mat = _P.ellipse_poly(1050, 935, 200, 14, n=28)
    _P.stroke(front.d, mat + [mat[0]], value=(120, 120, 124), alpha=80, width=1.6, wob=1.0, seed=seed + 25, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_crossroads(bubble_c, rx, ry, trails, seed):
    # 99번: 갈림길에 서 있기. 인물은 가운데(dx=-100)에 서고, 발밑에서
    # 두 갈래 길이 좌우 아래로 갈라진다. 오른쪽에 이정표(좌·우 화살표),
    # 왼쪽에 이정석, 오른쪽 끝에 나무가 있다. 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (-100, 0))
    # 갈라지는 길 2개 (절대좌표).
    for path in ([(850, 910), (650, 1080), (350, 1080), (750, 910)],
                 [(1050, 910), (1250, 1080), (1600, 1080), (1150, 910)]):
        _P.solid(prop, [path])
        _P.hatch(prop.d, [path], angle=3, spacing=34, value=(155, 155, 159), alpha=45,
                 seed=seed + 10, dash=(14, 40, 26), width=1.4)
        _P.stroke(prop.d, path + [path[0]], value=(120, 120, 124), alpha=110, width=1.6, wob=1.0, seed=seed + 11, passes=1)
    # 이정표 기둥 + 좌·우 화살표.
    _P.stroke(prop.d, [(1400, 420), (1400, 900)], value=(50, 50, 54), alpha=210, width=4.0, wob=1.0, seed=seed + 20)
    left_sign = [(1400, 430), (1230, 430), (1230, 480), (1400, 480)]
    left_head = [(1230, 430), (1170, 455), (1230, 480)]
    _P.solid(prop, [left_sign, left_head])
    _P.stroke(prop.d, left_sign + [left_sign[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + 21)
    _P.stroke(prop.d, left_head + [left_head[0]], value=(48, 48, 52), alpha=210, width=2.4, wob=0.8, seed=seed + 22)
    # 오른쪽 화살표는 전에는 끝(1630)이 나무(좌끝 ~1640)에 닿았다. 짧게 줄인다.
    right_sign = [(1400, 540), (1540, 540), (1540, 590), (1400, 590)]
    right_head = [(1540, 540), (1590, 565), (1540, 590)]
    _P.solid(prop, [right_sign, right_head])
    _P.stroke(prop.d, right_sign + [right_sign[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + 23)
    _P.stroke(prop.d, right_head + [right_head[0]], value=(48, 48, 52), alpha=210, width=2.4, wob=0.8, seed=seed + 24)
    # 왼쪽 이정석 + 오른쪽 나무.
    stone = [(300, 820), (380, 820), (400, 900), (280, 900)]
    _P.solid(prop, [stone])
    _P.stroke(prop.d, stone + [stone[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.2, seed=seed + 25)
    tree = _P.blob(1720, 600, 80, 110, bumps=6, seed=seed + 26, amp=0.12)
    _P.solid(prop, [tree])
    _P.stroke(prop.d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2, seed=seed + 27, passes=2, step=5)
    _P.stroke(prop.d, [(1716, 700), (1720, 900)], value=(70, 70, 74), alpha=210, width=5.0, wob=1.0, seed=seed + 28)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -100, 0)


def _build_homecoming(bubble_c, rx, ry, trails, seed):
    # 100번: 집 앞 골목으로 들어서기. 인물은 왼쪽(dx=-250)을 걷고,
    # 오른쪽 집 앞에는 문·계단·앉은 고양이가, 왼쪽 벽에는 창문·화분이 있다.
    # 빨랫줄은 말풍선 아래쪽(y=470)에만 건다. walk/street와 다르게
    # 골목 양쪽 벽이 화면을 감싼다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "city", seed, (0, 0))
    # 골목 양쪽 벽 (절대좌표).
    left_wall = [(60, 300), (600, 420), (600, 900), (60, 900)]
    _P.solid(prop, [left_wall])
    _P.hatch(prop.d, [left_wall], angle=-40, spacing=12, value=(140, 140, 144), alpha=70,
             seed=seed + 10, dash=(12, 22, 6), width=1.5)
    _P.stroke(prop.d, left_wall + [left_wall[0]], value=(70, 70, 74), alpha=190, width=2.2, wob=1.0, seed=seed + 11)
    # 오른쪽 벽을 1900까지 넓혀 draw_bg city 건물(1780~1910) 조각이
    # 벽 뒤로 삐져나오지 않게 한다.
    right_wall = [(1240, 420), (1900, 290), (1900, 900), (1240, 900)]
    _P.solid(prop, [right_wall])
    _P.hatch(prop.d, [right_wall], angle=-40, spacing=12, value=(140, 140, 144), alpha=70,
             seed=seed + 12, dash=(12, 22, 6), width=1.5)
    _P.stroke(prop.d, right_wall + [right_wall[0]], value=(70, 70, 74), alpha=190, width=2.2, wob=1.0, seed=seed + 13)
    # 왼쪽 벽 창문 + 화분.
    win = [(150, 450), (380, 450), (380, 650), (150, 650)]
    _P.solid(prop, [win])
    _P.stroke(prop.d, win + [win[0]], value=(50, 50, 54), alpha=215, width=2.6, wob=1.0, seed=seed + 14)
    _P.stroke(prop.d, [(265, 450), (265, 650)], value=(70, 70, 74), alpha=190, width=2.0, wob=0.6, seed=seed + 15, passes=1)
    _P.stroke(prop.d, [(150, 550), (380, 550)], value=(70, 70, 74), alpha=190, width=2.0, wob=0.6, seed=seed + 16, passes=1)
    pot = [(450, 820), (560, 820), (545, 900), (465, 900)]
    _P.solid(prop, [pot])
    _P.stroke(prop.d, pot + [pot[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + 17)
    for (lx_, ly_, lean) in ((480, 780, -14), (505, 760, 4), (530, 785, 14)):
        leaf = _P.ellipse_poly(lx_, ly_, 14, 30, n=14, rot=lean * 0.02)
        _P.stroke(prop.d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8, seed=seed + lx_, passes=1)
    # 오른쪽 집 문 + 계단 + 창문.
    _P._rect_solid(prop, [(1300, 520), (1550, 520), (1550, 900), (1300, 900)], seed + 20)
    _P.stroke(prop.d, [(1425, 520), (1425, 900)], value=(90, 90, 94), alpha=150, width=1.6, wob=0.6, seed=seed + 21, passes=1)
    knob = _P.ellipse_poly(1390, 700, 8, 8, n=14)
    _P.stroke(prop.d, knob + [knob[0]], value=(60, 60, 64), alpha=200, width=1.8, wob=0.5, seed=seed + 22, passes=1)
    _P._rect_solid(prop, [(1280, 880), (1580, 880), (1580, 910), (1280, 910)], seed + 23)
    win2 = [(1620, 480), (1800, 480), (1800, 660), (1620, 660)]
    _P.solid(prop, [win2])
    _P.stroke(prop.d, win2 + [win2[0]], value=(50, 50, 54), alpha=215, width=2.6, wob=1.0, seed=seed + 24)
    _P.stroke(prop.d, [(1710, 480), (1710, 660)], value=(70, 70, 74), alpha=190, width=2.0, wob=0.6, seed=seed + 25, passes=1)
    # 계단 위에 앉은 고양이 (옆모습, 문을 향함).
    cat_body = [(1600, 880), (1598, 830), (1610, 800), (1630, 792), (1655, 800), (1668, 830), (1670, 880)]
    cat_head = _P.ellipse_poly(1622, 812, 22, 20, n=20)
    ear_l = [(1610, 798), (1606, 780), (1622, 792)]
    ear_r = [(1630, 792), (1640, 776), (1646, 794)]
    _P.solid(prop, [cat_body, cat_head, ear_l, ear_r])
    _P.stroke(prop.d, _P.catmull(cat_body, 8), value=(48, 48, 52), alpha=215, width=2.4, wob=1.0, seed=seed + 26)
    _P.stroke(prop.d, cat_head + [cat_head[0]], value=(48, 48, 52), alpha=215, width=2.4, wob=0.8, seed=seed + 27)
    _P.stroke(prop.d, ear_l + [ear_l[0]], value=(48, 48, 52), alpha=210, width=2.2, wob=0.6, seed=seed + 28)
    _P.stroke(prop.d, ear_r + [ear_r[0]], value=(48, 48, 52), alpha=210, width=2.2, wob=0.6, seed=seed + 29)
    # 빨랫줄 (말풍선 아래쪽) + 옷 3장.
    _P.stroke(prop.d, [(600, 470), (1300, 470)], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + 30)
    for (cx0, cx1) in ((700, 780), (850, 930), (1150, 1230)):
        cloth = [(cx0, 470), (cx1, 470), (cx1, 550), (cx0, 550)]
        _P.solid(prop, [cloth])
        _P.hatch(prop.d, [cloth], angle=-40, spacing=12, value=(132, 132, 136), alpha=45,
                 seed=seed + cx0, dash=(16, 34, 8), width=1.4)
        _P.stroke(prop.d, cloth + [cloth[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + cx0 + 1)
    _P._custom_person(legs, torso, head, arm, handprop, "walk", "down", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -250, 0)


CUSTOM_BUILDERS = {
    "dream": _build_dream,
    "balloon": _build_balloon,
    "kite": _build_kite,
    "paper_plane": _build_paper_plane,
    "lantern": _build_lantern,
    "shooting_star": _build_shooting_star,
    "clock": _build_clock,
    "door": _build_door,
    "crossroads": _build_crossroads,
    "homecoming": _build_homecoming,
}
