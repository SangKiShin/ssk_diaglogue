#!/usr/bin/env python3
"""씬: 터널을 빠져나오는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "터널을 빠져나오는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_tunnel_exit.mp4"
POSTER_PNG = "tunnel_exit_poster.png"
POSTER_T = 12.2

BUBBLE_C = (470.0, 240.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((1068.4, 451.2), 26.0), ((1000.4, 427.2), 16.0), ((932.4, 403.2), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('터널 끝이 밝아진다', '빛 속으로 걸어간다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["walk"]


def build_scene():
    return pose_lib.build_scene(
        family="walk", prop="none", bg="field", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=816, handprop="none",
        custom='d_tunnel_exit')
