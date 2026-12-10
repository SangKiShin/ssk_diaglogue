#!/usr/bin/env python3
"""71~80번 맞춤 빌더 (병렬 블록 F).

pose_lib.py / gen_scenes.py / scene_*.py를 고치지 않고 이 모듈 하나만 만든다.
통합은 코디네이터가 한다: pose_lib.CUSTOM_BUILDERS.update(CUSTOM_BUILDERS).

규약: 각 빌더는 (bubble_c, rx, ry, trails, seed)를 받아 L(레이어 사전)을
반환한다. 인물은 표준 좌표로 그린 뒤 _custom_finish에서 (dx, dy)만큼만
옮기고, 배경·가구(prop 레이어)는 절대좌표 그대로 둔다.
"""
import pose_lib as _P


def _build_running(bubble_c, rx, ry, trails, seed):
    # 71번: 아침 공원을 달리기. walk 다리(보폭) + 길 + 나무 2그루 + 해.
    # 인물은 왼쪽(dx=-100)으로, 말풍선은 왼쪽 상단, 해는 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    # 오솔길: 발밑에서 지평선 쪽으로 좁아지는 사다리꼴.
    path = [(500, 1080), (1500, 1080), (1250, 905), (720, 905)]
    _P.hatch(d, [path], angle=3, spacing=34, value=(155, 155, 159), alpha=55,
             seed=seed + 1, dash=(14, 40, 26), width=1.4)
    _P.stroke(d, [(720, 905), (500, 1080)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 2, passes=1)
    _P.stroke(d, [(1250, 905), (1500, 1080)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 3, passes=1)
    # 나무 2그루(왼쪽·오른쪽 끝).
    for (tx, ty, tr) in ((260, 600, 95), (1750, 560, 85)):
        tree = _P.blob(tx, ty, tr, tr * 1.3, bumps=6, seed=seed + tx, amp=0.12)
        _P.solid(bg, [tree])
        _P.stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2,
                  seed=seed + tx + 1, passes=2, step=5)
        _P.stroke(d, [(tx - 4, ty + 110), (tx, 900)], value=(70, 70, 74), alpha=210,
                  width=5.0, wob=1.0, seed=seed + tx + 2)
    # 해(오른쪽 상단, 말풍선 반대쪽).
    sun = _P.ellipse_poly(1700, 170, 46, 46, n=28)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8,
              seed=seed + 5)
    # 달리는 방향(왼쪽) 뒤로 남는 속도선: 인물 뒤쪽(오른쪽)에 짧은 가로선.
    for (lx, ly_) in ((1330, 560), (1400, 640), (1330, 720)):
        _P.stroke(d, [(lx, ly_), (lx + 110, ly_ - 6)], value=(110, 110, 114), alpha=130,
                  width=1.8, wob=0.8, seed=seed + lx + ly_, passes=1, step=5)
    _P._custom_person(legs, torso, head, arm, handprop, "walk", "down", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


def _build_yoga(bubble_c, rx, ry, trails, seed):
    # 72번: 실내 요가 매트 위 가부좌. meditation(10번, 들판)과 다르게 방 안,
    # 매트 + 물병 + 접은 수건. 인물은 왼쪽(dx=-150), 말풍선은 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P._room_bg(bg, seed)
    # 요가 매트: 가부좌 언덕(표준 x 905~1395, 이동 후 755~1245) 아래에 깐다.
    _P._rect_solid(prop, [(700, 880), (1330, 880), (1330, 912), (700, 912)], seed + 10)
    _P.stroke(prop.d, [(720, 896), (1310, 896)], value=(100, 100, 104), alpha=130,
              width=1.5, wob=0.6, seed=seed + 11, passes=1, step=5)
    roll = _P.ellipse_poly(1330, 896, 14, 16, n=16)
    _P.stroke(prop.d, roll + [roll[0]], value=(60, 60, 64), alpha=190, width=2.0,
              wob=0.8, seed=seed + 12, passes=1)
    # 물병(매트 오른쪽) + 접은 수건(매트 왼쪽).
    _P._rect_solid(prop, [(1465, 830), (1500, 830), (1500, 900), (1465, 900)], seed + 13)
    _P._rect_solid(prop, [(1472, 812), (1493, 812), (1493, 830), (1472, 830)], seed + 14)
    _P.stroke(prop.d, [(1465, 862), (1500, 862)], value=(100, 100, 104), alpha=140,
              width=1.5, wob=0.6, seed=seed + 15, passes=1)
    _P._rect_solid(prop, [(560, 862), (680, 862), (680, 900), (560, 900)], seed + 16)
    _P.stroke(prop.d, [(560, 881), (680, 881)], value=(100, 100, 104), alpha=140,
              width=1.5, wob=0.6, seed=seed + 17, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "lotus", "rest", (1080, 340), -14.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


def _build_swim(bubble_c, rx, ry, trails, seed):
    # 73번: 수영장 가장자리에 앉아 발을 물에 담그기. 물 배경 + 데크(오른쪽),
    # 사다리 + 수건·고글 + 발밑 물결. 인물은 오른쪽(dx=+250), 말풍선은 왼쪽.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "water", seed, (0, 0))
    # 데크: 앉는 자리(y 690~770). sit 엉덩이(y 650~706)가 데크 위에 닿는다.
    _P._rect_solid(prop, [(950, 690), (1860, 690), (1860, 770), (950, 770)], seed + 10)
    _P.stroke(prop.d, [(950, 730), (1860, 730)], value=(100, 100, 104), alpha=130,
              width=1.5, wob=0.6, seed=seed + 11, passes=1)
    # 사다리(데크 왼쪽 끝, 발 왼쪽에 닿지 않게 x 965~1005).
    for lx in (965, 1005):
        _P.stroke(prop.d, [(lx, 690), (lx, 880)], value=(50, 50, 54), alpha=210,
                  width=2.4, wob=0.8, seed=seed + lx)
    for ly_ in (745, 805, 865):
        _P.stroke(prop.d, [(965, ly_), (1005, ly_)], value=(50, 50, 54), alpha=200,
                  width=2.2, wob=0.8, seed=seed + ly_)
    # 수건 + 고글(데크 오른쪽, 인물 몸통 x 1290~1470과 안 겹치게).
    _P._rect_solid(prop, [(1560, 650), (1720, 650), (1720, 688), (1560, 688)], seed + 12)
    _P.stroke(prop.d, [(1560, 669), (1720, 669)], value=(100, 100, 104), alpha=140,
              width=1.5, wob=0.6, seed=seed + 13, passes=1)
    for gx in (1600, 1660):
        gog = _P.ellipse_poly(gx, 638, 16, 12, n=16)
        _P.stroke(prop.d, gog + [gog[0]], value=(60, 60, 64), alpha=190, width=2.0,
                  wob=0.6, seed=seed + gx, passes=1)
    _P.stroke(prop.d, [(1616, 638), (1644, 638)], value=(60, 60, 64), alpha=180,
              width=1.8, wob=0.6, seed=seed + 14, passes=1)
    # 발밑 물결: 발(이동 후 x 1044~1154, y 856~902) 주위 타원 2개.
    for (wx, wy, wr) in ((1100, 885, 80), (1100, 912, 55)):
        rip = _P.ellipse_poly(wx, wy, wr, 12, n=24)
        _P.stroke(prop.d, rip + [rip[0]], value=(110, 110, 114), alpha=140, width=1.8,
                  wob=0.8, seed=seed + wx + wy, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 250, 0)


def _build_stretch(bubble_c, rx, ry, trails, seed):
    # 74번: 공원 벤치에 앉아 한 팔을 위로 뻗어 스트레칭. morning_bed(11번)의
    # 양팔 기지개와 다르게 한 팔(up) + 벤치 + 나무 + 물병. 인물은 왼쪽(dx=-200).
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    # 벤치: 좌판 + 등받이(인물 등 뒤) + 다리.
    _P._rect_solid(prop, [(500, 700), (1150, 700), (1150, 740), (500, 740)], seed + 10)
    _P._rect_solid(prop, [(1060, 500), (1130, 500), (1130, 700), (1060, 700)], seed + 11)
    for xa in (560, 1080):
        _P.stroke(prop.d, [(xa, 740), (xa, 900)], value=(48, 48, 52), alpha=200,
                  width=2.4, wob=1.4, seed=seed + xa)
    # 등받이 위에 걸친 수건.
    _P._rect_solid(prop, [(1052, 482), (1138, 482), (1138, 520), (1052, 520)], seed + 12)
    # 나무(왼쪽, 말풍선 반대쪽) + 물병(벤치 오른쪽 바닥).
    tree = _P.blob(250, 600, 95, 120, bumps=6, seed=seed + 20, amp=0.12)
    _P.solid(bg, [tree])
    _P.stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2,
              seed=seed + 21, passes=2, step=5)
    _P.stroke(d, [(246, 710), (250, 900)], value=(70, 70, 74), alpha=210, width=5.0,
              wob=1.0, seed=seed + 22)
    _P._rect_solid(prop, [(1200, 840), (1230, 840), (1230, 900), (1200, 900)], seed + 23)
    _P._rect_solid(prop, [(1206, 826), (1224, 826), (1224, 840), (1206, 840)], seed + 24)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "up", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -200, 0)


def _build_hike(bubble_c, rx, ry, trails, seed):
    # 75번: 등산로에서 지팡이 짚고 오르기. walk 다리 + 배낭 + 지팡이(손에 닿게
    # handprop 레이어에 직접 그림) + 산 능선 + 오솔길. 인물은 왼쪽(dx=-100).
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    # 산 능선(오른쪽, 말풍선 반대쪽) + 작은 언덕(왼쪽).
    for pts, sd in ( ([(1300, 700), (1550, 430), (1800, 700)], seed + 1),
                    ([(1600, 700), (1750, 500), (1920, 700)], seed + 2) ):
        _P.hatch(d, [pts], angle=-40, spacing=14, value=(140, 140, 144),
                 alpha=60, seed=sd, dash=(16, 34, 8), width=1.5)
        _P.stroke(d, pts + [pts[0]], value=(90, 90, 94), alpha=170, width=2.2,
                  wob=1.2, seed=sd + 1)
    _P.stroke(d, [(80, 700), (280, 560), (480, 700)], value=(110, 110, 114), alpha=140,
              width=2.0, wob=1.0, seed=seed + 3, passes=1)
    # 오솔길(발밑).
    path = [(650, 1080), (1500, 1080), (1280, 905), (780, 905)]
    _P.hatch(d, [path], angle=3, spacing=34, value=(155, 155, 159), alpha=55,
             seed=seed + 4, dash=(14, 40, 26), width=1.4)
    _P.stroke(d, [(780, 905), (650, 1080)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 5, passes=1)
    _P.stroke(d, [(1280, 905), (1500, 1080)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 6, passes=1)
    # 새 2마리(오른쪽 하늘).
    for (bx_, by_) in ((1500, 220), (1620, 260)):
        _P.stroke(d, [(bx_ - 16, by_), (bx_, by_ - 10), (bx_ + 16, by_)],
                  value=(90, 90, 94), alpha=160, width=1.8, wob=0.6, seed=seed + bx_,
                  passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "walk", "forward", (1000, 336), -11.0, seed)
    # 배낭: 등(오른쪽) 뒤로 튀어나오게 torso 레이어에 덧그린다.
    pack = [(1130, 505), (1225, 505), (1240, 680), (1145, 690)]
    _P.solid(torso, [pack])
    _P.hatch(torso.d, [pack], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
             seed=seed + 10, dash=(16, 34, 8), width=1.5)
    _P.stroke(torso.d, pack + [pack[0]], value=(48, 48, 52), alpha=215, width=2.6,
              wob=1.2, seed=seed + 11)
    _P.stroke(torso.d, [(1135, 560), (1235, 560)], value=(90, 90, 94), alpha=150,
              width=1.8, wob=0.8, seed=seed + 12, passes=1)
    roll = _P.ellipse_poly(1185, 495, 46, 18, n=20)
    _P.solid(torso, [roll])
    _P.stroke(torso.d, roll + [roll[0]], value=(60, 60, 64), alpha=190, width=2.2,
              wob=0.8, seed=seed + 13)
    # 지팡이: forward 손(850, 610)에서 땅(815, 905)까지 handprop 레이어에.
    _P.stroke(handprop.d, [(855, 600), (815, 905)], value=(46, 46, 50), alpha=215,
              width=2.8, wob=0.8, seed=seed + 14)
    _P.stroke(handprop.d, [(815, 905), (812, 908)], value=(46, 46, 50), alpha=200,
              width=2.4, wob=0.6, seed=seed + 15, passes=1)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


def _build_skateboard(bubble_c, rx, ry, trails, seed):
    # 76번: 도시에서 보드 위에 서기. walk 다리 + 보드(발밑) + 바퀴 + 속도선.
    # 인물은 중앙, 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "city", seed, (0, 0))
    # 보드: walk 신발 바닥(y 890) 바로 아래(y 892~906), 발 x 840~1315를 덮는다.
    _P._rect_solid(prop, [(820, 892), (1340, 892), (1340, 906), (820, 906)], seed + 10)
    _P.stroke(prop.d, [(820, 892), (792, 880)], value=(48, 48, 52), alpha=210, width=2.4,
              wob=0.8, seed=seed + 11)
    _P.stroke(prop.d, [(1340, 892), (1368, 880)], value=(48, 48, 52), alpha=210, width=2.4,
              wob=0.8, seed=seed + 12)
    for wx in (900, 1240):
        wheel = _P.ellipse_poly(wx, 914, 13, 9, n=16)
        _P.stroke(prop.d, wheel + [wheel[0]], value=(60, 60, 64), alpha=200, width=2.2,
                  wob=0.6, seed=seed + wx, passes=1)
    # 속도선: 건물(x 120~490 / 1560~1910)과 안 겹치는 틈에.
    for (lx, ly_) in ((560, 640), (600, 700), (560, 760), (1400, 660), (1420, 720)):
        _P.stroke(prop.d, [(lx, ly_), (lx + 110, ly_ - 6)], value=(110, 110, 114),
                  alpha=130, width=1.8, wob=0.8, seed=seed + lx + ly_, passes=1, step=5)
    _P._custom_person(legs, torso, head, arm, handprop, "walk", "down", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_taiji(bubble_c, rx, ry, trails, seed):
    # 77번: 공원에서 태극권. stand + forward 팔 + 원을 그리는 궤적(점선 원) +
    # 소나무(왼쪽) + 석등(오른쪽). 인물은 왼쪽(dx=-150), 말풍선은 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    # 팔이 그리는 원 궤적: 인물 뒤 점선 원(말풍선과 안 겹치게 왼쪽에).
    circ = _P.ellipse_poly(800, 640, 200, 200, n=48)
    _P.stroke(d, circ + [circ[0]], value=(110, 110, 114), alpha=160, width=2.0,
              wob=0.8, seed=seed + 1, passes=1, skip=0.35)
    # 소나무(왼쪽): 줄기 + 3단 수관.
    _P.stroke(d, [(226, 660), (230, 900)], value=(70, 70, 74), alpha=210, width=5.0,
              wob=1.0, seed=seed + 2)
    for (tx, ty, tr) in ((230, 560, 85), (230, 470, 65), (230, 390, 45)):
        tree = _P.blob(tx, ty, tr, tr * 0.9, bumps=6, seed=seed + tx + ty, amp=0.12)
        _P.solid(bg, [tree])
        _P.stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.4,
                  wob=1.2, seed=seed + tx + ty + 1, passes=2, step=5)
    # 석등(오른쪽 바닥, 말풍선 아래).
    _P._rect_solid(prop, [(1540, 870), (1660, 870), (1660, 900), (1540, 900)], seed + 10)
    _P._rect_solid(prop, [(1580, 780), (1620, 780), (1620, 870), (1580, 870)], seed + 11)
    _P._rect_solid(prop, [(1545, 750), (1655, 750), (1655, 780), (1545, 780)], seed + 12)
    _P._rect_solid(prop, [(1585, 732), (1615, 732), (1615, 750), (1585, 750)], seed + 13)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


def _build_nap(bubble_c, rx, ry, trails, seed):
    # 78번: 소파에 누워 낮잠. lie 자세 + 소파(좌우 팔걸이) + 베개 + 담요
    # (front 레이어, 다리 위에 덮인다) + 협탁·머그 + 벽 그림. 인물은 왼쪽(dx=-100).
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P._room_bg(bg, seed)
    d = bg.d
    # 벽 그림(왼쪽 벽, 말풍선 반대쪽): 액자 + 산 + 해.
    _P._rect_solid(bg, [(150, 280), (420, 280), (420, 460), (150, 460)], seed + 1)
    _P.stroke(d, [(180, 420), (250, 340), (320, 420)], value=(90, 90, 94), alpha=150,
              width=1.8, wob=0.8, seed=seed + 2, passes=1)
    _P.stroke(d, [(320, 420), (370, 370), (400, 420)], value=(110, 110, 114), alpha=130,
              width=1.6, wob=0.8, seed=seed + 3, passes=1)
    sun = _P.ellipse_poly(360, 320, 16, 16, n=18)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.6,
              seed=seed + 4, passes=1)
    # 소파: 좌판 + 좌우 팔걸이 + 다리 + 쿠션선.
    _P._rect_solid(prop, [(450, 690), (1700, 690), (1700, 820), (450, 820)], seed + 10)
    _P._rect_solid(prop, [(450, 560), (540, 560), (540, 820), (450, 820)], seed + 11)
    _P._rect_solid(prop, [(1610, 640), (1700, 640), (1700, 820), (1610, 820)], seed + 12)
    for xa in (500, 1650):
        _P.stroke(prop.d, [(xa, 820), (xa, 900)], value=(48, 48, 52), alpha=200,
                  width=2.4, wob=1.4, seed=seed + xa)
    _P.stroke(prop.d, [(560, 745), (1600, 745)], value=(100, 100, 104), alpha=130,
              width=1.5, wob=0.6, seed=seed + 13, passes=1)
    # 베개(머리 아래, 머리 왼쪽으로 살짝 나와 보이게).
    pillow = _P.ellipse_poly(610, 705, 85, 30, n=22)
    _P.solid(prop, [pillow])
    _P.stroke(prop.d, pillow + [pillow[0]], value=(70, 70, 74), alpha=180, width=2.2,
              wob=0.8, seed=seed + 14)
    # 협탁 + 머그(소파 왼쪽).
    _P._rect_solid(prop, [(200, 740), (400, 740), (400, 765), (200, 765)], seed + 15)
    for xa in (220, 380):
        _P.stroke(prop.d, [(xa, 765), (xa, 900)], value=(48, 48, 52), alpha=200,
                  width=2.4, wob=1.4, seed=seed + xa)
    _P._rect_solid(prop, [(270, 700), (310, 700), (310, 740), (270, 740)], seed + 16)
    _P.stroke(prop.d, [(310, 710), (326, 716), (322, 730)], value=(60, 60, 64),
              alpha=190, width=2.0, wob=0.6, seed=seed + 17, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "lie", "lie", (760, 640), -11.0, seed)
    # 담요: 다리 위에 덮인 천(front 레이어, 인물과 함께 이동한다).
    blanket = [(1100, 700), (1560, 710), (1540, 820), (1120, 815)]
    _P.solid(front, [blanket])
    _P.hatch(front.d, [blanket], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
             seed=seed + 20, dash=(16, 34, 8), width=1.5)
    _P.stroke(front.d, blanket + [blanket[0]], value=(44, 44, 48), alpha=215, width=2.6,
              wob=1.2, seed=seed + 21)
    _P.stroke(front.d, [(1160, 720), (1500, 730)], value=(100, 100, 104), alpha=140,
              width=1.5, wob=0.6, seed=seed + 22, passes=1, step=5)
    _P.stroke(front.d, [(1150, 770), (1490, 780)], value=(100, 100, 104), alpha=140,
              width=1.5, wob=0.6, seed=seed + 23, passes=1, step=5)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -100, 0)


def _build_walk_dog(bubble_c, rx, ry, trails, seed):
    # 79번: 개와 함께 걷기. 사람은 오른쪽(dx=+150, 왼쪽을 보고 걷는다),
    # 개는 왼쪽 앞에, 목줄이 손에서 개 머리까지 이어진다. 들판 + 오솔길 + 공.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    # 오솔길(발밑: 이동 후 뒷발 x 1340~1465까지 덮게 넓게).
    path = [(450, 1080), (1600, 1080), (1500, 905), (700, 905)]
    _P.hatch(d, [path], angle=3, spacing=34, value=(155, 155, 159), alpha=55,
             seed=seed + 1, dash=(14, 40, 26), width=1.4)
    _P.stroke(d, [(700, 905), (450, 1080)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 2, passes=1)
    _P.stroke(d, [(1500, 905), (1600, 1080)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 3, passes=1)
    # 개(왼쪽 앞, 왼쪽을 본다): 몸통 + 머리 + 귀 + 다리 + 꼬리.
    body = _P.ellipse_poly(640, 845, 105, 55, n=28, rot=0.1)
    dog_head = _P.ellipse_poly(520, 795, 45, 42, n=22)
    # 처진 귀(머리 뒤쪽에 붙은 네모 귀 — 뾰족 귀는 뿔처럼 보인다).
    ear = [(545, 758), (582, 752), (578, 800), (548, 796)]
    _P.solid(prop, [body, dog_head, ear])
    _P.stroke(prop.d, body + [body[0]], value=(60, 60, 64), alpha=200, width=2.4,
              wob=1.0, seed=seed + 4)
    _P.stroke(prop.d, dog_head + [dog_head[0]], value=(60, 60, 64), alpha=200, width=2.4,
              wob=1.0, seed=seed + 5)
    _P.stroke(prop.d, ear + [ear[0]], value=(60, 60, 64), alpha=200, width=2.2,
              wob=0.8, seed=seed + 6)
    _P.stroke(prop.d, _P.catmull([(505, 788), (512, 794), (520, 788)], 5),
              value=(40, 40, 44), alpha=220, width=2.2, wob=0.6, seed=seed + 7)
    _P.stroke(prop.d, [(560, 800), (580, 810)], value=(60, 60, 64), alpha=180,
              width=2.0, wob=0.6, seed=seed + 8, passes=1)
    for lx in (570, 700):
        _P.stroke(prop.d, [(lx, 880), (lx, 902)], value=(60, 60, 64), alpha=190,
                  width=2.2, wob=0.8, seed=seed + lx, passes=1)
    _P.stroke(prop.d, _P.catmull([(740, 820), (790, 790), (800, 740)], 8),
              value=(60, 60, 64), alpha=200, width=2.6, wob=0.8, seed=seed + 9)
    # 공(개 앞 바닥).
    ball = _P.ellipse_poly(400, 880, 16, 16, n=16)
    _P.solid(prop, [ball])
    _P.stroke(prop.d, ball + [ball[0]], value=(60, 60, 64), alpha=200, width=2.2,
              wob=0.6, seed=seed + 10, passes=1)
    # 나무(오른쪽 끝).
    tree = _P.blob(1750, 600, 90, 115, bumps=6, seed=seed + 20, amp=0.12)
    _P.solid(bg, [tree])
    _P.stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2,
              seed=seed + 21, passes=2, step=5)
    _P.stroke(d, [(1746, 710), (1750, 900)], value=(70, 70, 74), alpha=210, width=5.0,
              wob=1.0, seed=seed + 22)
    _P._custom_person(legs, torso, head, arm, handprop, "walk", "forward", (1000, 336), -11.0, seed)
    # 목줄: forward 손(850, 610)에서 개 목(표준 좌표 410, 800)까지 처지게.
    _P.stroke(handprop.d, _P.catmull([(850, 610), (640, 690), (410, 800)], 8),
              value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 30)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 150, 0)


def _build_jump(bubble_c, rx, ry, trails, seed):
    # 80번: 들판에서 점프. stand + up 팔 + 인물 전체를 dy=-120 들어 올려
    # 발이 땅에서 뜬다(그림자는 bg에 남아 땅에 있다). 해(왼쪽) + 구름(오른쪽).
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    # 해(왼쪽 상단, 말풍선 반대쪽).
    sun = _P.ellipse_poly(240, 170, 48, 48, n=28)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8,
              seed=seed + 1)
    # 구름(오른쪽 하늘, 말풍선 아래쪽).
    cloud = _P.blob(1560, 600, 90, 38, bumps=5, seed=seed + 2, amp=0.08)
    _P.solid(bg, [cloud])
    _P.stroke(d, cloud + [cloud[0]], value=(100, 100, 104), alpha=150, width=1.8,
              wob=0.8, seed=seed + 3, passes=1)
    # 발밑 속도선: 뜬 발(y 760~790) 아래 짧은 세로선.
    for (lx, ly_) in ((950, 830), (1050, 850), (1150, 830)):
        _P.stroke(d, [(lx, ly_), (lx, ly_ + 40)], value=(110, 110, 114), alpha=130,
                  width=1.8, wob=0.8, seed=seed + lx, passes=1, step=5)
    # 풀잎 몇 개.
    for (gx, gy) in ((300, 930), (700, 960), (1500, 940), (1800, 920)):
        _P.stroke(d, [(gx, gy), (gx + 8, gy - 26)], value=(120, 120, 124), alpha=120,
                  width=1.5, wob=0.8, seed=seed + gx, passes=1, step=4)
        _P.stroke(d, [(gx + 14, gy), (gx + 20, gy - 20)], value=(120, 120, 124),
                  alpha=110, width=1.4, wob=0.8, seed=seed + gx + 1, passes=1, step=4)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "up", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, -120)


CUSTOM_BUILDERS = {
    "running": _build_running,
    "yoga": _build_yoga,
    "swim": _build_swim,
    "stretch": _build_stretch,
    "hike": _build_hike,
    "skateboard": _build_skateboard,
    "taiji": _build_taiji,
    "nap": _build_nap,
    "walk_dog": _build_walk_dog,
    "jump": _build_jump,
}
