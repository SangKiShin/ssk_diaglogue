#!/usr/bin/env python3
"""씬: 밤에 모니터 앞에 앉은 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "밤에 모니터 앞에 앉은 사람"
DUR = 13.8
OUT_MP4 = "charcoal_code.mp4"
POSTER_PNG = "code_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 260.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((1157.6, 326.88), 26.0), ((1080.6, 319.28), 16.0), ((1003.6, 311.68), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('화면 속 글자가 반짝인다', '밤이 깊어간다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="desk", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=466, handprop="laptop",
        custom='code')
