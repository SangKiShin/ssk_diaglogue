#!/usr/bin/env python3
"""씬: 카메라를 들고 찍는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "카메라를 들고 찍는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_photo.mp4"
POSTER_PNG = "photo_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 250.0)
BUBBLE_RX, BUBBLE_RY = 380.0, 180.0
TRAILS = [((1157.6, 408.4), 26.0), ((1080.6, 390.4), 16.0), ((1003.6, 372.4), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('셔터 소리가 찰칵 난다', '이 순간을 담아 둔다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="field", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=438, handprop="camera",
        custom='d_photo')
