# -*- coding: utf-8 -*-
"""12-01 코스튬 · 탈것 능력치 (요청 사항/외형_탈것_능력치_적용명세.md 4절 값 그대로) → Look.xlsx 의 Stat1 · Val1 · Stat2 · Val2 만 + String look_stat_none
값은 명세의 ```python 블록을 그대로 읽음. 사용: PYTHONUTF8=1 python tools/look_stats_tables.py [명세 파일]  뒤에 Unity TableConverter.RunBatch"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase2_tables import TB
from fix9_tables import upsert
from openpyxl import load_workbook
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '요청 사항', '외형_탈것_능력치_적용명세.md')
code = re.search(r'```python\n(.*?)```', open(SPEC, encoding='utf-8').read(), re.S).group(1)
ns = {}; exec(compile(code, 'spec', 'exec'), {'__builtins__': {}}, ns)      # 사전 두 개만 있는 글
KEYS = {'base_atk', 'base_hp', 'shield_pct', 'reduce', 'crit', 'crit_dmg', 'cd'}
p = os.path.join(TB, 'Look.xlsx'); wb = load_workbook(p)
for sheet, d, zero in (('Costume', ns['COSTUME_STATS'], 'basic'), ('Mount', ns['MOUNT_STATS'], 'none')):
    ws = wb[sheet]; head = [c.value for c in ws[1]]; col = {h: head.index(h) + 1 for h in ('Id', 'Stat1', 'Val1', 'Stat2', 'Val2')}
    ids = {ws.cell(r, col['Id']).value: r for r in range(2, ws.max_row + 1) if ws.cell(r, col['Id']).value}
    assert set(ids) == set(d), (sheet, set(ids) ^ set(d))
    for i, (k1, v1, k2, v2) in d.items():
        assert i == zero and not (k1 or k2) or (k1 in KEYS and k2 in KEYS and k1 != k2 and v1 > 0 and v2 > 0), (i, k1, v1, k2, v2)
        for h, v in (('Stat1', k1 or None), ('Val1', v1 or None), ('Stat2', k2 or None), ('Val2', v2 or None)): ws.cell(ids[i], col[h]).value = v
    for c in ws[1]:
        if isinstance(c.value, str) and '메모' in c.value: c.value = c.value.replace('비우면 "능력치 준비 중"', '비우면 "능력치 없음"').replace('"능력치 준비 중"', '"능력치 없음"').replace('능력치 준비 중', '능력치 없음').replace('Price_Dia 는 임시 값', 'Price_Dia = 다이아 가격 (tools/iap1_tables.py) · 능력치 = tools/look_stats_tables.py'); print(sheet, '메모:', c.value[:200])
    print(sheet, len(d), '줄')
wb.save(p)
p = os.path.join(TB, 'String.xlsx'); wb = load_workbook(p); print('String', upsert(wb['String'], 'Key', [dict(Key='look_stat_none', KO='능력치 없음')])); wb.save(p)
