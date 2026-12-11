#!/usr/bin/env python3
"""씬: 처마 밑에 앉아 부채를 부치는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "처마 밑에 앉아 부채를 부치는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_summer_shade.mp4"
POSTER_PNG = "summer_shade_poster.png"
POSTER_T = 12.2

BUBBLE_C = (500.0, 230.0)
BUBBLE_RX, BUBBLE_RY = 380.0, 180.0
TRAILS = [((1160.0, 469.36), 26.0), ((1085.0, 442.15999999999997), 16.0), ((1010.0, 414.96), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('부채 바람이 시원하다', '여름 오후는 느리다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="chair", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=347, handprop="none",
        custom='d_summer_shade')
