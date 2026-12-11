#!/usr/bin/env python3
"""씬: 별똥별을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "별똥별을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_shooting_star.mp4"
POSTER_PNG = "shooting_star_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1400.0, 280.0)
BUBBLE_RX, BUBBLE_RY = 430.0, 200.0
TRAILS = [((564.0, 702.4), 26.0), ((659.0, 654.4), 16.0), ((754.0, 606.4), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('별똥별이 떨어진다', '소원을 빌어 본다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["lie"]


def build_scene():
    return pose_lib.build_scene(
        family="lie", prop="none", bg="night", arm="lie",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=655, handprop="none",
        custom='d_shooting_star')
