#!/usr/bin/env python3
"""21~30번 맞춤 빌더 (자연 블록).

pose_lib.py / gen_scenes.py / scene_*.py는 건드리지 않는다. 통합은
코디네이터가 CUSTOM_BUILDERS를 pose_lib에 합치는 방식으로 한다.
규약: `import pose_lib as _P`만 하고 헬퍼는 _P.속성으로 참조한다.
배경·소품(prop)은 절대좌표, 인물은 표준 좌표로 그린 뒤 dx,dy로 옮긴다.
"""
import pose_lib as _P


def _star(d, sx_, sy_, r, seed):
    """작은 별(십자)."""
    _P.stroke(d, [(sx_ - r * 2, sy_), (sx_ + r * 2, sy_)], value=(90, 90, 94),
              alpha=170, width=1.6, wob=0.4, seed=seed, passes=1)
    _P.stroke(d, [(sx_, sy_ - r * 2), (sx_, sy_ + r * 2)], value=(90, 90, 94),
              alpha=170, width=1.6, wob=0.4, seed=seed + 1, passes=1)


def _ground(d, seed, shadow_cx=None):
    """야외 공용: 옅은 지평선 + 바닥 해칭 + (선택) 인물 그림자."""
    _P.stroke(d, [(90, 700), (600, 692), (1150, 704), (1830, 694)],
              value=(150, 150, 154), alpha=55, width=1.4, wob=1.4, seed=seed,
              passes=1, skip=0.16)
    _P.hatch(d, [[(0, 760), (1920, 760), (1920, 1080), (0, 1080)]], angle=3,
             spacing=34, value=(155, 155, 159), alpha=55, seed=seed + 1,
             dash=(14, 40, 26), width=1.4)
    if shadow_cx is not None:
        _P.fill_ink(d, [_P.ellipse_poly(shadow_cx, 906, 320, 18, n=26)], angle=3,
                    value=(110, 110, 114), alpha=60, seed=seed + 2, spacing=3.2,
                    width=2.0)


def _grass_tufts(d, xs, seed, lean=0):
    """바닥 풀잎 몇 가닥. xs는 x 좌표 목록."""
    for i, gx in enumerate(xs):
        _P.stroke(d, [(gx, 900), (gx + lean, 868)], value=(110, 110, 114),
                  alpha=120, width=1.6, wob=0.8, seed=seed + i * 3, passes=1)
        _P.stroke(d, [(gx + 14, 900), (gx + 14 + lean, 874)], value=(110, 110, 114),
                  alpha=110, width=1.5, wob=0.8, seed=seed + i * 3 + 1, passes=1)


def _build_mountain(bubble_c, rx, ry, trails, seed):
    # 21번: 산정 바위 위에 앉아 능선 보기. 인물은 오른쪽(dx=200).
    # 겹겹 능선 3단 + 오른쪽 작은 소나무 + 새 2마리. 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P.draw_bg(bg, "field", seed, (0, 0))
    for pts, al, wd, off in (
            ([(0, 640), (200, 580), (420, 620), (650, 560), (900, 610),
              (1150, 570), (1400, 620), (1650, 560), (1920, 610)], 90, 2.0, 30),
            ([(0, 720), (250, 660), (500, 700), (800, 640), (1100, 690),
              (1400, 650), (1700, 700), (1920, 670)], 130, 2.2, 40),
            ([(0, 800), (300, 760), (600, 790), (900, 750), (1200, 780),
              (1500, 750), (1920, 790)], 160, 2.2, 50)):
        _P.stroke(d, _P.catmull(pts, 10), value=(110, 110, 114), alpha=al,
                  width=wd, wob=1.2, seed=seed + off, passes=1)
    # 오른쪽 작은 소나무.
    _P.stroke(d, [(1660, 660), (1660, 560)], value=(70, 70, 74), alpha=210,
              width=4.0, wob=1.0, seed=seed + 60)
    for (tx0, tx1, ty0, ty1) in ((1610, 1710, 620, 560), (1620, 1700, 570, 520),
                                 (1632, 1688, 530, 490)):
        tri = [(tx0, ty0), (tx1, ty0), ((tx0 + tx1) // 2, ty1)]
        _P.solid(bg, [tri])
        _P.stroke(d, tri + [tri[0]], value=(70, 70, 74), alpha=180, width=2.0,
                  wob=0.8, seed=seed + tx0)
    # 새 2마리.
    for (bx_, by_, off) in ((1350, 200, 70), (1480, 240, 71)):
        _P.stroke(d, [(bx_, by_), (bx_ + 12, by_ - 10), (bx_ + 24, by_)],
                  value=(90, 90, 94), alpha=170, width=1.8, wob=0.6,
                  seed=seed + off, passes=1)
    # 바위: 앉은 엉덩이(표준 y~700, dx=200 → x 1250~1416) 아래, 윗면 y 705.
    rock = [(940, 900), (950, 780), (1040, 705), (1420, 705), (1520, 780), (1530, 900)]
    _P.solid(prop, [rock])
    _P.hatch(prop.d, [rock], angle=-40, spacing=12, value=(132, 132, 136),
             alpha=50, seed=seed + 80, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, rock + [rock[0]], value=(48, 48, 52), alpha=215, width=2.6,
              wob=1.2, seed=seed + 81)
    _P.stroke(prop.d, [(1100, 800), (1250, 790)], value=(110, 110, 114), alpha=120,
              width=1.5, wob=0.8, seed=seed + 82, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest",
                       (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 200, 0)


def _build_forest(bubble_c, rx, ry, trails, seed):
    # 22번: 나무 사이 서서 올려다보기. 인물은 왼쪽(dx=-250, 머리 (750,336)).
    # 왼쪽에 큰 나무 2그루(수관 위쪽), 오른쪽 끝에만 가는 줄기 하나.
    # 가운데로 빛줄기 2개, 발밑에 고사리. 말풍선은 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _ground(d, seed, shadow_cx=750)
    # 큰 나무 2그루: 줄기 + 위쪽 수관(말풍선과 안 겹치게 x<=700).
    # 줄기는 수관 속까지 올려야 둥둥 뜨지 않는다.
    for (tx_, top_y, crx_, cry_) in ((220, 120, 130, 110), (470, 150, 120, 100)):
        _P.stroke(d, [(tx_ - 6, 900), (tx_, 210)], value=(70, 70, 74), alpha=210,
                  width=6.0, wob=1.2, seed=seed + tx_)
        _P.stroke(d, [(tx_, 560), (tx_ - 60, 470)], value=(80, 80, 84), alpha=180,
                  width=2.4, wob=1.0, seed=seed + tx_ + 1, passes=1)
        _P.stroke(d, [(tx_, 500), (tx_ + 70, 420)], value=(80, 80, 84), alpha=180,
                  width=2.4, wob=1.0, seed=seed + tx_ + 2, passes=1)
        _P.stroke(d, [(tx_, 300), (tx_ - 70, 230)], value=(80, 80, 84), alpha=180,
                  width=2.2, wob=1.0, seed=seed + tx_ + 5, passes=1)
        _P.stroke(d, [(tx_, 280), (tx_ + 70, 210)], value=(80, 80, 84), alpha=180,
                  width=2.2, wob=1.0, seed=seed + tx_ + 6, passes=1)
        can = _P.blob(tx_, top_y, crx_, cry_, bumps=6, seed=seed + tx_ + 3, amp=0.12)
        _P.solid(bg, [can])
        _P.stroke(d, can + [can[0]], value=(84, 84, 88), alpha=185, width=2.4,
                  wob=1.2, seed=seed + tx_ + 4, passes=2, step=5)
    # 오른쪽 끝 가는 줄기(말풍선 밖 x 1890).
    _P.stroke(d, [(1888, 900), (1892, 380)], value=(70, 70, 74), alpha=200,
              width=5.0, wob=1.0, seed=seed + 90)
    _P.stroke(d, [(1890, 520), (1840, 450)], value=(80, 80, 84), alpha=170,
              width=2.2, wob=1.0, seed=seed + 91, passes=1)
    # 빛줄기 2개(가운데, 말풍선 왼쪽).
    for (x0, y0, x1, y1, off) in ((800, 120, 620, 880, 100), (950, 110, 820, 880, 101)):
        _P.stroke(d, [(x0, y0), (x1, y1)], value=(140, 140, 144), alpha=55,
                  width=2.0, wob=1.0, seed=seed + off, passes=1, step=6)
    # 고사리(발밑): 세 가닥 부채꼴 풀잎.
    for (fx_, off) in ((600, 110), (900, 111), (1150, 112)):
        for (gx0, gy0, gx1, gy1, o2) in ((fx_ - 12, 852, fx_, 900, 0),
                                         (fx_, 844, fx_ + 4, 900, 1),
                                         (fx_ + 16, 852, fx_ + 8, 900, 2)):
            _P.stroke(prop.d, [(gx1, gy1), (gx0, gy0)], value=(90, 90, 94),
                      alpha=160, width=1.8, wob=0.8, seed=seed + off + o2, passes=1)
    # 지팡이: 내린 손(표준 (1000,720))에 닿게 front 레이어에 그려 인물과 함께 이동.
    _P.stroke(front.d, [(1005, 708), (982, 905)], value=(60, 60, 64), alpha=210,
              width=3.2, wob=1.0, seed=seed + 120)
    knob = _P.ellipse_poly(1006, 702, 12, 10, n=14)
    _P.stroke(front.d, knob + [knob[0]], value=(60, 60, 64), alpha=200, width=2.2,
              wob=0.8, seed=seed + 121, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down",
                       (1000, 336), -5.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -250, 0)


def _build_meadow(bubble_c, rx, ry, trails, seed):
    # 23번: 풀밭에 누워 하늘 보기. 눕기 자세를 dy=80 내려 땅(900)에 닿게 한다.
    # 몸 아래 풀 언덕, 하늘에 구름 2개(윤곽선만), 꽃·나비. 말풍선 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _ground(d, seed, shadow_cx=None)
    # 구름 2개: 윤곽선만, 왼쪽 하늘(말풍선 밖).
    for (cx_, cy_, crx_, cry_, off) in ((350, 200, 150, 55, 20), (680, 140, 110, 45, 21)):
        cl = _P.ellipse_poly(cx_, cy_, crx_, cry_, n=26)
        _P.stroke(d, cl + [cl[0]], value=(130, 130, 134), alpha=110, width=1.8,
                  wob=1.2, seed=seed + off, passes=1)
    # 나비 2마리: 날개를 벌려 안경처럼 겹치지 않게.
    for (bx_, by_, off) in ((450, 640, 30), (560, 560, 31)):
        w1 = _P.ellipse_poly(bx_ - 18, by_ - 8, 12, 17, n=14, rot=-0.6)
        w2 = _P.ellipse_poly(bx_ + 18, by_ - 8, 12, 17, n=14, rot=0.6)
        _P.stroke(d, w1 + [w1[0]], value=(90, 90, 94), alpha=170, width=1.8,
                  wob=0.6, seed=seed + off, passes=1)
        _P.stroke(d, w2 + [w2[0]], value=(90, 90, 94), alpha=170, width=1.8,
                  wob=0.6, seed=seed + off + 1, passes=1)
        _P.stroke(d, [(bx_, by_ + 10), (bx_, by_ - 14)], value=(70, 70, 74),
                  alpha=180, width=2.0, wob=0.5, seed=seed + off + 2, passes=1)
        _P.stroke(d, [(bx_, by_ - 14), (bx_ - 6, by_ - 24)], value=(90, 90, 94),
                  alpha=150, width=1.5, wob=0.5, seed=seed + off + 3, passes=1)
        _P.stroke(d, [(bx_, by_ - 14), (bx_ + 6, by_ - 24)], value=(90, 90, 94),
                  alpha=150, width=1.5, wob=0.5, seed=seed + off + 4, passes=1)
    # 몸 아래 풀 언덕(눕기 몸통: 표준 y 700~818, dy=80 → 780~898).
    mound = [(620, 900), (700, 835), (1560, 835), (1640, 900)]
    _P.solid(prop, [mound])
    _P.hatch(prop.d, [mound], angle=70, spacing=12, value=(130, 130, 134),
             alpha=50, seed=seed + 40, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, _P.catmull(mound, 8), value=(48, 48, 52), alpha=200,
              width=2.4, wob=1.2, seed=seed + 41)
    # 꽃: 줄기 + 동그란 꽃잎. 몸(x 700~1600, y 780~900)과 안 겹치게 아래쪽·양끝.
    for (fx_, fy_, off) in ((250, 950, 50), (420, 990, 51), (1750, 950, 52),
                            (1850, 990, 53), (180, 880, 54), (1700, 860, 55)):
        _P.stroke(prop.d, [(fx_, fy_), (fx_, fy_ - 55)], value=(90, 90, 94),
                  alpha=170, width=2.0, wob=0.8, seed=seed + off, passes=1)
        bl = _P.ellipse_poly(fx_, fy_ - 68, 16, 16, n=18)
        _P.solid(prop, [bl])
        _P.stroke(prop.d, bl + [bl[0]], value=(70, 70, 74), alpha=190, width=2.0,
                  wob=0.8, seed=seed + off + 1)
        _P.stroke(prop.d, [(fx_ - 14, fy_ - 20), (fx_, fy_ - 32)],
                  value=(100, 100, 104), alpha=140, width=1.6, wob=0.6,
                  seed=seed + off + 2, passes=1)
    _grass_tufts(prop.d, (300, 650, 1750, 1850), seed + 60)
    _P._custom_person(legs, torso, head, arm, handprop, "lie", "lie",
                       (760, 640), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 80)


def _build_stream(bubble_c, rx, ry, trails, seed):
    # 24번: 개울가 바위에 앉아 발 담그기. sit_knee, dx=-150 → 머리 (830,410),
    # 신발(502~594, 852~896)이 바위 왼쪽 물가에 닿는다. 말풍선 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P.draw_bg(bg, "water", seed, (0, 0))
    # 물가: 왼쪽 풀밭 둑 + 자갈.
    bank = [(0, 900), (0, 800), (420, 800), (520, 860), (560, 900)]
    _P.solid(bg, [bank])
    _P.hatch(d, [bank], angle=3, spacing=30, value=(150, 150, 154), alpha=55,
             seed=seed + 10, dash=(14, 40, 26), width=1.4)
    _P.stroke(d, _P.catmull(bank, 8), value=(110, 110, 114), alpha=130, width=2.0,
              wob=1.2, seed=seed + 11, passes=1)
    for (px_, py_, pr_, off) in ((300, 870, 22, 12), (380, 890, 18, 13), (180, 885, 26, 14)):
        peb = _P.ellipse_poly(px_, py_, pr_, pr_ * 0.7, n=18)
        _P.stroke(d, peb + [peb[0]], value=(120, 120, 124), alpha=140, width=1.8,
                  wob=0.8, seed=seed + off, passes=1)
    # 바위: 엉덩이(표준 x 1000~1100, dx=-150 → 850~950) 아래, 윗면 y 830.
    rock = [(780, 900), (790, 830), (1080, 830), (1090, 900)]
    _P.solid(prop, [rock])
    _P.hatch(prop.d, [rock], angle=-40, spacing=12, value=(132, 132, 136),
             alpha=50, seed=seed + 20, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, rock + [rock[0]], value=(48, 48, 52), alpha=215, width=2.6,
              wob=1.2, seed=seed + 21)
    # 발밑 물결(신발 x 502~594, y 852~896 주변) + 개울 물결.
    for (wx_, wy_, wl_, off) in ((470, 890, 130, 30), (500, 930, 110, 31),
                                 (1150, 920, 160, 32), (1500, 880, 150, 33),
                                 (1750, 950, 120, 34)):
        _P.stroke(prop.d, [(wx_, wy_), (wx_ + wl_, wy_ + 4)], value=(130, 130, 134),
                  alpha=110, width=1.6, wob=0.8, seed=seed + off, passes=1, step=5)
    _P._custom_person(legs, torso, head, arm, handprop, "sit_knee", "forward",
                       (980, 410), -22.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


def _build_waterfall(bubble_c, rx, ry, trails, seed):
    # 25번: 폭포 앞 바위에 앉기. 인물은 맨 왼쪽(dx=-400, 머리 (600,336)).
    # 폭포는 오른쪽 끝(x 1650~1900) 좁은 기둥 + 아래 거품. 말풍선은 위 가운데.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _ground(d, seed, shadow_cx=550)
    # 폭포 위 절벽 + 폭포 기둥(세로 해칭) + 아래 거품 + 물보라.
    _P._rect_solid(bg, [(1600, 100), (1920, 100), (1920, 150), (1600, 150)], seed + 10)
    falls = [(1650, 150), (1900, 150), (1900, 820), (1650, 820)]
    _P.solid(bg, [falls])
    _P.hatch(d, [falls], angle=90, spacing=14, value=(140, 140, 144), alpha=70,
             seed=seed + 11, dash=(18, 30, 10), width=1.6)
    _P.stroke(d, falls + [falls[0]], value=(70, 70, 74), alpha=190, width=2.4,
              wob=1.0, seed=seed + 12)
    _P.stroke(d, [(1680, 200), (1680, 780)], value=(120, 120, 124), alpha=100,
              width=1.5, wob=0.8, seed=seed + 13, passes=1, step=6)
    _P.stroke(d, [(1750, 180), (1750, 790)], value=(120, 120, 124), alpha=100,
              width=1.5, wob=0.8, seed=seed + 14, passes=1, step=6)
    _P.stroke(d, [(1830, 200), (1830, 780)], value=(120, 120, 124), alpha=100,
              width=1.5, wob=0.8, seed=seed + 15, passes=1, step=6)
    foam = _P.blob(1770, 845, 130, 42, bumps=6, seed=seed + 16, amp=0.12)
    _P.solid(bg, [foam])
    _P.stroke(d, foam + [foam[0]], value=(90, 90, 94), alpha=160, width=2.0,
              wob=1.0, seed=seed + 17, passes=1)
    for (sx_, sy_, off) in ((1600, 800, 18), (1640, 760, 19), (1580, 840, 20)):
        _P.stroke(d, [(sx_ - 3, sy_), (sx_ + 3, sy_)], value=(120, 120, 124),
                  alpha=130, width=1.6, wob=0.5, seed=seed + off, passes=1)
        _P.stroke(d, [(sx_, sy_ - 3), (sx_, sy_ + 3)], value=(120, 120, 124),
                  alpha=130, width=1.6, wob=0.5, seed=seed + off + 10, passes=1)
    # 아래 개울 물결.
    for (wx_, wy_, wl_, off) in ((900, 940, 180, 30), (1200, 970, 160, 31),
                                 (1500, 940, 140, 32)):
        _P.stroke(d, [(wx_, wy_), (wx_ + wl_, wy_ + 4)], value=(130, 130, 134),
                  alpha=110, width=1.6, wob=0.8, seed=seed + off, passes=1, step=5)
    # 바위: 엉덩이(표준 x 1050~1216, dx=-400 → 650~816) 아래, 윗면 y 705.
    rock = [(300, 900), (310, 790), (400, 705), (700, 705), (780, 790), (790, 900)]
    _P.solid(prop, [rock])
    _P.hatch(prop.d, [rock], angle=-40, spacing=12, value=(132, 132, 136),
             alpha=50, seed=seed + 40, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, rock + [rock[0]], value=(48, 48, 52), alpha=215, width=2.6,
              wob=1.2, seed=seed + 41)
    _P.stroke(prop.d, [(450, 800), (600, 790)], value=(110, 110, 114), alpha=120,
              width=1.5, wob=0.8, seed=seed + 42, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest",
                       (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -400, 0)


def _build_hill(bubble_c, rx, ry, trails, seed):
    # 26번: 언덕 위에 서서 바람 맞기. 인물 중앙, 팔은 내림(down).
    # 뒤로 둥근 언덕 2단 + 오른쪽으로 휘는 나무 + 바람 줄기. 말풍선 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P.draw_bg(bg, "field", seed, (0, 0))
    # 뒤 언덕 2단(말풍선 아래쪽, y 550부터).
    _P.stroke(d, _P.catmull([(0, 700), (300, 600), (600, 660), (900, 580),
                             (1200, 640), (1500, 580), (1920, 640)], 10),
              value=(130, 130, 134), alpha=110, width=2.0, wob=1.2, seed=seed + 10,
              passes=1)
    _P.stroke(d, _P.catmull([(0, 800), (400, 740), (800, 780), (1200, 730),
                             (1600, 770), (1920, 740)], 10),
              value=(120, 120, 124), alpha=130, width=2.2, wob=1.2, seed=seed + 11,
              passes=1)
    # 바람 줄기 3개(오른쪽, 말풍선 밖).
    for (pts, off) in (
            ([(1150, 380), (1350, 340), (1550, 360), (1750, 320)], 20),
            ([(1200, 480), (1400, 450), (1600, 470), (1800, 430)], 21),
            ([(1250, 560), (1450, 540), (1650, 560), (1850, 530)], 22)):
        _P.stroke(d, _P.catmull(pts, 8), value=(120, 120, 124), alpha=110,
                  width=1.8, wob=1.0, seed=seed + off, passes=1, step=6)
    # 오른쪽으로 휘는 나무: 줄기 + 수관.
    _P.stroke(d, _P.catmull([(1680, 900), (1640, 780), (1600, 680), (1570, 620)], 8),
              value=(70, 70, 74), alpha=210, width=5.0, wob=1.2, seed=seed + 30)
    can = _P.blob(1520, 540, 130, 90, bumps=6, seed=seed + 31, amp=0.12)
    _P.solid(bg, [can])
    _P.stroke(d, can + [can[0]], value=(84, 84, 88), alpha=185, width=2.4,
              wob=1.2, seed=seed + 32, passes=2, step=5)
    # 새 2마리.
    for (bx_, by_, off) in ((1350, 200, 40), (1500, 260, 41)):
        _P.stroke(d, [(bx_, by_), (bx_ + 12, by_ - 10), (bx_ + 24, by_)],
                  value=(90, 90, 94), alpha=170, width=1.8, wob=0.6,
                  seed=seed + off, passes=1)
    # 바람에 눕는 풀.
    _grass_tufts(prop.d, (200, 400, 650, 1400, 1750), seed + 50, lean=18)
    # 지팡이: 내린 손(표준 (1000,720))에 닿게 front 레이어(인물과 함께 이동).
    _P.stroke(front.d, [(1005, 708), (968, 905)], value=(60, 60, 64), alpha=210,
              width=3.2, wob=1.0, seed=seed + 60)
    knob = _P.ellipse_poly(1006, 702, 12, 10, n=14)
    _P.stroke(front.d, knob + [knob[0]], value=(60, 60, 64), alpha=200, width=2.2,
              wob=0.8, seed=seed + 61, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down",
                       (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_tree_shade(bubble_c, rx, ry, trails, seed):
    # 27번: 큰 나무 아래 앉아 쉬기. 인물은 왼쪽(dx=-100, 머리 (900,336)).
    # 큰 수관(왼쪽 상단) + 굵은 줄기, 땅에 떨어진 잎 + 발치에 책 한 권.
    # 말풍선은 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P.draw_bg(bg, "field", seed, (0, 0))
    # 굵은 줄기 + 큰 수관(오른쪽 끝 x 980까지, 말풍선 왼쪽 끝 1080과 안 겹치게).
    # 줄기는 수관 속까지 올려야 기둥처럼 따로 보이지 않는다.
    trunk = [(560, 900), (585, 330), (635, 330), (660, 900)]
    _P.solid(bg, [trunk])
    _P.stroke(d, trunk + [trunk[0]], value=(60, 60, 64), alpha=210, width=2.6,
              wob=1.2, seed=seed + 10)
    _P.stroke(d, [(590, 700), (585, 560)], value=(90, 90, 94), alpha=150, width=1.8,
              wob=0.8, seed=seed + 11, passes=1)
    can = _P.blob(600, 210, 380, 150, bumps=7, seed=seed + 12, amp=0.10)
    _P.solid(bg, [can])
    _P.stroke(d, can + [can[0]], value=(84, 84, 88), alpha=185, width=2.4,
              wob=1.2, seed=seed + 13, passes=2, step=5)
    # 가지 2개.
    _P.stroke(d, [(610, 360), (700, 300)], value=(80, 80, 84), alpha=180,
              width=2.4, wob=1.0, seed=seed + 14, passes=1)
    _P.stroke(d, [(600, 360), (480, 310)], value=(80, 80, 84), alpha=180,
              width=2.4, wob=1.0, seed=seed + 15, passes=1)
    # 떨어진 잎(땅).
    for (lx_, lyy_, off) in ((1350, 930, 20), (1500, 960, 21), (1250, 980, 22),
                             (1650, 920, 23), (750, 950, 24)):
        leaf = _P.ellipse_poly(lx_, lyy_, 16, 9, n=14, rot=0.5)
        _P.stroke(prop.d, leaf + [leaf[0]], value=(100, 100, 104), alpha=150,
                  width=1.7, wob=0.7, seed=seed + off, passes=1)
    # 발치에 책 한 권(발 x 694~804, 책은 오른쪽 1350).
    book = [(1330, 860), (1420, 860), (1420, 890), (1330, 890)]
    _P.solid(prop, [book])
    _P.stroke(prop.d, book + [book[0]], value=(50, 50, 54), alpha=210, width=2.2,
              wob=0.8, seed=seed + 30)
    _P.stroke(prop.d, [(1375, 860), (1375, 890)], value=(80, 80, 84), alpha=170,
              width=1.6, wob=0.6, seed=seed + 31, passes=1)
    # 앉을 낮은 바위: 엉덩이(표준 x 1050~1216, dx=-100 → 950~1116) 아래, 윗면 y 705.
    rock = [(880, 900), (890, 780), (980, 705), (1180, 705), (1250, 780), (1260, 900)]
    _P.solid(prop, [rock])
    _P.hatch(prop.d, [rock], angle=-40, spacing=12, value=(132, 132, 136),
             alpha=50, seed=seed + 40, dash=(16, 34, 8), width=1.5)
    _P.stroke(prop.d, rock + [rock[0]], value=(48, 48, 52), alpha=215, width=2.6,
              wob=1.2, seed=seed + 41)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest",
                       (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -100, 0)


def _build_camping(bubble_c, rx, ry, trails, seed):
    # 28번: 텐트 앞 모닥불 보기. 밤. 인물은 오른쪽(dx=250, 머리 (1250,336)),
    # 불을 향해 왼쪽을 본다. 왼쪽에 텐트, 가운데 모닥불, 오른쪽 위에 달·별.
    # 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _ground(d, seed, shadow_cx=1250)
    # 별(말풍선 밖, x>=1000) + 달.
    for (sx_, sy_, sr_, off) in ((1000, 150, 4, 10), (1300, 120, 3, 11),
                                 (1600, 180, 4, 12), (1800, 140, 3, 13),
                                 (1150, 300, 3, 14)):
        _star(d, sx_, sy_, sr_, seed + off)
    moon = _P.ellipse_poly(1700, 200, 45, 45, n=28)
    _P.solid(bg, [moon])
    _P.stroke(d, moon + [moon[0]], value=(80, 80, 84), alpha=190, width=2.2,
              wob=0.8, seed=seed + 20)
    # 텐트(왼쪽): 삼각형 + 입구 + 팩 줄.
    tent = [(80, 900), (260, 600), (440, 900)]
    _P.solid(prop, [tent])
    _P.hatch(prop.d, [tent], angle=-40, spacing=12, value=(140, 140, 144),
             alpha=70, seed=seed + 30, dash=(12, 22, 6), width=1.5)
    _P.stroke(prop.d, tent + [tent[0]], value=(44, 44, 48), alpha=215, width=2.8,
              wob=1.4, seed=seed + 31)
    _P.stroke(prop.d, [(260, 600), (260, 900)], value=(80, 80, 84), alpha=160,
              width=1.8, wob=1.0, seed=seed + 32, passes=1)
    door = [(230, 900), (260, 780), (290, 900)]
    _P.stroke(prop.d, door + [door[0]], value=(70, 70, 74), alpha=180, width=2.0,
              wob=0.8, seed=seed + 33, passes=1)
    _P.stroke(prop.d, [(80, 900), (40, 880)], value=(70, 70, 74), alpha=150,
              width=1.6, wob=0.8, seed=seed + 34, passes=1)
    # 모닥불: 통나무 왼쪽 빈 곳(텐트와 통나무 사이)에 두어야 가려지지 않는다.
    for (lx_, lyy_, off) in ((700, 880, 40), (820, 880, 41)):
        _P.stroke(prop.d, [(lx_, lyy_), (lx_ + 120, lyy_)], value=(60, 60, 64),
                  alpha=190, width=3.0, wob=1.0, seed=seed + off)
    flame = _P.blob(800, 800, 60, 80, bumps=5, seed=seed + 42, amp=0.15)
    _P.solid(prop, [flame])
    _P.stroke(prop.d, flame + [flame[0]], value=(60, 60, 64), alpha=200, width=2.4,
              wob=1.2, seed=seed + 43)
    inner = _P.blob(800, 820, 30, 40, bumps=4, seed=seed + 44, amp=0.12)
    _P.stroke(prop.d, inner + [inner[0]], value=(90, 90, 94), alpha=150, width=1.8,
              wob=1.0, seed=seed + 45, passes=1)
    for (ex_, ey_, off) in ((770, 700, 46), (820, 660, 47), (790, 620, 48)):
        _P.stroke(prop.d, [(ex_ - 2, ey_), (ex_ + 2, ey_)], value=(110, 110, 114),
                  alpha=150, width=1.6, wob=0.5, seed=seed + off, passes=1)
        _P.stroke(prop.d, [(ex_, ey_ - 2), (ex_, ey_ + 2)], value=(110, 110, 114),
                  alpha=150, width=1.6, wob=0.5, seed=seed + off + 10, passes=1)
    # 통나무 의자: 엉덩이(표준 x 1050~1216, dx=250 → 1300~1466) 아래, 윗면 y 710.
    log = [(1000, 710), (1650, 710), (1650, 760), (1000, 760)]
    _P.solid(prop, [log])
    _P.hatch(prop.d, [log], angle=0, spacing=10, value=(130, 130, 134), alpha=55,
             seed=seed + 50, dash=(14, 30, 8), width=1.5)
    _P.stroke(prop.d, log + [log[0]], value=(48, 48, 52), alpha=215, width=2.6,
              wob=1.2, seed=seed + 51)
    for (sx0_, off) in ((1080, 52), (1560, 53)):
        _P.stroke(prop.d, [(sx0_, 760), (sx0_, 900)], value=(48, 48, 52),
                  alpha=200, width=2.4, wob=1.4, seed=seed + off)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest",
                       (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 250, 0)


def _build_sunrise(bubble_c, rx, ry, trails, seed):
    # 29번: 동틀 때 산 위에서 해 보기. 인물은 오른쪽(dx=150, 머리 (1150,336)),
    # 해는 왼쪽 지평선에(인물이 왼쪽을 보니 해를 향한다). 팔은 내림(down) —
    # up 자세는 손이 머리·꼬리 원과 엉켰다. 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P.draw_bg(bg, "field", seed, (0, 0))
    # 뒤 낮은 능선(말풍선 아래쪽, y 560부터).
    _P.stroke(d, _P.catmull([(0, 660), (250, 600), (500, 640), (750, 580),
                             (1000, 630), (1250, 590), (1500, 630), (1920, 600)], 10),
              value=(130, 130, 134), alpha=110, width=2.0, wob=1.2, seed=seed + 10,
              passes=1)
    _P.stroke(d, _P.catmull([(0, 760), (350, 710), (700, 750), (1050, 700),
                             (1400, 740), (1920, 710)], 10),
              value=(120, 120, 124), alpha=130, width=2.2, wob=1.2, seed=seed + 11,
              passes=1)
    # 떠오르는 해: 지평선(y 700) 위 왼쪽.
    sun = _P.ellipse_poly(380, 620, 75, 75, n=32)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2,
              wob=0.8, seed=seed + 20)
    for (x0, y0, x1, y1, off) in ((380, 525, 380, 495, 21), (290, 545, 255, 505, 22),
                                  (470, 545, 505, 505, 23), (260, 620, 210, 620, 24),
                                  (500, 620, 550, 620, 25)):
        _P.stroke(d, [(x0, y0), (x1, y1)], value=(110, 110, 114), alpha=150,
                  width=2.0, wob=0.6, seed=seed + off, passes=1)
    # 구름(윤곽선만, 오른쪽 위) + 새(말풍선 아래쪽).
    cl = _P.ellipse_poly(1300, 180, 130, 45, n=26)
    _P.stroke(d, cl + [cl[0]], value=(130, 130, 134), alpha=110, width=1.8,
              wob=1.2, seed=seed + 30, passes=1)
    for (bx_, by_, off) in ((650, 520, 31), (800, 560, 32)):
        _P.stroke(d, [(bx_, by_), (bx_ + 12, by_ - 10), (bx_ + 24, by_)],
                  value=(90, 90, 94), alpha=170, width=1.8, wob=0.6,
                  seed=seed + off, passes=1)
    _grass_tufts(prop.d, (250, 500, 1450, 1750), seed + 40)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down",
                       (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 150, 0)


def _build_sunset(bubble_c, rx, ry, trails, seed):
    # 30번: 들판에 서서 노을 보기. 인물은 왼쪽(dx=-150, 머리 (850,336)).
    # 왼쪽 지평선에 지는 해 + 긴 햇살, 앞쪽 키 큰 풀, 왼쪽 하늘에 새.
    # 말풍선은 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P.draw_bg(bg, "field", seed, (0, 0))
    # 지는 해: 지평선(y 700)에 반쯤 걸친 큰 원.
    sun = _P.ellipse_poly(380, 640, 85, 85, n=32)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2,
              wob=0.8, seed=seed + 10)
    # 긴 햇살(가로).
    for (x0, y0, x1, y1, off) in ((500, 600, 750, 590, 11), (500, 660, 800, 660, 12),
                                  (480, 540, 700, 530, 13)):
        _P.stroke(d, [(x0, y0), (x1, y1)], value=(120, 120, 124), alpha=110,
                  width=1.8, wob=0.8, seed=seed + off, passes=1, step=6)
    # 새(왼쪽 하늘, 말풍선 밖).
    for (bx_, by_, off) in ((600, 200, 20), (750, 150, 21), (680, 260, 22)):
        _P.stroke(d, [(bx_, by_), (bx_ + 12, by_ - 10), (bx_ + 24, by_)],
                  value=(90, 90, 94), alpha=170, width=1.8, wob=0.6,
                  seed=seed + off, passes=1)
    # 앞쪽 키 큰 풀(아래쪽, 인물 발 앞).
    for i, gx in enumerate((150, 300, 550, 1200, 1450, 1700, 1850)):
        _P.stroke(prop.d, [(gx, 1000), (gx + 8, 920)], value=(100, 100, 104),
                  alpha=140, width=1.8, wob=1.0, seed=seed + 30 + i * 3, passes=1)
        _P.stroke(prop.d, [(gx + 20, 1000), (gx + 12, 930)], value=(100, 100, 104),
                  alpha=130, width=1.7, wob=1.0, seed=seed + 31 + i * 3, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down",
                       (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


CUSTOM_BUILDERS = {
    "mountain": _build_mountain,
    "forest": _build_forest,
    "meadow": _build_meadow,
    "stream": _build_stream,
    "waterfall": _build_waterfall,
    "hill": _build_hill,
    "tree_shade": _build_tree_shade,
    "camping": _build_camping,
    "sunrise": _build_sunrise,
    "sunset": _build_sunset,
}
