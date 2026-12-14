#!/usr/bin/env python3
"""씬: 밤 기차에서 자는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "밤 기차에서 자는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_night_train.mp4"
POSTER_PNG = "night_train_poster.png"
POSTER_T = 12.2

BUBBLE_C = (1400.0, 260.0)
BUBBLE_RX, BUBBLE_RY = 430.0, 200.0
TRAILS = [((713.6, 594.4), 26.0), ((791.6, 556.4), 16.0), ((869.6, 518.4), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('기차가 밤을 달린다', '꿈속에서도 여행 중')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["lie"]


def build_scene():
    return pose_lib.build_scene(
        family="lie", prop="bed", bg="night", arm="lie",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=802, handprop="none",
        custom='d_night_train')
