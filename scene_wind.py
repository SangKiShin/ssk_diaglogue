#!/usr/bin/env python3
"""씬: 바람에 코트가 날리는 언덕에 선 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "바람에 코트가 날리는 언덕에 선 사람"
DUR = 13.8
OUT_MP4 = "charcoal_wind.mp4"
POSTER_PNG = "wind_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 230.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 180.0
TRAILS = [((790.0, 441.2), 26.0), ((865.0, 417.2), 16.0), ((940.0, 393.2), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('바람이 세게 분다', '그래도 서 있을 수 있다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="field", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=375, handprop="none",
        custom='d_wind')
