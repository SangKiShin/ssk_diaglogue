#!/usr/bin/env python3
"""씬: 휴대폰으로 통화하는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "휴대폰으로 통화하는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_phone.mp4"
POSTER_PNG = "phone_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 270.0)
BUBBLE_RX, BUBBLE_RY = 420.0, 190.0
TRAILS = [((772.4, 430.16), 26.0), ((849.4, 411.96), 16.0), ((926.4, 393.76), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('전화 너머 목소리가 들려', '오랜만이라는 말이 반갑다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=550, handprop="phone",
        custom='d_phone')
