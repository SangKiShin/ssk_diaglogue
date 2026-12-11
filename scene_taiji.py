#!/usr/bin/env python3
"""씬: 공원에서 태극권을 하는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "공원에서 태극권을 하는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_taiji.mp4"
POSTER_PNG = "taiji_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 270.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((1054.0, 410.8), 26.0), ((1099.0, 394.8), 16.0), ((1144.0, 378.8), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('팔이 천천히 원을 그린다', '움직임 속에 고요가 있다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="field", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=522, handprop="none",
        custom='d_taiji')
