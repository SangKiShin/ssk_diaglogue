#!/usr/bin/env python3
"""씬: 열린 문 앞에 서 있는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "열린 문 앞에 서 있는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_door.mp4"
POSTER_PNG = "door_poster.png"
POSTER_T = 12.2

BUBBLE_C = (430.0, 230.0)
BUBBLE_RX, BUBBLE_RY = 380.0, 170.0
TRAILS = [((931.6, 323.28), 26.0), ((874.6, 312.68), 16.0), ((817.6, 302.08), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('문이 활짝 열렸다', '저 너머로 나가 보자')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="door", bg="room", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=669, handprop="none",
        custom='door')
