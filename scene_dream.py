#!/usr/bin/env python3
"""씬: 침대에 누워 꿈꾸는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "침대에 누워 꿈꾸는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_dream.mp4"
POSTER_PNG = "dream_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1420.0, 270.0)
BUBBLE_RX, BUBBLE_RY = 430.0, 200.0
TRAILS = [((548.8, 648.4), 26.0), ((647.8, 605.4), 16.0), ((746.8, 562.4), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('꿈속에서 나는 날아간다', '눈을 뜨면 아침이다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["lie"]


def build_scene():
    return pose_lib.build_scene(
        family="lie", prop="bed", bg="night", arm="lie",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=620, handprop="none",
        custom='d_dream')
