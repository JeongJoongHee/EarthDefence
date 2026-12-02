# -*- coding: utf-8 -*-
"""12-02 경험치 20레벨 밸런스 2차 보정(콤보 카드 7장 · 스테이지 1 체력) → 경험치_20레벨_밸런스_2차_보정_결과.html (키 earthdef-exp20bal2-r-1202)
                             + (불합격이 남으면) 요청 사항/경험치_20레벨_밸런스_3차_Gemini_요청서.md
사용: PYTHONUTF8=1 python tools/report_exp3.py "<시험 한 줄>"
 자료 = Logs/Bal: rework_exp_old(12-01 기준) · rework_xb1*(1차 보정) · rework_xb2(2차 보정 뒤, 공식 18판) · _seed(새 씨앗 54판) · _big(다른 새 씨앗 108판) · _god/_surv/_endless(20레벨 시각)
        xb2_d_*(진단 공식 18판) · xb2_s_*(진단 새 씨앗 54판) · feature_/turret_ {v12, xb1, xb2} · 해석 글 exp3_note.html"""
import os, sys, re, json, csv, html, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BAL = os.path.join(ROOT, 'Earth_Defence/Logs/Bal/')
J = lambda n: json.load(open(BAL + n + '.json', encoding='utf-8'))
R = lambda n: {(r['stage'], r['policy']): r for r in J('rework_' + n)}
TESTS = sys.argv[1]
old, pre, new, sd0, sd, ng, sv, en = (R(n) for n in ('exp_old', 'xb1', 'xb2', 'xb1_seed', 'xb2_seed', 'xb2_god', 'xb2_surv', 'xb2_endless'))
png, psv, pen, big0, big = (R('xb' + k) for k in ('1_god', '1_surv', '1_endless', '1_big', '2_big'))
PO = [('counter', '카운터'), ('mixed', '섞어'), ('random', '아무거나'), ('avoid', '안 고름')]; CR = [2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 20]
st = {int(r['Stage']): r for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig'))}
mmss = lambda s: f'{int(s) // 60}:{int(s) % 60:02d}' if s else '-'
T20 = lambda r: r['lvT'][7]; av = lambda d: sum(T20(r) for r in d.values()) / len(d)
w = lambda n, p, d: f'{d[(n, p)]["win"]}/{d[(n, p)]["n"]}'
wp = lambda n, p, d: f'{w(n, p, d)} ({d[(n, p)]["win"] / d[(n, p)]["n"]:.0%})'
T = sorted({r['turret'] for r in J('feature_v12')})       # 오픈 12종
F = {k: {(r['turret'], r['line']): r['k50'] for r in J('feature_' + k)} for k in ('v12', 'xb1', 'xb2')}
KR = {k: {l: max(f[t, l] for t in T) / min(f[t, l] for t in T) for l in 'AB'} for k, f in F.items()}
NAME = {r['Id']: r['Name'] for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Turret.csv'), encoding='utf-8-sig'))}
tv = J('turret_xb2'); abr = {}
for t in T:
    a, b = (next(r for r in tv if r['turret'] == t and r['cfg'] == x) for x in 'AB'); abr[t] = max(max(a[k], b[k]) / min(a[k], b[k]) for k in ('dummy', 'boss'))
ab = sum(v <= 2 for v in abr.values())
S1 = {p: new[(1, p)] for p, _ in PO}
fm = [n for n in CR if new[(n, 'mixed')]['win'] < 9]; fa = [n for n in range(2, 21) if new[(n, 'avoid')]['win'] > 4]
pfm = [n for n in CR if pre[(n, 'mixed')]['win'] < 9]
CK = [('스테이지 1 카운터 · 섞어 60~90% (11~16판) · 남은 체력 25~90%', f'카운터 {w(1, "counter", pre)} → {w(1, "counter", new)} (체력 {S1["counter"]["hp"]:.0%}) · 섞어 {w(1, "mixed", pre)} → {w(1, "mixed", new)} (체력 {S1["mixed"]["hp"]:.0%})', all(.6 <= S1[p]['win'] / 18 <= .9 and .25 <= S1[p]['hp'] <= .9 for p in ('counter', 'mixed'))),
      ('스테이지 1 아무거나 · 안 고름 22% 이하', f'{w(1, "random", new)} · {w(1, "avoid", new)}', S1['random']['win'] <= 4 and S1['avoid']['win'] <= 4),
      ('스테이지 2~10 · 14 · 20 섞어 50% 이상', f'{11 - len(pfm)}/11 → {11 - len(fm)}/11' + (' (못 채움: ' + ' · '.join(f'{n} = {w(n, "mixed", new)}' for n in fm) + ')' if fm else ''), not fm),
      ('스테이지 2~20 안 고름 22% 이하', f'{19 - len(fa)}/19' + (' (넘음: ' + ' · '.join(f'{n} = {w(n, "avoid", new)}' for n in fa) + ')' if fa else ''), not fa),
      ('터렛 k50 격차 3.0배 이내', f'A {KR["xb1"]["A"]:.2f} → {KR["xb2"]["A"]:.2f} · B {KR["xb1"]["B"]:.2f} → {KR["xb2"]["B"]:.2f}배', max(KR['xb2'].values()) <= 3),
      ('돌파 A/B 차이 2.0배 이내', f'{ab}/12' + (' (넘음: ' + ' · '.join(f'{NAME[t]} {v:.2f}' for t, v in abr.items() if v > 2) + ')' if ab < 12 else ''), ab == 12),
      ('자동 시험 오류 0', TESTS.split(':')[0], '오류 0' in TESTS)]
for a, b, c in CK: print('O' if c else 'X', a, b)
ok = sum(c for *_, c in CK)
crit = '<table><tr><th>기준 (공식 씨앗 18판)</th><th>보정 전 → 지금</th><th>판정</th></tr>' + ''.join(f'<tr><td>{a}</td><td>{E(b)}</td><td class="{"ok" if c else "bad"}">{"합격" if c else "불합격"}</td></tr>' for a, b, c in CK) + '</table>'
rows = ''
for n in range(1, 21):
    c = ''
    for p, _ in PO:
        v = new[(n, p)]['win']; need = 11 if n == 1 else 9; good = v >= need if p in ('counter', 'mixed') else v <= 4
        c += f'<td class="{"ok" if good else "warn"}">{old[(n, p)]["win"]} → {pre[(n, p)]["win"]} → <b>{v}</b></td>'
    rows += f'<tr><td>{n}</td><td>{E(st[n]["Name"])}</td><td>{mmss(T20(pre[(n, "mixed")]))} → <b>{mmss(T20(new[(n, "mixed")]))}</b></td>{c}</tr>'
lo = sorted(T20(new[(n, 'mixed')]) for n in range(1, 21)); ag = [T20(r) for r in ng.values()]
modes = f"""<table><tr><th>모드</th><th>보정 전 20레벨</th><th>지금 20레벨</th></tr>
<tr><td>스테이지 1~20 (섞어 평균)</td><td>{mmss(sum(T20(pre[(n, 'mixed')]) for n in range(1, 21)) / 20)}</td><td><b>{mmss(sum(lo) / 20)}</b> ({lo[0]:.0f}~{lo[-1]:.0f}초)</td></tr>
<tr><td>스테이지 1~100 표본 {len(ng)}곳</td><td>{mmss(av(png))}</td><td><b>{mmss(av(ng))}</b> ({min(ag):.0f}~{max(ag):.0f}초 · {sum(r['n20'] for r in ng.values())}/{sum(r['n'] for r in ng.values())}판 달성)</td></tr>
<tr><td>엘리트 군단 (180초)</td><td>{mmss(av(psv))}</td><td><b>{mmss(av(sv))}</b></td></tr>
<tr><td>무한 모드 (8분)</td><td>{mmss(av(pen))} · 8분 Lv {pen[(5, 'mixed')]['lv']:.0f}</td><td><b>{mmss(av(en))}</b> · 8분 Lv {en[(5, 'mixed')]['lv']:.0f}</td></tr></table>"""
ALL3 = lambda n, p, *ds: sum(d[(n, p)]['win'] for d in ds)
EXPT = {(1, 'counter'): '14~16', (1, 'mixed'): '12~14', (1, 'random'): '0~1', (1, 'avoid'): '0~1', (4, 'avoid'): '4 이하', (5, 'avoid'): '4 이하', (7, 'avoid'): '4 이하', (11, 'avoid'): '4 이하', (15, 'avoid'): '4 이하'}
SUM180 = lambda p, a, b, c: (lambda v: f'{v}/180 ({v / 180:.0%})')(ALL3(1, p, a, b, c))
exr = [(n, nm, EXPT[(n, p)], w(n, p, pre), w(n, p, new), wp(n, p, sd0) if (n, p) in sd0 else '-', wp(n, p, sd) if (n, p) in sd else '-') for n in (1, 4, 5, 7, 11, 15) for p, nm in PO if (n, p) in EXPT]
exp_t = '<table><tr><th>스테이지</th><th>고르기</th><th>명세 기대</th><th>보정 전</th><th>지금 (공식 18판)</th><th>보정 전 새 씨앗 54판</th><th>지금 새 씨앗 54판</th></tr>' + ''.join('<tr>' + ''.join(f'<td>{E(str(x))}</td>' for x in r) + '</tr>' for r in exr) + '</table>'
kt = '<table><tr><th>터렛</th><th>12-01 k50 A/B</th><th>보정 전</th><th>지금</th><th>돌파 A/B 차이</th></tr>' + ''.join('<tr><td>' + NAME[t] + '</td>' + ''.join(f'<td>{F[k][t, "A"]:.2f} / {F[k][t, "B"]:.2f}</td>' for k in ('v12', 'xb1', 'xb2')) + f'<td>{abr[t]:.2f}배</td></tr>' for t in sorted(T, key=lambda t: -F['xb2'][t, 'A'])) + '</table>'
DL = dict(json.load(open(BAL + 'xb2_diag.json', encoding='utf-8'))) if os.path.exists(BAL + 'xb2_diag.json') else {}     # 진단 이름표 (불합격일 때만)
def drow(nm, d, s2): return (nm, *[w(1, p, d) for p, _ in PO], f'{d[(1, "counter")]["hp"]:.0%} / {d[(1, "mixed")]["hp"]:.0%}', *[wp(1, p, s2) for p, _ in PO])
dr = [drow('지난번 (1차 보정)', pre, sd0), drow('지금 (2차 명세 그대로)', new, sd), ('지난번 · 다른 새 씨앗 108판', *['-'] * 5, *[wp(1, p, big0) for p, _ in PO]), ('지금 · 다른 새 씨앗 108판', *['-'] * 5, *[wp(1, p, big) for p, _ in PO]),
      ('지난번 180판 합계', *['-'] * 5, *[SUM180(p, pre, sd0, big0) for p, _ in PO]), ('지금 180판 합계', *['-'] * 5, *[SUM180(p, new, sd, big) for p, _ in PO])]
dr += [drow(nm, R('xb2_d_' + k), R('xb2_s_' + k)) for k, nm in DL.items() if os.path.exists(BAL + f'rework_xb2_d_{k}.json') and os.path.exists(BAL + f'rework_xb2_s_{k}.json')]
DH = ['바꿔 본 것', '카운터', '섞어', '아무거나', '안 고름', '이긴 판 체력 (카/섞)', '새 씨앗 카운터', '새 씨앗 섞어', '새 씨앗 아무거나', '새 씨앗 안 고름']
dg = '<table><tr>' + ''.join(f'<th>{h}</th>' for h in DH) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in dr) + '</table>'
tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>경험치 20레벨 밸런스 2차 보정 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', '  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6}\n  .tablewrap{overflow-x:auto}\n</style>')
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-exp20bal2-r-1202'", tpl[tpl.index('<script>'):])
li = lambda i, tag, t, y: f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{y}</span></span></label></li>'
NOTE = open(BAL + 'exp3_note.html', encoding='utf-8').read()     # 해석 (사람이 씀): 첫 줄 <!--ask 결정 설명--> 이 있으면 결정 칸 설명
ask = re.search(r'<!--ask (.*?)-->', NOTE, re.S); NOTE = re.sub(r'<!--ask .*?-->', '', NOTE, flags=re.S)
REQ = '요청 사항/경험치_20레벨_밸런스_3차_Gemini_요청서.md'
body = f"""<h1>경험치 20레벨 밸런스 2차 보정 — 게임 반영 결과</h1>
<p class="note">2026-12-02 · 요청: "1번으로 진행, Gemini 보정 명세 들어오면 이어서 반영" · <code>요청 사항/경험치_20레벨_밸런스_2차_보정_적용명세.md</code> 값 그대로</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip {'green' if ok == len(CK) else 'red'}"><b>밸런스 기준 {ok}/{len(CK)}</b>{NOTE}</div>
<h2>확인해 주세요</h2><ul class="todo">
{li('ec-next', '결정', '다음을 어떻게 할까요?', ask.group(1)) if ask else ''}
{li('ec-feel', '확인', '직접 한 판: 스테이지 1 에서 콤보 카드(불꽃탄 · 전기탄 · 레이저 사격 · 끈끈탄 · 꿀벌 탄환 · 전류 관통 · 빛 쪼개기) 손맛', '피해 증가가 붙어 보스전에서도 쓸모가 생겼습니다. 스테이지 1 적 체력은 7% 늘었습니다.')}
{li('ec-text', '확인', '꿀벌 탄환 글자 "처치하면 20% 벌 1마리"', '명세 글자 그대로 넣었습니다. 다른 카드처럼 "20% 확률로"가 빠져 있어, 바꾸려면 의견에 적어 주세요.')}
</ul>
<h2>밸런스 판정</h2><div class="tablewrap">{crit}</div>
<h2>명세 기대와 실측</h2><div class="tablewrap">{exp_t}</div>
<h2>스테이지 1 큰 표본{' · 진단 (게임에는 안 넣음)' if DL else ''}</h2><p class="note">공식 씨앗 18판 · 새 씨앗 54판 · 다른 새 씨앗 108판. 합격 = 카운터 · 섞어 11~16판(60~90%), 아무거나 · 안 고름 4판 이하.</p><div class="tablewrap">{dg}</div>
<h2>스테이지 1~20 (12-01 → 1차 보정 → 지금, 이긴 판 / 18)</h2>
<div class="tablewrap"><table><tr><th>스테이지</th><th>던전</th><th>20레벨 (섞어)</th>{''.join(f'<th>{k}</th>' for _, k in PO)}</tr>{rows}</table></div>
<h2>20레벨 시각</h2>{modes}
<h2>터렛 세기</h2><p class="note">k50 = 그 터렛을 주력으로 키운 판이 절반 이기는 적 체력 배율. 한 번 잰 값이라 ±17% 흔들릴 수 있습니다.</p><div class="tablewrap">{kt}</div>
<h2>바꾼 것 (명세 값 그대로)</h2><ul>
<li>Card 콤보 7장: 불꽃탄 불 피해 30 → 50 · 전기탄 · 레이저 사격 총알 피해 +35% · 끈끈탄 · 꿀벌 탄환 총알 피해 +40%, 연사 속도 +10% · 전류 관통 · 빛 쪼개기 포탄 피해 +80% (원래 효과는 그대로, 글자도 같이)</li>
<li>Stage 1 Hp_Mul 1.15 → 1.23</li>
<li>게임 코드 0줄 · 터렛 · 설정 · 적 · 스테이지 2~100 그대로 — xlsx 를 칸 단위로, csv 를 줄 단위로 대조해 위 칸만 바뀐 것을 확인 · 시험 상수 2곳 동기화</li></ul>
<h2>시험</h2><p>{E(TESTS)}</p>
"""
out = os.path.join(ROOT, '경험치_20레벨_밸런스_2차_보정_결과.html'); fo = open(out, 'w', encoding='utf-8'); fo.write(head + body + script); fo.close()
if ok < len(CK):
    tb = lambda h, rs: '| ' + ' | '.join(h) + ' |\n' + '|---' * len(h) + '|\n' + ''.join('| ' + ' | '.join(str(x) for x in r) + ' |\n' for r in rs)
    md = f"""# 경험치 20레벨 밸런스 3차 보정 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-12-02 · `경험치_20레벨_밸런스_2차_보정_적용명세.md` 를 전부 넣고 다시 잰 결과 ({ok}/{len(CK)} 통과) · 보고서 `경험치_20레벨_밸런스_2차_보정_결과.html`
- **원자료**: `Earth_Defence/Logs/Bal/rework_xb2*.json` · `feature_xb2.json` · `turret_xb2.json`
- **요청**: 남은 불합격만 푸는 마감 명세 → `요청 사항/경험치_20레벨_밸런스_3차_보정_적용명세.md`, 마지막 줄 `<!-- 작성 완료 -->`. Claude 는 밸런스 값을 바꾸지 않았습니다(명세 6절 5항).

## 1. 판정
{tb(['기준', '보정 전 → 지금', '판정'], [(a, b, '합격' if c else '**불합격**') for a, b, c in CK])}
## 2. 명세 기대와 실측
{tb(['St', '고르기', '명세 기대', '보정 전', '지금 18판', '보정 전 새 씨앗 54판', '지금 새 씨앗 54판'], exr)}
## 3. 스테이지 1 큰 표본 · 진단 (진단은 게임에 안 넣음)
{tb(DH, dr)}
## 4. 스테이지 1~20 승수 (12-01 → 보정 전 → 지금, 18판)
{tb(['St', '기믹'] + [k for _, k in PO], [(n, st[n]['Gimmick'], *[f'{old[(n, p)]["win"]} → {pre[(n, p)]["win"]} → {new[(n, p)]["win"]}' for p, _ in PO]) for n in range(1, 21)])}
## 5. 20레벨 시각
- 스테이지 1~20 섞어 평균 {sum(lo) / 20:.0f}초 ({lo[0]:.0f}~{lo[-1]:.0f}) · 1~100 표본 {len(ng)}곳 평균 {av(ng):.0f}초 · 엘리트 군단 {av(sv):.0f}초 · 무한 {av(en):.0f}초

## 6. 터렛 k50 (12-01 → 보정 전 → 지금)
{tb(['터렛', '12-01 A/B', '보정 전 A/B', '지금 A/B', '돌파 A/B 차이'], [(NAME[t], *[f'{F[k][t, "A"]:.2f} / {F[k][t, "B"]:.2f}' for k in ('v12', 'xb1', 'xb2')], f'{abr[t]:.2f}') for t in T])}
## 7. 해석
{re.sub(r'<[^>]+>', '', NOTE.replace('<li>', '- ').replace('</li>', ''))}

<!-- 작성 완료 -->
"""
    fo = open(os.path.join(ROOT, *REQ.split('/')), 'w', encoding='utf-8'); fo.write(md); fo.close(); print(REQ)
print('ok', ok, len(CK), out)
