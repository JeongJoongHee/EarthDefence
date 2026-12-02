# -*- coding: utf-8 -*-
"""12-02 밤 11차 결과 의견 반영 + 11차 아트(Antigravity 25장) → 11차_의견_반영_결과.html
 (키 earthdef-rev11fb-1202, 캡처 캡쳐본 모음/11차_의견_반영/)
사용: PYTHONUTF8=1 python tools/report_rev11fb.py <의견 반영 전 캡처 폴더> <아트 넣기 전 캡처 폴더> "<시험 한 줄>" "<밸런스 한 줄>"
 뒤 캡처 = Earth_Defence/Logs/PlayTest (Run · RunRev11 · RunArt · RunR9 가 찍은 것)
 타격감 = v11_14_hitold_0~5 (Hit_Fx_On 0, 예전) · v11_14_hit_0~5 (이번) — 1/30초 간격, 적 화면 자리 HIT_XY"""
import os, sys, re, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BEFORE_FB, BEFORE_ART, TESTS, BALS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
AFTER = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'PlayTest')
CAP = os.path.join(ROOT, '캡쳐본 모음', '11차_의견_반영'); os.makedirs(CAP, exist_ok=True)
URL = '캡쳐본 모음/11차_의견_반영/'
HIT_XY = (710, 2340 - 1040)   # PlayTestRev11 의 hitpos 로그 (적 (1.7, 0.8) 의 화면 자리, 아래에서 1040)


def shot(src, name, tag, w=330, crop=None):
    p = os.path.join(src, name + '.png')
    if not os.path.exists(p): return None
    im = Image.open(p).convert('RGB')
    if crop: im = im.crop(crop)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    im.save(os.path.join(CAP, tag + '_' + name + '.jpg'), quality=86); return URL + tag + '_' + name + '.jpg'


def fig(u, c): return f'<figure><a href="{u}"><img loading="lazy" src="{u}" alt="{E(c)}"></a><figcaption>{E(c)}</figcaption></figure>' if u else f'<figure class="none"><figcaption>{E(c)} (없음)</figcaption></figure>'


def pair(title, figs): return f'<div class="pair"><h3>{E(title)}</h3><div class="two">{"".join(figs)}</div></div>\n'


# ---- 타격감: 예전 / 이번 6장씩 두 줄 ----
def hit_strip():
    cx, cy = HIT_XY; rows = []
    for pre in ('v11_14_hitold_', 'v11_14_hit_'):
        fr = []
        for i in range(6):
            p = os.path.join(AFTER, f'{pre}{i}.png')
            if not os.path.exists(p): return None
            fr.append(Image.open(p).convert('RGB').crop((cx - 120, cy - 150, cx + 120, cy + 90)))
        rows.append(fr)
    w, h = rows[0][0].size; g = 6
    s = Image.new('RGB', (6 * (w + g) - g, 2 * (h + g) - g), (40, 32, 28))
    for r, fr in enumerate(rows):
        for i, f in enumerate(fr): s.paste(f, (i * (w + g), r * (h + g)))
    s.save(os.path.join(CAP, 'hit_strip.png')); return URL + 'hit_strip.png'


hs = hit_strip()
BAR = (0, 250, 1080, 460)   # 체력바 부분 (1080 x 2340)
fb = ''
fb += pair('① 스테이지 칸 접기 / 펼치기 (v11-stage)', [fig(shot(BEFORE_FB, 'v11_04_stage_card', 'b'), '전 (11차 — 늘 펼침)'), fig(shot(AFTER, 'v11_04_stage_card', 'a'), '뒤 — 펼침 + 아래 [접기]'), fig(shot(AFTER, 'v11_04b_stage_folded', 'a'), '뒤 — 접음 [펼치기]')])
old_gear = os.path.join(ROOT, '캡쳐본 모음', '11차_수정안', 'b_13_gear_tab.jpg')
fb += pair('② 카피 장비 능력치 칸 → 11차 전으로 (v11-font)', [fig(('캡쳐본 모음/11차_수정안/b_13_gear_tab.jpg' if os.path.exists(old_gear) else None), '11차 전'), fig(shot(BEFORE_FB, '13_gear_tab', 'b'), '11차 (흰 글자 · 테두리)'), fig(shot(AFTER, '13_gear_tab', 'a'), '지금 = 11차 전 모습')])
fb += pair('③ 보스 · 중간 보스 체력바 (v11-play)', [fig(shot(BEFORE_FB, '07_boss', 'b'), '전 — 보스 머리 위 작은 줄'), fig(shot(AFTER, '07_boss', 'a'), '뒤 — 화면 위 큰 체력바'), fig(shot(BEFORE_FB, '05_elite', 'b'), '전 — 중간 보스'), fig(shot(AFTER, '05_elite', 'a'), '뒤 — 보라 (중간 보스)')])
fb += pair('③ 체력바 확대', [fig(shot(AFTER, 'v11_12_boss_bar', 'z', 660, BAR), '보스 — 빨강 · 얼굴 · [보스] · 이름 · %'), fig(shot(AFTER, 'v11_11_elite_bar', 'z', 660, BAR), '중간 보스 30% 깎인 직후 — 깎인 만큼 흰 줄이 남았다 따라옴 · 10% 눈금')])
fb += pair('③ 큰 보스', [fig(shot(BEFORE_FB, '47_boss_big', 'b'), '전'), fig(shot(AFTER, '47_boss_big', 'a'), '뒤 (보스가 둘이면 먼저 나온 보스)')])
fb += f'<div class="pair"><h3>④ 타격감 (v11-play) — 맞은 직후 1/30초씩 6장 · 위 = 예전 · 아래 = 이번</h3>{fig(hs, "아래 줄: 찌그러졌다 튀어 오름 + 뒤로 살짝 밀림 (그림만) · 흰 번쩍 진하게") if hs else ""}</div>\n'

ART = [  # (전 이름, 뒤 이름, 설명)
    ('art_10_title', 'art_10_title', '타이틀 — 새 지구 (대륙 · 유자 온천 호수)'),
    ('art_01_lobby', 'art_01_lobby', '로비 — 새 지구 · 온천 김 그림'),
    ('v11_10_battle', 'v11_10_battle', '전투 바닥 — 집 · 관제탑 → 유자 온천 + 아기 카피바라 4마리 · 넓은 돔'),
    ('art_05_dome_frost', 'art_05_dome_frost', '얼음 돔'),
    ('art_05_dome_prism', 'art_05_dome_prism', '무지개 돔'),
    ('art_05_dome_thorn', 'art_05_dome_thorn', '가시 돔'),
    ('art_05_dome_bloom', 'art_05_dome_bloom', '꽃 돔'),
    ('art_05_dome_starsea', 'art_05_dome_starsea', '별바다 돔'),
    ('art_05_dome_gold', 'art_05_dome_gold', '황금 돔'),
    ('art_02_tab6_looks', 'art_02_tab6_looks', '외형 탭 — 돔 목록 그림 (framed 7장)'),
    ('r9_01_prologue_narr', 'r9_01_prologue_narr', '처음 스토리 1컷'),
    ('r9_02_prologue_rabbit', 'r9_02_prologue_rabbit', '처음 스토리 — 달토끼'),
    ('r9_03_prologue_queen', 'r9_03_prologue_queen', '처음 스토리 — 젤리 여왕'),
    ('r9_04_prologue_capy', 'r9_04_prologue_capy', '처음 스토리 — 대장 카피 (7 · 8컷은 아직 그림 없음)'),
    ('v11_05_story_replay', 'v11_05_story_replay', '[스토리 다시 보기]'),
]
art = ''.join(pair(c, [fig(shot(BEFORE_ART, b, 'b'), '전'), fig(shot(AFTER, a, 'a'), '뒤')]) for b, a, c in ART)


def li(i, tag, t, why=''): return f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{why}</span></span></label></li>\n'


ROWS = [
    ('v11-speed', '"상관없음 — 접속만 해 주는 테스트"', '<b>그대로</b> — 배속은 광고 제거를 산 사람만 (Speed_Need_NoAds 1)'),
    ('v11-dome', '"돔 자동효과는 없음 — 모두 수동 액티브 단추로"', '<b>이미 그렇게 되어 있음</b> — 확인만 (예전 자동 효과 4개는 11차에서 뺌, 별바다 · 황금 돔도 단추)'),
    ('v11-stage', '"접기 // 펼치기 토글 단추가 필요"', '<b>넣음</b> — 칸 아래 가운데 [접기] / [펼치기]'),
    ('v11-font', '"다른 부분은 OK, 카피 장비 능력창은 이전으로"', '<b>되돌림</b> — 장비 탭 능력치 6칸만 11차 전 모습 (이름 26 · 값 32 갈색 · 테두리 없음). 다른 글자 크기는 11차 그대로'),
    ('v11-look', '"문제 없음"', '그대로'),
    ('v11-art', '"리소스 올라오면 바로 적용"', '<b>넣음</b> — Antigravity 25장 (아래 ⑤). 남은 스토리 5컷은 파일만 넣으면 바로 나옴'),
    ('v11-play', '"보스와 중간보스 체력바 퀄리티 업 · 적 타격감 부족"', '<b>넣음</b> — 큰 체력바 + 타격감 · 화면 흔들림 (아래 ③ ④)'),
]
table = ''.join(f'<tr><td>{a}</td><td>{E(b)}</td><td>{c}</td></tr>' for a, b, c in ROWS)

CFG = [('Boss_Bar_On', '1', '큰 체력바 (0 = 예전처럼 머리 위 작은 줄만)'),
       ('Boss_Bar_Trail_Wait', '0.35', '깎인 뒤 흰 줄이 따라오기 시작할 때까지 초'),
       ('Hit_Fx_On', '1', '타격감 (0 = 예전)'),
       ('Hit_Punch', '0.16', '찌그러짐 크기 — 일반 적 기준, 중간 보스 x0.5 · 보스 x0.35 · 치명 x1.6'),
       ('Hit_Recoil', '0.09', '뒤로 밀리는 그림 거리(칸) — 중간 보스 x0.4 · 보스 x0.25 · 치명 x1.6'),
       ('Hit_Shake', '1', '화면 흔들림 (0 = 끔) — 치명타가 보스 · 중간 보스에 맞을 때 살짝, 보스 · 중간 보스를 잡을 때 크게')]
cfg = ''.join(f'<tr><td><code>{a}</code></td><td>{b}</td><td>{E(c)}</td></tr>' for a, b, c in CFG)

body = f"""</head><body><main>
<h1>11차 결과 의견 반영 + 11차 그림</h1>
<p class="note">2026-12-02 밤 · <code>11차_수정안_결과.html</code> 의견 7칸 + Antigravity <code>요청 사항/11차_아트/</code> 25장</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>

<div class="tip blue"><b>먼저 알려 드릴 것 (제 해석)</b><ul>
<li><b>체력바 · 타격감은 직접 요청이라 바로 만들었습니다</b> (원래 아트 · 기획은 Gemini 몫). 새 그림 없이 지금 UI 그림을 조합했고, 세기 · 시간 숫자는 제가 정한 첫 값입니다 — 아래 Config 표 한 줄씩으로 바꿀 수 있습니다.</li>
<li><b>타격감은 그림만</b> 바뀝니다 — 적의 실제 자리 · 피해 · 난수는 그대로라 <b>밸런스는 같은 씨앗에서 같은 결과</b>로 확인했습니다 (아래 밸런스). 화면 흔들림도 그릴 때만 카메라를 움직입니다.</li>
<li><b>접기는 처음엔 펼침이고, 누른 상태를 폰에 기억</b>합니다. 접으면 일반 몬스터 · 중간 보스 · 보스 줄만 숨기고 <b>기믹 설명 · 약점 · 저항은 남깁니다</b>.</li>
<li><b>"카피 장비 능력창" = 장비 탭 위 능력치 6칸</b>으로 읽었습니다 (공격력 · 기지 체력 · 받는 피해 · 치명 확률 · 치명 피해 · 공격 속도).</li>
<li>보스와 중간 보스가 같이 있으면 <b>큰 체력바는 보스</b>를 보여 주고, 중간 보스는 머리 위 작은 줄로 돌아갑니다. 큰 바에 나온 적은 머리 위 작은 줄을 숨깁니다.</li>
<li><b>온천 김 그림</b>은 명세대로 steam.png 를 씁니다 (없으면 예전 연기 그림).</li>
</ul></div>

<h2>의견 7칸</h2><table><tr><th>칸</th><th>의견</th><th>한 일</th></tr>{table}</table>

<h2>화면 전 · 뒤 (누르면 크게)</h2>{fb}

<h2>⑤ 11차 그림 25장 (Antigravity)</h2>
<p>Bg 10장 (earth_big · ground_earth_v · dome 8장) · Icon 7장 (framed_*) · Fx 1장 (steam) · Story 7장 (pro_01 ~ pro_06 · epi_02). 크기는 모두 예전 그림과 같고 코드는 온천 김 1줄만 고쳤습니다. 아직 없는 컷(pro_07 · pro_08 · epi_01 · epi_03 · epi_04)은 액자를 숨긴 채 나옵니다.</p>
{art}

<h2>새 Config (모두 Config.xlsx)</h2><table><tr><th>이름</th><th>값</th><th>뜻</th></tr>{cfg}</table>

<h2>밸런스 (공식 씨앗 18판)</h2><p>{BALS}</p>

<h2>확인</h2>
<ul class="todo">
{li('fb-fold', '확인', '스테이지 칸 [접기] / [펼치기] 자리 · 모양', '접어도 기믹 설명 · 약점은 남김')}
{li('fb-gear', '확인', '장비 탭 능력치 칸이 원하신 "이전" 모습인지')}
{li('fb-bar', '확인', '보스 · 중간 보스 큰 체력바', '더 원하는 것(보스 이름 아래 단계 · 남은 체력 숫자 등)이 있으면 의견에')}
{li('fb-hit', '확인', '타격감 세기 (찌그러짐 · 밀림 · 번쩍)', '약하면 Hit_Punch 0.16 → 0.22 · Hit_Recoil 0.09 → 0.12 처럼 숫자로 말씀해 주셔도 됨')}
{li('fb-shake', '확인', '화면 흔들림 (치명타가 보스에 맞을 때 · 보스를 잡을 때)', '불편하면 Hit_Shake 0')}
{li('fb-art', '확인', '새 지구 · 온천 바닥 · 넓은 돔 · 스토리 컷', '그림 수정은 Gemini 몫 — 의견을 적어 주시면 전달')}
</ul>

<h2>시험</h2><p>{E(TESTS)}</p>
<p class="note">표 = <code>tools/rev11_tables.py</code> (Config 6 · 글자 3 추가) · 보고서 = <code>tools/report_rev11fb.py</code> · 시험 검사 줄은 <code>PlayTest.RunRev11</code> (체력바 · 타격감 · 흔들림 · 접기 · 장비 능력치) — 체력바 중 시험 동안만 터렛을 빼 둠.</p>
"""
tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>11차 결과 의견 반영</title>', tpl[:tpl.index('<h1>')]).replace('</head><body><main>', '')
head = head.replace('</style>', '  .pair h3{font-size:15px;margin:18px 0 6px}.two{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-start}.two figure{max-width:680px;margin:0}.w{color:#b0432f}figure.none{width:330px;min-height:60px;border:1px dashed #ccc;display:flex;align-items:center;justify-content:center}\n</style>', 1)
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-rev11fb-1202'", tpl[tpl.index('<script>'):])
with open(os.path.join(ROOT, '11차_의견_반영_결과.html'), 'w', encoding='utf-8') as f: f.write(head + body + script)
print('ok', len(ART), hs is not None)
