#!/usr/bin/env python3
"""씬: 고양이와 함께 앉은 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "고양이와 함께 앉은 사람"
DUR = 13.8
OUT_MP4 = "charcoal_cat.mp4"
POSTER_PNG = "cat_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 280.0)
BUBBLE_RX, BUBBLE_RY = 430.0, 200.0
TRAILS = [((1052.0, 394.4), 26.0), ((987.0, 381.4), 16.0), ((922.0, 368.4), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('고양이가 곁에서 운다', '따뜻한 털이 닿는다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit_knee"]


def build_scene():
    return pose_lib.build_scene(
        family="sit_knee", prop="cat", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=613, handprop="none",
        custom='cat')
