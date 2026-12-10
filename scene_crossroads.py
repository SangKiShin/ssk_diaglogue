#!/usr/bin/env python3
"""씬: 갈림길에 서 있는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "갈림길에 서 있는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_crossroads.mp4"
POSTER_PNG = "crossroads_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 250.0)
BUBBLE_RX, BUBBLE_RY = 420.0, 200.0
TRAILS = [((849.6, 325.68), 26.0), ((807.6, 317.08), 16.0), ((765.6, 308.48), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('길이 두 갈래로 나뉜다', '어느 쪽으로 갈까')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="field", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=676, handprop="none",
        custom='crossroads')
