# -*- coding: utf-8 -*-
"""12-01 인앱 상품 1단계 (인앱_상품_기획서.html v1.1 — 원화 15종 + 외형 다이아 가격표)
- Shop.xlsx Product : 줄을 통째로 새로 씀 (이 도구가 주인 — 값은 여기서 고치고 다시 돌릴 것)
    새 칸  Group(pick 추천·패스 / pack 주간·월간 / dia 일반) · Icon · Limit(once · week:2 · month:1 · days:30)
           Rewards(묶음 보상  kind:값[:부위] 를 ; 로 — dia · gear_box · chip_box · gear_grade:등급:부위 · shards · parts · stamina · gold_h 순찰 몇 시간치)
           Daily_Rewards(기간 상품의 매일 보상) · Desc(카드 설명)
- Skin · Frame · Look(Costume · Mount) : Price_Dia 만
- Config : 방위 특권(Boost_*) 새 줄 · String : 상점 글자
사용: PYTHONUTF8=1 python tools/iap1_tables.py   (여러 번 돌려도 같음) → Unity 배치 TableConverter.RunBatch
주아 글꼴에 · × → 없음 → 안 씀. fix10_tables.py · phase3_tables.py 는 없는 줄만 더하므로 이 가격을 되돌리지 않음."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase2_tables import TB, head_style
from fix9_tables import upsert
from openpyxl import load_workbook

# id, 이름, 다이아(일반 다이아만), 원화, 첫 구매 2배, 상품 ID, Kind, Group, Icon, Limit, Rewards, Daily, Desc
PRODUCTS = [
    ('p_dia1', '다이아 한 줌', 200, 1500, 1, 'earth_dia_80', 'dia', 'dia', 'diamond', '', '', '', ''),
    ('p_dia2', '다이아 주머니', 850, 5900, 1, 'earth_dia_420', 'dia', 'dia', 'diamond', '', '', '', ''),
    ('p_dia3', '다이아 상자', 1800, 12000, 1, 'earth_dia_900', 'dia', 'dia', 'diamond', '', '', '', ''),
    ('p_dia4', '다이아 궤짝', 3900, 25000, 1, 'earth_dia_1900', 'dia', 'dia', 'diamond', '', '', '', ''),
    ('p_dia5', '다이아 금고', 9500, 59000, 1, 'earth_dia_5000', 'dia', 'dia', 'diamond', '', '', '', ''),
    ('p_dia6', '다이아 산더미', 19000, 110000, 1, 'earth_dia_19000', 'dia', 'dia', 'diamond', '', '', '', ''),
    ('p_welcome', '신입 대원 웰컴 팩', 0, 1500, 0, 'earth_pack_welcome', 'pack', 'pick', 'g_weapon_4', 'once',
     'gear_grade:4:weapon;dia:300;shards:30;stamina:60', '', '영웅 무기 확정, 열린 터렛 조각 30'),
    ('p_starter', '초보자 스타터 번들', 0, 5900, 0, 'earth_pack_starter', 'pack', 'pick', 'chest', 'once',
     'gear_box:11;chip_box:5;dia:1000;parts:150', '', '장비 상자 10+1, 회로 상자 5'),
    ('p_noads', '영구 광고 제거', 0, 7900, 0, 'earth_noads', 'noads', 'pick', 'ad', '', 'dia:500', '', '광고 없이 즉시 보상, 전투 배속 해금'),   # 12-02 11차 #16
    ('p_pass_dia', '월간 다이아 패스', 0, 5900, 0, 'earth_pass_dia', 'pass', 'pick', 'calendar', 'days:30', 'dia:600', 'dia:120', '30일 동안 매일 다이아 120'),
    ('p_boost', '월간 방위 특권 카드', 0, 9900, 0, 'earth_gold_boost', 'boost', 'pick', 'coin', 'days:30', '', 'dia:80;shards:5', ''),
    ('p_week_shard', '주간 터렛 조각 팩', 0, 5900, 0, 'earth_week_shard', 'pack', 'pack', 'shard', 'week:2', 'dia:800;shards:80;gold_h:12', '', '열린 터렛 조각 80, 순찰 12시간 골드'),
    ('p_week_box', '주간 장비, 회로 팩', 0, 12000, 0, 'earth_week_box', 'pack', 'pack', 'chest', 'week:2', 'dia:1500;gear_box:11;chip_box:5;parts:200', '', '장비 상자 10+1, 회로 상자 5'),
    ('p_week_parts', '주간 강화 보급 팩', 0, 5900, 0, 'earth_week_parts', 'pack', 'pack', 'parts', 'week:2', 'dia:900;parts:350;gold_h:20', '', '부품 350, 순찰 20시간 골드'),
    ('p_month', '월간 다이아 폭탄 팩', 0, 25000, 0, 'earth_dia_month', 'monthly', 'pack', 'diamond', 'month:1', 'dia:6500;gear_box:11;chip_box:11', '', '장비 상자 10+1, 회로 상자 10+1'),
]
COLS = ['Id', 'Name', 'Dia', 'Price_KRW', 'First_Double', 'Product_Id', 'Kind', 'Group', 'Icon', 'Limit', 'Rewards', 'Daily_Rewards', 'Desc']

SKIN = dict.fromkeys('rail laser drone hive missile bolt'.split(), 1200)
SKIN.update(dict.fromkeys('cannon focus vortex wheel tesla boomerang frost_cannon flamethrower plasma_saw meteor_mortar prism_beacon'.split(), 1800))
FRAME = dict(bloom=1500, thorn=1500, frost=2000, prism=2500, gold=1800, starsea=2200)
# 12-02 11차 수정안 4.2~4.3절: 등급(Grade)에 맞춘 가격 — 등급 · 능력치는 tools/rev11_tables.py
COSTUME = {k: 600 for k in 'ninja sleepy chef bee farmer winter'.split()}
COSTUME.update({'rain': 500}); COSTUME.update(dict.fromkeys('lion dino duck detective bunny frog strawberry'.split(), 1200))
COSTUME.update(dict.fromkeys('panda king gnome pirate knight shark pumpkin cowboy'.split(), 2000))
COSTUME.update(dict.fromkeys('onsen wizard hero angel'.split(), 3500))
MOUNT = {'ladybug': 700}; MOUNT.update(dict.fromkeys('star seahorse cloud'.split(), 800))
MOUNT.update(dict.fromkeys('broom surf duckboat carpet'.split(), 1500))
MOUNT.update(dict.fromkeys('unicorn corgi plane whale'.split(), 2500))
MOUNT.update(dict.fromkeys('tub hoverbike trex ufo'.split(), 4000))
# 무료로 받는 외형 (12-01 의견 "넣음"): Look 표 Free 칸 — 무료인 것은 팔지 않음 (Price_Dia 는 남겨 둠)
FREE = dict(Costume=dict(rain='attend:7'), Mount=dict(ladybug='stage:10'))
# 기획서 3장 합계 (오픈, 비축)
TOTAL = dict(Skin=(16200, 10800), Frame=(7500, 4000), Costume=(14000, 27600), Mount=(20000, 19200))

CONFIG = [
    ('Gold_Boost_Days', 30, '방위 특권 카드(예전 골드 부스터) 기간(일)'),
    ('Gold_Boost_Mul', 2, '방위 특권 카드: 판 골드 x'),
    ('Boost_Patrol_Mul', 2, '12-01 방위 특권 카드: 순찰 골드 x (1 = 끔)'),
    ('Boost_Patrol_Hours', 24, '12-01 방위 특권 카드: 순찰 최대 시간 (Patrol_Max_Hours 보다 작으면 안 먹음)'),
    ('Boost_Stamina', 20, '12-01 방위 특권 카드: 스태미나 최대 + (Stamina_Cap 위로도 더함, 0 = 끔)'),
]
STRINGS = [
    ('shop_pick', '추천, 패스'), ('shop_pack', '주간, 월간 패키지'),
    ('boost_desc', '{0}일 동안 전투, 순찰 골드 {1}배'), ('boost_desc2', '순찰 최대 {0}시간, 스태미나 최대 +{1}'),
    ('boost_left', '{0}일 남음'), ('pass_days', '{0}일'), ('pass_daily', '매일'), ('pass_now', '바로'),
    ('limit_once', '1회 한정'), ('limit_once_done', '구매 완료'),
    ('limit_week', '이번 주 {0}/{1}'), ('limit_week_done', '이번 주 구매 완료'),
    ('pass_toast', '패스 보상 {0}'),
    ('rw_hours', '{0}시간'), ('rw_gold_h', '순찰 {0}시간 골드'),
    ('shard_rate_note', '터렛 조각은 열린 터렛 가운데 같은 확률로 나와요'),
    ('noads_name', '영구 광고 제거'),
    # 12-01 의견: 상점 4칸 · 무료 외형
    ('shop_tab_pack', '패키지'), ('free_tag', '무료'), ('later', '나중에'),
    ('free_attend', '출석 {0}번에 받아요 ({1}/{0})'), ('free_stage', '스테이지 {0} 클리어 ({1}/{0})'),
    ('free_why_attend', '출석 {0}번 선물이에요'), ('free_why_stage', '스테이지 {0} 클리어 선물이에요'),
    ('free_got_costume', '새 코스튬'), ('free_got_mount', '새 탈것'),
]


def product():
    p = os.path.join(TB, 'Shop.xlsx'); wb = load_workbook(p); ws = wb['Product']
    head = [c.value for c in ws[1]]
    if 'Group' not in head:     # 새 칸은 맨 뒤(Kind 뒤)에
        for i, n in enumerate(COLS[7:]): ws.cell(1, len(head) + 1 + i, n)
        head_style(ws)
    head = [c.value for c in ws[1]]
    for c, v in enumerate(head, 1):
        if v and str(v).startswith('[초안] 결제'):
            ws.cell(1, c, 'Product_Id = Play Console 상품 ID (한 번 만들면 못 바꿈) · Limit once / week:N(월요일 새로) / month:1 / days:N · Rewards 는 kind:값[:부위] 를 ; 로 — tools/iap1_tables.py 가 이 시트를 씀')
    for r in range(ws.max_row, 1, -1): ws.delete_rows(r)
    for i, row in enumerate(PRODUCTS, 2):
        for k, v in zip(COLS, row): ws.cell(i, head.index(k) + 1).value = v if v != '' else None
    wb.save(p); print('Product', len(PRODUCTS), '줄 · 원화 합계 확인', sum(r[3] for r in PRODUCTS))


def price(file, sheet, key, prices):
    p = os.path.join(TB, file); wb = load_workbook(p); ws = wb[sheet]
    head = [c.value for c in ws[1]]; ki, pi = head.index(key) + 1, head.index('Price_Dia') + 1
    ei = head.index('Enabled') + 1 if 'Enabled' in head else 0
    op = rs = 0; done = set()
    for r in range(2, ws.max_row + 1):
        k = ws.cell(r, ki).value
        if k in prices:
            ws.cell(r, pi).value = prices[k]; done.add(k)
            hidden = str(ws.cell(r, ei).value) == '0' if ei else k in ('boomerang', 'frost_cannon', 'flamethrower', 'plasma_saw', 'meteor_mortar', 'prism_beacon')
            if hidden: rs += prices[k]
            else: op += prices[k]
        elif k not in (None, 'basic', 'none'): raise SystemExit(f'{sheet}: 가격 없는 줄 {k}')
    assert done == set(prices), (sheet, set(prices) - done)
    assert (op, rs) == TOTAL[sheet], (sheet, op, rs, TOTAL[sheet])
    if sheet in FREE:
        head = [c.value for c in ws[1]]
        fi = (head.index('Free') if 'Free' in head else head.index(None)) + 1     # 메모 앞 빈 칸을 씀
        ws.cell(1, fi).value = 'Free'; head_style(ws)
        for r in range(2, ws.max_row + 1): ws.cell(r, fi).value = FREE[sheet].get(ws.cell(r, ki).value)
    wb.save(p); print(sheet, len(done), '줄 · 오픈', op, '· 비축', rs, '= 기획서 합계와 같음')


if __name__ == '__main__':
    product()
    price('Skin.xlsx', 'Skin', 'Turret', SKIN)
    price('Frame.xlsx', 'Frame', 'Id', FRAME)
    price('Look.xlsx', 'Costume', 'Id', COSTUME)
    price('Look.xlsx', 'Mount', 'Id', MOUNT)
    p = os.path.join(TB, 'Config.xlsx'); wb = load_workbook(p)
    print('Config', upsert(wb['Config'], 'Key', [dict(Key=k, Value=v, Note=n) for k, v, n in CONFIG])); wb.save(p)
    p = os.path.join(TB, 'String.xlsx'); wb = load_workbook(p)
    print('String', upsert(wb['String'], 'Key', [dict(Key=k, KO=v) for k, v in STRINGS])); wb.save(p)
