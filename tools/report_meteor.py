# -*- coding: utf-8 -*-
"""12-01 운석(느리게 · 갈수록 쏟아짐) · 코스튬/탈것 능력치 · 스토리 67편 → 운석_능력치_스토리_결과.html (키 earthdef-meteor-1201)
사용: PYTHONUTF8=1 python tools/report_meteor.py "<시험 한 줄>" <재현 json 이름>
 자료 = Logs/Bal/rework_v12_{3000,5000,7000} · feature_v12 · turret_v12 · 재현 · 캡처 = 캡쳐본 모음/운석_능력치_스토리/"""
import os, sys, re, json, csv, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BAL = os.path.join(ROOT, 'Earth_Defence/Logs/Bal/'); CAP = '캡쳐본 모음/운석_능력치_스토리/'
J = lambda n: json.load(open(BAL + n + '.json', encoding='utf-8'))
TESTS = sys.argv[1]; m = {}; rep = {}
for s in (3000, 5000, 7000):
    for r in J(f'rework_v12_{s}'):
        w = m.setdefault((r['stage'], r['policy']), [0, 0, 0.0]); w[0] += r['win']; w[1] += r['n']; w[2] += r['hp'] * r['win']
for nm in sys.argv[2:]:
    for r in J(nm):
        w = rep.setdefault((r['stage'], r['policy']), [0, 0]); w[0] += r['win']; w[1] += r['n']
PO = [('counter', '카운터'), ('mixed', '섞어'), ('random', '아무거나'), ('avoid', '안 고름')]; CR = [2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 20]
st = {int(r['Stage']): r for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig'))}
rows = ''
for n in range(1, 21):
    c = ''
    for p, _ in PO:
        a = m[(n, p)]; b = rep.get((n, p)); ok = a[0] / a[1] >= .5 if p in ('counter', 'mixed') else a[0] / a[1] <= .2223
        c += f'<td class="{"ok" if ok else "warn"}">{a[0]}/{a[1]}' + (f'<br><small>새 씨앗 {b[0]}/{b[1]} ({b[0] / b[1]:.0%})</small>' if b else '') + '</td>'
    rows += f'<tr><td>{n}</td><td>{E(st[n]["Name"])}</td>{c}</tr>'
s1 = {p: m[(1, p)] for p, _ in PO}
fm = [n for n in CR if m[(n, 'mixed')][0] < m[(n, 'mixed')][1] / 2]; fa = [n for n in range(2, 21) if m[(n, 'avoid')][0] > m[(n, 'avoid')][1] * .2223]
f = J('feature_v12'); T = sorted({r['turret'] for r in f}); K = lambda t, l: next(r['k50'] for r in f if r['turret'] == t and r['line'] == l)
kr = {l: max(K(t, l) for t in T) / min(K(t, l) for t in T) for l in 'AB'}
t12 = J('turret_v12'); ab = 0
for t in T:
    a, b = (next(r for r in t12 if r['turret'] == t and r['cfg'] == x) for x in 'AB'); ab += max(max(a[k], b[k]) / min(a[k], b[k]) for k in ('dummy', 'boss')) <= 2
H = lambda p: s1[p][2] / max(1, s1[p][0])
CK = [('스테이지 1 카운터 · 섞어 60~90% · 남은 체력 25~90%', f'{s1["counter"][0]}/18 ({H("counter"):.0%}) · {s1["mixed"][0]}/18 ({H("mixed"):.0%})', all(.6 <= s1[p][0] / 18 <= .9 and .25 <= H(p) <= .9 for p in ('counter', 'mixed'))),
      ('스테이지 1 아무거나 · 안 고름 22% 이하', f'{s1["random"][0]}/18 · {s1["avoid"][0]}/18', s1['random'][0] <= 4 and s1['avoid'][0] <= 4),
      ('스테이지 2~10 · 14 · 20 섞어 50% 이상', f'{len(CR) - len(fm)}/{len(CR)}', not fm), ('스테이지 2~20 안 고름 22% 이하', f'{19 - len(fa)}/19', not fa),
      ('터렛 k50 격차 3.0배 이내', f'A {kr["A"]:.2f} · B {kr["B"]:.2f}배', max(kr.values()) <= 3), ('돌파 A/B 차이 2.0배 이내', f'{ab}/12', ab == 12), ('자동 시험 오류 0', TESTS.split(':')[0], '오류 0' in TESTS)]
crit = '<table><tr><th>기준 (공식 씨앗 18판)</th><th>실측</th><th>판정</th></tr>' + ''.join(f'<tr><td>{a}</td><td>{b}</td><td class="{"ok" if c else "bad"}">{"합격" if c else "불합격"}</td></tr>' for a, b, c in CK) + '</table>'
for a, b, c in CK: print('O' if c else 'X', a, b)
tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>운석 · 능력치 · 스토리 적용 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', '  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6}\n  table td small{color:var(--soft)} .tablewrap{overflow-x:auto} .wide{width:100%;border:2px solid #d9cbb0;border-radius:10px;margin:6px 0}\n</style>')
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-meteor-1201'", tpl[tpl.index('<script>'):])
li = lambda i, tag, t, w: f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{w}</span></span></label></li>'
img = lambda n: f'<img class="wide" src="{CAP}{n}" alt="">'
body = f"""<h1>운석 · 코스튬/탈것 능력치 · 스토리 — 적용 결과</h1>
<p class="note">2026-12-01 · 요청: "운석이 떨어지는 스피드를 0.5배로 · 노출되는 운석이 점차 많아져서 마지막엔 쏟아지는 듯한 느낌" · "카피 외형과 탈것 능력치 문서값이 올라오면 적용" · "스토리 넣어줘"</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip {'green' if all(c[2] for c in CK) else 'red'}"><b>셋 다 게임에 넣었고 밸런스 기준 {sum(c[2] for c in CK)}/{len(CK)} 통과</b><ul>
<li><b>운석</b>: 속도 0.5배. 스테이지 1 화면의 운석 수가 예전 10 → 19 → 19 → 12 → 19 에서 <b>12 → 24 → 42 → 57 → 99</b> 로(15 · 60 · 110 · 160 · 205초).</li>
<li><b>능력치</b>: 코스튬 26종 · 탈것 16종에 명세 값 그대로. 착용하면 바로 더해지고 벗으면 빠집니다.</li>
<li><b>스토리</b>: 67편 349줄을 명세 그대로. 대화창 넘침 0 · 글꼴에 없는 글자 0.</li></ul></div>
<h2>확인해 주세요</h2><ul class="todo">
{li('mt-feel', '확인', '운석이 쏟아지는 느낌이 원하신 대로인가요?', '더 많이/적게 = Config <code>Meteor_Pour_Mul</code>(지금 보스 때 3배) · 더 늦게 몰리게 = <code>Meteor_Pour_Pow</code>(지금 1.5, 클수록 마지막에 몰림) · 속도 = <code>Meteor_Speed_Mul</code> 0.5')}
{li('mt-scope', '해석', '"운석" = 방어막에 부딪쳐 터지는 일반 운석 6종', '돌멩이 · 쪼개지는 · 불꼬리 · 화산 폭탄 · 쇠 운석 · 얼음 혜성. 유성 폭격이 아닌 스테이지에 섞여 나올 때도 적용. 중간 보스(큰 소행성 · 용암 거석)와 보스, 벌레 · 젤리 · 우주선은 그대로. 모든 적을 느리게 하려던 것이면 알려 주세요.')}
{li('mt-extra', '해석', '늘어난 몫(덤 운석)은 골드 · 경험치를 안 줍니다', '처치 수가 크게 늘어도 판 보상과 레벨업 속도는 예전 그대로. 덤 운석은 체력 0.4배 · 피해 0.4배이고, 어떤 터렛으로도 잘 부서집니다(상성 하한 1.0). 보상을 주려면 <code>Meteor_Pour_Reward</code>.')}
{li('mt-bal', '알림', '운석이 바뀌어 스테이지 1 만 다시 맞췄습니다', '떠돌이 행성 체력 2.2 → 1.45 · 스테이지 1 체력 0.7 → 1.33 · 대장 카피 약점 상한 1.3 → 1.12 · 유성 폭격 안내 글 "빠르게 떨어지며" → "갈수록 쏟아지며". 다른 스테이지는 값을 안 바꿔도 기준 안이었습니다.')}
{li('st-s5', '알림', '스토리 s5 의 3번째 줄이 앞줄과 이어지지 않습니다 (고치지 않음)', '2번째 줄이 "꼬마 젤리로 불어나네? 정찰 드론까지"로 바뀌었는데, 3번째 줄은 옛 대사 "먹는 거 아니거든!" 그대로입니다. Gemini 에 확인이 필요합니다.')}
{li('lk-play', '확인', '코스튬 · 탈것 능력치 화면', '아래 캡처 · 기본(우주 대원 · 탈것 없음)은 "능력치 없음"')}
</ul>
<h2>운석 — 전 · 뒤 (스테이지 1 · 15 · 60 · 110 · 160 · 205초)</h2>
<p class="note">위 = 전(속도 1배 · 늘어남 없음) / 아래 = 뒤. 같은 고르기 규칙으로 자동 플레이하며 찍었고, 방어막 체력은 시험이라 채워 두었습니다.</p>
{img('pour_before.png')}{img('pour_after.png')}
<h2>밸런스 판정 (운석을 바꾼 뒤)</h2>{crit}
<p class="note">k50 격차는 3.0배 기준에 가깝습니다(11차 1.97 · 2.05배). 운석이 느려지면서 꿰뚫는 관통포가 상대적으로 세진 탓입니다. 한 번 잰 값이라 ±17% 흔들릴 수 있습니다.</p>
<div class="tablewrap"><table><tr><th>스테이지</th><th>던전</th>{''.join(f'<th>{k}</th>' for _, k in PO)}</tr>{rows}</table></div>
<p class="note">스테이지 1 은 새 씨앗 200판(900000 · 300000)도 함께 쟀습니다: 카운터 173 · 섞어 122 · 아무거나 19 · 안 고름 2 → 87% · 61% · 10% · 1%. 섞어가 하한 60% 에 가깝습니다.</p>
<h2>코스튬 · 탈것 능력치</h2>{img('looks.png')}
<p>표 = <code>tools/look_stats_tables.py</code> (명세의 파이썬 블록을 그대로 읽음) · 시험: 전원 능력치 2개 · 키 7종 안 · 글자 = 명세 7종 · 착용/벗기 · 칸 폭 · 글꼴.</p>
<h2>스토리 67편</h2>{img('story.png')}
<p>표 = <code>tools/story46_apply.py</code> · 스토리 원본(<code>완료 사항 모음_HTML/스토리_개편안</code>)에도 같이 · 시험: 대사 580줄 대화창 안 · 말하는 보스 = 그 스테이지 보스.</p>
<h2>시험</h2><p>{E(TESTS)}</p>
"""
out = os.path.join(ROOT, '운석_능력치_스토리_결과.html'); open(out, 'w', encoding='utf-8').write(head + body + script); print('ok', out)
