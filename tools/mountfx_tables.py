# -*- coding: utf-8 -*-
"""11-29 탈것 이동 효과 (탈것_이동효과_기획서.html — 사용자 결정: 안 B · 오픈 9종부터 · 전투 + 로비 + 미리 보기 공회전 · 전투 효과 65%)
- Look.xlsx Mount 시트에 Move_Fx 칸 (없으면 만듦) — 오픈 9종만 채움, 비축 7종은 비움(= 예전 그대로 · 3단계 때)
    quad(유니콘 4족) · short_quad(코기 종종걸음) · bug(무당벌레) · jet(서프보드 불꽃) · star(별똥별 별가루)
    · broom(빗자루 별가루) · boat(오리 보트 물보라) · swim(해마 지느러미 · 물방울) · steam(욕조 김)
  → 이미 값이 있으면 그대로 둠 (손으로 고친 값 지킴)
- Config: Mount_Move_Fx · Mount_Fx_Scale · Mount_Tilt_Max · Mount_Fx_Battle · Mount_Move_Ref_Battle · Mount_Move_Ref_Lobby
사용: PYTHONUTF8=1 python tools/mountfx_tables.py   (그다음 표 → csv 는 Unity 배치 TableConverter)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase2_tables import TB
from fix9_tables import upsert
from openpyxl import load_workbook

MOVE_FX = {'unicorn': 'quad', 'corgi': 'short_quad', 'ladybug': 'bug', 'surf': 'jet', 'star': 'star',
           'broom': 'broom', 'duckboat': 'boat', 'seahorse': 'swim', 'tub': 'steam'}
CONFIG = [
    ('Mount_Move_Fx', 1, '11-29 탈것 이동 효과: 1 = 켬 · 0 = 끔(예전처럼 그림만 미끄러짐)'),
    ('Mount_Fx_Scale', 1, '11-29 탈것 효과(먼지 · 불꽃 · 김) 나오는 빈도 x'),
    ('Mount_Tilt_Max', 6, '11-29 움직일 때 탈것 기울기 최대(도)'),
    ('Mount_Fx_Battle', 0.65, '11-29 전투에선 탈것 효과 빈도 x 이 값 (탄막 가독성 — 로비는 1)'),
    ('Mount_Move_Ref_Battle', 3, '11-29 전투: 이 속도(칸/초)면 이동 효과 최대 (대장 카피 좌우 이동)'),
    ('Mount_Move_Ref_Lobby', 0.8, '11-29 로비: 이 속도(칸/초)면 이동 효과 최대 (로비 걷기 최대 0.9)'),
]


def write_look():
    p = os.path.join(TB, 'Look.xlsx'); wb = load_workbook(p); ws = wb['Mount']
    head = [c.value for c in ws[1]]
    if 'Move_Fx' not in head:
        # 메모 칸(빈 머리 뒤) 앞, 마지막 이름 있는 칸 다음에 넣음
        last = max(i for i, h in enumerate(head) if h not in (None, '') and not str(h).startswith('메모')) + 1
        ws.insert_cols(last + 1)
        ws.cell(1, last + 1, 'Move_Fx')
        head = [c.value for c in ws[1]]
    ci = head.index('Move_Fx') + 1
    n = 0
    for r in range(2, ws.max_row + 1):
        mid = ws.cell(r, 1).value
        if mid in MOVE_FX and not ws.cell(r, ci).value:
            ws.cell(r, ci, MOVE_FX[mid]); n += 1
    wb.save(p); print('Look.xlsx Move_Fx 채움', n)


if __name__ == '__main__':
    write_look()
    p = os.path.join(TB, 'Config.xlsx'); wb = load_workbook(p); ws = wb.active
    have = {ws.cell(r, 1).value for r in range(2, ws.max_row + 1)}       # 이미 있는 값(손으로 고친 값)은 그대로
    print('Config', upsert(ws, 'Key', [dict(Key=k, Value=v, Note=n) for k, v, n in CONFIG if k not in have])); wb.save(p)
    print('ok')
