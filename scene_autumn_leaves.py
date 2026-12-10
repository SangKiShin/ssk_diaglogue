#!/usr/bin/env python3
"""씬: 낙엽 쌓인 벤치에 앉은 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "낙엽 쌓인 벤치에 앉은 사람"
DUR = 13.8
OUT_MP4 = "charcoal_autumn_leaves.mp4"
POSTER_PNG = "autumn_leaves_poster.png"
POSTER_T = 12.2

BUBBLE_C = (500.0, 280.0)
BUBBLE_RX, BUBBLE_RY = 420.0, 200.0
TRAILS = [((1072.0, 329.28), 26.0), ((1007.0, 323.68), 16.0), ((942.0, 318.08), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('낙엽이 발밑에서 바스락', '가을이 깊어진다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="bench", bg="field", arm="rest",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=354, handprop="none",
        custom='autumn_leaves')
