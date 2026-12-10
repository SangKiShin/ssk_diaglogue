#!/usr/bin/env python3
"""씬: 웅덩이에 비친 하늘을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "웅덩이에 비친 하늘을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_puddle.mp4"
POSTER_PNG = "puddle_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 280.0)
BUBBLE_RX, BUBBLE_RY = 440.0, 210.0
TRAILS = [((922.0, 329.28), 26.0), ((982.0, 323.68), 16.0), ((1042.0, 318.08), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('웅덩이에 하늘이 담겼다', '작은 하늘이 반짝인다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="water", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=242, handprop="none",
        custom='puddle')
