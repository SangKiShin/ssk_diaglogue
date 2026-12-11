#!/usr/bin/env python3
"""씬: 노트에 글을 쓰는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "노트에 글을 쓰는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_write.mp4"
POSTER_PNG = "write_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 260.0)
BUBBLE_RX, BUBBLE_RY = 400.0, 190.0
TRAILS = [((790.0, 444.8), 26.0), ((865.0, 423.8), 16.0), ((940.0, 402.8), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('펜 끝에서 문장이 태어나', '쓰다 보면 마음이 보인다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="table", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=431, handprop="notebook",
        custom='d_write')
