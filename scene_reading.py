#!/usr/bin/env python3
"""씬: 풀밭에 무릎 세우고 앉아 책 읽는 사람 (세밀화 버전).

지오메트리·레이어·모션 정의만 담는다. 프레임 합성·질감·인코딩은 engine.py.
실제 그림은 detailed_01_10.py의 d_reading 빌더가 그린다.
"""
import pose_lib

BUBBLE_C = (1450.0, 240.0)
BUBBLE_RX, BUBBLE_RY = 430.0, 190.0
TRAILS = [((983.6, 398.4), 26.0), ((1036.6, 380.4), 16.0), ((1089.6, 362.4), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ("종이 위 작은 활자 속에", "끝없는 우주가 담겨 있다")
TEXT_SIZE = 58
TEXT_DY = (-52, 54)

DESC = "풀밭에 앉아 책 읽는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_reading.mp4"
POSTER_PNG = "reading_poster.png"
POSTER_T = 12.2

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(family="sit", prop="none", bg="none", arm="rest",
                                bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX,
                                bubble_ry=BUBBLE_RY, trails=TRAILS, shift=(0, 0),
                                seed=11, handprop="none", custom="d_reading")
