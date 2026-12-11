#!/usr/bin/env python3
"""씬: 코트를 입고 눈 오는 벤치에 앉은 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "코트를 입고 눈 오는 벤치에 앉은 사람"
DUR = 13.8
OUT_MP4 = "charcoal_winter_coat.mp4"
POSTER_PNG = "winter_coat_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1420.0, 230.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 180.0
TRAILS = [((628.0, 451.76), 26.0), ((718.0, 426.56), 16.0), ((808.0, 401.36), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('눈이 코트 위에 쌓인다', '추워도 마음은 따뜻하다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="bench", bg="field", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=361, handprop="none",
        custom='d_winter_coat')
