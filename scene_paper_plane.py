#!/usr/bin/env python3
"""씬: 종이비행기를 날리는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "종이비행기를 날리는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_paper_plane.mp4"
POSTER_PNG = "paper_plane_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 260.0)
BUBBLE_RX, BUBBLE_RY = 430.0, 200.0
TRAILS = [((922.0, 326.88), 26.0), ((982.0, 319.28), 16.0), ((1042.0, 311.68), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('종이비행기가 날아간다', '멀리멀리 날아가라')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="none", bg="field", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=641, handprop="paper_plane",
        custom='paper_plane')
