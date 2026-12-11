#!/usr/bin/env python3
"""씬: 여름밤 풀밭에서 반딧불을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "여름밤 풀밭에서 반딧불을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_firefly.mp4"
POSTER_PNG = "firefly_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1400.0, 230.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 180.0
TRAILS = [((776.96, 504.56), 26.0), ((847.76, 473.36), 16.0), ((918.56, 442.15999999999997), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('반딧불이 깜빡인다', '작은 빛들이 춤춘다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["lie"]


def build_scene():
    return pose_lib.build_scene(
        family="lie", prop="none", bg="night", arm="lie",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=396, handprop="none",
        custom='d_firefly')
