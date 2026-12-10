#!/usr/bin/env python3
"""독백 txt → 문장마다 다른 씬을 배정해 이어 붙인 모놀로그 mp4 생성기.

txt의 비어있지 않은 줄 1줄 = 문장 1개 = 구간 1개. 각 문장에 100개 씬 중
하나를 무작위로 배정한다. 배정은 덱을 섞어서 뽑는 방식이라 풀이 다 떨어지기
전에는 씬이 반복되지 않고, 연속된 두 문장에 같은 씬이 오지 않는다.
각 구간은 make_dialogue.DialogueScene으로 따로 렌더한 뒤 ffmpeg concat으로
이어 붙인다.

  python3 make_monologue.py sample_dialogue.txt                    # 기본 출력
  python3 make_monologue.py sample_dialogue.txt --seed 7 -o out/monologue_sample.mp4
  python3 make_monologue.py sample_dialogue.txt --plan-only        # 배정만 확인
  python3 make_monologue.py sample_dialogue.txt stills             # 문장별 스틸 PNG
  python3 make_monologue.py --list                                 # 씬 목록
  python3 make_monologue.py sample_dialogue.txt --scenes bench,reading,window
  python3 make_monologue.py sample_dialogue.txt --intro fast       # 첫 구간만 전체 인트로,
                                                                  # 이후 구간은 씬 그려짐 4배 빠르게
  python3 make_monologue.py sample_dialogue.txt --intro skip       # 이후 구간은 리빌 없이 바로 시작

인트로(--intro): 각 구간은 씬이 그려지는 인트로(약 6초) 뒤에 말풍선이
뜬다. 첫 구간은 영상의 시작이라 전체 인트로를 그대로 두고, 두 번째
구간부터 적용한다. full(기본)=그대로, fast=리빌 4배 빠름(약 2초),
skip=리빌 없이 씬이 다 그려진 상태로 시작(약 0.5초).
"""
import argparse
import os
import random
import subprocess
import sys
import tempfile

from PIL import Image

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


# 인트로 모드 → 리빌 배율. 첫 구간은 항상 full(1.0), 이후 구간에만 적용.
INTRO_SCALES = {"full": 1.0, "fast": 0.25, "skip": 0.0}


def write_plan(path, lines, scenes, seed, hold, cps, durs=None, total=None, intro="full"):
    """계획 파일: 인덱스, 씬 id, 문장 (+ 렌더 후에는 구간 길이·총 길이)."""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# 모놀로그 계획 (seed=%d, hold=%.2f, cps=%.1f, intro=%s, 문장 %d개)\n"
                 % (seed, hold, cps, intro, len(lines)))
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
                    help="씬 배정 시드(지정하지 않으면 무작위, 사용한 시드를 출력)")
    ap.add_argument("--scenes", default=None,
                    help="배정 풀을 제한할 씬 id 목록(쉼표 구분, 예: bench,reading,window)")
    ap.add_argument("--hold", type=float, default=1.4, help="타이핑 끝 후 유지(초, 기본 1.4)")
    ap.add_argument("--cps", type=float, default=10.0, help="타이핑 속도(자/초, 기본 10)")
    ap.add_argument("--intro", default="full", choices=sorted(INTRO_SCALES),
                    help="두 번째 구간부터의 인트로: full=그대로(약 6초), "
                         "fast=리빌 4배 빠름(약 2초), skip=리빌 없음(약 0.5초). "
                         "첫 구간은 항상 full. 기본 full")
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

    seed = args.seed if args.seed is not None else random.SystemRandom().randint(0, 2 ** 31 - 1)
    assigned = assign_scenes(lines, pool, seed)
    print_assignment(lines, assigned, seed)

    dst = args.out or os.path.join(eng.OUT, "monologue.mp4")
    plan_path = plan_path_for(dst)
    os.makedirs(os.path.dirname(os.path.abspath(dst)) or ".", exist_ok=True)
    os.makedirs(eng.OUT, exist_ok=True)
    os.makedirs(eng.PREV, exist_ok=True)

    if args.plan_only:
        write_plan(plan_path, lines, assigned, seed, args.hold, args.cps, intro=args.intro)
        print("계획만 저장했습니다: %s" % plan_path)
        return

    # 문장마다 DialogueScene 1개를 만들고 구간 mp4로 렌더한다.
    # 첫 구간은 전체 인트로, 이후 구간은 --intro 배율을 적용한다.
    rest_scale = INTRO_SCALES[args.intro]
    durs = []
    seg_paths = []
    tmpdir = tempfile.mkdtemp(prefix="monologue_", dir=eng.OUT)
    try:
        for i, (sid, s) in enumerate(zip(assigned, lines)):
            scene = eng.load_scene(sid)
            scale = 1.0 if i == 0 else rest_scale
            sc = DialogueScene(scene, [s], hold=args.hold, cps=args.cps,
                               reveal_scale=scale)
            durs.append(sc.dur)
            if mode == "stills":
                # 말풍선 문구가 다 뜬 시점의 스틸 1장
                t = sc.segs[0]["t_type1"] + min(0.7, args.hold * 0.5)
                t = min(t, sc.dur - 1.0)
                pth = os.path.join(eng.PREV, "monologue_%02d_%s.png" % (i, sid))
                Image.fromarray(sc.render(t)).save(pth)
                print("wrote %s  (%.2fs, t=%.2f)" % (pth, sc.dur, t))
                continue
            seg_path = os.path.join(tmpdir, "seg_%02d.mp4" % i)
            print("구간 [%d/%d] scene=%s dur=%.2fs → %s"
                  % (i + 1, len(lines), sid, sc.dur, seg_path))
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
        write_plan(plan_path, lines, assigned, seed, args.hold, args.cps,
                   durs=durs, total=sum(durs), intro=args.intro)
        print("스틸 %d장 완료, 계획: %s" % (len(lines), plan_path))
        return

    total = sum(durs)
    print("구간 %d개 합치는 중... (총 %.2fs)" % (len(seg_paths), total))
    if not concat_segments(seg_paths, dst):
        sys.exit("이어 붙이기 실패: %s" % dst)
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

    write_plan(plan_path, lines, assigned, seed, args.hold, args.cps,
               durs=durs, total=total, intro=args.intro)
    # 마지막 구간 포스터 1장 (마지막 구간과 같은 인트로 배율로)
    scene = eng.load_scene(assigned[-1])
    last_scale = 1.0 if len(lines) == 1 else rest_scale
    sc = DialogueScene(scene, [lines[-1]], hold=args.hold, cps=args.cps,
                       reveal_scale=last_scale)
    poster_t = min(sc.segs[0]["t_type1"] + min(0.7, args.hold * 0.5), sc.dur - 1.0)
    poster_path = os.path.splitext(dst)[0] + "_poster.png"
    Image.fromarray(sc.render(poster_t)).save(poster_path)
    print("done %s  (총 %.2fs, 구간 %d개)" % (dst, total, len(lines)))
    print("계획: %s" % plan_path)
    print("포스터: %s" % poster_path)


if __name__ == "__main__":
    main()
