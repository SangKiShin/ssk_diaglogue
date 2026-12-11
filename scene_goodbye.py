#!/usr/bin/env python3
"""씬: 역에서 손을 흔드는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "역에서 손을 흔드는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_goodbye.mp4"
POSTER_PNG = "goodbye_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 235.0)
BUBBLE_RX, BUBBLE_RY = 420.0, 160.0
TRAILS = [((719.6, 425.96), 26.0), ((802.6, 404.26), 16.0), ((885.6, 382.56), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('손을 흔들며 배웅한다', '잘 가, 또 보자')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="city", arm="up",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=592, handprop="none",
        custom='d_goodbye')
