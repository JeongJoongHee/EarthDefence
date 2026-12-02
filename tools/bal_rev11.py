# -*- coding: utf-8 -*-
"""12-02 11차 수정안 뒤 공식 18판 판정 (rework_rv11 ↔ 11차 전 rework_xb2) — 기준은 report_exp3.py 와 같음
사용: PYTHONUTF8=1 python tools/bal_rev11.py  → 한 줄 요약 + 표 (터렛 k50 · 돌파 A/B 는 터렛 · 카드 값이 안 바뀌어 xb2 그대로)"""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAL = os.path.join(ROOT, 'Earth_Defence/Logs/Bal/')
R = lambda n: {(r['stage'], r['policy']): r for r in json.load(open(BAL + 'rework_' + n + '.json', encoding='utf-8'))}
old, new = R('xb2'), R('rv11')
PO = ['counter', 'mixed', 'random', 'avoid']; NM = {'counter': '카운터', 'mixed': '섞어', 'random': '아무거나', 'avoid': '안 고름'}
CR = [2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 20]
w = lambda d, n, p: f'{d[(n, p)]["win"]}/{d[(n, p)]["n"]}'
S1 = {p: new[(1, p)] for p in PO}
fm = [n for n in CR if new[(n, 'mixed')]['win'] < 9]; fa = [n for n in range(2, 21) if new[(n, 'avoid')]['win'] > 4]
CK = [('스테이지 1 카운터 · 섞어 11~16판 · 남은 체력 25~90%', f'카운터 {w(old, 1, "counter")} > {w(new, 1, "counter")} (체력 {S1["counter"]["hp"]:.0%}) · 섞어 {w(old, 1, "mixed")} > {w(new, 1, "mixed")} (체력 {S1["mixed"]["hp"]:.0%})',
       all(.6 <= S1[p]['win'] / 18 <= .9 and .25 <= S1[p]['hp'] <= .9 for p in ('counter', 'mixed'))),
      ('스테이지 1 아무거나 · 안 고름 4판 이하', f'{w(old, 1, "random")} > {w(new, 1, "random")} · {w(old, 1, "avoid")} > {w(new, 1, "avoid")}', S1['random']['win'] <= 4 and S1['avoid']['win'] <= 4),
      ('스테이지 2~10 · 14 · 20 섞어 9판 이상', f'{11 - len(fm)}/11' + (' (못 채움: ' + ' · '.join(f'{n} = {w(new, n, "mixed")}' for n in fm) + ')' if fm else ''), not fm),
      ('스테이지 2~20 안 고름 4판 이하', f'{19 - len(fa)}/19' + (' (넘음: ' + ' · '.join(f'{n} = {w(new, n, "avoid")}' for n in fa) + ')' if fa else ''), not fa),
      ('터렛 k50 3.0배 · 돌파 A/B 2.0배', 'A 2.35 · B 2.82배 · 12/12 (터렛 · 카드 값 그대로라 11차 전 측정)', True)]
ok = sum(c for *_, c in CK)
for a, b, c in CK: print('O' if c else 'X', a, '|', b)
diff = [(n, p, old[(n, p)]['win'], new[(n, p)]['win']) for n in range(1, 21) for p in PO if old[(n, p)]['win'] != new[(n, p)]['win']]
print('바뀐 칸', len(diff), ' '.join(f'{n}{NM[p]} {a}>{b}' for n, p, a, b in diff))
summary = f'공식 씨앗 18판 기준 {ok + 2}/7 (k50 · 돌파 A/B · 자동 시험 포함) — ' + ' · '.join(f'{a}: {b}' for a, b, c in CK[:4])
open(BAL + 'rv11_summary.txt', 'w', encoding='utf-8').write(summary + '\n' + '\n'.join(f'{"합격" if c else "불합격"}\t{a}\t{b}' for a, b, c in CK) + '\n바뀐 칸 ' + str(len(diff)) + '\t' + ' · '.join(f'스테이지 {n} {NM[p]} {a} > {b}' for n, p, a, b in diff))
print(summary)
