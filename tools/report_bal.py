# -*- coding: utf-8 -*-
"""밸런스 N차 보정 반영 + 다시 측정 → 밸런스_N차_보정_반영_결과.html (키 earthdef-balN-result-1201)
                                 + 요청 사항/밸런스_N+1차_보정_Gemini_요청서.md (불합격이고 N < 10 일 때)
사용: PYTHONUTF8=1 python tools/report_bal.py N "<시험 한 줄>" [진단.md] [공식은 합격인데 다음 차 요청서도 쓰는 까닭]
 자료 = Earth_Defence/Logs/Bal/  rework_vN_3000 · 5000 · 7000 (고르기 4종, 6판씩 = 18판) · turret_vN · feature_vN + 앞 차수(N-1)
 진단.md = 보고서와 요청서에 그대로 들어가는 글 (## 로 시작)"""
import os, sys, re, json, html, csv, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = int(sys.argv[1]); P0, P2 = N - 1, N + 1
OUT = os.path.join(ROOT, f'밸런스_{N}차_보정_반영_결과.html' if N < 11 else f'밸런스_{N}차_직접조정_결과.html')
REQ = os.path.join(ROOT, '요청 사항', f'밸런스_{P2}차_보정_Gemini_요청서.md')
BAL = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'Bal')
TESTS = sys.argv[2] if len(sys.argv) > 2 else ''
DIAG = open(sys.argv[3], encoding='utf-8').read().strip() if len(sys.argv) > 3 else ''
MORE = sys.argv[4] if len(sys.argv) > 4 else ''       # 공식 씨앗은 합격이지만 다음 차 요청서도 만들 때 그 까닭 한 줄
KEY = f'earthdef-bal{N}-result-1201'
E = html.escape
J = lambda n: json.load(open(os.path.join(BAL, n + '.json'), encoding='utf-8'))
NAME = dict(guardian='대장 카피', rail='관통포', laser='레이저 포', drone='끈끈이 드론', hive='벌집', missile='유도 미사일', bolt='벼락탑', cannon='쾅쾅 대포', focus='집중 빔', vortex='소용돌이포', wheel='불바퀴', tesla='찌릿 코일')
GIM = dict(meteor_rush='유성 폭격', regen_swarm='재생 군체', hyper_rush='초고속 쇄도', shield_wall='에너지 방벽', split_flood='분열 증식', titan_boss='거대 괴수', phase_blink='광학 점멸', heavy_armor='중장갑 요새')
PO = [('counter', '카운터'), ('mixed', '섞어'), ('random', '아무거나'), ('avoid', '안 고름')]
SEEDS = (3000, 5000, 7000)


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


new = merge(*[J(f'rework_v{N}_{q}') for q in SEEDS])
old = merge(*[J(f'rework_v{P0}_{q}') for q in SEEDS])
st = list(csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig')))
CRIT = [2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 20]
HP1 = (.2, .55) if N < 5 else (.25, .80) if N < 6 else (.25, .90)      # St.1 이긴 판 남은 체력 기준 (5차 명세 25~80% · 6차 명세 25~90%)
HPT = f'{HP1[0]:.0%}~{HP1[1]:.0%}'.replace('%~', '~')
DIRECT = N >= 11      # 11차 = 사용자 허락으로 Claude 가 값을 직접 맞춤
SPEC = '사용자 지시(12-01): 10차 뒤에도 불합격이면 Claude 가 값을 직접 조정' if DIRECT else f'<code>요청 사항/밸런스_{N}차_보정_적용명세.md</code> (Antigravity)'
LIM = .2223       # 명세 0~22% (18판에서 4판 = 22.2%)


def td(m, kind):
    good = m['r'] >= .5 if kind in ('counter', 'mixed') else m['r'] <= LIM
    cls = 'ok' if good else ('bad' if kind in ('counter', 'mixed') and m['r'] < .2 else 'warn')
    return f'<td class="{cls}">{m["win"]}/{m["n"]}<br><small>{m["t"]:.0f}초' + (f' · 체력 {m["hp"]:.0%}' if m['win'] else '') + '</small></td>'


rows = ''
for n in range(1, 21):
    s = st[n - 1]; g = s['Gimmick'].split(',')[0]; M = {p: new[(n, p)] for p, _ in PO}; j = []
    if n == 1:
        for p in ('counter', 'mixed'):
            if not .6 <= M[p]['r'] <= .9: j.append(('카운터' if p == 'counter' else '섞어') + (' 너무 쉬움' if M[p]['r'] > .9 else ' 너무 어려움'))
            elif not HP1[0] <= M[p]['hp'] <= HP1[1]: j.append('남은 체력 벗어남')
        if M['random']['r'] > LIM: j.append('아무거나도 이김')
    elif M['mixed']['r'] < .5: j.append('섞어로 못 깸' + ('' if n in CRIT else ' (기준 밖)'))
    if M['avoid']['r'] > LIM: j.append('안 골라도 이김')
    v = '합격' if not j else ' · '.join(dict.fromkeys(j)); cls = 'ok' if not j else 'bad' if '못 깸' in v or '어려움' in v else 'warn'
    o2, m2, a2 = (old[(n, p)]['win'] for p in ('counter', 'mixed', 'avoid'))
    rows += f'<tr><td>{n}</td><td>{E(s["Name"])}<br><small>{GIM[g]}</small></td><td>{o2} · {m2} · {a2}</td>' + ''.join(td(M[p], p) for p, _ in PO) + f'<td class="{cls}">{v}</td></tr>'

fm = [n for n in CRIT if new[(n, 'mixed')]['r'] < .5]
fc = [n for n in range(1, 21) if new[(n, 'counter')]['r'] < .5]
fa = [n for n in range(2, 21) if new[(n, 'avoid')]['r'] > LIM]
s1 = {p: new[(1, p)] for p, _ in PO}

t1, t2 = J(f'turret_v{P0}'), J(f'turret_v{N}')
f1, f2 = J(f'feature_v{P0}'), J(f'feature_v{N}')
T = lambda d, t, c: next(r for r in d if r['turret'] == t and r['cfg'] == c)
K = lambda d, t, l: next(r['k50'] for r in d if r['turret'] == t and r['line'] == l)
kr = lambda d, l: max(K(d, t, l) for t in NAME) / min(K(d, t, l) for t in NAME)
mx = lambda d, l: max(NAME, key=lambda t: K(d, t, l)); mn = lambda d, l: min(NAME, key=lambda t: K(d, t, l))


def abx(d, t): a, b = T(d, t, 'A'), T(d, t, 'B'); return [max(a[k], b[k]) / max(1e-9, min(a[k], b[k])) for k in ('dummy', 'boss', 'swarm')]


q1 = lambda v: ' / '.join(f'{z:.2f}' for z in v)
trow = abrow = ''; abf = [t for t in NAME if max(abx(t2, t)[:2]) > 2]
for t in NAME:
    x, y = T(t1, t, 'base'), T(t2, t, 'base'); a, b = T(t2, t, 'A'), T(t2, t, 'B')
    trow += f'<tr><td>{NAME[t]}</td><td>{x["one"]} → {y["one"]}</td><td>{x["dummy"]} → {y["dummy"]}</td><td>{K(f1, t, "A"):.2f} / {K(f1, t, "B"):.2f}</td><td>{K(f2, t, "A"):.2f} / {K(f2, t, "B"):.2f}</td></tr>'
    abrow += f'<tr><td>{NAME[t]}</td><td>{a["dummy"]:,.0f} / {b["dummy"]:,.0f}</td><td>{a["boss"]:,.0f} / {b["boss"]:,.0f}</td><td>{q1(abx(t1, t))}</td><td class="{"bad" if t in abf else "ok"}">{q1(abx(t2, t))}</td></tr>'
kA, kB = kr(f2, 'A'), kr(f2, 'B')

CK = [(f'스테이지 1: 카운터 · 섞어 60~90% · 남은 체력 {HPT}', f"카운터 {s1['counter']['win']}/18 ({s1['counter']['hp']:.0%}) · 섞어 {s1['mixed']['win']}/18 ({s1['mixed']['hp']:.0%})", all(.6 <= s1[p]['r'] <= .9 and HP1[0] <= s1[p]['hp'] <= HP1[1] for p in ('counter', 'mixed'))),
      ('스테이지 1: 아무거나 · 안 고름 0~22%', f"아무거나 {s1['random']['win']}/18 · 안 고름 {s1['avoid']['win']}/18", s1['random']['r'] <= LIM and s1['avoid']['r'] <= LIM),
      ('스테이지 2~10 · 14 · 20: 섞어 50~100% (공식)', f"{len(CRIT) - len(fm)}/{len(CRIT)} 통과 · 못 채움: {', '.join(map(str, fm)) or '없음'}", not fm),
      ('스테이지 2~20: 안 고름 0~22%', f"{19 - len(fa)}/19 통과 · 못 채움: {', '.join(map(str, fa)) or '없음'}", not fa),
      ('오픈 12종 k50 최대/최소 3.0배 이내', f"A 줄 {kr(f1, 'A'):.2f} → {kA:.2f}배 ({NAME[mx(f2, 'A')]} / {NAME[mn(f2, 'A')]}) · B 줄 {kr(f1, 'B'):.2f} → {kB:.2f}배 ({NAME[mx(f2, 'B')]} / {NAME[mn(f2, 'B')]})", max(kA, kB) <= 3),
      ('돌파 A/B 차이 2.0배 이내 (허수아비 15 · 보스)', f"{12 - len(abf)}/12 통과 · 넘음: {', '.join(NAME[t] for t in abf) or '없음'}", not abf),
      ('자동 시험 전체 오류 0', TESTS.split(':')[0], '오류 0' in TESTS)]
passed = all(c[2] for c in CK); npass = sum(c[2] for c in CK)
crit = '<table><tr><th>기준 (씨앗 3개 합쳐 18판)</th><th>실측</th><th>판정</th></tr>' + ''.join(f'<tr><td>{a}</td><td>{E(b)}</td><td class="{"ok" if c else "bad"}">{"합격" if c else "불합격"}</td></tr>' for a, b, c in CK) + '</table>'
print('합격' if passed else '불합격', npass, '/', len(CK)); [print(' ', 'O' if c[2] else 'X', c[0], '|', c[1]) for c in CK]
for n in range(1, 21): print(n, st[n - 1]['Gimmick'], *[f"{p}:{old[(n, p)]['win']}>{new[(n, p)]['win']}({new[(n, p)]['hp']:.0%},{new[(n, p)]['t']:.0f}s)" for p, _ in PO])
if not TESTS: sys.exit()

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', f'<title>밸런스 {N}차 보정 반영 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', '  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6}\n  table td small{color:var(--soft)} .tablewrap{overflow-x:auto}\n</style>')
script = re.sub(r"var KEY='[^']*'", f"var KEY='{KEY}'", tpl[tpl.index('<script>'):])
up = [n for n in CRIT if old[(n, 'mixed')]['r'] < .5 and new[(n, 'mixed')]['r'] >= .5]
au = [n for n in range(2, 21) if old[(n, 'avoid')]['r'] > LIM and new[(n, 'avoid')]['r'] <= LIM]
dn = [n for n in CRIT if old[(n, 'mixed')]['r'] >= .5 and new[(n, 'mixed')]['r'] < .5]
js = lambda v: ', '.join(map(str, v)) or '없음'
inl = lambda x: re.sub(r'`([^`]+)`', r'<code>\1</code>', re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', E(x)))


def md(t):      # 진단 글(md) → 간단한 HTML
    out, tab, ul = [], [], []

    def flush():
        if tab:
            k = [x for x in tab if not re.match(r'^\|[-|: ]+$', x)]
            out.append('<div class="tablewrap"><table>' + ''.join('<tr>' + ''.join(('<th>%s</th>' if i == 0 else '<td>%s</td>') % inl(c.strip()) for c in x.strip().strip('|').split('|')) + '</tr>' for i, x in enumerate(k)) + '</table></div>')
        if ul: out.append('<ul>' + ''.join(f'<li>{inl(x[2:])}</li>' for x in ul) + '</ul>')
        tab.clear(); ul.clear()
    for x in t.split('\n'):
        if x.startswith('|'):
            if ul: flush()
            tab.append(x); continue
        if x.startswith('- '):
            if tab: flush()
            ul.append(x); continue
        flush()
        if x.startswith('### '): out.append(f'<h3>{inl(x[4:])}</h3>')
        elif x.startswith('## '): out.append(f'<h2>{inl(x[3:])}</h2>')
        elif x.strip(): out.append(f'<p>{inl(x)}</p>')
    flush(); return ''.join(out)


body = f"""<h1>밸런스 {N}차 {'직접 조정 — 값 맞춤 · 측정' if DIRECT else '보정 — 게임 반영 · 다시 측정'}</h1>
<p class="note">2026-12-01 · {SPEC} · 앞 문서 = <code>밸런스_{P0}차_보정_반영_결과.html</code></p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip {'green' if passed else 'red'}"><b>결론: {'값을 직접 맞췄고' if DIRECT else '명세는 모두 넣었고'} 기준 {npass}/{len(CK)} 통과 → {'합격' if passed else '아직 불합격'}</b><ul>
<li><b>새로 통과</b>: 섞어 {js(up)} · 안 고름 {js(au)}{' · <b>다시 나빠짐</b>: 섞어 ' + js(dn) if dn else ''}</li>
<li><b>남은 곳</b>: 섞어로 절반을 못 이김 {js(fm)} · 안 골라도 22% 넘게 이김 {js(fa)}</li>
<li>스테이지 1: 카운터 {s1['counter']['win']}/18(체력 {s1['counter']['hp']:.0%}) · 섞어 {s1['mixed']['win']}/18({s1['mixed']['hp']:.0%}) · 아무거나 {s1['random']['win']}/18 · 안 고름 {s1['avoid']['win']}/18</li>
{f'<li><b>다만</b>: {E(MORE)}</li>' if MORE else ''}<li>{'바꾼 값은 아래 표에 모두 적었습니다 (판정 기준은 안 낮춤).' if DIRECT else '값은 명세 그대로이고 제가 바꾸지 않았습니다.'}{'' if passed and not MORE else ' <b>이 상태로 AAB 를 굽지 마세요.</b>'}</li></ul></div>
<h2>합격 기준 판정</h2>{crit}
<h2>의견</h2><ul class="todo"><li data-id="b{N}-note"><label><input type="checkbox"><span><span class="tag">의견</span>따로 하실 말씀이 있으면 여기에 (없으면 비워 두세요 — 다음 차수 명세를 기다려 이어 갑니다)</span></label></li></ul>
<h2>스테이지 1~20 (18판씩)</h2>
<p class="note">{P0}차 칸 = 카운터 · 섞어 · 안 고름 승수(18판 중). 색: 카운터/섞어 50% 이상, 아무거나/안 고름 22% 이하면 초록 (18판 중 4판 = 22.2% 는 통과로 봄). 섞어 = 추천 먼저 + 다른 터렛도 3기까지 (공식 판정).</p>
<div class="tablewrap"><table><tr><th>스테이지</th><th>던전</th><th>{P0}차</th>{''.join(f'<th>{k}</th>' for _, k in PO)}<th>판정</th></tr>{rows}</table></div>
<p>카운터로 절반을 못 이기는 곳: {js(fc)}.</p>
{md(DIAG)}
<h2>터렛 단독 실측</h2>
<p class="note">k50 은 같은 차수 안의 비율만 보세요. 한 번 잰 값이라 ±17% 안팎은 흔들릴 수 있습니다.</p>
<div class="tablewrap"><table><tr><th>터렛</th><th>하나 %/초 {P0}차 → {N}차</th><th>허수아비 15 {P0}차 → {N}차</th><th>k50 A / B {P0}차</th><th>k50 A / B {N}차</th></tr>{trow}</table></div>
<h3>돌파 A / B 초당 피해</h3><p class="note">차이 배수 = 허수아비 15 / 보스 / 무리. 기준은 앞의 둘(2.0배 이내).</p>
<div class="tablewrap"><table><tr><th>터렛</th><th>허수아비 15 A / B</th><th>보스 A / B</th><th>{P0}차 차이</th><th>{N}차 차이</th></tr>{abrow}</table></div>
<h2>시험</h2><p>{E(TESTS)}</p>
"""
open(OUT, 'w', encoding='utf-8').write(head + body + script); print('ok', OUT)

if (not passed or MORE) and N < 10:
    P = []; A = P.append
    A(f"""# 밸런스 {P2}차 보정 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-12-01 · {N}차 명세를 전부 넣고 다시 잰 결과 ({npass}/{len(CK)} 통과) · 사람이 보는 보고서 `밸런스_{N}차_보정_반영_결과.html`
- **원자료**: `Earth_Defence/Logs/Bal/rework_v{N}_*.json` · `turret_v{N}.json` · `feature_v{N}.json`
- **요청**: {P2}차 명세 → **`요청 사항/밸런스_{P2}차_보정_적용명세.md`**, 마지막 줄 `<!-- 작성 완료 -->` (들어오면 자동으로 반영 · 측정)
- Claude 는 값을 바꾸지 않았습니다. 10차까지 재고도 불합격이면 그때까지 자료로 Claude 가 값을 직접 맞춥니다(사용자 지시).

{('- **왜 또 요청하나**: ' + MORE) if MORE else ''}

## 1. {N}차 기준 판정

| 기준 | 실측 | 판정 |
|---|---|---|""")
    for a, b, c in CK: A(f"| {a} | {b} | {'합격' if c else '불합격'} |")
    A(f"""
## 2. 스테이지 1~20 (18판 · 이긴 판 (남은 체력, 못 이기면 평균 버틴 시간) / {P0}차 = 카운터 · 섞어 · 안 고름)

| St | 기믹 | 약점/저항 | 추천 | {P0}차 | 카운터 | 섞어 | 아무거나 | 안 고름 | 첫 레벨업 |
|---|---|---|---|---|---|---|---|---|---|""")
    c = lambda m: f"{m['win']}/{m['n']}" + (f" ({m['hp']:.0%})" if m['win'] else f" ({m['t']:.0f}초)")
    for n in range(1, 21):
        s = st[n - 1]; A(f"| {n} | {s['Gimmick']} | {s['Weak']}/{s['Resist']} | {s['Counter']} | {' · '.join(str(old[(n, p)]['win']) for p in ('counter', 'mixed', 'avoid'))} | " + ' | '.join(c(new[(n, p)]) for p, _ in PO) + f" | {new[(n, 'counter')]['first']:.1f}초 |")
    A("""
## 3. 걸린 스테이지 — 무엇을 놓고 어떻게 끝나는가

| St | 고르기 | 승 | 보스까지 | 대장 카피 비중 | 놓은 터렛 (판 수) | 진 시각(초) | 보스 남은 체력(보스전에서 진 판, 씨앗마다) |
|---|---|---|---|---|---|---|---|""")
    for n in sorted(set(fm + fa + [1])):
        for p, k in PO:
            if p == 'random' and n != 1: continue
            m = new[(n, p)]; A(f"| {n} | {k} | {m['win']}/{m['n']} | {m['reach']}/{m['n']} | {m['g']:.0%} | {' '.join(f'{a} {b}' for a, b in m['dk'].most_common(6) if a != 'guardian')} | {' '.join(map(str, sorted(m['loss'])))} | {' '.join(f'{b:.0%}' for b in m['bl'])} |")
    if DIAG: A('\n' + DIAG)
    A(f"""
## 터렛

| 터렛 | 하나 %/초 {P0}→{N}차 | 허수아비15 {P0}→{N}차 | k50 A/B {P0}차 | k50 A/B {N}차 | A/B 피해 {N}차 (허수아비15) | A/B 피해 {N}차 (보스) | A·B 차이 (허수아비15 / 보스 / 무리) {P0}차 → {N}차 |
|---|---|---|---|---|---|---|---|""")
    for t in NAME:
        x, y = T(t1, t, 'base'), T(t2, t, 'base'); a, b = T(t2, t, 'A'), T(t2, t, 'B')
        A(f"| {t} | {x['one']} → {y['one']} | {x['dummy']} → {y['dummy']} | {K(f1, t, 'A'):.2f}/{K(f1, t, 'B'):.2f} | {K(f2, t, 'A'):.2f}/{K(f2, t, 'B'):.2f} | {a['dummy']:,.0f} / {b['dummy']:,.0f} | {a['boss']:,.0f} / {b['boss']:,.0f} | {q1(abx(t1, t))} → {q1(abx(t2, t))} |")
    A(f"""
## {P2}차에 정해 주실 것

1. 위 1절에서 불합격인 항목을 푸는 값 (표 · Config · 카드 · 적). 이미 통과한 곳이 다시 나빠지지 않는지도 봐 주세요.
2. 후보가 여러 개면 "후보 A/B/C: Config 키:값 또는 rate=터렛:배율" 로 적어 주세요. 표를 고치기 전에 먼저 재서 비교표를 드립니다.
3. 기준 자체를 바꾸려면 이유를 적어 주세요 (Claude 는 기준을 바꾸지 않습니다).
""")
    open(REQ, 'w', encoding='utf-8').write('\n'.join(P)); print('ok', REQ, len('\n'.join(P)))
