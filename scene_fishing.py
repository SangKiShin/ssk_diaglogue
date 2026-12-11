#!/usr/bin/env python3
"""씬: 강가에서 낚싯대를 든 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "강가에서 낚싯대를 든 사람"
DUR = 13.8
OUT_MP4 = "charcoal_fishing.mp4"
POSTER_PNG = "fishing_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 250.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 200.0
TRAILS = [((517.2, 571.2), 26.0), ((623.2, 534.7), 16.0), ((729.2, 498.2), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('낚싯줄이 물에 잠긴다', '기다림도 낚시의 일부다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit_knee"]


def build_scene():
    return pose_lib.build_scene(
        family="sit_knee", prop="none", bg="water", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=221, handprop="fishing",
        custom='d_fishing')
