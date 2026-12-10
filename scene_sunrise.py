#!/usr/bin/env python3
"""씬: 동틀 때 산 위에서 해를 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "동틀 때 산 위에서 해를 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_sunrise.mp4"
POSTER_PNG = "sunrise_poster.png"
POSTER_T = 12.2

BUBBLE_C = (500.0, 280.0)
BUBBLE_RX, BUBBLE_RY = 430.0, 200.0
TRAILS = [((1072.0, 329.28), 26.0), ((1007.0, 323.68), 16.0), ((942.0, 318.08), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('해가 천천히 올라온다', '새 하루가 시작된다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="field", arm="up",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=186, handprop="none",
        custom='sunrise')
