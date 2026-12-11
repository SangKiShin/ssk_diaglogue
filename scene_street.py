#!/usr/bin/env python3
"""씬: 횡단보도 앞에 서 있는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "횡단보도 앞에 서 있는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_street.mp4"
POSTER_PNG = "street_poster.png"
POSTER_T = 12.2

BUBBLE_C = (520.0, 240.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 185.0
TRAILS = [((1162.4, 426.56), 26.0), ((1089.4, 405.36), 16.0), ((1016.4, 384.15999999999997), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('신호가 바뀌기를 기다린다', '거리에는 사람들이 흐른다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="city", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=291, handprop="none",
        custom='d_street')
