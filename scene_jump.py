#!/usr/bin/env python3
"""씬: 들판에서 점프하는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "들판에서 점프하는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_jump.mp4"
POSTER_PNG = "jump_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 240.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 180.0
TRAILS = [((893.6, 354.4), 26.0), ((846.6, 341.4), 16.0), ((799.6, 328.4), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('두 발이 땅을 떠난다', '하늘에 닿을 것 같다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["walk"]


def build_scene():
    return pose_lib.build_scene(
        family="walk", prop="none", bg="field", arm="up",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=543, handprop="none",
        custom='d_jump')
