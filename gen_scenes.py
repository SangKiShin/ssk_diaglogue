#!/usr/bin/env python3
"""97개 씬 생성기 — SCENES_100.md 4~100번.

pose_lib.py의 공용 템플릿 + 아래 SPEC 표에서 scene_<id>.py를 만든다.
씬 파일을 손으로 97개 쓰지 않는다. 바꾸려면 SPEC이나 pose_lib.py를 고치고
이 스크립트를 다시 돌린다. 기존 3개(bench/reading/guitar)는 건드리지 않는다.

사용법: python3 gen_scenes.py
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# (id, family, prop, bg, arm, handprop, side, desc, line1, line2, custom)
# side: right=인물 우측·말풍선 좌측, left=인물 좌측·말풍선 우측,
#       center=인물 중앙·말풍선 좌상단, lie=누운 인물·말풍선 우상단
# custom: 11~20번 맞춤 빌더 이름(pose_lib.CUSTOM_BUILDERS 키). 없으면 None.
#         맞춤 씬은 family/prop/bg/arm/handprop/side를 쓰지 않고
#         CUSTOM_BUBBLE의 말풍선·머리 위치를 쓴다.
SPEC = [
    ("window", "sit", "chair", "window", "rest", "none", "right", "창가에 앉아 비 내리는 창밖을 보는 사람", "빗방울이 창을 흐른다", "오늘은 서두르지 않는다"),
    ("coffee", "sit", "table", "room", "forward", "cup", "left", "카페 테이블에 커피 컵을 쥔 사람", "커피 한 모금이", "오후를 천천히 만든다"),
    ("hammock", "lie", "hammock", "field", "lie", "none", "lie", "해먹에 누워 하늘을 보는 사람", "해먹이 살랑 흔들린다", "구름이 천천히 지나간다"),
    ("fireplace", "sit", "fireplace", "room", "rest", "none", "right", "벽난로 앞 안락의자에 앉아 불을 보는 사람", "불꽃이 조용히 타오른다", "몸이 먼저 따뜻해진다"),
    ("rooftop", "stand", "railing", "night_city", "down", "none", "left", "옥상 난간에 기대어 야경을 보는 사람", "도시의 불빛이 반짝인다", "오늘 하루도 잘 지나갔다"),
    ("library", "sit", "table", "room", "forward", "book", "right", "도서관 책상 위 책더미 사이에서 읽는 사람", "책장 사이로 햇살이 든다", "조용한 시간이 좋다"),
    ("meditation", "lotus", "none", "field", "rest", "none", "center", "바닥에 앉아 눈을 감고 명상하는 사람", "숨을 들이쉬고 내쉰다", "마음이 조금 가벼워진다"),
    ("morning_bed", "sit", "bed", "room", "up", "none", "right", "침대 끝에 앉아 기지개를 켜는 사람", "아침 햇살이 눈을 깨운다", "오늘도 일어나 볼까", "morning_bed"),
    ("kitchen", "sit", "table", "room", "forward", "cup", "left", "부엌에서 주전자에 차를 우리는 사람", "차 향기가 부엌에 퍼진다", "따뜻한 한 잔이면 된다", "kitchen"),
    ("cooking", "stand", "table", "room", "forward", "pot", "left", "앞치마를 두르고 냄비를 젓는 사람", "냄비에서 김이 오른다", "오늘 저녁은 내가 만든다", "cooking"),
    ("balcony", "stand", "plant", "city", "forward", "none", "right", "베란다에서 화분에 물을 주는 사람", "화분에 물을 준다", "초록이 조금 자랐다", "balcony"),
    ("desk_home", "sit", "desk", "room", "forward", "laptop", "right", "책상에서 노트북 앞에 앉은 사람", "키보드 소리가 조용하다", "할 일은 하나씩 해내자", "desk_home"),
    ("sewing", "sit", "table", "room", "forward", "none", "left", "의자에 앉아 천을 꿰매는 사람", "바늘이 천을 오간다", "손끝이 기억을 꿰맨다", "sewing"),
    ("laundry", "stand", "laundry", "field", "up", "none", "center", "빨랫줄에 옷을 거는 사람", "빨래가 바람에 펄럭인다", "햇살 냄새가 난다", "laundry"),
    ("plant", "sit_knee", "plant", "field", "forward", "none", "center", "무릎 꿇고 화분을 가꾸는 사람", "흙을 만지면 마음이 편안해", "새 잎이 돋아났다", "plant"),
    ("mirror", "stand", "none", "room", "up", "none", "right", "거울 앞에 서서 머리를 빗는 사람", "거울 속 내가 웃는다", "오늘도 괜찮아 보인다", "mirror"),
    ("diary", "sit", "bed", "room", "forward", "diary", "left", "침대 옆 스탠드 불빛 아래 일기를 쓰는 사람", "오늘 하루를 적어 둔다", "내일은 또 다른 하루", "diary"),
    ("mountain", "sit", "rock", "field", "rest", "none", "right", "산정 바위 위에 앉아 능선을 보는 사람", "능선이 겹겹이 이어진다", "올라오길 잘했다", "mountain"),
    ("forest", "stand", "tree", "forest", "down", "none", "center", "나무 사이를 서서 올려다보는 사람", "나뭇잎 사이로 빛이 든다", "숲은 조용히 숨 쉰다", "forest"),
    ("meadow", "lie", "none", "field", "lie", "none", "lie", "풀밭에 누워 하늘을 보는 사람", "풀 냄새가 코끝에 닿는다", "구름이 천천히 흘러간다", "meadow"),
    ("stream", "sit_knee", "none", "water", "forward", "none", "center", "개울가 바위에 앉아 발을 담그는 사람", "물소리가 졸졸 흐른다", "발끝이 시원하다", "stream"),
    ("waterfall", "sit", "rock", "water", "rest", "none", "left", "폭포 앞 바위에 앉은 사람", "폭포 소리가 몸을 감싼다", "마음이 깨끗해진다", "waterfall"),
    ("hill", "stand", "none", "field", "down", "none", "center", "언덕 위에 서서 바람을 맞는 사람", "바람이 머리카락을 흔든다", "저 멀리까지 보인다", "hill"),
    ("tree_shade", "sit", "tree", "field", "rest", "none", "right", "큰 나무 아래 앉아 쉬는 사람", "나무 그늘이 시원하다", "잠시 쉬어 가는 길이다", "tree_shade"),
    ("camping", "sit", "fire", "night", "rest", "none", "left", "텐트 앞 모닥불을 보는 사람", "모닥불이 타닥거린다", "밤하늘에 별이 뜬다", "camping"),
    ("sunrise", "stand", "none", "field", "up", "none", "center", "동틀 때 산 위에서 해를 보는 사람", "해가 천천히 올라온다", "새 하루가 시작된다", "sunrise"),
    ("sunset", "stand", "none", "field", "down", "none", "left", "들판에 서서 노을을 보는 사람", "노을이 들판을 물들인다", "하루가 저물어 간다", "sunset"),
    ("beach", "sit", "rock", "water", "rest", "none", "right", "모래에 앉아 파도를 보는 사람", "파도가 모래를 쓸어간다", "바다는 늘 그 자리다", "beach"),
    ("pier", "sit", "bench", "water", "rest", "none", "left", "부두 끝에 앉아 다리를 흔드는 사람", "부두 아래 물이 찰랑인다", "저 멀리 배가 떠간다", "pier"),
    ("boat", "sit", "boat", "water", "forward", "none", "center", "작은 배에 앉아 노를 젓는 사람", "노를 저으면 물이 갈라진다", "어디로든 흘러가 보자", "boat"),
    ("fishing", "sit_knee", "none", "water", "forward", "fishing", "center", "강가에서 낚싯대를 든 사람", "낚싯줄이 물에 잠긴다", "기다림도 낚시의 일부다", "fishing"),
    ("rain", "stand", "none", "field", "forward", "umbrella", "center", "우산을 쓰고 서 있는 사람", "빗방울이 우산을 두드린다", "비는 곧 그칠 것이다", "rain"),
    ("snow", "stand", "snowman", "field", "down", "none", "left", "눈 내리는 거리에 서 있는 사람", "눈이 조용히 쌓인다", "세상이 하얗게 덮인다", "snow"),
    ("puddle", "stand", "none", "water", "down", "none", "center", "웅덩이에 비친 하늘을 보는 사람", "웅덩이에 하늘이 담겼다", "작은 하늘이 반짝인다", "puddle"),
    ("lighthouse", "stand", "lighthouse", "water", "down", "none", "right", "등대 아래 바위에 앉은 사람", "등대 빛이 바다를 비춘다", "길은 늘 저기에 있다", "lighthouse"),
    ("lake", "sit_knee", "none", "water", "forward", "none", "center", "호숫가에서 돌을 던지는 사람", "돌이 물결을 만든다", "파문이 멀리 퍼진다", "lake"),
    ("starry", "lie", "none", "night", "lie", "none", "lie", "들판에 누워 별을 보는 사람", "별이 하늘에 가득하다", "우주는 생각보다 가깝다", "starry"),
    ("subway", "sit", "bench", "room", "rest", "none", "right", "전철 의자에 앉은 사람", "전철이 터널을 지난다", "창밖은 어둡고 조용하다", "subway"),
    ("bus", "sit", "chair", "room", "forward", "none", "left", "버스 창가 자리에 앉은 사람", "버스 창밖 풍경이 흐른다", "내리는 곳은 아직 멀다", "bus"),
    ("station", "sit", "bench", "room", "rest", "none", "center", "플랫폼 벤치에 앉아 기차를 기다리는 사람", "기차 소리가 멀리 들린다", "곧 떠날 시간이다", "station"),
    ("street", "stand", "none", "city", "down", "none", "left", "횡단보도 앞에 서 있는 사람", "신호가 바뀌기를 기다린다", "거리에는 사람들이 흐른다", "street"),
    ("bicycle", "walk", "bicycle", "field", "forward", "none", "center", "자전거를 타는 사람", "바람이 얼굴을 스친다", "페달을 밟을수록 멀어진다", "bicycle"),
    ("walk", "walk", "none", "city", "down", "none", "center", "골목길을 걷는 사람", "골목길이 조용하다", "걷다 보면 생각이 정리돼", "walk"),
    ("bridge", "stand", "none", "water", "forward", "none", "left", "다리 난간에 기대어 강을 보는 사람", "강물이 다리 아래 흐른다", "흐르는 것은 멈추지 않아", "bridge"),
    ("market", "stand", "none", "city", "forward", "none", "right", "시장 가판대 앞에 선 사람", "시장이 소리와 냄새로 가득", "오늘 장은 뭘 살까", "market"),
    ("bookstore", "stand", "none", "room", "forward", "book", "left", "책장 앞에서 책을 고르는 사람", "책장에는 세상이 가득하다", "오늘은 어떤 책을 고를까", "bookstore"),
    ("street_cafe", "sit", "table", "city", "forward", "cup", "right", "노천 테이블에 앉은 사람", "거리의 소리가 멀어진다", "커피 한 잔의 여유", "street_cafe"),
    ("cherry", "sit", "tree", "field", "rest", "none", "right", "벚꽃 나무 아래 앉은 사람", "벚꽃잎이 흩날린다", "봄은 짧고 아름답다", "cherry"),
    ("summer_shade", "sit", "chair", "room", "forward", "none", "left", "처마 밑에 앉아 부채를 부치는 사람", "부채 바람이 시원하다", "여름 오후는 느리다", "summer_shade"),
    ("autumn_leaves", "sit", "bench", "field", "rest", "none", "right", "낙엽 쌓인 벤치에 앉은 사람", "낙엽이 발밑에서 바스락", "가을이 깊어진다", "autumn_leaves"),
    ("winter_coat", "sit", "bench", "field", "rest", "none", "left", "코트를 입고 눈 오는 벤치에 앉은 사람", "눈이 코트 위에 쌓인다", "추워도 마음은 따뜻하다", "winter_coat"),
    ("fog", "stand", "none", "field", "down", "none", "center", "안개 낀 들판에 서 있는 사람", "안개가 세상을 감싼다", "앞이 안 보여도 괜찮아", "fog"),
    ("wind", "stand", "none", "field", "down", "none", "left", "바람에 코트가 날리는 언덕에 선 사람", "바람이 세게 분다", "그래도 서 있을 수 있다", "wind"),
    ("rainbow", "stand", "none", "field", "up", "none", "center", "비 갠 들판에서 무지개를 보는 사람", "무지개가 하늘에 걸렸다", "비 온 뒤에는 꼭 무지개", "rainbow"),
    ("moon", "stand", "none", "night", "down", "none", "right", "달빛 아래 서 있는 사람", "달빛이 길을 비춘다", "밤은 생각보다 밝다", "moon"),
    ("firefly", "lie", "none", "night", "lie", "none", "lie", "여름밤 풀밭에서 반딧불을 보는 사람", "반딧불이 깜빡인다", "작은 빛들이 춤춘다", "firefly"),
    ("frost", "sit", "chair", "room", "rest", "none", "left", "서리 낀 창가에 앉은 사람", "창에 서리가 앉았다", "밖은 춥고 안은 따뜻해", "frost"),
    ("piano", "sit", "piano", "room", "forward", "none", "right", "피아노 앞에 앉아 건반을 누르는 사람", "건반 위로 손이 흐른다", "멜로디가 방을 채운다", "piano"),
    ("violin", "sit", "none", "room", "forward", "violin", "left", "바이올린을 켜는 사람", "활이 현을 스친다", "소리가 가슴에 닿는다", "violin"),
    ("paint", "stand", "easel", "room", "forward", "none", "right", "이젤 앞 캔버스를 그리는 사람", "붓이 캔버스 위를 간다", "색이 하나씩 채워진다", "paint"),
    ("write", "sit", "table", "room", "forward", "notebook", "left", "노트에 글을 쓰는 사람", "펜 끝에서 문장이 태어나", "쓰다 보면 마음이 보인다", "write"),
    ("photo", "stand", "none", "field", "forward", "camera", "center", "카메라를 들고 찍는 사람", "셔터 소리가 찰칵 난다", "이 순간을 담아 둔다", "photo"),
    ("dance", "walk", "none", "room", "up", "none", "center", "방에서 춤추는 사람", "음악에 몸을 맡긴다", "발이 먼저 움직인다", "dance"),
    ("sing", "stand", "none", "room", "forward", "mic", "right", "마이크 앞에 서서 노래하는 사람", "목소리가 방을 채운다", "노래는 마음을 전한다", "sing"),
    ("craft", "sit", "table", "room", "forward", "pot", "left", "작업대에서 도자기를 빚는 사람", "손끝에서 흙이 모양을 갖춰", "천천히 빚는 맛이 있다", "craft"),
    ("code", "sit", "desk", "room", "forward", "laptop", "right", "밤에 모니터 앞에 앉은 사람", "화면 속 글자가 반짝인다", "밤이 깊어간다", "code"),
    ("garden_work", "stand", "plant", "field", "forward", "none", "left", "삽을 들고 땅을 파는 사람", "삽이 땅을 파고든다", "땀방울이 떨어진다", "garden_work"),
    ("running", "walk", "none", "field", "down", "none", "center", "아침 공원을 달리는 사람", "숨이 차오른다", "달릴수록 가벼워진다", "running"),
    ("yoga", "sit_knee", "none", "field", "rest", "none", "center", "매트 위 요가 자세를 취한 사람", "몸이 천천히 늘어난다", "숨과 함께 고요해진다", "yoga"),
    ("swim", "sit", "bench", "water", "rest", "none", "right", "수영장 가장자리에 앉은 사람", "물결이 발끝을 간질인다", "물속은 조용하다", "swim"),
    ("stretch", "sit", "bench", "field", "up", "none", "left", "벤치에서 스트레칭하는 사람", "몸을 쭉 늘인다", "뻐근함이 풀린다", "stretch"),
    ("hike", "walk", "none", "field", "forward", "none", "center", "등산로에서 지팡이를 짚은 사람", "한 걸음씩 오르면 된다", "정상까지 조금 남았다", "hike"),
    ("skateboard", "walk", "none", "city", "down", "none", "center", "보드 위에 선 사람", "바람이 얼굴을 스친다", "균형이 잡히는 순간", "skateboard"),
    ("taiji", "stand", "none", "field", "forward", "none", "center", "공원에서 태극권을 하는 사람", "팔이 천천히 원을 그린다", "움직임 속에 고요가 있다", "taiji"),
    ("nap", "lie", "sofa", "room", "lie", "none", "lie", "소파에 누워 낮잠을 자는 사람", "눈꺼풀이 무거워진다", "잠깐만 눈을 붙인다", "nap"),
    ("walk_dog", "walk", "dog", "field", "forward", "none", "center", "개와 함께 걷는 사람", "개가 앞서서 달린다", "산책길이 즐겁다", "walk_dog"),
    ("jump", "walk", "none", "field", "up", "none", "center", "들판에서 점프하는 사람", "두 발이 땅을 떠난다", "하늘에 닿을 것 같다", "jump"),
    ("phone", "stand", "none", "room", "forward", "phone", "right", "휴대폰으로 통화하는 사람", "전화 너머 목소리가 들려", "오랜만이라는 말이 반갑다", "phone"),
    ("letter", "sit", "chair", "room", "forward", "letter", "left", "편지를 읽는 사람", "편지지가 바스락거린다", "글씨가 마음을 전한다", "letter"),
    ("gift", "stand", "none", "room", "forward", "gift", "center", "선물 상자를 든 사람", "상자 안에 뭐가 들었을까", "주는 마음이 더 크다", "gift"),
    ("party", "stand", "table", "room", "forward", "cup", "right", "파티 테이블 앞에 선 사람", "탁자 위 잔이 반짝인다", "오늘은 축하하는 날", "party"),
    ("album", "sit", "chair", "room", "forward", "album", "left", "어린 시절 사진 앨범을 보는 사람", "사진 속 아이가 웃는다", "그때의 내가 보인다", "album"),
    ("friend_wait", "stand", "none", "city", "down", "none", "center", "카페 입구에서 친구를 기다리는 사람", "시계를 힐끗 본다", "곧 올 것이다", "friend_wait"),
    ("goodbye", "stand", "none", "city", "up", "none", "left", "역에서 손을 흔드는 사람", "손을 흔들며 배웅한다", "잘 가, 또 보자", "goodbye"),
    ("reunion", "stand", "none", "city", "down", "none", "right", "공항 도착 게이트 앞에 선 사람", "게이트에서 사람이 쏟아져", "저기, 저 사람이다", "reunion"),
    ("frame", "stand", "none", "room", "forward", "frame", "center", "가족사진 액자를 든 사람", "액자 속 모두가 웃는다", "가족은 늘 그 자리다", "frame"),
    ("cat", "sit_knee", "cat", "room", "forward", "none", "right", "고양이와 함께 앉은 사람", "고양이가 곁에서 운다", "따뜻한 털이 닿는다", "cat"),
    ("dream", "lie", "bed", "night", "lie", "none", "lie", "침대에 누워 꿈꾸는 사람", "꿈속에서 나는 날아간다", "눈을 뜨면 아침이다", "dream"),
    ("balloon", "stand", "none", "field", "up", "balloon", "center", "풍선을 들고 하늘을 보는 사람", "풍선이 하늘로 올라간다", "손을 놓으면 날아간다", "balloon"),
    ("kite", "stand", "none", "field", "up", "kite", "left", "들판에서 연을 날리는 사람", "연이 바람을 타고 오른다", "줄을 놓지 않는다", "kite"),
    ("paper_plane", "stand", "none", "field", "forward", "paper_plane", "center", "종이비행기를 날리는 사람", "종이비행기가 날아간다", "멀리멀리 날아가라", "paper_plane"),
    ("lantern", "stand", "none", "water", "forward", "lantern", "right", "강에 등불을 띄우는 사람", "등불이 물 위를 떠간다", "소원이 저 멀리 간다", "lantern"),
    ("shooting_star", "lie", "none", "night", "lie", "none", "lie", "별똥별을 보는 사람", "별똥별이 떨어진다", "소원을 빌어 본다", "shooting_star"),
    ("clock", "stand", "clock", "room", "down", "none", "left", "큰 시계 앞에 서 있는 사람", "시계 바늘이 움직인다", "시간은 멈추지 않는다", "clock"),
    ("door", "stand", "door", "room", "down", "none", "left", "열린 문 앞에 서 있는 사람", "문이 활짝 열렸다", "저 너머로 나가 보자", "door"),
    ("crossroads", "stand", "none", "field", "down", "none", "center", "갈림길에 서 있는 사람", "길이 두 갈래로 나뉜다", "어느 쪽으로 갈까", "crossroads"),
    ("homecoming", "walk", "none", "city", "down", "none", "left", "집 앞 골목으로 들어서는 사람", "익숙한 골목이 반긴다", "집에 돌아왔다", "homecoming"),
]

# side별 인물 shift와 말풍선. 인물 머리(shift 후) 쪽으로 꼬리를 잇는다.
SIDES = {
    "right": {"shift": (260, 140), "bubble": (540.0, 320.0), "rx": 460.0, "ry": 250.0},
    "left": {"shift": (-180, 140), "bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0},
    "center": {"shift": (0, 80), "bubble": (480.0, 260.0), "rx": 430.0, "ry": 200.0},
    "lie": {"shift": (0, 40), "bubble": (1400.0, 280.0), "rx": 430.0, "ry": 200.0},
}

# family별 머리 위치(shift 전)
HEAD_POS = {
    "sit": (1000, 336), "stand": (1000, 336), "walk": (1000, 336),
    "sit_knee": (980, 410), "lie": (760, 640), "lotus": (1080, 340),
}

TEMPLATE = '''#!/usr/bin/env python3
"""씬: {desc}.

gen_scenes.py + pose_lib.py로 생성됨. 손으로 고치지 말고 SPEC/pose_lib을
고쳐 생성기를 다시 돌릴 것. 계약은 engine.py 모듈 독스트링 참고.
"""
import pose_lib

DESC = "{desc}"
DUR = 13.8
OUT_MP4 = "charcoal_{sid}.mp4"
POSTER_PNG = "{sid}_poster.png"
POSTER_T = 12.2

BUBBLE_C = ({bcx}, {bcy})
BUBBLE_RX, BUBBLE_RY = {rx}, {ry}
TRAILS = {trails!r}

TYPING_T0, TYPING_T1 = 7.9, 10.4
TEXT_LINES = ({line1!r}, {line2!r})
TEXT_SIZE = 56
TEXT_DY = (-52, 54)

ORDER = pose_lib.ORDERS["{family}"]


def build_scene():
    return pose_lib.build_scene(
        family="{family}", prop="{prop}", bg="{bg}", arm="{arm}",
        bubble_c=BUBBLE_C, bubble_rx=BUBBLE_RX, bubble_ry=BUBBLE_RY,
        trails=TRAILS, shift=({sx}, {sy}), seed={seed}, handprop="{handprop}",
        custom={custom!r})
'''


# 맞춤 씬(11~20번) 말풍선·머리 위치(이동 후 절대좌표).
# 말풍선은 윤곽선만이라 뒤 소품이 비치므로, 텍스트 영역에 소품이 안 오게
# 씬마다 말풍선 쪽을 골랐다. head는 꼬리(trails) 계산용.
CUSTOM_BUBBLE = {
    "morning_bed": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (650, 336)},
    "kitchen": {"bubble": (500.0, 300.0), "rx": 420.0, "ry": 210.0, "head": (1100, 336)},
    "cooking": {"bubble": (540.0, 320.0), "rx": 460.0, "ry": 250.0, "head": (1250, 336)},
    "balcony": {"bubble": (540.0, 320.0), "rx": 460.0, "ry": 250.0, "head": (1100, 336)},
    "desk_home": {"bubble": (540.0, 280.0), "rx": 440.0, "ry": 200.0, "head": (1150, 336)},
    "sewing": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (750, 336)},
    "laundry": {"bubble": (450.0, 200.0), "rx": 380.0, "ry": 150.0, "head": (1000, 336)},
    "plant": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (980, 340)},
    "mirror": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (850, 336)},
    "diary": {"bubble": (540.0, 300.0), "rx": 460.0, "ry": 250.0, "head": (1250, 336)},
    "mountain": {"bubble": (500.0, 280.0), "rx": 430.0, "ry": 210.0, "head": (1200, 336)},
    "forest": {"bubble": (1450.0, 240.0), "rx": 410.0, "ry": 180.0, "head": (750, 336)},
    "meadow": {"bubble": (1400.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (760, 720)},
    "stream": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (830, 410)},
    "waterfall": {"bubble": (1150.0, 260.0), "rx": 420.0, "ry": 190.0, "head": (600, 336)},
    "hill": {"bubble": (500.0, 260.0), "rx": 420.0, "ry": 200.0, "head": (1000, 336)},
    "tree_shade": {"bubble": (1480.0, 260.0), "rx": 400.0, "ry": 190.0, "head": (900, 336)},
    "camping": {"bubble": (480.0, 260.0), "rx": 420.0, "ry": 190.0, "head": (1250, 336)},
    "sunrise": {"bubble": (500.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (1150, 336)},
    "sunset": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (850, 336)},
    "beach": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (750, 336)},
    "pier": {"bubble": (500.0, 300.0), "rx": 430.0, "ry": 210.0, "head": (1350, 336)},
    "boat": {"bubble": (480.0, 260.0), "rx": 430.0, "ry": 200.0, "head": (1000, 336)},
    "fishing": {"bubble": (1450.0, 280.0), "rx": 440.0, "ry": 210.0, "head": (780, 410)},
    "rain": {"bubble": (1450.0, 280.0), "rx": 440.0, "ry": 210.0, "head": (750, 336)},
    "snow": {"bubble": (500.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (1250, 336)},
    "puddle": {"bubble": (1450.0, 280.0), "rx": 440.0, "ry": 210.0, "head": (850, 336)},
    "lighthouse": {"bubble": (900.0, 240.0), "rx": 400.0, "ry": 190.0, "head": (1350, 336)},
    "lake": {"bubble": (1450.0, 280.0), "rx": 440.0, "ry": 210.0, "head": (730, 410)},
    "starry": {"bubble": (1400.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (910, 640)},
    "subway": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (700, 336)},
    "bus": {"bubble": (1450.0, 290.0), "rx": 430.0, "ry": 210.0, "head": (850, 336)},
    "station": {"bubble": (420.0, 220.0), "rx": 380.0, "ry": 160.0, "head": (750, 336)},
    "street": {"bubble": (480.0, 260.0), "rx": 430.0, "ry": 190.0, "head": (1080, 336)},
    "bicycle": {"bubble": (1450.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (800, 336)},
    "walk": {"bubble": (480.0, 270.0), "rx": 420.0, "ry": 190.0, "head": (1230, 336)},
    "bridge": {"bubble": (1450.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (900, 336)},
    "market": {"bubble": (1420.0, 190.0), "rx": 400.0, "ry": 170.0, "head": (1180, 336)},
    "bookstore": {"bubble": (1440.0, 200.0), "rx": 400.0, "ry": 150.0, "head": (1280, 336)},
    "street_cafe": {"bubble": (1440.0, 240.0), "rx": 380.0, "ry": 170.0, "head": (1100, 336)},
    "cherry": {"bubble": (400.0, 190.0), "rx": 350.0, "ry": 140.0, "head": (700, 336)},
    "summer_shade": {"bubble": (1450.0, 340.0), "rx": 420.0, "ry": 190.0, "head": (750, 336)},
    "autumn_leaves": {"bubble": (500.0, 280.0), "rx": 420.0, "ry": 200.0, "head": (1150, 336)},
    "winter_coat": {"bubble": (1450.0, 300.0), "rx": 430.0, "ry": 210.0, "head": (800, 336)},
    "fog": {"bubble": (480.0, 260.0), "rx": 420.0, "ry": 190.0, "head": (1000, 336)},
    "wind": {"bubble": (480.0, 270.0), "rx": 420.0, "ry": 200.0, "head": (900, 336)},
    "rainbow": {"bubble": (1400.0, 300.0), "rx": 420.0, "ry": 200.0, "head": (950, 336)},
    "moon": {"bubble": (1450.0, 300.0), "rx": 430.0, "ry": 210.0, "head": (850, 336)},
    "firefly": {"bubble": (1450.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (660, 640)},
    "frost": {"bubble": (380.0, 180.0), "rx": 340.0, "ry": 130.0, "head": (550, 336)},
    "piano": {"bubble": (1530.0, 270.0), "rx": 360.0, "ry": 185.0, "head": (1000, 336)},
    "violin": {"bubble": (1480.0, 290.0), "rx": 400.0, "ry": 200.0, "head": (900, 336)},
    "paint": {"bubble": (420.0, 240.0), "rx": 380.0, "ry": 170.0, "head": (1200, 336)},
    "write": {"bubble": (1450.0, 290.0), "rx": 400.0, "ry": 200.0, "head": (800, 336)},
    "photo": {"bubble": (450.0, 250.0), "rx": 380.0, "ry": 180.0, "head": (1000, 336)},
    "dance": {"bubble": (1480.0, 260.0), "rx": 400.0, "ry": 190.0, "head": (1000, 336)},
    "sing": {"bubble": (480.0, 260.0), "rx": 400.0, "ry": 190.0, "head": (1150, 336)},
    "craft": {"bubble": (1400.0, 280.0), "rx": 420.0, "ry": 180.0, "head": (800, 336)},
    "code": {"bubble": (480.0, 260.0), "rx": 400.0, "ry": 190.0, "head": (1250, 336)},
    "garden_work": {"bubble": (1480.0, 280.0), "rx": 400.0, "ry": 200.0, "head": (850, 336)},
    "running": {"bubble": (480.0, 260.0), "rx": 430.0, "ry": 200.0, "head": (850, 336)},
    "yoga": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (930, 340)},
    "swim": {"bubble": (520.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (1250, 336)},
    "stretch": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (800, 336)},
    "hike": {"bubble": (480.0, 260.0), "rx": 430.0, "ry": 200.0, "head": (850, 336)},
    "skateboard": {"bubble": (480.0, 260.0), "rx": 430.0, "ry": 200.0, "head": (1000, 336)},
    "taiji": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (850, 336)},
    "nap": {"bubble": (1400.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (660, 640)},
    "walk_dog": {"bubble": (480.0, 260.0), "rx": 430.0, "ry": 200.0, "head": (1150, 336)},
    "jump": {"bubble": (1400.0, 260.0), "rx": 420.0, "ry": 190.0, "head": (1000, 216)},
    "phone": {"bubble": (1420.0, 280.0), "rx": 420.0, "ry": 200.0, "head": (700, 336)},
    "letter": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (750, 336)},
    "gift": {"bubble": (500.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (1300, 336)},
    "party": {"bubble": (1450.0, 280.0), "rx": 440.0, "ry": 210.0, "head": (650, 336)},
    "album": {"bubble": (520.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (1250, 336)},
    "friend_wait": {"bubble": (500.0, 230.0), "rx": 400.0, "ry": 150.0, "head": (1300, 336)},
    "goodbye": {"bubble": (500.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (1300, 336)},
    "reunion": {"bubble": (500.0, 250.0), "rx": 430.0, "ry": 170.0, "head": (1300, 336)},
    "frame": {"bubble": (1450.0, 300.0), "rx": 440.0, "ry": 220.0, "head": (750, 336)},
    "cat": {"bubble": (480.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (1130, 410)},
    "dream": {"bubble": (1420.0, 270.0), "rx": 430.0, "ry": 200.0, "head": (480, 680)},
    "balloon": {"bubble": (480.0, 280.0), "rx": 430.0, "ry": 210.0, "head": (1350, 336)},
    "kite": {"bubble": (1450.0, 280.0), "rx": 440.0, "ry": 210.0, "head": (650, 336)},
    "paper_plane": {"bubble": (1450.0, 260.0), "rx": 430.0, "ry": 200.0, "head": (850, 336)},
    "lantern": {"bubble": (1450.0, 270.0), "rx": 430.0, "ry": 200.0, "head": (700, 336)},
    "shooting_star": {"bubble": (1400.0, 280.0), "rx": 430.0, "ry": 200.0, "head": (860, 700)},
    "clock": {"bubble": (1050.0, 180.0), "rx": 380.0, "ry": 130.0, "head": (600, 336)},
    "door": {"bubble": (430.0, 230.0), "rx": 380.0, "ry": 170.0, "head": (1000, 336)},
    "crossroads": {"bubble": (480.0, 250.0), "rx": 420.0, "ry": 200.0, "head": (900, 336)},
    "homecoming": {"bubble": (480.0, 240.0), "rx": 420.0, "ry": 190.0, "head": (750, 336)},
}


def trails_for(bubble, head):
    """머리에서 말풍선으로 이어지는 꼬리 원 3개. 머리 쪽이 크고 말풍선 쪽이 작다."""
    bx, by = bubble
    hx, hy = head
    pts = []
    for i, (f, r) in enumerate(((0.12, 26.0), (0.22, 16.0), (0.32, 10.0))):
        pts.append(((hx + (bx - hx) * f, hy + (by - hy) * f), r))
    return pts


def main():
    assert len(SPEC) == 97, len(SPEC)
    assert len({s[0] for s in SPEC}) == 97, "중복 id 있음"
    made = []
    for n, row in enumerate(SPEC):
        if len(row) == 10:
            sid, family, prop, bg, arm, handprop, side, desc, l1, l2 = row
            custom = None
        else:
            sid, family, prop, bg, arm, handprop, side, desc, l1, l2, custom = row
        if custom is not None:
            cb = CUSTOM_BUBBLE[custom]
            bcx, bcy = cb["bubble"]
            rx, ry = cb["rx"], cb["ry"]
            head = cb["head"]
            sx, sy = 0, 0  # 맞춤 빌더가 인물 위치를 직접 정한다
        else:
            s = SIDES[side]
            sx, sy = s["shift"]
            hx, hy = HEAD_POS[family]
            head = (hx + sx, hy + sy)
            bcx, bcy = s["bubble"]
            rx, ry = s["rx"], s["ry"]
        trails = trails_for((bcx, bcy), head)
        text = TEMPLATE.format(
            sid=sid, desc=desc, family=family, prop=prop, bg=bg, arm=arm,
            handprop=handprop, bcx=bcx, bcy=bcy,
            rx=rx, ry=ry, trails=trails,
            line1=l1, line2=l2, sx=sx, sy=sy, seed=11 + n * 7, custom=custom)
        path = os.path.join(HERE, "scene_%s.py" % sid)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        made.append(sid)
    print("generated %d scenes" % len(made))
    print(", ".join(made))


if __name__ == "__main__":
    main()
