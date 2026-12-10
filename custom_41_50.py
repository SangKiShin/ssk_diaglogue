#!/usr/bin/env python3
"""41~50번 맞춤 빌더 (코디네이터 통합용).

pose_lib.py / gen_scenes.py / scene_*.py는 고치지 않는다.
규약: `import pose_lib as _P`만 하고 헬퍼는 속성으로 참조한다.
인물은 표준 좌표로 그린 뒤 dx, dy로 옮기고, 배경·가구(prop)는 절대좌표다.
"""
import pose_lib as _P


def _floor_hatch(d, seed):
    """바닥 해칭만 (벽선 없는 야외용)."""
    _P.hatch(d, [[(0, 900), (1920, 900), (1920, 1080), (0, 1080)]], angle=3, spacing=36,
             value=(158, 158, 162), alpha=50, seed=seed, dash=(14, 40, 26), width=1.4)


def _build_subway(bubble_c, rx, ry, trails, seed):
    # 41번: 전철 안. 인물은 왼쪽 긴 벤치 의자에 앉고, 말풍선은 오른쪽 상단.
    # 창밖 터널 창·손잡이 고리·수직 봉·노선 포스터가 전철 안을 만든다.
    # bench(1번)는 공원 벤치+나무, 여기는 실내 긴 의자+터널 창이다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    _P.stroke(d, [(60, 150), (1860, 150)], value=(120, 120, 124), alpha=90, width=1.6, wob=1.2, seed=seed + 2, passes=1)
    # 터널 창 3개(왼쪽만 — 오른쪽은 말풍선 자리라 비워 둔다) + 지나가는 빛 줄기.
    for (wx0, wx1) in ((100, 340), (380, 620), (660, 900)):
        frame = [(wx0, 200), (wx1, 200), (wx1, 380), (wx0, 380)]
        _P.stroke(d, frame + [frame[0]], value=(50, 50, 54), alpha=215, width=3.0, wob=1.2, seed=seed + wx0)
        _P.stroke(d, [(wx0 + (wx1 - wx0) // 2, 200), (wx0 + (wx1 - wx0) // 2, 380)],
                  value=(70, 70, 74), alpha=170, width=2.0, wob=0.8, seed=seed + wx0 + 1, passes=1)
        _P.stroke(d, [(wx0 + 20, 300), (wx1 - 20, 260)], value=(130, 130, 134), alpha=90, width=1.6,
                  wob=0.8, seed=seed + wx0 + 2, passes=1, step=6)
    # 천장에서 내려오는 손잡이 고리 3개.
    for gx in (250, 450, 650):
        _P.stroke(d, [(gx, 150), (gx, 235)], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + gx)
        loop = _P.ellipse_poly(gx, 262, 16, 22, n=18)
        _P.stroke(d, loop + [loop[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + gx + 1)
    # 긴 벤치 의자 + 등받이(절대좌표: 표준 bench를 dx=-300만큼 옮긴 값).
    _P._rect_solid(prop, [(356, 700), (1120, 700), (1120, 742), (356, 742)], seed + 10)
    _P._rect_solid(prop, [(980, 480), (1062, 480), (1062, 700), (980, 700)], seed + 11)
    for xa in (400, 1080):
        _P.stroke(prop.d, [(xa, 742), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    # 수직 봉 2개(말풍선 아래쪽에서만 보이게 아래부터) + 노선 포스터.
    for px in (1300, 1780):
        _P.stroke(prop.d, [(px, 540), (px, 900)], value=(50, 50, 54), alpha=210, width=3.0, wob=1.0, seed=seed + px)
    poster = [(1500, 580), (1720, 580), (1720, 760), (1500, 760)]
    _P.stroke(prop.d, poster + [poster[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=1.0, seed=seed + 20)
    for py in (620, 660, 700):
        _P.stroke(prop.d, [(1520, py), (1700, py)], value=(110, 110, 114), alpha=130, width=1.5, wob=0.6,
                  seed=seed + py, passes=1, step=5)
    dot = _P.ellipse_poly(1560, 600, 10, 10, n=14)
    _P.solid(prop, [dot])
    _P.stroke(prop.d, dot + [dot[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.6, seed=seed + 21)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -300, 0)


def _build_bus(bubble_c, rx, ry, trails, seed):
    # 42번: 버스 창가 자리. 왼쪽에 큰 창(밖은 도로·나무·집), 인물은 창을 본다.
    # subway와 다르게 의자는 등받이 있는 단석, 창이 왼쪽 벽 전체를 차지한다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 큰 창 + 창밖 풍경(선만 옅게 — 말풍선 쪽이 아니라 왼쪽이다).
    frame = [(120, 200), (720, 200), (720, 620), (120, 620)]
    _P.stroke(d, frame + [frame[0]], value=(50, 50, 54), alpha=215, width=3.0, wob=1.2, seed=seed + 2)
    _P.stroke(d, [(420, 200), (420, 620)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 3, passes=1)
    _P.stroke(d, [(120, 410), (720, 410)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 4, passes=1)
    _P.stroke(d, [(140, 520), (700, 520)], value=(120, 120, 124), alpha=100, width=1.6, wob=1.0, seed=seed + 5, passes=1)
    sun = _P.ellipse_poly(620, 280, 36, 36, n=28)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 6)
    tree = _P.blob(250, 470, 70, 80, bumps=6, seed=seed + 7, amp=0.12)
    _P.stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=170, width=2.2, wob=1.0, seed=seed + 8, passes=1)
    _P.stroke(d, [(248, 540), (252, 620)], value=(70, 70, 74), alpha=190, width=3.0, wob=0.8, seed=seed + 9)
    house = [(520, 470), (660, 470), (660, 560), (520, 560)]
    _P.stroke(d, house + [house[0]], value=(90, 90, 94), alpha=160, width=2.0, wob=0.8, seed=seed + 10, passes=1)
    _P.stroke(d, [(510, 470), (590, 420), (670, 470)], value=(90, 90, 94), alpha=160, width=2.0, wob=0.8, seed=seed + 11, passes=1)
    _P._rect_solid(bg, [(120, 620), (720, 620), (720, 644), (120, 644)], seed + 12)
    # 단석 의자 + 등받이(절대좌표: 표준 chair를 dx=-150만큼 옮긴 값).
    _P._rect_solid(prop, [(750, 706), (1090, 706), (1090, 742), (750, 742)], seed + 13)
    _P._rect_solid(prop, [(1070, 470), (1125, 470), (1125, 706), (1070, 706)], seed + 14)
    for xa in (800, 1050):
        _P.stroke(prop.d, [(xa, 742), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    # 수직 봉 2개(말풍선 아래) + 하차 벨 버튼.
    for px in (1250, 1780):
        _P.stroke(prop.d, [(px, 520), (px, 900)], value=(50, 50, 54), alpha=210, width=3.0, wob=1.0, seed=seed + px)
    _P.stroke(prop.d, [(1600, 600), (1660, 600), (1660, 660), (1600, 660)] + [(1600, 600)],
              value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 29, passes=1)
    bell = _P.ellipse_poly(1630, 630, 26, 26, n=22)
    _P.solid(prop, [bell])
    _P.stroke(prop.d, bell + [bell[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 30)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


def _build_station(bubble_c, rx, ry, trails, seed):
    # 43번: 플랫폼 벤치에 앉아 기차 기다리기. 말풍선은 왼쪽 상단, 기차는 오른쪽.
    # 지붕 들보·매달린 안내판·플랫폼 노란 선·전방 선로가 역을 만든다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    _P.stroke(d, [(1000, 140), (1860, 140)], value=(90, 90, 94), alpha=160, width=2.0, wob=1.2, seed=seed + 2, passes=1)
    for sx_ in (1150, 1550):
        _P.stroke(d, [(sx_, 140), (sx_, 260)], value=(90, 90, 94), alpha=150, width=1.8, wob=0.8, seed=seed + sx_, passes=1)
    # 매달린 안내판(오른쪽 상단, 말풍선과 반대쪽).
    sign = [(1300, 180), (1700, 180), (1700, 280), (1300, 280)]
    _P.stroke(d, sign + [sign[0]], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + 3)
    for lx in (1340, 1420, 1500, 1580, 1660):
        _P.stroke(d, [(lx, 240), (lx + 40, 240)], value=(100, 100, 104), alpha=150, width=1.6, wob=0.5, seed=seed + lx, passes=1, step=4)
    # 플랫폼 노란 안전선 + 전방 선로(바닥 아래쪽).
    _P.stroke(d, [(60, 880), (1860, 880)], value=(120, 120, 124), alpha=110, width=2.0, wob=1.0, seed=seed + 4, passes=1)
    for tx in range(120, 1860, 140):
        _P.stroke(d, [(tx, 940), (tx, 990)], value=(120, 120, 124), alpha=90, width=1.6, wob=0.6, seed=seed + tx, passes=1, step=5)
    _P.stroke(d, [(60, 940), (1860, 940)], value=(130, 130, 134), alpha=80, width=1.5, wob=1.0, seed=seed + 5, passes=1)
    _P.stroke(d, [(60, 990), (1860, 990)], value=(130, 130, 134), alpha=80, width=1.5, wob=1.0, seed=seed + 6, passes=1)
    # 벤치(절대좌표: 표준 bench를 dx=-250만큼 옮긴 값) + 등받이 가로판 3개.
    _P._rect_solid(prop, [(350, 700), (1150, 700), (1150, 742), (350, 742)], seed + 10)
    for py in (500, 560, 620):
        _P._rect_solid(prop, [(1030, py), (1112, py), (1112, py + 30), (1030, py + 30)], seed + 11 + py)
    for px in (1040, 1100):
        _P.stroke(prop.d, [(px, 500), (px, 700)], value=(50, 50, 54), alpha=200, width=2.2, wob=1.0, seed=seed + px)
    for xa in (400, 1100):
        _P.stroke(prop.d, [(xa, 742), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    # 다가오는 기차(오른쪽 배경): 차체 + 창 3개 + 전조등 + 바퀴.
    _P._rect_solid(prop, [(1250, 560), (1860, 560), (1860, 840), (1250, 840)], seed + 20)
    for (wx0, wx1) in ((1300, 1450), (1500, 1650), (1700, 1830)):
        win = [(wx0, 600), (wx1, 600), (wx1, 700), (wx0, 700)]
        _P.stroke(prop.d, win + [win[0]], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + wx0, passes=1)
    lamp = _P.ellipse_poly(1820, 780, 18, 18, n=18)
    _P.solid(prop, [lamp])
    _P.stroke(prop.d, lamp + [lamp[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.6, seed=seed + 21)
    for wx in (1350, 1650):
        wheel = _P.ellipse_poly(wx, 862, 30, 30, n=24)
        _P.stroke(prop.d, wheel + [wheel[0]], value=(50, 50, 54), alpha=210, width=2.6, wob=0.8, seed=seed + wx)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -250, 0)


def _build_street(bubble_c, rx, ry, trails, seed):
    # 44번: 횡단보도 앞에 서 있기. 말풍선 왼쪽 상단, 신호등 오른쪽.
    # 건물은 낮게(말풍선 아래), 횡단보도 줄무늬는 바닥 앞쪽에 둔다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "city", seed, (0, 0))
    d = bg.d
    # 횡단보도 줄무늬(바닥 y930~1060, 발 아래쪽).
    for zx in range(100, 1900, 220):
        stripe = [(zx, 930), (zx + 110, 930), (zx + 110, 1060), (zx, 1060)]
        _P.stroke(d, stripe + [stripe[0]], value=(120, 120, 124), alpha=100, width=1.6, wob=1.0, seed=seed + zx, passes=1)
    # 왼쪽 멀리 작은 차.
    car = [(180, 780), (420, 780), (420, 850), (180, 850)]
    _P.solid(prop, [car])
    _P.stroke(prop.d, car + [car[0]], value=(60, 60, 64), alpha=200, width=2.4, wob=1.0, seed=seed + 10)
    roof = [(230, 730), (370, 730), (390, 780), (210, 780)]
    _P.stroke(prop.d, roof + [roof[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + 11, passes=1)
    for wx in (235, 370):
        wheel = _P.ellipse_poly(wx, 858, 22, 22, n=20)
        _P.stroke(prop.d, wheel + [wheel[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + wx)
    # 신호등(오른쪽): 기둥 + 신호등 상자 + 빨강·초록 원.
    _P.stroke(prop.d, [(1550, 460), (1550, 900)], value=(50, 50, 54), alpha=210, width=3.2, wob=1.0, seed=seed + 20)
    _P._rect_solid(prop, [(1500, 300), (1620, 300), (1620, 460), (1500, 460)], seed + 21)
    red = _P.ellipse_poly(1560, 340, 18, 18, n=18)
    _P.stroke(prop.d, red + [red[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=0.6, seed=seed + 22, passes=1)
    green = _P.ellipse_poly(1560, 420, 18, 18, n=18)
    _P.solid(prop, [green])
    _P.stroke(prop.d, green + [green[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.6, seed=seed + 23)
    ped = [(1510, 500), (1600, 500), (1600, 560), (1510, 560)]
    _P.stroke(prop.d, ped + [ped[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=0.8, seed=seed + 24, passes=1)
    # 서기 몸통은 숙임이 어색해서 곧은 lotus 상체를 쓴다(plant 18번 선례).
    # lotus 상체 어깨(1058~1138)에 목이 닿게 머리도 +80 옮긴다.
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1080, 336), -11.0, seed,
                       torso_family="lotus")
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_bicycle(bubble_c, rx, ry, trails, seed):
    # 45번: 자전거 타기. 기존 수정 아이디어 재활용: 바퀴·안장은 prop(뒤),
    # 프레임·포크·핸들바·체인링은 prop_front(인물 앞)에 그린다.
    # 구성은 새로: 인물을 왼쪽으로 옮기고(dx=-200), 휠베이스를 길게,
    # 강변 도로(도로 띠+나무+햇살)를 배경으로 한다. 템플릿 bicycle은 들판 중앙이었다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    sun = _P.ellipse_poly(200, 210, 40, 40, n=28)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 2)
    # 도로 띠(지상 y855~955) + 중앙 점선.
    _P.stroke(d, [(60, 855), (1860, 855)], value=(120, 120, 124), alpha=100, width=1.6, wob=1.2, seed=seed + 3, passes=1)
    _P.stroke(d, [(60, 955), (1860, 955)], value=(120, 120, 124), alpha=100, width=1.6, wob=1.2, seed=seed + 4, passes=1)
    for dx_ in range(120, 1860, 180):
        _P.stroke(d, [(dx_, 905), (dx_ + 70, 905)], value=(130, 130, 134), alpha=90, width=1.6, wob=0.6,
                  seed=seed + dx_, passes=1, step=5)
    # 길가 나무 2그루(왼쪽 큰 나무 + 오른쪽 작은 나무).
    tree = _P.blob(420, 640, 90, 100, bumps=6, seed=seed + 5, amp=0.12)
    _P.stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2, seed=seed + 6, passes=1)
    _P.stroke(d, [(416, 730), (420, 855)], value=(70, 70, 74), alpha=210, width=5.0, wob=1.0, seed=seed + 7)
    tree2 = _P.blob(1720, 680, 60, 70, bumps=6, seed=seed + 8, amp=0.12)
    _P.stroke(d, tree2 + [tree2[0]], value=(84, 84, 88), alpha=170, width=2.2, wob=1.0, seed=seed + 9, passes=1)
    _P.stroke(d, [(1718, 740), (1720, 855)], value=(70, 70, 74), alpha=200, width=4.0, wob=1.0, seed=seed + 10)
    # 바퀴 2개 + 안장(prop, 절대좌표 = 표준 좌표 - 200).
    for (wx, wy) in ((640, 850), (1080, 850)):
        circ = _P.ellipse_poly(wx, wy, 65, 65, n=28)
        _P.stroke(prop.d, circ + [circ[0]], value=(50, 50, 54), alpha=215, width=2.6, wob=0.8, seed=seed + wx)
        _P.stroke(prop.d, [(wx - 8, wy), (wx + 8, wy)], value=(70, 70, 74), alpha=150, width=1.6,
                  wob=0.5, seed=seed + wx + 1, passes=1, step=4)
    _P._rect_solid(prop, [(920, 690), (985, 690), (985, 714), (920, 714)], seed + 20)
    _P.stroke(prop.d, [(955, 714), (955, 752)], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 21)
    # 프레임 일체(prop_front, 표준 좌표 — _custom_finish가 dx만큼 함께 옮긴다).
    fd = front.d
    _P.stroke(fd, [(840, 850), (852, 655)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.9, seed=seed + 30)
    _P.stroke(fd, [(852, 655), (850, 612)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.7, seed=seed + 31)
    _P.stroke(fd, [(832, 614), (868, 610)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.7, seed=seed + 32)
    _P.stroke(fd, [(852, 655), (1120, 700)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.9, seed=seed + 33)
    _P.stroke(fd, [(852, 655), (1080, 850)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.9, seed=seed + 34)
    _P.stroke(fd, [(1120, 700), (1080, 850)], value=(44, 44, 48), alpha=220, width=2.8, wob=0.9, seed=seed + 35)
    ring = _P.ellipse_poly(1080, 850, 34, 34, n=24)
    _P.stroke(fd, ring + [ring[0]], value=(50, 50, 54), alpha=215, width=2.6, wob=0.8, seed=seed + 36)
    _P.stroke(fd, [(1080, 816), (1280, 850)], value=(60, 60, 64), alpha=180, width=2.0, wob=0.8, seed=seed + 37, passes=1)
    _P.stroke(fd, [(1080, 884), (1280, 850)], value=(60, 60, 64), alpha=180, width=2.0, wob=0.8, seed=seed + 38, passes=1)
    _P.stroke(fd, [(1080, 850), (880, 878)], value=(50, 50, 54), alpha=210, width=2.6, wob=0.8, seed=seed + 39)
    _P.stroke(fd, [(1080, 850), (1210, 830)], value=(50, 50, 54), alpha=210, width=2.6, wob=0.8, seed=seed + 40)
    _P._rect_solid(front, [(860, 872), (900, 872), (900, 884), (860, 884)], seed + 41)
    _P._rect_solid(front, [(1192, 824), (1232, 824), (1232, 836), (1192, 836)], seed + 42)
    _P._custom_person(legs, torso, head, arm, handprop, "walk", "forward", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -200, 0)


def _build_walk(bubble_c, rx, ry, trails, seed):
    # 46번: 골목길을 걷기. 양쪽 건물 벽이 골목을 만들고, 가운데가 열린 하늘이다.
    # 말풍선은 왼쪽 상단, 인물은 오른쪽으로 치우쳐 걷는다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _floor_hatch(d, seed)
    # 원근 바닥선(소실점 960,700에서 아래 양쪽으로).
    for (x0, y0, x1, y1) in ((960, 700, 200, 1080), (960, 700, 1720, 1080), (960, 700, 960, 1080)):
        _P.stroke(d, [(x0, y0), (x1, y1)], value=(140, 140, 144), alpha=70, width=1.4, wob=1.0,
                  seed=seed + x1, passes=1, step=6)
    # 왼쪽 벽(문+창) + 오른쪽 벽(창+배수관).
    _P._rect_solid(prop, [(80, 480), (400, 480), (400, 900), (80, 900)], seed + 10)
    _P.hatch(prop.d, [[(80, 480), (400, 480), (400, 900), (80, 900)]], angle=-40, spacing=12,
             value=(132, 132, 136), alpha=45, seed=seed + 11, dash=(16, 34, 8), width=1.5)
    door = [(180, 600), (330, 600), (330, 900), (180, 900)]
    _P.stroke(prop.d, door + [door[0]], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + 12)
    _P.stroke(prop.d, [(255, 600), (255, 900)], value=(80, 80, 84), alpha=150, width=1.6, wob=0.6, seed=seed + 13, passes=1)
    win = [(200, 520), (320, 520), (320, 590), (200, 590)]
    _P.stroke(prop.d, win + [win[0]], value=(60, 60, 64), alpha=190, width=2.2, wob=0.8, seed=seed + 14, passes=1)
    _P.stroke(prop.d, [(260, 520), (260, 590)], value=(80, 80, 84), alpha=150, width=1.6, wob=0.6, seed=seed + 15, passes=1)
    _P._rect_solid(prop, [(1520, 420), (1840, 420), (1840, 900), (1520, 900)], seed + 16)
    win2 = [(1600, 500), (1760, 500), (1760, 640), (1600, 640)]
    _P.stroke(prop.d, win2 + [win2[0]], value=(60, 60, 64), alpha=190, width=2.2, wob=0.8, seed=seed + 17, passes=1)
    _P.stroke(prop.d, [(1680, 500), (1680, 640)], value=(80, 80, 84), alpha=150, width=1.6, wob=0.6, seed=seed + 18, passes=1)
    _P.stroke(prop.d, [(1820, 420), (1820, 900)], value=(70, 70, 74), alpha=190, width=2.6, wob=1.0, seed=seed + 19)
    # 왼쪽 벽 밑 화분.
    _P._rect_solid(prop, [(350, 830), (450, 830), (450, 900), (350, 900)], seed + 20)
    for (lx, ly_, r, lean) in ((375, 790, 22, -14), (405, 770, 26, 8), (430, 795, 20, 18)):
        leaf = _P.ellipse_poly(lx, ly_, r, r * 1.5, n=16, rot=lean * 0.02)
        _P.stroke(prop.d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8, seed=seed + lx, passes=1)
    # 걷기 몸통도 숙임이 어색해서 곧은 lotus 상체를 쓴다. 머리 +80.
    _P._custom_person(legs, torso, head, arm, handprop, "walk", "down", (1080, 336), -11.0, seed,
                       torso_family="lotus")
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 150, 0)


def _build_bridge(bubble_c, rx, ry, trails, seed):
    # 47번: 다리 난간에 기대어 강 보기. 난간은 prop_front(인물 앞)에 그려
    # 팔이 난간 위로 넘어간 모습이 된다. rooftop(8번) 난간은 옥상 밤 도시,
    # 여기는 낮 강 + 먼 둑 나무다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "water", seed, (0, 0))
    d = bg.d
    # 먼 둑 나무 2그루(수평선 y700에 뿌리를 둔다 — 줄기가 짧으면 둥둥 뜬다).
    for (tx, tr) in ((250, 70), (1650, 85)):
        tree = _P.blob(tx, 600, tr, tr * 1.3, bumps=6, seed=seed + tx, amp=0.12)
        _P.stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=180, width=2.2, wob=1.0, seed=seed + tx + 1, passes=1)
        _P.stroke(d, [(tx - 3, 660), (tx, 720)], value=(70, 70, 74), alpha=200, width=4.0, wob=0.8, seed=seed + tx + 2)
    # 다리 바닥선.
    _P.stroke(prop.d, [(60, 900), (1860, 900)], value=(90, 90, 94), alpha=150, width=2.0, wob=1.2, seed=seed + 10, passes=1)
    # 난간(prop_front, 표준 좌표 — _custom_finish가 dx만큼 함께 옮긴다).
    for yy in (700, 800):
        _P.stroke(front.d, [(300, yy), (1800, yy)], value=(46, 46, 50), alpha=220, width=3.0, wob=1.0, seed=seed + yy)
    for px in (300, 650, 1000, 1350, 1700):
        _P.stroke(front.d, [(px, 700), (px, 902)], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + px)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -100, 0)


def _build_market(bubble_c, rx, ry, trails, seed):
    # 48번: 시장 가판대 앞에 서기. 왼쪽에 줄무늬 천막+카운터+과일,
    # 인물은 오른쪽에 서서 가판대 쪽으로 손을 뻗는다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _floor_hatch(d, seed)
    # 먼 가판대 실루엣(오른쪽 뒤, 말풍선 아래).
    _P.stroke(d, [(1520, 640), (1850, 640), (1850, 700), (1520, 700)] + [(1520, 640)],
             value=(110, 110, 114), alpha=130, width=2.0, wob=1.0, seed=seed + 2, passes=1)
    _P.stroke(d, [(1560, 700), (1560, 900)], value=(110, 110, 114), alpha=120, width=1.8, wob=0.8, seed=seed + 3, passes=1)
    _P.stroke(d, [(1810, 700), (1810, 900)], value=(110, 110, 114), alpha=120, width=1.8, wob=0.8, seed=seed + 4, passes=1)
    # 천막(줄무늬) + 기둥.
    awn = [(100, 280), (1100, 280), (1050, 380), (150, 380)]
    _P.solid(prop, [awn])
    _P.hatch(prop.d, [awn], angle=90, spacing=14, value=(132, 132, 136), alpha=55, seed=seed + 5,
             dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, awn + [awn[0]], value=(46, 46, 50), alpha=215, width=2.6, wob=1.2, seed=seed + 6)
    for px in (150, 1050):
        _P.stroke(prop.d, [(px, 380), (px, 680)], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + px)
    # 카운터 + 상판.
    _P._rect_solid(prop, [(150, 700), (1050, 700), (1050, 900), (150, 900)], seed + 10)
    _P._rect_solid(prop, [(130, 680), (1070, 680), (1070, 710), (130, 710)], seed + 11)
    # 과일 더미: 사과(왼쪽)·오렌지(가운데) + 바구니(오른쪽, 손 아래).
    for (cx_, cy_, r) in ((300, 640, 28), (360, 650, 26), (330, 608, 24)):
        circ = _P.ellipse_poly(cx_, cy_, r, r, n=20)
        _P.solid(prop, [circ])
        _P.stroke(prop.d, circ + [circ[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + cx_)
    for (cx_, cy_, r) in ((600, 645, 26), (660, 650, 24), (630, 612, 22)):
        circ = _P.ellipse_poly(cx_, cy_, r, r, n=20)
        _P.stroke(prop.d, circ + [circ[0]], value=(60, 60, 64), alpha=190, width=2.2, wob=0.8, seed=seed + cx_, passes=1)
    _P._rect_solid(prop, [(850, 620), (1000, 620), (1000, 680), (850, 680)], seed + 20)
    for (lx, ly_) in ((880, 600), (920, 585), (960, 600)):
        leaf = _P.ellipse_poly(lx, ly_, 20, 12, n=14, rot=-0.4)
        _P.stroke(prop.d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8, seed=seed + lx, passes=1)
    # 서서 고르는 자세라 곧은 lotus 상체를 쓴다. 머리 +80.
    # 인물을 dx=100으로 둬 머리가 말풍선 왼쪽 가장자리와 안 겹치게 한다.
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1080, 336), -11.0, seed,
                       torso_family="lotus")
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 100, 0)


def _build_bookstore(bubble_c, rx, ry, trails, seed):
    # 49번: 책장 앞에서 책 고르기. 왼쪽에 4단 책장(책등 줄),
    # 인물은 오른쪽에 서서 왼손... 오른팔을 뻗어 책을 든다. library(9번)는
    # 책상 위 책더미에서 읽는 앉은 자세, 여기는 서서 책장 앞이다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 책장 틀 + 4단 선반 + 책등.
    _P._rect_solid(prop, [(150, 200), (900, 200), (900, 900), (150, 900)], seed + 10)
    for sy in (380, 560, 740):
        _P.stroke(prop.d, [(150, sy), (900, sy)], value=(70, 70, 74), alpha=180, width=2.0, wob=0.8, seed=seed + sy, passes=1)
    for sy in (380, 560, 740, 900):
        for bx in range(180, 880, 38):
            hgt = 80 + (bx % 3) * 12
            _P.stroke(prop.d, [(bx, sy - hgt), (bx, sy)], value=(70, 70, 74), alpha=170, width=1.8,
                      wob=0.6, seed=seed + bx + sy, passes=1, step=4)
    # 기울어진 책 한 권(2단).
    _P.stroke(prop.d, [(700, 470), (730, 560)], value=(60, 60, 64), alpha=190, width=2.2, wob=0.8, seed=seed + 30)
    _P.stroke(prop.d, [(730, 470), (760, 560)], value=(60, 60, 64), alpha=190, width=2.2, wob=0.8, seed=seed + 31)
    # 바닥 책 더미 + 벽 포스터(오른쪽, 말풍선 아래).
    _P._rect_solid(prop, [(1600, 820), (1800, 820), (1800, 850), (1600, 850)], seed + 40)
    _P._rect_solid(prop, [(1620, 790), (1780, 790), (1780, 820), (1620, 820)], seed + 41)
    _P._rect_solid(prop, [(1640, 760), (1760, 760), (1760, 790), (1640, 790)], seed + 42)
    poster = [(1650, 520), (1850, 520), (1850, 700), (1650, 700)]
    _P.stroke(prop.d, poster + [poster[0]], value=(60, 60, 64), alpha=190, width=2.2, wob=1.0, seed=seed + 43, passes=1)
    for py in (570, 610, 650):
        _P.stroke(prop.d, [(1670, py), (1830, py)], value=(110, 110, 114), alpha=130, width=1.5, wob=0.6,
                  seed=seed + py, passes=1, step=5)
    # 서서 책 고르는 자세라 곧은 lotus 상체를 쓴다. 머리 +80.
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1080, 336), -11.0, seed,
                       handprop_kind="book", hand=_P.HAND_POS["forward"], torso_family="lotus")
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 200, 0)


def _build_street_cafe(bubble_c, rx, ry, trails, seed):
    # 50번: 노천 테이블에 앉기. 왼쪽 큰 나무 그늘 + 둥근 테이블 + 빈 의자,
    # 인물은 오른쪽에 앉아 컵을 든다. coffee(5번)는 실내 테이블 앉은 자세,
    # 여기는 야외 거리·나무·빈 의자가 있다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "city", seed, (0, 0))
    d = bg.d
    # 왼쪽 큰 나무(그늘): 수관 + 줄기.
    tree = _P.blob(250, 280, 130, 110, bumps=6, seed=seed + 2, amp=0.12)
    _P.solid(bg, [tree])
    _P.stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2, seed=seed + 3, passes=1)
    _P.stroke(d, [(246, 380), (250, 900)], value=(70, 70, 74), alpha=210, width=5.0, wob=1.0, seed=seed + 4)
    # 빈 의자(테이블 맞은편) + 둥근 테이블 + 테이블 위 작은 컵.
    _P._rect_solid(prop, [(380, 700), (580, 700), (580, 742), (380, 742)], seed + 10)
    _P._rect_solid(prop, [(330, 520), (370, 520), (370, 700), (330, 700)], seed + 11)
    _P._rect_solid(prop, [(550, 680), (1000, 680), (1000, 710), (550, 710)], seed + 12)
    _P.stroke(prop.d, [(775, 710), (775, 900)], value=(48, 48, 52), alpha=200, width=2.6, wob=1.2, seed=seed + 13)
    base = _P.ellipse_poly(775, 902, 90, 12, n=22)
    _P.stroke(prop.d, base + [base[0]], value=(70, 70, 74), alpha=170, width=2.0, wob=0.8, seed=seed + 14, passes=1)
    cup = [(650, 630), (700, 630), (694, 680), (656, 680)]
    _P.solid(prop, [cup])
    _P.stroke(prop.d, cup + [cup[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + 15)
    # 앉는 의자(절대좌표: 표준 chair를 dx=+100만큼 옮긴 값).
    _P._rect_solid(prop, [(1000, 700), (1340, 700), (1340, 742), (1000, 742)], seed + 16)
    _P._rect_solid(prop, [(1380, 498), (1462, 498), (1462, 700), (1380, 700)], seed + 17)
    for xa in (1050, 1300):
        _P.stroke(prop.d, [(xa, 742), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.4, seed=seed + xa)
    # 오른쪽 화분.
    _P._rect_solid(prop, [(1650, 820), (1750, 820), (1750, 900), (1650, 900)], seed + 20)
    for (lx, ly_) in ((1680, 780), (1710, 760), (1735, 785)):
        leaf = _P.ellipse_poly(lx, ly_, 20, 26, n=16, rot=0.3)
        _P.stroke(prop.d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8, seed=seed + lx, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -11.0, seed,
                       handprop_kind="cup", hand=_P.HAND_POS["forward"])
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 100, 0)


CUSTOM_BUILDERS = {
    "subway": _build_subway,
    "bus": _build_bus,
    "station": _build_station,
    "street": _build_street,
    "bicycle": _build_bicycle,
    "walk": _build_walk,
    "bridge": _build_bridge,
    "market": _build_market,
    "bookstore": _build_bookstore,
    "street_cafe": _build_street_cafe,
}
