#!/usr/bin/env python3
"""씬: 피아노 앞에 앉아 건반을 누르는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "피아노 앞에 앉아 건반을 누르는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_piano.mp4"
POSTER_PNG = "piano_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1530.0, 270.0)
BUBBLE_RX, BUBBLE_RY = 360.0, 185.0
TRAILS = [((1063.6, 328.08), 26.0), ((1116.6, 321.48), 16.0), ((1169.6, 314.88), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('건반 위로 손이 흐른다', '멜로디가 방을 채운다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="piano", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=410, handprop="none",
        custom='piano')
