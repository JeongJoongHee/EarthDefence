# -*- coding: utf-8 -*-
"""11-30 아트 퀄업 v2 91장 반영 결과 → 아트_퀄업_v2_반영_결과.html (키 earthdef-art2-1130)
사용: PYTHONUTF8=1 python tools/report_art.py <교체 전 캡처 폴더> "<시험 한 줄>"
 전·뒤 = 같은 시험(PlayTest.RunArt) · 캡처는 용량을 줄여 jpg 720 폭으로 캡쳐본 모음/아트_퀄업_v2/ 에"""
import os, sys, re, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAP = os.path.join(ROOT, '캡쳐본 모음', '아트_퀄업_v2')
AFTER = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'PlayTest')
BEFORE, TESTS = sys.argv[1], sys.argv[2]
E = html.escape
os.makedirs(CAP, exist_ok=True)

SC = [('보스 (터렛 없이 — 보스 부분만)', [('art_11_only_' + b, n, (0, 400, 1080, 1480)) for b, n in (('planet', '떠돌이 행성'), ('queen', '젤리 여왕'), ('frost_emperor', '서리 수정왕'), ('mecha_crab', '집게 요새 게'), ('ring_wyrm', '토성 고리룡'), ('jelly_king', '대왕 젤리 황제'))]),
      ('전투 하늘 5장 + 기지 (챕터 1~5 · 여왕)', [('art_04_boss%d_%s' % (i + 1, b), n, None) for i, (b, n) in enumerate((('planet', '챕터 1'), ('frost_emperor', '챕터 2'), ('mecha_crab', '챕터 3'), ('ring_wyrm', '챕터 4'), ('jelly_king', '챕터 5'), ('queen', '젤리 여왕')))]),
      ('돔 외형 7종 (전투 아래쪽)', [('art_05_dome_' + d, n, (0, 1640, 1080, 2300)) for d, n in (('basic', '기본'), ('prism', '무지개'), ('starsea', '별바다'), ('frost', '얼음'), ('thorn', '가시'), ('bloom', '꽃'), ('gold', '황금'))]),
      ('공용 효과 (낙뢰 · 폭발 · 장판 · 기뢰 · 고리 · 연기)', [('art_06_fx%d' % i, '효과 %d' % i, (0, 300, 1080, 2000)) for i in (1, 2, 3)]),
      ('타이틀 · 로비 · 탭', [('art_10_title', '타이틀', None), ('art_01_lobby', '로비 (적 정보 펼침)', None), ('art_02_tab1_turret', '터렛 탭', None), ('art_02_tab2_gear', '장비 탭', None), ('art_02_tab3_mission', '미션 탭', None), ('art_02_tab4_challenge', '도전 탭', None), ('art_02_tab5_shop', '상점 탭', None), ('art_02_tab6_looks', '외형 탭 (기지 외형 썸네일)', None), ('art_03_settings', '설정', None)]),
      ('카드 · 결과 · 스토리', [('art_07_cards', '카드 창', None), ('art_08_result', '결과 창', None), ('art_09_story', '스토리 (보스 초상화)', None)])]
blocks = ''
for title, items in SC:
    blocks += f'<h3>{E(title)}</h3><div class="grid">'
    for n, cap, crop in items:
        cell = ''
        for tag, d in (('before', BEFORE), ('after', AFTER)):
            im = Image.open(os.path.join(d, n + '.png')).convert('RGB')
            if crop: im = im.crop(crop)
            im = im.resize((720, int(im.height * 720 / im.width)), Image.LANCZOS)
            f = f'{n}_{tag}.jpg'; im.save(os.path.join(CAP, f), quality=86)
            cell += f'<figure><a href="캡쳐본 모음/아트_퀄업_v2/{f}"><img loading="lazy" src="캡쳐본 모음/아트_퀄업_v2/{f}" alt="{E(cap)}"></a><figcaption>{"전" if tag == "before" else "뒤"}</figcaption></figure>'
        blocks += f'<div class="cell"><b>{E(cap)}</b><div class="pair">{cell}</div></div>'
    blocks += '</div>'

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>아트 퀄업 v2 반영 결과</title>', tpl[:tpl.index('<h1>')]).replace('</style>', """  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(400px,1fr));gap:16px;margin:8px 0 18px}
  .pair{display:flex;gap:8px;margin-top:4px} .pair figure{margin:0;flex:1;min-width:0}
  .pair img{width:100%;border:3px solid #3b281c;border-radius:12px;display:block} .pair figcaption{font-size:13px;color:var(--soft)}
</style>""")
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-art2-1130'", tpl[tpl.index('<script>'):])
body = f"""<h1>아트 퀄업 v2 91장 — 게임 반영 결과</h1>
<p class="note">2026-11-30 · 요청: "이미지 퀄업 관련 md문서 만들었어 내용 확인 후 게임에 적용해줘" · 원본 = <code>요청 사항/아트_퀄업_v2_통합_적용명세.md</code> (Antigravity)</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip blue"><b>먼저 알려 드릴 것</b><ul>
<li><b>명세대로 91장을 1:1 교체</b>했습니다 (아이콘 44 · 배경/돔 16 · 돔 썸네일 7 · 공용 효과 12 · 보스 12). 게임 코드는 0줄, <code>.meta</code> 그대로. <code>_verify_*</code> · README 는 넣지 않았습니다.</li>
<li><b><code>UI_v2</code>(버튼 · 창 25장)는 넣지 않았습니다</b> — 명세의 "v1 유지 확정".</li>
<li>전·뒤는 <b>같은 시험을 옛 그림 / 새 그림으로 두 번</b> 돌려 찍었습니다. 별똥별 · 총알 같은 움직이는 것은 조금씩 다릅니다.</li>
<li>비교 문서(<code>전체_아트_퀄업_v2_비교.html</code>)의 채택 체크 칸은 비어 있었지만, 명세에 "사용자 확정"이라 적혀 있고 직접 적용을 요청하셔서 진행했습니다.</li>
</ul></div>

<h2>그림에서 눈에 띈 것 (고치지 않음)</h2>
<ul class="todo">
<li data-id="a2-planet"><label><input type="checkbox"><span><span class="tag">그림</span><b>떠돌이 행성: 고리가 입을 거의 다 가립니다</b> (예전엔 입이 보였음) — 추천: 고리를 조금 내리거나 입을 위로<span class="why">스테이지 1 마지막 보스라 자주 보입니다</span></span></label></li>
<li data-id="a2-body"><label><input type="checkbox"><span><span class="tag">그림</span>보스 몸이 예전보다 조금 작게 그려짐 (행성 · 서리 수정왕 · 고리룡이 뚜렷) — 맞는 범위는 예전 크기라 <b>탄이 몸에 닿기 조금 전에 맞습니다</b><span class="why">추천: 그대로 두고, 어색하면 그림을 5~10% 키우기</span></span></label></li>
<li data-id="a2-glow"><label><input type="checkbox"><span><span class="tag">그림</span>일부 아이콘(번개 · 검 · 별 · 트로피 · 왕관 · 다이아)의 뒤 빛이 부드럽게 퍼지지 않고 <b>고른 원판</b>처럼 보임 — 어두운 바탕에서 티가 남<span class="why">로비 탭 · 상점 같은 크림색 바탕에선 거의 안 보입니다</span></span></label></li>
<li data-id="a2-field"><label><input type="checkbox"><span><span class="tag">그림</span>에너지 필드(<code>field</code>) 가운데 물결선은 세로로 늘어나면 모양이 깨질 수 있음<span class="why">지금은 끈끈이 드론이 원형 점액이라 게임에 안 나옵니다 (Drone_Slime 0 으로 되돌릴 때만)</span></span></label></li>
</ul>

<h2>확인 칸</h2>
<ul class="todo">
<li data-id="a2-look"><label><input type="checkbox"><span><span class="tag">확인</span>아래 전·뒤 화면 — 전체 느낌<span class="why">이상한 그림 이름을 의견에 적어 주세요. 한 장만 옛 그림으로 되돌릴 수도 있습니다</span></span></label></li>
<li data-id="a2-store"><label><input type="checkbox"><span><span class="tag">다음</span>스토어 스크린샷 · 앱 아이콘은 옛 그림 그대로 — 이 그림이 든 빌드가 나갈 때 다시 찍기 (추천)</span></label></li>
</ul>

<h2>전 · 뒤 (누르면 크게)</h2>{blocks}

<h2>시험</h2><p>{E(TESTS)}</p>
<p class="note">새 시험 <code>PlayTest.RunArt</code> (Editor/PlayTestArt.cs) — 91장 크기 + 34장면 촬영. 옛 그림으로 돌리면 아이콘 크기 검사가 실패하는 것도 확인했습니다. 주의: <code>earth_export.py</code> 를 다시 돌리면 옛 그림으로 덮입니다.</p>
"""
open(os.path.join(ROOT, '아트_퀄업_v2_반영_결과.html'), 'w', encoding='utf-8').write(head + body + script)
print('ok')
