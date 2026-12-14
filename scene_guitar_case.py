#!/usr/bin/env python3
"""씬: 기타 케이스를 메고 걷는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "기타 케이스를 메고 걷는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_guitar_case.mp4"
POSTER_PNG = "guitar_case_poster.png"
POSTER_T = 12.2

BUBBLE_C = (470.0, 240.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((901.2, 398.4), 26.0), ((852.2, 380.4), 16.0), ((803.2, 362.4), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('기타를 메고 길을 나선다', '어디서든 연주할 수 있다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["walk"]


def build_scene():
    return pose_lib.build_scene(
        family="walk", prop="none", bg="city", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=739, handprop="none",
        custom='d_guitar_case')
