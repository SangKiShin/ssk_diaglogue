#!/usr/bin/env python3
"""씬: 앞치마를 두르고 냄비를 젓는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "앞치마를 두르고 냄비를 젓는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_cooking.mp4"
POSTER_PNG = "cooking_poster.png"
POSTER_T = 12.2

BUBBLE_C = (540.0, 320.0)
BUBBLE_RX, BUBBLE_RY = 460.0, 250.0
TRAILS = [((1164.8, 334.08), 26.0), ((1093.8, 332.48), 16.0), ((1022.8, 330.88), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('냄비에서 김이 오른다', '오늘 저녁은 내가 만든다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="table", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=74, handprop="pot",
        custom='cooking')
