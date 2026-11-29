# -*- coding: utf-8 -*-
"""11-29 터렛 시험장: 강화 고르기 창 · 메뉴 접기 — 글자(String) · Config
사용: PYTHONUTF8=1 python tools/lab_tables.py → 표 변환은 Unity 배치 (TableConverter.RunBatch)
주아 글꼴에 '·' '…' '—' 없음 → 화면 글자에 안 씀"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase2_tables import TB
from fix9_tables import upsert
from openpyxl import load_workbook

STRINGS = [
    ('lab_hint', '터렛을 끌어서 아래 칸에 놓아요. 누르면 빈 칸에. 놓인 터렛을 누르면 강화 고르기'),
    ('lab_fold', '메뉴 접기'),
    ('lab_unfold', '메뉴 펴기'),
    ('lab_up_title', '강화 고르기'),
    ('lab_up_state', '{0}단계, 고른 카드 {1}장'),
    ('lab_up_normal', '일반 강화'),
    ('lab_up_break', '돌파 {0} + 연계'),
    ('lab_up_chain', '(연계)'),
    ('lab_up_combo', '콤보 (짝 터렛이 없어도 시험)'),
    ('lab_up_none', '카드 없음'),
    ('lab_up_max', '모두 최대'),
    ('lab_remove', '빼기'),
    ('lab_pick', '고르기'),
    ('lab_picked', '고름'),
    ('lab_need_break', '돌파 먼저'),
    ('lab_partner', '(짝: {0})'),
]
CONFIG = [
    ('Lab_Hud_H_Fold', 140, '11-29 터렛 시험장 메뉴를 접었을 때 위 띠 높이 (UI 픽셀) — 이 아래에서 적이 나옴'),
]

if __name__ == '__main__':
    p = os.path.join(TB, 'String.xlsx'); wb = load_workbook(p); ws = wb['String']
    print('String', upsert(ws, 'Key', [dict(Key=k, KO=v) for k, v in STRINGS])); wb.save(p)
    p = os.path.join(TB, 'Config.xlsx'); wb = load_workbook(p); ws = wb.active
    print('Config', upsert(ws, 'Key', [dict(Key=k, Value=v, Note=n) for k, v, n in CONFIG])); wb.save(p)
    print('ok')
