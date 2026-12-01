# -*- coding: utf-8 -*-
"""12-02 경험치 20레벨 재산정 → 경험치_20레벨_반영_결과.html (키 earthdef-exp20r-1202)
                             + 요청 사항/경험치_20레벨_밸런스_Gemini_요청서.md
사용: PYTHONUTF8=1 python tools/report_exp.py "<시험 한 줄>"
 자료 = Logs/Bal/rework_exp_{old,new} (공식 씨앗 18판) · _god(기지 안 죽음 3판, 레벨 시각) · _surv · _endless · _new_seed(새 씨앗 54판) · _d_0.95/0.9/0.85(St.1 · 4 · 5 체력 진단) · feature_exp_new"""
import os, sys, re, json, csv, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BAL = os.path.join(ROOT, 'Earth_Defence/Logs/Bal/')
J = lambda n: json.load(open(BAL + n + '.json', encoding='utf-8'))
R = lambda n: {(r['stage'], r['policy']): r for r in J('rework_exp_' + n)}
TESTS = sys.argv[1]
old, new, og, ng = R('old'), R('new'), R('old_god'), R('new_god')
sv, en, oe, os_, sd = R('new_surv'), R('new_endless'), R('old_endless'), R('old_surv'), R('new_seed')
D = {k: R('d_' + k) for k in ('0.95', '0.9', '0.85')}
PO = [('counter', '카운터'), ('mixed', '섞어'), ('random', '아무거나'), ('avoid', '안 고름')]; CR = [2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 20]
st = {int(r['Stage']): r for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig'))}
mmss = lambda s: f'{int(s) // 60}:{int(s) % 60:02d}' if s else '-'
T20 = lambda r: r['lvT'][7]
S1 = {p: new[(1, p)] for p, _ in PO}
fm = [n for n in CR if new[(n, 'mixed')]['win'] < 9]; fa = [n for n in range(2, 21) if new[(n, 'avoid')]['win'] > 4]
f = J('feature_exp_new'); T = sorted({r['turret'] for r in J('feature_v12')});      # 오픈 12종
K = lambda t, l: next(r['k50'] for r in f if r['turret'] == t and r['line'] == l)
kr = {l: max(K(t, l) for t in T) / min(K(t, l) for t in T) for l in 'AB'}
fo = J('feature_v12'); Ko = lambda t, l: next(r['k50'] for r in fo if r['turret'] == t and r['line'] == l); kro = {l: max(Ko(t, l) for t in T) / min(Ko(t, l) for t in T) for l in 'AB'}
w = lambda n, p, d=new: f'{d[(n, p)]["win"]}/{d[(n, p)]["n"]}'
CK = [('스테이지 1 카운터 · 섞어 60~90% · 남은 체력 25~90%', f'카운터 {w(1, "counter", old)} → {w(1, "counter")} (체력 {S1["counter"]["hp"]:.0%}) · 섞어 {w(1, "mixed", old)} → {w(1, "mixed")} (체력 {S1["mixed"]["hp"]:.0%})', all(.6 <= S1[p]['win'] / 18 <= .9 and .25 <= S1[p]['hp'] <= .9 for p in ('counter', 'mixed'))),
      ('스테이지 1 아무거나 · 안 고름 22% 이하', f'{w(1, "random")} · {w(1, "avoid")}', S1['random']['win'] <= 4 and S1['avoid']['win'] <= 4),
      ('스테이지 2~10 · 14 · 20 섞어 50% 이상', f'{len(CR) - len(fm)}/{len(CR)}' + (' (못 채움: ' + ' · '.join(f'{n} = {w(n, "mixed", old)} → {w(n, "mixed")}' for n in fm) + ')' if fm else ''), not fm),
      ('스테이지 2~20 안 고름 22% 이하', f'{19 - len(fa)}/19', not fa),
      ('터렛 k50 격차 3.0배 이내', f'A {kro["A"]:.2f} → {kr["A"]:.2f} · B {kro["B"]:.2f} → {kr["B"]:.2f}배', max(kr.values()) <= 3),
      ('자동 시험 오류 0', TESTS.split(':')[0], '오류 0' in TESTS)]
for a, b, c in CK: print('O' if c else 'X', a, b)
ok = sum(c for *_, c in CK)
crit = '<table><tr><th>기준 (공식 씨앗 18판)</th><th>예전 → 지금</th><th>판정</th></tr>' + ''.join(f'<tr><td>{a}</td><td>{E(b)}</td><td class="{"ok" if c else "bad"}">{"합격" if c else "불합격"}</td></tr>' for a, b, c in CK) + '</table>'
rows = ''
for n in range(1, 21):
    c = ''
    for p, _ in PO:
        a, b = old[(n, p)], new[(n, p)]; good = b['win'] >= 9 if p in ('counter', 'mixed') else b['win'] <= 4
        c += f'<td class="{"ok" if good else "warn"}">{a["win"]} → {b["win"]}</td>'
    rows += f'<tr><td>{n}</td><td>{E(st[n]["Name"])}</td><td>{mmss(T20(old[(n, "mixed")]))} → <b>{mmss(T20(new[(n, "mixed")]))}</b></td>{c}</tr>'
lo = sorted(T20(r) for (n, p), r in new.items() if p == 'mixed'); ag = [T20(r) for r in ng.values()]
gods = ''.join(f'<tr><td>{n}</td><td>{E(st[n]["Name"])}</td><td>{mmss(T20(og[(n, "mixed")]))}</td><td><b>{mmss(T20(r))}</b> ({T20(r):.0f}초)</td><td>{r["n20"]}/{r["n"]}</td></tr>' for (n, _), r in sorted(ng.items()))
LV = [2, 5, 10, 15, 17, 18, 19, 20]; SPEC = [9, 17, 41, 99, 132, 157, 184, 214]
lvrow = lambda nm, r: f'<tr><td>{nm}</td>' + ''.join(f'<td>{mmss(r["lvT"][i])}</td>' for i in range(8)) + '</tr>'
lvtab = '<table><tr><th>스테이지 1 (섞어)</th>' + ''.join(f'<th>Lv {v}</th>' for v in LV) + '</tr>' + lvrow('예전', og[(1, 'mixed')]) + lvrow('지금 실측', ng[(1, 'mixed')]) + '<tr><td>명세 계산</td>' + ''.join(f'<td>{mmss(v)}</td>' for v in SPEC) + '</tr></table>'
av = lambda d: sum(T20(r) for r in d.values()) / len(d)
modes = f"""<table><tr><th>모드</th><th>예전 20레벨</th><th>지금 20레벨</th><th>명세 계산</th></tr>
<tr><td>스테이지 1~20 (섞어 평균)</td><td>{mmss(sum(T20(old[(n, 'mixed')]) for n in range(1, 21)) / 20)}</td><td><b>{mmss(sum(lo) / 20)}</b> ({lo[0]:.0f}~{lo[-1]:.0f}초)</td><td>3:34 (206~229초)</td></tr>
<tr><td>스테이지 1~100 표본 {len(ng)}곳</td><td>{mmss(av(og))}</td><td><b>{mmss(av(ng))}</b> ({min(ag):.0f}~{max(ag):.0f}초 · {sum(r['n20'] for r in ng.values())}/{sum(r['n'] for r in ng.values())}판 달성)</td><td>3:27 (194~229초)</td></tr>
<tr><td>엘리트 군단 (180초)</td><td>{mmss(av(os_))}</td><td><b>{mmss(av(sv))}</b></td><td>2:35</td></tr>
<tr><td>무한 모드 (8분)</td><td>{mmss(av(oe))} · 8분 Lv {oe[(5, 'mixed')]['lv']:.0f}</td><td><b>{mmss(av(en))}</b> · 8분 Lv {en[(5, 'mixed')]['lv']:.0f}</td><td>5분 · 8분 Lv 23</td></tr></table>"""
dg = '<table><tr><th>스테이지</th><th>고르기</th><th>예전 (18판)</th><th>지금 (18판)</th><th>지금 · 새 씨앗</th>' + ''.join(f'<th>체력 x{k}</th>' for k in D) + '</tr>'
dm = ''
for n in (1, 4, 5):
    for p, nm in PO:
        cs = [w(n, p, old), w(n, p), f'{w(n, p, sd)} ({sd[(n, p)]["win"] / sd[(n, p)]["n"]:.0%})'] + [w(n, p, d) for d in D.values()]
        dg += f'<tr><td>{n}</td><td>{nm}</td>' + ''.join(f'<td>{c}</td>' for c in cs) + '</tr>'; dm += f'| {n} | {nm} | ' + ' | '.join(cs) + ' |\n'
dg += '</table>'
tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>경험치 20레벨 재산정 반영 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', '  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6}\n  .tablewrap{overflow-x:auto}\n</style>')
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-exp20r-1202'", tpl[tpl.index('<script>'):])
li = lambda i, tag, t, y: f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{y}</span></span></label></li>'
NOTE = open(os.path.join(ROOT, 'Earth_Defence/Logs/Bal/exp_note.html'), encoding='utf-8').read()     # 진단 해석 (사람이 씀)
body = f"""<h1>경험치 20레벨 재산정 — 게임 반영 결과</h1>
<p class="note">2026-12-02 · 요청: "요청 사항 / 경험치_20레벨_재산정_적용명세.md 적용해줘" · 명세 권장안(표 + Battle.cs) 그대로</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip {'green' if ok == len(CK) else 'red'}"><b>경험치는 명세대로 들어갔고 목표(보스전 무렵 20레벨)도 실측으로 확인했습니다. 다만 밸런스 기준은 {ok}/{len(CK)}</b>{NOTE}</div>
<h2>확인해 주세요</h2><ul class="todo">
{li('ex-next', '결정', '밸런스가 어긋난 스테이지를 어떻게 할까요?', '① Gemini 가 보정 명세 (추천 — <code>요청 사항/경험치_20레벨_밸런스_Gemini_요청서.md</code> 를 전달하면 됨) ② 제가 바로 값을 맞춤 (해당 스테이지 체력만, 11차 때처럼) ③ 예전 경험치로 되돌림. 의견 칸에 번호를 적어 주세요.')}
{li('ex-feel', '확인', '직접 한 판: 2분 이후에도 레벨업이 이어지고 보스 무렵 20레벨이 되는 느낌', '더 빨리/늦게 = Config <code>Exp_Growth</code> (지금 1.252) · 후반 스테이지만 = <code>Exp_Per_Stage</code> · 거대 괴수만 = <code>Gim_Titan_Exp_Need</code> · 무한 모드 = <code>Endless_Exp_Mul</code>')}
</ul>
<h2>20레벨에 오르는 시각</h2>{modes}
<p class="note">보스는 3:30(210초)에 나옵니다. 실측이 명세 계산보다 평균 10초쯤 빨라 대부분 보스 직전에 20레벨이 됩니다. 1~100 표본은 기지가 안 죽게 두고 레벨 시각만 쟀습니다(3판씩).</p>
{lvtab}
<h2>밸런스 판정</h2>{crit}
<p class="note">예전 = 같은 도구에 옛 경험치 값을 넣어 다시 잰 것 — 12-01 기록과 승수가 같게 재현됐습니다. 돌파 A/B 차이는 시험장에서 레벨업 없이 재는 값이라 이번 변경과 상관없어 다시 재지 않았습니다.</p>
<div class="tablewrap"><table><tr><th>스테이지</th><th>던전</th><th>20레벨 (섞어)</th>{''.join(f'<th>{k}</th>' for _, k in PO)}</tr>{rows}</table></div>
<h2>어긋난 스테이지 진단 (게임에는 안 넣음)</h2>
<p class="note">스테이지 1 · 4 · 5 만 새 씨앗 54판 + 그 스테이지 체력 배율(Hp_Mul)을 낮춰 잰 것. Claude 가 값을 바꾸지는 않았습니다.</p>
<div class="tablewrap">{dg}</div>
<h2>1~100 표본</h2><div class="tablewrap"><table><tr><th>스테이지</th><th>던전</th><th>예전</th><th>지금</th><th>20레벨 달성</th></tr>{gods}</table></div>
<h2>바꾼 것</h2><ul>
<li>표 <code>tools/rework1130_tables.py</code> EXP_CONFIG 4건 · ENEMY_EXP 23종 → Config · Enemy (다른 칸은 하나도 안 바뀐 것을 칸 단위로 대조)</li>
<li><code>Battle.cs</code> NeedOf — 명세 코드 그대로. 되돌리기: Exp_Growth 1.17 · Endless_Exp_Mul 2.5 · Exp_Per_Stage 0 · Gim_Titan_Exp_Need 1 (적 Exp 는 이전 값)</li>
<li>시험 줄 9개 추가(적 36종 · 레벨별 필요 경험치 합 1,410 · 스테이지 1 · 7 · 100 · 무한 · 엘리트 군단 · 끔) · 기본 시험 "고른 칸에 관통포" 1줄은 앞 검사에서 밀린 레벨업이 남아 있으면 다음 프레임에 카드 창이 열려 실패하던 것(게임은 정상) → 시험만 고침</li>
<li>측정 도구 <code>tools/exp_measure.sh</code> (레벨에 오른 시각 · Test_God · Test_Mode)</li></ul>
<h2>시험</h2><p>{E(TESTS)}</p>
"""
out = os.path.join(ROOT, '경험치_20레벨_반영_결과.html'); open(out, 'w', encoding='utf-8').write(head + body + script)
md = f"""# 경험치 20레벨 재산정 뒤 밸런스 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-12-02 · `경험치_20레벨_재산정_적용명세.md` 를 전부 넣고 다시 잰 결과 ({ok}/{len(CK)} 통과) · 보고서 `경험치_20레벨_반영_결과.html`
- **원자료**: `Earth_Defence/Logs/Bal/rework_exp_*.json` · `feature_exp_new.json`
- **요청**: 어긋난 스테이지 보정 명세 → `요청 사항/경험치_20레벨_밸런스_보정_적용명세.md`, 마지막 줄 `<!-- 작성 완료 -->`. Claude 는 밸런스 값을 바꾸지 않았습니다.

## 1. 20레벨 시각 (목표 달성)
- 스테이지 1~20 섞어 평균 {sum(lo) / 20:.0f}초 ({lo[0]:.0f}~{lo[-1]:.0f}) · 1~100 표본 {len(ng)}곳 평균 {av(ng):.0f}초 ({min(ag):.0f}~{max(ag):.0f}, 전원 달성) · 엘리트 군단 {av(sv):.0f}초 · 무한 {av(en):.0f}초, 8분 Lv {en[(5, 'mixed')]['lv']:.0f}
- 명세 계산보다 평균 10초쯤 빠릅니다 (명세 1~20 평균 213.8초).

## 2. 판정
| 기준 | 예전 → 지금 | 판정 |
|---|---|---|
""" + ''.join(f'| {a} | {b} | {"합격" if c else "불합격"} |\n' for a, b, c in CK) + f"""
## 3. 스테이지 1~20 승수 (18판, 예전 → 지금)
| St | 기믹 | 카운터 | 섞어 | 아무거나 | 안 고름 |
|---|---|---|---|---|---|
""" + ''.join(f'| {n} | {st[n]["Gimmick"]} | ' + ' | '.join(f'{old[(n, p)]["win"]} → {new[(n, p)]["win"]}' for p, _ in PO) + ' |\n' for n in range(1, 21)) + f"""
## 4. 진단 — 스테이지 1 · 4 · 5 (그 스테이지 Hp_Mul 에 곱한 값, 18판)
| St | 고르기 | 예전 | 지금 | 지금 새 씨앗 54판 | x0.95 | x0.9 | x0.85 |
|---|---|---|---|---|---|---|---|
{dm}
""" + re.sub(r'<[^>]+>', '', NOTE.replace('<li>', '- ').replace('</li>', '\n')) + '\n\n<!-- 작성 완료 -->\n'
open(os.path.join(ROOT, '요청 사항', '경험치_20레벨_밸런스_Gemini_요청서.md'), 'w', encoding='utf-8').write(md)
print('ok', out)
