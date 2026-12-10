#!/usr/bin/env python3
"""씬: 개울가 바위에 앉아 발을 담그는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "개울가 바위에 앉아 발을 담그는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_stream.mp4"
POSTER_PNG = "stream_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 300.0)
BUBBLE_RX, BUBBLE_RY = 440.0, 220.0
TRAILS = [((904.4, 396.8), 26.0), ((966.4, 385.8), 16.0), ((1028.4, 374.8), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('물소리가 졸졸 흐른다', '발끝이 시원하다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit_knee"]


def build_scene():
    return pose_lib.build_scene(
        family="sit_knee", prop="none", bg="water", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=151, handprop="none",
        custom='stream')
