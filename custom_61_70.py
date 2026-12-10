#!/usr/bin/env python3
"""61~70번 맞춤 빌더 (창작·예술 블록).

pose_lib.py / gen_scenes.py / scene_*.py는 건드리지 않는다. 이 모듈만
pose_lib.CUSTOM_BUILDERS에 합쳐진다. 규약: 모듈 맨 위에서
`import pose_lib as _P`만 하고, 모든 헬퍼는 _P.<이름>으로 참조한다
(`from pose_lib import ...` 금지 — 순환 참조 방지).

인물은 표준 좌표로 그린 뒤 _custom_finish의 (dx, dy)로만 옮기고,
배경·가구(prop/bg 레이어)는 절대좌표 그대로 둔다.
"""
import pose_lib as _P


def _build_piano(bubble_c, rx, ry, trails, seed):
    # 61번: 업라이트 피아노 왼쪽, 사람은 오른쪽 의자에 앉아 건반을 누른다.
    # 악보대 + 음표 + 벽 액자. 말풍선은 오른쪽 상단, 피아노와 안 겹친다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 벽 액자(왼쪽 상단).
    frame = [(150, 180), (400, 180), (400, 340), (150, 340)]
    _P.stroke(d, frame + [frame[0]], value=(50, 50, 54), alpha=210, width=2.6, wob=1.0, seed=seed + 2)
    _P.stroke(d, [(190, 300), (360, 210)], value=(100, 100, 104), alpha=140, width=1.8, wob=0.8, seed=seed + 3, passes=1)
    _P.stroke(d, [(190, 240), (320, 240)], value=(120, 120, 124), alpha=110, width=1.4, wob=0.6, seed=seed + 4, passes=1, step=5)
    # 피아노 몸통 + 상판.
    _P._rect_solid(prop, [(120, 480), (780, 480), (780, 780), (120, 780)], seed + 10)
    _P.hatch(prop.d, [[(120, 480), (780, 480), (780, 780), (120, 780)]], angle=-40, spacing=12,
             value=(132, 132, 136), alpha=50, seed=seed + 11, dash=(16, 34, 8), width=1.5)
    for px in (300, 500):
        _P.stroke(prop.d, [(px, 500), (px, 760)], value=(90, 90, 94), alpha=140, width=1.6, wob=0.8, seed=seed + px, passes=1)
    _P._rect_solid(prop, [(100, 460), (800, 460), (800, 490), (100, 490)], seed + 12)
    for px in (180, 720):
        _P.stroke(prop.d, [(px, 780), (px, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.2, seed=seed + px)
    # 악보대 위 악보 + 오선.
    sheet = [(300, 350), (520, 350), (520, 470), (300, 470)]
    _P.solid(prop, [sheet])
    _P.stroke(prop.d, sheet + [sheet[0]], value=(46, 46, 50), alpha=215, width=2.4, wob=0.8, seed=seed + 13)
    for sy in (380, 400, 420, 440):
        _P.stroke(prop.d, [(320, sy), (500, sy)], value=(100, 100, 104), alpha=140, width=1.4, wob=0.5, seed=seed + sy, passes=1, step=5)
    for (nx, ny) in ((350, 392), (420, 382), (470, 402)):
        note = _P.ellipse_poly(nx, ny, 7, 5, n=12)
        _P.solid(prop, [note])
        _P.stroke(prop.d, [(nx + 6, ny), (nx + 6, ny - 26)], value=(50, 50, 54), alpha=200, width=1.8, wob=0.5, seed=seed + nx, passes=1)
    # 건반: 흰 건반 띠 + 검은 건반.
    _P._rect_solid(prop, [(780, 640), (1080, 640), (1080, 690), (780, 690)], seed + 14)
    for kx in (810, 870, 930, 990, 1040):
        _P._rect_solid(prop, [(kx, 640), (kx + 16, 640), (kx + 16, 668), (kx, 668)], seed + kx)
    # 떠다니는 음표 2개(피아노 위, 말풍선 밖).
    for (nx, ny) in ((620, 380), (690, 330)):
        note = _P.ellipse_poly(nx, ny, 12, 9, n=14)
        _P.solid(prop, [note])
        _P.stroke(prop.d, note + [note[0]], value=(50, 50, 54), alpha=200, width=2.0, wob=0.5, seed=seed + nx + ny, passes=1)
        _P.stroke(prop.d, [(nx + 11, ny), (nx + 11, ny - 40)], value=(50, 50, 54), alpha=200, width=2.0, wob=0.5, seed=seed + nx + ny + 1, passes=1)
    # 의자: 엉덩이(절대 ~1216) 아래.
    _P._rect_solid(prop, [(1130, 700), (1470, 700), (1470, 740), (1130, 740)], seed + 15)
    for px in (1180, 1420):
        _P.stroke(prop.d, [(px, 740), (px, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.2, seed=seed + px)
    rug = _P.ellipse_poly(900, 960, 500, 22, n=28)
    _P.stroke(d, rug + [rug[0]], value=(120, 120, 124), alpha=80, width=1.6, wob=1.0, seed=seed + 16, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_violin(bubble_c, rx, ry, trails, seed):
    # 62번: 의자에 앉아 바이올린을 켠다(서기 상체의 숙임이 두드러져 앉기로
    # 바꿨다). 바이올린은 턱 아래(front 레이어, 인물과 함께 이동), 활은
    # 뻗은 손에서 몸통을 가로지른다. 왼쪽 창문, 오른쪽 보면대.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 왼쪽 창문(낮).
    frame = [(120, 180), (420, 180), (420, 520), (120, 520)]
    _P.stroke(d, frame + [frame[0]], value=(50, 50, 54), alpha=215, width=3.0, wob=1.2, seed=seed + 2)
    _P.stroke(d, [(270, 180), (270, 520)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 3, passes=1)
    _P.stroke(d, [(120, 350), (420, 350)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 4, passes=1)
    sun = _P.ellipse_poly(270, 290, 34, 34, n=28)
    _P.solid(bg, [sun])
    _P.stroke(d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 5)
    _P._rect_solid(bg, [(100, 520), (440, 520), (440, 544), (100, 544)], seed + 6)
    # 보면대(오른쪽, 인물 뒤).
    _P.stroke(prop.d, [(1450, 640), (1450, 900)], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 10)
    stand_top = [(1380, 540), (1560, 520), (1540, 640), (1360, 660)]
    _P.solid(prop, [stand_top])
    _P.stroke(prop.d, stand_top + [stand_top[0]], value=(46, 46, 50), alpha=215, width=2.4, wob=0.8, seed=seed + 11)
    for sy in (570, 590, 610):
        _P.stroke(prop.d, [(1395, sy), (1530, sy - 8)], value=(100, 100, 104), alpha=140, width=1.4, wob=0.5, seed=seed + sy, passes=1, step=5)
    base = _P.ellipse_poly(1450, 900, 60, 12, n=20)
    _P.stroke(prop.d, base + [base[0]], value=(70, 70, 74), alpha=170, width=2.0, wob=0.8, seed=seed + 12, passes=1)
    # 의자: 엉덩이(절대 ~1116) 아래.
    _P._rect_solid(prop, [(1000, 700), (1350, 700), (1350, 740), (1000, 740)], seed + 13)
    for px in (1050, 1300):
        _P.stroke(prop.d, [(px, 740), (px, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.2, seed=seed + px)
    # 바이올린: 턱 아래 몸통 + 왼쪽으로 뻗은 목 + 활(front, 표준 좌표).
    body = _P.ellipse_poly(930, 460, 55, 75, n=24, rot=-0.5)
    _P.solid(front, [body])
    _P.stroke(front.d, body + [body[0]], value=(40, 40, 44), alpha=220, width=2.8, wob=1.0, seed=seed + 13)
    _P.stroke(front.d, [(885, 440), (770, 490)], value=(46, 46, 50), alpha=210, width=2.4, wob=0.8, seed=seed + 14)
    scroll = _P.ellipse_poly(762, 494, 10, 12, n=14)
    _P.stroke(front.d, scroll + [scroll[0]], value=(50, 50, 54), alpha=200, width=2.0, wob=0.6, seed=seed + 15, passes=1)
    _P.stroke(front.d, [(790, 470), (970, 450)], value=(90, 90, 94), alpha=150, width=1.4, wob=0.5, seed=seed + 16, passes=1, step=5)
    # 활: 뻗은 손(850, 610)에서 몸통을 가로질러 위로.
    _P.stroke(front.d, [(850, 615), (1010, 395)], value=(50, 50, 54), alpha=210, width=2.2, wob=0.8, seed=seed + 17)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -11.0, seed)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -100, 0)


def _build_paint(bubble_c, rx, ry, trails, seed):
    # 63번: 이젤 앞 캔버스에 그림을 그린다. 캔버스 안에 해·언덕·나무를
    # 직접 그려 넣고, 손에는 붓을 든다. 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 이젤 다리(캔버스 뒤).
    for (x0, y0, x1, y1) in ((700, 720, 640, 900), (1100, 720, 1180, 900), (900, 720, 900, 900)):
        _P.stroke(prop.d, [(x0, y0), (x1, y1)], value=(50, 50, 54), alpha=205, width=2.6, wob=1.0, seed=seed + x0, passes=1)
    # 캔버스 + 안에 그린 풍경.
    canvas = [(680, 430), (1120, 430), (1120, 720), (680, 720)]
    _P.solid(prop, [canvas])
    _P.stroke(prop.d, canvas + [canvas[0]], value=(44, 44, 48), alpha=220, width=2.8, wob=1.0, seed=seed + 10)
    sun = _P.ellipse_poly(800, 510, 30, 30, n=24)
    _P.solid(prop, [sun])
    _P.stroke(prop.d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 11)
    _P.stroke(prop.d, [(700, 600), (1100, 600)], value=(90, 90, 94), alpha=150, width=1.6, wob=0.8, seed=seed + 12, passes=1)
    _P.stroke(prop.d, _P.catmull([(700, 640), (820, 580), (950, 630), (1100, 590)], 8),
             value=(80, 80, 84), alpha=170, width=2.0, wob=1.0, seed=seed + 13, passes=1)
    tree = _P.blob(1010, 545, 42, 55, bumps=6, seed=seed + 14, amp=0.12)
    _P.solid(prop, [tree])
    _P.stroke(prop.d, tree + [tree[0]], value=(84, 84, 88), alpha=185, width=2.2, wob=1.0, seed=seed + 15, passes=1)
    _P.stroke(prop.d, [(1010, 590), (1010, 640)], value=(70, 70, 74), alpha=200, width=2.4, wob=0.8, seed=seed + 16, passes=1)
    # 이젤 받침 + 팔레트.
    _P._rect_solid(prop, [(660, 720), (1140, 720), (1140, 742), (660, 742)], seed + 17)
    pal = _P.ellipse_poly(1080, 712, 42, 14, n=20)
    _P.stroke(prop.d, pal + [pal[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 18, passes=1)
    for (px, py) in ((1062, 708), (1080, 714), (1098, 708)):
        dot = _P.ellipse_poly(px, py, 5, 4, n=10)
        _P.stroke(prop.d, dot + [dot[0]], value=(80, 80, 84), alpha=170, width=1.6, wob=0.5, seed=seed + px, passes=1)
    # 바닥 물감 튜브 + 걸레.
    for (tx, ty, tw) in ((1500, 856, 60), (1600, 866, 50), (1700, 856, 55)):
        _P._rect_solid(prop, [(tx, ty), (tx + tw, ty), (tx + tw, ty + 34), (tx, ty + 34)], seed + tx)
    rag = _P.blob(1450, 880, 40, 18, bumps=5, seed=seed + 20, amp=0.12)
    _P.stroke(prop.d, rag + [rag[0]], value=(90, 90, 94), alpha=150, width=1.8, wob=0.8, seed=seed + 21, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed)
    # 붓: 뻗은 손(표준 850, 610)에서 캔버스 쪽으로.
    _P.stroke(handprop.d, [(850, 610), (905, 585)], value=(50, 50, 54), alpha=215, width=2.4, wob=0.6, seed=seed + 22)
    _P.stroke(handprop.d, [(905, 585), (918, 580)], value=(80, 80, 84), alpha=190, width=2.6, wob=0.5, seed=seed + 23, passes=1)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 200, 0)


def _build_write(bubble_c, rx, ry, trails, seed):
    # 64번: 책상 앞에 앉아 노트에 글을 쓴다. 책상 위 노트·잉크병·책 더미,
    # 왼쪽 스탠드, 오른쪽 낮은 책장. 말풍선은 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 스탠드(왼쪽).
    _P._rect_solid(prop, [(170, 650), (210, 650), (210, 680), (170, 680)], seed + 10)
    _P.stroke(prop.d, [(190, 560), (190, 650)], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 11)
    shade = [(150, 520), (230, 520), (240, 560), (140, 560)]
    _P.solid(prop, [shade])
    _P.stroke(prop.d, shade + [shade[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 12)
    for (x0, y0, x1, y1) in ((160, 560, 120, 680), (220, 560, 260, 680)):
        _P.stroke(prop.d, [(x0, y0), (x1, y1)], value=(130, 130, 134), alpha=60, width=1.4, wob=0.8, seed=seed + x0, passes=1, step=6)
    # 책상.
    _P._rect_solid(prop, [(150, 680), (800, 680), (800, 720), (150, 720)], seed + 13)
    for px in (200, 750):
        _P.stroke(prop.d, [(px, 720), (px, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.2, seed=seed + px)
    _P.stroke(prop.d, [(150, 780), (800, 780)], value=(100, 100, 104), alpha=130, width=1.5, wob=0.6, seed=seed + 14, passes=1)
    # 책 더미(책상 왼쪽).
    _P._rect_solid(prop, [(200, 620), (350, 620), (350, 650), (200, 650)], seed + 15)
    _P._rect_solid(prop, [(220, 590), (330, 590), (330, 620), (220, 620)], seed + 16)
    # 노트(책상 위, 손 아래) + 줄 + 잉크병.
    note = [(480, 610), (760, 610), (760, 690), (480, 690)]
    _P.solid(prop, [note])
    _P.stroke(prop.d, note + [note[0]], value=(44, 44, 48), alpha=215, width=2.4, wob=0.8, seed=seed + 17)
    for ny in (632, 652, 672):
        _P.stroke(prop.d, [(500, ny), (740, ny)], value=(100, 100, 105), alpha=150, width=1.4, wob=0.4, seed=seed + ny, passes=1, step=4)
    _P._rect_solid(prop, [(700, 640), (740, 640), (740, 680), (700, 680)], seed + 18)
    # 낮은 책장 2단(오른쪽, 말풍선 아래) + 책(직사각형).
    for (sy0, sy1) in ((640, 680), (760, 800)):
        _P._rect_solid(prop, [(1300, sy0), (1800, sy0), (1800, sy1), (1300, sy1)], seed + sy0)
    for bx in (1350, 1420, 1490, 1560, 1650, 1730):
        _P._rect_solid(prop, [(bx, 570), (bx + 34, 570), (bx + 34, 640), (bx, 640)], seed + bx)
    for bx in (1380, 1470, 1580, 1690):
        _P._rect_solid(prop, [(bx, 690), (bx + 38, 690), (bx + 38, 760), (bx, 760)], seed + bx)
    # 의자: 엉덩이(절대 ~1016) 아래.
    _P._rect_solid(prop, [(900, 700), (1250, 700), (1250, 740), (900, 740)], seed + 19)
    for px in (950, 1200):
        _P.stroke(prop.d, [(px, 740), (px, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.2, seed=seed + px)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -11.0, seed)
    # 펜: 뻗은 손(표준 850, 610)에서 노트 쪽으로.
    _P.stroke(handprop.d, [(850, 610), (815, 645)], value=(50, 50, 54), alpha=215, width=2.4, wob=0.6, seed=seed + 20)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -200, 0)


def _build_photo(bubble_c, rx, ry, trails, seed):
    # 65번: 들판에서 카메라를 들고 나무를 찍는다. 카메라는 손에 든
    # handprop, 어깨에서 카메라로 이어지는 스트랩을 front에 그린다.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = prop.d
    # 피사체: 왼쪽 큰 나무.
    _P.stroke(d, [(240, 680), (260, 900)], value=(70, 70, 74), alpha=210, width=5.0, wob=1.0, seed=seed + 1)
    _P.stroke(d, [(250, 740), (200, 680)], value=(70, 70, 74), alpha=200, width=3.0, wob=0.8, seed=seed + 2)
    canopy = _P.blob(250, 580, 100, 120, bumps=6, seed=seed + 3, amp=0.12)
    _P.solid(prop, [canopy])
    _P.stroke(d, canopy + [canopy[0]], value=(84, 84, 88), alpha=185, width=2.4, wob=1.2, seed=seed + 4, passes=2, step=5)
    # 먼 언덕선.
    _P.stroke(d, _P.catmull([(600, 700), (1000, 660), (1400, 695), (1800, 670)], 8),
             value=(130, 130, 134), alpha=90, width=1.6, wob=1.2, seed=seed + 5, passes=1)
    # 오른쪽 들꽃.
    for (fx, fy) in ((1500, 840), (1600, 860), (1700, 835)):
        _P.stroke(d, [(fx, 900), (fx, fy)], value=(90, 90, 94), alpha=150, width=1.8, wob=0.6, seed=seed + fx, passes=1)
        petal = _P.ellipse_poly(fx, fy - 8, 10, 12, n=14)
        _P.stroke(d, petal + [petal[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.6, seed=seed + fx + 1, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed,
                      handprop_kind="camera", hand=_P.HAND_POS["forward"])
    # 카메라 스트랩: 어깨에서 카메라로.
    _P.stroke(front.d, [(1050, 480), (880, 600)], value=(70, 70, 74), alpha=170, width=2.0, wob=0.8, seed=seed + 6, passes=1)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_dance(bubble_c, rx, ry, trails, seed):
    # 66번: 방에서 춤춘다. walk 다리 + 위로 든 팔 + front에 그린 치마,
    # 왼쪽 벽 거울(옅은 반사), 오른쪽에 떠다니는 음표. 말풍선은 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 벽 거울(왼쪽) + 옅은 반사.
    _P._rect_solid(prop, [(120, 250), (480, 250), (480, 620), (120, 620)], seed + 10)
    glass = [(150, 280), (450, 280), (450, 590), (150, 590)]
    _P.solid(prop, [glass])
    _P.stroke(prop.d, glass + [glass[0]], value=(70, 70, 74), alpha=190, width=2.2, wob=1.0, seed=seed + 11)
    g = prop.d
    gh = _P.ellipse_poly(300, 380, 30, 34, n=22)
    _P.stroke(g, gh + [gh[0]], value=(90, 90, 94), alpha=100, width=2.0, wob=1.0, seed=seed + 12, passes=1)
    _P.stroke(g, [(280, 440), (320, 440), (330, 540), (275, 540)] + [(280, 440)],
             value=(90, 90, 94), alpha=100, width=2.0, wob=1.0, seed=seed + 13, passes=1)
    _P.stroke(g, [(320, 460), (360, 400)], value=(90, 90, 94), alpha=100, width=2.0, wob=0.8, seed=seed + 14, passes=1)
    # 양탄자.
    rug = _P.ellipse_poly(1000, 960, 450, 20, n=28)
    _P.stroke(d, rug + [rug[0]], value=(120, 120, 124), alpha=80, width=1.6, wob=1.0, seed=seed + 15, passes=1)
    # 떠다니는 음표(오른쪽, 말풍선 밖).
    for (nx, ny) in ((1300, 550), (1500, 620), (1700, 450)):
        note = _P.ellipse_poly(nx, ny, 12, 9, n=14)
        _P.solid(prop, [note])
        _P.stroke(prop.d, note + [note[0]], value=(50, 50, 54), alpha=200, width=2.0, wob=0.5, seed=seed + nx + ny, passes=1)
        _P.stroke(prop.d, [(nx + 11, ny), (nx + 11, ny - 40)], value=(50, 50, 54), alpha=200, width=2.0, wob=0.5, seed=seed + nx + ny + 1, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "walk", "up", (1000, 336), -11.0, seed)
    # 치마: 허리에서 퍼지되 무릎 위에서 끝나고, 밑단은 물결로(front, 표준 좌표).
    hem = _P.catmull([(990, 800), (1080, 815), (1180, 800), (1290, 800)], 8)
    skirt = [(1080, 690), (990, 800)] + hem + [(1290, 800), (1180, 690)]
    _P.solid(front, [skirt])
    _P.hatch(front.d, [skirt], angle=-40, spacing=12, value=(132, 132, 136), alpha=55,
             seed=seed + 16, dash=(16, 34, 8), width=1.5)
    _P.stroke(front.d, skirt + [skirt[0]], value=(44, 44, 48), alpha=215, width=2.6, wob=1.2, seed=seed + 17)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 0, 0)


def _build_sing(bubble_c, rx, ry, trails, seed):
    # 67번: 마이크를 손에 들고 노래한다. 마이크는 뻗은 손에서 입 쪽으로
    # 올라가는 손잡이형(손에서 그린 mic handprop은 가슴 높이에 떠서
    # 입과 멀었다). 오른쪽 위 스포트라이트 + 빛 콘, 오른쪽 음표.
    # 말풍선은 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 스포트라이트(오른쪽 위) + 빛 콘.
    _P._rect_solid(prop, [(1620, 90), (1690, 90), (1690, 130), (1620, 130)], seed + 10)
    for (x0, y0, x1, y1) in ((1655, 130, 900, 700), (1655, 130, 1150, 700), (1655, 130, 1400, 700)):
        _P.stroke(prop.d, [(x0, y0), (x1, y1)], value=(130, 130, 134), alpha=55, width=1.4, wob=0.8, seed=seed + x0 + y1, passes=1, step=6)
    # 양탄자.
    rug = _P.ellipse_poly(1000, 960, 400, 18, n=28)
    _P.stroke(d, rug + [rug[0]], value=(120, 120, 124), alpha=80, width=1.6, wob=1.0, seed=seed + 13, passes=1)
    # 음표(오른쪽).
    for (nx, ny) in ((1400, 450), (1550, 550)):
        note = _P.ellipse_poly(nx, ny, 12, 9, n=14)
        _P.solid(prop, [note])
        _P.stroke(prop.d, note + [note[0]], value=(50, 50, 54), alpha=200, width=2.0, wob=0.5, seed=seed + nx + ny, passes=1)
        _P.stroke(prop.d, [(nx + 11, ny), (nx + 11, ny - 40)], value=(50, 50, 54), alpha=200, width=2.0, wob=0.5, seed=seed + nx + ny + 1, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed)
    # 손잡이 마이크: 뻗은 손(표준 850, 610)에서 입 쪽(920, 470)으로.
    mic_head = _P.ellipse_poly(920, 470, 26, 30, n=22)
    _P.solid(handprop, [mic_head])
    _P.stroke(handprop.d, mic_head + [mic_head[0]], value=(50, 50, 54), alpha=215, width=2.4, wob=0.8, seed=seed + 14)
    _P.stroke(handprop.d, [(920, 495), (858, 602)], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 15)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 150, 0)


def _build_craft(bubble_c, rx, ry, trails, seed):
    # 68번: 작업대에서 도자기를 빚는다. 물레 탁자 + 물레 원판(손 아래 항아리),
    # 오른쪽 2단 선반 위 항아리들, 왼쪽 물그릇. 앞치마 착용. 말풍선 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 물레 탁자: 상판 + 양쪽 다리(발 사이가 비어 발과 안 겹친다).
    _P._rect_solid(prop, [(400, 660), (900, 660), (900, 690), (400, 690)], seed + 10)
    for px in (430, 870):
        _P.stroke(prop.d, [(px, 690), (px, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.2, seed=seed + px)
    # 물레 원판(손 절대 x ~650 아래, 항아리 바닥에 닿게).
    disc = _P.ellipse_poly(650, 650, 140, 22, n=26)
    _P.solid(prop, [disc])
    _P.stroke(prop.d, disc + [disc[0]], value=(46, 46, 50), alpha=215, width=2.4, wob=0.8, seed=seed + 11)
    clay = _P.blob(480, 650, 26, 14, bumps=4, seed=seed + 12, amp=0.1)
    _P.solid(prop, [clay])
    _P.stroke(prop.d, clay + [clay[0]], value=(70, 70, 74), alpha=180, width=2.0, wob=0.8, seed=seed + 13, passes=1)
    # 오른쪽 2단 선반 + 항아리들(말풍선 아래).
    for (sy0, sy1) in ((540, 580), (720, 760)):
        _P._rect_solid(prop, [(1300, sy0), (1800, sy0), (1800, sy1), (1300, sy1)], seed + sy0)
    for (px, py, pw, ph) in ((1350, 490, 50, 50), (1500, 480, 60, 60), (1650, 490, 50, 50),
                             (1380, 670, 55, 50), (1550, 665, 60, 55), (1700, 670, 50, 50)):
        _P._rect_solid(prop, [(px, py), (px + pw, py), (px + pw, py + ph), (px, py + ph)], seed + px + py)
    # 물그릇(왼쪽 바닥).
    bowl = _P.ellipse_poly(300, 860, 50, 14, n=20)
    _P.stroke(prop.d, bowl + [bowl[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 14, passes=1)
    _P._rect_solid(prop, [(260, 830), (340, 830), (340, 862), (260, 862)], seed + 15)
    # 스툴: 엉덩이(절대 ~1016) 아래.
    _P._rect_solid(prop, [(900, 700), (1250, 700), (1250, 740), (900, 740)], seed + 16)
    for px in (950, 1200):
        _P.stroke(prop.d, [(px, 740), (px, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.2, seed=seed + px)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "forward", (1000, 336), -11.0, seed,
                      handprop_kind="pot", hand=_P.HAND_POS["forward"], apron=True)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -200, 0)


def _build_code(bubble_c, rx, ry, trails, seed):
    # 69번: 밤에 모니터 앞에 앉아 코딩한다. 왼쪽 모니터(코드 줄) + 키보드,
    # 오른쪽 밤 창문(달·별), 헤드폰(front), 책상 위 머그컵. 말풍선 왼쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    d = bg.d
    _P._room_bg(bg, seed)
    # 밤 창문(오른쪽).
    frame = [(1500, 180), (1820, 180), (1820, 480), (1500, 480)]
    _P.stroke(d, frame + [frame[0]], value=(50, 50, 54), alpha=215, width=3.0, wob=1.2, seed=seed + 2)
    _P.stroke(d, [(1660, 180), (1660, 480)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 3, passes=1)
    _P.stroke(d, [(1500, 330), (1820, 330)], value=(70, 70, 74), alpha=190, width=2.2, wob=0.8, seed=seed + 4, passes=1)
    moon = _P.ellipse_poly(1720, 260, 34, 34, n=28)
    _P.solid(bg, [moon])
    _P.stroke(d, moon + [moon[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 5)
    for (sx_, sy_, r) in ((1560, 220, 4), (1580, 420, 3), (1760, 400, 3)):
        _P.stroke(d, [(sx_ - r * 2, sy_), (sx_ + r * 2, sy_)], value=(90, 90, 94), alpha=170, width=1.6, wob=0.4, seed=seed + sx_, passes=1)
        _P.stroke(d, [(sx_, sy_ - r * 2), (sx_, sy_ + r * 2)], value=(90, 90, 94), alpha=170, width=1.6, wob=0.4, seed=seed + sy_, passes=1)
    # 모니터 + 코드 줄 + 받침.
    scr = [(650, 470), (1000, 470), (1000, 690), (650, 690)]
    _P.solid(prop, [scr])
    _P.hatch(prop.d, [scr], angle=0, spacing=8, value=(140, 140, 144), alpha=70, seed=seed + 10,
             dash=(10, 18, 6), width=1.4)
    _P.stroke(prop.d, scr + [scr[0]], value=(44, 44, 48), alpha=220, width=2.8, wob=1.0, seed=seed + 11)
    for cy in (510, 540, 570, 600, 630, 660):
        _P.stroke(prop.d, [(680, cy), (970, cy)], value=(100, 100, 104), alpha=140, width=1.5, wob=0.5, seed=seed + cy, passes=1, step=5)
    _P.stroke(prop.d, [(820, 690), (820, 730)], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 12)
    _P._rect_solid(prop, [(740, 725), (900, 725), (900, 742), (740, 742)], seed + 13)
    # 책상 + 키보드 + 머그컵.
    _P._rect_solid(prop, [(600, 700), (1650, 700), (1650, 740), (600, 740)], seed + 14)
    for px in (650, 1600):
        _P.stroke(prop.d, [(px, 740), (px, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.2, seed=seed + px)
    keys = [(950, 700), (1250, 700), (1250, 730), (950, 730)]
    _P.solid(prop, [keys])
    _P.stroke(prop.d, keys + [keys[0]], value=(46, 46, 50), alpha=215, width=2.2, wob=0.8, seed=seed + 15)
    for kx in (1000, 1080, 1160):
        _P.stroke(prop.d, [(kx, 705), (kx, 725)], value=(100, 100, 104), alpha=140, width=1.4, wob=0.5, seed=seed + kx, passes=1)
    mug = [(1550, 650), (1600, 650), (1594, 700), (1556, 700)]
    _P.solid(prop, [mug])
    _P.stroke(prop.d, mug + [mug[0]], value=(60, 60, 64), alpha=200, width=2.2, wob=0.8, seed=seed + 16)
    _P.stroke(prop.d, _P.catmull([(1575, 636), (1568, 616), (1575, 598)], 6),
             value=(120, 120, 124), alpha=130, width=1.6, wob=0.8, seed=seed + 17, passes=1)
    # 케이블: 모니터 아래에서 바닥으로.
    _P.stroke(prop.d, _P.catmull([(820, 742), (780, 800), (830, 850), (790, 900)], 8),
             value=(90, 90, 94), alpha=140, width=1.8, wob=0.8, seed=seed + 18, passes=1)
    # 의자: 엉덩이(절대 ~1466) 아래.
    _P._rect_solid(prop, [(1300, 700), (1650, 700), (1650, 740), (1300, 740)], seed + 19)
    for px in (1350, 1600):
        _P.stroke(prop.d, [(px, 740), (px, 900)], value=(48, 48, 52), alpha=200, width=2.4, wob=1.2, seed=seed + px)
    _P._custom_person(legs, torso, head, arm, handprop, "sit", "down", (1000, 336), -11.0, seed)
    # 헤드폰(front, 표준 좌표 — 머리 위에 얹힌다). 밴드는 5점 곡선으로.
    _P.stroke(front.d, _P.catmull([(950, 315), (970, 275), (1000, 258), (1030, 275), (1050, 315)], 10),
             value=(50, 50, 54), alpha=210, width=2.6, wob=0.8, seed=seed + 20)
    for (cx, cy) in ((950, 335), (1050, 335)):
        cup = _P.ellipse_poly(cx, cy, 14, 22, n=16)
        _P.solid(front, [cup])
        _P.stroke(front.d, cup + [cup[0]], value=(50, 50, 54), alpha=210, width=2.2, wob=0.6, seed=seed + cx, passes=1)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, 250, 0)


def _build_garden_work(bubble_c, rx, ry, trails, seed):
    # 70번: 삽을 들고 땅을 판다. 들판 배경, 왼쪽 울타리, 발밑 흙더미 +
    # 판 구덩이, 오른쪽 새싹 + 물뿌리개, 밀짚모자(front). 말풍선 오른쪽 상단.
    L, new, bg, prop, legs, torso, head, arm, handprop, front = _P._custom_base(seed)
    _P.draw_bg(bg, "field", seed, (0, 0))
    d = prop.d
    # 해(왼쪽 상단).
    sun = _P.ellipse_poly(250, 200, 40, 40, n=28)
    _P.solid(bg, [sun])
    _P.stroke(bg.d, sun + [sun[0]], value=(80, 80, 84), alpha=190, width=2.2, wob=0.8, seed=seed + 1)
    # 울타리(왼쪽).
    for px in (150, 350):
        _P.stroke(d, [(px, 720), (px, 900)], value=(50, 50, 54), alpha=205, width=2.6, wob=1.0, seed=seed + px)
    for yy in (760, 830):
        _P.stroke(d, [(140, yy), (380, yy)], value=(50, 50, 54), alpha=205, width=2.4, wob=0.8, seed=seed + yy)
    # 흙더미 + 판 구덩이(발밑, 삽날 아래).
    mound = _P.blob(600, 860, 140, 45, bumps=5, seed=seed + 2, amp=0.12)
    _P.solid(prop, [mound])
    _P.stroke(d, mound + [mound[0]], value=(70, 70, 74), alpha=185, width=2.2, wob=1.0, seed=seed + 3)
    hole = _P.ellipse_poly(620, 870, 60, 14, n=20)
    _P.stroke(d, hole + [hole[0]], value=(60, 60, 64), alpha=190, width=2.0, wob=0.8, seed=seed + 4, passes=1)
    # 새싹 3개(오른쪽). 물뿌리개와 줄기가 안 겹치게 간격을 둔다.
    for (sx, sy) in ((1300, 850), (1420, 850), (1650, 850)):
        _P.stroke(d, [(sx, 900), (sx, sy - 50)], value=(80, 80, 84), alpha=170, width=2.0, wob=0.6, seed=seed + sx, passes=1)
        leaf = _P.ellipse_poly(sx - 12, sy - 55, 14, 8, n=12, rot=-0.5)
        _P.stroke(d, leaf + [leaf[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.6, seed=seed + sx + 1, passes=1)
        leaf2 = _P.ellipse_poly(sx + 12, sy - 62, 14, 8, n=12, rot=0.5)
        _P.stroke(d, leaf2 + [leaf2[0]], value=(80, 80, 84), alpha=170, width=1.8, wob=0.6, seed=seed + sx + 2, passes=1)
    # 물뿌리개(오른쪽 바닥, 새싹 줄기 사이).
    _P._rect_solid(prop, [(1560, 830), (1640, 830), (1640, 880), (1560, 880)], seed + 5)
    _P.stroke(d, [(1560, 850), (1510, 830)], value=(50, 50, 54), alpha=200, width=2.2, wob=0.6, seed=seed + 6, passes=1)
    _P._custom_person(legs, torso, head, arm, handprop, "stand", "forward", (1000, 336), -11.0, seed)
    # 삽: 뻗은 손(표준 850, 610)에서 흙더미 쪽으로 내린 자루 + 날.
    _P.stroke(handprop.d, [(850, 610), (700, 830)], value=(50, 50, 54), alpha=215, width=2.6, wob=0.8, seed=seed + 7)
    blade = [(670, 820), (730, 830), (700, 885)]
    _P.solid(handprop, [blade])
    _P.stroke(handprop.d, blade + [blade[0]], value=(46, 46, 50), alpha=215, width=2.4, wob=0.8, seed=seed + 8)
    # 밀짚모자(front, 표준 좌표 — 머리 위에 얹힌다).
    brim = _P.ellipse_poly(1000, 316, 78, 16, n=24)
    _P.solid(front, [brim])
    _P.stroke(front.d, brim + [brim[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 9)
    dome = _P.blob(1000, 296, 52, 24, bumps=5, seed=seed + 10, amp=0.08)
    _P.solid(front, [dome])
    _P.stroke(front.d, dome + [dome[0]], value=(50, 50, 54), alpha=210, width=2.4, wob=0.8, seed=seed + 11)
    return _P._custom_finish(L, new, bubble_c, rx, ry, trails, -150, 0)


CUSTOM_BUILDERS = {
    "piano": _build_piano,
    "violin": _build_violin,
    "paint": _build_paint,
    "write": _build_write,
    "photo": _build_photo,
    "dance": _build_dance,
    "sing": _build_sing,
    "craft": _build_craft,
    "code": _build_code,
    "garden_work": _build_garden_work,
}
