#!/usr/bin/env python3
"""씬: 클래식 기타를 연주하는 사람 (세밀화 버전).

지오메트리·레이어·모션 정의만 담는다. 프레임 합성·질감·인코딩은 engine.py.
실제 그림은 detailed_01_10.py의 d_guitar 빌더가 그린다.
"""
import pose_lib

BUBBLE_C = (1480.0, 250.0)
BUBBLE_RX, BUBBLE_RY = 420.0, 190.0
TRAILS = [((1101.6, 382.0), 26.0), ((1144.6, 367.0), 16.0), ((1187.6, 352.0), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ("줄 하나를 누르면", "오래된 노래가 흐른다")
TEXT_SIZE = 60
TEXT_DY = (-58, 60)

DESC = "클래식 기타를 연주하는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_guitar.mp4"
POSTER_PNG = "guitar_poster.png"
POSTER_T = 12.2

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(family="sit", prop="none", bg="none", arm="rest",
                                bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX,
                                bubble_ry=BUBBLE_RY, trails=TRAILS, shift=(0, 0),
                                seed=11, handprop="none", custom="d_guitar")
