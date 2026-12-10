#!/usr/bin/env python3
"""씬: 파티 테이블 앞에 선 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "파티 테이블 앞에 선 사람"
DUR = 13.8
OUT_MP4 = "charcoal_party.mp4"
POSTER_PNG = "party_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 280.0)
BUBBLE_RX, BUBBLE_RY = 440.0, 210.0
TRAILS = [((746.0, 329.28), 26.0), ((826.0, 323.68), 16.0), ((906.0, 318.08), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('탁자 위 잔이 반짝인다', '오늘은 축하하는 날')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="table", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=571, handprop="cup",
        custom='party')
