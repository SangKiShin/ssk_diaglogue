#!/usr/bin/env python3
"""씬: 작업대에서 도자기를 빚는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "작업대에서 도자기를 빚는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_craft.mp4"
POSTER_PNG = "craft_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1400.0, 280.0)
BUBBLE_RX, BUBBLE_RY = 420.0, 180.0
TRAILS = [((872.0, 329.28), 26.0), ((932.0, 323.68), 16.0), ((992.0, 318.08), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('손끝에서 흙이 모양을 갖춰', '천천히 빚는 맛이 있다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="table", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=459, handprop="pot",
        custom='craft')
