#!/usr/bin/env python3
"""씬: 강에 등불을 띄우는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "강에 등불을 띄우는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_lantern.mp4"
POSTER_PNG = "lantern_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 270.0)
BUBBLE_RX, BUBBLE_RY = 430.0, 200.0
TRAILS = [((596.4, 490.0), 26.0), ((693.4, 465.0), 16.0), ((790.4000000000001, 440.0), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('등불이 물 위를 떠간다', '소원이 저 멀리 간다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="water", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=648, handprop="lantern",
        custom='d_lantern')
