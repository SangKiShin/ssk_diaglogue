#!/usr/bin/env python3
"""씬: 노천 테이블에 앉은 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "노천 테이블에 앉은 사람"
DUR = 13.8
OUT_MP4 = "charcoal_street_cafe.mp4"
POSTER_PNG = "street_cafe_poster.png"
POSTER_T = 12.2

BUBBLE_C = (500.0, 240.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 185.0
TRAILS = [((1212.8, 432.72), 26.0), ((1131.8, 410.82), 16.0), ((1050.8, 388.92), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('거리의 소리가 멀어진다', '커피 한 잔의 여유')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="table", bg="city", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=333, handprop="cup",
        custom='d_street_cafe')
