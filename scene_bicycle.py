#!/usr/bin/env python3
"""씬: 자전거를 타는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "자전거를 타는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_bicycle.mp4"
POSTER_PNG = "bicycle_poster.png"
POSTER_T = 12.2

BUBBLE_C = (500.0, 235.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 185.0
TRAILS = [((896.0, 402.2), 26.0), ((851.0, 383.2), 16.0), ((806.0, 364.2), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('바람이 얼굴을 스친다', '페달을 밟을수록 멀어진다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["walk"]


def build_scene():
    return pose_lib.build_scene(
        family="walk", prop="bicycle", bg="field", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=298, handprop="none",
        custom='d_bicycle')
