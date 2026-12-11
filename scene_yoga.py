#!/usr/bin/env python3
"""씬: 매트 위 요가 자세를 취한 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "매트 위 요가 자세를 취한 사람"
DUR = 13.8
OUT_MP4 = "charcoal_yoga.mp4"
POSTER_PNG = "yoga_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 270.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((1010.0, 446.0), 26.0), ((1060.0, 426.0), 16.0), ((1110.0, 406.0), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('몸이 천천히 늘어난다', '숨과 함께 고요해진다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit_knee"]


def build_scene():
    return pose_lib.build_scene(
        family="sit_knee", prop="none", bg="field", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=487, handprop="none",
        custom='d_yoga')
