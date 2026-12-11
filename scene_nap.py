#!/usr/bin/env python3
"""씬: 소파에 누워 낮잠을 자는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "소파에 누워 낮잠을 자는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_nap.mp4"
POSTER_PNG = "nap_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1400.0, 280.0)
BUBBLE_RX, BUBBLE_RY = 430.0, 200.0
TRAILS = [((713.6, 671.6), 26.0), ((791.6, 627.1), 16.0), ((869.6, 582.6), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('눈꺼풀이 무거워진다', '잠깐만 눈을 붙인다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["lie"]


def build_scene():
    return pose_lib.build_scene(
        family="lie", prop="sofa", bg="room", arm="lie",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=529, handprop="none",
        custom='d_nap')
