#!/usr/bin/env python3
"""씬: 큰 시계 앞에 서 있는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "큰 시계 앞에 서 있는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_clock.mp4"
POSTER_PNG = "clock_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1050.0, 180.0)
BUBBLE_RX, BUBBLE_RY = 380.0, 130.0
TRAILS = [((654.0, 317.28), 26.0), ((699.0, 301.68), 16.0), ((744.0, 286.08), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('시계 바늘이 움직인다', '시간은 멈추지 않는다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="clock", bg="room", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=662, handprop="none",
        custom='clock')
