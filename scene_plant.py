#!/usr/bin/env python3
"""씬: 무릎 꿇고 화분을 가꾸는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "무릎 꿇고 화분을 가꾸는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_plant.mp4"
POSTER_PNG = "plant_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 300.0)
BUBBLE_RX, BUBBLE_RY = 440.0, 220.0
TRAILS = [((1036.4, 335.2), 26.0), ((1083.4, 331.2), 16.0), ((1130.4, 327.2), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('흙을 만지면 마음이 편안해', '새 잎이 돋아났다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit_knee"]


def build_scene():
    return pose_lib.build_scene(
        family="sit_knee", prop="plant", bg="field", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=109, handprop="none",
        custom='plant')
