#!/usr/bin/env python3
"""씬: 마이크 앞에 서서 노래하는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "마이크 앞에 서서 노래하는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_sing.mp4"
POSTER_PNG = "sing_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 260.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((1069.6, 326.88), 26.0), ((1002.6, 319.28), 16.0), ((935.6, 311.68), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('목소리가 방을 채운다', '노래는 마음을 전한다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=452, handprop="mic",
        custom='sing')
