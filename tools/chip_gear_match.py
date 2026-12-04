# -*- coding: utf-8 -*-
"""12-04 사용자 "신화 장비를 모두 착용했을 때 오르는 수치와 전설 회로를 모두 착용했을 때 오르는 능력치를 1:1 로 맞춰줘"
사용자 결정 (12-04, 질문 답):
  - 능력치 항목별로 맞춤 · 신화 장비는 최대 Lv 60 기준 · 회로 값(Chip.xlsx Max)을 바꿈
  - 공격력 · 기지 체력 (장비 = 고정 숫자, 회로 = 기지 값 %) 은 기지 Lv 109 에서 % 로 바꿔 비교
    (109 = 신화 6개를 Lv 60 까지 올리는 골드를 기지 강화에 썼을 때의 레벨)
  - "전설 회로를 모두 끼움" = 기본 회로 6종을 6칸씩 (6 x 6 = 36칸)
→ 전설 기본 회로 6개 합 = 신화 Lv 60 장비 6개 합 (항목마다)
   공격 ch_atk (기지 공격력 %) · 기지 체력 ch_hp (%) · 장갑 ch_reduce (방어력) · 치명 ch_crit (%p) · 치명 피해 ch_crit_dmg (%) · 가속 ch_cd (%)
   무기 공격 ch_atk_w 는 예전처럼 공격의 2배 (무기 칸에만 끼움). 조건 피해 · 터렛 전용 · 카드 회로는 그대로.
회로 값 = Max x 등급 / 7 (Max >= 20 이면 정수, 아니면 소수 1자리로 반올림) → Max = 전설(5) 목표 x 7 / 5.
장비 · 기지 값은 게임 csv 를 읽어 게임과 같은 식으로 계산 → 장비 · 기지 값이 바뀌면 다시 돌리면 됨.
사용: PYTHONUTF8=1 python tools/chip_gear_match.py [--base-lv 109] [--gear-grade 6] [--chip-grade 5] [--dry]
되돌리기 (예전 Max): ch_atk 10 · ch_atk_w 20 · ch_hp 14 · ch_reduce 14 · ch_crit 7 · ch_crit_dmg 70 · ch_cd 7
"""
import argparse, csv, io, os
from openpyxl import load_workbook

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TB = os.path.join(ROOT, 'Earth_Defence', 'Assets', 'Resources', 'Tables')
XL = os.path.join(ROOT, 'Earth_Defence', 'Table', 'Chip.xlsx')
SLOTS = 6                                   # 항목마다 회로 칸 수 (36칸 / 6항목)
CHIP_OF = {'atk': 'ch_atk', 'hp': 'ch_hp', 'reduce': 'ch_reduce', 'crit': 'ch_crit', 'crit_dmg': 'ch_crit_dmg', 'cd': 'ch_cd'}
OLD = {'ch_atk': 10, 'ch_atk_w': 20, 'ch_hp': 14, 'ch_reduce': 14, 'ch_crit': 7, 'ch_crit_dmg': 70, 'ch_cd': 7}


def rows(name):
    with open(os.path.join(TB, name + '.csv'), encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def chip_val(mx, q):
    v = mx * q / 7.0
    return round(v) if mx >= 20 else round(v, 3 if mx < 1 else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base-lv', type=int, default=109); ap.add_argument('--gear-grade', type=int, default=6)
    ap.add_argument('--chip-grade', type=int, default=5); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    cfg = {r['Key']: r['Value'] for r in rows('Config') if r.get('Key')}
    C = lambda k, d: float(cfg.get(k) or d)
    G = {int(r['Grade']): r for r in rows('Gear_Grade') if r.get('Grade')}
    g = G[a.gear_grade]; mul, lv = float(g['Mul']), int(g['Lv_Max']); grow = C('Gear_Lv_Growth', 1)
    tot = {}
    for p in rows('Gear_Part'):
        if not p.get('Part'):
            continue
        for i in (1, 2):
            st = p[f'Stat{i}']; v = (float(p[f'Base{i}']) + float(p[f'Per_Lv{i}']) * (lv - 1)) * mul
            if st in ('atk', 'hp'):
                v *= grow ** (lv - 1)
            tot[st] = tot.get(st, 0) + v
    L = a.base_lv
    atk = round(C('Atk_Base', 100) * C('Base_Atk_Growth', 1) ** (L - 1) + C('Base_Atk_Per_Lv', 0) * (L - 1))
    hp = round(C('Base_HP', 3000) * C('Base_HP_Growth', 1) ** (L - 1) + C('Base_HP_Per_Lv', 0) * (L - 1))
    goal = dict(tot); goal['atk'] = tot['atk'] / atk * 100; goal['hp'] = tot['hp'] / hp * 100   # 회로 쪽 단위 (기지 값 %)
    print(f'신화 Lv {lv} 장비 6개 합 · 기지 Lv {L} (공격력 {atk:,} · 기지 체력 {hp:,})')
    new = {}
    for st, cid in CHIP_OF.items():
        per = goal[st] / SLOTS
        mx = per * 7 / a.chip_grade
        mx = round(mx, 2) if mx < 20 else round(mx, 1)
        new[cid] = mx
        got = chip_val(mx, a.chip_grade) * SLOTS
        unit = '%' if st not in ('reduce',) else ''
        print(f'  {st:9s} 장비 {tot[st]:>12,.1f}  → 회로 목표 {goal[st]:8.2f}{unit} (1개 {per:.2f})  Max {OLD[cid]} → {mx}  전설 6개 = {got:g}{unit}')
    new['ch_atk_w'] = round(new['ch_atk'] * OLD['ch_atk_w'] / OLD['ch_atk'], 1)
    print(f'  ch_atk_w Max {OLD["ch_atk_w"]} → {new["ch_atk_w"]} (공격의 2배)')
    if a.dry:
        return
    wb = load_workbook(XL); ws = wb['Chip']
    hd = [c.value for c in ws[1]]; ci, cm = hd.index('Id') + 1, hd.index('Max') + 1
    for r in range(2, ws.max_row + 1):
        k = ws.cell(r, ci).value
        if k in new:
            ws.cell(r, cm).value = new[k]
    wb.save(XL)
    p = os.path.join(TB, 'Chip.csv'); raw = open(p, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'; bom = raw.startswith(b'\xef\xbb\xbf')
    text = raw.decode('utf-8-sig'); out = []
    for line in text.split(nl):
        if not line:
            out.append(line); continue
        f = next(csv.reader([line]))
        if f and f[0] in new:
            f[6] = f'{new[f[0]]:g}'
            s = io.StringIO(); csv.writer(s, lineterminator='').writerow(f); line = s.getvalue()
        out.append(line)
    open(p, 'wb').write(((b'\xef\xbb\xbf' if bom else b'') + nl.join(out).encode('utf-8')))
    print('saved Chip.xlsx · Chip.csv')


if __name__ == '__main__':
    main()
