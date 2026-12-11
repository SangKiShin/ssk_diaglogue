#!/usr/bin/env python3
"""씬: 바닥에 앉아 눈을 감고 명상하는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "바닥에 앉아 눈을 감고 명상하는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_meditation.mp4"
POSTER_PNG = "meditation_poster.png"
POSTER_T = 12.2

BUBBLE_C = (960.0, 210.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 180.0
TRAILS = [((960.0, 394.8), 26.0), ((960.0, 373.8), 16.0), ((960.0, 352.8), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('숨을 들이쉬고 내쉰다', '마음이 조금 가벼워진다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["lotus"]


def build_scene():
    return pose_lib.build_scene(
        family="lotus", prop="none", bg="field", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=53, handprop="none",
        custom='d_meditation')
