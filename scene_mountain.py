#!/usr/bin/env python3
"""씬: 산정 바위 위에 앉아 능선을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "산정 바위 위에 앉아 능선을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_mountain.mp4"
POSTER_PNG = "mountain_poster.png"
POSTER_T = 12.2

BUBBLE_C = (480.0, 250.0)
BUBBLE_RX, BUBBLE_RY = 420.0, 190.0
TRAILS = [((1263.2, 544.8), 26.0), ((1174.2, 511.3), 16.0), ((1085.2, 477.8), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('능선이 겹겹이 이어진다', '올라오길 잘했다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="rock", bg="field", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=130, handprop="none",
        custom='d_mountain')
