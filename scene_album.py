#!/usr/bin/env python3
"""씬: 어린 시절 사진 앨범을 보는 사람.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "어린 시절 사진 앨범을 보는 사람"
DUR = 13.8
OUT_MP4 = "charcoal_album.mp4"
POSTER_PNG = "album_poster.png"
POSTER_T = 12.2

BUBBLE_C = (520.0, 300.0)
BUBBLE_RX, BUBBLE_RY = 440.0, 220.0
TRAILS = [((1162.4, 331.68), 26.0), ((1089.4, 328.08), 16.0), ((1016.4, 324.48), 10.0)]

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ('사진 속 아이가 웃는다', '그때의 내가 보인다')
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["sit"]


def build_scene():
    return pose_lib.build_scene(
        family="sit", prop="chair", bg="room", arm="forward",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=(0, 0), seed=578, handprop="album",
        custom='album')
