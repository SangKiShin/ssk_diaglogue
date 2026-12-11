#!/usr/bin/env python3
"""씬: 삽을 들고 땅을 파는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "삽을 들고 땅을 파는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_garden_work.mp4"
POSTER_PNG = "garden_work_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1480.0, 260.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((793.6, 409.6), 26.0), ((871.6, 392.6), 16.0), ((949.6, 375.6), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('삽이 땅을 파고든다', '땀방울이 떨어진다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="plant", bg="field", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=473, handprop="none",
        custom='d_garden_work')
