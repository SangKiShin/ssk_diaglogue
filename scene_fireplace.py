#!/usr/bin/env python3
"""씬: 벽난로 앞 안락의자에 앉아 불을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "벽난로 앞 안락의자에 앉아 불을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_fireplace.mp4"
POSTER_PNG = "fireplace_poster.png"
POSTER_T = 12.2

BUBBLE_C = (760.0, 220.0)
BUBBLE_RX, BUBBLE_RY = 380.0, 190.0
TRAILS = [((1217.6, 404.8), 26.0), ((1165.6, 383.8), 16.0), ((1113.6, 362.8), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('불꽃이 조용히 타오른다', '몸이 먼저 따뜻해진다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="fireplace", bg="room", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=32, handprop="none",
        custom='d_fireplace')
