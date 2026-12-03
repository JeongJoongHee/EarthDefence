# -*- coding: utf-8 -*-
"""12-03 12차 밸런스 N차 (요청 사항/12차_밸런스_N차_적용명세.md, Antigravity) 반영 · 측정 → 12차_밸런스_N차_결과.html (키 earthdef-rev12<x>-r-1203)
                                                       + 요청 사항/12차_밸런스_(N+1)차_Gemini_요청서.md (명세 판정 결과 전달)
사용: PYTHONUTF8=1 python tools/report_rev12n.py <N> "<시험 한 줄>"     (N = 3 부터. 2차는 report_rev12b.py)
 라벨: 1차 rev12 · 2차 rev12b · 3차 rev12c · 4차 rev12d … (Logs/Bal rework_<라벨>* · feature_/turret_<라벨> · bal_<라벨>p_1000 · _5000)
 해석 글 = Logs/Bal/<라벨>_note.html (첫 줄 <!--ask …--> = 결정 칸 설명) · 바뀐 값 = 아래 CHANGES[N]
 판정 기준 = 명세 4절 (3차 명세 "9/9 최종 합격 기준" — 2차 5.2절과 같은 숫자)"""
import os, sys, re, json, csv, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BAL = os.path.join(ROOT, 'Earth_Defence/Logs/Bal/')
J = lambda n: json.load(open(BAL + n + '.json', encoding='utf-8'))
R = lambda n: {(r['stage'], r['policy']): r for r in J('rework_' + n)}
N = int(sys.argv[1]); TESTS = sys.argv[2] if len(sys.argv) > 2 else ''
LB = lambda k: 'rev12' + ('' if k == 1 else chr(ord('a') + k - 1))
NEW, PREV = LB(N), LB(N - 1)
CHANGES = {   # 차수마다: (표, 칸, 값) · 노란 줄 스테이지 · 표 도구 메모
 3: ([('Config', 'Chapter_Step_HP', '1 → 1.09 (스테이지 20 부터 10 스테이지마다 적 체력 계단)'), ('Config', 'Gim_Split_Chance', '0.3 → 0.25 (분열 증식)'),
      ('Stage 체력 배율 (STAGE_X)', '1 · 2 · 12 · 19 · 20', '0.90 → 0.80 · 1.04 → 1.10 · 1.32 → 1.38 · 1.08 → 1.16 · 1.04 → 0.95 (계단 1.09 상쇄)'),
      ('시험', 'PlayTestRework', 'RwConfig Gim_Split_Chance 0.25 · Chapter_Step_HP 1.09 · 기준 BaseHP 1 x0.80 · 20 x0.95')],
     (1, 2, 12, 19, 20), 'REV12C_CONFIG · STAGE_X'),
 4: ([('Config', 'Gim_Rush_Crash', '1.5 → 1.25 (유성 폭격 충돌 피해 6배 → 5배, 폭탄 운석 7.8 → 6.5배 · 유성 폭격 스테이지 1 · 6 · 11 · 16 … 모두)'), ('Config', 'Chapter_Step_HP', '1.09 → 1.08'),
      ('Stage 체력 배율 (STAGE_X)', '1 · 20', '0.80 → 0.86 · 0.95 → 0.96 (계단 1.08 상쇄)'), ('String', 'gimd_meteor_rush', '충돌 피해 6배 → 5배 (rev11_tables.py GIM · rework1130_tables.py 같이)'),
      ('시험', 'PlayTestRework', 'RwConfig Gim_Rush_Crash 1.25 · Chapter_Step_HP 1.08 · 기준 BaseHP 1 x0.86 · 20 x0.96')],
     (1, 6, 11, 16, 20), 'REV12D_CONFIG · STAGE_X · gimd_meteor_rush'),
 5: ([('Config', 'Gim_Rush_Break_Amp', '120 → 155 (유성 폭격에서 관통포 · 쾅쾅 대포 운석 파쇄 피해 +%, 다른 터렛 0)'),
      ('Stage 체력 배율 (STAGE_X)', '1', '0.86 → 0.80'),
      ('시험', 'PlayTestRework', 'RwConfig Gim_Rush_Break_Amp 155 · 기준 BaseHP 1 x0.80')],
     (1, 6, 11, 16), 'REV12E_CONFIG · STAGE_X'),
 6: ([('Config', 'Gim_Rush_Break_Amp', '155 → 135 (유성 폭격에서 관통포 · 쾅쾅 대포 운석 파쇄 피해 +%)'), ('Config', 'Chapter_Step_HP', '1.08 → 1.07'),
      ('Stage 체력 배율 (STAGE_X)', '1 · 20', '0.80 → 0.70 · 0.96 → 0.97 (계단 1.07 상쇄)'),
      ('시험', 'PlayTestRework', 'RwConfig Gim_Rush_Break_Amp 135 · Chapter_Step_HP 1.07 · 기준 BaseHP 1 x0.70 · 20 x0.97')],
     (1, 6, 11, 16, 20), 'REV12F_CONFIG · STAGE_X'),
}
CH, HL, TOOLNOTE = CHANGES[N]
V = ('aff6', PREV, NEW)
D = {v: R(v) for v in V}; GOD = {v: R(v + '_god') for v in V}; SV = {v: R(v + '_surv') for v in V}; EN = {v: R(v + '_endless') for v in V}
o6, o1, n2 = D['aff6'], D[PREV], D[NEW]
P1, P2 = f'{N - 1}차', f'{N}차'
PO = [('counter', '카운터'), ('mixed', '섞어'), ('random', '아무거나'), ('avoid', '안 고름')]
LVI = {2: 0, 5: 1, 10: 2, 15: 3, 17: 4, 18: 5, 19: 6, 20: 7, 23: 8}
st = {int(r['Stage']): r for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig'))}
NAME = {r['Id']: r['Name'] for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Turret.csv'), encoding='utf-8-sig'))}
mmss = lambda s: f'{int(s) // 60}:{int(s) % 60:02d}' if s else '-'
LT = lambda r, lv: r['lvT'][LVI[lv]]
avg = lambda xs: sum(xs) / len(xs) if xs else 0
win = lambda d, n, p: d[(n, p)]['win']
tot = lambda d, p, a, b: sum(d[(n, p)]['win'] for n in range(a, b + 1)) / sum(d[(n, p)]['n'] for n in range(a, b + 1))
losses = lambda r: [float(x) for x in str(r.get('loss') or '').split(',') if x.strip()]
early = lambda d, ns, p='mixed', t=50: sum(sum(x < t for x in losses(d[(n, p)])) for n in ns)
ES = (3, 4, 5, 8, 15, 18); A20 = range(2, 21)

# ---- 터렛 k50 · 돌파 A/B
F = {k: {(r['turret'], r['line']): r['k50'] for r in J('feature_' + k)} for k in V}
T = sorted({r['turret'] for r in J('feature_v12')})   # 12종 (증폭탑은 피해 없음)
KR = {k: {l: max(f[t, l] for t in T) / min(f[t, l] for t in T) for l in 'AB'} for k, f in F.items()}
def abr(name):
    tv = J('turret_' + name); o = {}
    for t in T:
        a, b = (next(r for r in tv if r['turret'] == t and r['cfg'] == x) for x in 'AB'); o[t] = max(max(a[k], b[k]) / min(a[k], b[k]) for k in ('dummy', 'boss') if min(a[k], b[k]) > 0)   # 대장 카피 산탄(A)은 허수아비 장면에 안 닿음 → 0 은 뺌
    return o
AB = {k: abr(k) for k in V}; ab = sum(v <= 2 for v in AB[NEW].values())

# ---- 레벨 시각
E10 = {v: {lv: avg([LT(D[v][(n, 'mixed')], lv) for n in range(1, 11)]) for lv in (2, 5, 10)} for v in V}
L20 = {v: [LT(D[v][(n, 'mixed')], 20) for n in range(1, 21)] for v in V}
G20 = {v: (sum(r['n20'] for r in GOD[v].values()), sum(r['n'] for r in GOD[v].values()), avg([LT(r, 20) for r in GOD[v].values()])) for v in V}

# ---- 진행 곡선 (새 시뮬 = 2차부터)
def prog(label):
    try: d = J('bal_' + label)
    except Exception: return None
    m = {x['day']: x for x in d['days']}
    return {day: m[day] for day in (1, 2, 3, 5, 7, 10, 14, 20, 30) if day in m}
PK = ('aff6bp_1000', PREV + 'p_1000', NEW + 'p_1000', NEW + 'p_5000')
PN = {'aff6bp_1000': '6차 근사 (씨앗 1000)', PREV + 'p_1000': f'12차 {P1} (씨앗 1000)', NEW + 'p_1000': f'12차 {P2} (씨앗 1000)', NEW + 'p_5000': f'12차 {P2} (씨앗 5000)'}
for sd in ('3000', '7000'):   # 참고 씨앗 (판정은 명세대로 1000 · 5000 만)
    if os.path.exists(BAL + 'bal_' + NEW + 'p_' + sd + '.json'): PK += (NEW + 'p_' + sd,); PN[NEW + 'p_' + sd] = f'12차 {P2} (씨앗 {sd}, 참고)'
P = {k: prog(k) for k in PK}
def pday(k, d): return P[k][d]['best'] if P[k] and d in P[k] else None
def prog_ok():
    if N >= 5:   # 5차 명세 4절 ⑥: 두 씨앗 평균 1일 11~15 · 7일 35~43 · 30일 75~83 + 두 씨앗 모두 30일 75~83
        ks = (NEW + 'p_1000', NEW + 'p_5000'); v = {d: [pday(k, d) for k in ks] for d in (1, 7, 30)}
        if None in sum(v.values(), []): return False
        return 11 <= avg(v[1]) <= 15 and 35 <= avg(v[7]) <= 43 and 75 <= avg(v[30]) <= 83 and all(75 <= x <= 83 for x in v[30])
    for k in (NEW + 'p_1000', NEW + 'p_5000'):
        a, b, c = pday(k, 1), pday(k, 7), pday(k, 30)
        if None in (a, b, c) or not (11 <= a <= 15 and 35 <= b <= 43 and 75 <= c <= 83): return False
    return True

S1 = {p: n2[(1, p)] for p, _ in PO}
reg = (2, 9, 12, 19); odd = (11, 18)
RUSH = (1, 6, 11, 16)   # 유성 폭격 스테이지 (4차 충돌 배율이 모두 걸림)
CK = [
 ('① 스테이지 1 무강화 섞어 9~13/18 (50~75%) · 이긴 판 체력 90% 미만 · 아무거나 / 안 고름 4판 이하',
  ' · '.join(f'{k} {win(o1, 1, p)} → <b>{win(n2, 1, p)}</b>' for p, k in PO) + f' · 섞어 이긴 판 체력 {S1["mixed"]["hp"]:.0%}',
  9 <= win(n2, 1, 'mixed') <= 13 and (S1['mixed']['hp'] < .9 or win(n2, 1, 'mixed') == 0) and win(n2, 1, 'random') <= 4 and win(n2, 1, 'avoid') <= 4),
 ('② 시작 50초 안에 지는 판 (섞어) — 스테이지 3 · 4 · 5 · 8 · 15 · 18 / 2~20 전체',
  f'{early(o1, ES)} → <b>{early(n2, ES)}</b>판 / {early(o1, A20)} → <b>{early(n2, A20)}</b>판 (6차 {early(o6, ES)} / {early(o6, A20)})', None),
 ('② 엘리트 군단 (스테이지 5 · 10 · 20, 3판씩) 이긴 판',
  ' · '.join(f'{n} {SV[PREV][(n, "mixed")]["win"]} → <b>{SV[NEW][(n, "mixed")]["win"]}</b>/3' for n in (5, 10, 20)) + f' (6차 {" · ".join(str(SV["aff6"][(n, "mixed")]["win"]) for n in (5, 10, 20))})', None),
 ('③ 스테이지 4~20 무강화 섞어 평균 40~60%', f'{tot(o6, "mixed", 4, 20):.0%} (6차) · {tot(o1, "mixed", 4, 20):.0%} → <b>{tot(n2, "mixed", 4, 20):.0%}</b>', .4 <= tot(n2, 'mixed', 4, 20) <= .6),
 ('③ 재생 군체 2 · 9 · 12 · 19 (섞어 / 아무거나)', ' · '.join(f'{n} {win(o1, n, "mixed")}/{win(o1, n, "random")} → <b>{win(n2, n, "mixed")}/{win(n2, n, "random")}</b>' for n in reg), None),
 ('③ 이상 벽 11 · 18 (섞어 / 안 고름)', ' · '.join(f'{n} {win(o1, n, "mixed")}/{win(o1, n, "avoid")} → <b>{win(n2, n, "mixed")}/{win(n2, n, "avoid")}</b>' for n in odd), None),
 ('③ 유성 폭격 1 · 6 · 11 · 16 (섞어 / 안 고름)', ' · '.join(f'{n} {win(o1, n, "mixed")}/{win(o1, n, "avoid")} → <b>{win(n2, n, "mixed")}/{win(n2, n, "avoid")}</b>' for n in RUSH), None),
 ('④ 스테이지 1~10 섞어 Lv 2 10~14초', f'{E10[PREV][2]:.1f} → <b>{E10[NEW][2]:.1f}</b>초 (Lv 5 {E10[NEW][5]:.1f} · Lv 10 {E10[NEW][10]:.1f})', 10 <= E10[NEW][2] <= 14),
 ('④ 스테이지 1~20 섞어 평균 20레벨 3:10~3:30', f'{mmss(avg(L20[PREV]))} → <b>{mmss(avg(L20[NEW]))}</b>', 190 <= avg(L20[NEW]) <= 210),
 ('④ 1~100 표본 (기지 안 죽음) 20레벨', f'{G20[PREV][0]}/{G20[PREV][1]} → <b>{G20[NEW][0]}/{G20[NEW][1]}</b>판 · 평균 {G20[NEW][2]:.0f}초', G20[NEW][0] == G20[NEW][1]),
 ('⑤ 터렛 k50 3.0배 이내', f'A {KR[PREV]["A"]:.2f} → <b>{KR[NEW]["A"]:.2f}</b> · B {KR[PREV]["B"]:.2f} → <b>{KR[NEW]["B"]:.2f}</b>배', max(KR[NEW].values()) <= 3),
 ('⑤ 돌파 A/B 2.0배 이내', f'{ab}/12' + (' (넘음: ' + ' · '.join(f'{NAME[t]} {v:.2f}' for t, v in AB[NEW].items() if v > 2) + ')' if ab < 12 else ''), ab == 12),
 ('⑥ 30일 진행 (씨앗 1000 · 5000 ' + ('평균): 1일 11~15 · 7일 35~43 · 30일 75~83 + 두 씨앗 모두 30일 75~83' if N >= 5 else '둘 다): 1일 11~15 · 7일 35~43 · 30일 75~83'),
  ' / '.join(f'씨앗 {k[-4:]} {pday(k, 1)} · {pday(k, 7)} · <b>{pday(k, 30)}</b>' for k in (NEW + 'p_1000', NEW + 'p_5000')) + (' · <b>평균 ' + ' · '.join(f'{avg([pday(NEW + "p_1000", d) or 0, pday(NEW + "p_5000", d) or 0]):.1f}' for d in (1, 7, 30)) + '</b>' if N >= 5 else '') + f' ({P1} 씨앗 1000 {pday(PREV + "p_1000", 1)} · {pday(PREV + "p_1000", 7)} · {pday(PREV + "p_1000", 30)} · 6차 근사 {pday("aff6bp_1000", 1)} · {pday("aff6bp_1000", 7)} · {pday("aff6bp_1000", 30)})',
  prog_ok()),
 ('⑦ 자동 시험 20종 · 안드로이드 컴파일', E(TESTS.split(':')[0]), '오류 0' in TESTS and '성공' in TESTS)]
for a, b, c in CK: print('-' if c is None else 'O' if c else 'X', a, '|', re.sub('<[^>]+>', '', b))
NPASS = sum(1 for _, _, c in CK if c); NJ = sum(1 for _, _, c in CK if c is not None)
cell = lambda c: '<td>참고</td>' if c is None else f'<td class="{"ok" if c else "bad"}">{"합격" if c else "확인 필요"}</td>'
crit = f'<table><tr><th>명세 합격 기준</th><th>12차 {P1} → {P2}</th><th>판정</th></tr>' + ''.join(f'<tr><td>{E(a)}</td><td>{b}</td>{cell(c)}</tr>' for a, b, c in CK) + '</table>'
rows = ''
for n in range(1, 21):
    c = ''.join(f'<td>{o1[(n, p)]["win"]} → <b>{n2[(n, p)]["win"]}</b></td>' for p, _ in PO)
    m = n2[(n, 'mixed')]
    ch = ' class="hl"' if n in HL else ''
    rows += f'<tr{ch}><td>{n}</td><td>{E(st[n]["Name"])}</td><td>{o6[(n, "mixed")]["win"]}</td>{c}<td>{early(o1, [n])} → <b>{early(n2, [n])}</b></td><td>{m["hp"]:.0%}</td><td>{LT(m, 2):.1f}</td><td>{mmss(LT(m, 20))}</td></tr>'
kt = f'<table><tr><th>터렛</th><th>{P1} k50 A / B</th><th>{P2} k50 A / B</th><th>돌파 A/B 차이 ({P1} → {P2})</th></tr>' + ''.join(f'<tr><td>{NAME[t]}</td><td>{F[PREV][t, "A"]:.2f} / {F[PREV][t, "B"]:.2f}</td><td><b>{F[NEW][t, "A"]:.2f} / {F[NEW][t, "B"]:.2f}</b></td><td>{AB[PREV][t]:.2f} → {AB[NEW][t]:.2f}배</td></tr>' for t in sorted(T, key=lambda t: -F[NEW][t, 'A'])) + '</table>'
def progt():
    ks = [k for k in PK if P[k]]
    if not ks: return '<p>(측정 없음)</p>'
    days = sorted(set().union(*[P[k].keys() for k in ks]))
    t = '<table><tr><th>날</th>' + ''.join(f'<th>{PN[k]}<br>최고 · 엘리트 최고 · 기지 Lv</th>' for k in ks) + '</tr>'
    for d in days:
        t += f'<tr><td>{d}일</td>' + ''.join(f'<td>{P[k][d]["best"]} · {P[k][d]["eliteBest"]} · {P[k][d]["baseLv"]}</td>' if d in P[k] else '<td>-</td>' for k in ks) + '</tr>'
    return t + '</table><p class="note">하루 18판 · 광고 안 봄 · 무과금 (PlayTest.RunBal, 2차부터 별 3개 스테이지에서 엘리트도 함). 6차 근사 = 적 체력 · 공격 · 판 진행만 6차 62 · 42 · 3.9 (2차 때 잼, 나머지는 12차 2차 값). 한 번 잰 값이라 흔들림이 큽니다.</p>'
PROG = progt()

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', f'<title>12차 밸런스 {P2} 반영 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', '  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6} tr.hl td{background:#fff7e6}\n  .tablewrap{overflow-x:auto}\n</style>')
KEY = f'earthdef-{NEW}-r-1203'
script = re.sub(r"var KEY='[^']*'", f"var KEY='{KEY}'", tpl[tpl.index('<script>'):])
li = lambda i, tag, t, y: f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{y}</span></span></label></li>'
NOTE = open(BAL + NEW + '_note.html', encoding='utf-8').read() if os.path.exists(BAL + NEW + '_note.html') else ''
ask = re.search(r'<!--ask (.*?)-->', NOTE, re.S); NOTE = re.sub(r'<!--ask .*?-->', '', NOTE, flags=re.S)
SPEC = f'요청 사항/12차_밸런스_{N}차_적용명세.md'; REQ = f'요청 사항/12차_밸런스_{N + 1}차_Gemini_요청서.md'
cht = '<table><tr><th>표</th><th>칸</th><th>바꾼 값</th></tr>' + ''.join(f'<tr><td>{E(a)}</td><td><code>{E(b)}</code></td><td>{E(c)}</td></tr>' for a, b, c in CH) + '</table>'
ID = NEW.replace('rev12', 'r12')
body = f"""<h1>12차 밸런스 {P2} — 반영 · 측정 결과</h1>
<p class="note">2026-12-03 · <code>{SPEC}</code> (Antigravity) 값 그대로 · 사용자 지시 "명세가 오면 검토 · 반영, 100% 문제없을 때까지" · Gemini 전달 = <code>{REQ}</code></p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip"><b>먼저 읽어 주세요</b>{NOTE}</div>
<h2>확인해 주세요</h2><ul class="todo">
{li(ID + '-next', '결정', '다음 단계', ask.group(1)) if ask else ''}
{li(ID + '-play', '확인', '직접 몇 판: 스테이지 1 (강화 없이 1~2별쯤 되는지) · 5 · 15 (시작하자마자 무너지지 않는지) · 20 이후 (계단이 느껴지는지)', '숫자는 명세 값 그대로입니다.')}
</ul>
<h2>명세 합격 기준 판정 — {NPASS}/{NJ} 합격</h2><div class="tablewrap">{crit}</div>
<h3>스테이지 1~20 무강화 (공식 씨앗 18판, 이긴 판 · 12차 {P1} → {P2})</h3>
<p class="note">시험 세이브 = 기지 · 터렛 Lv 1 · 장비 없음. 노란 줄 = 이번에 배율을 바꾼 스테이지. 50초 안 = 섞어가 시작 50초 안에 진 판 수.</p>
<div class="tablewrap"><table><tr><th>St</th><th>던전</th><th>6차 섞어</th>{''.join(f'<th>{k}</th>' for _, k in PO)}<th>50초 안 (섞어)</th><th>섞어 남은 체력</th><th>첫 카드</th><th>20레벨</th></tr>{rows}</table></div>
<h3>진행 곡선 (30일)</h3>{PROG}
<h3>터렛 세기</h3><p class="note">터렛 · 카드 성능은 그대로라 같은 값이 나와야 하는 확인용입니다 (k50 ±17% 흔들림).</p><div class="tablewrap">{kt}</div>
<h2>바꾼 것</h2><div class="tablewrap">{cht}</div>
<p class="note">표: <code>tools/rework1130_tables.py</code> ({TOOLNOTE}) → <code>tools/rev11_tables.py</code> → TableConverter.RunBatch. 게임 코드 0줄.</p>
<h2>시험</h2><p>{E(TESTS)}</p>
"""
out = os.path.join(ROOT, f'12차_밸런스_{N}차_결과.html'); fo = open(out, 'w', encoding='utf-8'); fo.write(head + body + script); fo.close()

tb = lambda h, rs: '| ' + ' | '.join(h) + ' |\n' + '|---' * len(h) + '|\n' + ''.join('| ' + ' | '.join(str(x) for x in r) + ' |\n' for r in rs)
strip = lambda s: re.sub(r'<[^>]+>', '', s)
def progmd():
    ks = [k for k in PK if P[k]]
    if not ks: return '(측정 없음)\n'
    days = sorted(set().union(*[P[k].keys() for k in ks]))
    return tb(['날'] + [f'{k} 최고 · 엘리트 · 기지 Lv' for k in ks], [(d, *[f'{P[k][d]["best"]} · {P[k][d]["eliteBest"]} · {P[k][d]["baseLv"]}' if d in P[k] else '-' for k in ks]) for d in days])
ALL = NPASS == NJ
md = f"""# 12차 밸런스 {P2} 측정 결과 · {N + 1}차 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-12-03 · `{SPEC}` 값 그대로 반영 뒤 명세 합격 기준을 잼 · 보고서 `12차_밸런스_{N}차_결과.html`
- **판정**: **{NPASS}/{NJ} 합격** (참고 항목 제외){' — 모두 합격. 더 고칠 것이 없으면 회신 없이 마감해도 됩니다.' if ALL else ''}
- **원자료** (`Earth_Defence/Logs/Bal/`): `rework_{NEW}.json` (공식 18판, seed=3 probeN=18) · `rework_{NEW}_god/_surv/_endless.json` · `feature_{NEW}.json` · `turret_{NEW}.json` · `bal_{NEW}p_1000.json` · `bal_{NEW}p_5000.json`
- **비교 기준**: 12차 {P1} `rework_{PREV}*.json` · `bal_{PREV}p_1000.json` · 6차 `rework_aff6*.json` · `bal_aff6bp_1000.json` (6차 근사, 새 시뮬)
- **요청**: 필요하면 {N + 1}차 명세 → `요청 사항/12차_밸런스_{N + 1}차_적용명세.md`, 마지막 줄 `<!-- 작성 완료 -->`. Claude 는 값을 명세 밖으로 바꾸지 않았습니다. AAB 는 사용자 승인 전 굽지 않습니다.
- **lvT 칸**: Lv 2 · 5 · 10 · 15 · 17 · 18 · 19 · 20 에 오른 평균 시각(초, 0 = 못 오름)

## 1. 합격 기준 판정
{tb(['기준', f'12차 {P1} → {P2}', '판정'], [(a, strip(b), '참고' if c is None else '합격' if c else '**확인 필요**') for a, b, c in CK])}
## 2. 스테이지 1~20 무강화 승수 (12차 {P1} → {P2}, 18판)
{tb(['St', '기믹', '약점', '6차 섞어'] + [k for _, k in PO] + ['섞어 50초 안 패', '섞어 체력', f'섞어 lvT ({P2})'], [(n, st[n]['Gimmick'], st[n]['Weak'], o6[(n, 'mixed')]['win'], *[f'{o1[(n, p)]["win"]} → {n2[(n, p)]["win"]}' for p, _ in PO], f'{early(o1, [n])} → {early(n2, [n])}', f'{n2[(n, "mixed")]["hp"]:.0%}', ' · '.join(f'{x:.0f}' for x in n2[(n, 'mixed')]['lvT'][:8])) for n in range(1, 21)])}
## 3. 진 판 (12차 {P2}, 섞어 · 안 고름)
{tb(['St', '섞어 보스 도달 / 판', '섞어 보스 남은 체력', '섞어 진 시각', '안 고름 보스 도달', '안 고름 진 시각'], [(n, f'{n2[(n, "mixed")]["reach"]}/18', f'{n2[(n, "mixed")]["bossLeft"]:.0%}', n2[(n, "mixed")]['loss'] or '-', f'{n2[(n, "avoid")]["reach"]}/18', n2[(n, "avoid")]['loss'] or '-') for n in range(1, 21)])}
## 4. 진행 곡선 30일 (하루 18판 · 광고 안 봄 · 무과금, 한 번씩)
{progmd()}
## 5. 20레벨 · 도전 모드
- 스테이지 1~20 섞어 평균 20레벨 {avg(L20[PREV]):.0f} → {avg(L20[NEW]):.0f}초 ({min(L20[NEW]):.0f}~{max(L20[NEW]):.0f})
- 1~100 표본: {G20[NEW][0]}/{G20[NEW][1]}판 · 평균 {G20[NEW][2]:.0f}초
- 엘리트 군단 (이긴 판 / lvT): {' / '.join(f'{n}: {SV[NEW][(n, "mixed")]["win"]}/3 · ' + ' · '.join(f'{x:.0f}' for x in SV[NEW][(n, 'mixed')]['lvT']) + f' (진 시각 {SV[NEW][(n, "mixed")]["loss"] or "-"})' for n, _ in sorted(SV[NEW]))}
- 무한 모드 lvT: {' / '.join(f'{n}: ' + ' · '.join(f'{x:.0f}' for x in EN[NEW][(n, 'mixed')]['lvT']) + f' (8분 Lv {EN[NEW][(n, "mixed")]["lv"]:.0f})' for n, _ in sorted(EN[NEW]))}

## 6. 터렛 k50 · 돌파 A/B (성능 그대로 — 확인용)
{tb(['터렛', f'{P1} A / B', f'{P2} A / B', f'돌파 A/B 차이 ({P1} → {P2})'], [(NAME[t], f'{F[PREV][t, "A"]:.2f} / {F[PREV][t, "B"]:.2f}', f'{F[NEW][t, "A"]:.2f} / {F[NEW][t, "B"]:.2f}', f'{AB[PREV][t]:.2f} → {AB[NEW][t]:.2f}') for t in T])}
## 7. 해석 (Claude)
{strip(NOTE.replace('<li>', '- ').replace('</li>', ''))}

<!-- 작성 완료 -->
"""
fo = open(os.path.join(ROOT, *REQ.split('/')), 'w', encoding='utf-8'); fo.write(md); fo.close()
print('ok', out, REQ, f'{NPASS}/{NJ}')
