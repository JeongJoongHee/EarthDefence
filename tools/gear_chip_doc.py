# -*- coding: utf-8 -*-
"""12-04 사용자 "장비와 회로 옵션을 표로 정리해서 html 문서로"
→ 프로젝트 루트 `장비_회로_옵션_정리.html` (게임 csv 를 그대로 읽어 만듦 — 표 값을 바꾸면 다시 돌리면 됨)
값 계산은 게임 코드와 같은 식:
  장비 = (Base + Per_Lv x (Lv-1)) x 등급 Mul x (공격력 · 기지 체력만 Gear_Lv_Growth^(Lv-1))   (Core/Items.cs GearItem.V1/V2)
  회로 = Max x 등급 / 7 , Max >= 20 이면 정수 · Max < 1 이면 소수 3자리 · 나머지 1자리 반올림 (Core/Tables.cs ChipRow.Val)
  별 회로(start_stars) = 터렛마다 합친 뒤 정수로 반올림 (Game/Run.cs Pick)
사용: PYTHONUTF8=1 python tools/gear_chip_doc.py
"""
import csv, html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TB = os.path.join(ROOT, 'Earth_Defence', 'Assets', 'Resources', 'Tables')
OUT = os.path.join(ROOT, '장비_회로_옵션_정리.html')


def rows(name):
    with open(os.path.join(TB, name + '.csv'), encoding='utf-8-sig') as f:
        return [r for r in csv.DictReader(f) if (r.get(list(r.keys())[0]) or '').strip()]


def num(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def fmt(v):
    if abs(v - round(v)) < 1e-9:
        return f'{int(round(v)):,}'
    return f'{v:,.2f}'.rstrip('0').rstrip('.')


E = html.escape
cfg = {r['Key']: r['Value'] for r in rows('Config')} if 'Key' in rows('Config')[0] else {}
if not cfg:
    for r in rows('Config'):
        k = list(r.values())
        cfg[k[0]] = k[1]
C = lambda k, d: num(cfg.get(k), d)
strs = {}
for r in rows('String'):
    v = list(r.values()); strs[v[0]] = v[1]
STAT = {'atk': '공격력', 'hp': '기지 체력', 'reduce': '방어력', 'crit': '치명 확률', 'crit_dmg': '치명 피해', 'cd': '공격 속도'}
PCT = {'crit', 'crit_dmg', 'cd'}

grades = rows('Gear_Grade')
G = {int(g['Grade']): g for g in grades}
gear_top = int(C('Gear_Grade_Top', 7)); chip_top = int(C('Chip_Grade_Top', 7))
box_gear = int(C('Box_Grade_Max', 5)); box_chip = int(C('Chip_Box_Grade_Max', box_gear))
growth = C('Gear_Lv_Growth', 1)
parts = rows('Gear_Part'); PN = {p['Part']: p['Name'] for p in parts}
names = {(r['Part'], int(r['Grade'])): r['Name'] for r in rows('Gear_Name')}
turrets = {t['Id']: t for t in rows('Turret')}
chips = rows('Chip')


def gear_val(p, i, lv, g):
    st = p[f'Stat{i}']; base = num(p[f'Base{i}']); per = num(p[f'Per_Lv{i}'])
    v = (base + per * (lv - 1)) * num(G[g]['Mul'], 1)
    if st in ('atk', 'hp'):
        v *= growth ** (lv - 1)
    return v


def gear_txt(st, v):
    if st in PCT:
        return f'+{fmt(round(v, 1))}%'
    if st == 'reduce':
        return '+' + fmt(round(v, 1))
    return '+' + fmt(round(v))


def chip_val(mx, q):
    v = mx * q / 7.0
    return round(v) if mx >= 20 else round(v, 3 if mx < 1 else 1)


def chip_txt(c, q):
    mx = num(c['Max']); v = chip_val(mx, q)
    if c['Stat'] == 'paralyze':
        return f'{round(v * 100)}%'
    s = fmt(v)
    if c['Stat'] == 'start_stars':
        s += f' <small>(실제 {int(round(v))})</small>'
    return s


def chip_ok(c):
    t = c['Turret']
    return not t or (t in turrets and turrets[t].get('Enabled', '1') == '1')


SCOPE = {'board': ('기지', '기지 공격력 · 체력 · 방어 같은 기본 능력'), 'cond': ('조건 피해', '조건이 맞을 때 모든 피해 +'),
         'all': ('모든 터렛', '모든 터렛에 같이 걸림'), 'card': ('카드', '레벨업 카드 고르기에 걸림'), 'turret': ('터렛 전용', '그 터렛에만 걸림')}
PART_ALL = ['weapon', 'helmet', 'suit', 'shield', 'core', 'boots']


def gc(g):
    return G[g]['Color'] if g in G else '#ccc'


def gpill(g):
    return f'<span class="pill" style="background:{gc(g)}">{E(G[g]["Name"])}</span>'


h = []
w = h.append
w('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>장비 · 회로 옵션 정리</title>')
w('<meta name="viewport" content="width=device-width, initial-scale=1"><style>')
w("""@font-face{font-family:Jua;src:url('tools/fonts/Jua-Regular.ttf')}
body{margin:0;background:#fbf3e4;color:#3b281c;font-family:Jua,'Malgun Gothic',sans-serif;font-size:16px}
.wrap{max-width:1180px;margin:0 auto;padding:24px 20px 80px}
h1{font-size:30px;margin:0 0 6px}h2{font-size:23px;margin:36px 0 10px;padding:6px 14px;background:#f2ad55;color:#fff;border-radius:12px;text-shadow:0 1px 0 #8a5e3c}
h3{font-size:18px;margin:22px 0 8px;color:#8a5e3c}
.sub{color:#5e4f42;margin:0 0 12px}.note{background:#fff;border:2px dashed #d8bf9c;border-radius:10px;padding:10px 14px;margin:10px 0;color:#5e4f42;line-height:1.6}
table{border-collapse:collapse;width:100%;background:#fff4dc;border:3px solid #8a5e3c;margin:8px 0 4px;font-size:15px}
th{background:#f3e3c3;color:#8a5e3c;padding:8px 6px;border:2px solid #b08d6c;white-space:nowrap}
td{padding:6px 8px;border:1px solid #d8bf9c;text-align:center}
tbody tr:nth-child(even){background:#fffbf1}td.l{text-align:left}
.pill{display:inline-block;padding:2px 12px;border:2px solid #3b281c;border-radius:20px;font-size:14px;white-space:nowrap}
.off{color:#b3a593}.off .pill{opacity:.45}th.off{color:#c8b49a}
small{color:#9b6fd6}.tag{display:inline-block;padding:1px 8px;border-radius:8px;background:#efe2c9;margin:1px;font-size:13px;white-space:nowrap}
.bar{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.bar button{font-family:inherit;font-size:15px;padding:6px 14px;border:2px solid #8a5e3c;background:#fff;border-radius:18px;cursor:pointer;color:#3b281c}
.bar button.on{background:#8ccb6e;color:#fff}.bar input{font-family:inherit;font-size:15px;padding:6px 12px;border:2px solid #8a5e3c;border-radius:18px;min-width:200px}
.toc a{color:#8a5e3c;margin-right:14px}tr.hide{display:none}#chipT td:first-child,#chipT td:nth-child(2){white-space:nowrap}.cnt{color:#8a5e3c;margin-left:6px}
""")
w('</style></head><body><div class="wrap">')
w('<h1>장비 · 회로 옵션 정리</h1>')
w('<p class="sub">게임 표(csv)를 그대로 읽어 만든 문서입니다. 값을 바꾼 뒤 <b>PYTHONUTF8=1 python tools/gear_chip_doc.py</b> 를 다시 돌리면 새 값으로 바뀝니다.</p>')
w('<p class="toc"><a href="#grade">1. 등급</a><a href="#gear">2. 장비 부위 · 옵션</a><a href="#gearval">3. 장비 등급별 값</a>'
  '<a href="#gearname">4. 장비 이름</a><a href="#chip">5. 회로 옵션</a><a href="#slot">6. 회로 칸</a></p>')

# 1. 등급
w('<h2 id="grade">1. 등급</h2>')
w('<table><thead><tr><th>등급</th><th>장비 값 배율 (Mul)</th><th>장비 강화 최대 Lv</th><th>회로 값 (최대 값 대비)</th><th>장비</th><th>회로</th></tr></thead><tbody>')
for g in sorted(G):
    def st(top, box):
        if g > top:
            return '<span class="off">아직 안 나옴 (업데이트)</span>'
        return '상자 · 드롭' if g <= box else '합성으로만'
    cls = ' class="off"' if g > max(gear_top, chip_top) else ''
    w(f'<tr{cls}><td>{gpill(g)}</td><td>x{fmt(num(G[g]["Mul"]))}</td><td>{G[g]["Lv_Max"]}</td><td>{g}/7 ({round(g / 7 * 100)}%)</td>'
      f'<td>{st(gear_top, box_gear)}</td><td>{st(chip_top, box_chip)}</td></tr>')
w('</tbody></table>')
w(f'<div class="note">장비는 <b>{G[gear_top]["Name"]}</b>까지, 회로는 <b>{G[chip_top]["Name"]}</b>까지 있습니다 (Config Gear_Grade_Top {gear_top} · Chip_Grade_Top {chip_top}). '
  f'상자 · 전투 드롭에서 나오는 최고 등급은 장비 {G[box_gear]["Name"]} · 회로 {G[box_chip]["Name"]} 이고 (Box_Grade_Max · Chip_Box_Grade_Max), 그 위는 같은 것 {int(C("Merge_N", 3))}개를 합성해야 나옵니다.</div>')

# 2. 장비 부위
w('<h2 id="gear">2. 장비 부위 · 옵션</h2>')
w('<p class="sub">장비는 부위마다 옵션 2개가 정해져 있습니다 (무작위 옵션 없음). 표는 일반(x1) 등급 기준입니다.</p>')
w('<table><thead><tr><th>부위</th><th>이름</th><th>옵션 1</th><th>Lv 1</th><th>Lv 당</th><th>옵션 2</th><th>Lv 1</th><th>Lv 당</th></tr></thead><tbody>')
for p in parts:
    s1, s2 = p['Stat1'], p['Stat2']
    w(f'<tr><td>{p["Part"]}</td><td>{E(p["Name"])}</td><td>{STAT.get(s1, s1)}</td><td>{gear_txt(s1, num(p["Base1"]))}</td><td>+{fmt(num(p["Per_Lv1"]))}</td>'
      f'<td>{STAT.get(s2, s2)}</td><td>{gear_txt(s2, num(p["Base2"]))}</td><td>+{fmt(num(p["Per_Lv2"]))}</td></tr>')
w('</tbody></table>')
w(f'<div class="note">값 = (Lv 1 값 + Lv 당 x (Lv-1)) x 등급 배율. 공격력 · 기지 체력은 레벨마다 x{fmt(growth)} 씩 곱으로 더 커집니다 (Config Gear_Lv_Growth). '
  '원본 = <b>Earth_Defence/Table/Gear.xlsx</b> 의 Gear_Part 시트 (등급 = Gear_Grade 시트).</div>')

# 3. 장비 등급별 값
w('<h2 id="gearval">3. 장비 등급별 값 (Lv 1 → 그 등급 최대 Lv)</h2>')
w('<table><thead><tr><th>부위</th><th>옵션</th>' + ''.join(f'<th>{gpill(g)}<br><small>Lv 1 → {G[g]["Lv_Max"]}</small></th>' for g in range(1, gear_top + 1)) + '</tr></thead><tbody>')
for p in parts:
    for i in (1, 2):
        s = p[f'Stat{i}']
        cells = ''.join(f'<td>{gear_txt(s, gear_val(p, i, 1, g))}<br><small>→ {gear_txt(s, gear_val(p, i, int(G[g]["Lv_Max"]), g))}</small></td>'
                        for g in range(1, gear_top + 1))
        first = f'<td rowspan="2">{E(p["Name"])}</td>' if i == 1 else ''
        w(f'<tr>{first}<td>{STAT.get(s, s)}</td>{cells}</tr>')
w('</tbody></table>')

# 4. 장비 이름
w('<h2 id="gearname">4. 장비 이름 (부위 x 등급)</h2>')
w('<table><thead><tr><th>부위</th>' + ''.join(f'<th>{gpill(g)}</th>' for g in sorted(G)) + '</tr></thead><tbody>')
for p in parts:
    w(f'<tr><td>{E(p["Name"])}</td>' + ''.join(f'<td class="{"off" if g > gear_top else ""}">{E(names.get((p["Part"], g), p["Name"]))}</td>' for g in sorted(G)) + '</tr>')
w('</tbody></table>')

# 5. 회로
pool = [c for c in chips if chip_ok(c)]; wsum = sum(int(num(c['Weight'])) for c in pool) or 1
w('<h2 id="chip">5. 회로 옵션</h2>')
w(f'<p class="sub">회로 {len(chips)}종 · 값은 등급마다 (최대 값 x 등급 / 7). 지금 나오는 등급은 {G[chip_top]["Name"]}까지라 그 위 칸은 흐리게 보입니다. '
  '"나올 확률"은 오픈 터렛이 모두 열렸을 때 회로 1개가 그 종류일 확률 (등급과 따로) 입니다.</p>')
w('<div class="bar" id="scopeBar"><button class="on" data-s="">전체</button>' + ''.join(f'<button data-s="{k}">{v[0]}</button>' for k, v in SCOPE.items()) + '</div>')
w('<div class="bar" id="partBar"><button class="on" data-p="">모든 부위</button>' + ''.join(f'<button data-p="{k}">{E(PN[k])}</button>' for k in PART_ALL)
  + '<input id="q" placeholder="이름 · 설명 · 터렛 검색"><span class="cnt" id="cnt"></span></div>')
w('<table id="chipT"><thead><tr><th>종류</th><th>이름</th><th>효과</th><th>터렛</th>'
  + ''.join(f'<th class="{"off" if g > chip_top else ""}">{gpill(g)}</th>' for g in sorted(G))
  + '<th>끼울 수 있는 부위</th><th>나올 확률</th></tr></thead><tbody>')
for c in chips:
    sc = c['Scope']; t = c['Turret']
    tn = E(turrets[t]['Name']) if t in turrets else ''
    ok = chip_ok(c)
    prts = PART_ALL if c['Parts'].strip() == 'all' else [x.strip() for x in c['Parts'].split(',') if x.strip()]
    ptxt = '모든 부위' if c['Parts'].strip() == 'all' else ''.join(f'<span class="tag">{E(PN.get(x, x))}</span>' for x in prts)
    vals = ''.join(f'<td class="{"off" if g > chip_top else ""}">{chip_txt(c, g)}</td>' for g in sorted(G))
    prob = f'{int(num(c["Weight"])) / wsum * 100:.2f}%' if ok else '<span class="off">안 나옴 (미오픈 터렛)</span>'
    rc = '' if ok else ' off'
    w(f'<tr class="cr{rc}" data-s="{sc}" data-p="{",".join(prts)}"><td>{SCOPE.get(sc, (sc,))[0]}</td><td class="l">{E(c["Name"])}</td>'
      f'<td class="l">{E(c["Desc"].replace("{0}", "N"))}</td><td>{tn}</td>{vals}<td class="l">{ptxt}</td><td>{prob}</td></tr>')
w('</tbody></table>')
w('<div class="note"><b>종류</b>: ' + ' · '.join(f'{v[0]} = {v[1]}' for v in SCOPE.values()) + '<br>'
  '<b>별 회로</b>: 그 터렛을 놓을 때 시작 별 +N. 같은 터렛 별 회로를 다 더한 뒤 정수로 반올림해 씁니다 (보라색 "실제"). 1등급(+0.3)은 실제로 0 입니다.<br>'
  '<b>원본</b> = <b>Earth_Defence/Table/Chip.xlsx</b> (Max = 7등급 값 · Parts = 끼울 수 있는 부위 · Weight = 나올 가중치).</div>')

# 6. 회로 칸
w('<h2 id="slot">6. 회로 칸</h2>')
w('<table><thead><tr><th>칸</th>' + ''.join(f'<th>{i}</th>' for i in range(1, 7)) + '</tr></thead><tbody><tr><td>열리는 최고 스테이지</td>'
  + ''.join(f'<td>{"처음부터" if int(C(f"Chip_Slot_{i}", 0)) <= 0 else str(int(C(f"Chip_Slot_{i}", 0))) + " 클리어"}</td>' for i in range(1, 7)) + '</tr></tbody></table>')
w('<div class="note">장비 부위마다 회로 칸이 6개씩 있습니다 (부위 6 x 칸 6 = 36칸). 칸이 열리는 스테이지는 Config Chip_Slot_1 ~ 6.</div>')

w("""<script>
let S='',P='';const rows=[...document.querySelectorAll('tr.cr')],q=document.getElementById('q'),cnt=document.getElementById('cnt');
function run(){const k=q.value.trim();let n=0;rows.forEach(r=>{const ok=(!S||r.dataset.s==S)&&(!P||r.dataset.p.split(',').includes(P))&&(!k||r.textContent.includes(k));r.classList.toggle('hide',!ok);if(ok)n++});cnt.textContent=n+'개'}
document.querySelectorAll('#scopeBar button').forEach(b=>b.onclick=()=>{document.querySelectorAll('#scopeBar button').forEach(x=>x.classList.remove('on'));b.classList.add('on');S=b.dataset.s;run()});
document.querySelectorAll('#partBar button').forEach(b=>b.onclick=()=>{document.querySelectorAll('#partBar button').forEach(x=>x.classList.remove('on'));b.classList.add('on');P=b.dataset.p;run()});
q.oninput=run;run();
</script>""")
w('</div></body></html>')
open(OUT, 'w', encoding='utf-8').write('\n'.join(h))
print('saved', OUT, len(chips), 'chips')
