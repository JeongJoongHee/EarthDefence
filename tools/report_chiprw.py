# -*- coding: utf-8 -*-
"""12-04 회로 재산정 적용 + 장비 % 옵션 재산정 결과 문서 → 프로젝트 맨 위 `회로_장비_재산정_결과.html`

  PYTHONUTF8=1 python tools/report_chiprw.py ["<시험 한 줄>"]

- 바뀐 회로 · 장비 값 = git HEAD~ 의 표가 아니라 BASE_REV(적용 전 커밋)의 csv 와 지금 csv 를 비교
- 30일 측정이 있으면 (Logs/Bal/bal_chiprw_before_1000.json · bal_chiprw_after_1000.json) 표로 넣음
"""
import csv, io, json, os, subprocess, sys, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TB = 'Earth_Defence/Assets/Resources/Tables'
OUT = os.path.join(ROOT, '회로_장비_재산정_결과.html')
BASE_REV = 'f15d461'     # 재산정안 문서 커밋 = 적용 전
E = html.escape
TEST = sys.argv[1] if len(sys.argv) > 1 else ''


def git_csv(rev, name):
    raw = subprocess.run(['git', 'show', f'{rev}:{TB}/{name}.csv'], cwd=ROOT, capture_output=True).stdout.decode('utf-8-sig')
    return [r for r in csv.DictReader(io.StringIO(raw)) if (r.get(list(r.keys())[0]) or '').strip()]


def now_csv(name):
    with open(os.path.join(ROOT, TB, name + '.csv'), encoding='utf-8-sig') as f:
        return [r for r in csv.DictReader(f) if (r.get(list(r.keys())[0]) or '').strip()]


CFG = {r['Key'] if 'Key' in r else list(r.values())[0]: list(r.values())[1] for r in now_csv('Config')}
C = lambda k, d=0.0: float(CFG.get(k) or d)
GR = {int(r['Grade']): r for r in now_csv('Gear_Grade')}
CTOP, GTOP = int(C('Chip_Grade_Top', 5)), int(C('Gear_Grade_Top', 6))
chip0 = {r['Id']: r for r in git_csv(BASE_REV, 'Chip')}
chip1 = {r['Id']: r for r in now_csv('Chip')}
part0 = {r['Part']: r for r in git_csv(BASE_REV, 'Gear_Part')}
part1 = {r['Part']: r for r in now_csv('Gear_Part')}
PART_KO = {'weapon': '무기', 'helmet': '헬멧', 'suit': '우주복', 'shield': '방패', 'core': '코어', 'boots': '부츠', 'all': '모두'}
ST_KO = {'crit_dmg': '치명 피해 %', 'crit': '치명 %', 'cd': '공격 속도 %', 'reduce': '방어력', 'atk': '공격력', 'hp': '기지 체력'}
MATCH = {'crit_dmg': 'ch_crit_dmg', 'crit': 'ch_crit', 'cd': 'ch_cd', 'reduce': 'ch_reduce'}


def cval(mx, q):
    v = float(mx) * q / 7.0
    return round(v) if float(mx) >= 20 else round(v, 3 if float(mx) < 1 else 1)


def gval(p, i, g, lv):
    v = (float(p[f'Base{i}']) + float(p[f'Per_Lv{i}']) * (lv - 1)) * float(GR[g]['Mul'])
    if p[f'Stat{i}'] in ('atk', 'hp'):
        v *= C('Gear_Lv_Growth', 1) ** (lv - 1)
    return v


def f(v, nd=1):
    if v is None or v == '':
        return '-'
    v = float(v)
    if abs(v - round(v)) < 1e-9:
        return f'{int(round(v)):,}'
    return f'{v:,.{nd}f}'


def pk(s):
    return ' · '.join(PART_KO.get(x, x) for x in s.split(','))


# ---------- 30일 차 장비 영향 (12차 9차 무과금 30일 측정의 30일 상태: 전설 Lv 14~15) ----------
bal = json.load(open(os.path.join(ROOT, 'Earth_Defence', 'Logs', 'Bal', 'bal_rev12ip_1000.json'), encoding='utf-8'))
d30 = bal['days'][-1]
gear30 = [tuple(int(x) for x in t.split('/')) for t in d30['gear'].split()]
order = ['weapon', 'helmet', 'suit', 'shield', 'core', 'boots']


def tot(parts):
    s = {}
    for pname, (g, lv) in zip(order, gear30):
        p = parts[pname]
        for i in (1, 2):
            s[p[f'Stat{i}']] = s.get(p[f'Stat{i}'], 0) + gval(p, i, g, lv)
    return s


t0, t1 = tot(part0), tot(part1)
K = C('Reduce_K', 240)


def ex(t):
    cr = min(1, C('Crit_Rate', 0.05) + t.get('crit', 0) / 100 + 0.05)
    cm = C('Crit_Dmg', 1.5) + t.get('crit_dmg', 0) / 100
    return cr, cm, 1 + cr * (cm - 1)


cr0, cm0, ex0 = ex(t0)
cr1, cm1, ex1 = ex(t1)
dps = ex1 / ex0 * (1 + t1.get('cd', 0) / 100) / (1 + t0.get('cd', 0) / 100)
taken = (K + t0.get('reduce', 0)) / (K + t1.get('reduce', 0))

# ---------- 측정 ----------
def load_bal(label):
    p = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'Bal', f'bal_{label}.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


SEEDS = [1000, 5000]
meas = [(s, load_bal(f'chiprw_before_{s}'), load_bal(f'chiprw_after_{s}')) for s in SEEDS]

CSS = open(os.path.join(ROOT, '회로_옵션_재산정.html'), encoding='utf-8').read().split('<style>')[1].split('</style>')[0]
H = []
w = H.append
w('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">')
w('<title>회로 · 장비 옵션 재산정 적용 결과</title><style>' + CSS + '</style></head><body><main>')
w('<h1>회로 · 장비 옵션 재산정 적용 결과</h1>')
w('<p class="note">요청 = "추천대로 재산정 적용해줘 · 이 값을 기준으로 장비의 옵션도 재산정 — 전설 장비 = 영웅 회로의 벨류로" · 제안서 = <code>회로_옵션_재산정.html</code> · '
  '표 도구 <code>tools/chip_gear_rework_apply.py</code> · 이 문서 <code>tools/report_chiprw.py</code>. AAB 는 안 구움.</p>')

w('<div class="tip blue"><b>해석 (먼저 확인해 주세요)</b><ul>')
w('<li><b>"추천대로"</b> = 제안서 결정 칸 7개를 모두 추천대로: 재산정 값 적용 · 같은 회로 부위당 1개 · 공격/체력 회로 전체 값 % · 공격 증폭 전설 20% · 등급 곡선 그대로 · 새 회로 3종(대박 치명 · 체력 타격 · 카피 탄환) · 옵션 바꾸기(리롤) 안 넣음.</li>')
w(f'<li><b>"전설 장비 = 영웅 회로"</b> = 장비 <b>전설(5) 최대 레벨({GR[5]["Lv_Max"]})</b> 의 옵션 값 = 같은 옵션 <b>영웅(4) 회로</b> 값 (회로 Max x 4/7). '
  'Lv 1 과 레벨당 오름(Base : Per_Lv) 비율은 그대로 두고 둘 다 같은 배율로 줄임 → 다른 등급 · 레벨도 같은 비율로 줄어듦.</li>')
w('<li><b>맞춘 옵션 = 회로와 같은 종류인 % 옵션 4가지</b>: 무기 치명 피해 · 코어 치명 · 부츠 공격 속도 · 우주복/방패 방어력. '
  '<b>공격력 · 기지 체력(장비 주 능력치)은 그대로</b> — 장비 성장의 줄기라서 (30일 차 공격력의 77% 가 장비). 이것까지 영웅 회로(전체 공격력 +4%)에 맞추면 장비 공격력이 약 1/8 로 줄어 게임 전체를 다시 맞춰야 함 → 확인 칸 cg-main.</li>')
w('<li><b>카피 탄환</b> = 제안서의 "총알 +1 확정(전설부터)" 대신 <b>"N% 확률로 한 발 더"</b> — 회로 값은 등급마다 커져야 해서 (회로 상자는 영웅까지라 전설은 영웅 3개 합성으로만 나옴). 전설 50% · 영웅 40%. 확인 칸 cg-shot.</li>')
w('</ul></div>')

w('<div class="tip green"><b>한눈에</b><ul>')
w(f'<li>회로: 표 칸 {sum(1 for i in chip1 if i in chip0 for k in ("Stat","Max","Parts","Desc") if chip0[i][k] != chip1[i][k])}개 바꿈 · 새 회로 3종 · 규칙 2개(부위당 1개 · 전체 값 %) — 코드 = Gear.CanPut · Loadout · Combat · TurretUnit.</li>')
w('<li>장비: % 옵션 5칸(부위 5개)의 Lv 1 · 레벨당 값을 줄임. 전설 Lv 50 기준 치명 피해 81 → 40 · 치명 13.6 → 4 · 공격 속도 20 → 4 · 방어력 61/75 → 8.</li>')
w(f'<li>30일 차 무과금 장비(전설 Lv 14~15)로 셈: 장비 % 옵션이 줄어 <b>피해 x{dps:.3f}</b> (치명 {cr0*100:.0f}% x{cm0:.2f} → {cr1*100:.0f}% x{cm1:.2f} · 공속 +{t0.get("cd",0):.1f}% → +{t1.get("cd",0):.1f}%) · '
  f'<b>받는 피해 x{taken:.3f}</b> (방어력 {t0.get("reduce",0):.0f} → {t1.get("reduce",0):.0f}). 회로 평균 가치도 공격 -7% · 방어 -15% → 30일 진행이 느려질 수 있음 (아래 4절 측정).</li>')
w(f'<li>시험: {E(TEST) if TEST else "Unity 가 열려 있어 컴파일 검사만 함 (오류 0, 안드로이드 전용 AppIconSetup 3줄은 예전부터) — 오늘 「테스트는 내가 할게」 라고 하셔서 배치 시험은 안 돌림 · 돌릴 때 새 시험 = RunChipRw (8줄)"}</li>')
w('</ul></div>')

# 1. 회로
w('<h2>1. 회로 — 바뀐 값 (전설 = 지금 최고 등급)</h2>')
w('<table><tr><th>회로</th><th>부위</th><th>효과 (전설)</th><th class="num">Max</th><th class="num">영웅</th></tr>')
for cid, r1 in chip1.items():
    r0 = chip0.get(cid)
    if r0 and all(r0[k] == r1[k] for k in ('Stat', 'Max', 'Parts', 'Desc')):
        continue
    v1 = cval(r1['Max'], CTOP)
    d1 = r1['Desc'].replace('{0}', f(v1))
    if r0 is None:
        w(f'<tr><td>{E(r1["Name"])} <span class="new">새</span><br><code>{cid}</code></td><td>{pk(r1["Parts"])}</td><td><b>{E(d1)}</b></td>'
          f'<td class="num">{f(r1["Max"],2)}</td><td class="num">{f(cval(r1["Max"],4))}</td></tr>')
        continue
    d0 = r0['Desc'].replace('{0}', f(cval(r0['Max'], CTOP)))
    pt = pk(r1['Parts']) if r0['Parts'] == r1['Parts'] else f'{pk(r0["Parts"])} → <b>{pk(r1["Parts"])}</b>'
    w(f'<tr><td>{E(r1["Name"])}<br><code>{cid}</code></td><td>{pt}</td><td>{E(d0)}<br>→ <b>{E(d1)}</b></td>'
      f'<td class="num">{f(r0["Max"],2)} → <b>{f(r1["Max"],2)}</b></td><td class="num">{f(cval(r0["Max"],4))} → {f(cval(r1["Max"],4))}</td></tr>')
w('</table>')
w('<table><tr><th>규칙</th><th>어떻게</th><th>되돌리기</th></tr>')
w('<tr><td>같은 회로는 한 부위에 1개</td><td>같은 부위 다른 칸엔 못 끼움(같은 칸 바꿔 끼우기는 됨) · 옛 세이브 · 프리셋에서 겹친 것은 불러올 때 등급 높은 하나만 남기고 가방으로 · 전투 값도 하나만 셈</td><td>Config <code>Chip_One_Per_Part 0</code> (줄 없으면 1)</td></tr>')
w('<tr><td>공격 · 체력 회로 = 전체 값 %</td><td>Stat <code>atk_all</code> · <code>hp_all</code> = (기지 + 장비) 공격력 · 체력에 곱함. 장비 공격력 % (공격 증폭)는 그대로 장비 공격력에만</td><td>표 Stat 을 base_atk · base_hp 로</td></tr>')
w('<tr><td>새 회로 3종</td><td>대박 치명 = 치명 배율 대신 <code>Crit10_Mul</code>(10)배 · 체력 타격 = 적 최대 체력 % 를 더하되 원래 피해의 <code>Hit_Hp_Cap</code>(0.15)까지 · 카피 탄환 = 대장 카피가 쏠 때 확률로 한 발 더</td><td>표에서 Weight 0 (안 나옴)</td></tr>')
w('</table>')

# 2. 장비
w('<h2>2. 장비 % 옵션 — 전설 최대 레벨 = 영웅 회로</h2>')
w('<table><tr><th>부위</th><th>옵션</th><th>Lv 1 · 레벨당</th>' + ''.join(f'<th>{GR[g]["Name"]} Lv 1 → {GR[g]["Lv_Max"]}</th>' for g in range(1, GTOP + 1)) + '<th>같은 옵션 영웅 회로</th></tr>')
for pname in order:
    p0, p1 = part0[pname], part1[pname]
    for i in (1, 2):
        st = p1[f'Stat{i}']
        if st not in MATCH:
            continue
        cells = ''
        for g in range(1, GTOP + 1):
            lm = int(GR[g]['Lv_Max'])
            a0, a1 = gval(p0, i, g, 1), gval(p0, i, g, lm)
            b0, b1 = gval(p1, i, g, 1), gval(p1, i, g, lm)
            hl = ' style="background:#fdf0dc"' if g == 5 else ''
            cells += f'<td class="num"{hl}>{f(a0)} → {f(a1)}<br><b>{f(b0, 2)} → {f(b1)}</b></td>'
        chip = cval(chip1[MATCH[st]]['Max'], 4)
        w(f'<tr><td>{PART_KO[pname]}</td><td>{ST_KO[st]}</td><td>{f(p0[f"Base{i}"],2)} · {f(p0[f"Per_Lv{i}"],3)}<br><b>{f(p1[f"Base{i}"],3)} · {f(p1[f"Per_Lv{i}"],4)}</b></td>{cells}'
          f'<td class="num">{E(chip1[MATCH[st]]["Name"])} {f(chip)}</td></tr>')
w('</table><p class="note">위 = 예전 · 아래 굵게 = 지금. 주 능력치(공격력 · 기지 체력)와 헬멧의 공격력은 그대로.</p>')

# 3. 30일 차 영향
w('<h2>3. 30일 차 장비로 본 영향 (계산)</h2>')
w(f'<p class="note">12차 9차 무과금 30일 측정의 30일 차 장비 = {d30["gear"]} (등급/Lv, 무기 · 헬멧 · 우주복 · 방패 · 코어 · 부츠). 치명 확률 = 기본 {C("Crit_Rate",0.05)*100:.0f}% + 장비 + 카드 5%p 가정.</p>')
w('<table><tr><th>옵션</th><th class="num">예전 합</th><th class="num">지금 합</th></tr>')
for st in ('crit_dmg', 'crit', 'cd', 'reduce'):
    w(f'<tr><td>{ST_KO[st]}</td><td class="num">{f(t0.get(st,0))}</td><td class="num">{f(t1.get(st,0))}</td></tr>')
w(f'<tr><td><b>피해 (치명 기대값 x 공격 속도)</b></td><td class="num">1</td><td class="num"><b>x{dps:.3f}</b></td></tr>')
w(f'<tr><td><b>받는 피해 (K {K:.0f} / (K + 방어력))</b></td><td class="num">1</td><td class="num"><b>x{taken:.3f}</b></td></tr></table>')

# 4. 측정
w('<h2>4. 30일 진행 측정 (무과금 · 하루 18판 · 광고 안 봄)</h2>')
if not any(b and a for _, b, a in meas):
    w('<div class="tip gray">아직 안 잼 (Unity 가 열려 있음 · 오늘은 측정을 안 돌리기로 함). 원하시면 Unity 를 닫고 말씀해 주세요 — 같은 씨앗으로 <b>적용 전 표</b>(git f15d461 의 Chip · Gear, 겹치기 제한 끔)와 <b>지금 표</b>를 차례로 재고 이 문서를 다시 만듦.</div>')
else:
    w('<table><tr><th>씨앗</th><th>표</th><th class="num">1일</th><th class="num">7일</th><th class="num">14일</th><th class="num">30일</th><th class="num">30일 기지 Lv</th><th class="num">30일 장비</th></tr>')
    for s, b, a in meas:
        for name, d in (('적용 전', b), ('지금', a)):
            if not d:
                continue
            day = {x['day']: x for x in d['days']}
            w(f'<tr><td>{s}</td><td>{name}</td>' + ''.join(f'<td class="num">{day[k]["best"] if k in day else "-"}</td>' for k in (1, 7, 14, 30)) +
              f'<td class="num">{day[30]["baseLv"] if 30 in day else "-"}</td><td class="num">{day[30]["gear"] if 30 in day else "-"}</td></tr>')
    w('</table><p class="note">30일 측정은 회로를 고르지 않고 등급 높은 순으로 빈 칸에 끼움 (부위당 1개 규칙은 지킴). 밸런스 목표(무과금 30일 40 스테이지)에서 벗어나면 조정은 따로 정함 (Gemini 몫 · 또는 직접 요청).</p>')

# 확인 칸
w('<h2>5. 확인 · 결정</h2><div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div><ul class="todo">')
DEC = [
    ('cg-main', '결정', '장비 주 능력치(공격력 · 기지 체력)는 그대로 — 추천', '이것도 영웅 회로에 맞추려면 의견에 "주 능력치도" (게임 전체 난이도를 다시 맞춰야 함)'),
    ('cg-shot', '확인', '카피 탄환 = "N% 확률로 한 발 더" (영웅 40% · 전설 50%)', '"총알 +1 확정" 으로 하려면 의견에'),
    ('cg-bal', '결정', '30일 측정이 느려졌으면: 이대로 두고 직접 플레이 뒤 결정 (추천) · 또는 Gemini 에 보정 요청', '4절 표'),
    ('cg-play', '확인', '장비 탭에서 회로 끼우기 — 같은 회로를 같은 부위에 두 번 못 끼움 · 장비 능력치 숫자', ''),
]
for did, tag, txt, why in DEC:
    w(f'<li data-id="{did}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{E(txt)}{f"<span class=\"why\">{E(why)}</span>" if why else ""}</span></label></li>')
w('</ul>')
script = open(os.path.join(ROOT, '회로_옵션_재산정.html'), encoding='utf-8').read()
script = script[script.rfind('<script>'):script.rfind('</script>') + 9].replace('earthdef-chiprw-1204', 'earthdef-chipgear-1204')
w(script)
w('</main></body></html>')
open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(H))
print('->', OUT, f'피해 x{dps:.3f} · 받는 피해 x{taken:.3f}')
