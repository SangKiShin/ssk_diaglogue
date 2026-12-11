#!/usr/bin/env python3
"""씬: 부엌에서 주전자에 차를 우리는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "부엌에서 주전자에 차를 우리는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_kitchen.mp4"
POSTER_PNG = "kitchen_poster.png"
POSTER_T = 12.2

BUBBLE_C = (500.0, 300.0)
BUBBLE_RX, BUBBLE_RY = 420.0, 210.0
TRAILS = [((1160.0, 423.2), 26.0), ((1085.0, 409.2), 16.0), ((1010.0, 395.2), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('차 향기가 부엌에 퍼진다', '따뜻한 한 잔이면 된다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="table", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=67, handprop="cup",
        custom='d_kitchen')
