#!/usr/bin/env python3
"""31~40번 맞춤 빌더 — 11~20번과 같은 규약으로 pose_lib을 건드리지 않고
이 파일 하나만으로 다시 그린다. 통합은 코디네이터가 한다.

규약: 각 빌더는 (bubble_c, rx, ry, trails, seed)를 받아 L을 반환한다.
인물은 표준 좌표로 그린 뒤 _custom_finish가 (dx, dy)만큼 옮긴다.
배경·가구(prop)는 절대좌표 그대로. 루프 변수명이 인자 rx, ry를
가리지 않게 주의한다.
"""
import pose_lib as _P


def _build_beach(bubble_c, rx, ry, trails, seed):
    # 31번: 모래에 앉아 파도를 본다. 인물은 왼쪽(dx=-250), 말풍선은 오른쪽.
    # 수평선+파도(배경), 모래사장·수건·양동이·불가사리(절대좌표).
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "water", seed, (0, 0))
    d = bg.d
    sun = _P.ellipse_poly(230, 170, 42, 42, n=28)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 2)
    for (sx0, sy0, sx1, sy1) in ((180, 110, 140, 70), (280, 110, 320, 70), (230, 100, 230, 55)):
        _P.stroke(d, [(sx0, sy0), (sx1, sy1)], value=(120, 120, 124), alpha=120, width=1.6,
                  wob=0.6, seed=seed + sx0, passes=1)
    # 파도 포말 곡선(수평선 아래).
    for wy in (740, 790, 840):
        _P.stroke(d, _P.catmull([(100, wy), (500, wy - 14), (900, wy + 6), (1400, wy - 10), (1830, wy)],
                                10), value=(130, 130, 134), alpha=110, width=1.6, wob=1.0,
                  seed=seed + wy, passes=1)
    # 모래사장.
    sand = [(0, 880), (1920, 880), (1920, 1080), (0, 1080)]
    _P.solid(prop, [sand])
    _P.hatch(prop.d, [sand], angle=3, spacing=34, value=(155, 155, 159), alpha=50,
             seed=seed + 10, dash=(14, 40, 26), width=1.4)
    _P.stroke(prop.d, [(0, 880), (1920, 880)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 11, passes=1)
    # 모래 언덕(인물 엉덩이 아래 — 앉은 자세 엉덩이 y 650~690이 닿는다).
    dune = [(600, 900), (700, 770), (850, 705), (1100, 700), (1220, 790), (1260, 900)]
    _P.solid(prop, [dune])
    _P.hatch(prop.d, [dune], angle=-40, spacing=12, value=(132, 132, 136), alpha=50,
             seed=seed + 12, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, _P.catmull(dune, 8), value=(46, 46, 50), alpha=200, width=2.4, wob=1.2,
              seed=seed + 13)
    # 양동이 + 삽(오른쪽 모래 위).
    bucket = [(1240, 800), (1330, 800), (1320, 880), (1250, 880)]
    _P.solid(prop, [bucket])
    _P.stroke(prop.d, bucket + [bucket[0]], value=(46, 46, 50), alpha=220, width=2.6, wob=0.8, seed=seed + 13)
    _P.stroke(prop.d, _P.catmull([(1240, 800), (1285, 750), (1330, 800)], 6),
              value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 14, passes=1)
    _P.stroke(prop.d, [(1360, 800), (1400, 730)], value=(50, 50, 54), alpha=210, width=2.4,
              wob=0.8, seed=seed + 15)
    spade = [(1388, 700), (1412, 700), (1400, 732)]
    _P.solid(prop, [spade])
    _P.stroke(prop.d, spade + [spade[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + 16)
    # 불가사리 + 조개(왼쪽 모래 위).
    star = [(450, 930), (462, 958), (492, 960), (468, 978), (476, 1006),
            (450, 990), (424, 1006), (432, 978), (408, 960), (438, 958)]
    _P.stroke(prop.d, star + [star[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=0.8,
              seed=seed + 17, passes=1)
    for (cx0, cy0, cr) in ((1420, 950, 22), (1560, 985, 18), (1700, 945, 16)):
        shell = _P.ellipse_poly(cx0, cy0, cr, cr // 2 + 6, n=18)
        _P.stroke(prop.d, shell + [shell[0]], value=(90, 90, 94), alpha=160, width=1.8, wob=0.8,
                  seed=seed + cx0, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -250, 0)


def _build_pier(bubble_c, rx, ry, trails, seed):
    # 32번: 부두 끝(오른쪽)에 앉아 다리를 흔든다. 데크 위 다리가
    # 데크 아래 물 쪽으로 늘어진다. 말풍선은 왼쪽, 먼 배·갈매기·밧줄.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "water", seed, (0, 0))
    d = bg.d
    # 먼 배(부두 왼쪽 물 위 — 데크 위에 두면 부두에 올려진 것처럼 보인다).
    hull = [(120, 820), (330, 820), (300, 852), (150, 852)]
    _P.solid(bg, [hull])
    _P.stroke(d, hull + [hull[0]], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 2)
    _P.stroke(d, [(225, 820), (225, 720)], value=(60, 60, 64), alpha=190, width=2.0, wob=0.6,
              seed=seed + 3, passes=1)
    sail = [(230, 725), (230, 815), (320, 815)]
    _P.solid(bg, [sail])
    _P.stroke(d, sail + [sail[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=0.8, seed=seed + 4)
    # 갈매기(오른쪽 하늘, 말풍선 밖).
    for (gx0, gy0) in ((1100, 220), (1250, 180), (1400, 240)):
        _P.stroke(d, [(gx0, gy0), (gx0 + 14, gy0 - 10), (gx0 + 28, gy0)],
                  value=(90, 90, 94), alpha=170, width=1.8, wob=0.6, seed=seed + gx0, passes=1)
    # 부두 데크 + 기둥.
    _P._rect_solid(prop, [(250, 690), (1750, 690), (1750, 770), (250, 770)], seed + 10)
    _P.hatch(prop.d, [[(250, 690), (1750, 690), (1750, 770), (250, 770)]], angle=0, spacing=10,
             value=(140, 140, 144), alpha=60, seed=seed + 11, dash=(12, 30, 8), width=1.4)
    for px in range(370, 1750, 120):
        _P.stroke(prop.d, [(px, 692), (px, 768)], value=(100, 100, 104), alpha=130, width=1.5,
                  wob=0.6, seed=seed + px, passes=1)
    for (px0, px1) in ((350, 390), (900, 940), (1600, 1640)):
        _P._rect_solid(prop, [(px0, 770), (px1, 770), (px1, 920), (px0, 920)], seed + px0)
    _P.stroke(prop.d, [(350, 840), (1640, 840)], value=(90, 90, 94), alpha=140, width=1.8,
              wob=0.8, seed=seed + 20, passes=1)
    # 밧줄 코일(데크 왼쪽 위).
    coil = _P.ellipse_poly(600, 722, 55, 16, n=24)
    _P.stroke(prop.d, coil + [coil[0]], value=(60, 60, 64), alpha=190, width=2.2, wob=0.8,
              seed=seed + 21, passes=1)
    coil2 = _P.ellipse_poly(600, 722, 32, 9, n=20)
    _P.stroke(prop.d, coil2 + [coil2[0]], value=(80, 80, 84), alpha=160, width=1.8, wob=0.6,
              seed=seed + 22, passes=1)
    # 등롱 기둥(데크 왼쪽 끝, 말풍선 아래쪽).
    _P.stroke(prop.d, [(300, 560), (300, 690)], value=(50, 50, 54), alpha=210, width=2.6,
              wob=0.8, seed=seed + 23)
    _P._rect_solid(prop, [(278, 520), (322, 520), (322, 560), (278, 560)], seed + 24)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 350, 0)


def _build_boat(bubble_c, rx, ry, trails, seed):
    # 33번: 작은 배에 앉아 노를 젓는다. 선체 앞벽은 front 레이어에 그려
    # 다리 아랫부분을 가리고, 노도 front에 그려 손에 닿게 한다.
    # 말풍선은 왼쪽 위, 먼 물가·태양은 오른쪽.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "water", seed, (0, 0))
    d = bg.d
    sun = _P.ellipse_poly(1700, 200, 40, 40, n=28)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 2)
    # 먼 물가 나무줄기(수평선 위, 왼쪽).
    for (tx0, ty0, tr) in ((180, 660, 34), (300, 670, 26), (420, 665, 30)):
        tree = _P.blob(tx0, ty0, tr, tr * 1.2, bumps=5, seed=seed + tx0, amp=0.12)
        _P.solid(bg, [tree])
        _P.stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=170, width=2.0, wob=1.0,
                  seed=seed + tx0 + 1, passes=1)
        _P.stroke(d, [(tx0, ty0 + tr), (tx0, 700)], value=(70, 70, 74), alpha=180, width=2.4,
                  wob=0.8, seed=seed + tx0 + 2, passes=1)
    # 선체(뒷벽·바닥은 prop, 앞벽은 front).
    hull_back = [(450, 780), (1550, 780), (1480, 900), (520, 900)]
    _P.solid(prop, [hull_back])
    _P.stroke(prop.d, hull_back + [hull_back[0]], value=(46, 46, 50), alpha=220, width=2.8,
              wob=1.0, seed=seed + 10)
    _P.stroke(prop.d, [(450, 780), (1550, 780)], value=(70, 70, 74), alpha=170, width=2.0,
              wob=0.6, seed=seed + 11, passes=1)
    # 물결(선체 양옆).
    for (wx0, wy0) in ((250, 930), (1600, 940), (300, 980), (1550, 990)):
        _P.stroke(prop.d, [(wx0, wy0), (wx0 + 110, wy0 + 4)], value=(130, 130, 134), alpha=110,
                  width=1.5, wob=0.8, seed=seed + wx0, passes=1, step=5)
    # 선체 앞벽(인물 다리를 가린다) + 노.
    wall = [(450, 800), (1550, 800), (1480, 910), (520, 910)]
    _P.solid(front, [wall])
    _P.hatch(front.d, [wall], angle=-40, spacing=12, value=(132, 132, 136), alpha=50,
             seed=seed + 12, dash=(16, 34, 8), width=1.5)
    _P.stroke(front.d, wall + [wall[0]], value=(46, 46, 50), alpha=220, width=2.8, wob=1.0,
              seed=seed + 13)
    _P.stroke(front.d, [(470, 810), (1530, 810)], value=(90, 90, 94), alpha=150, width=1.8,
              wob=0.8, seed=seed + 14, passes=1)
    # 노: 손(850,610)에서 물(1250,850)로. 손잡이·날.
    _P.stroke(front.d, [(850, 610), (1250, 850)], value=(48, 48, 52), alpha=215, width=3.0,
              wob=0.8, seed=seed + 15)
    blade = _P.ellipse_poly(1280, 872, 46, 16, n=20, rot=0.7)
    _P.solid(front, [blade])
    _P.stroke(front.d, blade + [blade[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8,
              seed=seed + 16)
    for (dx0, dy0) in ((1240, 900), (1300, 910), (1200, 920)):
        drop = _P.ellipse_poly(dx0, dy0, 5, 8, n=12)
        _P.stroke(front.d, drop + [drop[0]], value=(90, 90, 94), alpha=160, width=1.6, wob=0.5,
                  seed=seed + dx0, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_fishing(bubble_c, rx, ry, trails, seed):
    # 34번: 강가 바위에 앉아(무릎 세운 자세) 낚싯대를 든다.
    # 인물은 왼쪽(dx=-200), 말풍선은 오른쪽. 찌·갈대·뛰는 물고기.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "water", seed, (0, 0))
    d = bg.d
    # 먼 언덕(수평선 위).
    _P.stroke(d, _P.catmull([(60, 700), (300, 660), (600, 692), (900, 668), (1200, 696), (1830, 672)],
                            10), value=(130, 130, 134), alpha=100, width=1.6, wob=1.2,
              seed=seed + 2, passes=1)
    # 강가 둑(왼쪽) — 바위가 물 위에 뜬 판처럼 보이지 않게 땅을 깐다.
    bank = [(0, 880), (1250, 860), (1250, 1080), (0, 1080)]
    _P.solid(prop, [bank])
    _P.hatch(prop.d, [bank], angle=3, spacing=34, value=(155, 155, 159), alpha=50,
             seed=seed + 9, dash=(14, 40, 26), width=1.4)
    _P.stroke(prop.d, [(0, 880), (1250, 860)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 10, passes=1)
    # 바위(둥글게 솟은 형태 — 인물 엉덩이 아래, 이동 후 엉덩이 x 860~900, y 830~850).
    rock = [(420, 900), (480, 838), (700, 818), (1000, 822), (1120, 862), (1150, 900)]
    _P.solid(prop, [rock])
    _P.hatch(prop.d, [rock], angle=-40, spacing=12, value=(132, 132, 136), alpha=50,
             seed=seed + 11, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, _P.catmull(rock, 8), value=(46, 46, 50), alpha=220, width=2.8, wob=1.2,
              seed=seed + 12)
    _P.stroke(prop.d, [(700, 830), (760, 870), (740, 898)], value=(90, 90, 94), alpha=140,
              width=1.6, wob=0.8, seed=seed + 13, passes=1)
    # 찌(낚싯줄 끝 아래 물 위) + 파문.
    bob = _P.ellipse_poly(240, 545, 10, 14, n=14)
    _P.solid(prop, [bob])
    _P.stroke(prop.d, bob + [bob[0]], value=(60, 60, 64), alpha=200, width=2.0, wob=0.6, seed=seed + 13)
    for (rrx, rry) in ((40, 8), (70, 13), (105, 19)):
        ring = _P.ellipse_poly(240, 560, rrx, rry, n=24)
        _P.stroke(prop.d, ring + [ring[0]], value=(120, 120, 124), alpha=120, width=1.5, wob=0.8,
                  seed=seed + rrx, passes=1)
    # 뛰는 물고기(왼쪽 열린 물 위, 다리에 가리지 않게) + 물방울.
    _P.stroke(prop.d, _P.catmull([(180, 820), (220, 780), (270, 775), (310, 800), (320, 830)], 8),
              value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 14, passes=1)
    _P.stroke(prop.d, [(320, 830), (350, 810)], value=(70, 70, 74), alpha=180, width=2.0,
              wob=0.6, seed=seed + 15, passes=1)
    for (dx0, dy0) in ((170, 840), (330, 845), (250, 760)):
        drop = _P.ellipse_poly(dx0, dy0, 5, 8, n=12)
        _P.stroke(prop.d, drop + [drop[0]], value=(90, 90, 94), alpha=160, width=1.6, wob=0.5,
                  seed=seed + dx0, passes=1)
    # 갈대(오른쪽 강가, 말풍선 아래쪽 y 560부터).
    for (gx0, gh) in ((1650, 340), (1720, 300), (1790, 330)):
        _P.stroke(prop.d, [(gx0, 900), (gx0 + 12, 900 - gh)], value=(70, 70, 74), alpha=190,
                  width=2.2, wob=1.0, seed=seed + gx0)
        _P.stroke(prop.d, [(gx0 - 18, 900), (gx0 + 4, 900 - gh + 40)], value=(90, 90, 94),
                  alpha=150, width=1.8, wob=0.8, seed=seed + gx0 + 1, passes=1)
        tip = _P.ellipse_poly(gx0 + 12, 900 - gh - 12, 10, 26, n=16)
        _P.solid(prop, [tip])
        _P.stroke(prop.d, tip + [tip[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.6,
                  seed=seed + gx0 + 2)
    # 갈대 밑 둑(오른쪽) — 갈대가 물 위에 뜨지 않게.
    mound = _P.ellipse_poly(1720, 898, 140, 16, n=24)
    _P.solid(prop, [mound])
    _P.stroke(prop.d, mound + [mound[0]], value=(100, 100, 104), alpha=140, width=1.8, wob=1.0,
              seed=seed + 40, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit_knee", "rest", (980, 410), -22.0, seed,
                      handprop_kind="fishing", hand=_P.HAND_POS["knee"])
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -200, 0)


def _build_rain(bubble_c, rx, ry, trails, seed):
    # 35번: 우산을 쓰고 선다. 우산은 front에 직접 그려 머리 위로
    # 높게 띄운다(공용 umbrella 손소품은 캐노피가 머리를 덮는다).
    # 인물은 왼쪽(dx=-250), 말풍선은 오른쪽. 빗줄기·웅덩이·가로등.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    # 빗줄기: 말풍선 영역(x 1010~1890, y 70~490)은 피한다.
    rnd = _P.random.Random(35)
    for i in range(70):
        px0 = rnd.uniform(60, 1860)
        py0 = rnd.uniform(120, 860)
        if 1010 < px0 < 1890 and 70 < py0 < 490:
            continue
        _P.stroke(d, [(px0, py0), (px0 - 8, py0 + 34)], value=(110, 110, 114), alpha=120,
                  width=1.6, wob=0.6, seed=seed + 100 + i, passes=1, step=4)
    # 보도(땅).
    walk = [(0, 880), (1920, 880), (1920, 1080), (0, 1080)]
    _P.solid(prop, [walk])
    _P.hatch(prop.d, [walk], angle=3, spacing=34, value=(155, 155, 159), alpha=50,
             seed=seed + 10, dash=(14, 40, 26), width=1.4)
    _P.stroke(prop.d, [(0, 880), (1920, 880)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 11, passes=1)
    # 웅덩이(발 앞) + 파문.
    pud = _P.ellipse_poly(750, 960, 280, 22, n=28)
    _P.stroke(prop.d, pud + [pud[0]], value=(110, 110, 114), alpha=150, width=1.8, wob=1.0,
              seed=seed + 12, passes=1)
    pud2 = _P.ellipse_poly(750, 960, 180, 13, n=24)
    _P.stroke(prop.d, pud2 + [pud2[0]], value=(130, 130, 134), alpha=110, width=1.5, wob=0.8,
              seed=seed + 13, passes=1)
    pud3 = _P.ellipse_poly(1400, 990, 200, 18, n=24)
    _P.stroke(prop.d, pud3 + [pud3[0]], value=(110, 110, 114), alpha=140, width=1.8, wob=1.0,
              seed=seed + 14, passes=1)
    # 가로등(오른쪽, 말풍선 아래쪽 y 540부터): 갓 + 전구 + 빛 콘.
    _P.stroke(prop.d, [(1600, 575), (1600, 900)], value=(50, 50, 54), alpha=210, width=3.0,
              wob=0.8, seed=seed + 15)
    shade = [(1556, 540), (1644, 540), (1622, 575), (1578, 575)]
    _P.solid(prop, [shade])
    _P.stroke(prop.d, shade + [shade[0]], value=(46, 46, 50), alpha=220, width=2.6, wob=0.8,
              seed=seed + 16)
    bulb = _P.ellipse_poly(1600, 586, 11, 11, n=14)
    _P.stroke(prop.d, bulb + [bulb[0]], value=(80, 80, 84), alpha=180, width=1.8, wob=0.6,
              seed=seed + 17, passes=1)
    for (lx0, ly0, lx1, ly1) in ((1580, 590, 1500, 680), (1620, 590, 1700, 680),
                                 (1600, 590, 1600, 680)):
        _P.stroke(prop.d, [(lx0, ly0), (lx1, ly1)], value=(130, 130, 134), alpha=95, width=1.5,
                  wob=0.8, seed=seed + lx0, passes=1, step=6)
    # 우산(front, 인물과 함께 이동): 아래로 내린 손(1000,720)에서
    # 대각선 자루 + 돔형 캐노피 + 살대. 자루가 얼굴을 가리지 않게
    # 캐노피 중심을 오른쪽으로 120 옮긴다(머리 위는 여전히 덮는다).
    _P.stroke(front.d, [(1000, 720), (1120, 240)], value=(50, 50, 54), alpha=210, width=2.6,
              wob=0.8, seed=seed + 20)
    can = _P.blob(1120, 190, 170, 95, bumps=5, seed=seed + 21, amp=0.05)
    _P.solid(front, [can])
    _P.stroke(front.d, can + [can[0]], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0,
              seed=seed + 22)
    for (ex0, ey0) in ((960, 235), (1040, 258), (1200, 258), (1280, 235)):
        _P.stroke(front.d, [(1120, 140), (ex0, ey0)], value=(80, 80, 84), alpha=160, width=1.7,
                  wob=0.6, seed=seed + ex0, passes=1)
    for (ax0, ay0) in ((950, 248), (1040, 262), (1130, 262), (1220, 248)):
        _P.stroke(front.d, _P.catmull([(ax0, ay0), (ax0 + 30, ay0 + 14), (ax0 + 60, ay0)], 6),
                  value=(70, 70, 74), alpha=170, width=1.8, wob=0.6, seed=seed + ax0, passes=1)
    _P.stroke(front.d, [(1120, 120), (1120, 92)], value=(50, 50, 54), alpha=200, width=2.2,
              wob=0.6, seed=seed + 23, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -250, 0)


def _build_snow(bubble_c, rx, ry, trails, seed):
    # 36번: 눈 내리는 거리에 선다. 인물은 오른쪽(dx=+250),
    # 말풍선은 왼쪽. 눈사람(왼쪽 아래)· 앙상한 나무(오른쪽)·눈송이.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    # 눈송이: 말풍선 영역(x 70~930, y 80~480)은 피한다.
    rnd = _P.random.Random(36)
    for i in range(60):
        px0 = rnd.uniform(60, 1860)
        py0 = rnd.uniform(100, 860)
        if 70 < px0 < 930 and 80 < py0 < 480:
            continue
        _P.stroke(d, [(px0 - 7, py0), (px0 + 7, py0)], value=(110, 110, 114), alpha=150,
                  width=1.6, wob=0.4, seed=seed + 100 + i, passes=1)
        _P.stroke(d, [(px0, py0 - 7), (px0, py0 + 7)], value=(110, 110, 114), alpha=150,
                  width=1.6, wob=0.4, seed=seed + 200 + i, passes=1)
    # 눈 덮인 땅.
    snow = [(0, 880), (1920, 880), (1920, 1080), (0, 1080)]
    _P.solid(prop, [snow])
    _P.hatch(prop.d, [snow], angle=3, spacing=34, value=(155, 155, 159), alpha=45,
             seed=seed + 10, dash=(14, 40, 26), width=1.4)
    _P.stroke(prop.d, [(0, 880), (1920, 880)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 11, passes=1)
    # 눈사람(왼쪽, 말풍선 아래쪽 y 535부터 — 머리 꼭대기가 말풍선에 닿지 않게).
    for (cx0, cy0, cr) in ((420, 830, 110), (420, 690, 80), (420, 590, 55)):
        circ = _P.ellipse_poly(cx0, cy0, cr, cr, n=28)
        _P.solid(prop, [circ])
        _P.stroke(prop.d, circ + [circ[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=1.0,
                  seed=seed + cx0 + cy0)
    carrot = [(470, 590), (540, 598), (470, 606)]
    _P.solid(prop, [carrot])
    _P.stroke(prop.d, carrot + [carrot[0]], value=(60, 60, 64), alpha=200, width=2.0, wob=0.6,
              seed=seed + 20)
    for (ex0, ey0) in ((400, 575), (440, 575)):
        dot = _P.ellipse_poly(ex0, ey0, 5, 5, n=10)
        _P.solid(prop, [dot])
    _P.stroke(prop.d, [(405, 610), (435, 610)], value=(60, 60, 64), alpha=190, width=1.8,
              wob=0.6, seed=seed + 21, passes=1)
    _P._rect_solid(prop, [(370, 640), (470, 640), (470, 670), (370, 670)], seed + 22)
    _P.stroke(prop.d, [(340, 670), (250, 620)], value=(50, 50, 54), alpha=210, width=2.4,
              wob=0.8, seed=seed + 23)
    _P.stroke(prop.d, [(500, 670), (590, 630)], value=(50, 50, 54), alpha=210, width=2.4,
              wob=0.8, seed=seed + 24)
    # 앙상한 나무(오른쪽).
    _P.stroke(prop.d, [(1700, 900), (1715, 500)], value=(50, 50, 54), alpha=210, width=5.0,
              wob=1.0, seed=seed + 30)
    for (tx0, ty0, tx1, ty1) in ((1712, 600, 1600, 480), (1712, 600, 1830, 470),
                                 (1714, 520, 1650, 400), (1714, 520, 1790, 390),
                                 (1600, 480, 1560, 420), (1830, 470, 1870, 410)):
        _P.stroke(prop.d, [(tx0, ty0), (tx1, ty1)], value=(60, 60, 64), alpha=190, width=2.2,
                  wob=0.8, seed=seed + tx1, passes=1)
    drift = _P.ellipse_poly(1715, 895, 150, 18, n=24)
    _P.solid(prop, [drift])
    _P.stroke(prop.d, drift + [drift[0]], value=(100, 100, 104), alpha=140, width=1.8, wob=1.0,
              seed=seed + 31, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 250, 0)


def _build_puddle(bubble_c, rx, ry, trails, seed):
    # 37번: 웅덩이에 비친 하늘을 본다. 고개를 숙인 채 서서
    # 발 앞 큰 웅덩이 속 해·구름·새 반사를 본다. 인물은 왼쪽(dx=-150).
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    # 하늘의 해(왼쪽 위) + 구름(말풍선 밖).
    sun = _P.ellipse_poly(250, 170, 40, 40, n=28)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 2)
    _P.stroke(d, _P.catmull([(380, 200), (440, 180), (500, 198), (560, 182), (620, 200)], 8),
              value=(110, 110, 114), alpha=130, width=1.8, wob=0.8, seed=seed + 3, passes=1)
    # 큰 웅덩이(발 앞) + 반사 + 파문.
    pud = _P.ellipse_poly(750, 960, 420, 34, n=32)
    _P.solid(prop, [pud])
    _P.stroke(prop.d, pud + [pud[0]], value=(90, 90, 94), alpha=170, width=2.2, wob=1.0,
              seed=seed + 10, passes=1)
    refl_sun = _P.ellipse_poly(600, 955, 18, 18, n=20)
    _P.stroke(prop.d, refl_sun + [refl_sun[0]], value=(110, 110, 114), alpha=150, width=1.8,
              wob=0.6, seed=seed + 11, passes=1)
    _P.stroke(prop.d, _P.catmull([(760, 950), (810, 938), (860, 950), (910, 940), (960, 950)], 8),
              value=(110, 110, 114), alpha=140, width=1.7, wob=0.8, seed=seed + 12, passes=1)
    _P.stroke(prop.d, [(1020, 950), (1032, 942), (1044, 950)], value=(100, 100, 104),
              alpha=150, width=1.7, wob=0.6, seed=seed + 13, passes=1)
    ring = _P.ellipse_poly(750, 960, 300, 24, n=28)
    _P.stroke(prop.d, ring + [ring[0]], value=(120, 120, 124), alpha=120, width=1.5, wob=0.8,
              seed=seed + 14, passes=1)
    # 작은 웅덩이(오른쪽) + 빗방울 파문.
    pud2 = _P.ellipse_poly(1550, 990, 220, 22, n=24)
    _P.stroke(prop.d, pud2 + [pud2[0]], value=(110, 110, 114), alpha=150, width=1.8, wob=1.0,
              seed=seed + 15, passes=1)
    for (cx0, cy0, cr) in ((500, 940, 14), (1100, 975, 11), (1550, 990, 16)):
        rip = _P.ellipse_poly(cx0, cy0, cr, cr // 2 + 3, n=16)
        _P.stroke(prop.d, rip + [rip[0]], value=(120, 120, 124), alpha=130, width=1.5, wob=0.6,
                  seed=seed + cx0, passes=1)
    # 풀잎(웅덩이 가장자리).
    for (gx0, gy0) in ((330, 960), (1180, 965), (1330, 985), (1800, 975)):
        _P.stroke(prop.d, [(gx0, gy0), (gx0 + 6, gy0 - 26), (gx0 + 14, gy0 - 40)],
                  value=(90, 90, 94), alpha=150, width=1.6, wob=0.6, seed=seed + gx0, passes=1)
        _P.stroke(prop.d, [(gx0 + 10, gy0), (gx0 + 18, gy0 - 22)], value=(100, 100, 104),
                  alpha=140, width=1.5, wob=0.6, seed=seed + gx0 + 1, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


def _build_lighthouse(bubble_c, rx, ry, trails, seed):
    # 38번: 등대 아래 바위에 앉는다. 등대는 왼쪽 끝, 인물은 오른쪽
    # 바위(dx=+350)에 앉고, 말풍선은 가운데 위. 빛은 말풍선 밖으로만.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "water", seed, (0, 0))
    d = bg.d
    # 갈매기(오른쪽 하늘, 말풍선 밖).
    for (gx0, gy0) in ((1500, 180), (1650, 220)):
        _P.stroke(d, [(gx0, gy0), (gx0 + 14, gy0 - 10), (gx0 + 28, gy0)],
                  value=(90, 90, 94), alpha=170, width=1.8, wob=0.6, seed=seed + gx0, passes=1)
    # 등대(왼쪽 끝): 줄무늬 탑 + 전망대 + 지붕 + 등.
    tower = [(180, 900), (320, 900), (300, 220), (200, 220)]
    _P.solid(prop, [tower])
    _P.hatch(prop.d, [tower], angle=-40, spacing=12, value=(132, 132, 136), alpha=50,
             seed=seed + 10, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, tower + [tower[0]], value=(46, 46, 50), alpha=220, width=2.8, wob=1.0,
              seed=seed + 11)
    for (by0, by1, bx0, bx1) in ((350, 400, 196, 304), (500, 550, 190, 310), (650, 700, 185, 315)):
        band = [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)]
        _P.solid(prop, [band])
        _P.stroke(prop.d, [(bx0, by0), (bx1, by0)], value=(70, 70, 74), alpha=170, width=1.8,
                  wob=0.6, seed=seed + by0, passes=1)
        _P.stroke(prop.d, [(bx0, by1), (bx1, by1)], value=(70, 70, 74), alpha=170, width=1.8,
                  wob=0.6, seed=seed + by1, passes=1)
    _P._rect_solid(prop, [(185, 170), (315, 170), (315, 220), (185, 220)], seed + 12)
    roof = [(180, 170), (320, 170), (250, 118)]
    _P.solid(prop, [roof])
    _P.stroke(prop.d, roof + [roof[0]], value=(46, 46, 50), alpha=220, width=2.6, wob=0.8,
              seed=seed + 13)
    lamp = _P.ellipse_poly(250, 150, 28, 28, n=24)
    _P.solid(prop, [lamp])
    _P.stroke(prop.d, lamp + [lamp[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8,
              seed=seed + 14)
    # 빛: 왼쪽은 화면 밖으로, 오른쪽은 말풍선 왼쪽 끝(511) 앞에서 멈춘다.
    _P.stroke(prop.d, [(170, 150), (60, 120)], value=(130, 130, 134), alpha=90, width=1.6,
              wob=0.8, seed=seed + 15, passes=1, step=6)
    _P.stroke(prop.d, [(330, 150), (470, 195)], value=(130, 130, 134), alpha=90, width=1.6,
              wob=0.8, seed=seed + 16, passes=1, step=6)
    _P.stroke(prop.d, [(175, 168), (60, 145)], value=(130, 130, 134), alpha=70, width=1.4,
              wob=0.8, seed=seed + 17, passes=1, step=6)
    # 바위(오른쪽, 인물 엉덩이 아래: 이동 후 엉덩이 x 1400~1566, y 650~690).
    rock = [(1300, 700), (1750, 700), (1800, 900), (1250, 900)]
    _P.solid(prop, [rock])
    _P.hatch(prop.d, [rock], angle=-40, spacing=12, value=(132, 132, 136), alpha=50,
             seed=seed + 18, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, rock + [rock[0]], value=(46, 46, 50), alpha=220, width=2.8, wob=1.2,
              seed=seed + 19)
    _P.stroke(prop.d, [(1350, 760), (1700, 760)], value=(90, 90, 94), alpha=140, width=1.6,
              wob=0.8, seed=seed + 20, passes=1)
    # 바위 위 작은 풀.
    _P.stroke(prop.d, [(1400, 700), (1406, 670), (1414, 652)], value=(90, 90, 94), alpha=150,
              width=1.6, wob=0.6, seed=seed + 21, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 350, 0)


def _build_lake(bubble_c, rx, ry, trails, seed):
    # 39번: 호숫가에서 돌을 던진다. 무릎 세운 자세로 팔을 뻗어
    # 돌을 쥔 손이 보이고, 호수에는 앞선 돌의 파문이 퍼진다.
    # 인물은 왼쪽(dx=-250), 말풍선은 오른쪽.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "water", seed, (0, 0))
    d = bg.d
    # 먼 언덕 + 나무(수평선 위).
    _P.stroke(d, _P.catmull([(60, 700), (350, 655), (700, 690), (1100, 660), (1500, 692), (1830, 670)],
                            10), value=(130, 130, 134), alpha=100, width=1.6, wob=1.2,
              seed=seed + 2, passes=1)
    for (tx0, ty0, tr) in ((250, 665, 26), (1450, 665, 30)):
        tree = _P.blob(tx0, ty0, tr, tr * 1.2, bumps=5, seed=seed + tx0, amp=0.12)
        _P.solid(bg, [tree])
        _P.stroke(d, tree + [tree[0]], value=(84, 84, 88), alpha=170, width=2.0, wob=1.0,
                  seed=seed + tx0 + 1, passes=1)
        _P.stroke(d, [(tx0, ty0 + tr), (tx0, 700)], value=(70, 70, 74), alpha=180, width=2.4,
                  wob=0.8, seed=seed + tx0 + 2, passes=1)
    # 파문(호수, 앞선 돌이 떨어진 자리).
    for (rrx, rry) in ((90, 12), (150, 20), (220, 28)):
        ring = _P.ellipse_poly(1350, 800, rrx, rry, n=28)
        _P.stroke(prop.d, ring + [ring[0]], value=(120, 120, 124), alpha=130, width=1.6, wob=0.8,
                  seed=seed + rrx, passes=1)
    for (dx0, dy0) in ((1300, 770), (1400, 765), (1350, 745)):
        drop = _P.ellipse_poly(dx0, dy0, 5, 8, n=12)
        _P.stroke(prop.d, drop + [drop[0]], value=(90, 90, 94), alpha=160, width=1.6, wob=0.5,
                  seed=seed + dx0, passes=1)
    # 호숫가 모래.
    shore = [(0, 860), (1920, 860), (1920, 1080), (0, 1080)]
    _P.solid(prop, [shore])
    _P.hatch(prop.d, [shore], angle=3, spacing=34, value=(155, 155, 159), alpha=50,
             seed=seed + 10, dash=(14, 40, 26), width=1.4)
    _P.stroke(prop.d, [(0, 860), (1920, 860)], value=(120, 120, 124), alpha=90, width=1.6,
              wob=1.2, seed=seed + 11, passes=1)
    # 던질 돌 더미(발 옆 모래 위).
    for (cx0, cy0, cr) in ((480, 950, 16), (530, 965, 12), (560, 945, 10)):
        stone = _P.ellipse_poly(cx0, cy0, cr, cr // 2 + 5, n=16)
        _P.solid(prop, [stone])
        _P.stroke(prop.d, stone + [stone[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=0.6,
                  seed=seed + cx0)
    # 갈대(오른쪽 물가, 말풍선 아래쪽 y 560부터).
    for (gx0, gh) in ((1650, 340), (1720, 300), (1790, 330)):
        _P.stroke(prop.d, [(gx0, 900), (gx0 + 12, 900 - gh)], value=(70, 70, 74), alpha=190,
                  width=2.2, wob=1.0, seed=seed + gx0)
        tip = _P.ellipse_poly(gx0 + 12, 900 - gh - 12, 10, 26, n=16)
        _P.solid(prop, [tip])
        _P.stroke(prop.d, tip + [tip[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.6,
                  seed=seed + gx0 + 1)
    # 손에 쥔 돌(front, 손 (890,670) 표준좌표, 인물과 함께 이동).
    stone_hand = _P.ellipse_poly(890, 670, 16, 12, n=14)
    _P.solid(front, [stone_hand])
    _P.stroke(front.d, stone_hand + [stone_hand[0]], value=(50, 50, 54), alpha=210, width=2.2,
              wob=0.6, seed=seed + 20)
    _P._custom_person(legs, torso, head, arm, handprop, "sit_knee", "rest", (980, 410), -22.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -250, 0)


def _build_starry(bubble_c, rx, ry, trails, seed):
    # 40번: 들판에 누워 별을 본다. 눕기 자세, 인물은 살짝 오른쪽(dx=+150),
    # 말풍선은 오른쪽 위. 별은 말풍선 밖(왼쪽 하늘·말풍선 아래)에만.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "night", seed, (0, 0))
    d = bg.d
    # 별: 왼쪽 하늘 + 말풍선 아래쪽. 별똥별(왼쪽 위).
    rnd = _P.random.Random(40)
    for i in range(40):
        px0 = rnd.uniform(60, 900)
        py0 = rnd.uniform(90, 560)
        cr = rnd.uniform(3, 5)
        _P.stroke(d, [(px0 - cr * 2, py0), (px0 + cr * 2, py0)], value=(90, 90, 94), alpha=170,
                  width=1.6, wob=0.4, seed=seed + 100 + i, passes=1)
        _P.stroke(d, [(px0, py0 - cr * 2), (px0, py0 + cr * 2)], value=(90, 90, 94), alpha=170,
                  width=1.6, wob=0.4, seed=seed + 200 + i, passes=1)
    for i in range(16):
        px0 = rnd.uniform(1000, 1860)
        py0 = rnd.uniform(520, 660)
        cr = rnd.uniform(3, 5)
        _P.stroke(d, [(px0 - cr * 2, py0), (px0 + cr * 2, py0)], value=(90, 90, 94), alpha=170,
                  width=1.6, wob=0.4, seed=seed + 300 + i, passes=1)
        _P.stroke(d, [(px0, py0 - cr * 2), (px0, py0 + cr * 2)], value=(90, 90, 94), alpha=170,
                  width=1.6, wob=0.4, seed=seed + 400 + i, passes=1)
    _P.stroke(d, [(300, 150), (500, 230)], value=(90, 90, 94), alpha=180, width=2.0, wob=0.6,
              seed=seed + 50, passes=1)
    _P.stroke(d, [(340, 166), (500, 230)], value=(110, 110, 114), alpha=110, width=1.5, wob=0.6,
              seed=seed + 51, passes=1)
    spark = _P.ellipse_poly(300, 150, 8, 8, n=12)
    _P.solid(bg, [spark])
    # 담요(인물 아래, prop — 인물보다 뒤에 합성돼 양옆만 보인다).
    blanket = _P.ellipse_poly(1300, 835, 460, 20, n=32)
    _P.solid(prop, [blanket])
    _P.hatch(prop.d, [blanket], angle=-40, spacing=10, value=(132, 132, 136), alpha=55,
             seed=seed + 60, dash=(14, 32, 8), width=1.4)
    _P.stroke(prop.d, blanket + [blanket[0]], value=(90, 90, 94), alpha=150, width=1.8, wob=1.0,
              seed=seed + 61, passes=1)
    # 풀잎(들판 바닥).
    for (gx0, gy0) in ((200, 980), (500, 1010), (1700, 1000), (1850, 960)):
        _P.stroke(prop.d, [(gx0, gy0), (gx0 + 6, gy0 - 26), (gx0 + 14, gy0 - 40)],
                  value=(90, 90, 94), alpha=150, width=1.6, wob=0.6, seed=seed + gx0, passes=1)
        _P.stroke(prop.d, [(gx0 + 10, gy0), (gx0 + 18, gy0 - 22)], value=(100, 100, 104),
                  alpha=140, width=1.5, wob=0.6, seed=seed + gx0 + 1, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "lie", "lie", (760, 640), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 150, 0)


CUSTOM_BUILDERS = {
    "beach": _build_beach,
    "pier": _build_pier,
    "boat": _build_boat,
    "fishing": _build_fishing,
    "rain": _build_rain,
    "snow": _build_snow,
    "puddle": _build_puddle,
    "lighthouse": _build_lighthouse,
    "lake": _build_lake,
    "starry": _build_starry,
}
