#!/usr/bin/env python3
"""씬: 들판에 누워 별을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "들판에 누워 별을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_starry.mp4"
POSTER_PNG = "starry_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1400.0, 260.0)
BUBBLE_RX, BUBBLE_RY = 430.0, 200.0
TRAILS = [((713.6, 761.6), 26.0), ((791.6, 704.6), 16.0), ((869.6, 647.6), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('별이 하늘에 가득하다', '우주는 생각보다 가깝다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["lie"]


def build_scene():
    return pose_lib.build_scene(
        family="lie", prop="none", bg="night", arm="lie",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=263, handprop="none",
        custom='d_starry')
