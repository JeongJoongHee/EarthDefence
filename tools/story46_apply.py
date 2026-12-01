# -*- coding: utf-8 -*-
"""스토리 개정 대사(요청 사항/스토리_46편_대사.csv)를 검사해서 Story.xlsx 의 Story 시트에 넣음 (그 편을 통째로 갈아 끼움, 나머지 줄 · Lobby_Talk 는 그대로)
+ 스토리 원본 폴더에 스토리_개정_1201.csv 로 복사 (generate_story_data.py 가 읽음)
사용: PYTHONUTF8=1 python tools/story46_apply.py [프로젝트 폴더]   뒤에 Unity TableConverter.RunBatch"""
import csv, os, sys, re, copy, shutil, collections
from openpyxl import load_workbook
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(MAIN, '요청 사항', '스토리_46편_대사.csv')
TB = os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/')
R = lambda n: list(csv.DictReader(open(TB + n + '.csv', encoding='utf-8-sig')))
ST = {int(r['Stage']): r for r in R('Stage')}; EN = {r['Id']: r for r in R('Enemy')}; TU = {r['Id']: r for r in R('Turret')}
WHO = {'capy', 'rabbit', 'queen', 'planet', 'frost_emperor', 'mecha_crab', 'ring_wyrm', 'jelly_king', 'narr'}
NEW = collections.OrderedDict()
for r in csv.DictReader(open(SRC, encoding='utf-8-sig')): NEW.setdefault(r['Id'], []).append(r)

# ---------- 검사
from fontTools.ttLib import TTFont
cmap = TTFont(os.path.join(MAIN, 'tools/fonts/Jua-Regular.ttf')).getBestCmap()
bad = []; warn = []
for i, rows in NEW.items():
    if not re.fullmatch(r's([1-9]\d?|100)', i): bad.append((i, 'Id')); continue
    n = int(i[1:]); s = ST[n]
    if [int(r['Seq']) for r in rows] != list(range(1, len(rows) + 1)) or len(rows) < 2: bad.append((i, 'Seq'))
    for r in rows:
        if r['Who'] not in WHO: bad.append((i, r['Who']))
        if not r['Text'].strip() or len(r['Text']) > 64: bad.append((i, '길이', r['Text']))
        m = {c for c in r['Text'] if c > ' ' and ord(c) not in cmap}
        if m: bad.append((i, '글꼴', m))
        if r['Who'] in EN and r['Who'] not in ('queen', s['Boss']): warn.append((i, f'말하는 보스 {r["Who"]} / 이 스테이지 보스 {s["Boss"]}'))
    t = ' '.join(r['Text'] for r in rows); u = t
    here = set(s['Enemies'].split(',')) | {s['Swarm'], s['Elite'], s['Boss'], EN[s['Boss']].get('Summon') or '', EN[s['Elite']].get('Summon') or ''}
    here |= {EN[k].get('Split') or '' for k in list(here) if k in EN}
    for nm, k in sorted(((v['Name'], k) for k, v in EN.items()), key=lambda x: -len(x[0])):
        if nm in u:
            u = u.replace(nm, ' ')
            if k not in here and EN[k]['Rank'] != 'boss': warn.append((i, f'안 나오는 적 {nm}'))
    for k, v in TU.items():
        if v['Name'] in t and (v.get('Enabled') != '1' or int(v.get('Unlock') or 0) >= n) and not re.search('완성|열', t): warn.append((i, f'아직 안 열린 터렛 {v["Name"]}'))
    wk = dict(phys='물리', bolt='번개', grav='중력', fire='불', light='빛')
    for k, nm in wk.items():
        if k != s['Weak'] and re.search(nm + r'( 속성)?(이|가|은|는)? ?약점', t): warn.append((i, f'"{nm} 약점"이라고 말함 (약점 {wk[s["Weak"]]})'))
print('편', len(NEW), '줄', sum(map(len, NEW.values())), '가장 긴 줄', max(len(r['Text']) for v in NEW.values() for r in v))
print('오류', bad); print('살펴볼 것', *warn, sep='\n  ')
assert not bad

# ---------- 표
p = os.path.join(ROOT, 'Earth_Defence/Table/Story.xlsx'); wb = load_workbook(p); ws = wb['Story']
old = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]; st = [copy.copy(c._style) for c in ws[3]]; ht = ws.row_dimensions[3].height
out = []; done = set()
for r in old:
    if r[0] in NEW:
        if r[0] not in done: done.add(r[0]); out += [[x['Id'], int(x['Seq']), x['Who'], x['Text']] for x in NEW[r[0]]]
    elif r[0]: out.append(r[:4])
assert done == set(NEW)
note = [r[4:] for r in old]
ws.delete_rows(2, ws.max_row)
for k, r in enumerate(out, 2):
    for c, v in enumerate(r, 1): ws.cell(k, c, v)._style = copy.copy(st[c - 1])
    if ht: ws.row_dimensions[k].height = ht
wb.save(p); print('Story.xlsx', len(old), '->', len(out), '줄')
assert not any(any(x) for x in note), '대사 줄 옆 메모가 있었음'
if ROOT == MAIN: shutil.copyfile(SRC, os.path.join(MAIN, '완료 사항 모음_HTML/스토리_개편안/스토리_개정_1201.csv'))
