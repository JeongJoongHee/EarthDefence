# -*- coding: utf-8 -*-
"""12-02 11차 수정안 반영 → 11차_수정안_결과.html (키 earthdef-rev11-r-1202, 캡처 캡쳐본 모음/11차_수정안/)
사용: PYTHONUTF8=1 python tools/report_rev11.py <고치기 전 캡처 폴더> "<시험 한 줄>" "<밸런스 한 줄>"
 뒤 캡처 = Earth_Defence/Logs/PlayTest (시험 Run · RunRev11 · RunR11 · RunCard6 · RunRework 가 찍은 것)
 밸런스 자료 = Earth_Defence/Logs/Bal/rework_rv11.json (공식 씨앗 18판) · 비교 = rework_xb2.json (11차 전)"""
import os, sys, re, json, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BEFORE, TESTS, BALS = sys.argv[1], sys.argv[2], sys.argv[3]
AFTER = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'PlayTest')
CAP = os.path.join(ROOT, '캡쳐본 모음', '11차_수정안'); os.makedirs(CAP, exist_ok=True)
URL = '캡쳐본 모음/11차_수정안/'


def shot(src, name, w=360):
    p = os.path.join(src, name + '.png')
    if not os.path.exists(p): return None
    im = Image.open(p).convert('RGB'); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    tag = ('b_' if src == BEFORE else 'a_') + name
    im.save(os.path.join(CAP, tag + '.jpg'), quality=86); return URL + tag + '.jpg'


def fig(u, c): return f'<figure><a href="{u}"><img loading="lazy" src="{u}" alt="{E(c)}"></a><figcaption>{E(c)}</figcaption></figure>' if u else f'<figure class="none"><figcaption>{E(c)} (없음)</figcaption></figure>'


PAIRS = [  # (전, 뒤, 설명)
    ('18_lobby_battle', 'v11_04_stage_card', '로비 스테이지 칸 (#3 #4) — 늘 펼침 · 가운데 · 추천 터렛 없음 · 강조 테두리 · 오른쪽 위 [스토리 다시 보기]'),
    ('18b_lobby_elite', 'v11_06_stage_elite', '엘리트 (#3) — 엘리트용 기믹 설명 + 보상 줄 · 보라 테두리'),
    ('art_10_title', 'v11_01_title', '타이틀 (#12 · #1) — 대장 카피 1.3배 · 온천 김'),
    ('r9_01_prologue_narr', 'v11_05_story_replay', '스토리 (#11 · #2) — [이전] / [다음] · 줄 번호 (컷 그림은 아직 없음 → 액자 숨김)'),
    ('r10_01_looks_costume', 'v11_07_looks_costume', '코스튬 (#7 · #8 · #13) — 등급 순 · 장비 등급 색 테두리 · 액티브 줄'),
    ('r10_03_looks_mount', 'v11_08_looks_mount', '탈것 (#8) — 등급 순 · 테두리'),
    ('r10_02_looks_preview', 'v11_09_preview_onsen', '미리 보기 — 등급 · 액티브 · [지금 모습으로]'),
    ('04_battle_full', 'v11_10_battle', '전투 (#4 #13 #16) — 약점 배지 · 왼쪽 = 코스튬 액티브 · 속도 자물쇠 (기본 돔은 오른쪽 단추 없음)'),
    ('r11_2_skills', 'r11_2_skills', '돔 액티브 (#6 #14) — 얼음 돔 "얼음 파동" 남은 횟수'),
    (None, 'r11_4_costume_active', '코스튬 액티브 (#13) — 온천 유자 "황금 유자 온천"'),
    ('c6_2_laser_slime', 'v11_03_slime', '끈끈이 (#15) — 본체 0.32 · 테두리 0.48 · 운석보다 아래'),
    ('19b_turret_info', '19b_turret_info', '터렛 정보 (#9 #10) — 짧은 글 · 큰 글자'),
    ('13_gear_tab', '13_gear_tab', '장비 탭 (#4 #9) — 능력치 숫자 강조'),
    ('20_lobby_mission', '20_lobby_mission', '미션 (#9)'),
    ('08_result_win', '08_result_win', '결과 창 (#4) — 보상 칸 금빛 테두리'),
]
pairs = ''
for b, a, c in PAIRS:
    pairs += f'<div class="pair"><h3>{E(c)}</h3><div class="two">{fig(shot(BEFORE, b) if b else None, "전")}{fig(shot(AFTER, a), "뒤")}</div></div>\n'


def li(i, tag, t, why=''): return f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{why}</span></span></label></li>\n'


ROWS = [
    ('#1', '지구를 더 지구스럽게 + 온천 김', '<b>김 넣음</b> (로비 · 타이틀 · 전투, Config Earth_Steam_On) · <span class="w">지구 그림 earth_big 은 Gemini 몫 — 대기</span>'),
    ('#2', '스토리 카툰 컷', '<b>코드 · 표 넣음</b> — Story Cut 칸 (처음 13줄 = 8컷 · 엔딩 4줄), 액자 · 번호 · 올라오며 나타남 · <span class="w">그림 12장 Art/Story/ 대기 — 없으면 액자 숨김 (오류 없음)</span>'),
    ('#3', '스테이지 정보 UI', '<b>넣음</b> — 늘 펼침 · 기믹 : 설명 · 일반 몬스터 / 중간 보스 / 보스 가운데 · 약점 · 저항 배지 · 추천 터렛 화면에서 뺌(표 Counter 칸은 남김) · 보통/엘리트 설명 따로'),
    ('#4', '중요 정보 크게 + 강조 테두리', '<b>넣음</b> — EmphLabel · FrameBox: 기믹 상자 · 보스 줄 · 약점 배지 · 전투 약점 · 결과 보상 칸 · 첫 클리어 34 · 장비 능력치 36'),
    ('#5 #17', '기지 집 → 유자 온천 · 아기 카피바라 · 돔 넓게', '<b>빛 폭만 넓힘</b> (전투 돔 둘레 빛 21 x 8.5) · <span class="w">ground_earth_v · dome 8장 · framed 7장은 Gemini 몫 — 대기</span>'),
    ('#6 #14', '돔 능력 = 단추로 2번', '<b>넣음</b> — 얼음 3초 빙결 · 무지개 5초 공격력 +100% · 가시 5초 무적 · 꽃 20% 회복 · 별바다 · 황금도 액티브. 기본 돔은 단추 없음 · 예전 자동 효과(반격 · 버티기 · 별똥별 비 · 골드)는 뺌'),
    ('#7 #8', '코스튬 · 탈것 등급 · 테두리', '<b>넣음</b> — 5등급 · 가격 · 능력치 (명세 표 그대로) · 목록 등급 순 · 장비 등급 색 테두리 (영웅 이상 숨쉬는 빛 · 전설 반짝)'),
    ('#9', '작은 글씨 키우기', '<b>넣음</b> — 20~26 → 26~28 (칸이 좁으면 28 x 0.75 까지 저절로 줄임) · 제목 · 이름 34~44. 화면 7탭 + 전투에서 21 아래 글자 0곳 (시험)'),
    ('#10', '~요 장문 → 짧은 단문', '<b>넣음</b> — 터렛 Info 18 · 카드 24 · 스킨 16 · 글자 표 명세 대조표 그대로'),
    ('#11', '스토리 [이전] [다음]', '<b>넣음</b> — 첫 줄에선 [이전] 꺼짐 · "n / N" · 로비 스테이지 칸 [스토리 다시 보기] (스테이지 1 = 처음 스토리부터, 끝나면 로비 그대로)'),
    ('#12', '타이틀 카피바라 1.3배', '<b>넣음</b> — Config Title_Walker_Scale 1.3 (탈것 · 총 포함, 로비에선 1)'),
    ('#13', '버닝 = 코스튬 액티브', '<b>넣음</b> — 27종 모두 (Look 표 Skill_*), 왼쪽 단추 그림 = 지금 모습 · 이름 = 스킬 이름'),
    ('#15', '끈끈이 반투명', '<b>넣음</b> — Slime_Alpha 0.32 · Slime_Rim_Alpha 0.48 · 바닥층 3 (운석 10 아래) · 감속선 장판도 Field_Alpha 0.35'),
    ('#16', '배속 = 광고 제거만', '<b>넣음</b> — 없으면 x1 + 자물쇠 + 안내 · 있으면 x1 → x1.5 → x2 (x0.5 는 Speed_Allow_Half 1 일 때만) · 광고 제거 설명 "광고 없이 즉시 보상, 전투 배속 해금"'),
]
table = ''.join(f'<tr><td>{a}</td><td>{E(b)}</td><td>{c}</td></tr>' for a, b, c in ROWS)

ART = [('earth_big.png', 'Art/Bg', '1080x760', '로비 · 타이틀 큰 지구 (대륙 · 구름 · 노천 유자 온천)'),
       ('ground_earth_v.png', 'Art/Bg', '1080x700', '전투 바닥 (집 2채 · 관제탑 → 유자 온천 + 아기 카피바라 4마리)'),
       ('dome.png + dome_basic/prism/starsea/frost/thorn/bloom/gold.png (8장)', 'Art/Bg', '1080x560', '넓은 돔 (가로 반경 330 → 496px)'),
       ('framed_*.png (7장)', 'Art/Icon', '380x210', '외형 목록 돔 그림'),
       ('pro_01 ~ pro_08 · epi_01 ~ epi_04 (12장)', 'Art/Story', '920x820', '스토리 카툰 컷 — Story 표 Cut 칸 이름 그대로'),
       ('(제안) 온천 김 전용 그림', 'Art/Fx', '-', '지금은 Fx/puff(회색 육각 연기)를 크림색으로 씀 — 어두운 하늘에서 연기처럼 보임')]
art = ''.join(f'<tr><td><code>{E(a)}</code></td><td>{b}</td><td>{c}</td><td>{E(d)}</td></tr>' for a, b, c, d in ART)

body = f"""</head><body><main>
<h1>11차 수정안 — 반영 결과</h1>
<p class="note">2026-12-02 · <code>요청 사항/11차_수정안_기획서.md</code> (Antigravity, 17개 항목) 중 코드 · 표 · 화면(트랙 1)을 모두 넣었습니다. 새 그림(트랙 2)은 Gemini 가 그리면 코드 수정 없이 바로 보입니다.</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>

<div class="tip blue"><b>먼저 알려 드릴 것 (제 해석)</b><ul>
<li><b><code>11차_수정안_기획서.html</code> 의 결정 칸이 모두 비어 있어서 명세의 기본값 · 추천값 그대로</b> 넣었습니다.</li>
<li><b>배속은 광고 제거를 산 사람만</b> — 지금 폰에서는 결제가 아직 꺼져 있어(라이선스 키 없음) 테스터는 배속을 못 씁니다. 비공개 테스트 동안 열어 두려면 Config <code>Speed_Need_NoAds</code> 0 하나로 됩니다.</li>
<li><b>돔의 예전 자동 효과는 모두 뺐습니다</b> (가시 반격 · 무지개 버티기 · 별바다 별똥별 비 · 황금 골드). 명세 표에 없던 <b>별바다 · 황금 돔도 같은 방식(단추 2번)</b>으로 바꿨습니다 — 별바다 = 전체 유성 폭격, 황금 = 정지 + 8초 골드 2배.</li>
<li><b>꽃 돔은 체력이 가득이면 눌러도 횟수를 쓰지 않습니다</b> (안내만, 요청 밖).</li>
<li>스테이지 칸 <b>[스토리 다시 보기]</b> 는 명세 2.2절대로 넣었고, 다시 보기는 전투를 시작하지 않고 로비로 돌아옵니다.</li>
<li>작은 글자는 "칸이 좁으면 28 의 0.75 배까지 저절로 줄임" 으로 했습니다 (글자가 칸 밖으로 나가지 않게).</li>
<li>기믹 · 보스 이름 등 <b>기획 · 밸런스 값은 명세 그대로</b>이고 제가 바꾼 숫자는 없습니다.</li>
</ul></div>

<h2>17개 항목</h2><table><tr><th>번호</th><th>요청</th><th>한 일</th></tr>{table}</table>

<h2>밸런스 (공식 씨앗 18판)</h2>
<p>{BALS}</p>
<p class="note">대장 카피 버닝이 바뀌고(8초 x2 공속 x1.5 피해 → 6초 공속 +60% 피해 +25%) 기본 돔의 얼음 파동이 사라져서 다시 쟀습니다. 터렛 세기(k50 · 돌파 A/B)는 터렛 · 카드 값이 안 바뀌어 지난 측정 그대로입니다. 값은 바꾸지 않았고, 어긋난 것은 Gemini 에 넘길 자료입니다.</p>

<h2>Gemini 가 그릴 그림 (트랙 2)</h2>
<table><tr><th>파일</th><th>폴더</th><th>크기</th><th>쓰는 곳</th></tr>{art}</table>
<p class="note">사용자가 저장 경로를 정해 주시면 Antigravity 가 그리고, 들어오면 제가 넣고 같은 장면을 다시 찍어 비교합니다.</p>

<h2>화면 전 · 뒤 (누르면 크게)</h2>{pairs}

<h2>확인</h2>
<ul class="todo">
{li('v11-speed', '결정', '배속 잠금을 비공개 테스트 동안에도 켤지', '추천: 테스트 동안은 Speed_Need_NoAds 0 (결제가 꺼져 있어 아무도 못 씀) → 결제가 켜지는 판에서 1')}
{li('v11-dome', '확인', '돔 자동 효과를 모두 뺀 것 · 별바다 · 황금 돔도 단추로 바꾼 것')}
{li('v11-stage', '확인', '스테이지 칸 (늘 펼침 · 가운데 · 강조 상자)', '로비 아래 빈 곳이 넓어짐 — 위치를 내릴지 의견에')}
{li('v11-font', '확인', '글자 크기 · 짧은 글', '아직 작게 느껴지는 화면이 있으면 화면 이름을')}
{li('v11-look', '확인', '외형 등급 · 테두리 · 액티브 줄')}
{li('v11-art', '결정', '트랙 2 그림 저장 경로', '예: 요청 사항/11차_아트/ — Antigravity 에 전달')}
{li('v11-play', '확인', '직접 플레이 느낌 (코스튬 액티브 · 돔 2번)')}
</ul>

<h2>시험</h2><p>{E(TESTS)}</p>
<p class="note">표 = <code>tools/rev11_tables.py</code> (그 뒤에 iap1_tables · look_stats_tables · card6_tables · fix9_tables · story46_apply 를 다시 돌리면 11차 값이 되돌아감 → 그러면 rev11_tables.py 를 마지막에 다시) · 보고서 = <code>tools/report_rev11.py</code> · 새 시험 <code>PlayTest.RunRev11</code> (Editor/PlayTestRev11.cs).</p>
"""
tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>11차 수정안 반영 결과</title>', tpl[:tpl.index('<h1>')]).replace('</head><body><main>', '')
head = head.replace('</style>', '  .pair h3{font-size:15px;margin:18px 0 6px}.two{display:flex;gap:12px;flex-wrap:wrap}.two figure{max-width:360px;margin:0}.w{color:#b0432f}figure.none{width:360px;min-height:60px;border:1px dashed #ccc;display:flex;align-items:center;justify-content:center}\n</style>', 1)
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-rev11-r-1202'", tpl[tpl.index('<script>'):])
with open(os.path.join(ROOT, '11차_수정안_결과.html'), 'w', encoding='utf-8') as f: f.write(head + body + script)
print('ok', len(PAIRS))
