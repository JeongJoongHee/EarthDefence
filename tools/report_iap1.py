# -*- coding: utf-8 -*-
"""12-01 인앱 상품 1단계 적용 결과 → 인앱_상품_적용_결과.html (키 earthdef-iap1-1201) + 남은_작업.html C-5 상품 표 고침
사용: PYTHONUTF8=1 python tools/report_iap1.py <캡처 폴더> "<시험 한 줄>"
상품 표는 tools/iap1_tables.py 의 PRODUCTS 를 그대로 읽음 (값이 두 군데로 갈라지지 않게)"""
import os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from iap1_tables import PRODUCTS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, TESTS = sys.argv[1], sys.argv[2]
CAP = os.path.join(ROOT, '캡쳐본 모음', '인앱_상품')
os.makedirs(CAP, exist_ok=True)
E = html.escape
# Play Console 설명 칸 (200자 안)
DESC = {
    'earth_dia_80': '다이아 200개 (첫 구매 2배)', 'earth_dia_420': '다이아 850개 (첫 구매 2배)', 'earth_dia_900': '다이아 1,800개 (첫 구매 2배)',
    'earth_dia_1900': '다이아 3,900개 (첫 구매 2배)', 'earth_dia_5000': '다이아 9,500개 (첫 구매 2배)', 'earth_dia_19000': '다이아 19,000개 (첫 구매 2배)',
    'earth_pack_welcome': '영웅 무기 1개, 다이아 300개, 터렛 조각 30개, 스태미나 60 (1회 한정)',
    'earth_pack_starter': '장비 상자 11개, 회로 상자 5개, 다이아 1,000개, 부품 150개 (1회 한정)',
    'earth_noads': '모든 광고 보상을 광고 없이 바로 받고, 다이아 500개를 드려요 (영구)',
    'earth_pass_dia': '다이아 600개를 바로 받고, 30일 동안 매일 접속하면 다이아 120개',
    'earth_gold_boost': '30일 동안 전투, 순찰 골드 2배, 순찰 최대 24시간, 스태미나 최대 +20, 매일 다이아 80개와 터렛 조각 5개',
    'earth_week_shard': '다이아 800개, 터렛 조각 80개, 순찰 12시간 골드 (매주 2회)',
    'earth_week_box': '다이아 1,500개, 장비 상자 11개, 회로 상자 5개, 부품 200개 (매주 2회)',
    'earth_week_parts': '다이아 900개, 부품 350개, 순찰 20시간 골드 (매주 2회)',
    'earth_dia_month': '다이아 6,500개, 장비 상자 11개, 회로 상자 11개 (매월 1회)',
}
TYPE = {'noads': '영구'}
LIM = {'once': '1회', 'week:2': '주 2회', 'month:1': '월 1회', 'days:30': '30일', '': ''}


def cp(t): return f'<button class="cp" data-t="{E(t)}">복사</button>'


rows = ''
for r in PRODUCTS:
    pid, name, krw, kind, lim = r[5], r[1], r[3], r[6], r[9]
    assert len(DESC[pid]) <= 200
    rows += f'<tr><td><code>{pid}</code>{cp(pid)}</td><td>{E(name)}{cp(name)}</td><td>{krw:,}{cp(str(krw))}</td><td>{E(DESC[pid])}{cp(DESC[pid])}</td><td>{TYPE.get(kind, "소모")}{" · " + LIM[lim] if lim else ""}</td></tr>\n'

SHOTS = [('iap_01_shop_top', '상점 다이아 — 추천, 패스'), ('iap_02_shop_mid', '주간, 월간 패키지'), ('iap_03_shop_dia', '일반 다이아 6종'), ('iap_04_shop_bought', '산 뒤 — 구매 완료 · 남은 날 · 주 1/2'),
         ('iap_05_got_starter', '스타터를 산 순간 (받은 것 창)'), ('iap_08_got_pass', '패스를 산 순간 — 바로 600 + 오늘 120'), ('iap_06_lobby_toast', '로비에 오면 자동 (출석 + 패스 두 줄) · 순찰 24시간'), ('iap_07_rates', '[확률] 창 — 터렛 조각 줄 추가'),
         ('iap_09_costume', '코스튬 새 가격'), ('iap_10_mount', '탈것 새 가격')]
shots = ''
for n, c in SHOTS:
    im = Image.open(os.path.join(SRC, n + '.png')).convert('RGB'); im = im.resize((720, int(im.height * 720 / im.width)), Image.LANCZOS)
    im.save(os.path.join(CAP, n + '.jpg'), quality=86)
    shots += f'<figure><a href="캡쳐본 모음/인앱_상품/{n}.jpg"><img loading="lazy" src="캡쳐본 모음/인앱_상품/{n}.jpg" alt="{E(c)}"></a><figcaption>{E(c)}</figcaption></figure>\n'


def li(i, tag, t, why): return f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{why}</span></span></label></li>\n'


body = f"""</head><body><main>
<h1>인앱 상품 1단계 적용 결과</h1>
<p class="note">2026-12-01 · 요청: "인앱 상품 적용해줘" · 기준 = <code>인앱_상품_기획서.html</code> (v1.1) 1단계 = 원화 15종 + 외형 다이아 가격표. 값은 기획서 그대로, 제가 바꾼 숫자는 없습니다.</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>

<div class="tip blue"><b>먼저 알려 드릴 것 (제 해석)</b><ul>
<li><b>기획서의 체크 칸은 비어 있었지만</b>, 직접 요청하셨으므로 1단계를 그대로 넣었습니다. 2단계(성장 기금 · 챕터 특가 · 시즌 패스 · 외형 번들)는 넣지 않았습니다.</li>
<li><b>30일 상품은 산 날부터 딱 30번</b> 받습니다(산 순간 첫날 몫 포함 → 패스 합 4,200 다이아 = 기획서 값). 안 들어온 날 몫은 사라지고, 남았을 때 다시 사면 이어 붙습니다.</li>
<li><b>주 2회는 월요일 0시, 월 1회는 1일 0시</b>(휴대폰 시각)에 새로 시작합니다.</li>
<li><b>방위 특권 순찰 2배</b>는 순찰 보상에만 걸립니다(골드 주머니 · 묶음 골드는 그대로). 카드가 켜져 있던 시간만 2배로 치고, 그동안 쌓인 12시간 넘는 몫은 카드가 끝나도 남습니다. 광고 2배와는 곱해집니다(4배).</li>
<li><b>광고 제거를 다시 설치해 되살릴 때</b>는 다이아 500을 또 주지 않습니다.</li>
<li><b>[확률] 단추</b>는 상자뿐 아니라 터렛 조각(열린 터렛 중 무작위)이 든 상품에도 붙였고, 창에 "같은 확률" 한 줄을 더했습니다(기획서 밖).</li>
<li>옛 골드 부스터를 쓰던 세이브는 방위 특권 카드로 이어집니다. 구매 기록은 기존 칸에 넣어 세이브 판 번호는 그대로입니다.</li>
</ul></div>

<div class="tip red"><b>지금 폰에서는 결제가 꺼져 있습니다</b> — 라이선스 키가 아직 없어 원화 단추가 회색입니다. 켜려면 아래 Play Console 작업이 필요합니다.
<br><b>실제 클라우드 저장(남은 작업 C-4)보다 결제를 먼저 켜는 것은 권하지 않습니다.</b> 지금은 앱을 지우면 산 패스 남은 날 · 다이아가 사라지고, 되살아나는 것은 광고 제거뿐입니다.</div>

<h2>확인 · 결정</h2>
<ul class="todo">
{li('ip-look', '확인', '아래 상점 화면 — 배치 · 이름 · 설명', '고칠 카드 이름을 의견에 적어 주세요')}
{li('ip-cosstat', '결정', '코스튬 · 탈것 능력치 (추천: Gemini 에 등급별 능력치 요청)', '가격은 300 → 900~3,200 · 500 → 1,200~3,800 으로 올랐는데 화면엔 아직 "능력치 준비 중" 입니다. 기획서도 능력치를 함께 채워야 한다고 적었지만 값이 없어 비워 두었습니다')}
{li('ip-free', '결정', '무료 체험 (노란 우비 = 출석 7일 · 무당벌레 = 스테이지 10) — 아직 안 넣음', '기획서가 "포함할지 의견"으로 남겨 둔 것. 넣을까요?')}
{li('ip-cloud', '결정', '결제 켜는 순서 (추천: C-4 클라우드 저장 → C-5 결제)', '위 빨간 칸의 이유')}
{li('ip-miss', '확인', '패스를 사고 접속 안 한 날 몫은 사라짐 (기획서 "매일 접속 수령")', '모아서 주는 쪽을 원하시면 의견에')}
{li('ip-icon', '확인', '다이아와 터렛 조각 그림이 둘 다 파란 보석이라 작은 칸에서 헷갈림', '그림은 고치지 않았습니다. 조각 그림 색을 바꿀지 Gemini 에 물을 거리')}
{li('ip-balance', '확인', '과금 성장 속도는 다시 재지 않음', '밸런스 3차의 과금 측정은 옛 상품(9,900원에 다이아 10,000) 기준이라 이제 맞지 않습니다. 밸런스 합격 뒤 다시 재는 것을 권합니다')}
</ul>

<h2>화면 (누르면 크게)</h2><div class="shots">{shots}</div>

<h2>직접 하실 것 — Play Console 상품 등록 (남은 작업 C-5, 약 60분)</h2>
<div class="tip gray"><b>끝난 것부터 확인</b>: Play Console 에 이미 만든 상품이 있으면 ID 는 그대로 두고 이름 · 설명 · 가격만 아래로 고치면 됩니다. 제가 Play Console 을 열어 보지는 않았습니다.</div>
<ol>
<li><b>라이선스 키</b>: Play Console › 지구 방위대 앱 › 수익 창출 › 수익 창출 설정 → "Google Play 결제 › 라이선스" 의 긴 키(MIIB…) 복사 → <code>키 보관/google_play_license_key.txt</code> 로 저장 → "키 넣었어" 라고 알려 주세요.</li>
<li><b>상품 만들기</b>: 수익 창출 › 제품 › 인앱 상품(화면에 따라 "일회성 제품") → [상품 만들기]. 아래 15줄을 [복사]로. <b>제품 ID 는 한 번 만들면 못 바꾸고 지워도 다시 못 씁니다.</b></li>
<li>칸: 제품 ID → 이름 → 설명 → 가격(대한민국 원) → [저장] → <b>[활성화]</b>. 칸 이름이 다르면 캡처를 보내 주세요.</li>
<li>만든 뒤 약 2시간 지나야 폰에 내려옵니다(카치건 실제 경험). 그 뒤 키 넣은 빌드로 시험 결제.</li>
</ol>
<table><tr><th>제품 ID</th><th>이름</th><th>가격(원)</th><th>설명</th><th>종류 (게임이 셈)</th></tr>
{rows}</table>
<p class="note">1회 · 주 2회 · 월 1회 제한은 게임이 셉니다. Play 에서는 광고 제거만 "한 번 사면 계속"이고 나머지는 모두 다시 살 수 있는 상품입니다. ID 속 숫자(80 · 420 …)는 옛 개수라 지금 개수와 다르지만 사용자에겐 안 보입니다.</p>

<h2>시험</h2><p>{E(TESTS)}</p>
<p class="note">새 시험 <code>PlayTest.RunIap</code> (Editor/PlayTestIap.cs). 표는 <code>tools/iap1_tables.py</code> 가 주인(다시 돌려도 같음) · 끄기: Boost_Patrol_Mul 1 · Boost_Patrol_Hours 12 · Boost_Stamina 0. 실제 폰 결제는 라이선스 키가 없어 아직 시험하지 못했습니다.</p>
"""
tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>인앱 상품 적용 결과</title>', tpl[:tpl.index('<h1>')]).replace('</head><body><main>', '').replace('</style>', """  .cp{margin-left:5px;border:1px solid var(--line);background:var(--bg);border-radius:6px;font-size:12px;cursor:pointer;color:var(--soft)}
  .shots figure{max-width:250px}
</style>""", 1)
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-iap1-1201'", tpl[tpl.index('<script>'):])
script = script.replace('</body>', """<script>document.querySelectorAll('.cp').forEach(function(b){b.addEventListener('click',function(){navigator.clipboard.writeText(b.dataset.t).then(function(){b.textContent='됨';setTimeout(function(){b.textContent='복사'},1000)})})});</script></body>""", 1)
with open(os.path.join(ROOT, '인앱_상품_적용_결과.html'), 'w', encoding='utf-8') as f: f.write(head + body + script)

# ---------------------------------------------------------------- 남은_작업.html C-5
p = os.path.join(ROOT, '남은_작업.html'); t = open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; t = t.replace('\r\n', '\n')
t = t.replace('라이선스 키 → 상품 8개 →', '라이선스 키 → 상품 15개 →').replace('— 아래 8개. 제품 ID', '— 아래 15개(12-01 인앱 상품 1단계 · 설명 글 복사는 <a href="인앱_상품_적용_결과.html">인앱_상품_적용_결과.html</a>). 제품 ID')
a = t.index('<tr><th>제품 ID</th><th>이름</th><th>가격(원)</th></tr>'); b = t.index('</table>', a)
t = t[:a] + '<tr><th>제품 ID</th><th>이름</th><th>가격(원)</th></tr>\n' + ''.join(f'<tr><td><code>{r[5]}</code><button class="cp" data-t="{r[5]}">복사</button></td><td>{E(r[1])}</td><td>{r[3]:,}</td></tr>\n' for r in PRODUCTS) + t[b:]
with open(p, 'w', encoding='utf-8', newline='') as f: f.write(t.replace('\n', nl))
print('ok', len(PRODUCTS))
