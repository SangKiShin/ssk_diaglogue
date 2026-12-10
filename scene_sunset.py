#!/usr/bin/env python3
"""씬: 들판에 서서 노을을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "들판에 서서 노을을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_sunset.mp4"
POSTER_PNG = "sunset_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 300.0)
BUBBLE_RX, BUBBLE_RY = 440.0, 220.0
TRAILS = [((922.0, 331.68), 26.0), ((982.0, 328.08), 16.0), ((1042.0, 324.48), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('노을이 들판을 물들인다', '하루가 저물어 간다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="field", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=193, handprop="none",
        custom='sunset')
