# -*- coding: utf-8 -*-
"""12-01 인앱 상품 의견 반영 → 인앱_상품_적용_결과_2.html (키 earthdef-iap2-1201) + 남은_작업.html C-5 에 "C-4 먼저" 한 줄
사용: PYTHONUTF8=1 python tools/report_iap2.py <캡처 폴더> <아이콘 비교 그림> "<시험 한 줄>" """
import os, re, sys, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, ICON, TESTS = sys.argv[1], sys.argv[2], sys.argv[3]
CAP = os.path.join(ROOT, '캡쳐본 모음', '인앱_상품_2')
os.makedirs(CAP, exist_ok=True)
E = html.escape
Image.open(ICON).convert('RGB').save(os.path.join(CAP, 'icon.png'))
SHOTS = [('iap_01_shop_top', '① 패키지 — 추천, 패스'), ('iap_02_shop_mid', '① 패키지 아래 — 주간, 월간'), ('iap_03b_shop_res', '③ 재화 (새 조각 그림)'), ('iap_03_shop_dia', '④ 다이아 — 일반 다이아 6종'),
         ('iap_11_free_costume', '코스튬 목록 — 노란 우비는 값 대신 조건'), ('iap_12_free_rain', '출석 7번째를 받으면 뜨는 창'), ('iap_13_free_ladybug', '스테이지 10 을 깨면 뜨는 창')]
shots = ''
for n, c in SHOTS:
    im = Image.open(os.path.join(SRC, n + '.png')).convert('RGB'); im = im.resize((720, int(im.height * 720 / im.width)), Image.LANCZOS)
    im.save(os.path.join(CAP, n + '.jpg'), quality=86)
    shots += f'<figure><a href="캡쳐본 모음/인앱_상품_2/{n}.jpg"><img loading="lazy" src="캡쳐본 모음/인앱_상품_2/{n}.jpg" alt="{E(c)}"></a><figcaption>{E(c)}</figcaption></figure>\n'


def li(i, tag, t, why): return f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{why}</span></span></label></li>\n'


ROWS = [
    ('상점 화면', '패키지, 장비, 재화, 다이아로 4개로 분할해서 배치', '<b>넣음</b> — 위 단추 4개. 패키지 = 추천·패스 5종 + 주간·월간 4종, 다이아 = 일반 다이아 6종. 장비 · 재화는 그대로. 로비의 다이아 칸을 누르면 다이아 칸이 열림'),
    ('코스튬 · 탈것 능력치', '능력치는 gemini를 통해 적용 예정', '<b>들어감</b> — Gemini 명세가 와서 코스튬 26종 · 탈것 16종 모두 능력치 2개씩 (커밋 4c2d4a8, 표 44줄을 명세와 다시 대조해 모두 같음). 자세한 것은 <code>운석_능력치_스토리_결과.html</code>'),
    ('무료 체험', 'ㅇㅇ넣음', '<b>넣음</b> — 노란 우비 = 출석 7번, 무당벌레 = 스테이지 10 클리어'),
    ('결제 켜는 순서', '클라우드 -> 저장', '클라우드 저장(C-4)을 먼저, 그다음 결제(C-5)로 이해하고 <code>남은_작업.html</code> 에 적음'),
    ('접속 안 한 날 몫', '매일 접속 수령', '그대로 (지금 동작과 같음)'),
    ('다이아 · 조각 그림', '색상 및 이미지 변경', '<b>바꿈</b> — 터렛 조각을 파란 보석 → 초록 퍼즐 조각(터렛 무늬)으로. 다이아는 그대로'),
    ('과금 성장 속도', 'ㅇㅇ맞음 밸런스 마무리 후 BM관련 부분 다시 산(정)', '밸런스 합격 뒤 다시 잼'),
]
table = ''.join(f'<tr><td>{a}</td><td>{E(b)}</td><td>{c}</td></tr>' for a, b, c in ROWS)

body = f"""</head><body><main>
<h1>인앱 상품 — 의견 반영 결과</h1>
<p class="note">2026-12-01 · <code>인앱_상품_적용_결과.html</code> 의견 7개 반영. Play Console 상품 15종 [복사] 표는 그 문서 그대로입니다(상품 값은 안 바뀜).</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>

<div class="tip blue"><b>먼저 알려 드릴 것 (제 해석)</b><ul>
<li><b>"클라우드 -> 저장"은 "클라우드 저장 먼저, 결제는 그다음"으로 읽었습니다.</b> 클라우드 저장은 Play 게임즈 설정(남은 작업 C-4, 직접 하실 것 약 40분)이 있어야 시작할 수 있습니다.</li>
<li><b>무료 외형 두 개는 이제 다이아로 팔지 않습니다</b>(기획서 "유료 8종" 문장대로). 이미 산 사람은 그대로 가집니다. 체험 기간 없이 <b>영구</b>입니다.</li>
<li><b>출석은 "지금까지 받은 횟수"</b>로 셉니다(연속 아님). 이미 조건을 채운 세이브는 다음에 로비에 올 때 바로 받습니다.</li>
<li><b>무료로 받는 두 외형에도 능력치가 있습니다</b> (노란 우비 = 기지 공격력 +4%, 방어력 +5 · 무당벌레 = 기지 체력 +5%, 방어력 +7). Gemini 기획서의 "무료 체험" 조합 그대로입니다. 받은 창에는 능력치를 적지 않았고 외형 탭에서 보입니다.</li>
<li>이 작업은 12-01 오후 다른 세션이 시험까지 끝내고 멈춘 것을, 운석 · 능력치 커밋 위에 다시 합쳐 시험한 뒤 옮긴 것입니다.</li>
<li>받아도 <b>저절로 입지 않고</b> 창에서 [착용] / [나중에]를 고릅니다.</li>
<li>조건은 <code>Look.xlsx</code> 의 새 칸 Free(<code>attend:7</code> · <code>stage:10</code>)라서 숫자를 바꾸거나 비우면(다시 판매) 됩니다.</li>
<li>조각 그림은 이름이 같은 파일을 바꿔서 전투 결과 · 순찰 · 미션 · 터렛 강화까지 <b>모든 화면</b>에서 함께 바뀝니다.</li>
</ul></div>

<h2>의견 7개</h2><table><tr><th>항목</th><th>적어 주신 의견</th><th>한 일</th></tr>{table}</table>

<h2>터렛 조각 그림</h2>
<p class="note">왼쪽부터 예전 조각 · 새 조각 · 다이아 · 부품 · 골드 · 스태미나. 아랫줄은 실제 게임에서 쓰는 작은 크기입니다.</p>
<figure class="wide"><img src="캡쳐본 모음/인앱_상품_2/icon.png" alt="조각 그림 비교"></figure>

<h2>화면 (누르면 크게)</h2><div class="shots">{shots}</div>

<h2>확인</h2>
<ul class="todo">
{li('i2-tabs', '확인', '상점 4칸 배치', '처음 열리는 칸은 패키지입니다. 다른 칸이 좋으면 의견에')}
{li('i2-icon', '확인', '새 터렛 조각 그림', '색이나 모양을 더 바꿀지')}
{li('i2-free', '확인', '무료 외형 — 조건(출석 7번 · 스테이지 10) · 영구 · 판매 안 함', '')}
{li('i2-cloud', '확인', '"클라우드 저장 먼저" 로 읽은 것이 맞는지', '맞으면 남은 작업 C-4(Play 게임즈 설정)를 하시고 애플리케이션 ID 를 알려 주세요')}
</ul>

<h2>시험</h2><p>{E(TESTS)}</p>
<p class="note">조각 그림 도구 <code>tools/shard_icon.py</code> · 표 <code>tools/iap1_tables.py</code>. 주의: <code>earth_export.py</code> 로 아이콘을 다시 뽑으면 옛 조각으로 덮입니다.</p>
"""
tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>인앱 상품 의견 반영 결과</title>', tpl[:tpl.index('<h1>')]).replace('</head><body><main>', '').replace('</style>', '  .shots figure{max-width:250px}\n</style>', 1)
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-iap2-1201'", tpl[tpl.index('<script>'):])
with open(os.path.join(ROOT, '인앱_상품_적용_결과_2.html'), 'w', encoding='utf-8') as f: f.write(head + body + script)

p = os.path.join(ROOT, '남은_작업.html'); t = open(p, encoding='utf-8', newline='').read()
a = '약 40분 + 2시간 기다림</span></label>'
if '12-01 확정: C-4' not in t:
    assert t.count(a) == 1
    t = t.replace(a, '약 40분 + 2시간 기다림 <b>(12-01 확정: C-4 클라우드 저장 다음에)</b></span></label>')
    with open(p, 'w', encoding='utf-8', newline='') as f: f.write(t)
print('ok')
