#!/usr/bin/env python3
"""씬: 옥상 난간에 기대어 야경을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "옥상 난간에 기대어 야경을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_rooftop.mp4"
POSTER_PNG = "rooftop_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1450.0, 300.0)
BUBBLE_RX, BUBBLE_RY = 440.0, 220.0
TRAILS = [((895.6, 454.88), 26.0), ((958.6, 437.28), 16.0), ((1021.6, 419.68), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('도시의 불빛이 반짝인다', '오늘 하루도 잘 지나갔다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["stand"]


def build_scene():
    return pose_lib.build_scene(
        family="stand", prop="railing", bg="night_city", arm="down",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(-180, 140), seed=39, handprop="none",
        custom=None)
