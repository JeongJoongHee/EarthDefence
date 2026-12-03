# -*- coding: utf-8 -*-
"""12-03 12차 수정안 (요청 사항/12차_수정안_기획서.md, Antigravity) 반영 결과 → 12차_수정안_결과.html (키 earthdef-rev12-r-1203)
                                                                   + 요청 사항/12차_밸런스_Gemini_요청서.md (기획서 5.2절 측정 결과 전달)
사용: PYTHONUTF8=1 python tools/report_rev12.py "<시험 한 줄>"
 캡처 = Earth_Defence/Logs/PlayTest/v12_*.png (PlayTest.RunRev12) → 캡쳐본 모음/12차_수정안/ (jpg)
        12차 전 = 캡쳐본 모음/11차_의견_반영/a_*.jpg (11차 의견 반영 뒤 화면 = 12차 바로 전)
 측정 = Logs/Bal: 6차 rework_aff6 · _god · _surv · _endless · feature_aff6 · turret_aff6
                  12차 rework_rev12 · _god · _surv · _endless · feature_rev12 · turret_rev12 · bal_rev12p_1000 · bal_rev12p_5000 · bal_aff6p_1000
        해석 글 = Logs/Bal/rev12_note.html (첫 줄 <!--ask …--> = 밸런스 결정 칸 설명)"""
import os, sys, re, json, csv, html
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape
BAL = os.path.join(ROOT, 'Earth_Defence/Logs/Bal/'); PT = os.path.join(ROOT, 'Earth_Defence/Logs/PlayTest/')
CAP = '캡쳐본 모음/12차_수정안'; BEF = '캡쳐본 모음/11차_의견_반영'
J = lambda n: json.load(open(BAL + n + '.json', encoding='utf-8'))
R = lambda n: {(r['stage'], r['policy']): r for r in J('rework_' + n)}
TESTS = sys.argv[1] if len(sys.argv) > 1 else ''
old, new = R('aff6'), R('rev12')
og, osv, oen = R('aff6_god'), R('aff6_surv'), R('aff6_endless')
ng, sv, en = R('rev12_god'), R('rev12_surv'), R('rev12_endless')
PO = [('counter', '카운터'), ('mixed', '섞어'), ('random', '아무거나'), ('avoid', '안 고름')]
LVI = {2: 0, 5: 1, 10: 2, 15: 3, 17: 4, 18: 5, 19: 6, 20: 7, 23: 8}
st = {int(r['Stage']): r for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Stage.csv'), encoding='utf-8-sig'))}
NAME = {r['Id']: r['Name'] for r in csv.DictReader(open(os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/Turret.csv'), encoding='utf-8-sig'))}
mmss = lambda s: f'{int(s) // 60}:{int(s) % 60:02d}' if s else '-'
LT = lambda r, lv: r['lvT'][LVI[lv]]
avg = lambda xs: sum(xs) / len(xs) if xs else 0
w = lambda n, p, d: f'{d[(n, p)]["win"]}/{d[(n, p)]["n"]}'
pc = lambda n, p, d: d[(n, p)]['win'] / d[(n, p)]['n']

# ---- 터렛 k50 · 돌파 A/B
F = {k: {(r['turret'], r['line']): r['k50'] for r in J('feature_' + k)} for k in ('aff6', 'rev12')}
T = sorted({r['turret'] for r in J('feature_v12')})
KR = {k: {l: max(f[t, l] for t in T) / min(f[t, l] for t in T) for l in 'AB'} for k, f in F.items()}
def abr(name):
    tv = J('turret_' + name); o = {}
    for t in T:
        a, b = (next(r for r in tv if r['turret'] == t and r['cfg'] == x) for x in 'AB'); o[t] = max(max(a[k], b[k]) / min(a[k], b[k]) for k in ('dummy', 'boss') if min(a[k], b[k]) > 0)   # 12차: 대장 카피 산탄(A)은 사거리 4.88칸이라 허수아비 장면에 안 닿음 → 0 은 뺌
    return o
AB0, AB = abr('aff6'), abr('rev12'); ab = sum(v <= 2 for v in AB.values())
SH = {k: {r['turret']: r for r in J('turret_' + k) if r['cfg'] == 'none'} for k in ('aff6', 'rev12')}

# ---- ① 레벨 시각 (스테이지 1~10 섞어 · 1~20 섞어 20레벨)
E10 = {lv: avg([LT(new[(n, 'mixed')], lv) for n in range(1, 11)]) for lv in (2, 5, 10)}
E10o = {lv: avg([LT(old[(n, 'mixed')], lv) for n in range(1, 11)]) for lv in (2, 5, 10)}
L20 = [LT(new[(n, 'mixed')], 20) for n in range(1, 21)]; L20o = [LT(old[(n, 'mixed')], 20) for n in range(1, 21)]
g20 = sum(r['n20'] for r in ng.values()); gn = sum(r['n'] for r in ng.values())
ag = [LT(r, 20) for r in ng.values()]; ago = [LT(r, 20) for r in og.values()]
# ---- ② 무강화 승률
S1 = {p: new[(1, p)] for p, _ in PO}
tot = lambda d, p, a, b: sum(d[(n, p)]['win'] for n in range(a, b + 1)) / sum(d[(n, p)]['n'] for n in range(a, b + 1))
# ---- ③ 진행 곡선
def prog(label):
    try: d = J('bal_' + label)
    except Exception: return None
    m = {x['day']: x for x in d['days']}
    return {day: m[day] for day in (1, 2, 3, 5, 7, 10, 14, 20, 30) if day in m}
P = {k: prog(k) for k in ('rev12p_1000', 'rev12p_5000', 'aff6p_1000')}

CK = [('① 스테이지 1~10 섞어 평균 레벨 시각 (Lv 2 · 5 · 10)', ' · '.join(f'Lv {lv} {E10o[lv]:.1f} → <b>{E10[lv]:.1f}</b>초' for lv in (2, 5, 10)), None),
      ('① 스테이지 1~20 섞어 평균 20레벨', f'{mmss(avg(L20o))} → <b>{mmss(avg(L20))}</b> ({min(L20):.0f}~{max(L20):.0f}초)', None),
      ('① 1~100 표본 (기지 안 죽음) 20레벨 달성', f'{avg(ago):.0f} → <b>{avg(ag):.0f}</b>초 · {g20}/{gn}판', g20 == gn),
      ('② 스테이지 1 무강화: 기획서 목표 섞어 50~75% (1~2별은 가능, 3별은 어렵게)',
       ' · '.join(f'{k} {w(1, p, old)} → <b>{w(1, p, new)}</b>' for p, k in PO) + f' · 이긴 판 남은 체력 섞어 {S1["mixed"]["hp"]:.0%}', .5 <= pc(1, 'mixed', new) <= .75),
      ('② 스테이지 2~3 · 4~10 · 11~20 무강화 섞어 승률 (6차 → 12차)',
       ' · '.join(f'{a}~{b} {tot(old, "mixed", a, b):.0%} → <b>{tot(new, "mixed", a, b):.0%}</b>' for a, b in ((2, 3), (4, 10), (11, 20))), None),
      ('④ 터렛 k50 3.0배 이내', f'A {KR["aff6"]["A"]:.2f} → <b>{KR["rev12"]["A"]:.2f}</b> · B {KR["aff6"]["B"]:.2f} → <b>{KR["rev12"]["B"]:.2f}</b>배', max(KR['rev12'].values()) <= 3),
      ('④ 돌파 A/B 2.0배 이내', f'{ab}/12' + (' (넘음: ' + ' · '.join(f'{NAME[t]} {v:.2f}' for t, v in AB.items() if v > 2) + ')' if ab < 12 else ''), ab == 12),
      ('자동 시험 (12차 새 시험 + 기존 19종)', E(TESTS.split(':')[0]), '오류 0' in TESTS)]
for a, b, c in CK: print('-' if c is None else 'O' if c else 'X', a, '|', re.sub('<[^>]+>', '', b))
cell = lambda c: '<td>참고</td>' if c is None else f'<td class="{"ok" if c else "bad"}">{"합격" if c else "확인 필요"}</td>'
crit = '<table><tr><th>측정 (기획서 5.2절 ①~④)</th><th>6차 → 12차</th><th>판정</th></tr>' + ''.join(f'<tr><td>{E(a)}</td><td>{b}</td>{cell(c)}</tr>' for a, b, c in CK) + '</table>'
rows = ''
for n in range(1, 21):
    c = ''.join(f'<td>{old[(n, p)]["win"]} → <b>{new[(n, p)]["win"]}</b></td>' for p, _ in PO)
    m = new[(n, 'mixed')]
    rows += f'<tr><td>{n}</td><td>{E(st[n]["Name"])}</td>{c}<td>{old[(n, "mixed")]["hp"]:.0%} → <b>{m["hp"]:.0%}</b></td><td>{LT(old[(n, "mixed")], 2):.1f} → <b>{LT(m, 2):.1f}</b></td><td>{mmss(LT(old[(n, "mixed")], 20))} → <b>{mmss(LT(m, 20))}</b></td></tr>'
modes = f"""<table><tr><th>모드</th><th>6차</th><th>12차</th></tr>
<tr><td>스테이지 1~100 표본 {len(ng)}곳 (기지 안 죽음) 20레벨</td><td>{mmss(avg(ago))}</td><td><b>{mmss(avg(ag))}</b> ({min(ag):.0f}~{max(ag):.0f}초 · {g20}/{gn}판)</td></tr>
<tr><td>엘리트 군단 (180초) 20레벨 · Lv 2</td><td>{mmss(avg([LT(r, 20) for r in osv.values()]))} · {avg([LT(r, 2) for r in osv.values()]):.1f}초</td><td><b>{mmss(avg([LT(r, 20) for r in sv.values()]))}</b> · {avg([LT(r, 2) for r in sv.values()]):.1f}초</td></tr>
<tr><td>무한 모드 (8분) 20레벨 · 8분 레벨</td><td>{mmss(avg([LT(r, 20) for r in oen.values()]))} · Lv {avg([r['lv'] for r in oen.values()]):.0f}</td><td><b>{mmss(avg([LT(r, 20) for r in en.values()]))}</b> · Lv {avg([r['lv'] for r in en.values()]):.0f}</td></tr></table>"""
kt = '<table><tr><th>터렛</th><th>6차 k50 A / B</th><th>12차 k50 A / B</th><th>돌파 A/B 차이 (6차 → 12차)</th></tr>' + ''.join(f'<tr><td>{NAME[t]}</td><td>{F["aff6"][t, "A"]:.2f} / {F["aff6"][t, "B"]:.2f}</td><td><b>{F["rev12"][t, "A"]:.2f} / {F["rev12"][t, "B"]:.2f}</b></td><td>{AB0[t]:.2f} → {AB[t]:.2f}배</td></tr>' for t in sorted(T, key=lambda t: -F['rev12'][t, 'A'])) + '</table>'
def progt():
    ks = [k for k in ('aff6p_1000', 'rev12p_1000', 'rev12p_5000') if P[k]]
    if not ks: return '<p>(측정 없음)</p>'
    nm = {'aff6p_1000': '6차 근사 (씨앗 1000)', 'rev12p_1000': '12차 (씨앗 1000)', 'rev12p_5000': '12차 (씨앗 5000)'}
    days = sorted(set().union(*[P[k].keys() for k in ks]))
    t = '<table><tr><th>날</th>' + ''.join(f'<th>{nm[k]}<br>최고 스테이지 · 기지 Lv · 터렛 평균 Lv</th>' for k in ks) + '</tr>'
    for d in days:
        t += f'<tr><td>{d}일</td>' + ''.join(f'<td>{P[k][d]["best"]} · {P[k][d]["baseLv"]} · {P[k][d]["tLv"]:.1f}</td>' if d in P[k] else '<td>-</td>' for k in ks) + '</tr>'
    return t + '</table><p class="note">하루 18판 · 광고 안 봄 · 무과금 · 판 사이 강화 · 장비 · 순찰 (PlayTest.RunBal). "6차 근사" = 적 체력 · 공격 기본값(Mon_HP_Base 62 · Mon_Atk_Base 42)만 6차로 둔 판 — 미사일 · 벼락탑 · 스테이지 1~3 배율은 12차 그대로라 정확한 6차는 아닙니다. 한 번 잰 값이라 흔들림이 큽니다.</p>'
PROG = progt()

# ---- 캡처 (jpg 540 폭)
os.makedirs(os.path.join(ROOT, CAP), exist_ok=True)
def jpg(name):
    src = PT + name + '.png'
    if not os.path.exists(src): return None
    im = Image.open(src).convert('RGB'); im = im.resize((540, round(im.height * 540 / im.width)), Image.LANCZOS)
    im.save(os.path.join(ROOT, CAP, name + '.jpg'), quality=86); return f'{CAP}/{name}.jpg'
fig = lambda src, cap: f'<figure><img src="{src}" alt="{E(cap)}"><figcaption>{E(cap)}</figcaption></figure>' if src else ''
bef = lambda name, cap: fig(f'{BEF}/{name}.jpg', cap) if os.path.exists(os.path.join(ROOT, BEF, name + '.jpg')) else ''
G = lambda *fs: '<div class="figs">' + ''.join(fs) + '</div>'
caps = {}
for n in ('v12_01_bossbar_gone', 'v12_02_guardian_right', 'v12_02b_guardian_left', 'v12_04_sweep_outer', 'v12_05a_result_1star', 'v12_05b_result_3star',
          'v12_05c_lobby_locked', 'v12_05d_lobby_elite', 'v12_06_story', 'v12_07_skill_corners', 'v12_08_dome_hit', 'v12_10_focus_missile',
          'v12_11_charge_aura', 'v12_15a_lobby_cp', 'v12_15b_cp_toast', 'v12_15c_gear_cp', 'v12_15d_turret_cp'):
    caps[n] = jpg(n)

ITEMS = [
 ('#1', '중간 보스를 잡은 뒤에도 위 큰 체력바가 남음', '체력바가 "보스를 보여 준 적 있음" 표시를 따로 들고, 보스가 사라지면(Destroy 포함) 0% 로 줄이고 흐려져 숨음', '-', G(fig(caps['v12_01_bossbar_gone'], '12차: 중간 보스를 잡고 1초 뒤 — 큰 체력바 없음'))),
 ('#2 · #3', '대장 카피 이동 범위 넓게 · 무게감', '좌우 ±1.5 → ±4.3칸 (지구 곡면을 따라 내려감 · 걸을 때 살짝 뒤뚱 · 기울기) · 최고 속도 14 → 5.8칸/초 · 닿는 시간 0.22 → 0.34초', 'Guardian_X_Max · Guardian_Move · Guardian_Smooth', G(fig(caps['v12_02b_guardian_left'], '왼쪽 끝 (-4.3)'), fig(caps['v12_02_guardian_right'], '오른쪽 끝 (+4.3)'))),
 ('#4', '휩쓸기 레이저가 바깥 칸에서 화면 밖을 훑음', '쏠 때마다 머리에서 화면 왼쪽 끝 · 오른쪽 끝(여백 0.55칸)까지의 각을 재서 그 사이만 휘두름', 'Sweep_Fit_Screen 0 = 예전 고정 각', G(fig(caps['v12_04_sweep_outer'], '오른쪽 바깥 칸 레이저 — 87° → 126° (화면 x 4.9 → -4.9)'))),
 ('#5', '체력 100% = 별 3개 = 엘리트 열림', '보통 스테이지를 이기면 남은 기지 체력으로 별 (100% 3 · 50% 이상 2 · 그 아래 1, 가장 좋은 기록만 남음) · 엘리트는 그 스테이지가 별 3개일 때만 · 결과 창 별 3칸 + 안내 줄 · 로비 위 줄에 그 스테이지 별 · 옛 세이브는 엘리트로 깬 곳까지 별 3, 나머지 깬 곳 별 1', 'Clear_Stars_On 0 = 예전 (보통을 깨면)', G(fig(caps['v12_05a_result_1star'], '체력 40% — 별 1 · 엘리트 안내'), fig(caps['v12_05c_lobby_locked'], '로비: 별 2 스테이지 — 엘리트 누르면 잠김 안내'), fig(caps['v12_05d_lobby_elite'], '로비: 별 3 스테이지 — 엘리트'))),
 ('#6', '스토리 대화창이 그림을 가림', '대화창을 94px 아래로 (아래 끝 150 → 56) · 그림 액자 위 끝 172 · 얼굴 · 이름표도 같이', 'Story_Box_Y · Story_Cut_Top', G(bef('a_r9_04_prologue_capy', '12차 전'), fig(caps['v12_06_story'], '12차'))),
 ('#7', '액티브 스킬 단추를 화면 모서리로', '버닝 = 왼쪽 아래 (26, 26) · 돔 = 오른쪽 아래 · 기지 체력판과 안 겹침 (기본 돔은 예전처럼 단추 없음)', 'Skill_Btn_Corner 0 = 예전 (바깥 터렛 위)', G(bef('a_v11_10_battle', '12차 전'), fig(caps['v12_07_skill_corners'], '12차'))),
 ('#8', '돔이 맞을 때 알 수 있게', '돔 옅은 붉은 번쩍 (보호막만 맞으면 하늘색) · 체력판 흔들림 · 체력바 뒤 연한 줄이 0.25초 뒤 따라옴 · 깎인 체력 숫자 (0.15초씩 모음)', 'Dome_Hit_Fx 0 = 끔', G(fig(caps['v12_08_dome_hit'], '맞은 직후 — 돔 붉게 · -600 · 연한 줄'))),
 ('#9', '산탄총 사거리 짧게', '사거리 x0.45 → x0.25 (4.88칸) · 산탄 9 → 11발 · 총알 수명은 그대로 (사거리 끝에서 작은 연기)', 'Shotgun_Range_Mul · Shotgun_Pellets · Shotgun_Life_Mul', ''),
 ('#10', '단일 집중 유도탄이 바깥 칸에서 화면 밖으로 사라짐', '첫 발은 목표를 바로 겨눔 · 선회 강화 · 바깥 칸은 안쪽으로 휨 · 목표가 살아 있으면 화면 밖 2칸까지 안 사라짐', 'Focus_Missile_Aim 0 = 예전 · Homing_Edge_Pad', G(fig(caps['v12_10_focus_missile'], '왼쪽 바깥 칸 — 5발 모두 맞힘 · 화면 밖 사라짐 0'))),
 ('#11', '충전 사격이 터질 때 티 나게', '발동 순간 금빛 고리 3연타 · "충전 폭주!" · 살짝 흔들림 · 충전 5초 동안 대장 카피 둘레 금빛 기운', 'Charge_Burst_Fx 0 = 예전 · Charge_Aura_Size', G(fig(caps['v12_11_charge_aura'], '충전 중 금빛 기운'))),
 ('#12', '바닥 그림 화풍 · 채도 (아트)', '안 넣음 — Antigravity 가 요청 사항/12차_아트/Bg/ground_earth_v.png 를 만들면 1:1 교체', '-', ''),
 ('#13', '유도 미사일이 너무 셈', '미사일 530/595 → 445/475 · 폭발 반경 1.55 → 1.35 · 속도 13 → 15 · 벼락탑 185 → 170 · 집중 유도탄 x1.8 → x1.65', '표 (Turret · Config)', ''),
 ('#14', '전체 난이도 약 1.5배', '적 체력 기본 62 → 90 · 공격 42 → 52 · 스테이지 1 · 2 · 3 체력 배율 1.27 · 1.16 · 1.05 → 1.00 · 1.04 · 1.01 (해석 1)', '표 (Config · Stage)', ''),
 ('#15', '전투력 표시 · 오르면 토스트', '기획서 공식 그대로 (공격 지수 + 생존 지수 + 회로) · 로비 전투 탭 (스테이지 칸 아래) · 장비 탭 (대장 카피 머리 위) · 터렛 탭 (기지 칸) · 저장될 때 오르면 "전투력 +N (합)" 금빛 알약 (연달아 오르면 더해서)', 'Combat_Power_On 0 = 숨김', G(bef('a_v11_04_stage_card', '12차 전'), fig(caps['v12_15a_lobby_cp'], '로비 전투 탭'), fig(caps['v12_15b_cp_toast'], '기지 강화 → 토스트'), fig(caps['v12_15c_gear_cp'], '장비 탭'), fig(caps['v12_15d_turret_cp'], '터렛 탭'))),
]
it = ''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td><code>{E(d)}</code></td></tr>' for a, b, c, d, _ in ITEMS)
figs = ''.join(f'<h3>{E(a)} {E(b)}</h3>{g}' for a, b, c, d, g in ITEMS if g)

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>12차 수정안 반영 결과</title>', tpl[:tpl.index('<h1>')])
head = head.replace('</style>', '  td.ok{background:#e4f2da} td.warn{background:#fff0c9} td.bad{background:#fbdcd6}\n  .tablewrap{overflow-x:auto}\n  .figs{display:flex;flex-wrap:wrap;gap:10px;margin:6px 0 18px}\n  .figs figure{margin:0;width:31%;min-width:220px}\n  .figs img{width:100%;border:1px solid #ccc;border-radius:6px}\n  .figs figcaption{font-size:13px;color:#6b5a4a}\n</style>')
script = re.sub(r"var KEY='[^']*'", "var KEY='earthdef-rev12-r-1203'", tpl[tpl.index('<script>'):])
li = lambda i, tag, t, y: f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}<span class="why">{y}</span></span></label></li>'
NOTE = open(BAL + 'rev12_note.html', encoding='utf-8').read() if os.path.exists(BAL + 'rev12_note.html') else ''
ask = re.search(r'<!--ask (.*?)-->', NOTE, re.S); NOTE = re.sub(r'<!--ask .*?-->', '', NOTE, flags=re.S)
REQ = '요청 사항/12차_밸런스_Gemini_요청서.md'
INTERP = """<ol>
<li><b>스테이지 1 · 2 · 3 체력 배율을 기획서 "목표 배율"에 맞춤</b> — 기획서 표는 6차 값을 1.27 · <u>1.24 · 1.20</u> 으로 적고 1.00 · 1.11 · 1.16 을 냈는데, 실제 6차 값은 1.27 · <u>1.16 · 1.05</u> 입니다. 표 숫자를 그대로 넣으면 스테이지 2 · 3 이 6차보다 1.39 · 1.60배가 되어 기획서가 말한 1.30 · 1.40배를 넘습니다. 그래서 목표 배율(적 체력 기본 90 과 곱해 1.14 · 1.30 · 1.40배)이 되게 <b>1.00 · 1.04 · 1.01</b> 로 넣었습니다. 표 숫자로 가려면 <code>tools/rework1130_tables.py</code> STAGE_X 두 칸만 바꾸면 됩니다.</li>
<li>기획서 HTML 에 결정 칸이 없어 <b>기획서 기본값 · 추천값 그대로</b> 넣었습니다. 바꾼 규칙마다 Config 하나로 예전으로 돌아갈 수 있게 두었습니다 (아래 표 오른쪽 칸).</li>
<li><b>별은 스테이지마다</b> — 엘리트는 "그 스테이지"가 별 3개일 때만 열립니다. 엘리트를 고른 상태에서 [이전] · [다음] 은 별 3개 스테이지만 오갑니다. 엘리트에서 이겨도 별은 안 바뀝니다 (별은 보통 스테이지 기록).</li>
<li>빈 별은 같은 별 그림을 어두운 갈색(#5a4d44, 기획서 색)으로 칠했습니다. 예전 아이콘 star_on · star_off 는 보석 모양이라 쓰지 않았습니다.</li>
<li><b>전투력 토스트는 로비(전투 밖)에서만</b> — 판에서 돌아올 때 (새 터렛이 열리는 등) 오른 값은 토스트 없이 기준만 새로 잽니다 (기획서 "로비 진입 시 Sync"). 전투가 시작되면 떠 있던 토스트도 지웁니다.</li>
<li>로비 전투력 알약은 "스테이지 칸 아래 · 대장 카피 위" 중 <b>스테이지 칸 바로 아래</b>(접기 단추 밑)에 두었습니다. 칸을 접으면 같이 올라갑니다.</li>
<li><b>#12 바닥 그림은 넣지 않았습니다</b> (Antigravity 제작 대기). 그림이 오면 같은 이름으로 바꾸고 촬영만 다시 합니다.</li>
<li>AAB 는 굽지 않았습니다 (마지막 = 4번 1.0.4).</li></ol>"""
body = f"""<h1>12차 수정안 — 게임 반영 결과</h1>
<p class="note">2026-12-03 · 요청: "12차 수정안 작업 후 반영해줘" · <code>요청 사항/12차_수정안_기획서.md</code> (Antigravity, #1~#15) · Gemini 전달 = <code>{REQ}</code></p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
<div class="tip"><b>먼저 읽어 주세요 — 제 해석</b>{INTERP}</div>
<h2>확인해 주세요</h2><ul class="todo">
{li('r12-bal', '결정', '난이도 (#13 #14) 다음 단계', ask.group(1)) if ask else ''}
{li('r12-play', '확인', '직접 한 판: 대장 카피를 끝까지 끌어 보기 (묵직한지) · 돔이 맞을 때 · 충전 사격 · 바깥 칸 레이저 · 유도탄', '숫자는 기획서 값 그대로입니다. 더 묵직하게 / 가볍게는 Guardian_Move · Guardian_Smooth 두 칸.')}
{li('r12-star', '확인', '별 규칙: 체력 100% 로 깬 스테이지만 엘리트 · 엘리트에선 별 3개 스테이지만 오감', '위 해석 3 · 옛 세이브는 엘리트로 깬 곳까지 별 3 (엘리트가 갑자기 잠기지 않게).')}
{li('r12-cp', '확인', '전투력 자리 · 토스트 (로비 스테이지 칸 아래 · 장비 탭 머리 위 · 터렛 탭 기지 칸 · 화면 위쪽 토스트)', '처음 세이브 = 1,475 (기획서 표와 같음). 위치가 어색하면 말씀해 주세요.')}
</ul>
<h2>바꾼 것 (15개)</h2><div class="tablewrap"><table><tr><th>#</th><th>요청</th><th>한 것</th><th>예전으로 (Config)</th></tr>{it}</table></div>
<h2>화면</h2>{figs}
<h2>밸런스 측정 (기획서 5.2절 ①~④, 6차 → 12차)</h2>
<div class="tip">{NOTE}</div>
<div class="tablewrap">{crit}</div>
<h3>스테이지 1~20 무강화 (공식 씨앗 18판, 이긴 판)</h3>
<p class="note">시험 세이브 = 기지 · 터렛 Lv 1 · 장비 없음. 첫 카드 = Lv 2 오른 시각(초) · 20레벨 = 섞어 기준.</p>
<div class="tablewrap"><table><tr><th>St</th><th>던전</th>{''.join(f'<th>{k}</th>' for _, k in PO)}<th>섞어 남은 체력</th><th>첫 카드</th><th>20레벨</th></tr>{rows}</table></div>
<h3>③ 진행 곡선 (30일)</h3>{PROG}
<h3>레벨 · 도전 모드</h3>{modes}
<h3>④ 터렛 세기</h3><p class="note">k50 = 그 터렛을 주력으로 키운 판이 절반 이기는 적 체력 배율 (±17% 흔들림).</p><div class="tablewrap">{kt}</div>
<h2>표 · 코드</h2><ul>
<li>표: <code>tools/rework1130_tables.py</code> (REV12_CONFIG · TURRET missile · bolt · STAGE_X 1~3) → <code>tools/rev11_tables.py</code> (12차 Config 19 · 글자 6) → TableConverter.RunBatch</li>
<li>코드: BattleUI (보스바 · 체력판 · 스킬 단추 · 결과 별) · TurretUnit (이동 · 휩쓸기 · 유도탄 · 산탄 · 충전 연출) · Attacks (화면 밖 여유 · 휩쓸기 범위) · World (돔 번쩍) · Battle (피해 숫자 · 별) · Story (대화창) · SaveData (별 · 옮기기 · 저장 때 전투력) · Meta (엘리트 열림) · Lobby (별 · 엘리트 · 전투력) · GearTab · 새 Game/CombatPower.cs</li>
<li>시험: 새 <code>PlayTest.RunRev12</code> (Editor/PlayTestRev12.cs, 28줄) · 옛 엘리트 시험 3곳에 별 3 · PlayTestRework 명세 값 · 밸런스 측정 엘리트 도전도 별 3 스테이지만</li></ul>
<h2>시험</h2><p>{E(TESTS)}</p>
"""
out = os.path.join(ROOT, '12차_수정안_결과.html'); fo = open(out, 'w', encoding='utf-8'); fo.write(head + body + script); fo.close()

tb = lambda h, rs: '| ' + ' | '.join(h) + ' |\n' + '|---' * len(h) + '|\n' + ''.join('| ' + ' | '.join(str(x) for x in r) + ' |\n' for r in rs)
LS = lambda d, n: ' · '.join(f'{x:.0f}' for x in d[(n, 'mixed')]['lvT'][:8])
strip = lambda s: re.sub(r'<[^>]+>', '', s)
def progmd():
    ks = [k for k in ('aff6p_1000', 'rev12p_1000', 'rev12p_5000') if P[k]]
    if not ks: return '(측정 없음)\n'
    days = sorted(set().union(*[P[k].keys() for k in ks]))
    return tb(['날'] + [f'{k} 최고 · 기지 Lv · 터렛 Lv' for k in ks], [(d, *[f'{P[k][d]["best"]} · {P[k][d]["baseLv"]} · {P[k][d]["tLv"]:.1f}' if d in P[k] else '-' for k in ks]) for d in days])
md = f"""# 12차 밸런스 (#13 #14) 측정 결과 · 2차 보정 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-12-03 · `요청 사항/12차_수정안_기획서.md` 15개 전부 반영 뒤 기획서 5.2절 ①~④ 를 잼 · 보고서 `12차_수정안_결과.html`
- **원자료** (`Earth_Defence/Logs/Bal/`): `rework_rev12.json` (공식 18판, seed=3 probeN=18, 스테이지 1~20 x 4고르기, 무강화 시험 세이브) · `rework_rev12_god/_surv/_endless.json` · `feature_rev12.json` (k50) · `turret_rev12.json` (돌파 A/B) · `bal_rev12p_1000.json` · `bal_rev12p_5000.json` · `bal_aff6p_1000.json` (진행 30일)
- **비교 기준 (6차)**: `rework_aff6*.json` · `feature_aff6.json` · `turret_aff6.json`
- **Claude 해석 1 (중요)**: 기획서 5.2 표의 6차 STAGE_X 2 · 3 이 1.24 · 1.20 으로 적혀 있으나 실제는 1.16 · 1.05 → 표 값(1.11 · 1.16) 대신 **기획서 목표 배율(6차 대비 1.30 · 1.40배)이 되게 1.04 · 1.01** 로 넣음. 스테이지 1 = 1.00 (그대로).
- **요청**: 필요하면 2차 보정 명세 → `요청 사항/12차_밸런스_2차_적용명세.md`, 마지막 줄 `<!-- 작성 완료 -->`. Claude 는 밸런스 값을 기획서 밖으로 바꾸지 않았습니다. AAB 는 사용자 승인 전 굽지 않습니다.
- **lvT 칸**: Lv 2 · 5 · 10 · 15 · 17 · 18 · 19 · 20 에 오른 평균 시각(초, 0 = 못 오름)

## 1. 기획서 5.2절 ①~④
{tb(['측정', '6차 → 12차', '판정'], [(a, strip(b), '참고' if c is None else '합격' if c else '**확인 필요**') for a, b, c in CK])}
## 2. 스테이지 1~20 무강화 승수 (6차 → 12차, 18판) · 섞어 레벨 시각
{tb(['St', '기믹', '약점'] + [k for _, k in PO] + ['섞어 체력', '섞어 lvT (12차)'], [(n, st[n]['Gimmick'], st[n]['Weak'], *[f'{old[(n, p)]["win"]} → {new[(n, p)]["win"]}' for p, _ in PO], f'{new[(n, "mixed")]["hp"]:.0%}', LS(new, n)) for n in range(1, 21)])}
## 3. 진 판 (12차, 섞어 · 안 고름)
{tb(['St', '섞어 보스 도달 / 판', '섞어 보스 남은 체력', '섞어 진 시각', '안 고름 보스 도달', '안 고름 진 시각'], [(n, f'{new[(n, "mixed")]["reach"]}/18', f'{new[(n, "mixed")]["bossLeft"]:.0%}', new[(n, "mixed")]['loss'] or '-', f'{new[(n, "avoid")]["reach"]}/18', new[(n, "avoid")]['loss'] or '-') for n in range(1, 21)])}
## 4. 진행 곡선 30일 (하루 18판 · 광고 안 봄 · 무과금, 한 번씩)
`aff6p` = 적 체력 · 공격 기본값만 6차(62 · 42)로 둔 근사 (터렛 · St.1~3 배율은 12차).
{progmd()}
## 5. 20레벨 · 도전 모드
- 스테이지 1~20 섞어 평균 {avg(L20o):.0f} → {avg(L20):.0f}초 ({min(L20):.0f}~{max(L20):.0f})
- 1~100 표본 {len(ng)}곳 (기지 안 죽음): {avg(ago):.0f} → {avg(ag):.0f}초 · {g20}/{gn}판 달성
- 엘리트 군단 lvT: {' / '.join(f'{n}: ' + ' · '.join(f'{x:.0f}' for x in sv[(n, 'mixed')]['lvT']) for n, _ in sorted(sv))}
- 무한 모드 lvT: {' / '.join(f'{n}: ' + ' · '.join(f'{x:.0f}' for x in en[(n, 'mixed')]['lvT']) + f' (8분 Lv {en[(n, "mixed")]["lv"]:.0f})' for n, _ in sorted(en))}

## 6. 터렛 k50 · 돌파 A/B
{tb(['터렛', '6차 A / B', '12차 A / B', '돌파 A/B 차이 (6차 → 12차)'], [(NAME[t], f'{F["aff6"][t, "A"]:.2f} / {F["aff6"][t, "B"]:.2f}', f'{F["rev12"][t, "A"]:.2f} / {F["rev12"][t, "B"]:.2f}', f'{AB0[t]:.2f} → {AB[t]:.2f}') for t in T])}
## 7. 해석 (Claude)
{strip(NOTE.replace('<li>', '- ').replace('</li>', ''))}

<!-- 작성 완료 -->
"""
fo = open(os.path.join(ROOT, *REQ.split('/')), 'w', encoding='utf-8'); fo.write(md); fo.close()
print('ok', out, REQ)
