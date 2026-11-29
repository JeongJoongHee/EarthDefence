# -*- coding: utf-8 -*-
"""11-29 「터렛_강화카드_6축_선정안.html」(Antigravity 확정안, 키 earthdef-card-6axis-1128) 게임 반영 — 표 쪽
 오픈 12종 터렛마다 일반 6 + 돌파 2 + 연계 4 = 12장 (144장). 새 터렛 카드(new_*) · 콤보 카드(cb_*)는 그대로.
 기본 개편 2종: 끈끈이 드론 = 원형 점액질 (Config Drone_Slime 1, 0 = 예전 감속선) · 벼락탑 = 단발 강타 낙뢰 (Bolt_Single 1, 0 = 예전 지속 낙뢰)
 문서에 숫자가 없는 것은 문서 4장 "권장" 값 또는 처음 값 (Config — Gemini 검토용, 보고서 표에 적음)
사용: PYTHONUTF8=1 python tools/card6_tables.py   (다시 돌려도 같은 값 — 줄 Id 기준으로 덮어씀) → 표 변환은 Unity 배치
주아 글꼴에 '…' '·' '—' '×' '→' 없음 → 화면 글자(Name · Desc)에 안 씀"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase2_tables import TB
from fix9_tables import upsert
from fix12_tables import card, delete_rows
from openpyxl import load_workbook

OPEN12 = ['guardian', 'rail', 'laser', 'drone', 'hive', 'missile', 'bolt', 'cannon', 'focus', 'vortex', 'wheel', 'tesla']


def N(id, tur, name, desc, mx, *stats, w=10): return card(id, tur, 'normal', '', name, desc, mx, w, '', '', *stats)
def B(id, tur, line, name, desc, *stats): return card(id, tur, 'break', line, name, desc, 1, 10, '', '', *stats)
def C(id, tur, line, req, name, desc, *stats): return card(id, tur, 'chain', line, name, desc, 1, 10, '', req, *stats)


CARDS = [
    # ---------------------------------------------------------------- 1. 대장 카피 (물리)
    N('g_dmg', 'guardian', '탄환 강화', '총알 피해 +50%', 3, ('dmg', 50), w=14),
    N('g_shotgun', 'guardian', '근접 샷건 전환', '사거리 1/3, 쿨타임 3배 대신 부채꼴 산탄 10발', 1, ('shotgun', 1)),
    N('g_dmg2', 'guardian', '고출력 탄환', '총알 피해 +100%', 1, ('dmg', 100), w=5),
    N('g_rate', 'guardian', '속사', '연사 속도 +20%', 3, ('cd', 20)),
    N('g_stand', 'guardian', '거점 사격 태세', '2초 이상 멈춰 있으면 치명 확률 +25%', 2, ('stand_crit', 25)),
    N('g_pierce', 'guardian', '관통탄', '총알이 적 1마리를 더 꿰뚫음', 3, ('pierce', 1)),
    B('g_bA', 'guardian', 'A', '폭발탄', '맞히면 10% 확률로 총알 피해 1.5배의 작은 폭발', ('explode', 0.1), ('explode_mul', 1.5)),
    C('g_cA1', 'guardian', 'A', 'g_bA', '폭발 확장', '폭발 범위 +100%', ('explode_area', 100)),
    C('g_cA2', 'guardian', 'A', 'g_bA', '폭발 강화', '폭발 피해 +50%, 폭발 확률 +10%', ('explode_dmg', 50), ('explode', 0.1)),
    B('g_bB', 'guardian', 'B', '충전 사격', '맞힐 때마다 충전, 가득 차면 5초 동안 충전탄', ('charge', 1)),
    C('g_cB1', 'guardian', 'B', 'g_bB', '이동 충전', '좌우로 움직이는 동안 충전 속도 +100%', ('charge_move', 100)),
    C('g_cB2', 'guardian', 'B', 'g_bB', '충전탄 추가', '충전탄을 쏠 때 탄 +1', ('charge_add', 1)),
    # ---------------------------------------------------------------- 2. 관통포 (물리)
    N('r_skewer', 'rail', '꼬치구이 보너스', '한 발로 4마리 이상 꿰뚫으면 장전 쿨타임 60% 돌려받음', 1, ('skewer', 0.6)),
    N('r_dmg', 'rail', '탄약 강화', '포탄 피해 +50%', 3, ('dmg', 50)),
    N('r_shot', 'rail', '추가 소형 포탄', '쏜 뒤 50% 피해 작은 포탄 1발 더', 2, ('followup', 1), ('followup_mul', 0.5)),
    N('r_up', 'rail', '파워 관통 개량', '포탄 피해 +30%, 관통 +3', 1, ('dmg', 30), ('pierce', 3)),
    N('r_accel', 'rail', '관통 가속탄', '적을 1마리 꿰뚫을 때마다 포탄 피해 +20%', 2, ('pierce_ramp', 20)),
    N('r_dmg2', 'rail', '탄약 강화+', '포탄 피해 +100%', 1, ('dmg', 100), w=5),
    B('r_bA', 'rail', 'A', '폭발 포탄', '포탄이 꿰뚫는 자리마다 충격 폭발', ('explode', 1)),
    C('r_cA1', 'rail', 'A', 'r_bA', '충격 확산', '폭발 범위 +60%', ('explode_area', 60)),
    C('r_cA2', 'rail', 'A', 'r_bA', '충격 강화', '관통 폭발 피해 +100%', ('explode_dmg', 100)),
    B('r_bB', 'rail', 'B', '분열탄', '처음 맞히면 좌우로 갈라지는 작은 관통 포탄 2개', ('split', 2)),
    C('r_cB1', 'rail', 'B', 'r_bB', '분열 강화', '작은 포탄 +2 (총 4발)', ('split', 2)),
    C('r_cB2', 'rail', 'B', 'r_bB', '분열 숙련', '작은 포탄 피해 +100%, 관통 +2', ('split_dmg', 100), ('split_pierce', 2)),
    # ---------------------------------------------------------------- 3. 레이저 포 (빛)
    N('l_dur', 'laser', '안정 에너지', '쏘는 시간 +30%', 3, ('dur', 30)),
    N('l_dmg', 'laser', '레이저 증폭', '레이저 피해 +50%', 3, ('dmg', 50)),
    N('l_finish', 'laser', '오버차지 피니시', '레이저가 꺼질 때 광선 전체가 한 번에 폭발', 2, ('laser_finish', 1)),
    N('l_mirror', 'laser', '광자 거울 드론', '전장에 거울을 띄워 닿은 레이저가 3갈래로 산란', 2, ('mirror', 1)),
    N('l_lens', 'laser', '수렴 렌즈', '레이저 폭 절반, 치명 확률 +30%, 보스 피해 +100%', 1, ('lens', 1), ('crit', 30), ('boss_dmg', 100)),
    N('l_cd', 'laser', '빠른 냉각', '공격 속도 +20%', 2, ('cd', 20)),
    B('l_bA', 'laser', 'A', '갈래 레이저', '보조 레이저 1줄 더 (피해 50%)', ('beam_split', 1)),
    C('l_cA1', 'laser', 'A', 'l_bA', '둔화 레이저', '레이저에 맞은 적 둔화 +30%', ('slow', 30)),
    C('l_cA2', 'laser', 'A', 'l_bA', '갈래 추가', '보조 레이저 1줄 더 (총 3줄)', ('beam_split', 1)),
    B('l_bB', 'laser', 'B', '휘두르기 레이저', '왼쪽 칸이면 왼쪽에서 오른쪽으로, 오른쪽 칸이면 반대로 전장을 한 번 휩쓸어요', ('sweep', 1)),
    C('l_cB1', 'laser', 'B', 'l_bB', '약점 노출', '광선에 지져진 적이 받는 피해 +25%', ('vuln', 25)),
    C('l_cB2', 'laser', 'B', 'l_bB', '휘두르기 강화', '레이저 피해 +50%', ('dmg', 50)),
    # ---------------------------------------------------------------- 4. 끈끈이 드론 (중력) — 원형 점액질
    N('d_sub', 'drone', '보조 점액 투하', '보조 원형 점액 1개 더', 2, ('sub_slime', 1)),
    N('d_acid', 'drone', '산성 점액 피해', '점액 안 적에게 틱마다 공격력 25% 피해', 2, ('slime_dmg', 25)),
    N('d_slow', 'drone', '강력 감속 점액', '점액 감속 +20%', 3, ('slime_slow', 20)),
    N('d_cd', 'drone', '빠른 재배치', '공격 속도 +20%', 2, ('cd', 20)),
    N('d_dur', 'drone', '점액 지속 연장', '점액 지속 시간 +30%', 2, ('dur', 30)),
    N('d_vuln', 'drone', '부식 점액', '점액 안 적이 받는 피해 +30%', 1, ('slime_vuln', 30)),
    B('d_bA', 'drone', 'A', '점액 제압', '느린 적일수록 점액 피해 최대 +150%', ('dmg_by_slow', 150)),
    C('d_cA1', 'drone', 'A', 'd_bA', '점액 사폭', '점액 안에서 죽은 적이 주변에 폭발 피해', ('slime_pop', 1)),
    C('d_cA2', 'drone', 'A', 'd_bA', '점액 틱 강화', '점액 틱 피해 +50%', ('dmg', 50)),
    B('d_bB', 'drone', 'B', '보조 점액 추가', '출격마다 보조 원형 점액 1개 더', ('sub_slime', 1)),
    C('d_cB1', 'drone', 'B', 'd_bB', '보조 점액 확장', '보조 점액 크기 +25%', ('sub_area', 25)),
    C('d_cB2', 'drone', 'B', 'd_bB', '진동 점액', '점액 틱마다 5% 확률로 마비', ('paralyze', 0.05)),
    # ---------------------------------------------------------------- 5. 벌집 (중력)
    N('h_wasp', 'hive', '자폭 말벌 전환', '벌이 7번 쏘는 대신 강한 한 방으로 터져요', 1, ('wasp', 1)),
    N('h_alarm', 'hive', '긴급 벌집 개방', '적이 기지 가까이 오면 쿨타임 무시하고 벌 5마리 출격 (2분마다)', 1, ('alarm', 1)),
    N('h_dmg', 'hive', '군집 공습', '벌 피해 +50%', 3, ('dmg', 50)),
    N('h_count', 'hive', '밀집 군집', '작은 벌 1마리 더 (기본 벌의 60% 피해)', 2, ('sub_bee', 1)),
    N('h_mark', 'hive', '집중 마킹 페로몬', '같은 적을 10번 때리면 모든 벌이 2배 빠르게 그 적에게', 1, ('pheromone', 1)),
    N('h_cd', 'hive', '빠른 부화', '공격 속도 +20%', 2, ('cd', 20)),
    B('h_bA', 'hive', 'A', '추격 추가 피해', '벌에 맞은 적이 3초 동안 받는 피해 +25%', ('sting', 25)),
    C('h_cA1', 'hive', 'A', 'h_bA', '추가 피해 증폭', '추가 피해 +25% (총 50%)', ('sting', 25)),
    C('h_cA2', 'hive', 'A', 'h_bA', '지속 시간 연장', '추가 피해 시간 3초에서 5초로', ('sting_time', 2)),
    B('h_bB', 'hive', 'B', '작은 벌 부화', '출격마다 작은 벌 1마리 더', ('sub_bee', 1)),
    C('h_cB1', 'hive', 'B', 'h_bB', '작은 벌 증원', '작은 벌 1마리 더', ('sub_bee', 1)),
    C('h_cB2', 'hive', 'B', 'h_bB', '작은 벌 강화', '작은 벌 피해 +60%', ('sub_dmg', 60)),
    # ---------------------------------------------------------------- 6. 유도 미사일 (화염)
    N('m_dmg', 'missile', '미사일 부스트', '미사일 피해 +50%', 3, ('dmg', 50)),
    N('m_impact', 'missile', '강력 충격', '미사일 피해 +100%', 1, ('dmg', 100), w=5),
    N('m_area', 'missile', '폭발 확산', '폭발 범위 +30%', 3, ('area', 30)),
    N('m_shot', 'missile', '일제 미사일', '미사일 1발 더 (80% 피해)', 2, ('followup', 1), ('followup_mul', 0.8)),
    N('m_arc', 'missile', '고공 선회 가속', '크게 돌아 날수록 위력이 올라 최대 +120%', 1, ('arc', 120)),
    N('m_cd', 'missile', '빠른 발사', '공격 속도 +20%', 2, ('cd', 20)),
    B('m_bA', 'missile', 'A', '소형 미사일', '폭발 뒤 주변 적을 쫓는 작은 미사일 3발', ('split', 3)),
    C('m_cA1', 'missile', 'A', 'm_bA', '미사일 증폭', '작은 미사일 +3 (총 6발)', ('split', 3)),
    C('m_cA2', 'missile', 'A', 'm_bA', '열 탄두', '작은 미사일 피해 +100%', ('split_dmg', 100)),
    B('m_bB', 'missile', 'B', '단일 집중 유도탄', '한 적만 노리는 강한 유도탄, 그 적이 먼저 죽으면 남은 미사일은 사라져요', ('focus_missile', 1)),
    C('m_cB1', 'missile', 'B', 'm_bB', '집중 탄두 강화', '미사일 피해 +50%', ('dmg', 50)),
    C('m_cB2', 'missile', 'B', 'm_bB', '보조 유도탄 추가', '작은 미사일 1발 더 (80% 피해)', ('followup', 1), ('followup_mul', 0.8)),
    # ---------------------------------------------------------------- 7. 벼락탑 (번개) — 단발 강타
    N('b_arc', 'bolt', '쌍둥이 아크 방전', '낙뢰가 2개 이상 떨어지면 그 사이 적 0.5초 마비', 1, ('bolt_arc', 0.5)),
    N('b_double', 'bolt', '이중 낙뢰', '20% 확률로 낙뢰 2개 동시', 1, ('double_bolt', 0.2)),
    N('b_exec', 'bolt', '고전압 처형 낙뢰', '체력 80% 이상인 적에게 낙뢰 피해 2배', 1, ('hp_hi_dmg', 100)),
    N('b_cd', 'bolt', '신속 낙뢰', '공격 속도 +20%', 3, ('cd', 20)),
    N('b_dmg', 'bolt', '번개 부스트', '낙뢰 피해 +50%', 3, ('dmg', 50)),
    N('b_copper', 'bolt', '구리선 전도', '낙뢰 가까운 아군 타워가 충전되어 다음 공격 피해 1.2배', 1, ('copper', 20)),
    B('b_bA', 'bolt', 'A', '추가 낙뢰', '20% 확률로 낙뢰 1개 더', ('extra_bolt', 0.2)),
    C('b_cA1', 'bolt', 'A', 'b_bA', '낙뢰 확률 증폭', '추가 낙뢰 확률 +20% (총 40%)', ('extra_bolt', 0.2)),
    C('b_cA2', 'bolt', 'A', 'b_bA', '감전 마비', '낙뢰에 맞으면 30% 확률로 1초 마비', ('paralyze', 0.3)),
    B('b_bB', 'bolt', 'B', '고전압 초강타', '낙뢰 피해 +100%', ('dmg', 100)),
    C('b_cB1', 'bolt', 'B', 'b_bB', '추격 2차 낙뢰', '맞은 적에게 80% 피해 낙뢰 1번 더 (죽었으면 다른 적)', ('chase_bolt', 0.8)),
    C('b_cB2', 'bolt', 'B', 'b_bB', '확정 마비 낙뢰', '낙뢰에 맞은 적 1초 확정 마비', ('para_sure', 1)),
    # ---------------------------------------------------------------- 8. 쾅쾅 대포 (물리)
    N('c_bowl', 'cannon', '볼링 포탄', '밀려난 적이 뒤의 적과 부딪혀 연쇄 피해, 밀어내기 +25%', 2, ('bowling', 1), ('knock', 25)),
    N('c_close', 'cannon', '초근접 영거리 포격', '가까운 적일수록 폭발 피해와 밀어내기 최대 +25%', 2, ('close_bonus', 25)),
    N('c_dmg', 'cannon', '강력 폭발', '포탄 피해 +50%', 3, ('dmg', 50)),
    N('c_wide', 'cannon', '광폭 포격', '포탄 피해 -10% 대신 폭발 범위 +20%', 1, ('dmg', -10), ('area', 20)),
    N('c_dmg2', 'cannon', '강력 폭발+', '포탄 피해 +100%', 1, ('dmg', 100), w=5),
    N('c_cd', 'cannon', '빠른 장전', '공격 속도 +20%', 2, ('cd', 20)),
    B('c_bA', 'cannon', 'A', '산탄 포화', '쏜 뒤 꿰뚫는 산탄 5발', ('scatter', 5)),
    C('c_cA1', 'cannon', 'A', 'c_bA', '추가 장전', '산탄 +3 (총 8발)', ('scatter', 3)),
    C('c_cA2', 'cannon', 'A', 'c_bA', '산탄 강화', '산탄 피해 +100%', ('scatter_dmg', 100)),
    B('c_bB', 'cannon', 'B', '철갑 적색 포탄', '느리게 쏘는 작은 빨간 포탄, 폭발 대신 직격 피해 3배', ('ap_shell', 1)),
    C('c_cB1', 'cannon', 'B', 'c_bB', '사거리 확장', '사거리 +35%', ('range', 35)),
    C('c_cB2', 'cannon', 'B', 'c_bB', '치명 철갑', '치명 확률 +30%', ('crit', 30)),
    # ---------------------------------------------------------------- 9. 집중 빔 (빛)
    N('f_dmg', 'focus', '빔 강화', '빔 피해 +50%', 3, ('dmg', 50)),
    N('f_rope', 'focus', '빛의 밧줄', '빔이 붙은 적을 크게 늦추고 천천히 뒤로 밀어요', 1, ('rope', 1)),
    N('f_dmg2', 'focus', '빔 강화+', '빔 피해 +100%', 1, ('dmg', 100), w=5),
    N('f_cd', 'focus', '고주파 빔', '공격 속도 +20%', 2, ('cd', 20)),
    N('f_melt', 'focus', '열폭주 멜트다운', '5초 넘게 붙으면 피해 2배, 처치하면 3초 과열', 1, ('meltdown', 1)),
    N('f_link', 'focus', '보조 연결 빔', '맞은 적 옆 적에게 보조 빔 1줄 (60% 피해)', 1, ('link_beam', 1)),
    B('f_bA', 'focus', 'A', '집중 누적', '한 적에 오래 붙을수록 빔 피해 최대 +200%', ('focus_ramp', 200)),
    C('f_cA1', 'focus', 'A', 'f_bA', '누적 유지', '처치하고 바로 다음 적에 이으면 누적 유지 (빔이 끊기면 초기화)', ('focus_keep', 1)),
    C('f_cA2', 'focus', 'A', 'f_bA', '극한 집중', '누적 최대 +200% 더 (최대 +400%)', ('focus_ramp', 200)),
    B('f_bB', 'focus', 'B', '원형 빔 공간', '빔에 맞는 적 둘레 원형 공간, 주변 적에게 20% 피해', ('beam_aoe', 1)),
    C('f_cB1', 'focus', 'B', 'f_bB', '원형 공간 확장', '원형 빔 공간 크기 +35%', ('aoe_area', 35)),
    C('f_cB2', 'focus', 'B', 'f_bB', '원형 공간 증폭', '원형 빔 공간 피해 +20% (총 40%)', ('aoe_dmg', 20)),
    # ---------------------------------------------------------------- 10. 소용돌이포 (중력)
    N('v_crush', 'vortex', '밀집 압착 파쇄', '소용돌이 안 적 1마리마다 안의 적 모두 피해 +15%', 1, ('crush', 15)),
    N('v_area', 'vortex', '광역 장', '소용돌이 범위 +20%', 2, ('area', 20)),
    N('v_tele', 'vortex', '중력 웰 텔레포트', '가운데에 1.5초 갇힌 적을 30% 확률로 화면 위로 보내요', 1, ('teleport', 0.3)),
    N('v_dur', 'vortex', '연장 장', '소용돌이 지속 시간 +50%', 2, ('dur', 50)),
    N('v_dmg', 'vortex', '고출력 장', '소용돌이 피해 +50%', 3, ('dmg', 50)),
    N('v_cd', 'vortex', '빠른 회전', '공격 속도 +20%', 2, ('cd', 20)),
    B('v_bA', 'vortex', 'A', '소형 소용돌이', '쏠 때 30% 확률로 작은 소용돌이 2개 더', ('mini_vortex', 0.3)),
    C('v_cA1', 'vortex', 'A', 'v_bA', '추가 사출 확률', '작은 소용돌이 확률 +20% (총 50%)', ('mini_vortex', 0.2)),
    C('v_cA2', 'vortex', 'A', 'v_bA', '소형 범위 확장', '작은 소용돌이 범위 +30%', ('mini_area', 30)),
    B('v_bB', 'vortex', 'B', '중력 폭발', '소용돌이가 끝날 때 모은 적에게 큰 폭발', ('vortex_burst', 1)),
    C('v_cB1', 'vortex', 'B', 'v_bB', '폭발 확장', '중력 폭발 범위 +60%', ('burst_area', 60)),
    C('v_cB2', 'vortex', 'B', 'v_bB', '폭발 강화', '중력 폭발 피해 +100%', ('burst_dmg', 100)),
    # ---------------------------------------------------------------- 11. 불바퀴 (화염)
    N('w_dmg', 'wheel', '불바퀴 강화', '불바퀴 피해 +50%', 3, ('dmg', 50)),
    N('w_size', 'wheel', '크기 강화', '불바퀴 크기 +20%', 2, ('area', 20)),
    N('w_shot', 'wheel', '미니 불바퀴 추가', '쏜 뒤 미니 불바퀴 1개 더 (80% 피해)', 1, ('followup', 1), ('followup_mul', 0.8)),
    N('w_accel', 'wheel', '반사 가속 휠', '벽이나 방어막에 튕길 때마다 빨라져요', 2, ('bounce_speed', 12)),
    N('w_tire', 'wheel', '불꽃 타이어 마찰', '보스나 큰 적에 닿으면 1.2초 제자리에서 헛돌며 연타', 1, ('tire', 1)),
    N('w_cd', 'wheel', '빠른 점화', '공격 속도 +20%', 2, ('cd', 20)),
    B('w_bA', 'wheel', 'A', '불꽃 자국', '지나간 자리에 2초 불길', ('wheel_trail', 1)),
    C('w_cA1', 'wheel', 'A', 'w_bA', '타오르는 자국', '불길 피해 +60%', ('trail_dmg', 60)),
    C('w_cA2', 'wheel', 'A', 'w_bA', '자국 연장', '불길 시간 +100% (4초)', ('trail_dur', 100)),
    B('w_bB', 'wheel', 'B', '용융 방어 파쇄', '불바퀴에 맞은 적 3초 동안 방어력 20% 감소', ('shred', 20)),
    C('w_cB1', 'wheel', 'B', 'w_bB', '방어 파쇄 강화', '방어력 감소 30%로', ('shred', 10)),
    C('w_cB2', 'wheel', 'B', 'w_bB', '파쇄 지속 연장', '방어력 감소 시간 +2초 (총 5초)', ('shred_time', 2)),
    # ---------------------------------------------------------------- 12. 찌릿 코일 (번개)
    N('t_bounce', 'tesla', '전기 체인 확장', '번개 튕김 +2 (두 번째는 +1)', 2, ('bounce_step', 1)),
    N('t_dmg2', 'tesla', '전기 부스트+', '번개 폭발 피해 +100%', 1, ('dmg', 100), w=5),
    N('t_strip', 'tesla', '자기장 보호막 분쇄', '번개 폭발에 맞은 적의 장갑을 바로 없애요', 1, ('armor_strip', 1)),
    N('t_dmg', 'tesla', '전기 부스트', '번개 폭발 피해 +50%', 3, ('dmg', 50)),
    N('t_cd', 'tesla', '전기 가속', '공격 속도 +20%', 2, ('cd', 20)),
    N('t_area', 'tesla', '전기 간섭', '폭발 범위 +30%, 10% 확률로 마비', 1, ('area', 30), ('paralyze', 0.1)),
    B('t_bA', 'tesla', 'A', '보조 번개 방출', '15% 확률로 작은 번개 1개 더 (60% 피해)', ('mini_bolt', 0.15)),
    C('t_cA1', 'tesla', 'A', 't_bA', '보조 번개 확률', '작은 번개 확률 +15% (총 30%)', ('mini_bolt', 0.15)),
    C('t_cA2', 'tesla', 'A', 't_bA', '보조 번개 강화', '작은 번개 피해 +40%', ('mini_dmg', 40)),
    B('t_bB', 'tesla', 'B', '고압 감전 마비', '번개에 맞으면 10% 확률로 마비', ('paralyze', 0.1)),
    C('t_cB1', 'tesla', 'B', 't_bB', '감전 확률 증폭', '마비 확률 +10% (총 20%)', ('paralyze', 0.1)),
    C('t_cB2', 'tesla', 'B', 't_bB', '전자기 장갑 약화', '번개에 맞은 적 방어력 20% 감소', ('shred', 20)),
]

# 콤보 카드 글자만 (드론 = 점액)
CARD_EDIT = [
    dict(Id='cb_d_b', Desc='점액 안에서 죽으면 30% 확률로 작은 낙뢰'),
    dict(Id='cb_d_m', Desc='점액에 맞은 적 화상'),
]

CONFIG = [
    # 대장 카피
    ('Shotgun_Range_Mul', 0.3333, '11-29 근접 샷건 전환: 사거리 배율 (문서 "사거리 1/3")'),
    ('Shotgun_Cd_Mul', 3, '11-29 근접 샷건: 쿨타임 배율 (문서 "쿨타임 3배")'),
    ('Shotgun_Pellets', 10, '11-29 근접 샷건: 부채꼴 산탄 수'),
    ('Shotgun_Spread', 70, '11-29 근접 샷건: 부채꼴 전체 각도(도) — 처음 값'),
    ('Stand_Time', 2, '11-29 거점 사격 태세: 이만큼(초) 멈춰 있으면 치명 확률 + (카드 값 회당 +25% = 문서 권장)'),
    # 관통포
    ('Skewer_Count', 4, '11-29 꼬치구이 보너스: 한 발로 이만큼 꿰뚫으면 쿨타임 반환'),
    # 레이저
    ('Laser_Split_Mul', 0.5, '11-29 갈래 레이저 보조 레이저 피해 배율 (문서 50%, 예전 0.6)'),
    ('Laser_Finish_Rate', 150, '11-29 오버차지 피니시: 꺼질 때 광선 폭발 피해 %ATK (카드 1장마다) — 처음 값'),
    ('Mirror_Rate', 0.5, '11-29 광자 거울: 산란 레이저 피해 배율 — 처음 값'),
    ('Mirror_Len', 6, '11-29 광자 거울: 산란 레이저 길이(칸)'),
    ('Lens_Width', 0.5, '11-29 수렴 렌즈: 레이저 폭 배율 (문서 "절반")'),
    ('Sweep_From', 160, '11-29 휘두르기 레이저: 왼쪽 칸이 휩쓰는 시작 각(도) — 오른쪽 칸은 거꾸로'),
    ('Sweep_To', 20, '11-29 휘두르기 레이저: 휩쓰는 끝 각(도)'),
    # 드론
    ('Drone_Slime', 1, '11-29 끈끈이 드론 개편: 1 = 원형 점액질 · 0 = 예전 감속선'),
    ('Drone_Slime_R', 1.5, '11-29 원형 점액 반지름(칸) — 처음 값'),
    ('Drone_Slime_Slow', 0.35, '11-29 점액 안 적 둔화 (예전 감속선 값 그대로)'),
    ('Drone_Slime_Slow_Cap', 0.85, '11-29 점액 감속 최대 (강력 감속 점액 3장 = 0.95 → 여기서 멈춤)'),
    ('Drone_Slime_Base_Dmg', 1, '11-29 점액 기본 틱 피해 (1 = 예전 드론 피해 그대로 · 0 = 문서대로 감속만, 산성 점액 카드로만 피해)'),
    ('Drone_Sub_R_Mul', 0.75, '11-29 보조 점액 크기 배율 — 처음 값'),
    ('Drone_Fly_Slime', 0.45, '11-29 드론이 점액 자리까지 날아가는 시간(초)'),
    ('Slime_Pop_R', 1.0, '11-29 점액 사폭 폭발 반지름 — 처음 값'),
    ('Slime_Pop_Rate', 80, '11-29 점액 사폭 폭발 피해 %ATK — 처음 값'),
    # 벌집
    ('Wasp_Mul', 8, '11-29 자폭 말벌: 한 방 피해 = 벌 1번 피해 x 이 값 (기본 벌 7번보다 조금 셈) — 처음 값'),
    ('Wasp_Blast', 0.4, '11-29 자폭 말벌: 터질 때 둘레 폭발 = 한 방 피해 x 이 값'),
    ('Hive_Alarm_Cd', 120, '11-29 긴급 벌집 개방 재발동 쿨타임(초, 문서 2분)'),
    ('Hive_Alarm_Bees', 5, '11-29 긴급 벌집 개방 벌 수'),
    ('Pheromone_Hits', 10, '11-29 집중 마킹 페로몬: 같은 적을 이만큼 때리면 표식'),
    ('Pheromone_Speed', 2, '11-29 페로몬 표식 적에게 가는 벌 속도 배율'),
    ('Hive_Sub_Mul', 0.6, '11-29 작은 벌 피해 = 기본 벌 x 이 값 (문서 60%)'),
    ('Sting_Time', 3, '11-29 추격 추가 피해(돌파 A) 기본 시간(초)'),
    # 미사일
    ('Missile_Arc_Time', 1.6, '11-29 고공 선회 가속: 이만큼(초) 날면 위력 최대 — 처음 값'),
    ('Missile_Arc_Deg', 75, '11-29 고공 선회 가속: 처음에 바깥으로 꺾는 각(도)'),
    ('Missile_Focus_Mul', 1.3, '11-29 단일 집중 유도탄: 폭발 대신 직격 = (Rate + Rate2) x 이 값 — 처음 값'),
    # 벼락탑
    ('Bolt_Single', 1, '11-29 벼락탑 개편: 1 = 단발 강타 낙뢰 · 0 = 예전 지속 낙뢰'),
    ('Bolt_Strike_Mul', 5, '11-29 단발 낙뢰 한 번 피해 = Rate x 이 값 (예전 2초 동안 0.4초마다 = 5번 → 같은 피해)'),
    ('Bolt_Flash', 0.3, '11-29 단발 낙뢰 보이는 시간(초)'),
    ('Copper_Window', 1.5, '11-29 구리선 전도: 충전된 타워가 쏜 뒤 이 시간(초) 동안 피해 x1.2'),
    ('Chase_Delay', 0.35, '11-29 추격 2차 낙뢰가 떨어지는 간격(초)'),
    ('Bolt_Sure_Para', 1, '11-29 확정 마비 낙뢰 마비 시간(초, 보스는 안 걸림)'),
    # 대포
    ('Bowl_Rate', 60, '11-29 볼링 포탄: 부딪힌 적 피해 %ATK (카드 1장마다) — 처음 값'),
    ('Bowl_Depth', 2, '11-29 볼링 포탄: 연쇄로 부딪히는 단계 수'),
    ('Cannon_AP_Cd', 1.4, '11-29 철갑 적색 포탄: 쿨타임 배율 (문서 "공격 속도가 느려지는") — 처음 값'),
    ('Cannon_AP_Mul', 3, '11-29 철갑 적색 포탄: 직격 피해 배율 (문서 3배)'),
    # 집중 빔
    ('Focus_Rope_Slow', 0.6, '11-29 빛의 밧줄 둔화 — 처음 값'),
    ('Focus_Rope_Push', 0.35, '11-29 빛의 밧줄: 1초에 뒤로 미는 칸 — 처음 값'),
    ('Melt_Time', 5, '11-29 열폭주 멜트다운: 한 적에 이만큼(초) 붙으면'),
    ('Melt_Mul', 2, '11-29 열폭주 피해 배율 (문서 3배 → 2배)'),
    ('Melt_Cool', 3, '11-29 열폭주로 처치하면 과열(초)'),
    ('Focus_Link_Mul', 0.6, '11-29 보조 연결 빔 피해 배율 (문서 60%)'),
    ('Focus_Aoe_R', 1.2, '11-29 원형 빔 공간 반지름(칸) — 처음 값'),
    ('Focus_Aoe_Mul', 0.2, '11-29 원형 빔 공간 피해 = 빔 x 이 값 (문서 20%, 증폭 카드 +20%p)'),
    # 소용돌이
    ('Crush_Max', 10, '11-29 밀집 압착 파쇄: 셀 적 최대 (10마리 = +150%)'),
    ('Tele_Time', 1.5, '11-29 중력 웰 텔레포트: 가운데에 이만큼(초) 있으면 한 번 굴림'),
    ('Mini_Vortex_R', 0.6, '11-29 작은 소용돌이 크기 배율 — 처음 값'),
    ('Mini_Vortex_Mul', 0.5, '11-29 작은 소용돌이 피해 배율 — 처음 값'),
    # 불바퀴
    ('Wheel_Bounce_Speed_Max', 2, '11-29 반사 가속 휠: 처음 속도의 최대 배율'),
    ('Tire_Time', 1.2, '11-29 불꽃 타이어 마찰: 제자리 헛도는 시간(초)'),
    ('Tire_Cool', 1.5, '11-29 불꽃 타이어 마찰 다시 걸리기까지(초)'),
    ('Tire_Tick_Mul', 0.5, '11-29 헛도는 동안 틱 간격 배율 (0.5 = 2배 자주)'),
    ('Shred_Time', 3, '11-29 방어력 감소(불바퀴 · 코일) 기본 시간(초)'),
    # 코일
    ('Tesla_Mini_Mul', 0.6, '11-29 보조 번개 피해 배율 (문서 60%)'),
]

TURRET_EDIT = [
    dict(Id='drone', Desc='적이 몰린 곳에 원형 점액을 뿌림',
         Info='드론이 적이 많이 몰린 곳에 끈끈한 원형 점액을 뿌려요. 점액 안의 적은 느려지고 피해를 받아요.'),
    dict(Id='bolt', Desc='세로줄에 쾅! 단발 강타 낙뢰',
         Info='적이 있는 세로줄에 강한 낙뢰를 한 번에 쾅 떨어뜨려 그 줄의 모든 적을 맞혀요. 사거리가 가장 길어요.'),
]
CHIP_EDIT = [dict(Id='tc_bolt_sp', Desc='벼락탑 낙뢰 마비 확률 +{0}')]


if __name__ == '__main__':
    ids = {c['Id'] for c in CARDS}
    assert len(CARDS) == 144 and len(ids) == 144, (len(CARDS), len(ids))
    for t in OPEN12:
        k = [c['Kind'] for c in CARDS if c['Turret'] == t]
        assert (k.count('normal'), k.count('break'), k.count('chain')) == (6, 2, 4), (t, k)
    bad = set('…·—×→∞◀▶')
    for c in CARDS:
        assert not (set(c['Name'] + c['Desc']) & bad), c['Id']

    p = os.path.join(TB, 'Card.xlsx'); wb = load_workbook(p); ws = wb['Card']
    head = [c.value for c in ws[1]]
    ki, ti, kd = head.index('Id') + 1, head.index('Turret') + 1, head.index('Kind') + 1
    old = [ws.cell(r, ki).value for r in range(2, ws.max_row + 1)
           if ws.cell(r, ti).value in OPEN12 and ws.cell(r, kd).value in ('normal', 'break', 'chain') and ws.cell(r, ki).value not in ids]
    print('Card 지움', delete_rows(ws, 'Id', set(old)), sorted(old))
    print('Card', upsert(ws, 'Id', CARDS))
    print('Card 콤보 글자', upsert(ws, 'Id', CARD_EDIT))
    wb.save(p)

    p = os.path.join(TB, 'Config.xlsx'); wb = load_workbook(p); ws = wb.active
    print('Config', upsert(ws, 'Key', [dict(Key=k, Value=v, Note=n) for k, v, n in CONFIG])); wb.save(p)
    p = os.path.join(TB, 'Turret.xlsx'); wb = load_workbook(p); ws = wb['Turret']
    print('Turret', upsert(ws, 'Id', TURRET_EDIT)); wb.save(p)
    p = os.path.join(TB, 'Chip.xlsx'); wb = load_workbook(p); ws = wb['Chip']
    print('Chip', upsert(ws, 'Id', CHIP_EDIT)); wb.save(p)
    print('ok')
