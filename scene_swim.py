#!/usr/bin/env python3
"""씬: 수영장 가장자리에 앉은 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "수영장 가장자리에 앉은 사람"
DUR = 13.8
OUT_MP4 = "charcoal_swim.mp4"
POSTER_PNG = "swim_poster.png"
POSTER_T = 12.2

BUBBLE_C = (520.0, 300.0)
BUBBLE_RX, BUBBLE_RY = 440.0, 220.0
TRAILS = [((1162.4, 331.68), 26.0), ((1089.4, 328.08), 16.0), ((1016.4, 324.48), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('물결이 발끝을 간질인다', '물속은 조용하다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="bench", bg="water", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=494, handprop="none",
        custom='swim')
