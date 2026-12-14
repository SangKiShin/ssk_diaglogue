#!/usr/bin/env python3
"""씬: 나침반을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "나침반을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_compass.mp4"
POSTER_PNG = "compass_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 250.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((849.6, 417.2), 26.0), ((807.6, 398.2), 16.0), ((765.6, 379.2), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('나침반을 들여다본다', '방향은 정해졌다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="field", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=809, handprop="none",
        custom='d_compass')
