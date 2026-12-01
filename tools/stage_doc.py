# -*- coding: utf-8 -*-
"""지금 게임 표(Resources/Tables) → 스테이지_정리.html (보스 · 중간 보스 · 일반 적 · 던전 기믹 · 스테이지 100)
사용: PYTHONUTF8=1 python tools/stage_doc.py          표가 바뀌면 다시 돌리면 됨 (체크 · 의견은 브라우저에 남음)
계산식은 Battle.Spawn · StageMul · Spawning · Gimmick.cs 를 그대로 옮긴 것 — 코드가 바뀌면 여기도 같이 고칠 것."""
import os, re, csv, html, base64, io, collections, subprocess, time
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TB = os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables')
ART = os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Art')
OUT = os.path.join(ROOT, '스테이지_정리.html')
KEY = 'earthdef-stage-1201'
E = html.escape


def rows(n): return list(csv.DictReader(open(os.path.join(TB, n + '.csv'), encoding='utf-8-sig')))


CF = {r['Key']: r['Value'] for r in rows('Config')}
C = lambda k: float(CF[k])
EN = {r['Id']: r for r in rows('Enemy')}
ST = rows('Stage')
TU = {r['Id']: r for r in rows('Turret')}
STR = {}
for r in csv.reader(open(os.path.join(TB, 'String.csv'), encoding='utf-8-sig')):
    if len(r) > 1: STR[r[0]] = r[1]
ELEM = dict(phys=('물리', '#d9c19a'), light=('빛', '#8fd6ff'), grav=('중력', '#b9a6e0'), fire=('불', '#f09a7e'), bolt=('번개', '#ffd966'))
FAM = dict(meteor='운석', bug='벌레', jelly='젤리', ship='비행선', crystal='수정')
MOVE = dict(fall='곧게 떨어짐', zigzag='좌우로 흔들림', fast='빠르게 직진', walk='천천히 직진', hover='좌우로 크게 흔들림', boss='느리게 + 크게 흔들림')
G = lambda v: f'{float(v):g}'


def big(v):
    if v >= 1e8: return f'{v / 1e8:.2f}억'
    if v >= 1e4: return f'{v / 1e4:.1f}만' if v < 1e6 else f'{v / 1e4:,.0f}만'
    return f'{v:,.0f}'


def span(ns):
    ns = sorted(ns); out = []; i = 0
    while i < len(ns):
        j = i
        while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1: j += 1
        out.append(str(ns[i]) if i == j else f'{ns[i]}~{ns[j]}' if j - i > 1 else f'{ns[i]}, {ns[j]}'); i = j + 1
    return ', '.join(out) or '-'


def pic(path, px, cache={}):
    k = (path, px)
    if k not in cache:
        im = Image.open(os.path.join(ART, path)).convert('RGBA')
        bb = im.getbbox(); im = im.crop(bb) if bb else im
        im.thumbnail((px, px), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'WEBP', quality=86)
        cache[k] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
    return cache[k]


def small(i): return f'<span class="mon m-{i}" title="{E(EN[i]["Name"])}"></span>'      # 그림은 CSS 한 번만 넣음
def chip(e, pre=''): return f'<span class="el" style="background:{ELEM[e][1]}">{pre}{ELEM[e][0]}</span>' if e in ELEM else '<span class="no">없음</span>'
def mon(i): return f'<span class="mn">{small(i)}{E(EN[i]["Name"])}</span>'


# ---------- 계산 (Battle.cs 와 같은 식) ----------
def hpmul(n): return float(ST[n - 1]['Hp_Mul']) if n <= 100 else float(ST[99]['Hp_Mul']) * C('Chapter_Over_HP') ** (-(-(n - 100) // 10))
def base_hp(n): return C('Mon_HP_Base') * C('Mon_HP_Growth') ** (n - 1) * hpmul(n) * (C('Ten_Stage_HP_Mul') if n % 10 == 0 else 1)


def base_atk(n):
    f = int(C('Chapter_Step_From')); steps = (n - f) // 10 + 1 if f > 0 and n >= f else 0
    return C('Mon_Atk_Base') * C('Mon_Atk_Growth') ** (n - 1) * C('Chapter_Step_Atk') ** steps


assert C('Early_Stage_N') <= 1 and C('Chapter_Step_HP') == 1 and C('Elite_Mode_HP') == 1 and C('Elite_Mode_Atk') == 1, '계산식 확인 필요'
RT = C('Run_Time')
ramp = lambda t: 1 + C('Run_HP_Ramp') * min(1, t / RT)
gims = lambda s: [g for g in s['Gimmick'].split(',') if g]


def boss_hp(n, i=None):
    s = ST[n - 1]; i = i or s['Boss']
    return base_hp(n) * float(EN[i]['Hp_Mul']) * ramp(C('Boss_Time')) * C('Boss_HP_Mul') * (C('Gim_Titan_Boss_HP') if 'titan_boss' in gims(s) else 1)


def elite_hp(n):
    s = ST[n - 1]; t = C('Gim_Titan_T1') if 'titan_boss' in gims(s) else C('Mid_Boss_Time')
    return base_hp(n) * float(EN[s['Elite']]['Hp_Mul']) * ramp(t) * C('Elite_HP_Mul')


def swarm_n(s):
    k = 1
    if 'meteor_rush' in gims(s): k *= C('Gim_Rush_Swarm')
    if 'hyper_rush' in gims(s): k *= C('Gim_Hyper_Swarm')
    return round(C('Swarm_Size') * k)


win_gold = lambda n: int((C('Win_Gold_Base') + C('Win_Gold_Per_Stage') * (n - 1)) * C('Win_Gold_Growth') ** (n - 1))
shards = lambda n: int(C('Win_Shards') + C('Win_Shards_Per_Stage') * (n - 1))

USE = collections.defaultdict(lambda: collections.defaultdict(list))
for s in ST:
    n = int(s['Stage'])
    for i in s['Enemies'].split(','): USE[i]['적'].append(n)
    USE[s['Swarm']]['무리'].append(n); USE[s['Elite']]['중간 보스'].append(n); USE[s['Boss']]['보스'].append(n)
KIDS = collections.defaultdict(list)      # 다른 적이 만들어 내는 것
for i, r in EN.items():
    if r['Split']: KIDS[r['Split']].append(f'{r["Name"]} 처치 때 {r["Split_N"]}마리')
    if r['Summon']: KIDS[r['Summon']].append(f'{r["Name"]}의 부하')


def traits(r):
    """적 하나의 특징 줄들"""
    o = []; T = dict((x.split(':') + ['1'])[:2] for x in r['Trait'].split(',') if x)
    bigk = r['Rank'] in ('elite', 'boss'); gap = C('Boss_Summon_Gap') * (1.6 if r['Rank'] == 'elite' else 1)
    if r['Crash'] == '1':
        k = C('Crash_Mul') * float(T.get('crash', 1)); o.append(f'방어막에 부딪쳐 터짐 (공격력 x{k:g} 한 번)')
    if float(r['Armor']) > 0: o.append(f'장갑 {float(r["Armor"]) * 100:g}% (받는 피해 감소)')
    if r['Split']: o.append(f'처치하면 {EN[r["Split"]]["Name"]} {r["Split_N"]}마리로 갈라짐')
    if r['Summon'] and bigk: o.append(f'{gap:g}초마다 {EN[r["Summon"]]["Name"]} 2마리 부름')
    if 'regen' in T: o.append(f'1초마다 체력 {float(T["regen"]):g}% 회복 (화상 중엔 멈춤)')
    if 'shield' in T: o.append(f'{G(C("Gim_Shield_Gap"))}초마다 최대 체력 {G(C("Gim_Shield_Pct"))}% 보호막')
    if 'aura' in T: o.append(f'둘레 {G(C("Gim_Shield_Aura"))}칸 적에게도 보호막 (보스 빼고)')
    if 'blink' in T: o.append(f'{G(C("Gim_Blink_Gap"))}초마다 앞으로 {G(C("Gim_Blink_Dist"))}칸 순간이동')
    if 'dodge' in T: o.append(f'직선 탄 {float(T["dodge"]) * 100:g}% 회피')
    if 'phase' in T: o.append('「광학 점멸 함대」 던전에서는 순간이동 + 회피 ' + f'{C("Gim_Dodge") * 100:g}%')
    if 'chill' in T: o.append(f'방어막에 닿으면 가장 가까운 터렛 재장전 +{G(C("Enemy_Chill_Sec"))}초 (한 마리에 한 번)')
    if 'ranged' in T: o.append(f'방어막 {G(C("Ranged_Dist"))}칸 앞에 멈춰 {C("Enemy_Hit_Interval") / float(T["ranged"]):.1f}초마다 사격')
    if 'dash' in T: o.append(f'{G(C("Dash_Gap"))}초마다 {G(C("Dash_Time"))}초 동안 속도 x{G(C("Dash_Speed"))} 돌진')
    unknown = set(T) - {'crash', 'regen', 'shield', 'aura', 'blink', 'dodge', 'phase', 'chill', 'ranged', 'dash'}
    assert not unknown, unknown
    return o


def where(i):
    u = USE[i]; o = []
    for k in ('적', '무리', '중간 보스', '보스'):
        if u[k]: o.append(f'<b>{k}</b> {span(u[k])}')
    if KIDS[i]: o.append('<small>' + E(' · '.join(KIDS[i])) + '</small>')
    return '<br>'.join(o) or '<span class="no">안 나옴</span>'


# ---------- 보스 · 중간 보스 카드 ----------
def card(i, px):
    r = EN[i]; boss = r['Rank'] == 'boss'; u = USE[i]['보스' if boss else '중간 보스']
    li = ''.join(f'<li>{E(t)}</li>' for t in traits(r)) or '<li class="no">고유 능력 없음</li>'
    f = min(u); l = max(u); hp = (lambda n: boss_hp(n, i)) if boss else elite_hp
    mul = C('Boss_Atk_Mul') if boss else C('Elite_Atk_Mul')
    at = lambda n: base_atk(n) * float(r['Atk_Mul']) * mul

    extra = f' → St.{l} <b>{big(hp(l))}</b>' if l != f else ''
    extra2 = f' → St.{l} <b>{big(at(l))}</b>' if l != f else ''

    return f'''<div class="mcard"><div class="pic"><img src="{pic(f'Enemy/{r["Art"]}.png', px)}" alt="{E(r['Name'])}"></div>
<div class="inf"><h3>{E(r['Name'])} <small>{FAM[r['Family']]} · <code>{i}</code></small></h3>
<p>고유 약점 {chip(r['Weak'])} 고유 저항 {chip(r['Resist'])}</p>
<p class="kv">체력 배율 <b>x{G(r['Hp_Mul'])}</b> · 속도 <b>{G(r['Speed'])}</b> · 경험치 <b>{r['Exp']}</b> · {MOVE[r['Move']]}</p>
<ul>{li}</ul>
<p class="kv">실제 체력 St.{f} <b>{big(hp(f))}</b>{extra}<br>공격력 {'(부딪칠 때 곱하기 전) ' if r['Crash'] == '1' else '(한 번) '}St.{f} <b>{big(at(f))}</b>{extra2}</p>
<p class="kv"><b>나오는 곳 ({len(u)}곳)</b> {span(u)}</p></div></div>'''


B = [i for i, r in EN.items() if r['Rank'] == 'boss']; L = [i for i, r in EN.items() if r['Rank'] == 'elite']; N = [i for i, r in EN.items() if r['Rank'] == 'normal']
bosses = ''.join(card(i, 200) for i in B); elites = ''.join(card(i, 150) for i in L)
norm = ''
for fam in FAM:
    for i in [x for x in N if EN[x]['Family'] == fam]:
        r = EN[i]
        norm += f'''<tr><td class="mpic"><img src="{pic(f'Enemy/{r["Art"]}.png', 84)}" alt=""></td><td><b>{E(r['Name'])}</b><br><small>{FAM[fam]} · <code>{i}</code></small></td>
<td class="num">x{G(r['Hp_Mul'])}</td><td class="num">x{G(r['Atk_Mul'])}</td><td class="num">{G(r['Speed'])}</td><td class="num">{r['Exp']}</td><td>{MOVE[r['Move']]}</td><td>{chip(r['Weak'])}</td><td>{chip(r['Resist'])}</td>
<td>{'<br>'.join(E(t) for t in traits(r)) or '<span class="no">-</span>'}</td><td class="wh">{where(i)}</td></tr>'''

# ---------- 던전 기믹 ----------
gimst = collections.defaultdict(list)
for s in ST:
    for g in gims(s): gimst[g].append(int(s['Stage']))
pct = lambda k: f'{C(k) * 100:g}%'
GD = dict(
    meteor_rush=[f'운석 속도 x{G(C("Gim_Rush_Speed"))}', f'운석 충돌 피해 x{G(C("Crash_Mul"))} → x{G(C("Crash_Mul") * C("Gim_Rush_Crash"))}', f'웨이브 무리 {G(C("Swarm_Size"))} → {round(C("Swarm_Size") * C("Gim_Rush_Swarm"))}마리'],
    regen_swarm=[f'일반 적 1초마다 체력 {G(C("Gim_Regen"))}% 회복', f'중간 보스 · 보스는 {G(C("Gim_Regen_Big"))}% 회복', f'공략: 화상 중이면 회복이 멈추고 받는 피해 +{G(C("Gim_Regen_Burn"))}%'],
    hyper_rush=[f'모든 적 속도 x{G(C("Gim_Hyper_Speed"))}', f'웨이브 무리 {G(C("Swarm_Size"))} → {round(C("Swarm_Size") * C("Gim_Hyper_Swarm"))}마리', f'공략: 둔화 {pct("Gim_Hyper_Slow")} 이상이면 받는 피해 +{G(C("Gim_Hyper_Amp"))}%'],
    shield_wall=[f'중간 보스 · 보스도 {G(C("Gim_Shield_Gap"))}초마다 최대 체력 {G(C("Gim_Shield_Pct"))}% 보호막', '보호막 위성은 원래 능력대로 둘레에 나눠 줌', f'공략: 번개 · 마비 · 빙결에 맞으면 깨지고 {G(C("Gim_Shield_Stop"))}초 동안 안 생김 (번개로 깬 한 방은 피해 +{pct("Bolt_Shield_Bonus")})'],
    split_flood=[f'갈라지는 적이 +{G(C("Gim_Split_Add"))}마리 더 갈라짐', f'갈라지지 않는 일반 적도 {pct("Gim_Split_Chance")} 로 꼬마 젤리가 나옴', f'공략: 둔화 {pct("Gim_Split_Slow")} 이상인 적은 받는 피해 +{G(C("Gim_Split_Slow_Amp"))}% · 더 갈라지지 않음'],
    heavy_armor=[f'모든 적 장갑 +{C("Gim_Armor_Add") * 100:g}% (최대 {C("Gim_Armor_Max") * 100:g}%)', f'공략: 찌릿 코일에 맞으면 {G(C("Armor_Weaken_Sec"))}초 동안 장갑 x{G(C("Armor_Weaken_Mul"))} · 장갑 무시 · 장갑 분쇄 카드'],
    titan_boss=[f'중간 보스가 {G(C("Gim_Titan_T1"))} · {G(C("Gim_Titan_T2"))} · {G(C("Gim_Titan_T3"))}초에 모두 3번', f'보스 체력 x{G(C("Gim_Titan_Boss_HP"))}', f'일반 적은 x{G(C("Gim_Titan_Spawn"))} 만큼만 나옴', '중간 보스 · 보스는 밀리거나 끌려가지 않음'],
    phase_blink=[f'위상 적(비행접시 · 정찰 드론 · 거울 프리즘 · 점멸 반딧불)이 {G(C("Gim_Blink_Gap"))}초마다 {G(C("Gim_Blink_Dist"))}칸 순간이동', f'그 적들은 직선 탄 {pct("Gim_Dodge")} 회피', '공략: 유도탄 · 빔 · 벌 · 장판은 안 빗나감'])
assert {i for i, r in EN.items() if 'phase' in r['Trait'].split(',')} == {'ufo', 'sdrone', 'mirror_cube', 'blink_bug'}
assert set(gimst) == set(GD), set(gimst) ^ set(GD)
gim = ''.join(f'''<div class="gcard"><h3>{E(STR['gim_' + g])} <small><code>{g}</code> · {len(gimst[g])}곳</small></h3><p class="say">{E(STR['gimd_' + g])}</p><ul>{''.join(f'<li>{E(x)}</li>' for x in v)}</ul><p class="kv"><b>스테이지</b> {span(gimst[g])}</p></div>''' for g, v in GD.items())

# ---------- 스테이지 표 ----------
CH = {1: '기본 하늘 + 달토끼', 2: '보라 하늘 + 달토끼', 3: '새 하늘 + 하늘 행성', 4: '새 하늘 + 하늘 행성', 5: '새 하늘 + 하늘 행성'}
stg = ''
for ch in range(1, 6):
    a, b = (ch - 1) * 20 + 1, ch * 20
    bs = collections.Counter(s['Boss'] for s in ST[a - 1:b])
    sky = 'Bg/sky.png' if ch == 1 else f'Bg/sky_ch{ch}.png'
    stg += f'<details class="chap" {"open" if ch == 1 else ""}><summary><img src="{pic(sky, 60)}" alt=""><span><b>챕터 {ch} · 스테이지 {a}~{b}</b><br><small>{CH[ch]} · 보스 {" · ".join(f"{EN[k]["Name"]} {v}" for k, v in bs.most_common())}</small></span></summary>'
    stg += '<div class="tablewrap"><table class="st"><thead><tr><th>번호</th><th>이름 · 던전 기믹</th><th>약점 / 저항</th><th>나오는 적</th><th>무리</th><th>중간 보스</th><th>보스</th><th>추천 터렛</th><th>체력 배율</th><th>일반 적 체력<br><small>시작 → 3분 30초</small></th><th>중간 보스 체력</th><th>보스 체력</th><th>공격력</th><th>승리 골드 / 조각</th></tr></thead><tbody>'
    for s in ST[a - 1:b]:
        n = int(s['Stage']); q = base_hp(n); key = ' '.join([s['Name']] + [STR['gim_' + g] for g in gims(s)] + [EN[i]['Name'] for i in s['Enemies'].split(',') + [s['Swarm'], s['Elite'], s['Boss']]])
        un = [t['Name'] for t in TU.values() if t['Enabled'] == '1' and int(float(t['Unlock'] or 0)) == n]
        stg += f'''<tr data-k="{E(key)}" data-w="{s['Weak']}" data-g="{s['Gimmick']}" data-b="{s['Boss']}"{' class="ten"' if n % 10 == 0 else ''}><td class="no2">{n}</td><td><b>{E(s['Name'])}</b><br>{''.join(f'<span class="gm">{E(STR["gim_" + g])}</span>' for g in gims(s))}{f'<br><small>깨면 열림: {E(", ".join(un))}</small>' if un else ''}</td>
<td>{chip(s['Weak'], '약점 ')}<br>{chip(s['Resist'], '저항 ')}</td><td class="ms">{''.join(mon(i) for i in s['Enemies'].split(','))}</td><td class="ms">{mon(s['Swarm'])}<small>x{swarm_n(s)}</small></td><td class="ms">{mon(s['Elite'])}{'<small>x3번</small>' if 'titan_boss' in gims(s) else ''}</td><td class="ms">{mon(s['Boss'])}</td>
<td class="nw">{'<br>'.join(E(TU[t]['Name']) for t in s['Counter'].split(',') if t)}</td><td class="num">{G(s['Hp_Mul'])}</td><td class="num">{big(q)}<br>→ {big(q * ramp(C('Boss_Time')))}</td><td class="num">{big(elite_hp(n))}</td><td class="num">{big(boss_hp(n))}</td><td class="num">{big(base_atk(n))}</td><td class="num">{big(win_gold(n))}<br>{shards(n)}</td></tr>'''
    stg += '</tbody></table></div></details>'

# ---------- 눈에 띈 점 (표에서 자동으로 찾음) ----------
bad = []; same = collections.defaultdict(list)
for s in ST:
    same[s['Name']].append(int(s['Stage']))
    x = [TU[t]['Name'] for t in s['Counter'].split(',') if t and TU[t]['Elem'] == s['Resist']]
    if x: bad.append((int(s['Stage']), s['Resist'], x))
bl = collections.defaultdict(list)
for n, e, x in bad: bl[(e, ', '.join(x))].append(n)
badtxt = ' · '.join(f'St.{span(v)} = {t} ({ELEM[e][0]} 저항)' for (e, t), v in bl.items()) or '없음'
dup = ' · '.join(f'{k} = {span(v)}' for k, v in same.items() if len(v) > 1) or '없음'
down = [n for n in range(2, 101) if base_hp(n) < base_hp(n - 1)]
once = lambda i: span(USE[i]['중간 보스'])
weakown = [n for s in ST for n in [int(s['Stage'])] if EN[s['Boss']]['Weak'] != s['Weak']]
resown = [int(s['Stage']) for s in ST if EN[s['Boss']]['Resist'] and EN[s['Boss']]['Resist'] == s['Weak']]
commit = subprocess.run(['git', 'log', '-1', '--format=%h %ad', '--date=format:%Y-%m-%d %H:%M', '--', 'Earth_Defence/Table'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
NOW = time.strftime('%Y-%m-%d %H:%M')
# 지금 표가 마지막 커밋과 다르면 (다른 세션이 값을 맞추는 중) 바뀐 값을 적어 둠
def head_rows(n):
    t = subprocess.run(['git', 'show', f'HEAD:Earth_Defence/Assets/Resources/Tables/{n}.csv'], cwd=ROOT, capture_output=True).stdout.decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(t, newline='')))


RND = max(int(x) for r in rows('Config') for x in re.findall(r'(\d+)차 (?:보정|직접 조정)', r['Note'] or ''))
wip = []
for o, w in zip(head_rows('Stage'), ST):
    d = [f'{k} {o[k]} → {w[k]}' for k in ('Enemies', 'Swarm', 'Elite', 'Boss', 'Weak', 'Resist', 'Gimmick', 'Counter') if o[k] != w[k]]
    if o['Hp_Mul'] != w['Hp_Mul']: d.append(f'체력 배율 {G(o["Hp_Mul"])} → {G(w["Hp_Mul"])}')
    if d: wip.append(f'스테이지 {w["Stage"]}: ' + ' · '.join(d))
for o in head_rows('Enemy'):
    w = EN[o['Id']]; d = [f'{k} {o[k]} → {w[k]}' for k in ('Hp_Mul', 'Atk_Mul', 'Speed', 'Armor', 'Weak', 'Resist', 'Trait') if o[k] != w[k]]
    if d: wip.append(w['Name'] + ': ' + ' · '.join(d))
for o in head_rows('Config'):
    if re.match('Gim_|Mon_|Boss_|Elite_|Spawn_|Swarm|Crash|Run_HP|Weak_Mul|Resist_Mul|Non_Weak|Guardian_M|Ten_|Chapter_|Endless_|Survival_', o['Key']) and o['Value'] != CF.get(o['Key']): wip.append(f'{o["Key"]} {o["Value"]} → {CF.get(o["Key"])}')
todo = lambda i, tag, t, why='': f'<li data-id="{i}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{t}' + (f'<span class="why">{why}</span>' if why else '') + '</span></label></li>'
notes = ''
notes += todo('sd-counter', '표 확인', f'추천 터렛인데 그 스테이지 <b>저항</b> 속성인 곳이 {len(bad)}개 있습니다: {badtxt}', f'이런 터렛은 피해가 x{G(C("Resist_Mul"))} 입니다. 두 기믹을 겹치는 81 이후에 둘째 기믹의 추천 터렛을 더한 것이 원인으로 보입니다.') if bad else ''
notes += todo('sd-hp', '표 확인', f'일반 적 체력이 바로 앞 스테이지보다 낮은 곳: {span(down)}', '10의 배수 관문 바로 뒤이거나, 스테이지 체력 배율을 따로 낮춘 곳입니다.') if down else ''
notes += todo('sd-name', '표 확인', f'이름이 똑같은 스테이지: {dup}') if dup != '없음' else ''
notes += todo('sd-elite', '표 확인', f'왕나방은 스테이지 {once("moth_king")}, 모선은 {once("mother")} 에만 나옵니다 (스테이지 21 뒤로는 안 나옴)')
notes += todo('sd-mode', '코드 확인', '무한 모드 보스는 떠돌이 행성 · 젤리 여왕 둘뿐이고, 엘리트 군단은 큰 소행성 · 왕나방 · 강철 딱정벌레 · 모선 4종뿐입니다 (새 보스 · 새 중간 보스는 안 나옴)')
notes += todo('sd-own', '규칙 확인', f'스테이지에 약점이 있으면 보스의 고유 약점은 안 먹힙니다 — 보스 고유 약점과 스테이지 약점이 다른 곳 {len(weakown)}개. 반대로 보스 고유 저항이 스테이지 약점과 같아도 약점이 이깁니다 ({len(resown)}곳)', '8차 보정에서 정한 규칙입니다. 보스 카드의 "고유 약점"은 무한 모드 · 엘리트 군단 · 시험장에서만 쓰입니다.')
notes += todo('sd-note', '의견', '따로 하실 말씀')

gopts = ''.join(f'<option value="{g}">{E(STR["gim_" + g])}</option>' for g in GD)
bopts = ''.join(f'<option value="{b}">{E(EN[b]["Name"])}</option>' for b in B)
wopts = ''.join(f'<option value="{e}">{v[0]}</option>' for e, v in ELEM.items())

tpl = open(os.path.join(ROOT, '탈것_이동효과_결과.html'), encoding='utf-8').read()
head = re.sub(r'<title>.*?</title>', '<title>스테이지 정리 (보스 · 스테이지 · 몬스터)</title>', tpl[:tpl.index('<h1>')])
css = '''  main{max-width:1500px} .el{display:inline-block;border-radius:6px;padding:0 7px;font-size:12.5px;font-weight:bold;color:#3b281c;white-space:nowrap;margin:1px 0} .no{color:#8d7d6e}
  .cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(430px,1fr));gap:14px} .mcard,.gcard{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;font-size:14.5px}
  .mcard{display:flex;gap:16px} .mcard .pic{flex:0 0 130px;display:flex;align-items:flex-start;justify-content:center} .mcard .pic img{max-width:130px;max-height:150px} .mcard .inf{flex:1;min-width:0}
  .mcard h3,.gcard h3{margin:0 0 4px} .mcard h3 small,.gcard h3 small{font-size:12.5px;color:var(--soft);font-weight:normal} .mcard p,.gcard p{margin:4px 0} .mcard ul,.gcard ul{margin:6px 0;padding-left:19px}
  .say{color:var(--soft)} .mon{display:inline-block;width:26px;height:26px;background:center/contain no-repeat;vertical-align:middle;margin-right:4px;flex:none}
  .mn{display:flex;align-items:center;white-space:nowrap;font-size:13px} .ms small{color:var(--soft)} td.num{white-space:nowrap;text-align:right;font-variant-numeric:tabular-nums} td.no2{font-weight:bold;font-size:16px;text-align:center}
  .gm{display:inline-block;background:#f3e8f8;color:#6b3580;border-radius:6px;padding:0 7px;font-size:12.5px;font-weight:bold;margin:2px 4px 0 0} tr.ten td{background:#fdf6e6} .nw{white-space:nowrap} .wh{min-width:190px;font-size:13px} .mpic{text-align:center} .mpic img{max-width:56px;max-height:56px}
  table td small,.ms small{color:var(--soft)} .tablewrap{overflow-x:auto} table.st td{vertical-align:middle} details.chap{background:var(--card);border:1px solid var(--line);border-radius:12px;margin:10px 0;padding:4px 12px} details.chap summary{cursor:pointer;padding:8px 2px;display:flex;gap:12px;align-items:center} details.chap summary img{width:40px;height:52px;object-fit:cover;border-radius:8px} details.chap summary small{color:var(--soft)}
  .nums{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0} .nums div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:8px 18px;text-align:center;font-size:14px} .nums b{display:block;font-size:23px}
  .toc a{display:inline-block;margin:2px 12px 2px 0;color:var(--blue)} .flt{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0;align-items:center} .flt select,.flt input{font:14px inherit;padding:5px 8px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--ink)}
  @media(max-width:560px){.cards{grid-template-columns:1fr}.mcard{flex-direction:column}}
'''
css += ''.join(f'  .m-{i}{{background-image:url({pic("Enemy/" + EN[i]["Art"] + ".png", 52)})}}\n' for i in EN if any(USE[i].values()))
head = head.replace('</style>', css + '</style>')
script = re.sub(r"var KEY='[^']*'", f"var KEY='{KEY}'", tpl[tpl.index('<script>'):])
script = script.replace('</body>', '''<script>
(function(){var q=document.getElementById('fq'),w=document.getElementById('fw'),g=document.getElementById('fg'),b=document.getElementById('fb'),o=document.getElementById('fn'),ch=[].slice.call(document.querySelectorAll('details.chap'));
function run(){var t=q.value.trim(),on=t||w.value||g.value||b.value,c=0;ch.forEach(function(d){var k=0;d.querySelectorAll('tbody tr').forEach(function(r){var m=/^\\d+$/.test(t)?r.cells[0].textContent===t:(!t||r.dataset.k.indexOf(t)>=0);
m=m&&(!w.value||r.dataset.w===w.value)&&(!g.value||r.dataset.g.split(',').indexOf(g.value)>=0)&&(!b.value||r.dataset.b===b.value);r.style.display=m?'':'none';if(m)k++;});c+=k;d.style.display=on&&!k?'none':'';if(on&&k)d.open=true;});o.textContent=on?c+'개':'';}
[q,w,g,b].forEach(function(x){x.addEventListener('input',run)});})();
</script></body>''')
assert 'id=\'fq\'' not in script and "getElementById('fq')" in script

body = f'''<h1>스테이지 정리 — 보스 · 스테이지 · 몬스터</h1>
<p class="note">{NOW} · 지금 게임에 들어 있는 표(Stage · Enemy · Config)와 전투 코드 그대로 · 밸런스 {RND}차 값까지 · 표 마지막 커밋 {commit} · 다시 뽑기 <code>PYTHONUTF8=1 python tools/stage_doc.py</code></p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>
{f'<div class="tip red"><b>값이 아직 움직이는 중입니다.</b> 다른 세션이 밸런스 {RND}차 값을 넣고 시험하고 있어서(커밋 전), 아래 숫자는 이 문서를 뽑은 {NOW} 순간의 값입니다. 확정되면 다시 뽑으면 됩니다.<details><summary>마지막 커밋과 다른 값 {len(wip)}개</summary><ul>{"".join(f"<li>{E(x)}</li>" for x in wip)}</ul></details></div>' if wip else ''}
<div class="nums"><div><b>{len(ST)}</b>스테이지</div><div><b>5</b>챕터 (20개씩)</div><div><b>{len(GD)}</b>던전 기믹</div><div><b>{len(B)}</b>보스</div><div><b>{len(L)}</b>중간 보스</div><div><b>{len(N)}</b>일반 적</div><div><b>{len(EN)}</b>몬스터 합계</div></div>
<p class="toc"><a href="#a1">1 한 판의 흐름</a><a href="#a2">2 상성 규칙</a><a href="#a3">3 던전 기믹</a><a href="#a4">4 보스</a><a href="#a5">5 중간 보스</a><a href="#a6">6 일반 적</a><a href="#a7">7 스테이지 1~100</a><a href="#a8">8 다른 모드</a><a href="#a9">9 눈에 띈 점 · 의견</a></p>

<h2 id="a1">1. 한 판의 흐름</h2>
<div class="tablewrap"><table><tr><th>시각</th><th>일어나는 일</th></tr>
<tr><td>0초</td><td>대장 카피 혼자 시작 · 적이 1초에 {G(C('Spawn_Rate_Start'))}마리 → 4분에 {G(C('Spawn_Rate_End'))}마리까지 서서히 늘어남 (스테이지마다 +{G(C('Spawn_Rate_Per_Stage'))}) · 화면 최대 {G(C('Max_Alive'))}마리</td></tr>
<tr><td>{G(C('Wave_Len'))}초마다</td><td>무리 {G(C('Swarm_Size'))}마리가 한 곳에서 한꺼번에 (기믹에 따라 더 많음)</td></tr>
<tr><td>2분</td><td>중간 보스 1마리 (거대 괴수 강림은 {G(C('Gim_Titan_T1'))} · {G(C('Gim_Titan_T2'))} · {G(C('Gim_Titan_T3'))}초) → 잡으면 카드 1장 더</td></tr>
<tr><td>3분 30초</td><td>보스 등장 · 일반 적은 절반만 나옴 → <b>보스를 잡으면 승리</b></td></tr>
<tr><td>보스 체력 {C('Boss_Rage_At') * 100:g}%</td><td>화남: 부하 {G(C('Boss_Rage_Summon'))}마리를 한꺼번에 부르고 {G(C('Boss_Rage_Time'))}초 동안 속도 x{G(C('Boss_Rage_Speed'))} (모든 보스 공통 · 부하가 정해지지 않은 보스는 돌멩이 운석)</td></tr></table></div>
<ul><li><b>체력</b> = {G(C('Mon_HP_Base'))} x {G(C('Mon_HP_Growth'))}<sup>(스테이지-1)</sup> x 스테이지 체력 배율 x 적 체력 배율 x (10의 배수면 {G(C('Ten_Stage_HP_Mul'))}) x 시간 배율(시작 1 → 4분 {G(1 + C('Run_HP_Ramp'))}) — 중간 보스 x{G(C('Elite_HP_Mul'))} · 보스 x{G(C('Boss_HP_Mul'))}</li>
<li><b>공격력</b> = {G(C('Mon_Atk_Base'))} x {G(C('Mon_Atk_Growth'))}<sup>(스테이지-1)</sup> x 적 공격 배율 x (20부터 10 스테이지마다 {G(C('Chapter_Step_Atk'))}) — 중간 보스 x{G(C('Elite_Atk_Mul'))} · 보스 x{G(C('Boss_Atk_Mul'))}</li>
<li>방어막에 닿은 적은 {G(C('Enemy_Hit_Interval'))}초마다 때리고, 운석은 부딪쳐 공격력 x{G(C('Crash_Mul'))} 을 한 번 주고 사라집니다.</li>
<li>크기는 중간 보스 x{G(C('Elite_Size_Mul'))} · 보스 x{G(C('Boss_Size_Mul'))}. 보스는 마비되거나 밀리지 않습니다 (돔 얼음 파동의 빙결만 걸림). 중간 보스는 30%만 밀립니다.</li></ul>

<h2 id="a2">2. 상성 규칙</h2>
<div class="tablewrap"><table><tr><th>터렛 속성이</th><th>피해</th></tr>
<tr><td>스테이지 약점</td><td><b>x{G(C('Weak_Mul'))}</b> — 보스까지 모든 적에게. 적의 고유 저항보다 먼저</td></tr>
<tr><td>스테이지 저항 또는 적의 고유 저항</td><td><b>x{G(C('Resist_Mul'))}</b></td></tr>
<tr><td>그 밖의 속성</td><td><b>x{G(C('Non_Weak_Mul'))}</b></td></tr>
<tr><td>대장 카피 (물리)</td><td>위 값을 x{G(C('Guardian_Min_Aff'))} ~ x{G(C('Guardian_Max_Aff'))} 사이로 맞춤</td></tr></table></div>
<p class="note">적의 "고유 약점"은 스테이지 약점이 없는 무한 모드 · 엘리트 군단 · 시험장에서만 쓰입니다 (거기서는 그 밖의 속성 x1). 첫 레벨업 카드 3장 중 1장은 그 스테이지 약점 속성이거나 추천인 터렛입니다.</p>

<h2 id="a3">3. 던전 기믹 {len(GD)}종</h2><p class="note">보통 · 엘리트 난이도 스테이지에서만 켜집니다. 스테이지 81부터는 두 개가 겹치는 곳이 있습니다. 회색 글 = 게임 화면에 나오는 안내.</p><div class="cards">{gim}</div>
<h2 id="a4">4. 보스 {len(B)}종</h2><p class="note">실제 체력은 나오는 순간(3분 30초) 값, 거대 괴수 강림이면 x{G(C('Gim_Titan_Boss_HP'))} 포함. 두 값은 처음 · 마지막으로 나오는 스테이지입니다.</p><div class="cards">{bosses}</div>
<h2 id="a5">5. 중간 보스 {len(L)}종</h2><p class="note">실제 체력은 첫 등장 순간(2분, 거대 괴수 강림은 1분) 값입니다.</p><div class="cards">{elites}</div>
<h2 id="a6">6. 일반 적 {len(N)}종</h2><p class="note">체력 · 공격은 스테이지 기본값에 곱하는 배율입니다 (기본값은 7번 표의 "일반 적 체력" · "공격력"). 나오는 곳: 적 = 계속 섞여 나옴, 무리 = 30초마다.</p>
<div class="tablewrap"><table><tr><th></th><th>이름</th><th>체력</th><th>공격</th><th>속도</th><th>경험치</th><th>움직임</th><th>고유 약점</th><th>고유 저항</th><th>특징</th><th>나오는 곳</th></tr>{norm}</table></div>
<h2 id="a7">7. 스테이지 1~100</h2><p class="note">일반 적 체력 · 공격력 = 배율 x1 인 적 기준. 노란 줄 = 10의 배수 관문. 승리 골드는 처치 골드를 뺀 값이고, 처음 깨면 골드 · 조각 x{G(C('First_Clear_Mul'))}.</p>
<div class="flt"><input id="fq" placeholder="번호 · 이름 · 적 이름 찾기"><select id="fw"><option value="">약점 모두</option>{wopts}</select><select id="fg"><option value="">기믹 모두</option>{gopts}</select><select id="fb"><option value="">보스 모두</option>{bopts}</select><span id="fn"></span></div>{stg}
<h2 id="a8">8. 다른 모드</h2>
<div class="tablewrap"><table><tr><th>모드</th><th>적</th><th>중간 보스 · 보스</th><th>난이도</th></tr>
<tr><td><b>엘리트 난이도</b><br><small>그 스테이지를 깨면 열림</small></td><td>같은 스테이지 구성 · 기믹 · 약점, 나오는 수 x{G(C('Elite_Mode_Spawn'))}</td><td>같음</td><td>체력 · 공격력이 <b>{G(C('Elite_Mode_Offset'))} 스테이지 뒤</b> 값 (엘리트 5 = 보통 15). 엘리트 91~100 은 표가 끝나서 스테이지 100의 체력 배율 x{G(C('Chapter_Over_HP'))} 을 씀. 골드 · 조각 x{G(C('Elite_Mode_Reward'))}</td></tr>
<tr><td><b>무한 모드</b><br><small>하루 {G(C('Endless_Tickets'))}번</small></td><td>깬 최고 스테이지의 적 · 기믹과 스테이지 약점은 안 씀</td><td>{G(C('Endless_Boss_Gap') / 2)}초부터 {G(C('Endless_Boss_Gap'))}초마다 그 스테이지 중간 보스 · {G(C('Endless_Boss_Gap'))}초마다 떠돌이 행성 또는 젤리 여왕</td><td>처음 체력 x{G(C('Endless_Start_Mul'))} → 1분마다 체력 x{G(C('Endless_Growth'))} · 공격력 x{G(C('Endless_Atk_Growth'))}</td></tr>
<tr><td><b>엘리트 군단</b><br><small>하루 {G(C('Survival_Tickets'))}번</small></td><td>깬 최고 스테이지의 적 · 기믹과 스테이지 약점은 안 씀</td><td>8초부터 {G(C('Survival_Elite_Gap'))}초마다 큰 소행성 · 왕나방 · 강철 딱정벌레 · 모선 중 하나 · 보스 없음</td><td>체력 x{G(C('Survival_HP'))} · {G(C('Survival_Time'))}초 버티면 승리</td></tr></table></div>
<h2 id="a9">9. 눈에 띈 점 · 의견</h2><p class="note">정리하면서 표 · 코드에서 본 사실만 적었습니다. 값은 아무것도 안 바꿨습니다. 고칠 것이 있으면 체크하거나 의견을 적어 주세요.</p><ul class="todo">{notes}</ul>
'''
open(OUT, 'w', encoding='utf-8').write(head + body + script)
print('ok', OUT, os.path.getsize(OUT) // 1024, 'KB', '| 보스', len(B), '중간', len(L), '일반', len(N)); print('저항인데 추천', badtxt); print('이름 같음', dup); print('체력이 앞보다 낮은 곳', down); print(RND, len(wip), wip[:4])
