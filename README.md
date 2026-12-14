# 목탄 만화풍 모션그래픽 — 씬 선택형 생성기

모노톤 목탄(숯) 질감 위에 만화 문법으로 그린 절차적 렌더. 굵은 윤곽선·의상 볼륨·진한
머리 뭉치·단색 그림자에 워블/끊김 스트로크와 해칭을 유지하고, 사람·소품·배경·문구를
전부 코드로 그려 ffmpeg로 mp4 인코딩한다(이미지 생성 모델 미사용).

그림 엔진은 공용으로 한 벌만 있고, **장면(씬)은 `scene_*.py` 모듈로 추가**한다.
사용자는 `--scene`으로 씬을 골라 단독 컷이든 대사 시퀀스든 같은 방식으로 만든다.
**독백 모드(`make_monologue.py`)**는 txt의 문장마다 다른 씬을 배정해 하나의
모놀로그 영상으로 이어 붙인다. 씬은 현재 **120개**다(12개 카테고리 × 10개).

## 구성 관계

```
engine.py  ← 그림 엔진 (스트로크·해칭·레이어·질감·후처리·인코딩 + 씬 발견)
   │
   ├─ gen_scenes.py + pose_lib.py      씬 117개 생성기 (SPEC → scene_*.py)
   ├─ detail_lib.py + detailed_*.py   세밀 목탄화 공용 헬퍼·씬별 빌더
   ├─ scene_bench.py / scene_reading.py / scene_guitar.py
   │                                  직접 작성한 원본 3개 씬
   ├─ scene_<id>.py × 120             씬 모듈 (SCENES_100.md에 전체 목록)
   │
   ├─ make_motion.py    단독 컷 CLI   → out/charcoal_<씬>.mp4 + <씬> 포스터
   ├─ make_dialogue.py  대사 시퀀스 CLI → out/dialogue_<씬>.mp4
   └─ make_monologue.py 독백 CLI      → out/monologue.mp4 (+ 계획·포스터)
```

- 씬 모듈은 "무엇을 그릴까"(지오메트리·레이어·모션·문구·출력 파일명)만 정의하고,
  "어떻게 그릴까"(스트로크·해칭·질감·합성·인코딩)는 engine.py가 담당한다.
- `make_dialogue.py`는 실행마다 `씬.build_scene()`을 새로 호출해 모든 프레임을 자체
  렌더한다. make_motion이 미리 만든 mp4는 입력이 아니므로 **make_motion 실행 없이
  바로** `make_dialogue.py`를 돌릴 수 있다.
- 씬 합성 순서는 씬의 `ORDER` 튜플 한 곳에 정의되어 make_motion(단독 컷)과
  make_dialogue(대사 시퀀스)가 같은 순서를 공유한다.
- **생성된 씬 파일(`scene_*.py`, 4번 이후)은 직접 고치지 않는다.** `gen_scenes.py`의
  SPEC, `pose_lib.py`, `detailed_*.py`/`detail_lib.py`를 고친 뒤
  `python3 gen_scenes.py`로 다시 만든다. 직접 작성한 1~3번 씬(bench/reading/guitar)
  만 예외다.

## 씬 목록

120개 씬, 12개 카테고리 × 10개. 전체 목록과 설명은 `SCENES_100.md`에 있다.

| 카테고리 | 번호 | 내용 |
|---|---|---|
| A. 사색·휴식 | 1–10 | bench, reading, guitar, window, coffee, hammock, fireplace, rooftop, library, meditation |
| B. 일상·집 | 11–20 | morning_bed, kitchen, cooking, balcony, desk_home, sewing, laundry, plant, mirror, diary |
| C. 자연·산·들 | 21–30 | mountain, forest, meadow, stream, waterfall, hill, tree_shade, camping, sunrise, sunset |
| D. 물·바다·하늘 | 31–40 | beach, pier, boat, fishing, rain, snow, puddle, lighthouse, lake, starry |
| E. 도시·이동 | 41–50 | subway, bus, station, street, bicycle, walk, bridge, market, bookstore, street_cafe |
| F. 계절·날씨 | 51–60 | cherry, summer_shade, autumn_leaves, winter_coat, fog, wind, rainbow, moon, firefly, frost |
| G. 일·창작 | 61–70 | piano, violin, paint, write, photo, dance, sing, craft, code, garden_work |
| H. 몸·운동·건강 | 71–80 | running, yoga, swim, stretch, hike, skateboard, taiji, nap, walk_dog, jump |
| I. 사람·관계 | 81–90 | phone, letter, gift, party, album, friend_wait, goodbye, reunion, frame, cat |
| J. 마음·상상 | 91–100 | dream, balloon, kite, paper_plane, lantern, shooting_star, clock, door, crossroads, homecoming |
| K. 음악·연습 | 101–110 | metronome, sheet_music, string_change, headphones, recording, humming, rhythm_tap, guitar_case, tuning, stage |
| L. 여정·길 | 111–120 | train_window, map, signpost, backpack, harbor_wait, rest_stop, night_train, compass, tunnel_exit, summit_flag |

```bash
python3 make_monologue.py --list     # 씬 120개 목록 (id + 설명)
python3 make_motion.py --list        # 같은 목록
```

## 사용법

```bash
python3 make_motion.py --list                            # 씬 목록
python3 make_motion.py stills 5.2 7.2 9.5 12.2           # 기본 씬(bench) 미리보기 PNG
python3 make_motion.py render                            # out/charcoal_bench.mp4 (약 5~8분)
python3 make_motion.py --scene reading render            # out/charcoal_reading.mp4
python3 make_motion.py --scene reading stills 2.0 9.3    # 지정 씬 미리보기
```

## 대사 시퀀스 (`make_dialogue.py`)

txt의 비어있지 않은 줄 1줄 = 생각풍선 1개. 꼬리 팝 → 구름 팝 → 타이핑 → hold →
페이드아웃을 줄 수만큼 반복한다. 화면·질감·인물 모션은 선택한 씬을 재사용한다.

```bash
python3 make_dialogue.py sample_dialogue.txt                  # bench 씬 + 대사
python3 make_dialogue.py --scene reading sample_dialogue.txt  # reading 씬 + 대사
python3 make_dialogue.py sample_dialogue.txt stills 8 12 20   # preview/dt*.png 미리보기
python3 make_dialogue.py my.txt --scene reading -o out/x.mp4 --cps 12 --hold 1.2
```

| 옵션 | 기본 | 뜻 |
|---|---|---|
| `--scene` | `bench` | 씬 id (`scene_<id>.py`) |
| `--cps` | 10 | 타이핑 속도(자/초) |
| `--hold` | 1.4 | 타이핑 끝 후 유지(초) |
| `--reveal-scale` | 1.0 | 씬 그려짐(리빌) 속도 배율 (0.25면 4배 빠름, 0이면 리빌 없음) |
| `-o` | `out/dialogue_<씬>.mp4` | 출력 경로 |
| `--poster-t` | 마지막 줄 hold 중간 | 포스터 시각(초) |

출력 mp4·포스터는 `dialogue_<씬>.mp4`·`dialogue_<씬>_poster.png`로 씬별로 구분 저장된다.
긴 줄은 풍선 안에서 자동 줄바꿈하고, 3줄을 넘으면 폰트를 64→22까지 줄여 맞춘다.
풍선 크기(`BUBBLE_RX/RY`)는 씬 값에서 파생되므로 씬마다 자동으로 맞는다.

## 독백 모드 (`make_monologue.py`)

txt의 비어있지 않은 줄 1줄 = 문장 1개 = 구간 1개. 각 문장에 120개 씬 중 하나를
**무작위로 배정**해 이어 붙인 모놀로그 mp4를 만든다. 배정은 덱을 섞어 뽑는 방식이라
풀이 다 떨어지기 전에는 씬이 반복되지 않고, 연속된 두 문장에 같은 씬이 오지 않는다.
각 구간은 `make_dialogue.DialogueScene`으로 따로 렌더한 뒤 ffmpeg concat으로 잇는다.

```bash
python3 make_monologue.py 내글.txt -o out/내영상.mp4
python3 make_monologue.py 내글.txt --seed 7 -o out/내영상.mp4
python3 make_monologue.py 내글.txt --plan-only        # 배정만 확인하고 렌더 안 함
python3 make_monologue.py 내글.txt stills             # 문장별 스틸 PNG (preview/)
python3 make_monologue.py --list                      # 씬 목록
python3 make_monologue.py 내글.txt --scenes bench,reading,window   # 배정 풀 제한
```

| 옵션 | 기본 | 뜻 |
|---|---|---|
| `-o` | `out/monologue.mp4` | 출력 mp4 경로 |
| `--seed` | 현재 시각(초 단위 epoch) | 씬 배정 시드. 같은 시드면 같은 배정. 지정 안 하면 현재 시각을 시드로 쓰고, 쓴 시드를 출력한다 |
| `--scenes` | 120개 전체 | 배정 풀을 제한할 씬 id 목록(쉼표 구분) |
| `--hold` | 1.4 | 타이핑 끝 후 유지(초). **글 읽을 시간이라 줄이지 않는다** |
| `--cps` | 10 | 타이핑 속도(자/초) |
| `--intro` | `full` | 모든 구간의 인트로(첫 구간 포함). 아래 참조 |
| `--title` | 없음 | 시작 카드에 표기할 대화 제목(없으면 제목 없이 시작 카드만) |
| `--no-bookends` | — | 시작·종료 카드를 넣지 않고 구간만 이어 붙인다 |
| `--music` | 없음 | 배경 음악 파일(.wav 등 ffmpeg이 읽는 오디오). 아래 참조 |
| `--music-fade` | 1.0 | 음악 fade in/out 길이(초) |
| `--plan-only` | — | 씬 배정만 출력하고 계획 파일을 쓴 뒤 렌더하지 않고 종료 |

### 인트로 (`--intro`)

각 구간은 씬이 그려지는 인트로(약 6초) 뒤에 말풍선이 뜬다. 선택한 모드는 첫 구간을
포함해 **모든 구간**에 적용한다.

| 모드 | 동작 | 구간당 길이 |
|---|---|---|
| `full` (기본) | 그대로 | 인트로 약 6초 |
| `fast` | 리빌 20배 빠름 | 인트로 약 0.8초, full보다 구간당 약 1초 단축 |
| `skip` | 리빌 없이 씬이 다 그려진 상태로 시작 | 인트로 약 0.5초 |

단축이 필요하면 hold(머무는 시간)가 아니라 **생성되는 시간(인트로 리빌)**에서
줄인다. hold는 글을 읽을 시간이라 1.4초로 둔다.

### 시작·종료 카드

mp4 앞뒤에 일관된 표지·맺음 장면을 붙인다. **시작 카드 2.5초 + 종료 카드 2.0초**
(영상 길이에 더해진다). 시작은 0.6초 fade in, 종료는 0.6초 fade out.

- **시작 카드**: 종이 + 이중 액자 + 해 + `--title` 제목 + 가름줄·점 3개.
  제목을 주지 않으면 제목 없이 표지만 나온다.
- **종료 카드**: 같은 액자에 지는 해 + 지평선 + 작은 나무 + 새 2마리. **글자 없음.**
- `--no-bookends`로 끌 수 있다. stills·plan-only에서는 카드가 붙지 않는다.

### 배경 음악 (`--music`)

```bash
python3 make_monologue.py 내글.txt --music bgm.wav -o out/내영상.mp4
```

- 음악이 영상보다 **짧으면 반복**하고, **길면 영상 길이에 맞게 자른다**.
- 시작과 끝에 **fade in / fade out**을 적용한다 (기본 1초, `--music-fade`로 조절).
- mp4 모드에서만 적용되고, stills·plan-only에서는 무시된다.
- `.wav` 말고도 mp3 등 ffmpeg이 읽는 오디오 파일이면 된다.

### 계획 파일·포스터

- 출력 mp4 옆에 계획 파일을 쓴다 (`out/x.mp4` → `out/x_plan.txt`).
  시드·hold·cps·인트로·제목·카드·음악, 문장별 씬과 구간 길이, 총 길이가 기록된다.
- 마지막 구간 포스터 1장도 함께 저장한다 (`out/x_poster.png`).

### 예시

`monologue_user.txt` 3문장(배움을 이어간다. / 모든가치가 복리이기에. /
조급해지지말자.)을 `--intro fast --seed 1903030340 --title "맨날다짐"`으로
만든 영상은 총 21.23초: 시작 카드 2.5초 + shooting_star 5.51초 + street 5.81초 +
wind 5.41초 + 종료 카드 2.0초.

## 씬 추가하기

`scene_<id>.py` 파일 하나를 만들면 `--list`와 `--scene <id>`에 자동으로 잡힌다.
파일명의 `<id>`가 곧 선택자다. 생성 씬은 `gen_scenes.py`의 SPEC에 추가해
`python3 gen_scenes.py`로 만드는 것이 원칙이다.

필수 계약(engine.py 모듈 독스트링과 동일):

| 심볼 | 뜻 |
|---|---|
| `DESC` | `--list` 표시용 설명 |
| `DUR`, `OUT_MP4`, `POSTER_PNG`, `POSTER_T` | 길이(초), 단독 컷 출력 파일명, 포스터 시각 |
| `BUBBLE_C`, `BUBBLE_RX`, `BUBBLE_RY`, `TRAILS` | 생각풍선 중심·반경·꼬리 위치 |
| `TYPING_T0`, `TYPING_T1` | 단독 컷 문구 타이핑 시작·종료 시각 |
| `TEXT_LINES`, `TEXT_SIZE`, `TEXT_DY` | 단독 컷 문구(줄 수 무관), 폰트 크기, 줄별 y 오프셋 |
| `build_scene()` | `{"이름": Layer, ...}` 레이어 사전 (마지막에 `prep()` 호출) |
| `ORDER` | 합성 순서 튜플 `(("bg", None), ("legs", legs_bob), ...)` — 이동 함수 없는 레이어는 `None` |

공용으로 제공되는 것(engine에서 import): `stroke`/`hatch`/`fill_ink`/`catmull`/`blob`/
`ellipse_poly`/`Layer`/`smoothstep` 등 드로잉 유틸과 `trail_pop(i, t0)`/`cloud_pop(t0)`
말풍선 팝 모션, 타이핑 상수(`TRAIL_T0` `TRAIL_GAP` `T_CLOUD` `T_TYPE_DELAY` `T_FADE`).
세밀 목탄화 빌더는 `detail_lib.py`의 공용 헬퍼(하늘·별·달·파도·바위·빔·후면 인물·
나무·벤치 등)를 쓴다.

레이어 이름 규칙: 생각풍선은 `trail0..N-1`(개수 = `len(TRAILS)`)과 `cloud` 고정이고,
그 외 이름은 씬 자유 — `ORDER`에 쓴 이름만 `build_scene()` 결과에 있으면 된다.

### 씬 수정이 세 CLI에 반영되는 범위

| 수정 대상 | 단독 컷 | 대사 시퀀스 | 독백 |
|---|---|---|---|
| 지오메트리·선·채움·색·해칭·배경 소품 | 자동 | 자동 | 자동 |
| 말풍선 위치·크기(`BUBBLE_*`, `TRAILS`) | 자동 | 자동 — 텍스트 폭/줄바꿈 한계도 파생 | 자동 |
| 리빌 타이밍(`reveal=(시작, 끝)`) | 자동 | 자동 — 첫 말풍선 시각이 마지막 리빌 종료 + 0.5s로 유도됨 | 자동 |
| `ORDER`(합성 순서·이동 함수) | 자동 | 자동 | 자동 |
| 종이 질감·비네팅·그레인·먼지(engine) | 자동 | 자동 | 자동 |
| 호흡 시작 시각(5.6s, `person_bob` 등 씬 내부) | 하드코딩 | 동일 — 리빌을 크게 늘렸다면 함께 수정 | 동일 |

## 산출물

| 파일 | 내용 |
|---|---|
| `out/charcoal_bench.mp4` | bench 단독 컷 · 1920×1080 · 30fps · 13.8초 · h264(crf21) · 무음 |
| `out/charcoal_reading.mp4` | reading 단독 컷 · 동일 사양 |
| `out/charcoal_guitar.mp4` | guitar 단독 컷 · 동일 사양 |
| `out/poster.png` / `out/reading_poster.png` | 씬별 대표 정지컷(t=12.2s) |
| `out/dialogue_<씬>.mp4` + `out/dialogue_<씬>_poster.png` | 대사 시퀀스 결과 |
| `out/monologue.mp4` + `out/monologue_plan.txt` + `out/monologue_poster.png` | 독백 결과 (시작·종료 카드 포함 시 길이에 +4.5초) |
| `preview/` | 제작 중 확인용 스틸(`t*.png` 단독, `dt*.png` 대사, `monologue_*.png` 독백) |

`out/`·`preview/`는 `.gitignore` 대상(재생성 가능 산출물)이다 — 위 명령으로 다시 만든다.

## 구성

- **공용(engine.py)**: 종이 섬유(mottle) 베이스 → 목탄 스트로크(다중 패스 + 워블 + 끊김) →
  해칭·단색 채움(`fill_ink`) → 비네팅 → 프레임 그레인(반해상도, 2프레임 주기) → 먼지 →
  페이드 인/아웃. 말풍선 팝(오버슈트 + 부유)과 타이핑 커서도 공용.
- **bench 씬**: 지평선 + 바닥 해칭 + 낙엽 + 잔디 + 먼 나무·덤불 + 멀리 나는 새 / 벤치 /
  인물(다리·몸통·머리·팔, 만화식 볼륨·프로파일 얼굴·감은 눈). 리빌은 0.7s 배경 →
  1.9s 벤치 → 3.0s 다리 → 3.5s 몸통 → 4.2s 머리 → 4.8s 팔 순.
- **reading 씬**: 언덕 풀밭 + 멀리 나무 / 무릎 세운 다리·숙인 상체·감은 눈·펼친 책 레이어.
  리빌은 0.7s 배경 → 1.8s 다리 → 2.5s 몸통 → 3.2s 머리 → 3.8s 팔 → 4.0s 책 순.
- **guitar 씬**: 바닥 + 뮤직 스탠드 / 스툴에 앉은 다리·상체·머리 / 몸통·넥·사운드홀·6현을
  로컬 좌표(넥이 -y)로 그린 뒤 `G_ANG`(-40°) 회전해 눕힌 클래식 기타 / 넥을 짚는 왼팔·
  스트럼하는 오른팔. 리빌은 0.7s 배경 → 1.4s 스탠드 → 1.8s 스툴 → 2.6s 다리 → 3.3s 몸통
  → 4.0s 머리 → 4.4s 기타 → 4.9s 왼팔 → 5.0s 오른팔 순. 생각풍선은 우상단(넥과 안 겹침).

폰트는 NanumSquareB(`/usr/share/fonts/truetype/nanum/NanumSquareB.ttf`).
레이어별 `gain`은 잉크 진하기, `blur`는 목탄 번짐 정도다.

## 히스토리 메모

2026-10 이전은 단일 스크립트(`make_motion.py` 벤치 씬)였고, `make_motion2.py`(풀밭
독서)가 변형으로 추가되었다가 위 구조로 개편되었다. 개편 커밋은 구 단일 스크립트와
프레임 바이트 일치(parity)를 검증 후 진행했다: bench/reading 단독 컷 + 대사 bench
시퀀스에서 시점별 픽셀 완전 동일. 구 스크립트 원문은 개편 커밋 이전 히스토리
(0f3efc9)에 있다.

2026-12-10~11: 씬을 100개로 확장하고 세밀 목탄화로 다시 그렸다(`gen_scenes.py` +
`pose_lib.py` + `detail_lib.py`/`detailed_*.py`). 독백 모드(`make_monologue.py`)를
추가했다: 문장마다 다른 씬 배정, 인트로 단축(fast/skip), 시작·종료 카드, 배경 음악.

2026-12-14: 음악·연습 카테고리(K, 101~110번)를 추가했다: 메트로놈·악보·줄 갈기·
헤드폰·녹음·콧노래·박자·기타 케이스·조율·무대.

2026-12-14: 여정·길 카테고리(L, 111~120번)를 추가했다: 기차 창·지도·이정표·
배낭·항구·휴게소·밤 기차·나침반·터널·정상 깃발.
