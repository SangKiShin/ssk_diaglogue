#!/usr/bin/env python3
"""씬: 공항 도착 게이트 앞에 선 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "공항 도착 게이트 앞에 선 사람"
DUR = 13.8
OUT_MP4 = "charcoal_reunion.mp4"
POSTER_PNG = "reunion_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1480.0, 250.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 170.0
TRAILS = [((1054.96, 414.56), 26.0), ((1103.26, 395.86), 16.0), ((1151.56, 377.15999999999997), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('게이트에서 사람이 쏟아져', '저기, 저 사람이다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="city", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=599, handprop="none",
        custom='d_reunion')
