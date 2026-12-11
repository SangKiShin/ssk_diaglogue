#!/usr/bin/env python3
"""씬: 벤치에 앉아 생각하는 사람 (세밀화 버전).

지오메트리·레이어·모션 정의만 담는다. 프레임 합성·질감·인코딩은 engine.py.
실제 그림은 detailed_01_10.py의 d_bench 빌더가 그린다.
"""
import pose_lib

BUBBLE_C = (480.0, 260.0)
BUBBLE_RX, BUBBLE_RY = 420.0, 200.0
TRAILS = [((1140.0, 409.6), 26.0), ((1065.0, 392.6), 16.0), ((990.0, 375.6), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ("10년의 계획에서", "2년이 흘러가고 있다")
TEXT_SIZE = 64
TEXT_DY = (-58, 60)

DESC = "벤치에 앉아 생각하는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_bench.mp4"
POSTER_PNG = "poster.png"
POSTER_T = 12.2

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(family="sit", prop="none", bg="none", arm="rest",
                                bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX,
                                bubble_ry=BUBBLE_RY, trails=TRAILS, shift=(0, 0),
                                seed=11, handprop="none", custom="d_bench")
