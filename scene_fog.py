#!/usr/bin/env python3
"""씬: 안개 낀 들판에 서 있는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "안개 낀 들판에 서 있는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_fog.mp4"
POSTER_PNG = "fog_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 230.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 180.0
TRAILS = [((1069.6, 439.44), 26.0), ((1002.6, 415.64), 16.0), ((935.6, 391.84000000000003), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('안개가 세상을 감싼다', '앞이 안 보여도 괜찮아')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="field", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=368, handprop="none",
        custom='d_fog')
