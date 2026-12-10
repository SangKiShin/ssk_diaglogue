#!/usr/bin/env python3
"""씬: 등대 아래 바위에 앉은 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "등대 아래 바위에 앉은 사람"
DUR = 13.8
OUT_MP4 = "charcoal_lighthouse.mp4"
POSTER_PNG = "lighthouse_poster.png"
POSTER_T = 12.2

BUBBLE_C = (900.0, 240.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((1296.0, 324.48), 26.0), ((1251.0, 314.88), 16.0), ((1206.0, 305.28), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('등대 빛이 바다를 비춘다', '길은 늘 저기에 있다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="lighthouse", bg="water", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=249, handprop="none",
        custom='lighthouse')
