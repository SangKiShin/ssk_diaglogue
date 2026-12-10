#!/usr/bin/env python3
"""51~60번 맞춤 빌더 (계절·날씨 블록).

pose_lib.py / gen_scenes.py / scene_*.py는 건드리지 않는다.
통합은 코디네이터가 한다. 헬퍼는 전부 _P.<이름> 속성으로 참조한다.
"""
import pose_lib as _P


def _cloak(torso, seed):
    """서기 몸통의 등 굽음을 망토로 가린다. 표준 좌표, torso 레이어에 그린다.
    등은 오른쪽(등선 쪽)이라 망토도 오른쪽에 둔다."""
    td = torso.d
    cloak = [(1052, 470), (1090, 480), (1150, 530), (1196, 610), (1216, 706),
             (1190, 760), (1120, 760), (1100, 650), (1075, 540)]
    _P.solid(torso, [cloak])
    _P.hatch(td, [cloak], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
             seed=seed, dash=(16, 34, 8), width=1.5)
    _P.stroke(td, cloak + [cloak[0]], value=(44, 44, 48), alpha=215, width=2.6,
              wob=1.2, seed=seed + 1)


def _build_cherry(bubble_c, rx, ry, trails, seed):
    # 51번: 벚꽃 나무 아래 앉기. 큰 벚나무는 오른쪽, 인물은 왼쪽 낮은 바위에 앉는다.
    # tree_shade(일반 나무)와 다르게 나무를 화면 오른쪽 크게, 바위를 납작하게 그린다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = prop.d
    # 바위(인물 엉덩이 아래, 상단 y~700이 앉는 면).
    rock = [(480, 900), (500, 770), (620, 700), (1000, 700), (1080, 780), (1050, 900)]
    _P.solid(prop, [rock])
    _P.hatch(d, [rock], angle=-40, spacing=12, value=(132, 132, 136), alpha=50,
             seed=seed + 1, dash=(16, 34, 8), width=1.5)
    _P.stroke(d, rock + [rock[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.2, seed=seed + 2)
    _P.stroke(d, [(680, 760), (820, 750)], value=(110, 110, 114), alpha=120, width=1.5,
              wob=0.8, seed=seed + 3, passes=1)
    # 벚나무: 줄기 + 가지 + 겹친 수관 3개.
    _P.stroke(d, [(1470, 900), (1480, 700), (1462, 520)], value=(70, 70, 74), alpha=210,
              width=5.0, wob=1.0, seed=seed + 4)
    _P.stroke(d, [(1465, 560), (1300, 440)], value=(70, 70, 74), alpha=200, width=3.0,
              wob=1.0, seed=seed + 5)
    _P.stroke(d, [(1475, 500), (1620, 420)], value=(70, 70, 74), alpha=200, width=3.0,
              wob=1.0, seed=seed + 6)
    _P.stroke(d, [(1470, 620), (1330, 560)], value=(70, 70, 74), alpha=190, width=2.6,
              wob=1.0, seed=seed + 7)
    for (cx_, cy_, crx, cry_) in ((1500, 320, 300, 170), (1300, 380, 200, 130), (1700, 360, 190, 120)):
        can = _P.blob(cx_, cy_, crx, cry_, bumps=6, seed=seed + cx_, amp=0.12)
        _P.solid(prop, [can])
        _P.stroke(d, can + [can[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2,
                  seed=seed + cx_ + 1, passes=2, step=5)
    # 흩날리는 꽃잎: 말풍선(80~880, 90~470) 영역은 피한다.
    for (px_, py_, rot) in ((1200, 520, 0.4), (1350, 600, -0.3), (1100, 700, 0.2),
                            (1500, 650, 0.5), (1700, 550, -0.4), (1000, 820, 0.3),
                            (1250, 850, -0.2), (1600, 780, 0.4), (900, 600, -0.5),
                            (700, 700, 0.3), (500, 800, -0.3), (1450, 480, 0.2),
                            (1750, 480, -0.4), (1150, 450, 0.5)):
        pet = _P.ellipse_poly(px_, py_, 14, 8, n=14, rot=rot)
        _P.stroke(d, pet + [pet[0]], value=(90, 90, 94), alpha=170, width=1.8, wob=0.8,
                  seed=seed + px_ + py_, passes=1)
    for (px_, py_) in ((600, 905), (800, 910), (1300, 905)):
        pet = _P.ellipse_poly(px_, py_, 14, 6, n=14, rot=0.2)
        _P.stroke(d, pet + [pet[0]], value=(110, 110, 114), alpha=130, width=1.5, wob=0.6,
                  seed=seed + px_, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -8.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -300, 0)


def _build_summer_shade(bubble_c, rx, ry, trails, seed):
    # 52번: 처마 밑에 앉아 부채 부치기. 처마 지붕은 왼쪽 위만, 인물은 왼쪽 마루에 앉는다.
    # 말풍선은 오른쪽 상단. 부채는 손에 직접 그린다(공용 handprop에 부채 없음).
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P._room_bg(bg, seed)
    d = prop.d
    # 처마 지붕: 왼쪽 위에서 오른쪽 아래로 기운 띠. 꼬리 원이 지붕에 닿지 않게
    # 말풍선 쪽(오른쪽) 아래로 여유를 두고 높게 단다.
    roof = [(40, 140), (1050, 240), (1050, 285), (40, 185)]
    _P.solid(prop, [roof])
    _P.hatch(d, [roof], angle=-40, spacing=12, value=(132, 132, 136), alpha=50,
             seed=seed + 1, dash=(16, 34, 8), width=1.5)
    _P.stroke(d, roof + [roof[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.2, seed=seed + 2)
    for tx in range(140, 1000, 110):
        ty_top = 140 + (tx - 40) * 100 // 1010
        ty_bot = 185 + (tx - 40) * 100 // 1010
        _P.stroke(d, [(tx, ty_top), (tx + 18, ty_bot)], value=(100, 100, 104), alpha=140,
                  width=1.6, wob=0.6, seed=seed + tx, passes=1)
    # 기둥 + 마루(앉는 면 y~706) + 계단.
    _P._rect_solid(prop, [(1000, 280), (1035, 280), (1035, 900), (1000, 900)], seed + 10)
    _P._rect_solid(prop, [(100, 706), (1100, 706), (1100, 780), (100, 780)], seed + 11)
    for yy in (730, 758):
        _P.stroke(d, [(120, yy), (1080, yy)], value=(100, 100, 104), alpha=130, width=1.5,
                  wob=0.6, seed=seed + yy, passes=1, step=5)
    _P._rect_solid(prop, [(100, 780), (1100, 780), (1100, 900), (100, 900)], seed + 12)
    _P.stroke(d, [(120, 830), (1080, 830)], value=(100, 100, 104), alpha=120, width=1.5,
              wob=0.6, seed=seed + 13, passes=1, step=5)
    _P._rect_solid(prop, [(1100, 820), (1260, 820), (1260, 900), (1100, 900)], seed + 14)
    # 풍경(처마 밑, 머리 왼쪽): 줄 + 종 + 짧은 끈 2개.
    # 꼬리 원이 지나는 x 830~980은 피한다.
    _P.stroke(d, [(620, 242), (620, 300)], value=(60, 60, 64), alpha=200, width=2.0,
              wob=0.6, seed=seed + 15, passes=1)
    bell = [(600, 300), (640, 300), (635, 340), (605, 340)]
    _P.solid(prop, [bell])
    _P.stroke(d, bell + [bell[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + 16)
    _P.stroke(d, [(610, 340), (605, 390)], value=(60, 60, 64), alpha=190, width=1.8,
              wob=0.6, seed=seed + 17, passes=1)
    _P.stroke(d, [(630, 340), (635, 385)], value=(60, 60, 64), alpha=190, width=1.8,
              wob=0.6, seed=seed + 18, passes=1)
    # 마루 끝 화분.
    pot = [(1150, 700), (1250, 700), (1240, 780), (1160, 780)]
    _P.solid(prop, [pot])
    _P.stroke(d, pot + [pot[0]], value=(48, 48, 52), alpha=215, width=2.6, wob=1.0, seed=seed + 19)
    for (lx_, ly_, lr, rot) in ((1180, 640, 24, -0.4), (1210, 610, 28, 0.1), (1240, 650, 22, 0.5)):
        leaf = _P.ellipse_poly(lx_, ly_, lr, lr * 1.6, n=18, rot=rot)
        _P.stroke(d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8,
                  seed=seed + lx_, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -11.0, seed)
    # 부채: forward 손(850, 610) 위로 펼친 반원 + 살 + 자루. 표준 좌표로 그린다.
    hd = handprop.d
    fan = _P.blob(850, 555, 70, 55, bumps=5, seed=seed + 30, amp=0.08)
    _P.solid(handprop, [fan])
    _P.stroke(hd, fan + [fan[0]], value=(50, 50, 54), alpha=215, width=2.4, wob=1.0, seed=seed + 31)
    for (fx0, fy0) in ((790, 540), (820, 520), (850, 505), (880, 520), (910, 540)):
        _P.stroke(hd, [(850, 610), (fx0, fy0)], value=(80, 80, 84), alpha=170, width=1.8,
                  wob=0.6, seed=seed + fx0, passes=1)
    _P.stroke(hd, [(850, 610), (850, 650)], value=(50, 50, 54), alpha=210, width=2.4,
              wob=0.6, seed=seed + 32, passes=1)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -250, 0)


def _build_autumn_leaves(bubble_c, rx, ry, trails, seed):
    # 53번: 낙엽 쌓인 벤치에 앉기. 벤치는 가로로 길게, 등받이는 오른쪽 끝만.
    # 왼쪽 위에서 뻗은 단풍 가지 + 벤치 왼쪽 끝·땅에 낙엽 더미.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = prop.d
    # 단풍 가지: 말풍선 아래쪽(말풍선 하단 y~480)에만, 왼쪽에서 가운데로.
    _P.stroke(d, _P.catmull([(60, 520), (300, 560), (550, 520), (750, 560)], 8),
              value=(70, 70, 74), alpha=200, width=4.0, wob=1.0, seed=seed + 1)
    _P.stroke(d, [(300, 560), (260, 640)], value=(70, 70, 74), alpha=180, width=2.2,
              wob=0.8, seed=seed + 2, passes=1)
    for (lx_, ly_, rot) in ((200, 540, 0.3), (350, 570, -0.4), (500, 540, 0.5), (650, 570, -0.2)):
        leaf = _P.ellipse_poly(lx_, ly_, 22, 14, n=16, rot=rot)
        _P.stroke(d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8,
                  seed=seed + lx_ + ly_, passes=1)
    # 벤치: 긴 좌판 + 오른쪽 끝 등받이 + 다리.
    _P._rect_solid(prop, [(450, 706), (1650, 706), (1650, 742), (450, 742)], seed + 10)
    _P._rect_solid(prop, [(1540, 500), (1640, 500), (1640, 706), (1540, 706)], seed + 11)
    for yy in (560, 620):
        _P.stroke(d, [(1540, yy), (1640, yy)], value=(92, 92, 96), alpha=155, width=1.6,
                  wob=1.0, seed=seed + yy)
    for (xa, xb) in ((500, 528), (1560, 1588)):
        _P.stroke(d, [(xa, 742), (xb - 6, 902)], value=(48, 48, 52), alpha=208, width=2.4,
                  wob=1.6, seed=seed + xa)
        _P.stroke(d, [(xb, 742), (xa + 8, 902)], value=(70, 70, 74), alpha=165, width=1.9,
                  wob=1.6, seed=seed + xb)
    # 낙엽 더미: 벤치 왼쪽 끝 + 땅 양쪽.
    for (cx_, cy_, crx, cry_) in ((560, 680, 110, 28), (330, 880, 140, 30), (1720, 885, 120, 28)):
        heap = _P.blob(cx_, cy_, crx, cry_, bumps=5, seed=seed + cx_, amp=0.12)
        _P.solid(prop, [heap])
        _P.stroke(d, heap + [heap[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=1.0,
                  seed=seed + cx_ + 1)
    # 땅 더미 위 낙엽 몇 장(납작한 타원만 두면 웅덩이처럼 보인다).
    for (px_, py_, rot) in ((280, 865, 0.3), (380, 870, -0.4), (1680, 872, 0.5), (1760, 878, -0.3)):
        leaf = _P.ellipse_poly(px_, py_, 18, 10, n=14, rot=rot)
        _P.stroke(d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8,
                  seed=seed + px_ + py_, passes=1)
    # 떨어지는 낙엽: 말풍선(80~920, 80~480) 영역은 피한다.
    for (px_, py_, rot) in ((1050, 300, 0.4), (1250, 420, -0.3), (1500, 350, 0.5),
                            (1700, 280, -0.4), (1100, 600, 0.2), (1400, 650, -0.5),
                            (1650, 600, 0.3), (950, 750, -0.2), (600, 600, 0.4),
                            (350, 700, -0.3), (800, 850, 0.2), (1750, 750, -0.4)):
        leaf = _P.ellipse_poly(px_, py_, 16, 9, n=14, rot=rot)
        _P.stroke(d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.8,
                  seed=seed + px_ + py_, passes=1)
        _P.stroke(d, [(px_ - 12, py_), (px_ + 12, py_)], value=(100, 100, 104), alpha=130,
                  width=1.4, wob=0.5, seed=seed + px_ + 1, passes=1, step=4)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 150, 0)


def _build_winter_coat(bubble_c, rx, ry, trails, seed):
    # 54번: 코트 입고 눈 오는 벤치에 앉기. 벤치 왼쪽 끝 등받이 + 눈 덮인 좌판,
    # 오른쪽 눈사람, 코트는 torso 레이어에 덧그린다(무릎까지 내려오는 긴 코트).
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = prop.d
    # 눈 더미(땅) + 눈송이: 말풍선(1020~1880, 90~510) 영역은 피한다.
    for (cx_, cy_, crx, cry_) in ((300, 905, 260, 25), (1650, 905, 240, 25)):
        drift = _P.blob(cx_, cy_, crx, cry_, bumps=5, seed=seed + cx_, amp=0.1)
        _P.stroke(d, drift + [drift[0]], value=(120, 120, 124), alpha=110, width=1.6,
                  wob=1.0, seed=seed + cx_ + 1, passes=1)
    for (fx_, fy_) in ((200, 200), (400, 350), (700, 180), (900, 400), (300, 600),
                       (600, 750), (950, 650), (1200, 600), (1500, 650), (1700, 750),
                       (100, 500), (800, 850), (1300, 850), (1600, 880), (500, 500), (1000, 600)):
        _P.stroke(d, [(fx_ - 7, fy_), (fx_ + 7, fy_)], value=(110, 110, 114), alpha=150,
                  width=1.6, wob=0.4, seed=seed + fx_, passes=1)
        _P.stroke(d, [(fx_, fy_ - 7), (fx_, fy_ + 7)], value=(110, 110, 114), alpha=150,
                  width=1.6, wob=0.4, seed=seed + fy_, passes=1)
    # 벤치: 좌판 + 왼쪽 끝 등받이 + 눈 캡.
    _P._rect_solid(prop, [(350, 706), (1500, 706), (1500, 742), (350, 742)], seed + 10)
    _P._rect_solid(prop, [(380, 500), (460, 500), (460, 706), (380, 706)], seed + 11)
    for yy in (560, 620):
        _P.stroke(d, [(380, yy), (460, yy)], value=(92, 92, 96), alpha=155, width=1.6,
                  wob=1.0, seed=seed + yy)
    for (xa, xb) in ((400, 428), (1420, 1448)):
        _P.stroke(d, [(xa, 742), (xb - 6, 902)], value=(48, 48, 52), alpha=208, width=2.4,
                  wob=1.6, seed=seed + xa)
        _P.stroke(d, [(xb, 742), (xa + 8, 902)], value=(70, 70, 74), alpha=165, width=1.9,
                  wob=1.6, seed=seed + xb)
    cap = [(350, 694), (1500, 694), (1500, 710), (350, 710)]
    _P.solid(prop, [cap])
    _P.stroke(d, cap + [cap[0]], value=(130, 130, 134), alpha=120, width=1.6, wob=1.0,
              seed=seed + 12, passes=1)
    cap2 = [(380, 488), (460, 488), (460, 504), (380, 504)]
    _P.solid(prop, [cap2])
    _P.stroke(d, cap2 + [cap2[0]], value=(130, 130, 134), alpha=120, width=1.6, wob=1.0,
              seed=seed + 13, passes=1)
    # 눈사람(오른쪽): 몸통·가슴·머리 + 목도리 + 나뭇가지 팔.
    for (cx_, cy_, cr) in ((1640, 850, 58), (1640, 765, 44), (1640, 700, 30)):
        ball = _P.ellipse_poly(cx_, cy_, cr, cr, n=26)
        _P.solid(prop, [ball])
        _P.stroke(d, ball + [ball[0]], value=(70, 70, 74), alpha=190, width=2.2, wob=1.0,
                  seed=seed + cx_ + cy_)
    _P.stroke(d, [(1615, 728), (1665, 730)], value=(60, 60, 64), alpha=195, width=3.2,
              wob=1.0, seed=seed + 20)
    _P.stroke(d, [(1660, 730), (1655, 780)], value=(60, 60, 64), alpha=190, width=2.6,
              wob=0.8, seed=seed + 21)
    _P.stroke(d, [(1600, 760), (1540, 720)], value=(70, 70, 74), alpha=190, width=2.2,
              wob=0.8, seed=seed + 22)
    _P.stroke(d, [(1680, 760), (1740, 720)], value=(70, 70, 74), alpha=190, width=2.2,
              wob=0.8, seed=seed + 23)
    _P.stroke(d, [(1630, 692), (1636, 692)], value=(60, 60, 64), alpha=190, width=2.0,
              wob=0.5, seed=seed + 24, passes=1)
    _P.stroke(d, [(1646, 692), (1652, 692)], value=(60, 60, 64), alpha=190, width=2.0,
              wob=0.5, seed=seed + 25, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -14.0, seed)
    # 긴 코트: torso 레이어에 허리부터 무릎까지 덧그린다(표준 좌표).
    # 허리 폭은 몸통에 맞추고 아래로만 살짝 퍼지게 — 좌판처럼 넓으면 판자로 보인다.
    td = torso.d
    coat = [(1090, 690), (1215, 690), (1235, 830), (1060, 830)]
    _P.solid(torso, [coat])
    _P.hatch(td, [coat], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
             seed=seed + 30, dash=(16, 34, 8), width=1.5)
    _P.stroke(td, coat + [coat[0]], value=(44, 44, 48), alpha=215, width=2.6, wob=1.2, seed=seed + 31)
    _P.stroke(td, [(1150, 690), (1150, 830)], value=(90, 90, 94), alpha=150, width=1.8,
              wob=0.8, seed=seed + 35, passes=1)
    for (bx_, by_) in ((1150, 730), (1150, 770)):
        dot = _P.ellipse_poly(bx_, by_, 5, 5, n=12)
        _P.stroke(td, dot + [dot[0]], value=(60, 60, 64), alpha=190, width=1.8, wob=0.5,
                  seed=seed + bx_ + by_, passes=1)
    _P.stroke(td, [(1050, 480), (1075, 460)], value=(50, 50, 54), alpha=200, width=2.2,
              wob=0.8, seed=seed + 32, passes=1)
    _P.stroke(td, [(1170, 480), (1145, 460)], value=(50, 50, 54), alpha=200, width=2.2,
              wob=0.8, seed=seed + 33, passes=1)
    for (sx_, sy_, sr_) in ((1062, 472, 26), (1185, 476, 24)):
        snow = _P.ellipse_poly(sx_, sy_, sr_, 10, n=16)
        _P.solid(torso, [snow])
        _P.stroke(td, snow + [snow[0]], value=(120, 120, 124), alpha=130, width=1.6,
                  wob=0.8, seed=seed + sx_, passes=1)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -200, 0)


def _build_fog(bubble_c, rx, ry, trails, seed):
    # 55번: 안개 낀 들판에 서 있기. 옅은 나무 실루엣 2그루 + 안개 띠 2줄 + 희미한 울타리.
    # 서기 몸통 숙임이 어색해지지 않게 variant down + 고개 숙임(-14)으로 정면 응시 대신 아래를 본다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    for (tx_, ty_, tr_) in ((250, 640, 90), (1690, 660, 100)):
        tree = _P.blob(tx_, ty_, tr_, tr_ * 1.4, bumps=6, seed=seed + tx_, amp=0.12)
        _P.stroke(d, tree + [tree[0]], value=(120, 120, 124), alpha=90, width=2.0, wob=1.2,
                  seed=seed + tx_ + 1, passes=1, step=5)
        _P.stroke(d, [(tx_ - 4, 720), (tx_, 900)], value=(120, 120, 124), alpha=90, width=4.0,
                  wob=1.0, seed=seed + tx_ + 2, passes=1)
    # 안개 띠: 가로로 옅은 해칭 띠 2줄(말풍선 아래쪽에만).
    for (fy0, fy1) in ((520, 580), (760, 820)):
        _P.hatch(d, [[(60, fy0), (1860, fy0), (1860, fy1), (60, fy1)]], angle=0, spacing=12,
                 value=(150, 150, 154), alpha=55, seed=seed + fy0, dash=(20, 30, 10), width=1.4)
        _P.stroke(d, [(80, fy0 + 30), (1840, fy0 + 30)], value=(150, 150, 154), alpha=70,
                  width=1.4, wob=1.2, seed=seed + fy0 + 1, passes=1)
    # 희미한 울타리(왼쪽만).
    for px_ in (350, 650):
        _P.stroke(d, [(px_, 790), (px_, 900)], value=(120, 120, 124), alpha=100, width=2.4,
                  wob=1.0, seed=seed + px_, passes=1)
    _P.stroke(d, [(300, 820), (700, 815)], value=(120, 120, 124), alpha=100, width=2.0,
              wob=1.0, seed=seed + 30, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1000, 336), -14.0, seed)
    # 지팡이: down 손(1000, 720)에서 땅까지. 앞으로 숙인 자세에 기대는 이유를 준다.
    pd = prop.d
    _P.stroke(pd, [(1005, 715), (965, 905)], value=(50, 50, 54), alpha=210, width=2.6,
              wob=0.8, seed=seed + 40)
    knob = _P.ellipse_poly(1005, 712, 9, 9, n=14)
    _P.stroke(pd, knob + [knob[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.6,
              seed=seed + 41, passes=1)
    _cloak(torso, seed + 50)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_wind(bubble_c, rx, ry, trails, seed):
    # 56번: 바람에 코트 날리는 언덕에 서기. 뒤 언덕 능선 2줄 + 오른쪽으로 휘는 풀 +
    # torso 레이어에 코트 자락·목도리를 오른쪽으로 날린다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    _P.stroke(d, _P.catmull([(60, 700), (350, 640), (700, 690), (1100, 645), (1500, 695), (1860, 660)], 10),
              value=(120, 120, 124), alpha=120, width=1.8, wob=1.2, seed=seed + 1, passes=1)
    _P.stroke(d, _P.catmull([(60, 720), (500, 680), (1000, 715), (1860, 690)], 10),
              value=(140, 140, 144), alpha=90, width=1.6, wob=1.2, seed=seed + 2, passes=1)
    # 오른쪽으로 휘는 풀: 인물 발밑(850~1250)은 비운다.
    for gx in range(150, 1800, 120):
        if 850 <= gx <= 1250:
            continue
        _P.stroke(d, [(gx, 900), (gx + 28, 860)], value=(120, 120, 124), alpha=90, width=1.4,
                  wob=0.8, seed=seed + gx, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1000, 336), -14.0, seed)
    # 날리는 코트 자락 + 목도리: torso 레이어, 표준 좌표, 오른쪽으로.
    td = torso.d
    tail = _P.catmull([(1190, 600), (1300, 630), (1400, 700), (1360, 770), (1260, 760), (1200, 700)], 8)
    _P.solid(torso, [tail])
    _P.hatch(td, [tail], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
             seed=seed + 30, dash=(16, 34, 8), width=1.5)
    _P.stroke(td, tail + [tail[0]], value=(44, 44, 48), alpha=215, width=2.6, wob=1.2, seed=seed + 31)
    _P.stroke(td, _P.catmull([(1040, 480), (1180, 500), (1330, 490), (1450, 520)], 8),
              value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + 32)
    _P.stroke(td, _P.catmull([(1045, 500), (1170, 530), (1300, 540)], 8),
              value=(70, 70, 74), alpha=180, width=2.0, wob=0.8, seed=seed + 33, passes=1)
    tip = [(1450, 520), (1490, 505), (1470, 545)]
    _P.solid(torso, [tip])
    _P.stroke(td, tip + [tip[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + 34)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -100, 0)


def _build_rainbow(bubble_c, rx, ry, trails, seed):
    # 57번: 비 갠 들판에서 무지개 보기. 무지개는 왼쪽 절반에만(중심 450,900, 반지름 520/470/420),
    # 말풍선은 오른쪽 상단. 인물은 오른쪽에 서서 왼쪽 위를 올려다본다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    for (rr, off) in ((520, 1), (470, 2), (420, 3)):
        pts = []
        for k in range(0, 19):
            a = _P.math.pi * (5.0 + 170.0 * k / 18.0) / 180.0
            pts.append((450 + rr * _P.math.cos(a), 900 - rr * _P.math.sin(a)))
        _P.stroke(d, _P.catmull(pts, 6), value=(80, 80, 84), alpha=200, width=3.0,
                  wob=1.0, seed=seed + off)
    # 웅덩이 + 햇살(오른쪽 아래, 말풍선 아래).
    pud = _P.ellipse_poly(450, 950, 230, 16, n=28)
    _P.stroke(d, pud + [pud[0]], value=(120, 120, 124), alpha=120, width=1.8, wob=1.0,
              seed=seed + 10, passes=1)
    _P.stroke(d, [(350, 950), (550, 950)], value=(140, 140, 144), alpha=90, width=1.4,
              wob=0.6, seed=seed + 11, passes=1, step=5)
    sun = _P.ellipse_poly(1700, 620, 42, 42, n=28)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 12)
    for k in range(8):
        a = _P.math.pi * k / 4.0
        _P.stroke(d, [(1700 + 56 * _P.math.cos(a), 620 + 56 * _P.math.sin(a)),
                      (1700 + 74 * _P.math.cos(a), 620 + 74 * _P.math.sin(a))],
                  value=(100, 100, 104), alpha=150, width=1.8, wob=0.5, seed=seed + 20 + k, passes=1)
    cloud = _P.blob(1500, 600, 90, 30, bumps=5, seed=seed + 30, amp=0.1)
    _P.stroke(d, cloud + [cloud[0]], value=(120, 120, 124), alpha=120, width=1.8, wob=1.0,
              seed=seed + 31, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "up", (1000, 336), -8.0, seed)
    _cloak(torso, seed + 40)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -50, 0)


def _build_moon(bubble_c, rx, ry, trails, seed):
    # 58번: 달빛 아래 서 있기. 큰 달은 왼쪽 상단, 별은 말풍선 밖 왼쪽 하늘에만,
    # 오른쪽에는 나무 실루엣, 땅에는 달빛 패치.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = bg.d
    for (sx_, sy_, sr_) in ((150, 180, 4), (350, 260, 3), (550, 150, 4), (750, 300, 3),
                            (950, 200, 4), (250, 400, 3), (650, 420, 3), (900, 450, 3)):
        _P.stroke(d, [(sx_ - sr_ * 2, sy_), (sx_ + sr_ * 2, sy_)], value=(90, 90, 94),
                  alpha=170, width=1.6, wob=0.4, seed=seed + sx_, passes=1)
        _P.stroke(d, [(sx_, sy_ - sr_ * 2), (sx_, sy_ + sr_ * 2)], value=(90, 90, 94),
                  alpha=170, width=1.6, wob=0.4, seed=seed + sy_, passes=1)
    moon = _P.ellipse_poly(320, 230, 62, 62, n=28)
    _P.solid(bg, [moon])
    _P.stroke(d, moon + [moon[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 1)
    halo = _P.ellipse_poly(320, 230, 82, 82, n=28)
    _P.stroke(d, halo + [halo[0]], value=(120, 120, 124), alpha=80, width=1.6, wob=1.0,
              seed=seed + 2, passes=1)
    for (cx_, cy_, cr_) in ((300, 210, 10), (340, 250, 8)):
        crat = _P.ellipse_poly(cx_, cy_, cr_, cr_, n=14)
        _P.stroke(d, crat + [crat[0]], value=(100, 100, 104), alpha=100, width=1.6,
                  wob=0.6, seed=seed + cx_, passes=1)
    # 달빛 패치(땅) + 오른쪽 나무 실루엣(말풍선 하단 아래로 내린다).
    patch = _P.ellipse_poly(700, 965, 320, 18, n=28)
    _P.stroke(d, patch + [patch[0]], value=(120, 120, 124), alpha=100, width=1.8, wob=1.0,
              seed=seed + 3, passes=1)
    _P.stroke(d, [(500, 965), (900, 965)], value=(140, 140, 144), alpha=80, width=1.4,
              wob=0.6, seed=seed + 4, passes=1, step=5)
    td = prop.d
    _P.stroke(td, [(1700, 900), (1692, 700)], value=(70, 70, 74), alpha=190, width=5.0,
              wob=1.0, seed=seed + 10)
    canopy = _P.blob(1695, 640, 120, 95, bumps=6, seed=seed + 11, amp=0.12)
    _P.stroke(td, canopy + [canopy[0]], value=(84, 84, 88), alpha=150, width=2.2, wob=1.2,
              seed=seed + 12, passes=1, step=5)
    _P.stroke(td, [(1695, 740), (1610, 670)], value=(70, 70, 74), alpha=170, width=2.2,
              wob=0.8, seed=seed + 13, passes=1)
    _P.stroke(td, [(1698, 700), (1780, 650)], value=(70, 70, 74), alpha=170, width=2.2,
              wob=0.8, seed=seed + 14, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "down", (1000, 336), -11.0, seed)
    _cloak(torso, seed + 50)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


def _build_firefly(bubble_c, rx, ry, trails, seed):
    # 59번: 여름밤 풀밭에서 반딧불 보기. 누운 자세(lie), 말풍선은 오른쪽 상단.
    # 반딧불은 말풍선 아래(y>=480)에만 뿌리고, 손 옆에 반딧불 든 작은 병을 둔다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "night", seed, (0, 0))
    d = prop.d
    for (fx_, fy_) in ((700, 520), (900, 560), (1200, 500), (1400, 560), (1600, 520),
                       (800, 700), (1100, 650), (1500, 700), (950, 480), (1300, 620),
                       (1700, 680), (600, 600)):
        dot = _P.ellipse_poly(fx_, fy_, 5, 7, n=12)
        _P.solid(prop, [dot])
        _P.stroke(d, dot + [dot[0]], value=(60, 60, 64), alpha=190, width=1.8, wob=0.5,
                  seed=seed + fx_ + fy_, passes=1)
        _P.stroke(d, [(fx_ - 10, fy_), (fx_ + 10, fy_)], value=(90, 90, 94), alpha=170,
                  width=1.5, wob=0.4, seed=seed + fx_, passes=1)
        _P.stroke(d, [(fx_, fy_ - 10), (fx_, fy_ + 10)], value=(90, 90, 94), alpha=170,
                  width=1.5, wob=0.4, seed=seed + fy_, passes=1)
    # 반딧불 병: lie 손(1050, 770)에서 dx -100 → (950, 770) 오른쪽 아래, 풀밭에 둔다.
    # 몸통 하단(y~818)에 닿으면 몸에 단 태그처럼 보이므로 땅(900)에 닿게 내린다.
    jar = [(1000, 840), (1060, 840), (1060, 900), (1000, 900)]
    _P.solid(prop, [jar])
    _P.stroke(d, jar + [jar[0]], value=(50, 50, 54), alpha=215, width=2.4, wob=0.8, seed=seed + 30)
    _P._rect_solid(prop, [(1002, 828), (1058, 828), (1058, 842), (1002, 842)], seed + 31)
    for (jx_, jy_) in ((1020, 862), (1040, 878)):
        dot = _P.ellipse_poly(jx_, jy_, 4, 5, n=10)
        _P.solid(prop, [dot])
        _P.stroke(d, dot + [dot[0]], value=(60, 60, 64), alpha=190, width=1.6, wob=0.5,
                  seed=seed + jx_ + jy_, passes=1)
    # 풀잎.
    for (gx_, gy_) in ((300, 890), (500, 900), (1300, 895), (1700, 900), (150, 880)):
        for (dx0, dy0) in ((-8, -14), (0, -18), (8, -12)):
            _P.stroke(d, [(gx_, gy_), (gx_ + dx0, gy_ + dy0)], value=(110, 110, 114),
                      alpha=120, width=1.4, wob=0.6, seed=seed + gx_ + dx0, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "lie", "lie", (760, 640), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -100, 0)


def _build_frost(bubble_c, rx, ry, trails, seed):
    # 60번: 서리 낀 창가에 앉기. 큰 창문은 오른쪽, 인물은 왼쪽 스툴에 앉는다.
    # 창 유리에는 고사리 서리 무늬, 왼쪽에는 찻잔 놓인 작은 탁자.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P._room_bg(bg, seed)
    d = prop.d
    # 창문: 틀 + 유리 + 십자창살 + 창틀.
    _P._rect_solid(prop, [(1250, 180), (1800, 180), (1800, 760), (1250, 760)], seed + 10)
    glass = [(1280, 210), (1770, 210), (1770, 730), (1280, 730)]
    _P.solid(prop, [glass])
    _P.stroke(d, glass + [glass[0]], value=(70, 70, 74), alpha=190, width=2.2, wob=1.0, seed=seed + 11)
    _P.stroke(d, [(1525, 210), (1525, 730)], value=(70, 70, 74), alpha=190, width=2.2,
              wob=0.8, seed=seed + 12, passes=1)
    _P.stroke(d, [(1280, 470), (1770, 470)], value=(70, 70, 74), alpha=190, width=2.2,
              wob=0.8, seed=seed + 13, passes=1)
    _P._rect_solid(prop, [(1230, 760), (1820, 760), (1820, 790), (1230, 790)], seed + 14)
    # 서리 고사리 무늬: 줄기 + 비스듬한 가지들(유리 안쪽 4곳).
    for (fx_, fy_) in ((1400, 300), (1650, 350), (1400, 600), (1650, 620)):
        _P.stroke(d, [(fx_, fy_ - 50), (fx_, fy_ + 50)], value=(110, 110, 114), alpha=120,
                  width=1.6, wob=0.6, seed=seed + fx_ + fy_, passes=1)
        for k in range(-2, 3):
            yy_ = fy_ + k * 22
            _P.stroke(d, [(fx_, yy_), (fx_ - 26, yy_ - 18)], value=(120, 120, 124),
                      alpha=110, width=1.4, wob=0.6, seed=seed + fx_ + yy_, passes=1)
            _P.stroke(d, [(fx_, yy_), (fx_ + 26, yy_ - 18)], value=(120, 120, 124),
                      alpha=110, width=1.4, wob=0.6, seed=seed + fy_ + yy_, passes=1)
    # 창틀 모서리 서리: 짧은 선 무리.
    for (cx_, cy_) in ((1300, 230), (1750, 230), (1300, 710), (1750, 710)):
        for k in range(4):
            _P.stroke(d, [(cx_ + k * 12, cy_), (cx_ + k * 12 + 8, cy_ + 14)],
                      value=(130, 130, 134), alpha=100, width=1.4, wob=0.6,
                      seed=seed + cx_ + k, passes=1, step=4)
    # 창밖 눈 더미(유리 하단).
    drift = _P.blob(1525, 715, 230, 22, bumps=5, seed=seed + 40, amp=0.1)
    _P.stroke(d, drift + [drift[0]], value=(120, 120, 124), alpha=110, width=1.6,
              wob=1.0, seed=seed + 41, passes=1)
    # 스툴(앉는 면 y~706) + 러그 + 작은 탁자 + 찻잔·김.
    # 인물은 dx -450으로 왼쪽에 앉으므로 스툴도 왼쪽으로 넓히고 탁자는 더 왼쪽으로.
    _P._rect_solid(prop, [(300, 706), (950, 706), (950, 742), (300, 742)], seed + 20)
    for xa in (350, 900):
        _P.stroke(d, [(xa, 742), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4,
                  wob=1.4, seed=seed + xa)
    rug = _P.ellipse_poly(620, 955, 320, 18, n=28)
    _P.stroke(bg.d, rug + [rug[0]], value=(120, 120, 124), alpha=90, width=1.6, wob=1.0,
              seed=seed + 21, passes=1)
    _P._rect_solid(prop, [(100, 760), (320, 760), (320, 790), (100, 790)], seed + 22)
    for xa in (130, 290):
        _P.stroke(d, [(xa, 790), (xa, 900)], value=(48, 48, 52), alpha=200, width=2.4,
                  wob=1.4, seed=seed + xa)
    mug = [(170, 700), (220, 700), (215, 760), (175, 760)]
    _P.solid(prop, [mug])
    _P.stroke(d, mug + [mug[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + 23)
    _P.stroke(d, [(220, 715), (240, 725), (236, 745)], value=(60, 60, 64), alpha=190,
              width=2.0, wob=0.6, seed=seed + 24, passes=1)
    _P.stroke(d, _P.catmull([(195, 690), (190, 660), (198, 640)], 6),
              value=(120, 120, 124), alpha=130, width=1.6, wob=0.8, seed=seed + 25, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "rest", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -450, 0)


CUSTOM_BUILDERS = {
    "cherry": _build_cherry,
    "summer_shade": _build_summer_shade,
    "autumn_leaves": _build_autumn_leaves,
    "winter_coat": _build_winter_coat,
    "fog": _build_fog,
    "wind": _build_wind,
    "rainbow": _build_rainbow,
    "moon": _build_moon,
    "firefly": _build_firefly,
    "frost": _build_frost,
}
