#!/usr/bin/env python3
"""씬: 언덕 위에 서서 바람을 맞는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "언덕 위에 서서 바람을 맞는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_hill.mp4"
POSTER_PNG = "hill_poster.png"
POSTER_T = 12.2

BUBBLE_C = (500.0, 250.0)
BUBBLE_RX, BUBBLE_RY = 420.0, 200.0
TRAILS = [((1230.4, 399.6), 26.0), ((1147.4, 382.6), 16.0), ((1064.4, 365.6), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('바람이 머리카락을 흔든다', '저 멀리까지 보인다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="field", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=165, handprop="none",
        custom='d_hill')
