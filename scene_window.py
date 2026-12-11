#!/usr/bin/env python3
"""씬: 창가에 앉아 비 내리는 창밖을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "창가에 앉아 비 내리는 창밖을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_window.mp4"
POSTER_PNG = "window_poster.png"
POSTER_T = 12.2

BUBBLE_C = (470.0, 240.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((1182.8, 407.2), 26.0), ((1101.8, 388.2), 16.0), ((1020.8, 369.2), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('빗방울이 창을 흐른다', '오늘은 서두르지 않는다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="chair", bg="window", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=11, handprop="none",
        custom='d_window')
