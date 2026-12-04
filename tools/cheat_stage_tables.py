# -*- coding: utf-8 -*-
"""12-04 사용자 "스테이지를 바로 이동할 수 있는 치트" — 치트 창 [스테이지 이동] 글자 (String 표)
사용: PYTHONUTF8=1 python tools/cheat_stage_tables.py   (그다음 표 → csv 는 Unity 배치 TableConverter)
주아 글꼴에 '…' '·' 없음 → 안 씀"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase2_tables import TB
from fix9_tables import upsert
from openpyxl import load_workbook

STRINGS = [
    ('cheat_stage', '스테이지 이동'),
    ('cheat_stage_go', '이동'),
    ('cheat_stage_done', '스테이지 {0}(으)로 이동했어요'),
]

if __name__ == '__main__':
    p = os.path.join(TB, 'String.xlsx'); wb = load_workbook(p); ws = wb['String']
    print('String', upsert(ws, 'Key', [dict(Key=k, KO=v) for k, v in STRINGS]))
    wb.save(p)
    print('ok')
