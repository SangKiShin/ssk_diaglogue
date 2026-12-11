#!/usr/bin/env python3
"""씬: 해먹에 누워 하늘을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "해먹에 누워 하늘을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_hammock.mp4"
POSTER_PNG = "hammock_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1280.0, 220.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((699.2, 536.8), 26.0), ((765.2, 500.8), 16.0), ((831.2, 464.8), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('해먹이 살랑 흔들린다', '구름이 천천히 지나간다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["lie"]


def build_scene():
    return pose_lib.build_scene(
        family="lie", prop="hammock", bg="field", arm="lie",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=25, handprop="none",
        custom='d_hammock')
