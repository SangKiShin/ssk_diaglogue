#!/usr/bin/env python3
"""씬: 튜닝 포크를 귀에 댄 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "튜닝 포크를 귀에 댄 사람"
DUR = 13.8
OUT_MP4 = "charcoal_tuning.mp4"
POSTER_PNG = "tuning_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 240.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((849.6, 398.4), 26.0), ((807.6, 380.4), 16.0), ((765.6, 362.4), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('포크 소리에 귀를 기울인다', '음이 제자리를 찾는다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="chair", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=746, handprop="none",
        custom='d_tuning')
