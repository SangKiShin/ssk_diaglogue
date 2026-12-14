#!/usr/bin/env python3
"""씬: 콧노래 부르며 걷는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "콧노래 부르며 걷는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_humming.mp4"
POSTER_PNG = "humming_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 250.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((937.6, 417.2), 26.0), ((885.6, 398.2), 16.0), ((833.6, 379.2), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('콧노래가 절로 나온다', '발걸음이 가벼워진다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["walk"]


def build_scene():
    return pose_lib.build_scene(
        family="walk", prop="none", bg="field", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=725, handprop="none",
        custom='d_humming')
