#!/usr/bin/env python3
"""씬: 도서관 책상 위 책더미 사이에서 읽는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "도서관 책상 위 책더미 사이에서 읽는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_library.mp4"
POSTER_PNG = "library_poster.png"
POSTER_T = 12.2

BUBBLE_C = (540.0, 320.0)
BUBBLE_RX, BUBBLE_RY = 460.0, 250.0
TRAILS = [((1173.6, 457.28), 26.0), ((1101.6, 441.68), 16.0), ((1029.6, 426.08), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('책장 사이로 햇살이 든다', '조용한 시간이 좋다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="table", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(260, 140), seed=46, handprop="book",
        custom=None)
