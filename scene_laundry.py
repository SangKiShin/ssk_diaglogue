#!/usr/bin/env python3
"""씬: 빨랫줄에 옷을 거는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "빨랫줄에 옷을 거는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_laundry.mp4"
POSTER_PNG = "laundry_poster.png"
POSTER_T = 12.2

BUBBLE_C = (450.0, 200.0)
BUBBLE_RX, BUBBLE_RY = 380.0, 150.0
TRAILS = [((1066.0, 437.6), 26.0), ((996.0, 410.6), 16.0), ((926.0, 383.6), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('빨래가 바람에 펄럭인다', '햇살 냄새가 난다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="laundry", bg="field", arm="up",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=102, handprop="none",
        custom='d_laundry')
