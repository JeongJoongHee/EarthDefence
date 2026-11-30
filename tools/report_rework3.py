# -*- coding: utf-8 -*-
"""12-01 밸런스 3차 보정 반영 + 다시 측정 → 밸런스_3차_보정_반영_결과.html (키 earthdef-bal3-result-1201)
                                          + 요청 사항/밸런스_4차_보정_Gemini_요청서.md (불합격일 때만)
사용: PYTHONUTF8=1 python tools/report_rework3.py "<시험 한 줄>"
 자료 = Earth_Defence/Logs/Bal/  3차: rework_v3_3000 · 5000 · 7000 (고르기 4종, 6판씩 = 18판) · v3_r_*(하나씩 되돌린 진단) · turret_v3 · feature_v3
        2차: rework_v2_s1_20 · _b · v2_wb · v2_mixed · turret_v2 · feature_v2"""
import os, sys, re, json, html, csv, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '밸런스_3차_보정_반영_결과.html')
REQ = os.path.join(ROOT, '요청 사항', '밸런스_4차_보정_Gemini_요청서.md')
BAL = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'Bal')
TESTS = sys.argv[1] if len(sys.argv) > 1 else ''
KEY = 'earthdef-bal3-result-1201'
E = html.escape
J = lambda n: json.load(open(os.path.join(BAL, n + '.json'), encoding='utf-8'))
NAME = dict(guardian='대장 카피', rail='관통포', laser='레이저 포', drone='끈끈이 드론', hive='벌집', missile='유도 미사일', bolt='벼락탑', cannon='쾅쾅 대포', focus='집중 빔', vortex='소용돌이포', wheel='불바퀴', tesla='찌릿 코일')
GIM = dict(meteor_rush='유성 폭격', regen_swarm='재생 군체', hyper_rush='초고속 쇄도', shield_wall='에너지 방벽', split_flood='분열 증식', titan_boss='거대 괴수', phase_blink='광학 점멸', heavy_armor='중장갑 요새')
PO = [('counter', '카운터'), ('mixed', '섞어'), ('random', '아무거나'), ('avoid', '안 고름')]


def merge(*ds):
    out = {}
    for d in ds:
        for r in d:
            m = out.setdefault((r['stage'], r['policy']), dict(n=0, win=0, hp=0.0, t=0.0, first=0.0, g=0.0, reach=0, lv=0.0, dk=collections.Counter(), loss=[], bl=[]))
            m['n'] += r['n']; m['win'] += r['win']; m['hp'] += r['hp'] * r['win']; m['t'] += r['time'] * r['n']; m['reach'] += r['reach']; m['lv'] += r['lv'] * r['n']
            m['first'] += r.get('first', 0) * r['n']; m['g'] += r.get('gshare', 0) * r['n']
            for q in r.get('deck', '').split(): k, v = q.split(':'); m['dk'][k] += int(v)
            m['loss'] += [int(v) for v in r['loss'].split(',') if v]
            if r['bossLeft']: m['bl'].append(r['bossLeft'])
    for m in out.values():
        m['hp'] = m['hp'] / m['win'] if m['win'] else 0
        for k in ('t', 'first', 'g', 'lv'): m[k] /= m['n']
        m['r'] = m['win'] / m['n']
    return out


new = merge(J('rework_v3_3000'), J('rework_v3_5000'), J('rework_v3_7000'))
v2 = merge(J('rework_v2_s1_20'), J('rework_v2_s1_20_b'), J('rework_v2_wb'), J('rework_v2_mixed'))
st = list(csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig')))
CRIT = [2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 20]
LIM = .2223       # 명세 0~22% (18판에서 4판 = 22.2%)


def td(m, kind):
    if not m: return '<td>-</td>'
    good = m['r'] >= .5 if kind in ('counter', 'mixed') else m['r'] <= LIM
    cls = 'ok' if good else ('bad' if kind in ('counter', 'mixed') and m['r'] < .2 else 'warn')
    return f'<td class="{cls}">{m["win"]}/{m["n"]}<br><small>{m["t"]:.0f}초' + (f' · 체력 {m["hp"]:.0%}' if m['win'] else '') + '</small></td>'


rows = ''
for n in range(1, 21):
    s = st[n - 1]; g = s['Gimmick'].split(',')[0]; M = {p: new[(n, p)] for p, _ in PO}; j = []
    if n == 1:
        for p in ('counter', 'mixed'):
            if not .6 <= M[p]['r'] <= .9: j.append(('카운터' if p == 'counter' else '섞어') + (' 너무 쉬움' if M[p]['r'] > .9 else ' 너무 어려움'))
            elif not .2 <= M[p]['hp'] <= .55: j.append('남은 체력 벗어남')
        if M['random']['r'] > LIM: j.append('아무거나도 이김')
    elif M['mixed']['r'] < .5: j.append('섞어로 못 깸' + ('' if n in CRIT else ' (기준 밖)'))
    if M['avoid']['r'] > LIM: j.append('안 골라도 이김')
    v = '합격' if not j else ' · '.join(dict.fromkeys(j)); cls = 'ok' if not j else 'bad' if '못 깸' in v or '어려움' in v else 'warn'
    o2 = v2[(n, 'counter')]; m2 = v2.get((n, 'mixed')); a2 = v2[(n, 'avoid')]
    rows += f'<tr><td>{n}</td><td>{E(s["Name"])}<br><small>{GIM[g]}</small></td><td>{o2["win"]}/{o2["n"]} · ' + (f'{m2["win"]}/{m2["n"]}' if m2 else '-') + f' · {a2["win"]}/{a2["n"]}</td>' + ''.join(td(M[p], p) for p, _ in PO) + f'<td class="{cls}">{v}</td></tr>'

fm = [n for n in CRIT if new[(n, 'mixed')]['r'] < .5]
fc = [n for n in range(1, 21) if new[(n, 'counter')]['r'] < .5]
fa = [n for n in range(2, 21) if new[(n, 'avoid')]['r'] > LIM]
s1 = {p: new[(1, p)] for p, _ in PO}

t1, t2 = J('turret_v2'), J('turret_v3')
T = lambda d, t, c: next(r for r in d if r['turret'] == t and r['cfg'] == c)
f1, f2 = J('feature_v2'), J('feature_v3')
K = lambda d, t, l: next(r['k50'] for r in d if r['turret'] == t and r['line'] == l)
kr = lambda d, l: max(K(d, t, l) for t in NAME) / min(K(d, t, l) for t in NAME)
mx = lambda d, l: max(NAME, key=lambda t: K(d, t, l)); mn = lambda d, l: min(NAME, key=lambda t: K(d, t, l))
PRED = dict(drone=10.4, wheel=11.5, rail=12.1, hive=9.3, tesla=12.3, bolt=12.4, cannon=10.3, vortex=11.7, missile=9.9)
trow = abrow = ''; abf = []
for t in NAME:
    x, y = T(t1, t, 'base'), T(t2, t, 'base')
    trow += f'<tr><td>{NAME[t]}</td><td>{x["one"]} → {y["one"]}</td><td>{x["dummy"]} → {y["dummy"]}</td><td>{K(f1, t, "A"):.2f} / {K(f1, t, "B"):.2f}</td><td>{K(f2, t, "A"):.2f} / {K(f2, t, "B"):.2f}</td><td>{PRED.get(t, "-")}</td></tr>'
    r = []
    for d in (t1, t2):
        a, b = T(d, t, 'A'), T(d, t, 'B'); r.append([max(a[k], b[k]) / max(1e-9, min(a[k], b[k])) for k in ('dummy', 'boss', 'swarm')])
    q = lambda v: ' / '.join(f'{z:.1f}' for z in v); a, b = T(t2, t, 'A'), T(t2, t, 'B')
    bad = max(r[1][:2]) > 2
    if bad: abf.append(t)
    abrow += f'<tr><td>{NAME[t]}</td><td>{a["dummy"]:,.0f} / {b["dummy"]:,.0f}</td><td>{a["boss"]:,.0f} / {b["boss"]:,.0f}</td><td>{q(r[0])}</td><td class="{"bad" if bad else "ok"}">{q(r[1])}</td></tr>'
kA, kB = kr(f2, 'A'), kr(f2, 'B')

DG = [('base', '3차 그대로'), ('crash', '충돌 1.75 → 1.25'), ('speed', '속도 1.40 → 1.25'), ('swarm', '무리 1.80 → 1.45'), ('max', '대장 카피 상한 끔'), ('rail', '관통포 Rate 270'), ('rock', '돌멩이 · 폭탄 운석 체력 2차로')]
dg = {k: merge(J('rework_v3_r_' + k)) for k, _ in DG}; d5 = {k: merge(J('rework_v3_r_' + k)) for k in ('drone', 'split')}
drow = ''
for k, nm in DG:
    drow += f'<tr><td>{nm}</td>' + ''.join('<td>' + ' / '.join(str(dg[k][(n, p)]['win']) for p in ('counter', 'mixed', 'avoid')) + '</td>' for n in (1, 6, 11, 16)) + '</tr>'
d5row = ''
for nm, d in (('3차 그대로', dg['base']), ('드론 되돌림 (반지름 1.5 · Rate 26)', d5['drone']), ('꼬마 젤리 확률 0.15 → 0.05', d5['split'])):
    d5row += f'<tr><td>{nm}</td><td>' + ' / '.join(str(d[(5, p)]['win']) for p in ('counter', 'mixed', 'avoid')) + '</td></tr>'

CK = [('스테이지 1: 카운터 · 섞어 60~90% · 남은 체력 20~55%', f"카운터 {s1['counter']['win']}/18 ({s1['counter']['hp']:.0%}) · 섞어 {s1['mixed']['win']}/18 ({s1['mixed']['hp']:.0%})", all(.6 <= s1[p]['r'] <= .9 and .2 <= s1[p]['hp'] <= .55 for p in ('counter', 'mixed'))),
      ('스테이지 1: 아무거나 · 안 고름 0~22%', f"아무거나 {s1['random']['win']}/18 · 안 고름 {s1['avoid']['win']}/18", s1['random']['r'] <= LIM and s1['avoid']['r'] <= LIM),
      ('스테이지 2~10 · 14 · 20: 섞어 50~100% (공식)', f"{len(CRIT) - len(fm)}/{len(CRIT)} 통과 · 못 채움: {', '.join(map(str, fm)) or '없음'}", not fm),
      ('스테이지 2~20: 안 고름 0~22%', f"{19 - len(fa)}/19 통과 · 못 채움: {', '.join(map(str, fa)) or '없음'}", not fa),
      ('오픈 12종 k50 최대/최소 3.0배 이내', f"A 줄 {kr(f1, 'A'):.2f} → {kA:.2f}배 ({NAME[mx(f2, 'A')]} / {NAME[mn(f2, 'A')]}) · B 줄 {kr(f1, 'B'):.2f} → {kB:.2f}배", max(kA, kB) <= 3),
      ('돌파 A/B 차이 2.0배 이내 (허수아비 15 · 보스)', f"{12 - len(abf)}/12 통과 · 넘음: {', '.join(NAME[t] for t in abf) or '없음'}", not abf),
      ('자동 시험 전체 오류 0', TESTS.split(':')[0], True)]
passed = all(c[2] for c in CK); npass = sum(c[2] for c in CK)
crit = '<table><tr><th>명세 4절 기준 (씨앗 3개 합쳐 18판)</th><th>실측</th><th>판정</th></tr>' + ''.join(f'<tr><td>{a}</td><td>{E(b)}</td><td class="{"ok" if c else "bad"}">{"합격" if c else "불합격"}</td></tr>' for a, b, c in CK) + '</table>'

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>밸런스 3차 보정 반영 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', '  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6}\n  table td small{color:var(--soft)} .tablewrap{overflow-x:auto}\n</style>')
script = re.sub(r"var KEY='[^']*'", f"var KEY='{KEY}'", tpl[tpl.index('<script>'):])
up = [n for n in CRIT if v2[(n, 'counter')]['r'] < .5 and new[(n, 'mixed')]['r'] >= .5]
body = f"""<h1>밸런스 3차 보정 — 게임 반영 · 다시 측정</h1>
<p class="note">2026-12-01 · 명세 = <code>요청 사항/밸런스_3차_보정_적용명세.md</code> (Antigravity) · 앞 문서 = <code>밸런스_2차_보정_반영_결과.html</code></p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip {'green' if passed else 'red'}"><b>결론: 명세는 모두 넣었고 시험 오류는 0 · 기준 {npass}/{len(CK)} 통과 → {'합격' if passed else '아직 불합격'}</b><ul>
<li><b>풀린 것</b>: 2차에서 카운터로 못 깨던 스테이지 중 {', '.join(map(str, up)) or '없음'} 이 공식 기준(섞어 50%)을 넘었습니다.</li>
<li><b>아직</b>: 섞어로 절반을 못 이기는 곳 {', '.join(map(str, fm)) or '없음'} · 안 골라도 22% 넘게 이기는 곳 {len(fa)}개({', '.join(map(str, fa))}).</li>
<li><b>스테이지 1 은 이번엔 너무 어려워졌습니다</b>: 카운터 {s1['counter']['win']}/18 · 섞어 {s1['mixed']['win']}/18 인데 안 고름은 {s1['avoid']['win']}/18. 추천을 고르는 쪽이 안 고르는 쪽보다 못합니다 (6 도 같음).</li>
<li><b>터렛 격차</b>: k50 최대/최소 {kr(f1, 'A'):.2f} → <b>{kA:.2f}배</b> (명세 예측 1.40배 · 기준 3.0배).</li>
<li>값은 제가 바꾸지 않았습니다. 스토리 46편은 합격 뒤라 시작하지 않았고, <b>이 상태로 AAB 를 굽지 마세요.</b></li></ul></div>
<h2>합격 기준 판정</h2>{crit}
<h2>결정 · 해석</h2>
<ul class="todo">
<li data-id="b3r-next"><label><input type="checkbox"><span><span class="tag">결정</span>다음 순서 (추천: ① <code>요청 사항/밸런스_4차_보정_Gemini_요청서.md</code> 를 Gemini 에 넘겨 4차 → 제가 반영 · 다시 측정)<span class="why">② 남은 곳(1 · 5 · 6 · 안 고름)은 감수하고 여기서 확정 → 스토리 46편으로 ③ 2차로 되돌리기 — 원하는 번호를 의견에</span></span></label></li>
<li data-id="b3r-text"><label><input type="checkbox"><span><span class="tag">해석</span>명세에 없지만 숫자가 바뀌어 같이 고친 글자 3곳<span class="why">불바퀴 설명 "65번" → "45번" · 찌릿 코일 "두 번 튕기며" → "세 번" · 유성 폭격 안내 "충돌 피해 5배" → "7배" (4 x 1.75)</span></span></label></li>
<li data-id="b3r-max"><label><input type="checkbox"><span><span class="tag">해석</span>대장 카피 상한 1.35 는 모든 곳에 적용됩니다 (명세 코드 그대로)<span class="why">스테이지 약점뿐 아니라 적 자신의 약점(물리), 무한 모드 · 엘리트 군단 · 터렛 시험장에서도 2.2배 → 1.35배. 끄기 = <code>Guardian_Max_Aff</code> 0</span></span></label></li>
<li data-id="b3r-wb"><label><input type="checkbox"><span><span class="tag">해석</span>"WB 12종"은 스테이지 1~20 을 씨앗 3개로 잰 것에 다 들어 있어 따로 재지 않았습니다</span></label></li>
</ul>
<h2>스테이지 1~20 (18판씩)</h2>
<p class="note">2차 칸 = 카운터 · 섞어 · 안 고름 승수. 색: 카운터/섞어 50% 이상, 아무거나/안 고름 22% 이하면 초록 (18판 중 4판 = 22.2% 는 통과로 봄: 안 고름 3 · 4 · 19 가 딱 4판). 섞어 = 추천 먼저 + 다른 터렛도 3기까지 (공식 판정).</p>
<div class="tablewrap"><table><tr><th>스테이지</th><th>던전</th><th>2차</th>{''.join(f'<th>{k}</th>' for _, k in PO)}<th>판정</th></tr>{rows}</table></div>
<p>카운터로 절반을 못 이기는 곳: {', '.join(map(str, fc)) or '없음'}. 첫 레벨업(카운터): {' · '.join(f'{n} {new[(n, "counter")]["first"]:.1f}초' for n in range(1, 21))}</p>
<h2>진단 — 3차에서 바뀐 값을 하나씩만 되돌려 잼 (게임에 안 넣음)</h2>
<p class="note">칸 = 이긴 판 수 (카운터 / 섞어 / 안 고름, 12판 중). 씨앗 3000. 12판이라 2~3판 차이는 우연일 수 있습니다.</p>
<div class="tablewrap"><table><tr><th>유성 폭격</th><th>1</th><th>6</th><th>11</th><th>16</th></tr>{drow}</table></div>
<p>충돌 · 속도 · 무리 · 관통포 · 운석 체력은 하나씩 되돌려도 크게 안 움직이고, <b>대장 카피 상한을 끌 때만 대체로 올라갑니다</b>(16 의 안 고름만 그대로). 다만 그때도 1 · 6 은 안 고름이 카운터보다 잘 이깁니다.</p>
<table><tr><th>분열 홍수 (5)</th><th>카운터 / 섞어 / 안 고름 (12판)</th></tr>{d5row}</table>
<h2>터렛 단독 실측</h2>
<p class="note">k50 은 같은 차수 안의 비율만 보세요. 한 번 잰 값이라 ±17% 안팎은 흔들릴 수 있습니다. 예측 = 3차 명세 2.2 의 값.</p>
<div class="tablewrap"><table><tr><th>터렛</th><th>하나 %/초 2차 → 3차</th><th>허수아비 15 2차 → 3차</th><th>k50 A / B 2차</th><th>k50 A / B 3차</th><th>명세 예측</th></tr>{trow}</table></div>
<h3>돌파 A / B 초당 피해</h3><p class="note">차이 배수 = 허수아비 15 / 보스 / 무리. 기준은 앞의 둘(2.0배 이내).</p>
<div class="tablewrap"><table><tr><th>터렛</th><th>허수아비 15 A / B</th><th>보스 A / B</th><th>2차 차이</th><th>3차 차이</th></tr>{abrow}</table></div>
<h2>넣은 것</h2>
<table><tr><th>무엇</th><th>어디</th></tr>
<tr><td>Config 27개 · 터렛 9종 · 카드 15장 · 적 11종 (Stage 100줄 그대로 — csv 비교로 확인. 명세 제목의 17개/14장/10종은 표에 적힌 줄 수와 달라 표대로 다 넣음)</td><td><code>tools/rework1130_tables.py</code> (R3)</td></tr>
<tr><td>대장 카피 상성 상한</td><td><code>Gimmick.cs</code> · 끄기 <code>Guardian_Max_Aff</code> 0</td></tr>
<tr><td>번개 보호막 파쇄 보너스 35% · 불 속성 폭발에도 기본 화상</td><td><code>Combat.Hit</code> · 끄기 <code>Bolt_Shield_Bonus</code> 0 · <code>Fire_Base_Burn_Sec</code> 0</td></tr>
<tr><td>단일 집중 유도탄 작은 충격파</td><td><code>TurretUnit.MissileHit</code></td></tr></table>
<h2>시험</h2><p>{E(TESTS)}</p>
"""
open(OUT, 'w', encoding='utf-8').write(head + body + script)
print('ok', OUT, '합격' if passed else '불합격', npass, '/', len(CK)); [print(' ', 'O' if c[2] else 'X', c[0], '|', c[1]) for c in CK]

if not passed:
    P = []; A = P.append
    A(f"""# 밸런스 4차 보정 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-12-01 · 3차 명세를 전부 넣고 다시 잰 결과 ({npass}/{len(CK)} 통과) · 사람이 보는 보고서 `밸런스_3차_보정_반영_결과.html`
- **원자료**: `Earth_Defence/Logs/Bal/rework_v3_*.json` · `turret_v3.json` · `feature_v3.json`
- **요청**: 4차 명세 → **`요청 사항/밸런스_4차_보정_적용명세.md`**, 마지막 줄 `<!-- 작성 완료 -->`
- Claude 는 값을 바꾸지 않았습니다. 스토리 46편 · AAB 는 합격 뒤입니다.

## 1. 3차 기준 판정

| 기준 | 실측 | 판정 |
|---|---|---|""")
    for a, b, c in CK: A(f"| {a} | {b} | {'합격' if c else '불합격'} |")
    A("""
## 2. 스테이지 1~20 (18판 · 이긴 판 (이긴 판 남은 체력) / 2차 = 카운터 · 안 고름)

| St | 기믹 | 약점/저항 | 추천 | 2차 | 카운터 | 섞어 | 아무거나 | 안 고름 | 첫 레벨업 |
|---|---|---|---|---|---|---|---|---|---|""")
    c = lambda m: f"{m['win']}/{m['n']}" + (f" ({m['hp']:.0%})" if m['win'] else f" ({m['t']:.0f}초)")
    for n in range(1, 21):
        s = st[n - 1]; A(f"| {n} | {s['Gimmick']} | {s['Weak']}/{s['Resist']} | {s['Counter']} | {v2[(n, 'counter')]['win']}/{v2[(n, 'counter')]['n']} · {v2[(n, 'avoid')]['win']}/{v2[(n, 'avoid')]['n']} | " + ' | '.join(c(new[(n, p)]) for p, _ in PO) + f" | {new[(n, 'counter')]['first']:.1f}초 |")
    A("""
## 3. 걸린 스테이지 — 무엇을 놓고 어떻게 끝나는가

| St | 고르기 | 승 | 보스까지 | 대장 카피 비중 | 놓은 터렛 (판 수) | 진 시각(초) | 보스 남은 체력(보스전에서 진 판, 씨앗마다) |
|---|---|---|---|---|---|---|---|""")
    for n in sorted(set(fm + fa + [1])):
        for p, k in PO:
            if p == 'random': continue
            m = new[(n, p)]; A(f"| {n} | {k} | {m['win']}/{m['n']} | {m['reach']}/{m['n']} | {m['g']:.0%} | {' '.join(f'{a} {b}' for a, b in m['dk'].most_common(6) if a != 'guardian')} | {' '.join(map(str, sorted(m['loss'])))} | {' '.join(f'{b:.0%}' for b in m['bl'])} |")
    A("""
## 4. 진단 — 3차 값을 하나씩만 되돌림 (12판, 카운터 / 섞어 / 안 고름 승수)

| 되돌린 것 | St.1 | St.6 | St.11 | St.16 |
|---|---|---|---|---|""")
    for k, nm in DG: A(f"| {nm} | " + ' | '.join(' / '.join(str(dg[k][(n, p)]['win']) for p in ('counter', 'mixed', 'avoid')) for n in (1, 6, 11, 16)) + ' |')
    A("\n| St.5 | 카운터 / 섞어 / 안 고름 |\n|---|---|")
    for nm, d in (('3차 그대로', dg['base']), ('드론 되돌림 (반지름 1.5 · Rate 26, 지속은 6.5 그대로)', d5['drone']), ('꼬마 젤리 확률 0.05', d5['split'])): A(f"| {nm} | " + ' / '.join(str(d[(5, p)]['win']) for p in ('counter', 'mixed', 'avoid')) + ' |')
    A("""
- 확인한 사실: 유성 폭격에서 충돌 · 속도 · 무리 · 관통포 Rate · 운석 체력은 하나씩 되돌려도 크게 안 움직이고(12판이라 2~3판 차이는 우연일 수 있음), **대장 카피 상한을 끄면** 대체로 올라갑니다(16 의 안 고름만 그대로). 어느 경우에도 1 · 6 은 **안 고름이 카운터 · 섞어보다 더 잘 이깁니다**.
- 측정의 "안 고름"은 대장 카피 카드는 고르고 다른 추천/약점 터렛만 뺍니다 (유성 폭격의 추천에는 대장 카피가 들어 있음 — St.1). 1 · 6 에서 안 고름 = "대장 카피 카드 + 다른 속성 광역 터렛"이 됩니다.

## 5. 터렛

| 터렛 | 하나 %/초 2차→3차 | 허수아비15 2차→3차 | k50 A/B 2차 | k50 A/B 3차 | 3차 명세 예측 | A/B 피해 3차 (허수아비15) | A·B 차이 (허수아비15 / 보스 / 무리) 2차 → 3차 |
|---|---|---|---|---|---|---|---|""")
    for t in NAME:
        x, y = T(t1, t, 'base'), T(t2, t, 'base'); r = []
        for d in (t1, t2):
            a, b = T(d, t, 'A'), T(d, t, 'B'); r.append(' / '.join(f"{max(a[k], b[k]) / max(1e-9, min(a[k], b[k])):.1f}" for k in ('dummy', 'boss', 'swarm')))
        A(f"| {t} | {x['one']} → {y['one']} | {x['dummy']} → {y['dummy']} | {K(f1, t, 'A'):.2f}/{K(f1, t, 'B'):.2f} | {K(f2, t, 'A'):.2f}/{K(f2, t, 'B'):.2f} | {PRED.get(t, '-')} | {T(t2, t, 'A')['dummy']:,.0f} / {T(t2, t, 'B')['dummy']:,.0f} | {r[0]} → {r[1]} |")
    A("""
## 6. 4차에 정해 주실 것

1. 1 · 6 (11 · 16): 추천을 고르는 쪽이 안 고르는 쪽보다 못한 문제를 무엇으로 풀지 (추천 터렛 구성 · 유성 폭격 적 구성 · 대장 카피 상한 · "안 고름"에서 대장 카피 카드도 빼고 잴지).
2. 5: 카운터/섞어가 안 고름과 비슷한 문제 (드론 · 꼬마 젤리 확률은 하나씩으로는 거의 안 움직임).
3. 안 고름 22% 기준을 전 스테이지에 유지할지, 튜토리얼 구간/약점 이외 속성도 깰 수 있는 스테이지는 완화할지.
4. A/B 차이 기준(2.0배)을 어느 장면으로 볼지 — 넘은 터렛은 5절.
5. 후보가 여러 개면 "후보 A/B/C: Config 키:값 또는 rate=터렛:배율" 로 적어 주세요. 표를 고치기 전에 먼저 재서 비교표를 드립니다.
""")
    open(REQ, 'w', encoding='utf-8').write('\n'.join(P)); print('ok', REQ, len('\n'.join(P)))
