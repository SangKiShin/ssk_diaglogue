#!/usr/bin/env python3
"""씬: 시장 가판대 앞에 선 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "시장 가판대 앞에 선 사람"
DUR = 13.8
OUT_MP4 = "charcoal_market.mp4"
POSTER_PNG = "market_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1420.0, 190.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 170.0
TRAILS = [((1208.8, 318.48), 26.0), ((1232.8, 303.88), 16.0), ((1256.8, 289.28), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('시장이 소리와 냄새로 가득', '오늘 장은 뭘 살까')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="city", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=319, handprop="none",
        custom='market')
