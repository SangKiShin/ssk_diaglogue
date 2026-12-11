#!/usr/bin/env python3
"""씬: 책장 앞에서 책을 고르는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "책장 앞에서 책을 고르는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_bookstore.mp4"
POSTER_PNG = "bookstore_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1400.0, 245.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 185.0
TRAILS = [((740.0, 434.2), 26.0), ((815.0, 412.7), 16.0), ((890.0, 391.2), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('책장에는 세상이 가득하다', '오늘은 어떤 책을 고를까')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=326, handprop="book",
        custom='d_bookstore')
