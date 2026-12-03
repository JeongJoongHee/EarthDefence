# -*- coding: utf-8 -*-
"""12-04 12차 밸런스 7차 (요청 사항/12차_밸런스_7차_적용명세.md, Antigravity) — 무과금 30일 80 → 40 스테이지 (경제 19키)
 → 12차_밸런스_7차_결과.html (키 earthdef-rev12g-r-1204) + 요청 사항/12차_밸런스_8차_Gemini_요청서.md
사용: PYTHONUTF8=1 python tools/report_rev12_7.py "<시험 한 줄>" [라벨=rev12g] [차수=7]
 판정 = 명세 4.2 (30일 평균 37~43 · 두 씨앗 35~45 · 1/7/14일 평균 3~9 / 13~23 / 23~33 · 시험 · 컴파일)
 전투 측정 (rework · feature · turret) 은 명세 4.1 대로 6차 rev12f 승계 — 다시 재지 않음
 해석 글 = Logs/Bal/<라벨>_note.html (첫 줄 <!--ask …--> = 결정 칸 설명)"""
import os, sys, re, json, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BAL = os.path.join(ROOT, 'Earth_Defence/Logs/Bal/')
TESTS = sys.argv[1] if len(sys.argv) > 1 else ''
NEW = sys.argv[2] if len(sys.argv) > 2 else 'rev12g'
N = int(sys.argv[3]) if len(sys.argv) > 3 else 7
LB = lambda k: 'rev12' + chr(ord('a') + k - 1)
PREV = LB(N - 1)   # 바로 전 차수 (7차 = 6차 rev12f, 8차 = 7차 rev12g)
DAYS = (1, 3, 7, 14, 20, 30)
avg = lambda xs: sum(xs) / len(xs) if xs else 0

def load(label):
    p = BAL + 'bal_' + label + '.json'
    if not os.path.exists(p): return None
    return {x['day']: x for x in json.load(open(p, encoding='utf-8'))['days']}
SEEDS = ('1000', '5000', '3000', '7000')
K = [(f'{PREV}p_{s}', f'{N - 1}차 씨앗 {s}') for s in ('1000', '5000')] + [(f'{NEW}p_{s}', f'{N}차 씨앗 {s}' + ('' if s in ('1000', '5000') else ' (참고)')) for s in SEEDS] + [(f'{NEW}p_ads_1000', f'{N}차 광고 봄 씨앗 1000 (참고)')]
P = {k: load(k) for k, _ in K}
K = [(k, n) for k, n in K if P[k]]
best = lambda k, d: P[k][d]['best'] if P.get(k) and d in P[k] else None
OFF = (NEW + 'p_1000', NEW + 'p_5000')
v = {d: [best(k, d) for k in OFF] for d in (1, 7, 14, 30)}
have = None not in sum(v.values(), [])
a = {d: avg(v[d]) if have else 0 for d in v}
def gear(s):
    g = [tuple(int(y) for y in x.split('/')) for x in s.split() if x != '-']   # '-' = 빈 칸
    if not g: return '없음'
    gs, ls = [x[0] for x in g], [x[1] for x in g]; empty = f' · 빈 칸 {len(s.split()) - len(g)}' if len(g) < len(s.split()) else ''
    return (f'{min(gs)}~{max(gs)}등급 Lv {min(ls)}~{max(ls)}' if min(gs) != max(gs) else f'{gs[0]}등급 Lv {min(ls)}~{max(ls)}') + empty

CK = [
 ('① 30일 무과금 평균 (씨앗 1000 · 5000) 37~43 (목표 40)',
  f'{v[30][0]} · {v[30][1]} → 평균 <b>{a[30]:.1f}</b> ({N - 1}차 {best(PREV + "p_1000", 30)} · {best(PREV + "p_5000", 30)})' if have else '측정 없음',
  have and 37 <= a[30] <= 43),
 ('② 30일 두 씨앗 모두 35~45', f'{v[30][0]} · {v[30][1]}' if have else '측정 없음', have and all(35 <= x <= 45 for x in v[30])),
 ('③ 초반 · 중반 페이싱 (평균) 1일 3~9 · 7일 13~23 · 14일 23~33',
  f'1일 <b>{a[1]:.1f}</b> · 7일 <b>{a[7]:.1f}</b> · 14일 <b>{a[14]:.1f}</b> ({N - 1}차 1000 · 5000 평균 {avg([best(PREV + "p_1000", 1), best(PREV + "p_5000", 1)]):.1f} · {avg([best(PREV + "p_1000", 7), best(PREV + "p_5000", 7)]):.1f} · {avg([best(PREV + "p_1000", 14), best(PREV + "p_5000", 14)]):.1f})' if have else '측정 없음',
  have and 3 <= a[1] <= 9 and 13 <= a[7] <= 23 and 23 <= a[14] <= 33),
 ('④ 자동 시험 20종 · 안드로이드 컴파일', E(TESTS.split(':')[0]), '오류 0' in TESTS and '성공' in TESTS),
 ('(승계) 6차 전투 9/9 — 스테이지 1 섞어 11/18 · 4~20 섞어 51% · Lv 2 12.4초 · 20레벨 3:21 · 69/69 · k50 1.90/1.96 · A/B 12/12',
  '전투 값을 안 바꿔 명세 4.1 대로 다시 재지 않음 (rework_rev12f · feature_rev12f · turret_rev12f)', None),
]
for x, y, c in CK: print('-' if c is None else 'O' if c else 'X', x, '|', re.sub('<[^>]+>', '', y))
NPASS = sum(1 for *_, c in CK if c); NJ = sum(1 for *_, c in CK if c is not None)
ALL = NPASS == NJ
cell = lambda c: '<td>참고</td>' if c is None else f'<td class="{"ok" if c else "bad"}">{"합격" if c else "확인 필요"}</td>'
crit = '<table><tr><th>명세 합격 기준 (4.2)</th><th>결과</th><th>판정</th></tr>' + ''.join(f'<tr><td>{E(x)}</td><td>{y}</td>{cell(c)}</tr>' for x, y, c in CK) + '</table>'

def cellv(k, d):
    if d not in P[k]: return '-'
    x = P[k][d]
    return f'<b>{x["best"]}</b> · {x["eliteBest"]} · 기지 {x["baseLv"]} · 터렛 {x["tLv"]:.1f}'
prog = '<table><tr><th>날</th>' + ''.join(f'<th>{E(n)}</th>' for _, n in K) + '</tr>' + ''.join(
    f'<tr><td>{d}일</td>' + ''.join(f'<td>{cellv(k, d)}</td>' for k, _ in K) + '</tr>' for d in DAYS) + '</table>'
def detail(k):
    return ''.join(f'<tr><td>{d}일</td><td>{x["best"]} · {x["eliteBest"]}</td><td>{x["baseLv"]}</td><td>{x["baseAtk"]:,} / {x["gearAtk"]:,}</td><td>{x["tLv"]:.1f}</td><td>{gear(x["gear"])}</td><td>{x["pw"]:,}</td><td>{x["diaSpent"]:,}</td><td>{x["gold"]:,}</td></tr>'
                   for d in DAYS if d in P[k] for x in [P[k][d]])
DH = '<tr><th>날</th><th>최고 · 엘리트</th><th>기지 Lv</th><th>기지 공격 / 장비 공격</th><th>터렛 평균 Lv</th><th>장비</th><th>힘</th><th>다이아 쓴 양</th><th>남은 골드</th></tr>'
dets = ''.join(f'<h3>{E(n)}</h3><div class="tablewrap"><table>{DH}{detail(k)}</table></div>' for k, n in K if k.startswith(NEW) and not k.endswith(('3000', '7000')))

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', f'<title>12차 밸런스 {N}차 반영 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', '  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6}\n  .tablewrap{overflow-x:auto}\n</style>')
KEY = f'earthdef-{NEW}-r-1204'
script = re.sub(r"var KEY='[^']*'", f"var KEY='{KEY}'", tpl[tpl.index('<script>'):])
li = lambda i, tag, t, y: f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{y}</span></span></label></li>'
NOTE = open(BAL + NEW + '_note.html', encoding='utf-8').read() if os.path.exists(BAL + NEW + '_note.html') else ''
ask = re.search(r'<!--ask (.*?)-->', NOTE, re.S); NOTE = re.sub(r'<!--ask .*?-->', '', NOTE, flags=re.S)
SPEC = f'요청 사항/12차_밸런스_{N}차_적용명세.md'; REQ = f'요청 사항/12차_밸런스_{N + 1}차_Gemini_요청서.md'
ID = NEW.replace('rev12', 'r12')
CH = [('Base_Cost_Base', '300 → 450'), ('Base_Cost_Growth', '1.085 → 1.15'), ('Win_Gold_Base', '200 → 65'), ('Win_Gold_Per_Stage', '40 → 12'),
      ('Win_Gold_Growth', '1.05 → 1.025'), ('Kill_Gold', '1 → 0.25'), ('Patrol_Gold_Hour', '400 → 130'), ('Patrol_Gold_Per_Stage', '80 → 24'),
      ('Patrol_Gold_Growth', '1.05 → 1.025'), ('Win_Shards', '12 → 3'), ('Win_Shards_Per_Stage', '1 → 0.25'), ('Patrol_Shards_Hour', '4 → 1'),
      ('Gear_Up_Gold', '150 → 650'), ('Gear_Up_Gold_Growth', '1.1 → 1.19'), ('Drop_Win_N', '2 → 1'), ('Survival_Drops', '3 → 2'),
      ('Drop_Grade_Step', '25 → 35'), ('Endless_Dia_Min', '4 → 2'), ('Survival_Dia', '30 → 15')]
if N == 8: CH = [('Base_Cost_Growth', '1.15 → 1.17'), ('Win_Gold_Growth', '1.025 → 1.01'), ('Kill_Gold', '0.25 → 0.22'), ('Patrol_Gold_Growth', '1.025 → 1.01'),
                 ('Gear_Up_Gold', '650 → 1500'), ('Gear_Up_Gold_Growth', '1.19 → 1.25'), ('Win_Shards', '3 → 2'), ('Win_Shards_Per_Stage', '0.25 → 0.15')]
if N == 9: CH = [('Base_Cost_Growth', '1.17 → 1.16'), ('Win_Gold_Growth', '1.01 → 1.017'), ('Kill_Gold', '0.22 → 0.25 (7차 값)'), ('Patrol_Gold_Growth', '1.01 → 1.017'),
                 ('Gear_Up_Gold', '1500 → 1050'), ('Gear_Up_Gold_Growth', '1.25 → 1.22'), ('Win_Shards_Per_Stage', '0.15 → 0.2')]
elif N not in (7, 8): CH = []   # 10차부터는 여기에 더할 것
cht = '<table><tr><th>Config 칸</th><th>바꾼 값</th></tr>' + ''.join(f'<tr><td><code>{x}</code></td><td>{y}</td></tr>' for x, y in CH) + '</table>' if CH else ''
body = f"""<h1>12차 밸런스 {N}차 — 무과금 30일 진행 페이싱 반영 · 측정 결과</h1>
<p class="note">2026-12-04 · <code>{SPEC}</code> (Antigravity) 값 그대로 · 사용자 지시 "무과금 30일 80 → 40 스테이지" + "명세가 오면 반영, 모두 합격할 때까지" · Gemini 전달 = <code>{REQ}</code></p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip"><b>먼저 읽어 주세요</b>{NOTE}</div>
<h2>확인해 주세요</h2><ul class="todo">
{li(ID + '-next', '결정', '다음 단계', ask.group(1)) if ask else ''}
{li(ID + '-play', '확인', '직접 몇 판: 처음 하루 (스테이지 몇까지 가는지 · 골드가 너무 모자라 강화할 게 없지 않은지) · 장비 강화 비용 · 순찰 보상 체감', '숫자는 명세 값 그대로입니다.')}
</ul>
<h2>명세 합격 기준 판정 — {NPASS}/{NJ} 합격</h2><div class="tablewrap">{crit}</div>
<h2>진행 곡선 30일 (최고 · 엘리트 최고 · 기지 Lv · 터렛 평균 Lv)</h2>
<p class="note">하루 18판 · 순찰 16시간 · 무과금 (PlayTest.RunBal). 판정 = 씨앗 1000 · 5000, 3000 · 7000 · 광고 봄은 참고. 한 번 잰 값이라 씨앗마다 흔들립니다.</p>
<div class="tablewrap">{prog}</div>
<h2>세부 ({N}차 판정 씨앗 · 광고 봄)</h2>{dets}
<h2>바꾼 것</h2><div class="tablewrap">{cht}</div>
<p class="note">표: <code>tools/rework1130_tables.py</code> (REV12_7_CONFIG · 8차부터 REV12_8_CONFIG …) → <code>tools/rev11_tables.py</code> → TableConverter.RunBatch. 게임 코드 · 시험 코드 0줄 (시험은 표 값을 읽어 비교). 전투 값 (적 · 스테이지 · 터렛 · 카드 · 경험치 · 기믹 · 성장 배율) 은 6차 그대로.</p>
<h2>시험</h2><p>{E(TESTS)}</p>
"""
fo = open(os.path.join(ROOT, f'12차_밸런스_{N}차_결과.html'), 'w', encoding='utf-8'); fo.write(head + body + script); fo.close()

tb = lambda h, rs: '| ' + ' | '.join(h) + ' |\n' + '|---' * len(h) + '|\n' + ''.join('| ' + ' | '.join(str(x) for x in r) + ' |\n' for r in rs)
strip = lambda s: re.sub(r'<[^>]+>', '', s)
FD = ('best', 'eliteBest', 'baseLv', 'baseAtk', 'gearAtk', 'tLv', 'gear', 'pw', 'gold', 'diaSpent', 'pushes', 'elitePushes', 'eliteFarms', 'quick')
md = f"""# 12차 밸런스 {N}차 측정 결과 · {N + 1}차 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-12-04 · `{SPEC}` 값 그대로 반영 뒤 명세 4.2 기준을 잼 · 보고서 `12차_밸런스_{N}차_결과.html`
- **판정**: **{NPASS}/{NJ} 합격**{' — 모두 합격. 더 고칠 것이 없으면 회신 없이 마감해도 됩니다.' if ALL else ''}
- **원자료** (`Earth_Defence/Logs/Bal/`): {' · '.join(f'`bal_{k}.json`' for k, _ in K)}
- **전투 측정**: 명세 4.1 대로 6차 `rework_rev12f*` · `feature_rev12f` · `turret_rev12f` 승계 (다시 재지 않음)
- **요청**: 필요하면 {N + 1}차 명세 → `요청 사항/12차_밸런스_{N + 1}차_적용명세.md`, 마지막 줄 `<!-- 작성 완료 -->`. Claude 는 값을 명세 밖으로 바꾸지 않았습니다. AAB 는 사용자 승인 전 굽지 않습니다.

## 1. 합격 기준 판정
{tb(['기준', '결과', '판정'], [(x, strip(y), '참고' if c is None else '합격' if c else '**확인 필요**') for x, y, c in CK])}
## 2. 진행 곡선 (최고 · 엘리트 최고 · 기지 Lv · 터렛 평균 Lv)
{tb(['날'] + [n for _, n in K], [(d, *[strip(cellv(k, d)) for k, _ in K]) for d in DAYS])}
## 3. 세부 (명세 4.3 요청 칸)
""" + ''.join(f"### {n} (`bal_{k}.json`)\n" + tb(['날'] + list(FD), [(d, *[P[k][d].get(f, '') for f in FD]) for d in DAYS if d in P[k]]) + '\n' for k, n in K) + f"""
## 4. 해석 (Claude)
{strip(NOTE.replace('<li>', '- ').replace('</li>', ''))}

<!-- 작성 완료 -->
"""
fo = open(os.path.join(ROOT, *REQ.split('/')), 'w', encoding='utf-8'); fo.write(md); fo.close()
print('ok', REQ, f'{NPASS}/{NJ}')
