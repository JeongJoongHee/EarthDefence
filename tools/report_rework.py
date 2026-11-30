# -*- coding: utf-8 -*-
"""11-30 밸런스 리밸런싱 명세 반영 결과 → 밸런스_리밸런싱_반영_결과.html (키 earthdef-rework2-1130)
사용: PYTHONUTF8=1 python tools/report_rework.py "<시험 한 줄>"
 자료 = Earth_Defence/Logs/Bal/ turret_before1130 · turret_after1130 · feature_* · rework_after1130(스테이지 1 x16) · rework_s1_20 · rework_wa/wb/wc(가정) json
 머리 · 스타일 · 체크 스크립트는 탈것_이동효과_결과.html 것을 씀"""
import os, sys, re, json, html, shutil, csv, io, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '밸런스_리밸런싱_반영_결과.html')
CAP = os.path.join(ROOT, '캡쳐본 모음', '리밸런싱_1130')
BAL = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'Bal')
SHOT = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'PlayTest')
TESTS = sys.argv[1] if len(sys.argv) > 1 else ''
KEY = 'earthdef-rework2-1130'
E = html.escape
J = lambda n: json.load(open(os.path.join(BAL, n + '.json'), encoding='utf-8'))

os.makedirs(CAP, exist_ok=True)
SHOTS = [('rw_4_lobby_s1', '로비 스테이지 1 — 기믹 경고 · 약점/저항 · 추천 터렛'), ('rw_4_lobby_s8', '로비 스테이지 8 — 적 정보 펼침'), ('rw_4_lobby_s84', '로비 스테이지 84 — 복합 기믹 2줄'),
         ('rw_2_first_pick', '첫 레벨업 — 약점 터렛 확정 + 무료 새로고침'), ('rw_5_battle_s84', '전투 — 위 줄 아래 기믹 이름'), ('rw_6_pause_s84', '일시정지 — 기믹 설명'), ('rw_1_shield', '에너지 보호막(하늘색 고리)'), ('rw_7_battle_s7', '거대 괴수 — 왕관 3개')]
figs = ''
for n, c in SHOTS:
    s = os.path.join(SHOT, n + '.png')
    if os.path.exists(s): shutil.copy2(s, os.path.join(CAP, n + '.png'))
    figs += f'<figure><img src="캡쳐본 모음/리밸런싱_1130/{n}.png" alt="{E(c)}"><figcaption>{E(c)}</figcaption></figure>'

NAME = dict(guardian='대장 카피', rail='관통포', laser='레이저 포', drone='끈끈이 드론', hive='벌집', missile='유도 미사일', bolt='벼락탑', cannon='쾅쾅 대포', focus='집중 빔', vortex='소용돌이포', wheel='불바퀴', tesla='찌릿 코일')
DOC = dict(guardian=70, rail=120, laser=105.5, drone=52, hive=137.5, missile=125.6, bolt=115.4, cannon=131.7, focus=190.3, vortex=35, wheel=109.5, tesla=50)
a, b = J('turret_after1130'), J('turret_before1130')
g = lambda d, t: next(r for r in d if r['turret'] == t and r['cfg'] == 'base')
fa = {r['turret']: r for r in J('feature_after1130')}; fb = {r['turret']: r for r in J('feature_before1130')}
rows = ''
for t in NAME:
    x, y = g(a, t), g(b, t); d = x['one'] / DOC[t] - 1
    skip = t in ('vortex', 'wheel')
    note = '잴 수 없음 (아래 설명)' if skip else f'{x["one"]} ({d:+.0%})'
    if t == 'tesla': note += ' · 보스 혼자면 과부하로 +70%'
    rows += f'<tr><td>{NAME[t]}</td><td>{DOC[t]}</td><td class="{"" if skip else "ok" if abs(d) <= .15 else "warn"}">{note}</td><td>{y["dummy"]} → {x["dummy"]}</td><td>{fb[t]["k50"]:.2f}</td><td>{fa[t]["k50"]:.2f}</td></tr>'
ratio = lambda f: max(r['k50'] for r in f.values()) / min(r['k50'] for r in f.values())

S1 = {r['policy']: r for r in J('rework_after1130')}
base = J('rework_s1_20'); wa, wb, wc = J('rework_wa'), J('rework_wb'), J('rework_wc')


def cell(d, st, pol):
    r = next((r for r in d if r['stage'] == st and r['policy'] == pol), None)
    if not r: return '<td>-</td>'
    cls = 'ok' if r['win'] >= r['n'] * .5 else 'warn' if r['win'] else 'bad'
    if pol != 'counter': cls = 'ok' if r['win'] == 0 else 'warn'
    return f'<td class="{cls}">{r["win"]}/{r["n"]}<br><small>{r["time"]}초</small></td>'


st = list(csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig')))
old = list(csv.DictReader(io.StringIO(subprocess.run(['git', 'show', '88ae0e7:Earth_Defence/Assets/Resources/Tables/Stage.csv'], capture_output=True, cwd=ROOT).stdout.decode('utf-8-sig'))))
EL = dict(phys='물리', light='빛', grav='중력', fire='불', bolt='번개')
t20 = ''
for n in range(1, 21):
    s = st[n - 1]
    t20 += f'<tr><td>{n}</td><td>{E(s["Name"])}<br><small>{s["Gimmick"]} · 약점 {EL[s["Weak"]]}</small></td>' + ''.join(cell(base, n, p) for p in ('counter', 'random', 'avoid')) + ''.join(cell(d, n, p) for d in (wa, wb, wc) for p in ('counter', 'avoid')) + '</tr>'
chg = [f'{a1["Stage"]}({EL[a1["Weak"]]}→{EL[b1["Weak"]]})' for a1, b1 in zip(old, st) if a1['Weak'] != b1['Weak']]
boss = [f'{a1["Stage"]}' for a1, b1 in zip(old, st) if a1['Boss'] != b1['Boss']]

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>밸런스 리밸런싱 명세 반영 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', """  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6}
  table td small{color:var(--soft)} .shots2{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
  .shots2 figure{margin:0} .shots2 img{width:100%;border:4px solid #3b281c;border-radius:14px;display:block} .shots2 figcaption{font-size:14px;color:var(--soft);margin-top:4px}
  .tablewrap{overflow-x:auto}
</style>""")
script = re.sub(r"var KEY='[^']*'", f"var KEY='{KEY}'", tpl[tpl.index('<script>'):])

body = f"""<h1>밸런스 리밸런싱 명세 — 게임 반영 · 실측 결과</h1>
<p class="note">2026-11-30 · 요청: "밸런스 검증 문서 올렸어 이거 참고해서 데이터 수정해줘" · 원본 = <code>밸런스_검증_및_리밸런싱_기획명세.html</code> (Antigravity, 결정 5개 체크: 방안 B · 추천대로 · 제안대로 · 채택 · 채택)</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>

<div class="tip"><b>꼭 먼저: 명세 값 그대로는 스테이지 2부터 못 깹니다</b><ul>
<li>명세 값을 그대로 넣었고 시험 오류는 0 이지만, <b>실측 합격 기준(명세 5.3)은 통과하지 못했습니다.</b> 값은 제가 임의로 바꾸지 않았습니다.</li>
<li><b>스테이지 1</b> (새 세이브 · 16판씩): 카운터 {S1['counter']['win']}/16 (기준 8~12) · 아무거나 {S1['random']['win']}/16 (기준 0) · 카운터를 일부러 안 고름 {S1['avoid']['win']}/16 (기준 0). 이긴 판의 남은 체력은 카운터 {S1['counter']['hp'] * 100:.0f}% (기준 15~35%).</li>
<li><b>스테이지 2~5 · 8~10 · 12~15 · 18~20</b>: 카운터로도 0승, 대부분 <b>18~35초에 패배</b> (첫 터렛을 놓기도 전). 명세 3.2 의 권장 성장(기지 · 터렛 · 장비 공격력)을 넣고 잰 값입니다.</li>
<li><b>원인 1 — 처음 30초</b>: 판은 대장 카피 혼자 시작합니다. 대장 카피 초당 70% x 비약점 0.65 = 약 47 인데, 스테이지 2 나방은 초당 약 1.35마리 x 체력 231 = 312 가 나옵니다. 명세 표는 "터렛이 다 놓인 뒤 보스전"만 계산해 이 구간이 빠졌습니다. 물리가 약점이 아니면(= 대부분) 첫 레벨업 전에 집니다.</li>
<li><b>원인 2 — 카운터가 실제로 안 막음 (이유는 제 추정)</b>: 일반 적 체력을 0.2배로 낮춰도 2 · 4 · 5 · 9 · 10 은 카운터로 거의 못 깹니다. 재생 군체(2 · 9)는 화상이 필요한데 화상은 콤보 카드(불꽃탄 · 불타는 장판 …)에만 있어 잘 안 뜨고, 4 · 10 은 벼락탑 1기(쿨 7.8초)로 초반 물량을 못 막으며, 5 는 보스(재생 1.2%/초)를 못 잡습니다.</li>
<li><b>출시 상태에는 영향 없음</b>: AAB 는 굽지 않았습니다. 예전 밸런스로 되돌리려면 이번 커밋을 되돌리면 됩니다.</li>
</ul></div>

<h2>결정</h2>
<ul class="todo">
<li data-id="rw-next"><label><input type="checkbox"><span><span class="tag">결정</span>값 조정 방법 (추천: ① Gemini 에게 이 실측 표를 넘겨 2차 명세 → 제가 반영 · 다시 측정)<span class="why">② 임시로 가정 B(일반 적 체력 0.2배 · 엘리트/보스 체력은 명세 그대로)만 먼저 넣기 ③ 이번 커밋을 되돌려 예전 밸런스로 — 원하는 번호를 의견에</span></span></label></li>
<li data-id="rw-story"><label><input type="checkbox"><span><span class="tag">결정</span>스토리 대사 — 약점이 바뀐 {len(chg)}개 스테이지에서 대사가 <b>옛 약점</b>을 알려 줍니다 (대사 수정은 Gemini 몫)<span class="why">{E(', '.join(chg))} · 10 은 대사에 떠돌이 행성이 나오는데 보스는 집게 요새 게</span></span></label></li>
<li data-id="rw-burn"><label><input type="checkbox"><span><span class="tag">결정</span>예전부터 있던 결함: Config <code>Burn_Time</code> 하나를 "버닝(대장 카피 8초)"과 "적 화상 시간(원래 3초)"이 같이 씀 → 적 화상이 8초 (추천: 키를 나누고 화상은 3초)<span class="why">재생 군체에서 화상이 길수록 쉬워지므로 밸런스와 같이 정해 주세요 — 지금은 그대로</span></span></label></li>
<li data-id="rw-ui"><label><input type="checkbox"><span><span class="tag">확인</span>로비 스테이지 칸이 124픽셀 커짐 (복합 기믹이면 180) — 기믹 경고 · 약점/저항 · 추천 터렛이 늘 보임</span></label></li>
<li data-id="rw-interp"><label><input type="checkbox"><span><span class="tag">해석</span>아래 "문서에 없어 제가 정한 것" — 다르게 원하는 것만 의견에</span></label></li>
</ul>

<h2>스테이지 1~20 실측 (6판씩 · 특수 능력 사용 · 대장 카피는 안 움직임)</h2>
<p class="note">칸 = 이긴 판 / 판 수 · 평균 끝난 시각. 카운터 = 추천/약점 터렛을 먼저 고름 · 아무거나 = 무작위 · 안 고름 = 추천/약점 터렛을 일부러 뺌(대장 카피 카드는 고름). 색은 명세 기준(카운터는 이기고, 나머지는 0승이면 초록).<br>
가정은 <b>게임에 넣지 않고 측정 때만</b> 바꾼 값 — A: 일반 적 체력 0.35배 · B: 0.2배 · C: B + 첫 레벨업 빠르게(Exp_Base 5) + 처음 나오는 수 0.9. 셋 다 엘리트/보스 체력은 명세 그대로.</p>
<div class="tablewrap"><table><tr><th rowspan="2">스테이지</th><th rowspan="2">던전</th><th colspan="3">명세 그대로 (지금 게임)</th><th colspan="2">가정 A</th><th colspan="2">가정 B</th><th colspan="2">가정 C</th></tr>
<tr><th>카운터</th><th>아무거나</th><th>안 고름</th><th>카운터</th><th>안 고름</th><th>카운터</th><th>안 고름</th><th>카운터</th><th>안 고름</th></tr>{t20}</table></div>
<p>가정 B 에서 3 · 7 · 8 은 "카운터면 이기고 없으면 거의 진다"가 나옵니다 → <b>기믹 구조 자체는 되는데 초반 체력이 문제</b>인 스테이지. 6(유성 폭격)은 대장 카피(물리)가 늘 있어 카운터 없이도 이깁니다 — 1 도 같습니다.</p>

<h2>터렛 세기 실측</h2>
<p>명세 기준 "설계치 ±15%": 잴 수 있는 10종 중 9종 통과, 벼락탑은 +17%(30초에 4번째 낙뢰가 걸린 영향 포함). 주력 터렛 k50 의 최대/최소 격차 <b>{ratio(fb):.1f}배 → {ratio(fa):.1f}배</b> (기준: 절반 이하 → 통과). 터렛 사이 순서는 관통포 · 불바퀴 · 드론 · 집중 빔이 위, 미사일 · 대포 · 벼락탑이 아래입니다.</p>
<div class="tablewrap"><table><tr><th>터렛</th><th>명세 1타겟 %/초</th><th>실측 (허수아비 하나)</th><th>실측 허수아비 15 (전 → 뒤)</th><th>k50 전</th><th>k50 뒤</th></tr>{rows}</table></div>
<p class="note">소용돌이포 · 불바퀴는 움직이는 물체라 "제자리 허수아비 하나" 장면에서 길이 안 겹쳐 잴 수 없었습니다(허수아비 15 칸을 봐 주세요). k50 절대값은 적 체력 기준이 1000 → 210 으로 바뀌어 전·뒤를 바로 비교하면 안 되고 <b>터렛 사이 비율</b>만 봅니다. 명세의 "A/B 돌파 편차 1.3배" 기준은 k50 도구가 A 줄만 재서 <b>확인하지 못했습니다</b> (초당 피해로는 관통포 A 1,520 ↔ B 5,436 처럼 크게 벌어진 터렛이 있음).</p>

<h2>넣은 것</h2>
<table><tr><th>무엇</th><th>어디</th></tr>
<tr><td>터렛 12종 수치 · 터렛 레벨(+6% · 쿨 5단계) · 카드 결함 10건 + 수치 9장 · Config 명세 값 전부</td><td><code>tools/rework1130_tables.py</code> → Turret · Card · Config.xlsx</td></tr>
<tr><td>적 16종 저항 · 장갑 · 고유 기믹(새 칸 <code>Trait</code>) + 새 적 꼬마 불똥(용암 젤리가 나뉨)</td><td>Enemy.xlsx</td></tr>
<tr><td>스테이지 100개 기믹 · 약점 · 저항 · 적 구성 · 추천 터렛 · 체력 배율(명세 3.2 기준 BaseHP 8점과 1% 안)</td><td>Stage.xlsx (새 칸 Resist · Gimmick · Gimmick_Desc · Counter)</td></tr>
<tr><td>곱연산 분리 · 상성 3단계 · 기믹 카운터 보너스</td><td><code>Run.cs</code> MetaMul · <code>Combat.cs</code> · Config <code>Dmg_Bracket</code> 0 이면 예전 공식</td></tr>
<tr><td>던전 기믹 8종 · 적 고유 기믹</td><td>새 파일 <code>Game/Gimmick.cs</code> (Config <code>Gim_*</code> 26개, <code>Gimmick_On</code> 0 이면 끔)</td></tr>
<tr><td>찌릿 코일 과부하 낙뢰 · 튕김 대상 정리</td><td><code>Attacks2.cs</code> TeslaBolt</td></tr>
<tr><td>방안 B: 첫 레벨업 추천/약점 터렛 확정 + 무료 새로고침 1번(광고 없이)</td><td><code>Run.EnsureCounter</code> · Config <code>First_Weak_Card</code> · <code>Refresh_Free</code></td></tr>
<tr><td>화면: 로비 기믹 칸 · 전투 위 1줄 · 일시정지 설명 · 스토리 카드 · 왕관 3개</td><td><code>Lobby.cs · BattleUI.cs · Story.cs</code></td></tr>
<tr><td>카드 "숨은 수치"의 진짜 원인: 표 도구가 빈 칸을 덮어쓰지 못해 옛 값이 남음 (의도와 다른 카드 7장 — 모두 이번 10건 안)</td><td><code>tools/fix9_tables.py</code> upsert 고침</td></tr></table>

<h2>문서에 없어 제가 정한 것 (처음 값 · 해석)</h2>
<ul>
<li><b>보스</b>: 스테이지 1 은 "ring_wyrm (또는 planet)" → 타임라인에 맞춰 떠돌이 행성. 11~100 보스는 지금 그대로(11~20 행성/여왕 · 이후 장 보스). 바뀐 보스 스테이지: {', '.join(boss)}.</li>
<li><b>11~100 배치</b>: 10 주기 + 4번 · 10번 중장갑(명세). "테마 강화"는 2장 6번 → 초고속 · 3장 6번 → 방벽, 9번 → 점멸 · 4장 3번 → 유성, 9번 → 괴수. 5장 복합 기믹 짝 10개도 처음 값(명세 예시 2개 포함). 약점은 앞 기믹 기준.</li>
<li><b>스테이지 이름</b> 11 부터 "던전 이름 + 번호" · <b>체력 배율</b> 은 명세 8점 사이를 곱으로 고르게.</li>
<li>약점 우선: 적 자신의 약점이거나 스테이지 약점이면 2.2배 → 그래서 3 · 8 처럼 적 자신의 약점(불 · 빛)이 다른 곳은 약점 속성이 둘 이상입니다.</li>
<li>서리 진드기 · 빙하 골렘 "터렛 쿨 +1초 / 터렛 감속" = 방어막에 닿을 때 <b>한 번만</b> 가장 가까운 터렛 쿨 +1초 (매번이면 터렛이 영영 못 쏨).</li>
<li>광학 점멸 대상 = 문서에 적힌 4종(비행접시 · 정찰 드론 · 점멸 반딧불 · 거울 프리즘) · 토성 고리룡 "고속 돌진" = 8초마다 1.2초 2.5배 · 정찰선 멈추는 거리 2.5칸 · 위성 보호막 범위 1.8칸 · 스테이지 1 운석 자폭은 돌멩이 공격력 0.5배라 실제 105 (문서 168).</li>
<li>분열 증식 꼬마는 꼬마에서 다시 안 나옴(끝없이 이어지지 않게) · 던전 기믹은 보통/엘리트 스테이지에만(무한 · 엘리트 군단 · 시험장 빼고).</li>
<li>비축 6종 "정합성 참고" 수치는 넣지 않았습니다 (숨겨진 터렛, 참고로 적혀 있음).</li>
</ul>

<h2>화면</h2><div class="shots2">{figs}</div>
<p class="note">자동 시험 촬영이라 "빗나감" 글자가 세로로 쌓여 보이는 장면이 있습니다 (빨리 감기 중 글자 시간이 안 흘러서 — 실제론 적마다 0.8초에 한 번).</p>

<h2>시험</h2><p>{E(TESTS)}</p>
<p class="note">새 시험 <code>PlayTest.RunRework</code> (Editor/PlayTestRework.cs) · 새 측정 <code>mode=rework</code>. 시험이 찾은 결함 1개(탭을 다시 열면 지워진 로비 칸을 건드림)를 고쳤고, 옛 값을 확인하던 시험 줄(저항 0.5 · 쿨 0.15초 · 새로고침 0 · 1~20 새 적 없음 등)은 새 명세 값으로 바꿨습니다.</p>
"""
open(OUT, 'w', encoding='utf-8').write(head + body + script)
print('ok', OUT)
