#!/usr/bin/env python3
"""씬: 카페 테이블에 커피 컵을 쥔 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "카페 테이블에 커피 컵을 쥔 사람"
DUR = 13.8
OUT_MP4 = "charcoal_coffee.mp4"
POSTER_PNG = "coffee_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 300.0)
BUBBLE_RX, BUBBLE_RY = 440.0, 220.0
TRAILS = [((895.6, 454.88), 26.0), ((958.6, 437.28), 16.0), ((1021.6, 419.68), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('커피 한 모금이', '오후를 천천히 만든다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="table", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(-180, 140), seed=18, handprop="cup",
        custom=None)
