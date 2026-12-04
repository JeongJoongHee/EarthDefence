# -*- coding: utf-8 -*-
"""12-04 13차 터렛 DPS 개편 N차 (요청 사항/13차_터렛DPS_개편_적용명세.md · 2차부터 _N차_적용명세.md, Antigravity) 반영 · 측정
 → 13차_터렛DPS_개편_N차_결과.html (키 earthdef-rev13<x>-r-1204) + 요청 사항/13차_터렛DPS_개편_(N+1)차_Gemini_요청서.md
사용: PYTHONUTF8=1 python tools/report_rev13.py <N> "<시험 한 줄>"
 라벨: 1차 rev13a · 2차 rev13b … · 비교 = 바로 전 차수 (1차는 12차 마감: 전투 rev12f · 30일 rev12ip)
 판정 = 명세 5-A 표 (단일 DPS · 물량 DPS 편차 4배 이내 · k50 2.5배 · A/B 12/12 · 스테이지 1 · 4~20 · 경험치 · 30일 · 시험)
 해석 글 = Logs/Bal/<라벨>_note.html (첫 줄 <!--ask …--> = 결정 칸 설명) · 바뀐 값 = CHANGES[N]"""
import os, sys, re, json, csv, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BAL = os.path.join(ROOT, 'Earth_Defence/Logs/Bal/')
J = lambda n: json.load(open(BAL + n + '.json', encoding='utf-8'))
R = lambda n: {(r['stage'], r['policy']): r for r in J('rework_' + n)}
N = int(sys.argv[1]); TESTS = sys.argv[2] if len(sys.argv) > 2 else ''
LB = lambda k: 'rev13' + chr(ord('a') + k - 1)
NEW = LB(N)
PREV, PREVP = (('rev12f', 'rev12i') if N == 1 else (LB(N - 1), LB(N - 1)))
PN = '12차 마감' if N == 1 else f'13차 {N - 1}차'
CHANGES = {
 1: ([('Turret', '오픈 12종 Rate · Rate2 · Cooldown', '대장 카피 18 → 10 (쿨 0.30 → 0.25) · 관통포 285 → 70 (2.45 → 1.5) · 레이저 58 → 30 (5.5 → 7.5) · 드론 21 → 10 (8.5 → 6.5) · 벌집 80 → 20 (11 → 8) · 미사일 445/475 → 15/15 (2.2 → 0.65) · 벼락탑 170 → 50 (4 → 1.5) · 대포 395/350 → 55/45 (2.8 → 2.2) · 집중 빔 36 → 10 (10 → 9) · 소용돌이 82 → 30 (5.3 → 7.5) · 불바퀴 38 → 30 (9.5 → 10.5) · 코일 300 → 40 (4.4 → 2.0)'),
      ('Turret', 'Radius', '소용돌이포 1.25 → 1.05 · 찌릿 코일 1.10 → 0.90'),
      ('Turret', '미출시 6종 (Enabled 0)', '부메랑 60/1.8 · 냉기포 65/2.2 · 화염방사기 20/5.5 · 톱 45/3.0 · 운석 박격포 40/3.2 · 프리즘 25/9 (그대로)'),
      ('Config', '몬스터 4', 'Mon_HP_Base 76 → 80 · Run_HP_Ramp 5 → 2.6 · Elite_HP_Mul 64 → 35 · Boss_HP_Mul 235 → 132'),
      ('Config', '터렛 메커니즘 · 고정 %ATK 16', 'Bolt_Strike_Mul 5 → 1 · Tesla_Overload 0.7 → 1 · Fire_Base_Burn_Rate 12 → 3 · Burn_Rate 40 → 12 · Explode_Rate 60 → 20 · Mini_Bolt_Rate 120 → 35 · Mini_Laser_Rate 80 → 25 · Chain_Rate 50 → 16 · Mine_Rate 120 → 35 · Scatter_Rate 60 → 18 · Bowl_Rate 60 → 18 · Laser_Finish_Rate 150 → 45 · Slime_Pop_Rate 80 → 25 · Vortex_Burst_Rate 300 → 90 · Wheel_Trail_Rate 8 → 5 · Trap_Rate 40 → 12'),
      ('Config', '미출시 4', 'Boomerang_Apex_Rate 120 → 35 · Frost_Zone_Rate 50 → 15 · Flame_Zone_Rate 35 → 10 · Saw_Tick_Rate 48 → 15'),
      ('Stage 체력 배율 (STAGE_X)', '1 · 2 · 9', '0.70 → 1.00 · 1.10 → 0.98 · 1.04 → 0.94'),
      ('Card', 'd_acid', 'slime_dmg 12 → 4 · 글 "공격력 4% 피해"'),
      ('Skin', 'Ult_Rate 13', '관통포 1500 → 450 · 레이저 60 → 25 · 드론 30 → 12 · 벌집 220 → 65 · 미사일 300 → 60 · 벼락탑 200 → 50 · 대포 2000 → 550 · 소용돌이 150 → 50 (+ 미출시 5)'),
      ('시험', 'PlayTestRework · PlayTest12 · PlayTestRev12', 'RwTurret · RwConfig · RwCard d_acid 4 · 대장 카피 Lv45 쿨 0.175 · 기준 BaseHP 1 x1.00 · 미사일 15/15 · 벼락탑 50 · Mon_HP_Base 80 · Run_HP_Ramp 2.6')],
     (1, 2, 9), 'TURRET · REV13_CONFIG · STAGE_X · CARD · SKIN_ULT'),
}
CH, HL, TOOLNOTE = CHANGES[N]
V = (PREV, NEW)
D = {v: R(v) for v in V}; GOD = {v: R(v + '_god') for v in V}; SV = {v: R(v + '_surv') for v in V}; EN = {v: R(v + '_endless') for v in V}
o1, n2 = D[PREV], D[NEW]
PO = [('counter', '카운터'), ('mixed', '섞어'), ('random', '아무거나'), ('avoid', '안 고름')]
LVI = {2: 0, 5: 1, 10: 2, 15: 3, 17: 4, 18: 5, 19: 6, 20: 7, 23: 8}
st = {int(r['Stage']): r for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig'))}
TROW = {r['Id']: r for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Turret.csv'), encoding='utf-8-sig'))}
NAME = {k: r['Name'] for k, r in TROW.items()}
mmss = lambda s: f'{int(s) // 60}:{int(s) % 60:02d}' if s else '-'
LT = lambda r, lv: r['lvT'][LVI[lv]]
avg = lambda xs: sum(xs) / len(xs) if xs else 0
win = lambda d, n, p: d[(n, p)]['win']
tot = lambda d, p, a, b: sum(d[(n, p)]['win'] for n in range(a, b + 1)) / sum(d[(n, p)]['n'] for n in range(a, b + 1))
losses = lambda r: [float(x) for x in str(r.get('loss') or '').split(',') if x.strip()]
early = lambda d, ns, p='mixed', t=50: sum(sum(x < t for x in losses(d[(n, p)])) for n in ns)
A20 = range(2, 21)

# ---- 터렛 실측 DPS (bal_turret turret: 기본 = cfg base · dummy = 허수아비 하나 · swarm = 물량)
T12 = ['guardian', 'rail', 'laser', 'drone', 'hive', 'missile', 'bolt', 'cannon', 'focus', 'vortex', 'wheel', 'tesla']
SINGLE = [t for t in T12 if t != 'wheel']                                # 명세 5-A: 불바퀴 제외 11종
AOE = [t for t in T12 if t not in ('guardian', 'hive', 'focus')]        # 명세 5-A: 광역 9종
TV = {k: {(r['turret'], r['cfg']): r for r in J('turret_' + k)} for k in V}
def spread(k, ts, col):
    xs = {t: TV[k][(t, 'base')][col] for t in ts}
    return max(xs.values()) / max(min(xs.values()), 1e-9), xs
SP = {k: (spread(k, SINGLE, 'dummy'), spread(k, AOE, 'swarm')) for k in V}

# ---- k50 · 돌파 A/B
F = {k: {(r['turret'], r['line']): r['k50'] for r in J('feature_' + k)} for k in V}
T = [t for t in T12 if t in {r['turret'] for r in J('feature_' + NEW)}]   # 오픈 12종만 (미출시 6종 · 증폭탑은 판정에서 뺌)
KR = {k: {l: max(f[t, l] for t in T) / min(f[t, l] for t in T) for l in 'AB'} for k, f in F.items()}
def abr(name):
    o = {}
    for t in T:
        a, b = TV[name][(t, 'A')], TV[name][(t, 'B')]; o[t] = max(max(a[x], b[x]) / min(a[x], b[x]) for x in ('dummy', 'boss') if min(a[x], b[x]) > 0)
    return o
AB = {k: abr(k) for k in V}; ab = sum(v <= 2 for v in AB[NEW].values())

# ---- 레벨 시각
E10 = {v: {lv: avg([LT(D[v][(n, 'mixed')], lv) for n in range(1, 11)]) for lv in (2, 5, 10)} for v in V}
L20 = {v: [LT(D[v][(n, 'mixed')], 20) for n in range(1, 21)] for v in V}
G20 = {v: (sum(r['n20'] for r in GOD[v].values()), sum(r['n'] for r in GOD[v].values()), avg([LT(r, 20) for r in GOD[v].values()])) for v in V}

# ---- 30일
def load(label):
    p = BAL + 'bal_' + label + '.json'
    if not os.path.exists(p): return None
    return {x['day']: x for x in json.load(open(p, encoding='utf-8'))['days']}
PK = [(f'{PREVP}p_{s}', f'{PN} 씨앗 {s}') for s in ('1000', '5000')] + [(f'{NEW}p_{s}', f'씨앗 {s}' + ('' if s in ('1000', '5000') else ' (참고)')) for s in ('1000', '5000', '3000', '7000')] + [(f'{NEW}p_ads_1000', '광고 봄 씨앗 1000 (참고)')]
P = {k: load(k) for k, _ in PK}; PK = [(k, n) for k, n in PK if P[k]]
best = lambda k, d: P[k][d]['best'] if P.get(k) and d in P[k] else None
OFF = (NEW + 'p_1000', NEW + 'p_5000')
v30 = {d: [best(k, d) for k in OFF] for d in (1, 7, 14, 30)}
have = None not in sum(v30.values(), [])
a30 = {d: avg(v30[d]) if have else 0 for d in v30}

S1 = {p: n2[(1, p)] for p, _ in PO}
fx = lambda x: f'{x:.2f}배'
CK = [
 ('① 단일 기본 실측 DPS 편차 (허수아비 하나, 불바퀴 제외 11종) 4.0배 이내',
  f'{fx(SP[PREV][0][0])} → <b>{fx(SP[NEW][0][0])}</b> (가장 셈 {NAME[max(SP[NEW][0][1], key=SP[NEW][0][1].get)]} {max(SP[NEW][0][1].values()):.1f} · 가장 약함 {NAME[min(SP[NEW][0][1], key=SP[NEW][0][1].get)]} {min(SP[NEW][0][1].values()):.1f})', SP[NEW][0][0] <= 4),
 ('② 물량 기본 실측 DPS 편차 (광역 9종) 4.0배 이내',
  f'{fx(SP[PREV][1][0])} → <b>{fx(SP[NEW][1][0])}</b> (가장 셈 {NAME[max(SP[NEW][1][1], key=SP[NEW][1][1].get)]} {max(SP[NEW][1][1].values()):.0f} · 가장 약함 {NAME[min(SP[NEW][1][1], key=SP[NEW][1][1].get)]} {min(SP[NEW][1][1].values()):.0f})', SP[NEW][1][0] <= 4),
 ('③ 주력 터렛 k50 2.5배 이내', f'A {KR[PREV]["A"]:.2f} → <b>{KR[NEW]["A"]:.2f}</b> · B {KR[PREV]["B"]:.2f} → <b>{KR[NEW]["B"]:.2f}</b>배', max(KR[NEW].values()) <= 2.5),
 ('③ 돌파 A/B 2.0배 이내 12/12', f'{ab}/12' + (' (넘음: ' + ' · '.join(f'{NAME[t]} {x:.2f}' for t, x in AB[NEW].items() if x > 2) + ')' if ab < 12 else ''), ab == 12),
 ('④ 스테이지 1 무강화 섞어 9~13/18 · 이긴 판 체력 90% 미만 · 안 고름 4판 이하',
  ' · '.join(f'{k} {win(o1, 1, p)} → <b>{win(n2, 1, p)}</b>' for p, k in PO) + f' · 섞어 이긴 판 체력 {S1["mixed"]["hp"]:.0%}',
  9 <= win(n2, 1, 'mixed') <= 13 and (S1['mixed']['hp'] < .9 or win(n2, 1, 'mixed') == 0) and win(n2, 1, 'avoid') <= 4),
 ('⑤ 스테이지 4~20 무강화 섞어 평균 40~60%', f'{tot(o1, "mixed", 4, 20):.0%} → <b>{tot(n2, "mixed", 4, 20):.0%}</b>', .4 <= tot(n2, 'mixed', 4, 20) <= .6),
 ('⑤ 시작 50초 안에 지는 판 (섞어, 2~20)', f'{early(o1, A20)} → <b>{early(n2, A20)}</b>판', None),
 ('⑤ 엘리트 군단 (스테이지 5 · 10 · 20, 3판씩) 이긴 판', ' · '.join(f'{n} {SV[PREV][(n, "mixed")]["win"]} → <b>{SV[NEW][(n, "mixed")]["win"]}</b>/3' for n in (5, 10, 20)), None),
 ('⑥ 스테이지 1~10 섞어 Lv 2 8~14초', f'{E10[PREV][2]:.1f} → <b>{E10[NEW][2]:.1f}</b>초 (Lv 5 {E10[NEW][5]:.1f} · Lv 10 {E10[NEW][10]:.1f})', 8 <= E10[NEW][2] <= 14),
 ('⑥ 스테이지 1~20 섞어 평균 20레벨 3:00~3:40', f'{mmss(avg(L20[PREV]))} → <b>{mmss(avg(L20[NEW]))}</b>', 180 <= avg(L20[NEW]) <= 220),
 ('⑥ 1~100 표본 (기지 안 죽음) 20레벨', f'{G20[PREV][0]}/{G20[PREV][1]} → <b>{G20[NEW][0]}/{G20[NEW][1]}</b>판 · 평균 {G20[NEW][2]:.0f}초', G20[NEW][0] == G20[NEW][1]),
 ('⑦ 30일 무과금 (씨앗 1000 · 5000) 평균 37~43 · 둘 다 35~45',
  (f'{v30[30][0]} · {v30[30][1]} → 평균 <b>{a30[30]:.1f}</b> ({PN} {best(PREVP + "p_1000", 30)} · {best(PREVP + "p_5000", 30)})' if have else '측정 없음'),
  have and 37 <= a30[30] <= 43 and all(35 <= x <= 45 for x in v30[30])),
 ('⑦ 1 · 7 · 14일 평균 (12차 9차 기준 3~9 · 13~23 · 23~33)', (f'{a30[1]:.1f} · {a30[7]:.1f} · {a30[14]:.1f}' if have else '측정 없음'), None),
 ('⑧ 자동 시험 · 안드로이드 컴파일', E(TESTS.split(':')[0]), '오류 0' in TESTS and '성공' in TESTS)]
for a, b, c in CK: print('-' if c is None else 'O' if c else 'X', a, '|', re.sub('<[^>]+>', '', b))
NPASS = sum(1 for _, _, c in CK if c); NJ = sum(1 for _, _, c in CK if c is not None)
cell = lambda c: '<td>참고</td>' if c is None else f'<td class="{"ok" if c else "bad"}">{"합격" if c else "확인 필요"}</td>'
crit = f'<table><tr><th>명세 합격 기준</th><th>{PN} → 13차 {N}차</th><th>판정</th></tr>' + ''.join(f'<tr><td>{E(a)}</td><td>{b}</td>{cell(c)}</tr>' for a, b, c in CK) + '</table>'

# ---- 표들
dps = f'<table><tr><th>터렛</th><th>1타 · 쿨</th><th>허수아비 하나 ({PN} → {N}차)</th><th>보스</th><th>물량</th><th>돌파 A / B (허수아비)</th></tr>'
for t in T12:
    a0, a1 = TV[PREV][(t, 'base')], TV[NEW][(t, 'base')]; r = TROW[t]
    dps += f'<tr><td>{NAME[t]}</td><td>{r["Rate"]}{"/" + r["Rate2"] if r["Rate2"] not in ("", "0") else ""} · {r["Cooldown"]}초</td><td>{a0["dummy"]:.0f} → <b>{a1["dummy"]:.1f}</b></td><td>{a0["boss"]:.0f} → <b>{a1["boss"]:.1f}</b></td><td>{a0["swarm"]:.0f} → <b>{a1["swarm"]:.0f}</b></td><td>{TV[NEW][(t, "A")]["dummy"]:.0f} / {TV[NEW][(t, "B")]["dummy"]:.0f}</td></tr>'
dps += '</table>'
rows = ''
for n in range(1, 21):
    c = ''.join(f'<td>{o1[(n, p)]["win"]} → <b>{n2[(n, p)]["win"]}</b></td>' for p, _ in PO)
    m = n2[(n, 'mixed')]; ch = ' class="hl"' if n in HL else ''
    rows += f'<tr{ch}><td>{n}</td><td>{E(st[n]["Name"])}</td>{c}<td>{early(o1, [n])} → <b>{early(n2, [n])}</b></td><td>{m["hp"]:.0%}</td><td>{LT(m, 2):.1f}</td><td>{mmss(LT(m, 20))}</td></tr>'
kt = f'<table><tr><th>터렛</th><th>{PN} k50 A / B</th><th>{N}차 k50 A / B</th><th>돌파 A/B 차이 ({PN} → {N}차)</th></tr>' + ''.join(f'<tr><td>{NAME[t]}</td><td>{F[PREV][t, "A"]:.2f} / {F[PREV][t, "B"]:.2f}</td><td><b>{F[NEW][t, "A"]:.2f} / {F[NEW][t, "B"]:.2f}</b></td><td>{AB[PREV][t]:.2f} → {AB[NEW][t]:.2f}배</td></tr>' for t in sorted(T, key=lambda t: -F[NEW][t, 'A'])) + '</table>'
DAYS = sorted(set().union(*[P[k].keys() for k, _ in PK])) if PK else []
DAYS = [d for d in DAYS if d in (1, 2, 3, 5, 7, 10, 14, 20, 25, 30)]
def gear(s):
    g = [tuple(int(y) for y in x.split('/')) for x in (s or '').split() if x != '-']
    if not g: return '-'
    gs, ls = [x[0] for x in g], [x[1] for x in g]
    return f'{min(gs)}~{max(gs)}등급 Lv {min(ls)}~{max(ls)}'
pt = '<table><tr><th>날</th>' + ''.join(f'<th>{E(nm)}<br>최고 · 엘리트 · 기지 Lv</th>' for _, nm in PK) + '</tr>'
for d in DAYS: pt += f'<tr><td>{d}일</td>' + ''.join(f'<td>{P[k][d]["best"]} · {P[k][d]["eliteBest"]} · {P[k][d]["baseLv"]}</td>' if d in P[k] else '<td>-</td>' for k, _ in PK) + '</tr>'
pt += '</table><p class="note">하루 18판 · 광고 안 봄 · 무과금 (PlayTest.RunBal). 한 번 잰 값이라 흔들림이 큽니다.</p>'

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', f'<title>13차 터렛 DPS 개편 {N}차 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', '  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6} tr.hl td{background:#fff7e6}\n  .tablewrap{overflow-x:auto}\n</style>')
KEY = f'earthdef-{NEW}-r-1204'
script = re.sub(r"var KEY='[^']*'", f"var KEY='{KEY}'", tpl[tpl.index('<script>'):])
li = lambda i, tag, t, y: f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{y}</span></span></label></li>'
NOTE = open(BAL + NEW + '_note.html', encoding='utf-8').read() if os.path.exists(BAL + NEW + '_note.html') else ''
ask = re.search(r'<!--ask (.*?)-->', NOTE, re.S); NOTE = re.sub(r'<!--ask .*?-->', '', NOTE, flags=re.S)
SPEC = '요청 사항/13차_터렛DPS_개편_적용명세.md' if N == 1 else f'요청 사항/13차_터렛DPS_개편_{N}차_적용명세.md'
REQ = f'요청 사항/13차_터렛DPS_개편_{N + 1}차_Gemini_요청서.md'
cht = '<table><tr><th>표</th><th>칸</th><th>바꾼 값</th></tr>' + ''.join(f'<tr><td>{E(a)}</td><td><code>{E(b)}</code></td><td>{E(c)}</td></tr>' for a, b, c in CH) + '</table>'
ID = NEW.replace('rev13', 'r13')
body = f"""<h1>13차 터렛 DPS 개편 {N}차 — 반영 · 측정 결과</h1>
<p class="note">2026-12-04 · <code>{SPEC}</code> (Antigravity) 값 그대로 · 사용자 "밸런스 값 다시 잡아줘 — Gemini 통해서 요청사항 올렸어" · Gemini 전달 = <code>{REQ}</code> · AAB 안 구움</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip"><b>먼저 읽어 주세요</b>{NOTE}</div>
<h2>확인해 주세요</h2><ul class="todo">
{li(ID + '-next', '결정', '다음 단계', ask.group(1)) if ask else ''}
{li(ID + '-play', '확인', '직접 몇 판: 터렛마다 한 방 세기 · 공격 속도 느낌 (대장 카피 10 · 대포 100) · 스테이지 1 이 대장 카피 혼자서 일반 몬스터 8발쯤인지', '숫자는 명세 값 그대로입니다.')}
</ul>
<h2>명세 합격 기준 판정 — {NPASS}/{NJ} 합격</h2><div class="tablewrap">{crit}</div>
<h3>터렛 실측 DPS (강화 없음, 초당 피해)</h3><p class="note">허수아비 하나 = 적 1마리 · 보스 = 큰 적 1마리 · 물량 = 여러 마리 합. 1타 · 쿨 = 지금 표 값.</p><div class="tablewrap">{dps}</div>
<h3>터렛 k50 · 돌파</h3><div class="tablewrap">{kt}</div>
<h3>스테이지 1~20 무강화 (공식 씨앗 18판, 이긴 판 · {PN} → {N}차)</h3>
<p class="note">시험 세이브 = 기지 · 터렛 Lv 1 · 장비 없음. 노란 줄 = 이번에 배율을 바꾼 스테이지.</p>
<div class="tablewrap"><table><tr><th>St</th><th>던전</th>{''.join(f'<th>{k}</th>' for _, k in PO)}<th>50초 안 (섞어)</th><th>섞어 남은 체력</th><th>첫 카드</th><th>20레벨</th></tr>{rows}</table></div>
<h3>30일 진행</h3><div class="tablewrap">{pt}</div>
<h2>바꾼 것</h2><div class="tablewrap">{cht}</div>
<p class="note">표: <code>tools/rework1130_tables.py</code> ({TOOLNOTE}) → <code>tools/rev11_tables.py</code> → TableConverter.RunBatch. 게임 코드 0줄 · 보고서 <code>tools/report_rev13.py</code>.</p>
<h2>시험</h2><p>{E(TESTS)}</p>
"""
out = os.path.join(ROOT, f'13차_터렛DPS_개편_{N}차_결과.html'); fo = open(out, 'w', encoding='utf-8'); fo.write(head + body + script); fo.close()

tb = lambda h, rs: '| ' + ' | '.join(h) + ' |\n' + '|---' * len(h) + '|\n' + ''.join('| ' + ' | '.join(str(x) for x in r) + ' |\n' for r in rs)
strip = lambda s: re.sub(r'<[^>]+>', '', s)
ALL = NPASS == NJ
md = f"""# 13차 터렛 DPS 개편 {N}차 측정 결과 · {N + 1}차 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-12-04 · `{SPEC}` 값 그대로 반영 뒤 명세 5-A 합격 기준을 잼 · 보고서 `13차_터렛DPS_개편_{N}차_결과.html`
- **판정**: **{NPASS}/{NJ} 합격** (참고 항목 제외){' — 모두 합격. 더 고칠 것이 없으면 회신 없이 마감해도 됩니다.' if ALL else ''}
- **원자료** (`Earth_Defence/Logs/Bal/`): `turret_{NEW}.json` · `feature_{NEW}.json` · `rework_{NEW}.json` (공식 18판, seed=3 probeN=18) · `rework_{NEW}_god/_surv/_endless.json` · `bal_{NEW}p_1000/5000.json` (+ 3000 · 7000 · ads_1000 참고)
- **비교 기준**: {PN} — 전투 `*_{PREV}` · 30일 `bal_{PREVP}p_*`
- **요청**: 필요하면 {N + 1}차 명세 → `요청 사항/13차_터렛DPS_개편_{N + 1}차_적용명세.md`, 마지막 줄 `<!-- 작성 완료 -->`. Claude 는 값을 명세 밖으로 바꾸지 않았습니다. AAB 는 사용자 승인 전 굽지 않습니다.

## 1. 합격 기준 판정
{tb(['기준', f'{PN} → 13차 {N}차', '판정'], [(a, strip(b), '참고' if c is None else '합격' if c else '**확인 필요**') for a, b, c in CK])}
## 2. 터렛 실측 DPS (강화 없음, `turret_{NEW}.json` cfg=base)
{tb(['터렛', '1타 · 쿨', f'허수아비 ({PN} → {N}차)', '보스', '물량', 'one', '돌파 A / B 허수아비'], [(NAME[t], f'{TROW[t]["Rate"]}/{TROW[t]["Rate2"]} · {TROW[t]["Cooldown"]}', f'{TV[PREV][(t, "base")]["dummy"]:.1f} → {TV[NEW][(t, "base")]["dummy"]:.1f}', f'{TV[PREV][(t, "base")]["boss"]:.1f} → {TV[NEW][(t, "base")]["boss"]:.1f}', f'{TV[PREV][(t, "base")]["swarm"]:.0f} → {TV[NEW][(t, "base")]["swarm"]:.0f}', f'{TV[NEW][(t, "base")]["one"]:.1f}', f'{TV[NEW][(t, "A")]["dummy"]:.0f} / {TV[NEW][(t, "B")]["dummy"]:.0f}') for t in T12])}
## 3. 터렛 k50 · 돌파 A/B
{tb(['터렛', f'{PN} A / B', f'{N}차 A / B', f'돌파 A/B 차이'], [(NAME[t], f'{F[PREV][t, "A"]:.2f} / {F[PREV][t, "B"]:.2f}', f'{F[NEW][t, "A"]:.2f} / {F[NEW][t, "B"]:.2f}', f'{AB[PREV][t]:.2f} → {AB[NEW][t]:.2f}') for t in T])}
## 4. 스테이지 1~20 무강화 승수 ({PN} → {N}차, 18판)
{tb(['St', '기믹', '약점'] + [k for _, k in PO] + ['섞어 50초 안 패', '섞어 체력', '섞어 보스 도달', '섞어 진 시각', f'섞어 lvT'], [(n, st[n]['Gimmick'], st[n]['Weak'], *[f'{o1[(n, p)]["win"]} → {n2[(n, p)]["win"]}' for p, _ in PO], f'{early(o1, [n])} → {early(n2, [n])}', f'{n2[(n, "mixed")]["hp"]:.0%}', f'{n2[(n, "mixed")]["reach"]}/18', n2[(n, "mixed")]['loss'] or '-', ' · '.join(f'{x:.0f}' for x in n2[(n, 'mixed')]['lvT'][:8])) for n in range(1, 21)])}
## 5. 30일 진행 (하루 18판 · 광고 안 봄 · 무과금, 한 번씩)
{tb(['날'] + [nm + ' 최고 · 엘리트 · 기지 Lv · 장비' for _, nm in PK], [(d, *[f'{P[k][d]["best"]} · {P[k][d]["eliteBest"]} · {P[k][d]["baseLv"]} · {gear(P[k][d].get("gear"))}' if d in P[k] else '-' for k, _ in PK]) for d in DAYS])}
## 6. 20레벨 · 도전 모드
- 스테이지 1~20 섞어 평균 20레벨 {avg(L20[PREV]):.0f} → {avg(L20[NEW]):.0f}초 ({min(L20[NEW]):.0f}~{max(L20[NEW]):.0f})
- 1~100 표본: {G20[NEW][0]}/{G20[NEW][1]}판 · 평균 {G20[NEW][2]:.0f}초
- 엘리트 군단 (이긴 판 / 진 시각): {' / '.join(f'{n}: {SV[NEW][(n, "mixed")]["win"]}/3 ({SV[NEW][(n, "mixed")]["loss"] or "-"})' for n, _ in sorted(SV[NEW]))}
- 무한 모드 8분 Lv: {' / '.join(f'{n}: {EN[NEW][(n, "mixed")]["lv"]:.0f}' for n, _ in sorted(EN[NEW]))}

## 7. 해석 (Claude)
{strip(NOTE.replace('<li>', '- ').replace('</li>', ''))}

<!-- 작성 완료 -->
"""
fo = open(os.path.join(ROOT, *REQ.split('/')), 'w', encoding='utf-8'); fo.write(md); fo.close()
print('ok', out, REQ, f'{NPASS}/{NJ}')
