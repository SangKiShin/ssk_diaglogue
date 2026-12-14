#!/usr/bin/env python3
"""씬: 기차 창밖을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "기차 창밖을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_train_window.mp4"
POSTER_PNG = "train_window_poster.png"
POSTER_T = 12.2

BUBBLE_C = (450.0, 220.0)
BUBBLE_RX, BUBBLE_RY = 380.0, 170.0
TRAILS = [((626.0, 422.4), 26.0), ((606.0, 399.4), 16.0), ((586.0, 376.4), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('창밖 풍경이 흘러간다', '어디까지 왔을까')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="chair", bg="room", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=760, handprop="none",
        custom='d_train_window')
