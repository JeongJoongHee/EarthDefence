# -*- coding: utf-8 -*-
"""12-04 사용자 "추천대로 재산정 적용 + 이 값을 기준으로 장비 옵션도 재산정 — 전설 장비 = 영웅 회로 의 벨류로"

1) 회로: `회로_옵션_재산정.html` (tools/chip_rework_doc.py) 의 재산정안을 Chip.xlsx 에 넣음
   + 새 회로 3종 (대박 치명 · 체력 비례 타격 · 카피 탄환 — 코드는 Combat · TurretUnit)
2) 장비: Gear.xlsx Gear_Part 의 % 옵션(치명 피해 · 치명 · 공격 속도 · 방어력)을
   "전설(5) 최대 레벨(50) 값 = 같은 옵션 영웅(4) 회로 값 (= 회로 Max x 4/7)" 이 되게 Base · Per_Lv 를 같은 비율로 줄임
   (공격력 · 기지 체력 = 성장 능력치라 그대로 — 결과 문서 첫머리 해석)
3) 표 변환기(XlsxReader.ToCsv)와 같은 방식으로 Chip.csv · Gear_Part.csv 도 씀 (Unity 가 열려 있어도 바로 반영)

사용: PYTHONUTF8=1 python tools/chip_gear_rework_apply.py [--dry]
되돌리기: git 의 이전 Chip.xlsx · Gear.xlsx (커밋 메시지 참고)
"""
import os, sys, re, json
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, 'Earth_Defence', 'Table')
CSV = os.path.join(ROOT, 'Earth_Defence', 'Assets', 'Resources', 'Tables')
DRY = '--dry' in sys.argv

# ---------- 1) 재산정안 (chip_rework_doc.py 를 그대로 계산해 바뀐 칸만 가져옴) ----------
def doc_changes():
    src = open(os.path.join(ROOT, 'tools', 'chip_rework_doc.py'), encoding='utf-8').read()
    src = src.split('# ---------- HTML ----------')[0]        # 계산까지만 (문서는 안 다시 씀)
    g = {'__file__': os.path.join(ROOT, 'tools', 'chip_rework_doc.py'), '__name__': 'doc'}
    exec(compile(src, 'chip_rework_doc.py', 'exec'), g)
    out = {}
    for t in g['table']:
        c, n = t['c'], t['n']
        d = {}
        for k, col in (('stat', 'Stat'), ('max', 'Max'), ('parts', 'Parts'), ('desc', 'Desc')):
            if c[k] != n[k]:
                d[col] = n[k]
        if d:
            out[c['id']] = d
    return out


NEW_CHIPS = [   # Id, Name, Desc, Scope, Turret, Stat, Max, Parts, Weight
    ('ch_crit10', '대박 치명', '{0}% 확률로 치명 피해 10배', 'board', '', 'crit10', 1.4, 'weapon', 4),
    ('ch_hit_hp', '체력 타격', '맞힐 때 적 최대 체력 {0}% 피해 더 (원래 피해의 15%까지)', 'board', '', 'hit_hp', 2, 'shield', 4),
    ('ch_g_shot', '카피 탄환', '대장 카피가 {0}% 확률로 총알 한 발 더', 'board', '', 'g_extra', 70, 'helmet', 3),
]

# ---------- 2) 장비 % 옵션 → 같은 옵션 회로 ----------
GEAR_MATCH = {'crit_dmg': 'ch_crit_dmg', 'crit': 'ch_crit', 'cd': 'ch_cd', 'reduce': 'ch_reduce'}
REF_GRADE, CHIP_GRADE = 5, 4     # 전설 장비 = 영웅 회로
# 고치기 전 값 (12-04 표) — 다시 돌려도 같은 값이 나오게 늘 이 값에서 비율을 잼 (Base : Per_Lv 비율 유지)
GEAR_ORIG = {('weapon', 'crit_dmg'): (3, 0.3), ('suit', 'reduce'): (1, 0.25), ('shield', 'reduce'): (1.5, 0.3),
             ('core', 'crit'): (0.5, 0.05), ('boots', 'cd'): (0.5, 0.08)}


def nice(x):
    """유효 숫자 3자리"""
    if x == 0:
        return 0
    from math import log10, floor
    d = 2 - int(floor(log10(abs(x))))
    v = round(x, d)
    return int(v) if v == int(v) else v


def num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return v
    return int(f) if f == int(f) else f


# ---------- 표 변환기와 같은 csv ----------
def g15(v):
    if v is None:
        return ''
    if isinstance(v, bool):
        return 'TRUE' if v else 'FALSE'
    if isinstance(v, (int, float)):
        s = format(float(v), '.15g')
        if float(s) != float(v):
            s = format(float(v), '.17g')
        if 'e' in s:                       # C# G15 와 지수 모양 맞춤 (E-05 등)
            m, e = s.split('e'); s = f"{m}E{int(e):+03d}"
        return s
    return str(v)


def esc(s):
    return '"' + s.replace('"', '""') + '"' if any(ch in s for ch in ',"\n\r') else s


def sheet_csv(ws):
    rows = []
    for r in ws.iter_rows(values_only=True):
        cells = [g15(v) for v in r]
        while cells and cells[-1] == '':
            cells.pop()
        if cells:
            rows.append(cells)
    w = len(rows[0])
    return ''.join(','.join(esc(r[i] if i < len(r) else '') for i in range(w)) + '\n' for r in rows)


def write_csv(name, text):
    p = os.path.join(CSV, name + '.csv')
    old = open(p, encoding='utf-8-sig').read() if os.path.exists(p) else None
    if old == text:
        return False
    if not DRY:
        open(p, 'w', encoding='utf-8-sig', newline='').write(text)
    return True


def main():
    log = {'chip': [], 'gear': [], 'new': []}
    # 변환 흉내가 지금 csv 와 같은지 먼저 확인 (다르면 멈춤)
    wbc = openpyxl.load_workbook(os.path.join(TABLE, 'Chip.xlsx'))
    wbg = openpyxl.load_workbook(os.path.join(TABLE, 'Gear.xlsx'))
    for wb, sh in ((wbc, 'Chip'), (wbg, 'Gear_Part')):
        now = open(os.path.join(CSV, sh + '.csv'), encoding='utf-8-sig').read()
        assert sheet_csv(wb[sh]) == now, f'{sh}: 표 변환 흉내가 지금 csv 와 다름 — 먼저 Unity 표 변환'

    # --- 회로 ---
    ws = wbc['Chip']
    head = [c.value for c in ws[1]]
    col = {h: i + 1 for i, h in enumerate(head) if h}
    rows = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1) if ws.cell(r, 1).value}
    for cid, d in doc_changes().items():
        r = rows[cid]
        for k, v in d.items():
            old = ws.cell(r, col[k]).value
            if num(old) != num(v):
                ws.cell(r, col[k]).value = num(v)
                log['chip'].append((cid, k, old, num(v)))
    for cid, r in rows.items():   # 아직 안 연 터렛(부메랑 등)의 전용 피해 회로도 같은 값으로
        if re.fullmatch(r'tc_\w+_dmg', cid) and num(ws.cell(r, col['Max']).value) == 42:
            ws.cell(r, col['Max']).value = 70; log['chip'].append((cid, 'Max', 42, 70))
    last = max(rows.values())
    for row in NEW_CHIPS:
        if row[0] in rows:
            r = rows[row[0]]
        else:
            last += 1; r = last
            log['new'].append(row)
        for k, v in zip(['Id', 'Name', 'Desc', 'Scope', 'Turret', 'Stat', 'Max', 'Parts', 'Weight'], row):
            ws.cell(r, col[k]).value = (v if v != '' else None)
    chip_max = {ws.cell(r, 1).value: float(ws.cell(r, col['Max']).value) for r in range(2, ws.max_row + 1) if ws.cell(r, 1).value}

    # --- 장비 ---
    gg = wbg['Gear_Grade']
    gh = [c.value for c in gg[1]]
    grade = {int(gg.cell(r, 1).value): {h: gg.cell(r, i + 1).value for i, h in enumerate(gh) if h} for r in range(2, gg.max_row + 1) if gg.cell(r, 1).value}
    mul, lvmax = float(grade[REF_GRADE]['Mul']), int(grade[REF_GRADE]['Lv_Max'])
    gp = wbg['Gear_Part']
    ph = [c.value for c in gp[1]]
    pc = {h: i + 1 for i, h in enumerate(ph) if h}
    for r in range(2, gp.max_row + 1):
        part = gp.cell(r, 1).value
        if not part:
            continue
        for i in (1, 2):
            st = gp.cell(r, pc[f'Stat{i}']).value
            if st not in GEAR_MATCH:
                continue
            b0, p0 = GEAR_ORIG[(part, st)]
            target = chip_max[GEAR_MATCH[st]] * CHIP_GRADE / 7.0
            cur = (b0 + p0 * (lvmax - 1)) * mul
            k = target / cur
            b1, p1 = nice(b0 * k), nice(p0 * k)
            gp.cell(r, pc[f'Base{i}']).value = b1
            gp.cell(r, pc[f'Per_Lv{i}']).value = p1
            log['gear'].append(dict(part=part, stat=st, base0=num(b0), per0=num(p0), base1=b1, per1=p1,
                                    cur=cur, target=target, got=(b1 + p1 * (lvmax - 1)) * mul))
    # 설명 칸 (주석 칸) 에 한 줄
    cmt = pc.get(None)
    if not DRY:
        wbc.save(os.path.join(TABLE, 'Chip.xlsx'))
        wbg.save(os.path.join(TABLE, 'Gear.xlsx'))
    c1 = write_csv('Chip', sheet_csv(wbc['Chip']))
    c2 = write_csv('Gear_Part', sheet_csv(wbg['Gear_Part']))
    print('회로 칸', len(log['chip']), '· 새 회로', len(log['new']), '· 장비 옵션', len(log['gear']), '· csv 바뀜', c1, c2, '(dry)' if DRY else '')
    for x in log['chip']:
        print('  chip', *x)
    for x in log['gear']:
        print('  gear', x['part'], x['stat'], f"{x['base0']}/{x['per0']} -> {x['base1']}/{x['per1']}", f"전설 Lv{lvmax} {x['cur']:.1f} -> {x['got']:.2f} (목표 {x['target']:.2f})")



if __name__ == '__main__':
    main()
