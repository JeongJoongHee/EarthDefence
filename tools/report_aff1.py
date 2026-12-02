# -*- coding: utf-8 -*-
"""12-03 상성 개편 · 초반 선택지 완화 1차 (Gemini 명세) 기준선 측정 → 밸런스_상성개편_1차_결과.html (키 earthdef-aff1-r-1203)
                                                   + 요청 사항/밸런스_상성개편_경험치완화_2차_Gemini_요청서.md (명세 4절 5)
사용: PYTHONUTF8=1 python tools/report_aff1.py "<시험 한 줄>"
 자료 = Logs/Bal: 개편 전 rework_rv11(공식 18판) · rework_xb2_god/_surv/_endless · feature_xb2 · turret_xb2
                  개편 뒤 rework_aff1 · _god · _surv · _endless · feature_aff1 · turret_aff1 · 해석 글 aff1_note.html (첫 줄 <!--ask …--> = 결정 칸 설명)
 판정 기준 = 명세 3절 7개 (1차는 기준선 — 불합격은 2차 명세에서 Gemini 가 맞춤)"""
import os, sys, re, json, csv, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BAL = os.path.join(ROOT, 'Earth_Defence/Logs/Bal/')
J = lambda n: json.load(open(BAL + n + '.json', encoding='utf-8'))
R = lambda n: {(r['stage'], r['policy']): r for r in J('rework_' + n)}
TESTS = sys.argv[1] if len(sys.argv) > 1 else ''
old, new = R('rv11'), R('aff1')
og, osv, oen = R('xb2_god'), R('xb2_surv'), R('xb2_endless')
ng, sv, en = R('aff1_god'), R('aff1_surv'), R('aff1_endless')
PO = [('counter', '카운터'), ('mixed', '섞어'), ('random', '아무거나'), ('avoid', '안 고름')]; CR = [2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 20]
LVI = {2: 0, 5: 1, 10: 2, 15: 3, 17: 4, 18: 5, 19: 6, 20: 7, 23: 8}      # lvT 자리
st = {int(r['Stage']): r for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig'))}
NAME = {r['Id']: r['Name'] for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Turret.csv'), encoding='utf-8-sig'))}
mmss = lambda s: f'{int(s) // 60}:{int(s) % 60:02d}' if s else '-'
LT = lambda r, lv: r['lvT'][LVI[lv]]
avg = lambda xs: sum(xs) / len(xs) if xs else 0
w = lambda n, p, d: f'{d[(n, p)]["win"]}/{d[(n, p)]["n"]}'
pc = lambda n, p, d: d[(n, p)]['win'] / d[(n, p)]['n']

# ---- 터렛 k50 · 돌파 A/B
F = {k: {(r['turret'], r['line']): r['k50'] for r in J('feature_' + k)} for k in ('xb2', 'aff1')}
T = sorted({r['turret'] for r in J('feature_v12')})       # 오픈 12종 (feature 는 18종을 잼)
KR = {k: {l: max(f[t, l] for t in T) / min(f[t, l] for t in T) for l in 'AB'} for k, f in F.items()}
def abr(name):
    tv = J('turret_' + name); o = {}
    for t in T:
        a, b = (next(r for r in tv if r['turret'] == t and r['cfg'] == x) for x in 'AB'); o[t] = max(max(a[k], b[k]) / min(a[k], b[k]) for k in ('dummy', 'boss'))
    return o
AB0, AB = abr('xb2'), abr('aff1'); ab = sum(v <= 2 for v in AB.values())

# ---- 1. 초반 선택지 (스테이지 1~10 섞어)
E10 = {lv: [LT(new[(n, 'mixed')], lv) for n in range(1, 11)] for lv in (2, 5, 10)}
E10o = {lv: [LT(old[(n, 'mixed')], lv) for n in range(1, 11)] for lv in (2, 5, 10)}
RNG = {2: (8, 13), 5: (24, 32), 10: (55, 68)}
c1 = all(RNG[lv][0] <= avg(E10[lv]) <= RNG[lv][1] for lv in RNG)
out1 = {lv: [n + 1 for n, v in enumerate(E10[lv]) if not RNG[lv][0] <= v <= RNG[lv][1]] for lv in RNG}
# ---- 2. 20레벨
L20 = [LT(new[(n, 'mixed')], 20) for n in range(1, 21)]; L20o = [LT(old[(n, 'mixed')], 20) for n in range(1, 21)]
g20 = sum(r['n20'] for r in ng.values()); gn = sum(r['n'] for r in ng.values())
c2 = 190 <= avg(L20) <= 220 and g20 == gn
# ---- 3. 스테이지 1
S1 = {p: new[(1, p)] for p, _ in PO}
gap1 = pc(1, 'mixed', new) - pc(1, 'avoid', new)
c3 = all(.6 <= S1[p]['win'] / 18 <= .9 and .25 <= S1[p]['hp'] <= .9 for p in ('counter', 'mixed')) and S1['random']['win'] <= 4 and S1['avoid']['win'] <= 6 and gap1 >= .3
# ---- 4 · 5
fm = [n for n in CR if new[(n, 'mixed')]['win'] < 9]
fa = [n for n in range(2, 21) if new[(n, 'avoid')]['win'] > 6]; fa4 = [n for n in range(2, 21) if new[(n, 'avoid')]['win'] > 4]
fg = [n for n in range(2, 21) if pc(n, 'mixed', new) - pc(n, 'avoid', new) < .25]
CK = [('초반 선택지: 스테이지 1~10 섞어 평균 Lv 2 8~13초 · Lv 5 24~32초 · Lv 10 55~68초',
       ' · '.join(f'Lv {lv} {avg(E10o[lv]):.1f} → {avg(E10[lv]):.1f}초' + (f' (범위 밖: {", ".join(map(str, out1[lv]))})' if out1[lv] else '') for lv in RNG), c1),
      ('20레벨: 스테이지 1~20 섞어 평균 190~220초 · 1~100 표본 전원',
       f'{avg(L20o):.0f} → {avg(L20):.0f}초 ({min(L20):.0f}~{max(L20):.0f}) · 표본 {len(ng)}곳 {g20}/{gn}판 달성', c2),
      ('스테이지 1: 카운터 · 섞어 11~16판 · 남은 체력 25~90% · 아무거나 4판 이하 · 안 고름 6판 이하 · 섞어 - 안 고름 30%p 이상',
       f'카운터 {w(1, "counter", old)} → {w(1, "counter", new)} (체력 {S1["counter"]["hp"]:.0%}) · 섞어 {w(1, "mixed", old)} → {w(1, "mixed", new)} (체력 {S1["mixed"]["hp"]:.0%}) · 아무거나 {w(1, "random", old)} → {w(1, "random", new)} · 안 고름 {w(1, "avoid", old)} → {w(1, "avoid", new)} · 격차 {gap1 * 100:.0f}%p', c3),
      ('스테이지 2~10 · 14 · 20 섞어 9판 이상', f'{11 - len(fm)}/11' + (' (못 채움: ' + ' · '.join(f'{n} = {w(n, "mixed", new)}' for n in fm) + ')' if fm else ''), not fm),
      ('스테이지 2~20 안 고름 6판 이하 · 섞어보다 25%p 이상 낮음 (이상 4판 이하)',
       f'6판 이하 {19 - len(fa)}/19' + (' (넘음: ' + ' · '.join(f'{n} = {w(n, "avoid", new)}' for n in fa) + ')' if fa else '') + f' · 4판 이하 {19 - len(fa4)}/19 · 격차 25%p 이상 {19 - len(fg)}/19' + (' (모자람: ' + ' · '.join(f'{n} = {(pc(n, "mixed", new) - pc(n, "avoid", new)) * 100:.0f}%p' for n in fg) + ')' if fg else ''), not fa and not fg),
      ('터렛 k50 3.0배 이내 · 돌파 A/B 2.0배 이내',
       f'k50 A {KR["xb2"]["A"]:.2f} → {KR["aff1"]["A"]:.2f} · B {KR["xb2"]["B"]:.2f} → {KR["aff1"]["B"]:.2f}배 · A/B {ab}/12' + (' (넘음: ' + ' · '.join(f'{NAME[t]} {v:.2f}' for t, v in AB.items() if v > 2) + ')' if ab < 12 else ''), max(KR['aff1'].values()) <= 3 and ab == 12),
      ('자동 시험 19종 오류 0 · 로비 약점 배지 x1.5 하나 · 저항 배지 없음', TESTS.split(':')[0], '오류 0' in TESTS)]
ok = sum(c for *_, c in CK)
for a, b, c in CK: print('O' if c else 'X', a, '|', b)

crit = '<table><tr><th>명세 3절 기준 (공식 씨앗 18판)</th><th>개편 전 → 개편 1차</th><th>판정</th></tr>' + ''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td><td class="{"ok" if c else "bad"}">{"합격" if c else "불합격"}</td></tr>' for a, b, c in CK) + '</table>'
rows = ''
for n in range(1, 21):
    c = ''
    for p, _ in PO:
        v = new[(n, p)]['win']; good = (11 <= v <= 16 if n == 1 else v >= 9) if p in ('counter', 'mixed') else (v <= 4 if p == 'random' or n == 1 and p == 'random' else v <= 6)
        if p == 'random' and n > 1: good = True       # 2~20 아무거나는 기준 없음
        c += f'<td class="{"ok" if good else "warn"}">{old[(n, p)]["win"]} → <b>{v}</b></td>'
    m = new[(n, 'mixed')]
    rows += f'<tr><td>{n}</td><td>{E(st[n]["Name"])}</td><td>{E(st[n]["Weak"])}</td>{c}<td>{LT(old[(n, "mixed")], 2):.1f} → <b>{LT(m, 2):.1f}</b></td><td>{LT(m, 5):.0f} · {LT(m, 10):.0f} · {LT(m, 15):.0f}</td><td>{mmss(LT(old[(n, "mixed")], 20))} → <b>{mmss(LT(m, 20))}</b></td></tr>'
ag = [LT(r, 20) for r in ng.values()]; ago = [LT(r, 20) for r in og.values()]
modes = f"""<table><tr><th>모드</th><th>개편 전</th><th>개편 1차</th></tr>
<tr><td>스테이지 1~20 섞어 평균 20레벨</td><td>{mmss(avg(L20o))}</td><td><b>{mmss(avg(L20))}</b> ({min(L20):.0f}~{max(L20):.0f}초)</td></tr>
<tr><td>스테이지 1~100 표본 {len(ng)}곳 (기지 안 죽음)</td><td>{mmss(avg(ago))}</td><td><b>{mmss(avg(ag))}</b> ({min(ag):.0f}~{max(ag):.0f}초 · {g20}/{gn}판 달성)</td></tr>
<tr><td>엘리트 군단 (180초) 20레벨 · Lv 2</td><td>{mmss(avg([LT(r, 20) for r in osv.values()]))} · {avg([LT(r, 2) for r in osv.values()]):.1f}초</td><td><b>{mmss(avg([LT(r, 20) for r in sv.values()]))}</b> · {avg([LT(r, 2) for r in sv.values()]):.1f}초</td></tr>
<tr><td>무한 모드 (8분) 20레벨 · 8분 레벨</td><td>{mmss(avg([LT(r, 20) for r in oen.values()]))} · Lv {avg([r['lv'] for r in oen.values()]):.0f}</td><td><b>{mmss(avg([LT(r, 20) for r in en.values()]))}</b> · Lv {avg([r['lv'] for r in en.values()]):.0f}</td></tr></table>"""
kt = '<table><tr><th>터렛</th><th>개편 전 k50 A / B</th><th>개편 1차 k50 A / B</th><th>돌파 A/B 차이 (전 → 1차)</th></tr>' + ''.join(f'<tr><td>{NAME[t]}</td><td>{F["xb2"][t, "A"]:.2f} / {F["xb2"][t, "B"]:.2f}</td><td><b>{F["aff1"][t, "A"]:.2f} / {F["aff1"][t, "B"]:.2f}</b></td><td>{AB0[t]:.2f} → {AB[t]:.2f}배</td></tr>' for t in sorted(T, key=lambda t: -F['aff1'][t, 'A'])) + '</table>'

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>밸런스 상성 개편 · 초반 선택지 완화 1차 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', '  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6}\n  .tablewrap{overflow-x:auto}\n</style>')
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-aff1-r-1203'", tpl[tpl.index('<script>'):])
li = lambda i, tag, t, y: f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{y}</span></span></label></li>'
NOTE = open(BAL + 'aff1_note.html', encoding='utf-8').read() if os.path.exists(BAL + 'aff1_note.html') else ''
ask = re.search(r'<!--ask (.*?)-->', NOTE, re.S); NOTE = re.sub(r'<!--ask .*?-->', '', NOTE, flags=re.S)
REQ = '요청 사항/밸런스_상성개편_경험치완화_2차_Gemini_요청서.md'
IMGS = ''.join(f'<img src="캡쳐본 모음/상성개편_1차/lobby_{k}.jpg" alt="로비 {k}" style="width:31%;margin-right:1%;border:1px solid #ccc">' for k in ('s1', 's8', 's84'))
body = f"""<h1>밸런스 상성 개편 · 초반 선택지 완화 1차 — 게임 반영 · 기준선 측정 결과</h1>
<p class="note">2026-12-03 · 요청: "Gemini 밸런스 명세가 오면 체크해서 적용 · 검증" · <code>요청 사항/밸런스_상성개편_경험치완화_1차_적용명세.md</code> 값 그대로 · Gemini 전달 = <code>{REQ}</code></p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip {'green' if ok == len(CK) else 'red'}"><b>명세 3절 기준 {ok}/{len(CK)}</b> — 1차는 <b>기준선 측정</b>입니다 (명세대로 스테이지 체력 · 터렛 · 카드는 그대로). 불합격 칸은 Gemini 가 2차 명세에서 맞춥니다.{NOTE}</div>
<h2>확인해 주세요</h2><ul class="todo">
{li('af-next', '결정', '다음을 어떻게 할까요?', ask.group(1)) if ask else ''}
{li('af-feel', '확인', '직접 한 판: 첫 카드 창이 약 8~10초에 뜨고, 처음 1분 동안 카드 창이 연달아 뜨지 않는지', f'스테이지 1~10 평균 첫 카드 {avg(E10o[2]):.1f}초 → {avg(E10[2]):.1f}초 · 5레벨 {avg(E10o[5]):.0f} → {avg(E10[5]):.0f}초 · 10레벨 {avg(E10o[10]):.0f} → {avg(E10[10]):.0f}초. 더 늦추거나 당기려면 Config Exp_Base (지금 16).')}
{li('af-ui', '확인', '로비 스테이지 칸: 약점 배지 "약점 OO x1.5" 하나만 가운데 · 저항 배지 없음', '아래 캡처 (스테이지 1 · 8 · 84, 자동 시험 RunRework). 저항 값은 표에서 모두 비웠고, 혹시 남아도 Resist_Mul 이 1 이면 배지가 안 나옵니다.')}
</ul>
<p>{IMGS}</p>
<h2>밸런스 판정 (명세 3절)</h2><div class="tablewrap">{crit}</div>
<h2>스테이지 1~20 (개편 전 → 개편 1차, 이긴 판 / 18)</h2>
<p class="note">초록 = 기준 안 (스테이지 1 카운터 · 섞어 11~16, 2~20 섞어 9 이상, 안 고름 6 이하) · 노랑 = 기준 밖. 첫 카드 = Lv 2 오른 시각(초) · 레벨 시각 = Lv 5 · 10 · 15 (초), 모두 섞어 기준.</p>
<div class="tablewrap"><table><tr><th>스테이지</th><th>던전</th><th>약점</th>{''.join(f'<th>{k}</th>' for _, k in PO)}<th>첫 카드</th><th>Lv 5 · 10 · 15</th><th>20레벨</th></tr>{rows}</table></div>
<h2>20레벨 시각 · 도전 모드</h2>{modes}
<h2>터렛 세기</h2><p class="note">k50 = 그 터렛을 주력으로 키운 판이 절반 이기는 적 체력 배율. 한 번 잰 값이라 ±17% 흔들릴 수 있습니다.</p><div class="tablewrap">{kt}</div>
<h2>바꾼 것 (명세 값 그대로)</h2><ul>
<li>Config 7: Exp_Base 5 → 16 · Exp_Growth 1.252 → 1.15 · Weak_Mul 2.2 → 1.5 · Resist_Mul 0.35 → 1 · Non_Weak_Mul 0.34 → 1 · Guardian_Min_Aff 0.45 → 0 · Guardian_Max_Aff 1.12 → 0</li>
<li>Stage 100줄 · Enemy 19종 Resist 칸 비움 (칸은 남김) · String stage_weak_hint "약점 {{0}} 피해 {{1}}배"</li>
<li>Lobby.cs 저항 배지는 Resist_Mul 이 1 이면 안 그림 · Gimmick.cs 기본값만 (Resist 1 · 대장 카피 하한/상한 0)</li>
<li>표 도구 <code>tools/rework1130_tables.py</code> (AFF15_CONFIG · RESIST_OFF — False 면 예전 저항) → <code>tools/rev11_tables.py</code> 순서로 돌림. xlsx 를 칸 단위로 대조해 위 칸만 바뀐 것을 확인</li>
<li>시험 3곳 (PlayTest · PlayTest12 · PlayTestRework): 약점 1.5 · 저항 · 비약점 1 · 경험치 표 19칸 (합 1422) · 스테이지 저항 비어 있음 · 로비 약점 배지 x1.5 · 저항 배지 없음</li>
<li>되돌리기: 위 Config 7개를 예전 값으로 + RESIST_OFF = False 로 표 도구를 다시 돌림</li></ul>
<h2>시험</h2><p>{E(TESTS)}</p>
"""
out = os.path.join(ROOT, '밸런스_상성개편_1차_결과.html'); fo = open(out, 'w', encoding='utf-8'); fo.write(head + body + script); fo.close()

tb = lambda h, rs: '| ' + ' | '.join(h) + ' |\n' + '|---' * len(h) + '|\n' + ''.join('| ' + ' | '.join(str(x) for x in r) + ' |\n' for r in rs)
LS = lambda d, n: ' · '.join(f'{x:.0f}' for x in d[(n, 'mixed')]['lvT'][:8])
md = f"""# 밸런스 상성 개편 · 경험치 완화 2차 보정 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-12-03 · `밸런스_상성개편_경험치완화_1차_적용명세.md` 를 전부 넣고 기준선을 잰 결과 (명세 3절 {ok}/{len(CK)}) · 보고서 `밸런스_상성개편_1차_결과.html`
- **원자료** (`Earth_Defence/Logs/Bal/`): `rework_aff1.json` (공식 18판, seed=3 probeN=18, 스테이지 1~20 x 4고르기) · `rework_aff1_god.json` (기지 안 죽음, 23곳 x 3판) · `rework_aff1_surv.json` · `rework_aff1_endless.json` (5 · 10 · 20 x 3판) · `feature_aff1.json` (k50, A · B) · `turret_aff1.json` (돌파 A/B)
- **비교 기준 (개편 전)**: `rework_rv11.json` · `rework_xb2_god/_surv/_endless.json` · `feature_xb2.json` · `turret_xb2.json`
- **요청**: 2차 정밀 보정 명세 → `요청 사항/밸런스_상성개편_경험치완화_2차_적용명세.md`, 마지막 줄 `<!-- 작성 완료 -->`. Claude 는 밸런스 값을 바꾸지 않았습니다. AAB 는 2차 마감 전까지 굽지 않습니다.
- **lvT 칸**: Lv 2 · 5 · 10 · 15 · 17 · 18 · 19 · 20 · 23 에 오른 평균 시각(초, 0 = 못 오름)

## 1. 판정 (명세 3절)
{tb(['기준', '개편 전 → 1차', '판정'], [(a, b, '합격' if c else '**불합격**') for a, b, c in CK])}
## 2. 스테이지 1~20 승수 (개편 전 → 1차, 18판) · 섞어 레벨 시각
{tb(['St', '기믹', '약점'] + [k for _, k in PO] + ['섞어 체력', '섞어 lvT (1차)'], [(n, st[n]['Gimmick'], st[n]['Weak'], *[f'{old[(n, p)]["win"]} → {new[(n, p)]["win"]}' for p, _ in PO], f'{new[(n, "mixed")]["hp"]:.0%}', LS(new, n)) for n in range(1, 21)])}
## 3. 진 판 (1차, 섞어 · 안 고름) — 어디서 졌나
{tb(['St', '섞어 보스 도달 / 판', '섞어 보스 남은 체력', '안 고름 보스 도달', '안 고름 보스 남은 체력'], [(n, f'{new[(n, "mixed")]["reach"]}/18', f'{new[(n, "mixed")]["bossLeft"]:.0%}', f'{new[(n, "avoid")]["reach"]}/18', f'{new[(n, "avoid")]["bossLeft"]:.0%}') for n in range(1, 21)])}
## 4. 20레벨 시각 · 도전 모드
- 스테이지 1~20 섞어 평균 {avg(L20o):.0f} → {avg(L20):.0f}초 ({min(L20):.0f}~{max(L20):.0f})
- 1~100 표본 {len(ng)}곳 (기지 안 죽음): {avg(ago):.0f} → {avg(ag):.0f}초 ({min(ag):.0f}~{max(ag):.0f}) · {g20}/{gn}판 달성
{tb(['곳', '1차 lvT'], [(f'{n}', LS(ng, n)) for n, _ in sorted(ng)])}
- 엘리트 군단 lvT: {' / '.join(f'{n}: ' + ' · '.join(f'{x:.0f}' for x in sv[(n, 'mixed')]['lvT']) for n, _ in sorted(sv))}
- 무한 모드 lvT: {' / '.join(f'{n}: ' + ' · '.join(f'{x:.0f}' for x in en[(n, 'mixed')]['lvT']) + f' (8분 Lv {en[(n, "mixed")]["lv"]:.0f})' for n, _ in sorted(en))}

## 5. 터렛 k50 · 돌파 A/B
{tb(['터렛', '개편 전 A / B', '1차 A / B', '돌파 A/B 차이 (전 → 1차)'], [(NAME[t], f'{F["xb2"][t, "A"]:.2f} / {F["xb2"][t, "B"]:.2f}', f'{F["aff1"][t, "A"]:.2f} / {F["aff1"][t, "B"]:.2f}', f'{AB0[t]:.2f} → {AB[t]:.2f}') for t in T])}
## 6. 해석 (Claude)
{re.sub(r'<[^>]+>', '', NOTE.replace('<li>', '- ').replace('</li>', ''))}

<!-- 작성 완료 -->
"""
fo = open(os.path.join(ROOT, *REQ.split('/')), 'w', encoding='utf-8'); fo.write(md); fo.close()
print('ok', ok, len(CK), out, REQ)
