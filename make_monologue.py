#!/usr/bin/env python3
"""독백 txt → 문장마다 다른 씬을 배정해 이어 붙인 모놀로그 mp4 생성기.

txt의 비어있지 않은 줄 1줄 = 문장 1개 = 구간 1개. 각 문장에 100개 씬 중
하나를 무작위로 배정한다. 배정은 덱을 섞어서 뽑는 방식이라 풀이 다 떨어지기
전에는 씬이 반복되지 않고, 연속된 두 문장에 같은 씬이 오지 않는다.
각 구간은 make_dialogue.DialogueScene으로 따로 렌더한 뒤 ffmpeg concat으로
이어 붙인다.

  python3 make_monologue.py sample_dialogue.txt                    # 기본 출력
  python3 make_monologue.py sample_dialogue.txt --seed 7 -o out/monologue_sample.mp4
  # 시드를 주지 않으면 현재 시각(초 단위 epoch)을 시드로 쓴다. 쓴 시드는
  # 화면과 계획 파일에 출력되므로, 같은 시드로 다시 만들면 배정이 똑같다.
  python3 make_monologue.py sample_dialogue.txt --plan-only        # 배정만 확인
  python3 make_monologue.py sample_dialogue.txt stills             # 문장별 스틸 PNG
  python3 make_monologue.py --list                                 # 씬 목록
  python3 make_monologue.py sample_dialogue.txt --scenes bench,reading,window
  python3 make_monologue.py sample_dialogue.txt --intro fast       # 모든 구간 씬 그려짐 20배 빠르게
  python3 make_monologue.py sample_dialogue.txt --intro skip       # 모든 구간 리빌 없이 바로 시작
  python3 make_monologue.py sample_dialogue.txt --music bgm.wav   # 배경 음악 + 시작/끝 페이드
  python3 make_monologue.py sample_dialogue.txt --title "10년의 계획"
                                                        # 시작 카드에 제목 표기
  python3 make_monologue.py sample_dialogue.txt --scenes-per-line 2
                                                        # 문장마다 씬 2개, 문장은 이어짐

인트로(--intro): 각 구간은 씬이 그려지는 인트로(약 6초) 뒤에 말풍선이
뜬다. 선택한 모드는 첫 구간을 포함해 모든 구간에 적용한다.
full(기본)=그대로, medium=리빌 2배 빠름(인트로 약 3초),
fast=리빌 20배 빠름(인트로 약 0.8초, full보다 구간당 약 1초 단축),
skip=리빌 없이 씬이 다 그려진 상태로 시작(약 0.5초).
머무는 시간(hold)은 건드리지 않는다. 글자를 읽을 시간이 필요하다.

음악(--music): .wav 등 오디오 파일을 영상의 소리로 쓴다. 음악이 영상보다
짧으면 반복하고, 길면 영상 길이에 맞게 자른다. 시작과 끝에 fade in /
fade out(기본 1초, --music-fade로 조절)을 적용한다. mp4 모드에서만
적용되고, stills·plan-only에서는 무시된다.

시작·종료 카드: mp4 앞뒤에 일관된 표지·맺음 장면을 붙인다(시작 2.5초 +
종료 2.0초). 시작 카드에는 --title로 준 대화 제목이 들어가고, 없으면
제목 없이 표지만 나온다. 종료 카드에는 글자가 없다. --no-bookends로
끌 수 있다.

씬 이어가기(--scenes-per-line N): 문장 1개에 씬을 N개 배정한다. 첫 씬에서
문장이 타이핑되고, 이어지는 씬에서는 같은 문장이 이미 다 뜬 상태로 남아
있는 동안 배경 그림만 새로 그려진다. 긴 음악에 맞춰 문장을 잘게 나누지
않고 시간을 늘리고 싶을 때 쓴다.
"""
import argparse
import math
import os
import random
import subprocess
import sys
import tempfile
import time

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import engine as eng
from make_dialogue import DialogueScene, read_lines


def plan_path_for(out_mp4):
    """출력 mp4 경로 옆에 둘 계획 파일 경로. out/x.mp4 → out/x_plan.txt"""
    base, _ = os.path.splitext(out_mp4)
    return base + "_plan.txt"


def assign_scenes(lines, pool, seed):
    """문장 수만큼 씬을 배정한다. 덱 셔플 + 소진 시 다시 셔플.

    - 풀이 다 떨어지기 전에는 같은 씬이 반복되지 않는다.
    - 연속된 두 문장에 같은 씬이 오지 않는다(덱 경계에서도 보장).
    """
    rng = random.Random(seed)
    deck = list(pool)
    rng.shuffle(deck)
    assigned = []
    for _ in lines:
        if not deck:
            deck = list(pool)
            rng.shuffle(deck)
            # 새 덱의 첫 장이 직전 씬과 같으면 뒤쪽 장과 맞바꾼다.
            if len(deck) > 1 and assigned and deck[0] == assigned[-1]:
                for i in range(1, len(deck)):
                    if deck[i] != assigned[-1]:
                        deck[0], deck[i] = deck[i], deck[0]
                        break
        assigned.append(deck.pop(0))
    return assigned


# 인트로 모드 → 리빌 배율. 첫 구간을 포함해 모든 구간에 적용한다.
INTRO_SCALES = {"full": 1.0, "medium": 0.5, "fast": 0.05, "skip": 0.0}


def make_segment_scene(scene, text, hold, cps, reveal_scale, continuation=False):
    """구간 1개의 DialogueScene을 만든다.

    continuation=True면 같은 문장의 이어지는 씬이다. 문장을 다시 타이핑하지
    않고 처음부터 다 뜬 상태로 두고, 배경 그림이 그려지는 동안 그대로
    남아 있게 한다. 구간 길이는 타이핑 시간만 뺀 첫 구간과 같은 구조다.
    """
    sc = DialogueScene(scene, [text], hold=hold, cps=cps,
                       reveal_scale=reveal_scale)
    if continuation:
        sc.dur = (sc.intro_end + eng.T_TYPE_DELAY + hold
                  + eng.T_FADE + eng.OUTRO)
        seg = sc.segs[0]
        # 말풍선 팝·타이핑을 구간 시작 전으로 보내 처음부터 완성 상태로 둔다.
        # t_end를 구간 뒤로 보내 씬이 바뀌기 전에 페이드아웃되지 않게 한다.
        seg["t_trail"] = -10.0
        seg["t_cloud"] = -9.0
        seg["t_type0"] = -8.0
        seg["t_type1"] = -7.0
        seg["t_end"] = sc.dur + 10.0
    return sc


def write_plan(path, lines, scenes, seed, hold, cps, durs=None, total=None,
               intro="full", music=None, music_fade=None, title=None, bookends=True):
    """계획 파일: 인덱스, 씬 id, 문장 (+ 렌더 후에는 구간 길이·총 길이)."""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# 모놀로그 계획 (seed=%d, hold=%.2f, cps=%.1f, intro=%s, 문장 %d개)\n"
                 % (seed, hold, cps, intro, len(lines)))
        if title:
            fh.write("# 제목: %s\n" % title)
        if bookends:
            fh.write("# 시작·종료 카드: %.1f초 + %.1f초\n"
                     % (BOOKEND_START_DUR, BOOKEND_END_DUR))
        if music:
            fh.write("# 음악: %s (fade %.1f초)\n" % (music, music_fade))
        for i, (sid, s) in enumerate(zip(scenes, lines)):
            if durs is not None:
                fh.write("[%d] %s  (%.2fs)  %s\n" % (i, sid, durs[i], s))
            else:
                fh.write("[%d] %s  %s\n" % (i, sid, s))
        if total is not None:
            fh.write("# 총 길이: %.2fs\n" % total)


def print_assignment(lines, scenes, seed):
    print("seed=%d  문장=%d개" % (seed, len(lines)))
    for i, (sid, s) in enumerate(zip(scenes, lines)):
        print("  [%d] %-14s %s" % (i, sid, s))


def concat_segments(seg_paths, dst):
    """ffmpeg concat demuxer로 구간 mp4들을 이어 붙인다.

    구간이 모두 같은 크기·fps·코덱이라 -c copy로 붙는다. 실패하면
    재인코딩으로 폴백한다. 성공 시 True, 둘 다 실패하면 False.
    """
    tmpdir = os.path.dirname(seg_paths[0])
    list_path = os.path.join(tmpdir, "concat.txt")
    with open(list_path, "w", encoding="utf-8") as fh:
        for p in seg_paths:
            fh.write("file '%s'\n" % os.path.abspath(p).replace("'", "'\\''"))
    for cmd in (
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_path,
         "-c", "copy", dst],
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_path,
         "-c:v", "libx264", "-preset", "slow", "-crf", "21",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst],
    ):
        r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        if r.returncode == 0:
            return True
        print("concat 실패, 재인코딩으로 다시 시도합니다", file=sys.stderr)
    return False


# 시작·종료 카드(북엔드): 모든 영상에 일관되게 들어가는 표지·맺음 장면.
BOOKEND_START_DUR = 2.5
BOOKEND_END_DUR = 2.0
BOOKEND_FADE = 0.6


def _bookend_base():
    """시작/종료 카드 공용 밑바탕: 종이 + 이중 액자 + 모서리 장식."""
    import numpy as np
    img = Image.fromarray((eng.make_paper() * 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(21)
    for inset, wd, al in ((90, 4, 215), (114, 2, 160)):
        pts = [(inset + rnd.uniform(-2, 2), inset + rnd.uniform(-2, 2)),
               (eng.W - inset + rnd.uniform(-2, 2), inset + rnd.uniform(-2, 2)),
               (eng.W - inset + rnd.uniform(-2, 2), eng.H - inset + rnd.uniform(-2, 2)),
               (inset + rnd.uniform(-2, 2), eng.H - inset + rnd.uniform(-2, 2))]
        d.line(pts + [pts[0]], fill=(48, 48, 52, al), width=wd, joint="curve")
    # 모서리 장식: 작은 L자 꺾쇠 4개
    for (cx, cy, sx, sy) in ((90, 90, 1, 1), (eng.W - 90, 90, -1, 1),
                             (90, eng.H - 90, 1, -1), (eng.W - 90, eng.H - 90, -1, -1)):
        d.line([(cx + 26 * sx, cy), (cx, cy), (cx, cy + 26 * sy)],
               fill=(60, 60, 64, 190), width=3, joint="curve")
    return img, d


def _draw_sun(d, cx, cy, r, al=200):
    """작은 해 + 광선 8개."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(56, 56, 60, al), width=3)
    for k in range(8):
        ang = k * 3.14159 / 4
        x0 = cx + (r + 10) * math.cos(ang)
        y0 = cy + (r + 10) * math.sin(ang)
        x1 = cx + (r + 26) * math.cos(ang)
        y1 = cy + (r + 26) * math.sin(ang)
        d.line([(x0, y0), (x1, y1)], fill=(80, 80, 84, al), width=3)


def _draw_bird(d, cx, cy, s, al=190):
    """작은 새 한 마리(두 곡선)."""
    d.line([(cx - s, cy + 6), (cx, cy), (cx + s, cy + 6)],
           fill=(60, 60, 64, al), width=3, joint="curve")


def _fit_font(text, max_w, start_size=120):
    """너비에 맞는 가장 큰 볼드 폰트."""
    size = start_size
    while size > 40:
        f = ImageFont.truetype(eng.FONT_B, size)
        if f.getlength(text) <= max_w:
            return f
        size -= 6
    return ImageFont.truetype(eng.FONT_B, 40)


def _draw_start_card(title):
    """시작 카드: 해 + 제목(있을 때만) + 가름줄 + 점 3개."""
    import numpy as np
    img, d = _bookend_base()
    _draw_sun(d, eng.W // 2, 250, 34)
    if title:
        lines = [s for s in title.split("\n") if s]
        fonts = [_fit_font(s, 1500) for s in lines]
        total_h = sum(f.size for f in fonts) + 18 * (len(fonts) - 1)
        y = 540 - total_h // 2
        for s, f in zip(lines, fonts):
            d.text((eng.W // 2, y + f.size // 2), s, font=f,
                   fill=(34, 34, 38, 235), anchor="mm")
            y += f.size + 18
        rule_y = 540 + total_h // 2 + 60
    else:
        rule_y = 620
    d.line([(eng.W // 2 - 180, rule_y), (eng.W // 2 + 180, rule_y)],
           fill=(90, 90, 94, 170), width=2)
    for dx in (-46, 0, 46):
        d.ellipse([eng.W // 2 + dx - 5, rule_y + 34, eng.W // 2 + dx + 5, rule_y + 44],
                  fill=(70, 70, 74, 190))
    vig = eng.make_vignette()
    arr = np.asarray(img, np.float32) / 255.0
    arr = np.clip(arr * vig[..., None], 0, 1)
    return (arr * 255).astype(np.uint8)


def _draw_end_card():
    """종료 카드: 글자 없음. 지평선 + 지는 해 + 작은 나무 + 새."""
    import numpy as np
    img, d = _bookend_base()
    # 지는 해 (반원)
    d.arc([eng.W // 2 - 120, 470, eng.W // 2 + 120, 710],
          start=180, end=360, fill=(56, 56, 60, 205), width=4)
    d.line([(eng.W // 2 - 120, 590), (eng.W // 2 + 120, 590)],
           fill=(56, 56, 60, 205), width=4)
    for k, ang in enumerate((200, 225, 250, 290, 315, 340)):
        a = ang * 3.14159 / 180
        x0 = eng.W // 2 + 138 * math.cos(a)
        y0 = 590 + 138 * math.sin(a)
        x1 = eng.W // 2 + 162 * math.cos(a)
        y1 = 590 + 162 * math.sin(a)
        d.line([(x0, y0), (x1, y1)], fill=(80, 80, 84, 180), width=3)
    # 지평선 + 작은 나무
    d.line([(300, 700), (eng.W - 300, 700)], fill=(70, 70, 74, 190), width=3)
    d.line([(1450, 700), (1450, 610)], fill=(52, 52, 56, 210), width=5)
    for (bx, by, br) in ((1420, 600, 34), (1450, 572, 42), (1482, 600, 32)):
        d.ellipse([bx - br, by - br, bx + br, by + br],
                  outline=(56, 56, 60, 200), width=3)
    _draw_bird(d, 520, 480, 18)
    _draw_bird(d, 620, 440, 13)
    vig = eng.make_vignette()
    arr = np.asarray(img, np.float32) / 255.0
    arr = np.clip(arr * vig[..., None], 0, 1)
    return (arr * 255).astype(np.uint8)


def _render_bookend(img_u8, dur, fade_in, fade_out):
    """정적 카드를 fade in/out과 함께 mp4 렌더 함수로 만든다."""
    import numpy as np
    base = img_u8.astype(np.float32) / 255.0
    paper = eng.make_paper()

    def render(t):
        a = 1.0
        if fade_in > 0 and t < fade_in:
            a = min(1.0, t / fade_in)
        if fade_out > 0 and t > dur - fade_out:
            a = min(a, max(0.0, (dur - t) / fade_out))
        a = a * a * (3 - 2 * a)  # smoothstep
        return (np.clip(base * a + paper * (1 - a), 0, 1) * 255).astype(np.uint8)

    return render


def render_bookends(tmpdir, title):
    """시작 카드 + 종료 카드를 렌더해 경로 2개를 돌려준다."""
    start_path = os.path.join(tmpdir, "bookend_start.mp4")
    end_path = os.path.join(tmpdir, "bookend_end.mp4")
    eng.render_mp4(_render_bookend(_draw_start_card(title), BOOKEND_START_DUR,
                                   BOOKEND_FADE, 0.0),
                   BOOKEND_START_DUR, start_path)
    eng.render_mp4(_render_bookend(_draw_end_card(), BOOKEND_END_DUR,
                                   0.0, BOOKEND_FADE),
                   BOOKEND_END_DUR, end_path)
    return start_path, end_path


def add_music(video_path, music_path, duration, fade=1.0):
    """합쳐진 무성 영상에 배경 음악을 입힌다.

    음악이 영상보다 짧으면 반복하고, 길면 영상 길이에 맞게 자른다.
    시작과 끝에 fade in / fade out을 적용한다.
    성공 시 True, 실패 시 False를 돌려준다(무성 영상은 그대로 남는다).
    """
    if not os.path.isfile(music_path):
        print("음악 파일을 찾을 수 없습니다: %s" % music_path, file=sys.stderr)
        return False
    fade = max(0.0, min(float(fade), duration / 2.0)) if duration > 0 else 0.0
    tmp = video_path + ".music.tmp.mp4"
    if fade > 0:
        af = ("[1:a]afade=t=in:st=0:d=%.3f,afade=t=out:st=%.3f:d=%.3f[a]"
              % (fade, duration - fade, fade))
    else:
        af = "[1:a]anull[a]"
    cmd = ["ffmpeg", "-y", "-i", video_path,
           "-stream_loop", "-1", "-i", music_path,
           "-filter_complex", af,
           "-map", "0:v", "-map", "[a]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-t", "%.3f" % duration, "-movflags", "+faststart", tmp]
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode != 0:
        print("음악 입히기 실패(무성 영상을 그대로 둡니다): %s"
              % r.stderr.decode("utf-8", "replace")[-500:], file=sys.stderr)
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False
    os.replace(tmp, video_path)
    return True


def main():
    ap = argparse.ArgumentParser(description="독백 txt → 문장마다 다른 씬의 모놀로그 mp4")
    ap.add_argument("script", nargs="?", default=None,
                    help="독백 txt 파일 (줄 1줄 = 문장 1개)")
    ap.add_argument("--list", action="store_true", help="씬 목록을 표시하고 종료")
    # mode는 위치 인자(render/stills)로도 받는다. argparse는 nargs="?" 위치
    # 인자가 옵션 뒤에 오면 매칭하지 못하므로, 토큰을 먼저 걷어낸다.
    ap.add_argument("--mode", dest="mode_opt", default=None, choices=["render", "stills"],
                    help="render=mp4(기본), stills=문장별 미리보기 PNG")
    ap.add_argument("-o", "--out", default=None,
                    help="출력 mp4 경로(기본 out/monologue.mp4)")
    ap.add_argument("--seed", type=int, default=None,
                    help="씬 배정 시드(기본: 현재 시각 초 단위 epoch, 사용한 시드를 출력)")
    ap.add_argument("--scenes", default=None,
                    help="배정 풀을 제한할 씬 id 목록(쉼표 구분, 예: bench,reading,window)")
    ap.add_argument("--scenes-per-line", type=int, default=1,
                    help="문장 1개에 배정할 씬 수(기본 1). 2 이상이면 문장은 "
                         "그대로 남아 있고 배경 씬만 이어서 바뀐다")
    ap.add_argument("--hold", type=float, default=1.4, help="타이핑 끝 후 유지(초, 기본 1.4)")
    ap.add_argument("--cps", type=float, default=10.0, help="타이핑 속도(자/초, 기본 10)")
    ap.add_argument("--intro", default="full", choices=sorted(INTRO_SCALES),
                    help="모든 구간의 인트로: full=그대로(약 6초), "
                         "medium=리빌 2배 빠름(약 3초), "
                         "fast=리빌 20배 빠름(구간당 약 1초 단축), "
                         "skip=리빌 없음(약 0.5초). 기본 full")
    ap.add_argument("--music", default=None,
                    help="배경 음악 파일(.wav 등 ffmpeg이 읽을 수 있는 오디오). "
                         "영상 길이에 맞게 반복·자르고 시작/끝에 페이드를 적용한다. "
                         "mp4 모드에서만 적용된다")
    ap.add_argument("--music-fade", type=float, default=1.0,
                    help="음악 fade in/out 길이(초, 기본 1.0)")
    ap.add_argument("--title", default=None,
                    help="시작 카드에 표기할 대화 제목(없으면 제목 없이 시작 카드만)")
    ap.add_argument("--no-bookends", action="store_true",
                    help="시작·종료 카드를 넣지 않고 구간만 이어 붙인다")
    ap.add_argument("--plan-only", action="store_true",
                    help="씬 배정만 출력하고 계획 파일을 쓴 뒤 렌더하지 않고 종료")
    argv = sys.argv[1:]
    pos_mode = None
    for tok in ("stills", "render"):
        for i, a in enumerate(argv):
            # --mode stills 처럼 옵션 값으로 온 토큰은 걷어내지 않는다.
            if a == tok and (i == 0 or argv[i - 1] != "--mode"):
                pos_mode = tok
                argv.pop(i)
                break
        if pos_mode:
            break
    args = ap.parse_args(argv)
    mode = args.mode_opt or pos_mode or "render"

    scenes_all = eng.find_scenes()

    if args.list:
        for sid, mod in scenes_all.items():
            print("%-14s %s → out/%s" % (sid, mod.DESC, mod.OUT_MP4))
        print("총 %d개 씬" % len(scenes_all))
        return

    if not args.script:
        ap.error("독백 txt 파일을 지정하세요 (예: python3 make_monologue.py sample_dialogue.txt)")
    lines = read_lines(args.script)
    if not lines:
        sys.exit("문장이 없습니다: %s" % args.script)

    if args.scenes:
        pool = [s.strip() for s in args.scenes.split(",") if s.strip()]
        unknown = [s for s in pool if s not in scenes_all]
        if unknown:
            sys.exit("알 수 없는 씬: %s (사용 가능: %s)"
                     % (", ".join(unknown), ", ".join(sorted(scenes_all))))
        if not pool:
            sys.exit("--scenes에 씬을 하나 이상 지정하세요")
    else:
        pool = sorted(scenes_all)

    if args.scenes_per_line < 1:
        ap.error("--scenes-per-line은 1 이상이어야 합니다")

    # 시드 기본값: 현재 시각(초 단위 epoch). 지정하면 그 값을 쓴다.
    seed = args.seed if args.seed is not None else int(time.time())
    # 구간 목록: (씬 id, 문장, 이어지는 씬 여부). 문장마다 씬을
    # scenes_per_line개씩 배정하고, 두 번째 씬부터는 continuation이다.
    seg_lines = []
    for s in lines:
        for k in range(args.scenes_per_line):
            seg_lines.append((s, k > 0))
    assigned = assign_scenes(seg_lines, pool, seed)
    print_assignment([s for s, _ in seg_lines], assigned, seed)

    dst = args.out or os.path.join(eng.OUT, "monologue.mp4")
    plan_path = plan_path_for(dst)
    os.makedirs(os.path.dirname(os.path.abspath(dst)) or ".", exist_ok=True)
    os.makedirs(eng.OUT, exist_ok=True)
    os.makedirs(eng.PREV, exist_ok=True)

    if args.plan_only:
        if args.music:
            print("--music은 mp4 모드에서만 적용됩니다 (계획만 저장)", file=sys.stderr)
        write_plan(plan_path, [s for s, _ in seg_lines], assigned, seed, args.hold, args.cps, intro=args.intro,
                   title=args.title, bookends=not args.no_bookends)
        print("계획만 저장했습니다: %s" % plan_path)
        return

    # 문장마다 DialogueScene 1개를 만들고 구간 mp4로 렌더한다.
    # --intro 배율은 첫 구간을 포함해 모든 구간에 적용한다.
    rest_scale = INTRO_SCALES[args.intro]
    durs = []
    seg_paths = []
    tmpdir = tempfile.mkdtemp(prefix="monologue_", dir=eng.OUT)
    try:
        for i, (sid, (s, continuation)) in enumerate(zip(assigned, seg_lines)):
            scene = eng.load_scene(sid)
            scale = rest_scale
            sc = make_segment_scene(scene, s, args.hold, args.cps, scale,
                                    continuation=continuation)
            durs.append(sc.dur)
            if mode == "stills":
                # 말풍선 문구가 다 뜬 시점의 스틸 1장
                if continuation:
                    t = sc.dur * 0.5
                else:
                    t = sc.segs[0]["t_type1"] + min(0.7, args.hold * 0.5)
                    t = min(t, sc.dur - 1.0)
                pth = os.path.join(eng.PREV, "monologue_%02d_%s.png" % (i, sid))
                Image.fromarray(sc.render(t)).save(pth)
                print("wrote %s  (%.2fs, t=%.2f)" % (pth, sc.dur, t))
                continue
            seg_path = os.path.join(tmpdir, "seg_%02d.mp4" % i)
            print("구간 [%d/%d] scene=%s dur=%.2fs%s → %s"
                  % (i + 1, len(seg_lines), sid, sc.dur,
                     " (문장 이어짐)" if continuation else "", seg_path))
            eng.render_mp4(sc.render, sc.dur, seg_path)
            seg_paths.append(seg_path)
    finally:
        if mode == "stills":
            # stills 모드에서는 임시 구간이 없으므로 디렉터리를 바로 치운다.
            try:
                os.rmdir(tmpdir)
            except OSError:
                pass

    if mode == "stills":
        if args.music:
            print("--music은 mp4 모드에서만 적용됩니다 (스틸에는 소리가 없습니다)",
                  file=sys.stderr)
        write_plan(plan_path, [s for s, _ in seg_lines], assigned, seed, args.hold, args.cps,
                   durs=durs, total=sum(durs), intro=args.intro,
                   title=args.title, bookends=not args.no_bookends)
        print("스틸 %d장 완료, 계획: %s" % (len(seg_lines), plan_path))
        return

    total = sum(durs)
    # 시작·종료 카드: 구간 앞뒤에 붙인다 (mp4 모드 기본).
    if not args.no_bookends:
        print("시작·종료 카드 만드는 중... (%.1fs + %.1fs)"
              % (BOOKEND_START_DUR, BOOKEND_END_DUR))
        start_path, end_path = render_bookends(tmpdir, args.title)
        seg_paths = [start_path] + seg_paths + [end_path]
        total += BOOKEND_START_DUR + BOOKEND_END_DUR
    print("구간 %d개 합치는 중... (총 %.2fs)" % (len(seg_paths), total))
    if not concat_segments(seg_paths, dst):
        sys.exit("이어 붙이기 실패: %s" % dst)
    music_applied = False
    if args.music:
        music_applied = add_music(dst, args.music, total, args.music_fade)
        if music_applied:
            print("음악 적용: %s (fade %.1f초)" % (args.music, args.music_fade))
    # 임시 구간 파일 정리
    for p in seg_paths:
        try:
            os.remove(p)
        except OSError:
            pass
    for name in ("concat.txt",):
        try:
            os.remove(os.path.join(tmpdir, name))
        except OSError:
            pass
    try:
        os.rmdir(tmpdir)
    except OSError:
        pass

    write_plan(plan_path, [s for s, _ in seg_lines], assigned, seed, args.hold, args.cps,
               durs=durs, total=total, intro=args.intro,
               music=args.music if music_applied else None,
               music_fade=args.music_fade if music_applied else None,
               title=args.title, bookends=not args.no_bookends)
    # 마지막 구간 포스터 1장 (마지막 구간과 같은 인트로 배율로)
    scene = eng.load_scene(assigned[-1])
    last_scale = rest_scale
    sc = make_segment_scene(scene, seg_lines[-1][0], args.hold, args.cps,
                            last_scale, continuation=seg_lines[-1][1])
    if seg_lines[-1][1]:
        poster_t = sc.dur * 0.5
    else:
        poster_t = min(sc.segs[0]["t_type1"] + min(0.7, args.hold * 0.5),
                       sc.dur - 1.0)
    poster_path = os.path.splitext(dst)[0] + "_poster.png"
    Image.fromarray(sc.render(poster_t)).save(poster_path)
    print("done %s  (총 %.2fs, 구간 %d개)" % (dst, total, len(seg_lines)))
    print("계획: %s" % plan_path)
    print("포스터: %s" % poster_path)


if __name__ == "__main__":
    main()
