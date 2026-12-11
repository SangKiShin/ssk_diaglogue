#!/usr/bin/env python3
"""씬: 벚꽃 나무 아래 앉은 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "벚꽃 나무 아래 앉은 사람"
DUR = 13.8
OUT_MP4 = "charcoal_cherry.mp4"
POSTER_PNG = "cherry_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 210.0)
BUBBLE_RX, BUBBLE_RY = 380.0, 170.0
TRAILS = [((744.0, 431.76), 26.0), ((714.0, 406.56), 16.0), ((684.0, 381.36), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('벚꽃잎이 흩날린다', '봄은 짧고 아름답다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="tree", bg="field", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=340, handprop="none",
        custom='d_cherry')
