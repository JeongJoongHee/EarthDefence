# -*- coding: utf-8 -*-
"""12-04 사용자 "상자 등급 확률을 표 형태로" — 확률 창 머리 줄 첫 칸 글자 (String 표)
사용: PYTHONUTF8=1 python tools/rate_table_strings.py   (그다음 표 → csv 는 Unity 배치 TableConverter)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase2_tables import TB
from fix9_tables import upsert
from openpyxl import load_workbook

STRINGS = [
    ('rate_grade', '등급'),
]

if __name__ == '__main__':
    p = os.path.join(TB, 'String.xlsx'); wb = load_workbook(p); ws = wb['String']
    print('String', upsert(ws, 'Key', [dict(Key=k, KO=v) for k, v in STRINGS]))
    wb.save(p)
    print('ok')
