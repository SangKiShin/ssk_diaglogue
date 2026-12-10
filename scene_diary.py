#!/usr/bin/env python3
"""씬: 침대 옆 스탠드 불빛 아래 일기를 쓰는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "침대 옆 스탠드 불빛 아래 일기를 쓰는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_diary.mp4"
POSTER_PNG = "diary_poster.png"
POSTER_T = 12.2

BUBBLE_C = (540.0, 300.0)
BUBBLE_RX, BUBBLE_RY = 460.0, 250.0
TRAILS = [((1164.8, 331.68), 26.0), ((1093.8, 328.08), 16.0), ((1022.8, 324.48), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('오늘 하루를 적어 둔다', '내일은 또 다른 하루')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="bed", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=123, handprop="diary",
        custom='diary')
