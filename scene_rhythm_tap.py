#!/usr/bin/env python3
"""씬: 책상을 손가락으로 두드리는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "책상을 손가락으로 두드리는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_rhythm_tap.mp4"
POSTER_PNG = "rhythm_tap_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 250.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((834.0, 426.0), 26.0), ((904.0, 406.0), 16.0), ((974.0, 386.0), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('손가락이 박자를 센다', '리듬이 몸에 밴다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="desk", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=732, handprop="none",
        custom='d_rhythm_tap')
