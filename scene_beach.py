#!/usr/bin/env python3
"""씬: 모래에 앉아 파도를 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "모래에 앉아 파도를 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_beach.mp4"
POSTER_PNG = "beach_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 300.0)
BUBBLE_RX, BUBBLE_RY = 440.0, 220.0
TRAILS = [((834.0, 331.68), 26.0), ((904.0, 328.08), 16.0), ((974.0, 324.48), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('파도가 모래를 쓸어간다', '바다는 늘 그 자리다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="rock", bg="water", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=200, handprop="none",
        custom='beach')
