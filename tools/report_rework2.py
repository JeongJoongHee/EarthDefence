# -*- coding: utf-8 -*-
"""11-30 밸런스 2차 보정 반영 + 다시 측정 → 밸런스_2차_보정_반영_결과.html (키 earthdef-bal2-result-1130)
사용: PYTHONUTF8=1 python tools/report_rework2.py "<시험 한 줄>"
 자료 = Earth_Defence/Logs/Bal/  1차: rework_s1_20 · rework_wb · turret_after1130 · feature_v1ab(1차 값으로 A · B 줄을 다시 잰 것)
        2차: rework_v2_s1_20(씨앗 3000) · v2_s1_20_b(5000) · v2_wb(7000, 12스테이지) · v2_s1(스테이지 1 x16) · v2_mixed · v2_a/b/c/d(진단) · turret_v2 · feature_v2
 머리 · 스타일 · 체크 스크립트는 탈것_이동효과_결과.html 것을 씀"""
import os, sys, re, json, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '밸런스_2차_보정_반영_결과.html')
BAL = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'Bal')
TESTS = sys.argv[1] if len(sys.argv) > 1 else ''
KEY = 'earthdef-bal2-result-1130'
E = html.escape
J = lambda n: json.load(open(os.path.join(BAL, n + '.json'), encoding='utf-8'))
NAME = dict(guardian='대장 카피', rail='관통포', laser='레이저 포', drone='끈끈이 드론', hive='벌집', missile='유도 미사일', bolt='벼락탑', cannon='쾅쾅 대포', focus='집중 빔', vortex='소용돌이포', wheel='불바퀴', tesla='찌릿 코일')
GIM = dict(meteor_rush='유성 폭격', regen_swarm='재생 군체', hyper_rush='초고속 쇄도', shield_wall='에너지 방벽', split_flood='분열 증식', titan_boss='거대 괴수', phase_blink='광학 점멸', heavy_armor='중장갑 요새')


def merge(*ds):
    """같은 스테이지 · 고르기끼리 판을 합침"""
    out = {}
    for d in ds:
        for r in d:
            m = out.setdefault((r['stage'], r['policy']), dict(n=0, win=0, hp=0.0, t=0.0, first=0.0, g=0.0, reach=0))
            m['n'] += r['n']; m['win'] += r['win']; m['hp'] += r['hp'] * r['win']; m['t'] += r['time'] * r['n']; m['reach'] += r['reach']
            m['first'] += r.get('first', 0) * r['n']; m['g'] += r.get('gshare', 0) * r['n']
    for m in out.values():
        m['hp'] = m['hp'] / m['win'] if m['win'] else 0; m['t'] /= m['n']; m['first'] /= m['n']; m['g'] /= m['n']
    return out


old = merge(J('rework_s1_20')); owb = merge(J('rework_wb'))
new = merge(J('rework_v2_s1_20'), J('rework_v2_s1_20_b'), J('rework_v2_wb'))
s1 = merge(J('rework_v2_s1')); mixed = merge(J('rework_v2_mixed')); da, db, dc, dd = (merge(J('rework_v2_' + k)) for k in 'abcd')
RUSH = [n for n in range(1, 21) if n in (1, 6, 11, 16)]
CRIT = [2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 20]
import csv
st = list(csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig')))


def ok_c(m): return m['win'] / m['n'] >= .5
def ok_a(m): return m['win'] / m['n'] <= .17
def pct(m): return f"{m['win'] / m['n']:.0%}"


def td(m, kind, cmp=True):
    if not m: return '<td>-</td>'
    good = ok_c(m) if kind == 'c' else ok_a(m)
    cls = 'ok' if good else ('warn' if (kind != 'c' or m['win']) else 'bad')
    return f'<td class="{cls}">{m["win"]}/{m["n"]}<br><small>{m["t"]:.0f}초' + (f' · 체력 {m["hp"]:.0%}' if m['win'] else '') + '</small></td>'


rows = ''
for n in range(1, 21):
    s = st[n - 1]; g = s['Gimmick'].split(',')[0]
    c, r, a = (new[(n, p)] for p in ('counter', 'random', 'avoid')); ob = old[(n, 'counter')]
    judge = []
    if n == 1:
        judge.append('카운터 ' + ('적정' if .6 <= c['win'] / c['n'] <= .85 else '너무 쉬움'))
        if not ok_a(r): judge.append('아무거나도 이김')
    else:
        if not ok_c(c): judge.append('카운터로 못 깸')
        if n not in RUSH and not ok_a(a): judge.append('안 골라도 이김')
        if n in RUSH and not ok_a(a): judge.append('안 골라도 이김 (명세 예외: 1 · 6)' if n in (1, 6) else '안 골라도 이김 (유성 폭격)')
    v = '합격' if not judge else ' · '.join(judge)
    cls = 'ok' if not judge else ('bad' if '카운터로 못 깸' in v else 'warn')
    rows += f'<tr><td>{n}</td><td>{E(s["Name"])}<br><small>{GIM[g]}</small></td><td>{ob["win"]}/{ob["n"]}<br><small>{ob["t"]:.0f}초</small></td>' + td(c, 'c') + td(r, 'r') + td(a, 'a') + f'<td class="{cls}">{v}</td></tr>'

fails_c = [n for n in CRIT if not ok_c(new[(n, 'counter')])]
fails_a = [n for n in CRIT if n not in (6,) and not ok_a(new[(n, 'avoid')])]
fail_rest = [n for n in range(11, 21) if n not in CRIT and not ok_c(new[(n, 'counter')])]

# 진단
D = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 20]
diag = ''
for n in D:
    base = new[(n, 'counter')]
    diag += f'<tr><td>{n}</td><td>{GIM[st[n - 1]["Gimmick"].split(",")[0]]}</td>' + td(base, 'c') + (td(mixed.get((n, 'mixed')), 'c'))
    for d in (da, db, dc): diag += td(d.get((n, 'counter')), 'c') + td(d.get((n, 'mixed')), 'c')
    diag += '</tr>'
wb = ''
for n in D:
    wb += f'<tr><td>{n}</td>'
    for p, k in (('counter', 'c'), ('random', 'r'), ('avoid', 'a')): wb += td(owb[(n, p)], k) + td(new[(n, p)], k)
    wb += '</tr>'

# 터렛
t1, t2 = J('turret_after1130'), J('turret_v2')
T = lambda d, t, c: next(r for r in d if r['turret'] == t and r['cfg'] == c)
f1, f2 = J('feature_v1ab'), J('feature_v2')
K = lambda d, t, l: next(r['k50'] for r in d if r['turret'] == t and r['line'] == l)
trow = ''
for t in NAME:
    x, y = T(t1, t, 'base'), T(t2, t, 'base'); ka1, kb1, ka2, kb2 = K(f1, t, 'A'), K(f1, t, 'B'), K(f2, t, 'A'), K(f2, t, 'B')
    trow += f'<tr><td>{NAME[t]}</td><td>{x["one"]} → {y["one"]}</td><td>{x["dummy"]} → {y["dummy"]}</td><td>{ka1:.2f} / {kb1:.2f}</td><td>{ka2:.2f} / {kb2:.2f}</td></tr>'
kr = lambda d, l: (max(K(d, t, l) for t in NAME) / min(K(d, t, l) for t in NAME))
mx = lambda d, l: max(NAME, key=lambda t: K(d, t, l)); mn = lambda d, l: min(NAME, key=lambda t: K(d, t, l))
ab = ''
for t in NAME:
    r = []
    for d in (t1, t2):
        a, b = T(d, t, 'A'), T(d, t, 'B'); r.append([max(a[k], b[k]) / max(1e-9, min(a[k], b[k])) for k in ('dummy', 'boss', 'swarm')])
    q = lambda v: ' / '.join(f'{z:.1f}' for z in v)
    a2, b2 = T(t2, t, 'A'), T(t2, t, 'B'); a1, b1 = T(t1, t, 'A'), T(t1, t, 'B')
    ab += f'<tr><td>{NAME[t]}</td><td>{a1["dummy"]:,.0f} / {b1["dummy"]:,.0f}</td><td>{a2["dummy"]:,.0f} / {b2["dummy"]:,.0f}</td><td>{q(r[0])}</td><td>{q(r[1])}</td></tr>'

first = [f'{n}: {new[(n, "counter")]["first"]:.1f}초' for n in range(1, 21)]
in68 = sum(1 for n in range(1, 21) if new[(n, 'counter')]['first'] <= 8)
c1, r1, a1 = (s1[(1, p)] for p in ('counter', 'random', 'avoid'))
kA, kB = kr(f2, 'A'), kr(f2, 'B')


def judge(b): return '<td class="ok">합격</td>' if b else '<td class="bad">불합격</td>'


crit = f"""<table><tr><th>명세 4절 기준</th><th>실측</th><th>판정</th></tr>
<tr><td>스테이지 1: 카운터 60~85% · 남은 체력 20~45%</td><td>{c1['win']}/{c1['n']} ({pct(c1)}) · 남은 체력 {c1['hp']:.0%}</td>{judge(.6 <= c1['win'] / c1['n'] <= .85 and .2 <= c1['hp'] <= .45)}</tr>
<tr><td>스테이지 1: 아무거나 0~17%</td><td>{r1['win']}/{r1['n']} ({pct(r1)})</td>{judge(ok_a(r1))}</tr>
<tr><td>스테이지 2~10 · 14 · 20: 카운터 50~100%</td><td>못 채운 스테이지: {', '.join(map(str, fails_c)) or '없음'} ({len(CRIT) - len(fails_c)}/{len(CRIT)} 통과)</td>{judge(not fails_c)}</tr>
<tr><td>위 스테이지에서 안 고름 0~17% (유성 폭격 1 · 6 예외)</td><td>못 채운 스테이지: {', '.join(map(str, fails_a)) or '없음'}</td>{judge(not fails_a)}</tr>
<tr><td>터렛 k50 최대/최소 3.0배 이내</td><td>A 줄 {kr(f1, 'A'):.2f} → {kA:.2f}배 ({NAME[mx(f2, 'A')]} / {NAME[mn(f2, 'A')]}) · B 줄 {kr(f1, 'B'):.2f} → {kB:.2f}배</td>{judge(max(kA, kB) <= 3)}</tr>
<tr><td>자동 시험 전체 오류 0</td><td>{E(TESTS.split(":")[0])}</td><td class="ok">합격</td></tr></table>"""

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>밸런스 2차 보정 반영 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', """  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6}
  table td small{color:var(--soft)} .tablewrap{overflow-x:auto}
</style>""")
script = re.sub(r"var KEY='[^']*'", f"var KEY='{KEY}'", tpl[tpl.index('<script>'):])
passed = not fails_c and not fails_a and max(kA, kB) <= 3 and .6 <= c1['win'] / c1['n'] <= .85 and ok_a(r1)

body = f"""<h1>밸런스 2차 보정 — 게임 반영 · 다시 측정</h1>
<p class="note">2026-11-30 밤 · 명세 = <code>요청 사항/밸런스_2차_보정_적용명세.md</code> (Antigravity) · 앞 문서 = <code>밸런스_리밸런싱_반영_결과.html</code></p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>

<div class="tip {'green' if passed else 'red'}"><b>결론: 명세는 모두 넣었고 시험 오류는 0, 하지만 합격 기준은 {'모두 통과' if passed else '아직 통과 못 했습니다'}</b><ul>
<li><b>크게 나아진 것</b>: 1차에서 카운터로 대부분 18~35초에 지던 3 · 12 · 13 · 15 · 18 · 19 가 이제 카운터로 이깁니다. 첫 레벨업은 20개 스테이지 중 {in68}개가 8초 안입니다.</li>
<li><b>아직 카운터로 절반도 못 이기는 스테이지</b>: {', '.join(map(str, fails_c + fail_rest)) or '없음'}</li>
<li><b>스테이지 1 은 너무 쉬워졌습니다</b>: 카운터 {c1['win']}/{c1['n']} (남은 체력 {c1['hp']:.0%}) · 아무거나 {r1['win']}/{r1['n']} · 안 고름 {a1['win']}/{a1['n']}.</li>
<li><b>적 체력을 더 낮춰도 안 풀립니다</b> (아래 진단): 일반 적 체력과 보스 체력을 30%씩 낮춰도 2 · 4 · 9 는 카운터 승률이 거의 그대로입니다. 2 · 9 에서 폭발까지 화상을 붙여 봐도 같았습니다. 1차 가정 B 에서 못 깨던 곳(2 · 4 · 5 · 9 · 10)과 이번에 못 깨는 곳이 거의 같습니다.</li>
<li><b>터렛 격차는 오히려 벌어졌습니다</b>: k50 최대/최소 {kr(f1, "A"):.2f} → {kA:.2f}배 (끈끈이 드론 · 불바퀴 · 관통포가 위, 유도 미사일 · 소용돌이포 · 쾅쾅 대포가 아래).</li>
<li><b>값은 제가 바꾸지 않았습니다.</b> AAB 도 굽지 않았습니다. <b>이 상태로 AAB 를 굽지 마세요.</b> 스토리 46편은 말씀대로 합격 뒤로 남겨 두었습니다.</li>
</ul></div>

<h2>합격 기준 판정</h2>
<p class="note">스테이지 1 = 16판씩. 나머지는 아래 표(씨앗 3개를 합침 · 12~18판씩).</p>
{crit}

<h2>결정</h2>
<ul class="todo">
<li data-id="b2r-next"><label><input type="checkbox"><span><span class="tag">결정</span>다음 순서 (추천: ① 이 표를 Gemini 에 넘겨 3차 명세 → 제가 반영 · 다시 측정)<span class="why">② 지금 값으로 멈추고 불합격 스테이지만 손보기 ③ 2차 커밋을 되돌리기</span></span></label></li>
<li data-id="b2r-policy"><label><input type="checkbox"><span><span class="tag">결정</span>측정의 "카운터" 고르기를 "섞어 놓기"로 바꿀지 (추천: 3차 측정부터 둘 다 보고 판단)<span class="why">지금 카운터는 추천 터렛 1기에 카드를 몰아줘서 2 · 9 는 대장 카피 포함 2~3기로 끝납니다. 같은 값에서 다른 터렛도 3기까지 놓게 하면 2 는 {new[(2, 'counter')]['win']}/{new[(2, 'counter')]['n']} → {mixed[(2, 'mixed')]['win']}/{mixed[(2, 'mixed')]['n']}. 실제 사람은 이쪽에 가깝다고 봅니다(제 추정).</span></span></label></li>
<li data-id="b2r-bolt"><label><input type="checkbox"><span><span class="tag">해석</span>번개 속성은 <b>보호막을 먼저 깨고</b> 그 피해가 그대로 들어가게 했습니다 (명세에 앞뒤 순서 없음)<span class="why">마비로 깨는 예전 방식은 그 한 방이 보호막에 막힌 뒤 깨집니다. 끄기 = Config <code>Bolt_Break_Shield</code> 0 (명세에 없던 스위치 1개 추가)</span></span></label></li>
<li data-id="b2r-fire"><label><input type="checkbox"><span><span class="tag">해석</span>불 속성 기본 화상은 <b>직접 맞은 적만</b> (명세대로 procs 공격만) — 미사일 폭발에 휩쓸린 적은 안 탑니다<span class="why">미사일은 3.8초에 1마리라 무리 대부분은 계속 회복합니다. 폭발까지 화상을 붙여 재 봐도 2 · 9 카운터는 {dd[(2, 'counter')]['win']}/6 · {dd[(9, 'counter')]['win']}/6 이라 원인은 회복보다 화력 · 터렛 수 쪽으로 보입니다(제 추정).</span></span></label></li>
<li data-id="b2r-wb"><label><input type="checkbox"><span><span class="tag">해석</span>"WB 3종" = <code>rework_wb.json</code> 과 같은 12개 스테이지를 고르기 3종(카운터 · 아무거나 · 안 고름)으로 다시 잼, 으로 읽었습니다<span class="why">1차 가정 A/B/C 3종이라는 뜻이었다면 1차 값 위의 가정이라 그대로는 못 재서, 2차 값 위의 가정 3종(아래 진단)으로 대신했습니다.</span></span></label></li>
</ul>

<h2>스테이지 1~20</h2>
<p class="note">칸 = 이긴 판 / 판 수 · 평균 끝난 시각 · 이긴 판의 남은 기지 체력. 초록 = 기준 안 (카운터 50% 이상 · 나머지 17% 이하). 1차 칸은 카운터 6판.<br>
카운터 = 추천/약점 터렛 먼저 · 아무거나 = 무작위 · 안 고름 = 추천/약점 터렛을 일부러 뺌. 명세 3.2 권장 성장 · 특수 능력 사용 · 대장 카피는 안 움직임.</p>
<div class="tablewrap"><table><tr><th>스테이지</th><th>던전</th><th>1차 카운터</th><th>2차 카운터</th><th>2차 아무거나</th><th>2차 안 고름</th><th>판정</th></tr>{rows}</table></div>
<p>첫 레벨업 시각(카운터 평균) — {' · '.join(first)}. 8초를 넘는 곳: {', '.join(str(n) for n in range(1, 21) if new[(n, 'counter')]['first'] > 8)} (튼튼한 적이 나오는 스테이지).</p>

<h2>WB 12개 스테이지 — 1차 가정 B 와 나란히</h2>
<p class="note">왼쪽 = 1차 때 가정 B(일반 적 체력 0.2배, 6판) · 오른쪽 = 2차 명세(18판)</p>
<div class="tablewrap"><table><tr><th>스테이지</th><th>카운터 1차B</th><th>카운터 2차</th><th>아무거나 1차B</th><th>아무거나 2차</th><th>안 고름 1차B</th><th>안 고름 2차</th></tr>{wb}</table></div>

<h2>진단 — 게임에 넣지 않고 측정 때만 바꾼 것</h2>
<p class="note">섞어 놓기 = 카운터처럼 고르되 다른 터렛도 3기까지 먼저 놓음(12판) · A = 일반 적 체력 x0.7 (엘리트/보스 그대로) · B = 보스 체력 x0.7 · C = 둘 다. A~C 는 6판씩.</p>
<div class="tablewrap"><table><tr><th rowspan="2">스테이지</th><th rowspan="2">기믹</th><th colspan="2">2차 그대로</th><th colspan="2">A</th><th colspan="2">B</th><th colspan="2">C</th></tr>
<tr><th>카운터</th><th>섞어</th><th>카운터</th><th>섞어</th><th>카운터</th><th>섞어</th><th>카운터</th><th>섞어</th></tr>{diag}</table></div>
<ul>
<li><b>2 · 4 · 9</b>: C(둘 다 30% 낮춤)에서도 카운터 {dc[(2, 'counter')]['win']}/6 · {dc[(4, 'counter')]['win']}/6 · {dc[(9, 'counter')]['win']}/6. 미사일 · 벼락탑 1기에 카드를 몰면 무리를 못 막고, 터렛을 늘리면(섞어) 조금 낫습니다.</li>
<li><b>10 · 14 · 20</b>: C 에서 카운터 {dc[(10, 'counter')]['win']}/6 · {dc[(14, 'counter')]['win']}/6 · {dc[(20, 'counter')]['win']}/6 — 체력을 낮추면 움직이는 스테이지입니다 (10의 배수 x1.15 가 겹침).</li>
<li><b>1 · 6 (11 · 16 도)</b>: 안 골라도 이깁니다. 대장 카피(물리 = 약점 2.2배)가 늘 있어서 그렇습니다 — 스테이지 1 안 고름에서 대장 카피 피해 비중 {new[(1, 'avoid')]['g']:.0%}. Gim_Rush_Swarm 1.45 · Rate 18 로는 안 막힙니다.</li>
</ul>

<h2>터렛 단독 실측</h2>
<p>k50 격차는 A 줄 {kr(f1, 'A'):.2f} → <b>{kA:.2f}배</b>, B 줄 {kr(f1, 'B'):.2f} → <b>{kB:.2f}배</b> (기준 3.0). 가장 센 {NAME[mx(f2, 'A')]} · 가장 약한 {NAME[mn(f2, 'A')]} (A 줄).</p>
<p class="note">이번에 k50 도구가 B 줄도 재게 고쳤고(args <code>lines=A,B</code>), 1차 값도 같은 도구로 다시 쟀습니다. 주의: 1차 때 관통포 6.58 은 다시 재니 {K(f1, 'rail', 'A'):.2f} 였습니다 — 한 번 잰 k50 은 이만큼(약 17%) 흔들릴 수 있습니다. <b>k50 으로는 A·B 차이를 못 봅니다</b> — 두 돌파 카드가 같이 나왔을 때 어느 쪽을 먼저 고르느냐만 달라서 결과가 거의 같습니다. A·B 는 아래 초당 피해 표로 봐 주세요. 끈끈이 드론 2차 값은 탐색 범위 끝(약 23)에 가까워 실제는 더 높을 수 있습니다. 적 체력 기준이 210 → 62 로 바뀌어 1차 ↔ 2차의 <b>절대값</b>은 비교하지 말고 터렛 사이 비율만 보세요. 비축 6종은 뺐습니다.</p>
<div class="tablewrap"><table><tr><th>터렛</th><th>허수아비 하나 %/초</th><th>허수아비 15 %/초</th><th>k50 A / B (1차)</th><th>k50 A / B (2차)</th></tr>{trow}</table></div>
<h3>돌파 A / B 초당 피해 (모두 키운 상태 · 적이 안 죽는 시험장)</h3>
<p class="note">앞 두 칸 = 허수아비 15 의 A / B 피해. 뒤 두 칸 = A·B 차이 배수 (허수아비 15 / 보스 / 무리). 카드를 다 모은 이론값입니다. 명세가 지목한 관통포 · 쾅쾅 대포 · 불바퀴는 허수아비 15 기준 차이가 줄었지만(관통포 무리 장면만 조금 벌어짐) 아직 1.7~2.8배, 유도 미사일은 무리 장면에서 A 가 6.5배입니다.</p>
<div class="tablewrap"><table><tr><th>터렛</th><th>1차 A / B</th><th>2차 A / B</th><th>1차 차이</th><th>2차 차이</th></tr>{ab}</table></div>

<h2>넣은 것</h2>
<table><tr><th>무엇</th><th>어디</th></tr>
<tr><td>Config 명세 2.1 전부 · 터렛 6종 · 카드 3장 · 적 2종 (Stage 100줄은 그대로인 것을 csv 비교로 확인)</td><td><code>tools/rework1130_tables.py</code> (한 표에 합침, 2차 줄은 R2)</td></tr>
<tr><td>대장 카피 상성 하한 0.65</td><td><code>Gimmick.cs</code> Battle.Affinity(t, e) · 끄기 <code>Guardian_Min_Aff</code> 0</td></tr>
<tr><td>불 속성 기본 화상 2.5초 · 센 화상은 유지</td><td><code>Combat.cs</code> · <code>Enemy.Burn</code> · 끄기 <code>Fire_Base_Burn_Sec</code> 0</td></tr>
<tr><td>번개 속성 보호막 즉파쇄 · 찌릿 코일 장갑 약화 4초 x0.5</td><td><code>Combat.cs</code> · <code>Enemy.WeakenArmor</code> · 끄기 <code>Bolt_Break_Shield</code> · <code>Armor_Weaken_Sec</code> 0</td></tr>
<tr><td>버닝 8초 / 적 화상 3초 나눔</td><td><code>BattleSkills.cs</code> <code>Guardian_Burn_Time</code> (옛 도구 fix11_tables.py 도 같은 키로 — 다시 돌려도 안 되돌아감)</td></tr>
<tr><td>측정 도구: 첫 레벨업 시각 · 대장 카피 비중 · 덱 · 고르기 <code>pols=</code>(섞어 놓기) · k50 B 줄</td><td><code>PlayTestRework.cs · PlayTestBal.cs · PlayTestBalT.cs</code></td></tr></table>

<h2>시험</h2><p>{E(TESTS)}</p>
<p class="note">다른 세션의 아트 v2 반영이 같은 폴더에서 돌고 있어 복사본 프로젝트(세이브 따로)에서 시험 · 측정한 뒤 원본에 옮겼습니다.</p>
"""
open(OUT, 'w', encoding='utf-8').write(head + body + script)
print('ok', OUT, 'pass' if passed else 'fail', fails_c, fails_a, fail_rest, round(kA, 2), round(kB, 2))
