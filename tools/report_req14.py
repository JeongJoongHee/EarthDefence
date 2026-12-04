# -*- coding: utf-8 -*-
"""12-04 요청 사항_14 (사용자 pptx 4장, 10가지) → 요청사항_14_결과.html
 (키 earthdef-req14-1204, 캡처 캡쳐본 모음/요청사항_14/)
사용: PYTHONUTF8=1 python tools/report_req14.py <고치기 전 캡처 폴더> "<시험 한 줄>"
 뒤 캡처 = Earth_Defence/Logs/PlayTest (PlayTest.RunR14 가 찍은 r14_*)
 탈것 능력치 표 = tools/rev11_tables.py 의 MOUNT_11 (예전) · MOUNT (지금)"""
import os, sys, re, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BEFORE, TESTS = sys.argv[1], sys.argv[2]
AFTER = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'PlayTest')
CAP = os.path.join(ROOT, '캡쳐본 모음', '요청사항_14'); os.makedirs(CAP, exist_ok=True)
URL = '캡쳐본 모음/요청사항_14/'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import rev11_tables as RT


def shot(src, name, tag, w=330, crop=None):
    p = os.path.join(src, name + '.png')
    if not os.path.exists(p): return None
    im = Image.open(p).convert('RGB')
    if crop: im = im.crop(crop)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    im.save(os.path.join(CAP, tag + '_' + name + '.jpg'), quality=86); return URL + tag + '_' + name + '.jpg'


def fig(u, c): return f'<figure><a href="{u}"><img loading="lazy" src="{u}" alt="{E(c)}"></a><figcaption>{E(c)}</figcaption></figure>' if u else f'<figure class="none"><figcaption>{E(c)} (없음)</figcaption></figure>'


def pair(title, figs): return f'<div class="pair"><h3>{title}</h3><div class="two">{"".join(figs)}</div></div>\n'


def B(n, c, **k): return fig(shot(BEFORE, n, 'b', **k), c)
def A(n, c, **k): return fig(shot(AFTER, n, 'a', **k), c)


HP = (330, 2150, 750, 2340)      # 기지 체력바 부분 (1080 x 2340)
fb = ''
fb += pair('① 로비 스테이지 칸 (시안대로)', [B('18_lobby_battle', '전 — 칸 안에 기믹 · 몬스터 · 보스 · 약점 (788)'), A('r14_01_stage_card', '뒤 — 이름 · ◀ 별 3칸 ▶ · [보통][엘리트] · [스테이지 정보][스토리] · 아래 전투력 (452)')])
fb += pair('① [스테이지 정보] 누르면 몬스터 정보 팝업', [B('18d_lobby_enemies_open', '전 — 로비 칸 안'), A('r14_02_stage_info', '뒤 — 스테이지 1 팝업'), A('r14_03_stage_info_11', '뒤 — 기믹 · 중간 보스 있는 스테이지 11')])
fb += pair('② 전투력 — 위로 · 심플하게', [B('v12_15d_turret_cp', '전 — 터렛 탭 기지 칸 안 · 금빛 네온 테두리'), A('r14_04_turret_cp', '뒤 — 목록 판 위 가운데 · 빛 테두리 뺌'), B('v12_15a_lobby_cp', '전 — 전투 탭'), A('r14_06_gear_cp', '뒤 — 장비 탭 (같은 알약)')])
fb += pair('③ 터렛 정보 창 "능력" 띠 — 타원 → 직사각형', [B('71_turret_info', '전'), A('r14_05_turret_info', '뒤')])
fb += pair('④ 외형 미리 보기 — 액티브 글씨 잘림', [B('v11_07_looks_costume', '전 — 한 줄이라 오른쪽이 잘림'), A('r14_07_looks_preview', '뒤 — [액티브] 딱지 + 이름 / 아래 효과 (가장 긴 "카피 대왕")'), A('r14_08_looks_costume_rows', '뒤 — 코스튬 목록도 같은 모양')])
fb += pair('⑤ 기지 외형(돔) 액티브 — 보기 좋게', [B('88_looks_base', '전 — "액티브(2회): 5초간 …" 한 줄'), A('r14_09_looks_domes', '뒤 — [액티브 2회] 딱지 + 이름(주황) / 효과')])
fb += pair('⑥ 탈것 능력치 — 보호막 · 방어력 → 공격', [B('v11_08_looks_mount', '전'), A('r14_10_looks_mounts', '뒤')])
fb += pair('⑦ 기지 에너지바', [B('v12_07_skill_corners', '전 (아래 가운데 흰 판)', w=420, crop=HP), A('r14_11_hp_full', '뒤 — 가득 (초록)', w=420, crop=HP), A('r14_12_hp_low', '뒤 — 20% (빨강 · 하트 두근, 분홍은 깎인 만큼 따라오는 줄)', w=420, crop=HP)])
fb += pair('⑧ 게임 끝 결과 창', [B('r8_11_result_win', '전 — 성공'), A('r14_14_result_win', '뒤 — 성공'), B('r8_12_result_lose', '전 — 실패'), A('r14_15_result_lose', '뒤 — 실패')])
fb += pair('⑨ 대화창 글 — 아래로', [B('v12_06_story', '전 — 칸 위에 붙음'), A('r14_16_story', '뒤 — 이름표 아래 ~ 단추 위 칸의 가운데')])
fb += pair('⑩ 카드 새로고침 — 무료 없음 · 광고', [B('rw_2_first_pick', '전 — 첫 번은 무료'), A('r14_13_refresh_ad', '뒤 — 광고 그림 · "광고 새로고침 남은 횟수 2/2"')])

# 탈것 표
PN = {'base_atk': '기지 공격력', 'cd': '공격 속도', 'crit': '치명 확률', 'crit_dmg': '치명 피해', 'base_hp': '기지 체력', 'shield_pct': '시작 보호막', 'reduce': '방어력', None: ''}
def stat(k, v): return '' if not k else f'{PN[k]} +{v:g}' + ('' if k == 'reduce' else '%')
def pts(r): return RT.PT.get(r[2], 0) * (r[3] or 0) + RT.PT.get(r[4], 0) * (r[5] or 0)
mrows = ''
for k, old in RT.MOUNT_11.items():
    new = RT.MOUNT[k]
    if old == new: continue
    mrows += f'<tr><td>{k}</td><td>{stat(old[2], old[3])} · {stat(old[4], old[5])}</td><td><b>{stat(new[2], new[3])} · {stat(new[4], new[5])}</b></td><td>{pts(old):.2f} → {pts(new):.2f}</td></tr>'


def li(i, tag, t, why=''): return f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{why}</span></span></label></li>\n'


body = f"""</head><body><main>
<h1>요청 사항_14 반영 결과</h1>
<p class="note">2026-12-04 · <code>요청 사항/요청 사항_14.pptx</code> 4장 · 10가지 모두 반영 · AAB 는 굽지 않음</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>

<div class="tip blue"><b>먼저 알려 드릴 것 (제 해석)</b><ul>
<li><b>직접 요청이라 UI 모양 · 탈것 숫자도 제가 정한 첫 값</b>으로 바로 넣었습니다 (원래 아트 · 밸런스는 Gemini 몫). 마음에 안 드는 곳은 아래 확인 칸에 적어 주세요.</li>
<li><b>스테이지 칸</b>: 시안대로 칸을 작게 줄이고, 예전 칸 안에 있던 <b>기믹 설명 · 일반 몬스터 · 중간 보스 · 보스 · 약점</b>을 모두 [스테이지 정보] 팝업으로 옮겼습니다. 11차 때 넣은 [접기] 단추는 필요 없어져 뺐습니다. 깬 적 없는 스테이지는 별 3칸이 어두운 빈 별로 보입니다.</li>
<li><b>전투력 "상단 배치"</b> = 터렛 탭에서 기지 칸 안에 있던 것을 목록 판 위 가운데로 올렸습니다. 전투 탭은 시안대로 스테이지 칸 바로 아래, 장비 탭은 자리 그대로이고 세 곳 모두 같은 심플한 알약(어두운 갈색 + 연한 금색 글자, 빛 테두리 없음)입니다. 전투력이 오를 때 뜨는 토스트는 그대로 두었습니다.</li>
<li><b>탈것 능력치</b>: 시작 보호막 → <b>치명 확률</b>, 방어력 → <b>기지 공격력</b>으로, 외형 능력치 명세의 점수(1단위 가중치)가 같게 바꿨습니다 (0.5 단위 반올림). 체력 · 공격 속도는 그대로입니다. 아래 표 참고 — 등급별 전투력 예산은 그대로라 <b>방어 쪽이 약해지고 화력이 조금 오릅니다</b>. 밸런스를 다시 재 보지는 않았습니다.</li>
<li><b>무료 새로고침 없음</b>: 판마다 무료 1번 + 광고 1번이던 것을 <b>광고 2번</b>으로 바꿨습니다 (새로고침 수는 그대로). 광고 1번만 원하시면 Config <code>Refresh_Ad</code> 1. 회로 · 외형의 "새로고침 +N" 효과는 예전처럼 무료로 남겼습니다.</li>
<li><b>에너지바 · 결과 창 퀄업</b>은 새 그림 없이 지금 UI 그림을 조합했습니다. 체력바 = 큰 하트 + 굵은 줄 위 숫자 · 남은 비율 색 (50% 위 초록 · 25% 위 노랑 · 그 아래 빨강) · 30% 아래면 하트가 두근. 결과 창 = 정보 칸 3개 (스테이지 · 처치 · 레벨, 무한 모드는 버틴 시간) + [획득 보상] 줄마다 아이콘 칸 · 이름 · 큰 숫자.</li>
<li><b>대화창 글</b>은 이름표 아래 ~ 단추 줄 위 칸의 <b>세로 가운데</b>에 놓았습니다 (예전 = 칸 맨 위에 붙음). 해설 줄은 예전처럼 가운데.</li>
</ul></div>

<h2>화면 전 · 뒤 (누르면 크게)</h2>{fb}

<h2>⑥ 탈것 능력치 바꾼 12종</h2>
<p>그대로 = 탈것 없음 · 마법 빗자루 · 코기 · 비행기 · 티라노 (원래 공격 · 체력 쪽)</p>
<table><tr><th>탈것</th><th>전</th><th>뒤</th><th>점수 (명세 가중치)</th></tr>{mrows}</table>

<h2>바뀐 표 값</h2>
<table><tr><th>표</th><th>이름</th><th>전 → 뒤</th></tr>
<tr><td>Config</td><td><code>Refresh_Free</code></td><td>1 → 0 (무료 새로고침 없음)</td></tr>
<tr><td>Config</td><td><code>Refresh_Ad</code></td><td>1 → 2 (광고 새로고침)</td></tr>
<tr><td>Look</td><td>Mount 12줄 Stat1/Val1 · Stat2/Val2</td><td>위 표</td></tr>
<tr><td>String</td><td>새 10줄</td><td>stage_info · look_active_tag · frame_active_tag · res_* 6 · refresh_ad 글 바꿈 ("무료 먼저" 뺌)</td></tr>
</table>

<h2>확인</h2>
<ul class="todo">
{li('r14-stage', '확인', '스테이지 칸 · [스테이지 정보] 팝업이 시안과 같은지', '스테이지 이름 위 "스테이지 N · 최고 기록" 줄은 남겨 둠')}
{li('r14-cp', '확인', '전투력 알약 (자리 · 심플한 정도)', '오를 때 토스트(금빛)도 심플하게 바꿀지')}
{li('r14-tag', '확인', '터렛 정보 창 직사각형 띠')}
{li('r14-active', '확인', '코스튬 · 돔 액티브 표시')}
{li('r14-mount', '결정', '탈것 능력치 (보호막 → 치명 확률 · 방어력 → 기지 공격력)', '다른 키(치명 피해 · 공격 속도)를 원하시면 탈것별로 적어 주세요 · 밸런스 다시 재기는 Gemini 에 넘길지')}
{li('r14-hp', '확인', '기지 에너지바')}
{li('r14-result', '확인', '결과 창')}
{li('r14-story', '확인', '대화창 글 위치')}
{li('r14-refresh', '결정', '광고 새로고침 횟수', '추천 = 2번 (지금, 예전 무료 1번을 광고로) · 1번만이면 Refresh_Ad 1')}
</ul>

<h2>시험</h2><p>{E(TESTS)}</p>
<p class="note">표 = <code>tools/rev11_tables.py</code> (Config 2 · 글자 10 · 탈것 12) · 보고서 = <code>tools/report_req14.py</code> · 새 시험 = <code>PlayTest.RunR14</code> (Editor/PlayTest14.cs) · 옛 시험 중 스테이지 칸 · 탈것 능력치 · 새로고침을 보던 줄은 새 모양으로 고침.</p>
"""
tpl = open(os.path.join(ROOT, '11차_의견_반영_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>요청 사항_14 반영 결과</title>', tpl[:tpl.index('<h1>')]).replace('</head><body><main>', '')
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-req14-1204'", tpl[tpl.index('<script>'):])
with open(os.path.join(ROOT, '요청사항_14_결과.html'), 'w', encoding='utf-8') as f: f.write(head + body + script)
print('ok', mrows.count('<tr>'))
