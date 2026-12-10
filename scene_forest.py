#!/usr/bin/env python3
"""씬: 나무 사이를 서서 올려다보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "나무 사이를 서서 올려다보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_forest.mp4"
POSTER_PNG = "forest_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 240.0)
BUBBLE_RX, BUBBLE_RY = 410.0, 180.0
TRAILS = [((834.0, 324.48), 26.0), ((904.0, 314.88), 16.0), ((974.0, 305.28), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('나뭇잎 사이로 빛이 든다', '숲은 조용히 숨 쉰다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="tree", bg="forest", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=137, handprop="none",
        custom='forest')
