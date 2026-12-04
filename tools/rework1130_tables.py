# -*- coding: utf-8 -*-
"""11-30 「밸런스_검증_및_리밸런싱_기획명세.html」(Antigravity, 키 earthdef-bal-rework-1130) 게임 반영 — 표 쪽
 사용자 결정: 방안 B(첫 레벨업 약점 보장 + 무료 새로고침 1) · 곱연산 분리 추천대로 · 스테이지 1 제안대로 · 타워/카드 채택 · 상성/기믹 채택
 11-30 밤 2차 보정 값(요청 사항/밸런스_2차_보정_적용명세.md)을 같은 표에 합침 — 바뀐 Config 는 R2 · 터렛 6종 · 카드 3장 · 적 2종
 12-01 11차 = Claude 직접 조정(사용자 허락, 밸런스_11차_직접조정_결과.html) — 바뀐 Config 는 R11 (10차 R10 · 9차 R9 · 8차 R8 · 7차 R7 · 6차 R6 · 5차 R5 · 4차 R4 · 3차 R3) · 터렛 9종 · 카드 15장 · 적 11종
 문서에 숫자 · 배치가 없는 것은 처음 값 (주석 "처음 값" — Gemini 검토용, 보고서에 적음)
사용: PYTHONUTF8=1 python tools/rework1130_tables.py   (다시 돌려도 같은 값 — Id 기준으로 덮어씀) → 표 변환 TableConverter.RunBatch
주의: 이 뒤로 balance2_apply.py(Hp_Mul) · expansion_tables.py · balance2_tables.py · card6_tables.py 를 다시 돌리면 이 값이 되돌아감"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase2_tables import TB, ensure_col
from fix9_tables import upsert
from openpyxl import load_workbook

BAD = set('…·—×→∞◀▶')

# ------------------------------------------------------------------ Turret (2.1절)
TURRET = [
    # 12-04 13차 터렛 DPS 개편 (요청 사항/13차_터렛DPS_개편_적용명세.md 1절): 1타 공격력 바운더리 10~100 · 쿨 · 반경 (옛 값은 주석)
    dict(Id='guardian', Rate=10, Cooldown=0.25),                                        # 13차: 18 · 0.30
    dict(Id='rail', Rate=70, Cooldown=1.5),                                             # 13차: 285 · 2.45
    dict(Id='laser', Rate=30, Cooldown=7.5, Radius=0.35),                               # 13차: 58 · 5.5
    dict(Id='drone', Rate=10, Cooldown=6.5, Duration=7),                                # 13차: 21 · 8.5
    dict(Id='hive', Rate=20, Cooldown=8, Speed=7.5),                                    # 13차: 80 · 11
    dict(Id='missile', Rate=15, Rate2=15, Cooldown=0.65, Radius=1.35, Speed=15),        # 13차: 445/475 · 2.2 (12차 #13: 530/595 · 1.55 · 13 → 445/475 · 1.35 · 15)
    dict(Id='bolt', Rate=50, Cooldown=1.5, Radius=0.68),                                # 13차: 170 · 4.0 (Bolt_Strike_Mul 5 → 1)
    dict(Id='cannon', Rate=55, Rate2=45, Cooldown=2.2, Range=9.5, Radius=1.45, Speed=16, Knock=1.1),      # 13차: 395/350 · 2.8
    dict(Id='focus', Rate=10, Cooldown=9),                                              # 13차: 36 · 10
    dict(Id='vortex', Rate=30, Cooldown=7.5, Duration=2.8, Range=8.5, Radius=1.05),     # 13차: 82 · 5.3 · 반경 1.25
    dict(Id='wheel', Rate=30, Cooldown=10.5, Hits=45, Duration=11, Speed=4.8, Info='벽과 방어막에 튕기며 굴러다니는 불바퀴를 굴려요. 적을 45번 맞히면 사라져요.'),      # 13차: 38 · 9.5
    dict(Id='tesla', Rate=40, Cooldown=2.0, Hits=3, Duration=0.8, Radius=0.9, Desc='충전한 번개가 세 번 튕기며 폭발',      # 13차: 300 · 4.4 · 반경 1.1
         Info='충전한 번개를 쏴요. 번개는 다른 적에게 세 번 튀고, 맞은 자리마다 폭발해요. 보스 혼자 있으면 한 번 더 내리쳐요.'),
    # 13차 미출시 6종 (Enabled 0) 참고 스케일 — 명세 1절 "함께 반영 권장"
    dict(Id='boomerang', Rate=60, Cooldown=1.8),           # 240 · 3.6
    dict(Id='frost_cannon', Rate=65, Cooldown=2.2),        # 260 · 4.2
    dict(Id='flamethrower', Rate=20, Cooldown=5.5),        # 65 · 5.2
    dict(Id='plasma_saw', Rate=45, Cooldown=3.0),          # 180 · 5.5
    dict(Id='meteor_mortar', Rate=40, Cooldown=3.2),       # 210 · 5.8
    dict(Id='prism_beacon', Rate=25, Cooldown=9.0),        # 그대로 (버프 수치)
]


def turret_lv(lv):
    return round(0.06 * (lv - 1), 2), (1.0 if lv < 10 else 0.94 if lv < 20 else 0.88 if lv < 30 else 0.82 if lv < 40 else 0.76)


# ------------------------------------------------------------------ Card (2.3절)
def ce(id, name=None, desc=None, mx=None, *stats):
    d = dict(Id=id)
    if name: d['Name'] = name
    if desc: d['Desc'] = desc
    if mx: d['Max'] = mx
    for i in range(3):
        k, v = stats[i] if i < len(stats) else (None, None)
        d['Stat%d' % (i + 1)] = k; d['Val%d' % (i + 1)] = v
    return d


CARD = [
    # A. 버그 · 중복 10건
    ce('b_cd', None, None, 2, ('cd', 20)),
    ce('l_cB2', None, '레이저 피해 +75%, 쏘는 시간 +35%', None, ('dmg', 75), ('dur', 35)),
    ce('h_cA1', None, '추가 피해 +25% (총 50%), 벌에 맞은 적 둔화 20%', None, ('sting', 25), ('slow', 20)),
    ce('c_cB1', None, '사거리 +35%, 적 장갑 35% 무시', None, ('range', 35), ('armor_pen', 35)),
    ce('c_cB2', None, '치명 확률 +30%, 치명 피해 +50%', None, ('crit', 30), ('crit_dmg', 50)),
    ce('t_cA1', None, '작은 번개 확률 +35% (총 70%)', None, ('mini_bolt', 0.35)),
    ce('h_count', '벌 군집 지속', '벌 공격 횟수 +2, 공격 속도 +10%', 2, ('hits', 2), ('cd', 10)),
    ce('h_bB', None, '출격마다 작은 벌 2마리 더 (기본 벌의 60% 피해)', None, ('sub_bee', 2)),
    ce('d_sub', '점액 확산', '원형 점액 크기 +25%', 2, ('area', 25)),
    ce('d_bB', None, '출격마다 보조 원형 점액 2개 더', None, ('sub_slime', 2)),
    # B. 수치 조정
    ce('d_acid', None, '점액 안 적에게 틱마다 공격력 4% 피해', None, ('slime_dmg', 4)),      # 13차: 12 → 4
    ce('r_skewer', None, '한 발로 4마리 이상 꿰뚫으면 장전 쿨타임 40% 돌려받음', None, ('skewer', 0.4)),
    ce('r_accel', None, '적을 1마리 꿰뚫을 때마다 포탄 피해 +15%', None, ('pierce_ramp', 15)),
    ce('f_bA', None, '한 적에 오래 붙을수록 빔 피해 최대 +120%', None, ('focus_ramp', 120)),
    ce('f_cA2', None, '누적 최대 +130% 더 (최대 +250%)', None, ('focus_ramp', 130)),
    ce('f_melt', None, '5초 넘게 붙으면 피해 1.75배, 처치하면 3초 과열', None, ('meltdown', 1)),
    ce('v_crush', None, '소용돌이 안 적 1마리마다 안의 적 모두 피해 +10%', None, ('crush', 10)),
    ce('g_shotgun', None, '사거리 0.25배, 쿨타임 3배 대신 부채꼴 산탄 11발', None, ('shotgun', 1)),
    ce('c_bB', None, '느리게 쏘는 빨간 철갑 포탄, 2마리 관통, 직격 피해 3.4배', None, ('ap_shell', 1), ('pierce', 2)),
    # 12-01 3차 보정
    ce('r_cB1', None, '작은 포탄 +1 (총 3발)', None, ('split', 1)),
    ce('m_bB', None, '한 적을 집중 추격하는 고위력 유도탄, 직격 1.65배와 소형 충격파', None, ('focus_missile', 1)),
    ce('m_cB1', None, '미사일 피해 +80%', None, ('dmg', 80)),
    ce('b_bA', None, '35% 확률로 낙뢰 1개 더', None, ('extra_bolt', 0.35)),
    ce('b_cA1', None, '추가 낙뢰 확률 +35% (총 70%)', None, ('extra_bolt', 0.35)),
    ce('v_bA', None, '쏠 때 50% 확률로 작은 소용돌이 2개 더', None, ('mini_vortex', 0.5)),
    ce('v_cA1', None, '작은 소용돌이 확률 +30% (총 80%)', None, ('mini_vortex', 0.3)),
    ce('w_bB', None, '불바퀴 피해 +30%, 맞은 적 3초 동안 방어력 35% 감소', None, ('shred', 35), ('dmg', 30)),
    ce('w_cB1', None, '방어력 감소 55%로', None, ('shred', 20)),
    ce('t_bA', None, '35% 확률로 작은 번개 1개 더 (60% 피해)', None, ('mini_bolt', 0.35)),
    ce('t_cB2', None, '번개에 맞은 적 방어력 40% 감소', None, ('shred', 40)),
    # 12-01 11차 직접 조정: 관통포는 카드를 고를수록 세지게 (기본 피해는 조금 낮춤)
    ce('r_dmg', None, '포탄 피해 +65%', None, ('dmg', 65)),
    ce('r_dmg2', None, '포탄 피해 +110%', None, ('dmg', 110)),
    ce('r_up', None, '포탄 피해 +55%, 관통 +3', None, ('dmg', 55), ('pierce', 3)),
    # 11-30 2차 보정
    ce('g_pierce', None, None, 2, ('pierce', 1)),
    ce('r_cB2', None, '작은 포탄 피해 +30%, 관통 +1', None, ('split_dmg', 30), ('split_pierce', 1)),
    # 12-02 경험치20 밸런스 2차 마감: St.1 콤보 카드 보스전 실효 화력 보강 (mixed 전용 직교 축)
    ce('cb_g_m', None, '총알에 불 피해 +50%', None, ('fire_add', 50)),
    ce('cb_g_b', None, '총알 피해 +35%, 처치하면 50% 확률로 작은 낙뢰', None, ('kill_bolt', 0.5), ('dmg', 35)),
    ce('cb_g_l', None, '총알 피해 +35%, 맞히면 10% 확률로 작은 레이저', None, ('hit_laser', 0.1), ('dmg', 35)),
    ce('cb_g_d', None, '총알 피해 +40%, 연사 속도 +10%, 맞은 적 둔화 +10%', None, ('slow', 10), ('dmg', 40), ('cd', 10)),
    ce('cb_g_h', None, '총알 피해 +40%, 연사 속도 +10%, 처치하면 20% 벌 1마리', None, ('kill_bee', 0.2), ('dmg', 40), ('cd', 10)),
    ce('cb_r_b', None, '포탄 피해 +80%, 처치하면 50% 확률로 작은 낙뢰', None, ('kill_bolt', 0.5), ('dmg', 80)),
    ce('cb_r_l', None, '포탄 피해 +80%, 맞히면 20% 확률로 작은 레이저', None, ('hit_laser', 0.2), ('dmg', 80)),
]

# ------------------------------------------------------------------ Config (3.1절 · 5.1절 · 기믹)
R = '11-30 리밸런싱: '
R2 = '11-30 2차 보정: '
R3 = '12-01 3차 보정: '
R4 = '12-01 4차 보정: '
R5 = '12-01 5차 보정: '
R6 = '12-01 6차 보정: '
R7 = '12-01 7차 보정: '
R8 = '12-01 8차 보정: '
R9 = '12-01 9차 보정: '
R10 = '12-01 10차 보정: '
R11 = '12-01 11차 직접 조정: '
REXP2 = '12-02 경험치20 밸런스 보정: '
RM = '12-01 사용자 요청(운석 느리게 · 갈수록 쏟아짐): '
# 12-01 11차 직접 조정: 스테이지 체력 x (기준 곡선에 곱함, 4 · 9 는 10차의 x0.9 포함) — 명세 3.2 기준점은 1 · 5 · 10 이 이 배율만큼 낮음 (4 · 9 는 10차 x0.9 를 다시 정한 값)
# 12-03 상성개편 2차 (요청 사항/밸런스_상성개편_경험치완화_2차_적용명세.md 2-3) — 예전: {1: 1.23, 2: .88, 3: .9, 4: .91, 5: .78, 6: .78, 7: .66, 8: .76, 9: .666, 10: .92, 11: .95, 13: .8, 15: .85, 16: 1.05, 17: .75, 19: .9}
# 12-03 상성개편 3차 (…_3차_적용명세.md 2-2) — 2차: {1: 1.23, 5: 1.15, 7: 0.74, 8: 0.90, 11: 1.24, 15: 1.15, 18: 1.12}
# 12-03 상성개편 6차 (…_6차_적용명세.md 2.2) — 5차: {1: 1.21} · 4차: {1: 1.15, 16: 1.54}
# 12-03 12차 #14: 1 · 2 · 3 = 1.27 · 1.16 · 1.05 → 1.00 · 1.04 · 1.01 — 기획서 목표 "6차 대비 실효 체력 1.14 · 1.30 · 1.40배" (Mon_HP_Base 62 → 90 과 곱해서).
#   기획서 표의 1.11 · 1.16 은 옛 값을 1.24 · 1.20 으로 잘못 적고 계산한 것이라, 그대로 넣으면 1.39 · 1.60배가 됨 → 목표 배율에 맞춤 (보고 첫머리)
# 12-03 12차 밸런스 2차 (요청 사항/12차_밸런스_2차_적용명세.md 3.2): 1 1.00 → 0.90 · 9 0.92 → 1.04 · 11 1.32 → 1.18 · 12 1.20 → 1.32 · 18 1.06 → 0.96 · 19 0.96 → 1.08
# 12-03 12차 밸런스 3차 (요청 사항/12차_밸런스_3차_적용명세.md 2.2): 1 0.90 → 0.80 · 2 1.04 → 1.10 · 12 1.32 → 1.38 · 19 1.08 → 1.16 · 20 1.04 → 0.95 (Chapter_Step_HP 1.09 상쇄)
# 12-03 12차 밸런스 4차 (요청 사항/12차_밸런스_4차_적용명세.md 2.2): 1 0.80 → 0.86 · 20 0.95 → 0.96 (Chapter_Step_HP 1.08 상쇄)
# 12-03 12차 밸런스 5차 (요청 사항/12차_밸런스_5차_적용명세.md 2.2): 1 0.86 → 0.80
# 12-03 12차 밸런스 6차 (요청 사항/12차_밸런스_6차_적용명세.md 1.2): 1 0.80 → 0.70 · 20 0.96 → 0.97 (Chapter_Step_HP 1.07 상쇄)
# 12-04 13차 명세 3-A: 1 0.70 → 1.00 · 2 1.10 → 0.98 · 9 1.04 → 0.94
STAGE_X = {1: 1.00, 2: 0.98, 3: 1.01, 4: 1.14, 5: 1.08, 6: 1.04, 7: 0.82, 8: 0.88, 9: 0.94, 10: 1.12, 11: 1.18, 12: 1.38, 13: 1.02, 15: 1.10, 16: 1.58, 17: 0.82, 18: 0.96, 19: 1.16, 20: 0.97}
CONFIG = [
    ('Early_Stage_N', 0, R + '10 → 0 (초저난이도 구간 폐지)'),
    ('Early_HP_Mul', 1, R + '0.03 → 1'),
    ('Mon_HP_Base', 62, R2 + '210 → 62 (처음 30초 생존, 1차 1000 → 210)'),
    ('Mon_HP_Growth', 1.085, R + '1.02 → 1.085'),
    ('Mon_Atk_Base', 42, R + '30 → 42'),
    ('Mon_Atk_Growth', 1.045, R + '1.035 → 1.045'),
    ('Crash_Mul', 4, R + '3 → 4 (운석 자폭 공격력 x)'),
    ('Elite_HP_Mul', 64, R3 + '68 → 64 · ' + R2 + '28 → 68'),
    ('Boss_HP_Mul', 235, R3 + '250 → 235 · ' + R2 + '100 → 250'),
    ('Boss_Atk_Mul', 4.5, R + '4 → 4.5'),
    ('Run_HP_Ramp', 3.9, R3 + '4 → 3.9 · ' + R2 + '2.5 → 4'),
    ('Ten_Stage_HP_Mul', 1.08, R4 + '1.15 → 1.08 · ' + R + '0.8 → 1.15 (10의 배수 = 관문)'),
    ('Chapter_Step_Atk', 1.15, R + '1.2 → 1.15'),
    ('Weak_Mul', 2.2, R + '2 → 2.2 (상성 3단계)'),
    ('Non_Weak_Mul', 0.34, R6 + '0.38 → 0.34 · ' + R5 + '0.42 → 0.38 · ' + R4 + '0.65 → 0.42 · ' + R + '새 값 — 스테이지 약점이 있을 때 약점 · 저항이 아닌 속성 피해 x (1 = 예전)'),
    ('Resist_Mul', 0.35, R + '0.5 → 0.35'),
    ('Spawn_Rate_Start', 1.05, R2 + '1.35 → 1.05'),
    ('Spawn_Rate_End', 3.5, R + '3.2 → 3.5'),
    ('Focus_Hold_Max', 7, R + '8 → 7'),
    ('Focus_Base_Ramp_Max', 1.2, R + '1.5 → 1.2'),
    ('Guardian_Cd_Lv_Scale', 1.25, R + '1.6667 → 1.25 (Lv45 쿨 x0.70)'),
    ('Cannon_AP_Mul', 3.4, R3 + '3 → 3.4 · ' + R2 + '2.4 → 3'),
    ('Cannon_AP_Cd', 1.1, R3 + '1.2 → 1.1 · ' + R2 + '1.35 → 1.2'),
    ('Wasp_Mul', 8.5, R + '8 → 8.5'),
    ('Wasp_Blast', 0.5, R + '0.4 → 0.5'),
    ('Shotgun_Pellets', 9, R + '10 → 9'),
    ('Shotgun_Range_Mul', 0.45, R + '1/3 → 0.45'),
    ('Charge_Mul', 3.2, R + '5 → 3.2'),
    ('Melt_Mul', 1.75, R + '2 → 1.75'),
    ('Dmg_Bracket', 1, R + '1 = 터렛 레벨 피해를 카드 피해와 따로 곱함 · 0 = 예전처럼 더함'),
    ('Tesla_Overload', 0.7, R + '찌릿 코일: 보스 혼자면 한 번 더 내리치는 과부하 낙뢰 배율 (0 = 끔)'),
    # 2차 보정 (요청 사항/밸런스_2차_보정_적용명세.md) 새 값 · 나머지
    ('Exp_Base', 5, R2 + '8 → 5 (Lv1 → 2 필요 경험치, 첫 레벨업 빠르게)'),
    ('Guardian_Min_Aff', 0.45, R7 + '0.55 → 0.45 · ' + R4 + '0.65 → 0.55 · ' + R2 + '대장 카피 상성 최소 배율 (0 = 하한 없음)'),
    ('Burn_Time', 3, R2 + '8 → 3 (적 화상 시간, 버닝은 Guardian_Burn_Time)'),
    ('Guardian_Burn_Time', 8, R2 + '대장 카피 버닝 지속 시간(초) — Burn_Time 에서 나눔'),
    ('Fire_Base_Burn_Sec', 2.5, R2 + '불 속성 터렛 기본 화상 시간(초, 0 = 끔)'),
    ('Fire_Base_Burn_Rate', 12, R2 + '불 속성 기본 화상 초당 피해 %ATK'),
    ('Armor_Weaken_Sec', 5, R3 + '4 → 5 · ' + R2 + '찌릿 코일 기본 장갑 약화 시간(초, 0 = 끔)'),
    ('Armor_Weaken_Mul', 0.3, R3 + '0.5 → 0.3 · ' + R2 + '찌릿 코일 장갑 약화 중 적 장갑 x'),
    ('Bolt_Break_Shield', 1, R2 + '1 = 번개 속성 터렛이 맞으면 에너지 보호막이 바로 깨짐 · 0 = 끔'),
    ('Wheel_Trail_Rate', 8, R4 + '11 → 8 · ' + R3 + '16 → 11 · ' + R2 + '25 → 16 (불바퀴 자국 틱 %ATK)'),
    # 3차 보정 (요청 사항/밸런스_3차_보정_적용명세.md) 새 값 · 예전 작업의 키
    ('Guardian_Max_Aff', 1.12, RM + '1.3 → 1.12 · ' + R11 + '1.62 → 1.3 · ' + R8 + '1.65 → 1.62 · ' + R7 + '1.72 → 1.65 · ' + R6 + '1.68 → 1.72 · ' + R5 + '1.6 → 1.68 · ' + R4 + '1.35 → 1.6 · ' + R3 + '대장 카피 상성 최대 배율 (0 = 상한 없음)'),
    ('Bolt_Shield_Bonus', 1.5, REXP2 + '1 → 1.5 · ' + R9 + '0.8 → 1 · ' + R5 + '0.6 → 0.8 · ' + R4 + '0.35 → 0.6 · ' + R3 + '번개 속성이 보호막을 깬 그 한 방의 피해 + (1 = 100%, 0 = 끔)'),
    ('Drone_Slime_R', 1.35, R4 + '1.3 → 1.35 · ' + R3 + '1.5 → 1.3 (끈끈이 드론 원형 점액 반지름)'),
    ('Missile_Focus_Mul', 1.8, R3 + '1.3 → 1.8 (단일 집중 유도탄 직격 = (Rate + Rate2) x 이 값)'),
    ('Focus_Aoe_Mul', 0.35, R3 + '0.2 → 0.35 (집중 빔 B 원형 빔 공간 피해 배율)'),
    ('Mini_Vortex_Mul', 0.7, R3 + '0.5 → 0.7 (소용돌이포 A 작은 소용돌이 피해 배율)'),
    # 방안 B
    ('Refresh_Free', 1, R + '0 → 1 (방안 B: 판마다 무료 새로고침)'),
    ('First_Weak_Card', 1, R + '방안 B: 1 = 첫 레벨업 카드 중 1장은 추천 카운터/약점 터렛 확정 · 0 = 끔'),
    # 기믹 (4.1절)
    ('Gimmick_On', 1, R + '1 = 던전 기믹 켬 · 0 = 끔 (Stage 표 Gimmick)'),
    ('Meteor_Speed_Mul', 0.5, RM + '떨어지는 운석 속도 x (1 = 예전 · 중간 보스와 보스는 그대로)'),
    ('Meteor_Pour_Mul', 3, RM + '보스가 나올 때(Boss_Time) 운석이 몇 배로 나오는지 (판 시작 1배에서 점점, 1 = 끔)'),
    ('Meteor_Pour_Pow', 1.5, RM + '많아지는 모양 (1 = 고르게, 클수록 마지막에 몰림)'),
    ('Meteor_Pour_Swarm', 0.5, RM + '웨이브 운석 무리도 커지는 정도 (0 = 무리는 그대로)'),
    ('Meteor_Pour_HP', 0.4, RM + '덤으로 나온 운석 체력 x'),
    ('Meteor_Pour_Atk', 0.4, RM + '덤으로 나온 운석 충돌 피해 x'),
    ('Meteor_Pour_Min_Aff', 1, RM + '덤 운석이 받는 상성 하한 (비약점 · 저항 터렛도 이만큼은 들어감, 0 = 끔)'),
    ('Meteor_Pour_Reward', 0, RM + '덤으로 나온 운석 골드 · 경험치 x (0 = 판 보상은 예전 그대로)'),
    ('Meteor_Pour_Max', 130, RM + '덤 운석은 화면의 적이 이보다 적을 때만 나옴'),
    ('Gim_Rush_Speed', 1.16, R8 + '1.2 → 1.16 · ' + R7 + '1.18 → 1.2 · ' + R6 + '1.28 → 1.18 · ' + R4 + '1.4 → 1.28 · ' + R3 + '1.25 → 1.4 · ' + R + '유성 폭격: 운석 속도 x'),
    ('Gim_Rush_Crash', 1.5, R4 + '1.75 → 1.5 · ' + R3 + '1.25 → 1.75 · ' + R + '유성 폭격: 운석 충돌 피해 x (Crash_Mul 4 x 1.5 = 6배)'),
    ('Gim_Rush_Swarm', 1.4, R11 + '1.5 → 1.4 · ' + R5 + '1.55 → 1.5 · ' + R4 + '1.8 → 1.55 · ' + R3 + '1.45 → 1.8 · ' + R2 + '1.25 → 1.45 · ' + '유성 폭격: 웨이브 무리 수 x'),
    ('Gim_Regen', 2, R3 + '2.5 → 2 · ' + R2 + '3.5 → 2.5 · ' + '재생 군체: 일반 적 1초 회복 (최대 체력 %)'),
    ('Gim_Regen_Big', 1, R3 + '1.2 → 1 · ' + R2 + '1.8 → 1.2 · ' + '재생 군체: 엘리트 · 보스 1초 회복 (최대 체력 %)'),
    ('Gim_Regen_Burn', 35, R3 + '30 → 35 · ' + R2 + '20 → 30 · ' + '재생 군체: 화상 중인 적이 받는 피해 +% (화상 중엔 회복 없음)'),
    ('Gim_Hyper_Speed', 1.55, R + '초고속 쇄도: 적 속도 x'),
    ('Gim_Hyper_Swarm', 1.4, R + '초고속 쇄도: 웨이브 무리 수 x'),
    ('Gim_Hyper_Slow', 0.3, R + '초고속 쇄도: 둔화가 이 이상이면 과부하'),
    ('Gim_Hyper_Amp', 35, R + '초고속 쇄도: 과부하 때 받는 피해 +%'),
    ('Gim_Shield_Gap', 9, R6 + '12 → 9 · ' + R3 + '10 → 12 · ' + R2 + '8 → 10 · ' + '에너지 방벽: 보호막이 생기는 간격(초)'),
    ('Gim_Shield_Pct', 16, R11 + '14 → 16 · ' + R10 + '18 → 14 · ' + R6 + '15 → 18 · ' + R3 + '20 → 15 · ' + R2 + '25 → 20 · ' + '에너지 방벽: 보호막 = 최대 체력 %'),
    ('Gim_Shield_Stop', 7, R3 + '6 → 7 · ' + R2 + '5 → 6 · ' + '에너지 방벽: 마비 · 빙결 · 번개에 깨지면 다시 안 생기는 시간(초)'),
    ('Gim_Shield_Aura', 1.4, R3 + '1.8 → 1.4 · ' + R + '보호막 위성이 둘레에 보호막을 주는 거리(칸) — 처음 값'),
    ('Gim_Split_Slow_Amp', 180, REXP2 + '150 → 180 · ' + R11 + '90 → 150 · ' + R7 + '65 → 90 · ' + R5 + '분열 증식: 크게 둔화(Gim_Split_Slow)된 적이 받는 피해 +% 이고 추가 분열도 막힘 (0 = 둘 다 끔)'),
    ('Gim_Split_Slow', 0.3, R6 + '0.2(코드) → 0.3 · 분열 증식: 둔화가 이 이상이면 둔화 카운터'),
    ('Gim_Split_Add', 1, R + '분열 증식: 분열하는 적의 분열 수 +'),
    ('Gim_Split_Chance', 0.25, R6 + '0.12 → 0.25 · ' + R4 + '0.15 → 0.12 · ' + R3 + '0.2 → 0.15 · ' + R2 + '0.25 → 0.2 · ' + '분열 증식: 일반 적을 잡으면 꼬마 젤리가 나올 확률'),
    ('Gim_Armor_Add', 0.25, R3 + '0.35 → 0.25 · ' + R2 + '0.45 → 0.35 · ' + '중장갑 요새: 모든 적 장갑 +'),
    ('Gim_Armor_Max', 0.6, R3 + '0.7 → 0.6 · ' + R2 + '0.8 → 0.7 · ' + '장갑 상한'),
    ('Gim_Titan_Spawn', 0.65, R + '거대 괴수: 일반 적 나오는 속도 x'),
    ('Gim_Titan_T1', 60, R + '거대 괴수: 엘리트 1번째 시각(초)'),
    ('Gim_Titan_T2', 120, R + '거대 괴수: 엘리트 2번째'),
    ('Gim_Titan_T3', 165, R + '거대 괴수: 엘리트 3번째'),
    ('Gim_Titan_Boss_HP', 2, R5 + '1.35 → 2 · ' + R + '거대 괴수: 보스 체력 x'),
    ('Gim_Blink_Gap', 5, R5 + '6 → 5 · ' + R + '광학 점멸: 순간이동 간격(초)'),
    ('Gim_Blink_Dist', 1.5, R + '광학 점멸: 앞으로 순간이동하는 거리(칸)'),
    ('Gim_Dodge', 0.6, R5 + '0.4 → 0.6 · ' + R + '광학 점멸: 직선 탄 회피 확률'),
    ('Enemy_Chill_Sec', 1, R + '서리 진드기 · 빙하 골렘: 방어막에 닿을 때 가장 가까운 터렛 쿨 +초 (적 하나에 한 번)'),
    ('Ranged_Dist', 2.5, R + '레이저 정찰선: 방어막 앞 이 거리에서 멈춰 사격(칸) — 처음 값'),
    ('Dash_Gap', 8, R + '토성 고리룡 돌진 간격(초) — 처음 값'),
    ('Dash_Time', 1.2, R + '토성 고리룡 돌진 시간(초) — 처음 값'),
    ('Dash_Speed', 2.5, R + '토성 고리룡 돌진 속도 x — 처음 값'),
]

# 12-02 경험치 재산정 (요청 사항/경험치_20레벨_재산정_적용명세.md): 4분 플레이 내내 레벨업 → 보스전에서 20레벨
REXP = '12-02 경험치 재산정: '
EXP_CONFIG = [
    ('Exp_Growth', 1.252, REXP + '1.17 → 1.252 (레벨마다 필요 경험치 배율 · 4분 플레이 시 20레벨 달성)'),
    ('Endless_Exp_Mul', 1.65, REXP + '2.5 → 1.65 (무한 모드 레벨업 필요 경험치 x · 기본 경험치 상향에 맞춤, 1 = 끔)'),
    ('Exp_Per_Stage', 0.005, REXP + '스테이지마다 레벨업 필요 경험치 +배율 (Lv3부터, 0 = 끔)'),
    ('Gim_Titan_Exp_Need', 0.72, REXP + '거대 괴수 강림 필요 경험치 배율 (Lv3부터 · 일반 스폰 x0.65 보정, 1 = 끔)'),
]
CONFIG += EXP_CONFIG

# 12-03 상성 개편 · 초반 선택지 완화 1차 (요청 사항/밸런스_상성개편_경험치완화_1차_적용명세.md): 약점 1.5배만 · 저항 · 비약점 감쇄 없음
RAFF = '12-03 상성·경험치 개편: '
AFF15_CONFIG = [
    ('Exp_Base', 16, RAFF + '5 → 16 (초반 선택지 속도 완화 · Lv1→2 약 8~12초)'),
    ('Exp_Growth', 1.15, RAFF + '1.252 → 1.15 (초반 간격 5~7초 · 4분 20레벨 누적 1,422 유지)'),
    ('Weak_Mul', 1.5, RAFF + '2.2 → 1.5 (약점 공격 시 1.5배 피해 추가)'),
    ('Resist_Mul', 1, RAFF + '0.35 → 1 (저항 완전 제거 · 정상 1.0배 피해)'),
    ('Non_Weak_Mul', 1, RAFF + '0.34 → 1 (비약점 감쇄 완전 제거 · 정상 1.0배 피해)'),
    ('Guardian_Min_Aff', 0, RAFF + '0.45 → 0 (저항·감쇄 폐지로 하한 불필요)'),
    ('Guardian_Max_Aff', 0, RAFF + '1.12 → 0 (대장 카피도 약점 1.5배 · 비약점 1.0배 동일 적용)'),
]
RESIST_OFF = True      # 12-03: Stage · Enemy 표 Resist 칸을 모두 비움 (False = 예전 저항 값)
CONFIG += AFF15_CONFIG
# 12-03 상성개편 2차 보정 (요청 사항/밸런스_상성개편_경험치완화_2차_적용명세.md 2-2)
RAFF2 = '12-03 상성개편 2차 보정: '
AFF2_CONFIG = [
    ('Gim_Rush_Break_Amp', 35, RAFF2 + '유성 폭격: 관통포 · 쾅쾅 대포 운석 파쇄 피해 +% (0 = 끔)'),
    ('Gim_Titan_Beam_Amp', 65, RAFF2 + '거대 괴수: 엘리트 · 보스가 집중 빔 · 레이저에 받는 피해 +% (0 = 끔)'),
    ('Gim_Titan_Boss_HP', 2.65, RAFF2 + '2 → 2.65 · 거대 괴수: 보스 체력 x'),
    ('Gim_Regen', 3.5, RAFF2 + '2 → 3.5 · 재생 군체: 일반 적 1초 회복 (최대 체력 %)'),
    ('Gim_Regen_Big', 2, RAFF2 + '1 → 2 · 재생 군체: 엘리트 · 보스 1초 회복 (최대 체력 %)'),
    ('Gim_Regen_Burn', 55, RAFF2 + '35 → 55 · 재생 군체: 화상 중인 적이 받는 피해 +%'),
    ('Gim_Hyper_Speed', 1.65, RAFF2 + '1.55 → 1.65 · 초고속 쇄도: 적 속도 x'),
    ('Gim_Hyper_Amp', 65, RAFF2 + '35 → 65 · 초고속 쇄도: 과부하 때 받는 피해 +%'),
    ('Gim_Shield_Gap', 8, RAFF2 + '9 → 8 · 에너지 방벽: 보호막 생성 간격(초)'),
    ('Gim_Shield_Pct', 28, RAFF2 + '16 → 28 · 에너지 방벽: 보호막 = 최대 체력 %'),
    ('Gim_Split_Chance', 0.35, RAFF2 + '0.25 → 0.35 · 분열 증식: 일반 적 처치 시 꼬마 젤리 확률'),
    ('Gim_Split_Slow_Amp', 230, RAFF2 + '180 → 230 · 분열 증식: 둔화 적 받는 피해 +%'),
    ('Gim_Dodge', 0.72, RAFF2 + '0.6 → 0.72 · 광학 점멸: 직선 탄 회피 확률'),
]
CONFIG += AFF2_CONFIG
# 12-03 상성개편 3차 마감 (요청 사항/밸런스_상성개편_경험치완화_3차_적용명세.md 2-1) — 같은 키는 뒤 값이 이김
RAFF3 = '12-03 상성개편 3차 마감: '
AFF3_CONFIG = [
    ('Gim_Rush_Break_Amp', 65, RAFF3 + '35 → 65 · 유성 폭격: 관통포 · 쾅쾅 대포 운석 파쇄 피해 +%'),
    ('Gim_Titan_Boss_HP', 3.15, RAFF3 + '2.65 → 3.15 · 거대 괴수: 보스 체력 x'),
    ('Gim_Titan_Beam_Amp', 125, RAFF3 + '65 → 125 · 거대 괴수: 엘리트 · 보스 대상 광선 피해 +%'),
    ('Gim_Dodge', 0.6, RAFF3 + '0.72 → 0.6 · 광학 점멸: 직선 탄 회피 확률 (초반 Lv1 즉사 방지)'),
    ('Gim_Split_Chance', 0.3, RAFF3 + '0.35 → 0.3 · 분열 증식: 일반 적 처치 시 꼬마 젤리 확률'),
]
CONFIG += AFF3_CONFIG
# 12-03 상성개편 4차 최종 마감 (요청 사항/밸런스_상성개편_경험치완화_4차_적용명세.md 1-1)
RAFF4 = '12-03 상성개편 4차 최종 마감: '
AFF4_CONFIG = [
    ('Gim_Titan_Beam_Amp', 200, RAFF4 + '125 → 200 · 거대 괴수: 엘리트 · 보스 대상 광선 피해 +%'),
    ('Gim_Titan_Boss_HP', 3.3, RAFF4 + '3.15 → 3.3 · 거대 괴수: 보스 체력 x'),
]
CONFIG += AFF4_CONFIG
# 12-03 상성개편 5차 최종 마감 (요청 사항/밸런스_상성개편_경험치완화_5차_적용명세.md 2-2)
RAFF5 = '12-03 상성개편 5차 최종 마감: '
AFF5_CONFIG = [
    ('Gim_Rush_Break_Amp', 75, RAFF5 + '65 → 75 · 유성 폭격: 관통포 · 대포 · 대장 카피 운석 파쇄 피해 +%'),
]
CONFIG += AFF5_CONFIG
# 12-03 상성개편 6차 마감 (요청 사항/밸런스_상성개편_경험치완화_6차_적용명세.md 2.2) — Gimmick.cs 에서 대장 카피(gun) 뺌과 함께
RAFF6 = '12-03 상성개편 6차 마감: '
AFF6_CONFIG = [
    ('Gim_Rush_Break_Amp', 120, RAFF6 + '75 → 120 · 유성 폭격: 관통포 · 쾅쾅 대포 운석 파쇄 피해 +% (대장 카피는 안 받음)'),
]
CONFIG += AFF6_CONFIG
# 12-03 12차 수정안 #9 #13 #14 (요청 사항/12차_수정안_기획서.md 5절)
REV12_CONFIG = [
    ('Mon_HP_Base', 90, '12차 #14: 62 → 90 (전체 적 체력 1.45배)'),
    ('Mon_Atk_Base', 52, '12차 #14: 42 → 52 (전체 적 공격력 1.24배)'),
    ('Missile_Focus_Mul', 1.65, '12차 #13: 1.8 → 1.65 (단일 집중 유도탄 직조준 고침분 상쇄)'),
    ('Shotgun_Range_Mul', 0.25, '12차 #9: 0.45 → 0.25 (산탄총 사거리 = 대장 카피 사거리 x 이 값)'),
    ('Shotgun_Pellets', 11, '12차 #9: 9 → 11'),
]
CONFIG += REV12_CONFIG
# 12-03 12차 밸런스 2차 (요청 사항/12차_밸런스_2차_적용명세.md 3.1) — 처음 체력을 낮추고 판 진행 상승폭으로 옮김
R12B = '12차 밸런스 2차: '
REV12B_CONFIG = [
    ('Mon_HP_Base', 76, R12B + '90 → 76 (12차 #14: 62 → 90) · 첫 물결 즉사 완화'),
    ('Run_HP_Ramp', 5, R12B + '3.9 → 5 · 판 진행 체력 상승 (120초 1.45배 · 210초 1.49배 = 6차 대비)'),
    ('Mon_Atk_Base', 48, R12B + '52 → 48 (12차 #14: 42 → 52)'),
    ('Gim_Regen_Burn', 35, R12B + '55 → 35 · 재생 군체: 화상 중인 적이 받는 피해 +%'),
    ('Gim_Dodge', 0.5, R12B + '0.6 → 0.5 · 광학 점멸: 직선 탄 회피 확률'),
]
CONFIG += REV12B_CONFIG
# 12-03 12차 밸런스 3차 (요청 사항/12차_밸런스_3차_적용명세.md 2.1)
R12C = '12차 밸런스 3차: '
REV12C_CONFIG = [
    ('Chapter_Step_HP', 1.09, R12C + '1 → 1.09 · 스테이지 20 부터 10 스테이지마다 적 체력 계단 (Chapter_Step_From)'),
    ('Gim_Split_Chance', 0.25, R12C + '0.3 → 0.25 · 분열 증식: 일반 적 처치 시 꼬마 젤리 확률'),
]
CONFIG += REV12C_CONFIG
# 12-03 12차 밸런스 4차 (요청 사항/12차_밸런스_4차_적용명세.md 2.1)
R12D = '12차 밸런스 4차: '
REV12D_CONFIG = [
    ('Gim_Rush_Crash', 1.25, R12D + '1.5 → 1.25 · 유성 폭격: 충돌 피해 Crash_Mul 4 x 이 값 = 5배 (폭탄 운석 6.5배)'),
    ('Chapter_Step_HP', 1.08, R12D + '1.09 → 1.08 · 스테이지 20 부터 10 스테이지마다 적 체력 계단 (Chapter_Step_From)'),
]
CONFIG += REV12D_CONFIG
# 12-03 12차 밸런스 5차 (요청 사항/12차_밸런스_5차_적용명세.md 2.1)
R12E = '12차 밸런스 5차: '
REV12E_CONFIG = [
    ('Gim_Rush_Break_Amp', 155, R12E + '120 → 155 · 유성 폭격: 관통포 · 쾅쾅 대포 운석 파쇄 피해 +%'),
]
CONFIG += REV12E_CONFIG
# 12-03 12차 밸런스 6차 (요청 사항/12차_밸런스_6차_적용명세.md 1.1)
R12F = '12차 밸런스 6차: '
REV12F_CONFIG = [
    ('Gim_Rush_Break_Amp', 135, R12F + '155 → 135 · 유성 폭격: 관통포 · 쾅쾅 대포 운석 파쇄 피해 +%'),
    ('Chapter_Step_HP', 1.07, R12F + '1.08 → 1.07 · 스테이지 20 부터 10 스테이지마다 적 체력 계단 (Chapter_Step_From)'),
]
CONFIG += REV12F_CONFIG
# 12-04 12차 밸런스 7차 (요청 사항/12차_밸런스_7차_적용명세.md 2절): 무과금 30일 80 → 40 스테이지 — 경제 19키, 전투 값 그대로
R12G = '12차 밸런스 7차: '
REV12_7_CONFIG = [
    ('Base_Cost_Base', 450, R12G + '300 → 450 (무과금 30일 40스테이지 페이싱)'),
    ('Base_Cost_Growth', 1.15, R12G + '1.085 → 1.15 (기지 레벨 폭주 완화)'),
    ('Win_Gold_Base', 65, R12G + '200 → 65 (승리 기본 골드 조정)'),
    ('Win_Gold_Per_Stage', 12, R12G + '40 → 12 (스테이지당 승리 골드 조정)'),
    ('Win_Gold_Growth', 1.025, R12G + '1.05 → 1.025 (복리 골드 완만화)'),
    ('Kill_Gold', 0.25, R12G + '1 → 0.25 (처치 골드 비중 정상화)'),
    ('Patrol_Gold_Hour', 130, R12G + '400 → 130 (순찰, 골드 주머니 시간당 골드)'),
    ('Patrol_Gold_Per_Stage', 24, R12G + '80 → 24 (스테이지당 순찰 골드)'),
    ('Patrol_Gold_Growth', 1.025, R12G + '1.05 → 1.025 (Win_Gold_Growth 와 통일)'),
    ('Win_Shards', 3, R12G + '12 → 3 (승리 조각 조정)'),
    ('Win_Shards_Per_Stage', 0.25, R12G + '1 → 0.25 (스테이지당 조각 조정)'),
    ('Patrol_Shards_Hour', 1, R12G + '4 → 1 (순찰 시간당 조각, 정수 유지 필수)'),
    ('Gear_Up_Gold', 650, R12G + '150 → 650 (기지 대비 장비 쏠림 방지)'),
    ('Gear_Up_Gold_Growth', 1.19, R12G + '1.1 → 1.19 (장비 레벨업 비용 곡선)'),
    ('Drop_Win_N', 1, R12G + '2 → 1 (반복 승리 드롭 1개, 첫 클리어 +1 · 엘리트 +1 유지)'),
    ('Survival_Drops', 2, R12G + '3 → 2 (엘리트 군단 승리 드롭)'),
    ('Drop_Grade_Step', 35, R12G + '25 → 35 (30일 무과금 전설 안착, 신화 이상은 장기/합성)'),
    ('Endless_Dia_Min', 2, R12G + '4 → 2 (무한 모드 분당 다이아)'),
    ('Survival_Dia', 15, R12G + '30 → 15 (엘리트 군단 승리 다이아)'),
]
CONFIG += REV12_7_CONFIG
# 12-04 12차 밸런스 8차 (요청 사항/12차_밸런스_8차_적용명세.md 2절): 30일 47.5 → ~40 — 경제 8키 (나머지 7차 11키 그대로)
R12H = '12차 밸런스 8차: '
REV12_8_CONFIG = [
    ('Base_Cost_Growth', 1.17, R12H + '1.15 → 1.17 (중후반 기지 레벨 미세 완화)'),
    ('Win_Gold_Growth', 1.01, R12H + '1.025 → 1.01 (14~30일차 복리 골드 완화, 1일차 유지)'),
    ('Kill_Gold', 0.22, R12H + '0.25 → 0.22 (처치 골드 소폭 조정)'),
    ('Patrol_Gold_Growth', 1.01, R12H + '1.025 → 1.01 (Win_Gold_Growth 와 통일)'),
    ('Gear_Up_Gold', 1500, R12H + '650 → 1500 (전설 장비 Lv 21 급증 억제 → Lv 12~15 안착)'),
    ('Gear_Up_Gold_Growth', 1.25, R12H + '1.19 → 1.25 (기지 대비 후반 장비 비용 균형화)'),
    ('Win_Shards', 2, R12H + '3 → 2 (30일 터렛 평균 Lv 17.2 → ~14~15)'),
    ('Win_Shards_Per_Stage', 0.15, R12H + '0.25 → 0.15 (스테이지당 조각 미세 조정)'),
]
CONFIG += REV12_8_CONFIG
# 12-04 12차 밸런스 9차 (요청 사항/12차_밸런스_9차_적용명세.md 2절): 7차 · 8차 보간 → 40 — 경제 7키 (Win_Shards 2 · 나머지 7차 11키 그대로)
R12I = '12차 밸런스 9차: '
REV12_9_CONFIG = [
    ('Base_Cost_Growth', 1.16, R12I + '7차(1.15)·8차(1.17) 정중앙 보간'),
    ('Win_Gold_Growth', 1.017, R12I + '7차(1.025)·8차(1.01) 보간'),
    ('Kill_Gold', 0.25, R12I + '7차 값 원복 (1일차 3~9 보장)'),
    ('Patrol_Gold_Growth', 1.017, R12I + 'Win_Gold_Growth 와 통일'),
    ('Gear_Up_Gold', 1050, R12I + '7차(650)·8차(1500) 보간'),
    ('Gear_Up_Gold_Growth', 1.22, R12I + '7차(1.19)·8차(1.25) 정중앙 보간'),
    ('Win_Shards_Per_Stage', 0.2, R12I + '7차(0.25)·8차(0.15) 정중앙 보간'),
]
CONFIG += REV12_9_CONFIG
# 12-04 13차 터렛 DPS 개편 (요청 사항/13차_터렛DPS_개편_적용명세.md 2절): 몬스터 체력 4 · 터렛 메커니즘/고정 %ATK 16 · 미출시 4
R13 = '13차 개편: '
REV13_CONFIG = [
    ('Mon_HP_Base', 80, R13 + '비약점 표기 기준 대장 카피(10) x 8타 = 80'),
    ('Run_HP_Ramp', 2.6, R13 + '초반 80 -> 120초 2.3x -> 210초 3.275x (전구간 실효난이도 1.0x 유지)'),
    ('Elite_HP_Mul', 35, R13 + '신규 파티 화력비(0.38x)에 맞춘 엘리트 체력 배율'),
    ('Boss_HP_Mul', 132, R13 + '신규 파티 화력비(0.36x)에 맞춘 보스 체력 배율 (30일 40스테이지 보존)'),
    ('Bolt_Strike_Mul', 1, R13 + '벼락탑 Rate 50 = 단발 50% 직관화'),
    ('Tesla_Overload', 1, R13 + '찌릿 코일 단독 보스 추가 낙뢰 100% (보스 단일 DPS 보강)'),
    ('Fire_Base_Burn_Rate', 3, R13 + '불 속성 기본 화상 초당 %ATK (본체 스케일 비례)'),
    ('Burn_Rate', 12, R13 + '화상 카드 초당 %ATK'),
    ('Explode_Rate', 20, R13 + '폭발 카드, 관통포 폭발 포탄 %ATK'),
    ('Mini_Bolt_Rate', 35, R13 + '작은 낙뢰 %ATK'),
    ('Mini_Laser_Rate', 25, R13 + '작은 레이저 %ATK'),
    ('Chain_Rate', 16, R13 + '연쇄 번개 %ATK'),
    ('Mine_Rate', 35, R13 + '부유 기뢰 폭발 %ATK'),
    ('Scatter_Rate', 18, R13 + '쾅쾅 대포 돌파 A 산탄 1발 %ATK'),
    ('Bowl_Rate', 18, R13 + '쾅쾅 대포 볼링 포탄 연쇄 %ATK'),
    ('Laser_Finish_Rate', 45, R13 + '레이저 오버차지 피니시 %ATK'),
    ('Slime_Pop_Rate', 25, R13 + '끈끈이 점액 사폭 %ATK'),
    ('Vortex_Burst_Rate', 90, R13 + '소용돌이 중력 폭발 %ATK'),
    ('Wheel_Trail_Rate', 5, R13 + '불바퀴 자국 틱 %ATK'),
    ('Trap_Rate', 12, R13 + '찌릿 코일 전기 덫 틱 %ATK'),
    ('Boomerang_Apex_Rate', 35, R13 + '미출시 부메랑 정점 %ATK (120 -> 35)'),
    ('Frost_Zone_Rate', 15, R13 + '미출시 냉기포 지대 %ATK (50 -> 15)'),
    ('Flame_Zone_Rate', 10, R13 + '미출시 화염방사기 지대 %ATK (35 -> 10)'),
    ('Saw_Tick_Rate', 15, R13 + '미출시 플라스마 톱 틱 %ATK (48 -> 15)'),
]
CONFIG += REV13_CONFIG
# 12-04 사용자 직접 요청 (13차 1차 뒤): 운석 0.5배 · 모든 터렛 공속 0.5배 · 20레벨 3분 40초 · 지금보다 2배 어렵게 (해석 = 적 체력 x2)
RU = '12-04 사용자 요청: '
REV13_USER_CONFIG = [
    ('Meteor_Speed_Mul', 0.25, RU + '떨어지는 운석 속도 0.5 -> 0.25 (지금의 0.5배, 1 = 예전 · 중간 보스와 보스는 그대로)'),
    ('Turret_Cd_Mul', 2, RU + '모든 터렛 (대장 카피 포함) 쿨다운 x2 = 공속 0.5배 (1 = 예전)'),
    ('Mon_HP_Base', 144, RU + '지금보다 2배 어렵게 = 적 체력 80 -> 160, 이어서 0.9배 = 144 (엘리트 · 보스도 이 값 기준, 80 = 13차 1차)'),
    ('Exp_Base', 10, RU + '20레벨 3분 40초: 16 -> 10 (기지 안 죽는 측정 스테이지 1~20 평균 3분 45초 · 11 = 3분 59초 · 8 = 3분 4초, 16 = 20곳 중 12곳만 20레벨)'),
]
REV13_USER_CONFIG.append(('Bolt_Impact_Fx', 0, RU + '낙뢰 끝(바닥)에서 터지는 빛 · 폭발 · 불꽃 (0 = 끔, 1 = 예전 · 적이 맞을 때 작은 불꽃은 그대로)'))
REV13_USER_CONFIG.append(('Phase_HP_Mul', 1.2, RU + '스테이지 항로 칸(Wave_Len 초, 보스까지 7칸)이 하나 오를 때마다 적 체력 x (1칸 1배 · 2칸 1.2 · … · 7칸 2.99배, 1 = 끔) · Run_HP_Ramp 와 곱해짐'))
REV13_USER_CONFIG.append(('Phase_HP_Boss', 1, RU + 'Phase_HP_Mul 을 중간 보스 · 보스에도 (1 = 그 칸 값 · 보스는 7칸 값, 0 = 보스 · 중간 보스는 안 오름)'))
REV13_USER_CONFIG.append(('Boss_Spawn_Mul', 0, RU + '보스가 나온 뒤 일반 적 · 덤 운석이 나오는 양 x (0 = 안 나옴, 0.5 = 예전 절반) · 보스가 부르는 부하(Boss_Summon_Gap)는 그대로'))
REV13_USER_CONFIG.append(('Slime_Dmg_Num', 1, RU + '점액 장판 안에서 받는 피해 숫자 표시 (1 = 뜸, 0 = 예전처럼 안 뜸)'))
REV13_USER_CONFIG.append(('Gim_Hyper_Amp', 30, RU + '초고속 쇄도 과부하(30% 이상 느린 적) 받는 피해 65 -> +30% (스테이지 약점 1.5배와 겹쳐 점액이 2.5배였음)'))
REV13_USER_CONFIG.append(('Num_Merge_By_Turret', 1, RU + '피해 숫자를 같은 적 + 같은 터렛끼리만 합침 (0 = 예전, 같은 적이면 모든 터렛 피해를 하나로)'))
REV13_USER_CONFIG.append(('Stage_Atk_Mul_On', 1, RU + 'Stage 표 Atk_Mul (체력 Hp_Mul 과 같은 곡선) 을 적 공격력에 곱함 (0 = 예전, 안 곱함)'))
REV13_USER_CONFIG.append(('Speed_Test_4x', 1, RU + '테스트용 4배속 (1 = 배속 단추에 x4, 잠금 없음 · 치트가 보이는 빌드에서만 · 출시 전 0)'))
REV13_USER_CONFIG.append(('Base_Scale', 0.8, RU + '전투(세로) 기지 크기 x — 바닥 지구 그림 · 돔 · 대장 카피 · 터렛 칸 위치 · 땅/방어막 높이를 화면 아래 가운데 기준으로 (1 = 예전)'))
REV13_USER_CONFIG.append(('Base_Turret_Scale', 0.8, RU + '전투(세로) 터렛 크기 x (기지와 같이 0.8 · 1 = 예전 크기 그대로)'))
CONFIG += REV13_USER_CONFIG
# 13차 명세 3-C: 스킨 필살기 Ult_Rate (오픈 8 + 미출시 5)
SKIN_ULT = {'sk_rail': 450, 'sk_laser': 25, 'sk_drone': 12, 'sk_hive': 65, 'sk_missile': 60, 'sk_bolt': 50, 'sk_cannon': 550, 'sk_vortex': 50,
            'sk_boomerang': 110, 'sk_frost_cannon': 140, 'sk_flamethrower': 28, 'sk_plasma_saw': 28, 'sk_meteor_mortar': 90}
CONFIG = list({k: (k, v, n) for k, v, n in CONFIG}.values())      # 같은 키는 뒤 값(12-03)이 이김
ENEMY_EXP = {
    'split': 1, 'lava_slime': 1,
    'fire': 3, 'moth': 3, 'spider': 3, 'sdrone': 3, 'frost_mite': 3, 'bomb_rock': 3, 'blink_bug': 3,
    'big': 30, 'magma_titan': 23,
    'moth_king': 35, 'beetle_steel': 35, 'mother': 35, 'cryo_golem': 35, 'carrier_pod': 35, 'prism_core': 35,
    'planet': 50, 'queen': 50, 'frost_emperor': 50, 'mecha_crab': 50, 'ring_wyrm': 50, 'jelly_king': 50,
}

# ------------------------------------------------------------------ Enemy (4.3절) — Trait 칸: 쉼표로 여러 개, 값은 ":" 뒤
ENEMY = [
    dict(Id='heal_jelly', Resist='grav', Trait='regen:2'),
    dict(Id='shield_bot', Resist='phys', Armor=0.1, Trait='shield,aura'),
    dict(Id='blink_bug', Resist='phys', Trait='blink,dodge:0.3,phase'),
    dict(Id='mirror_cube', Resist='light', Armor=0.1, Trait='dodge:0.4,phase'),
    dict(Id='bomb_rock', Resist='fire', Hp_Mul=0.72, Trait='crash:1.3'),
    dict(Id='frost_mite', Resist='light', Speed=1.55, Trait='chill'),
    dict(Id='shooter_ufo', Resist='grav', Trait='ranged:0.55'),
    dict(Id='lava_slime', Resist='fire', Armor=0.1, Split='lava_mini', Split_N=2),
    dict(Id='cryo_golem', Resist='light', Armor=0.25, Trait='chill'),
    dict(Id='prism_core', Resist='light', Armor=0.1, Trait='dodge:0.4'),
    dict(Id='frost_emperor', Resist='light', Armor=0.15, Hp_Mul=0.9, Trait='regen:1'),
    dict(Id='mecha_crab', Resist='phys', Armor=0.1, Hp_Mul=0.8, Summon='shield_bot', Trait='shield'),
    dict(Id='ring_wyrm', Resist='bolt', Armor=0.15, Summon='bomb_rock', Trait='dash'),
    dict(Id='jelly_king', Resist=None, Armor=0.1, Hp_Mul=1.3, Trait=None),
    # 12-01 3차 보정
    dict(Id='pebble', Hp_Mul=0.6),
    dict(Id='planet', Hp_Mul=1.45),
    dict(Id='beetle', Hp_Mul=1.65, Armor=0.25),
    dict(Id='iron', Armor=0.2),
    dict(Id='beetle_steel', Armor=0.35),
    dict(Id='ufo', Trait='phase'),
    dict(Id='sdrone', Trait='phase'),
    dict(Id='jelly', Resist=None),   # 12-01 4차 보정
    dict(Id='jelly_mini', Hp_Mul=0.34, Speed=1.15),   # 12-01 5 · 6차 보정
    # 용암 젤리가 나뉘는 "소형 불똥" — 꼬마 젤리와 같은 수치 (처음 값), 그림은 용암 젤리를 작게
    dict(Id='lava_mini', Name='꼬마 불똥', Rank='normal', Family='jelly', Art='lava_slime', Move='fast', Speed=1.3, Hp_Mul=0.35, Atk_Mul=0.5, Exp=1,
         Size=0.45, Pivot_Y=0.5, Weak='light', Resist='fire', Armor=0, Crash=0, Split=None, Split_N=0, Summon=None, Trait=None),
]

# ------------------------------------------------------------------ Stage (4.2절)
S10 = {  # 이름 · 기믹 · 약점 · 저항 · 적 · 무리 · 엘리트 · 보스 · 추천 카운터
    1: ('유성 폭격지대', 'meteor_rush', 'phys', 'light', 'pebble,crack,bomb_rock', 'pebble', 'big', 'planet', 'rail,guardian'),
    2: ('재생 나방 둥지', 'regen_swarm', 'fire', 'grav', 'moth,spider,heal_jelly', 'moth', 'moth_king', 'queen', 'missile'),
    3: ('초고속 거미 소굴', 'hyper_rush', 'grav', 'phys', 'spider,frost_mite,blink_bug', 'spider', 'carrier_pod', 'queen', 'drone,hive'),
    4: ('전파 방벽 궤도', 'shield_wall', 'bolt', 'fire', 'ufo,shield_bot,shooter_ufo', 'ufo', 'mother', 'mecha_crab', 'bolt'),
    5: ('분열 젤리 홍수', 'split_flood', 'light', 'phys', 'jelly,split,lava_slime', 'jelly_mini', 'big', 'jelly_king', 'laser,drone'),
    6: ('거대 운석 충돌구', 'meteor_rush', 'phys', 'bolt', 'crack,bomb_rock,pebble', 'pebble', 'magma_titan', 'ring_wyrm', 'cannon,rail'),
    7: ('타이탄 강림지', 'titan_boss', 'light', 'grav', 'jelly,ice,mirror_cube', 'jelly_mini', 'cryo_golem', 'jelly_king', 'focus,laser'),
    8: ('광학 점멸 함대', 'phase_blink', 'grav', 'phys', 'mirror_cube,blink_bug,sdrone', 'sdrone', 'prism_core', 'planet', 'vortex,hive,missile'),
    9: ('혹한 재생 빙원', 'regen_swarm', 'fire', 'light', 'ice,frost_mite,heal_jelly', 'frost_mite', 'cryo_golem', 'frost_emperor', 'missile'),
    10: ('강철 요새 관문', 'shield_wall', 'bolt', 'phys', 'iron,beetle,shield_bot', 'ufo', 'beetle_steel', 'mecha_crab', 'bolt'),
}
GIM = {  # 11 부터 쓰는 기믹 기본형: 이름 · 약점 · 저항 · 적 · 무리 · 카운터 · 더 섞는 적
    'meteor_rush': ('유성 폭격지대', 'phys', 'light', 'pebble,crack,bomb_rock', 'pebble', 'rail,cannon', ['fire', 'iron']),
    'regen_swarm': ('재생 나방 둥지', 'fire', 'grav', 'moth,spider,heal_jelly', 'moth', 'missile,wheel', ['ice', 'blink_bug']),
    'hyper_rush': ('초고속 거미 소굴', 'grav', 'phys', 'spider,frost_mite,blink_bug', 'spider', 'drone,vortex', ['mirror_cube', 'moth']),
    'shield_wall': ('전파 방벽 궤도', 'bolt', 'fire', 'ufo,shield_bot,shooter_ufo', 'ufo', 'bolt,tesla', ['iron', 'beetle']),
    'split_flood': ('분열 젤리 홍수', 'light', 'phys', 'jelly,split,lava_slime', 'jelly_mini', 'laser,tesla', ['fire', 'sdrone']),
    'titan_boss': ('타이탄 강림지', 'light', 'grav', 'jelly,ice,mirror_cube', 'jelly_mini', 'focus,laser', ['fire', 'sdrone']),
    'phase_blink': ('광학 점멸 함대', 'grav', 'phys', 'mirror_cube,blink_bug,sdrone', 'sdrone', 'vortex,hive,missile', ['ufo', 'shooter_ufo']),
    'heavy_armor': ('중장갑 요새', 'bolt', 'phys', 'iron,beetle,shield_bot', 'ufo', 'tesla,bolt', ['ufo', 'shooter_ufo']),
}
# 10 스테이지 주기: 4번 · 10번 = 중장갑 요새 (명세). 장별 "테마 강화"는 문서에 배치가 없어 아래처럼 (처음 값)
CYCLE = {i: S10[i][1] for i in S10}
CYCLE[4] = CYCLE[10] = 'heavy_armor'
CH_SWAP = {2: {6: 'hyper_rush'}, 3: {6: 'shield_wall', 9: 'phase_blink'}, 4: {3: 'meteor_rush', 9: 'titan_boss'}}
CH5 = {1: 'meteor_rush,split_flood', 2: 'regen_swarm,hyper_rush', 3: 'hyper_rush,phase_blink', 4: 'heavy_armor,regen_swarm', 5: 'split_flood,regen_swarm',
       6: 'shield_wall,hyper_rush', 7: 'titan_boss,shield_wall', 8: 'phase_blink,hyper_rush', 9: 'regen_swarm,split_flood', 10: 'heavy_armor,shield_wall'}

# Hp_Mul: 명세 3.2 표의 "기준 BaseHP"가 나오게 거꾸로 계산 (그 사이는 곱으로 고르게) · 40 은 4.2 "2.4 → 3.0"
BASEHP = {1: 210, 5: 473, 10: 938, 20: 2734, 30: 7138, 50: 36612, 70: 172828, 100: 1307550}


def raw_hp(n): return 210 * 1.085 ** (n - 1) * (1.15 if n % 10 == 0 else 1)


def hp_mul():
    an = {n: v / raw_hp(n) for n, v in BASEHP.items()}; an[40] = 3.0
    ks = sorted(an); out = {}
    for n in range(1, 101):
        a = max(k for k in ks if k <= n); b = min(k for k in ks if k >= n)
        out[n] = round(an[a] if a == b else math.exp(math.log(an[a]) + (math.log(an[b]) - math.log(an[a])) * (n - a) / (b - a)), 4)
    return out


# 12-04 사용자 요청: Hp_Mul 이 오르내리지 않고 1 ~ 100 계속 오르게 (False = 예전 STAGE_X 기믹별 보정)
HP_MUL_SMOOTH = True


# 12-04 사용자 "1~3 이 최적 → 100 까지 재산정 · 하루 10판 무과금 30일 30 · 360일 100" = tools/stage_fit_1204.py 가 만든 곡선 (지우면 아래 예전 곡선)
_FIT_1204 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stage_mul_1204.txt')
STAGE_FIT = [float(x) for x in open(_FIT_1204).read().split(',')] if os.path.exists(_FIT_1204) else None


def smooth_hp_mul(n):   # 1~40: 1.0 -> 3.0 (예전 값에 가장 가까운 고른 곡선) · 41~: 스테이지마다 +0.5% (100 = 4.05)
    if STAGE_FIT and 1 <= n <= len(STAGE_FIT): return STAGE_FIT[n - 1]
    return round(1 + 2 * ((n - 1) / 39) ** 0.51 if n <= 40 else 3.0 * 1.005 ** (n - 40), 4)


def stage_rows(old):
    hm = hp_mul(); rows = []
    for n in range(1, 101):
        ch = (n - 1) // 20 + 1; sl = (n - 1) % 10 + 1; blk = (n - 1) // 10 + 1
        if n <= 10:
            name, gim, weak, res, en, sw, el, bo, cnt = S10[n]
        else:
            gim = CH5[sl] if ch == 5 else CH_SWAP.get(ch, {}).get(sl, CYCLE[sl])
            gs = gim.split(','); g0 = GIM[gs[0]]
            name, weak, res, en, sw, cnt = g0[:6]
            if gs[0] == S10[sl][1]: name, res, en, sw = S10[sl][0], S10[sl][3], S10[sl][4], S10[sl][5]
            if gs[0] == 'heavy_armor' and sl == 10: name = '강철 요새 관문'
            ex = [x for x in g0[6] if x not in en.split(',')]
            en = ','.join(en.split(',') + [ex[blk % len(ex)]] + ([ex[(blk + 1) % len(ex)]] if blk >= 6 and len(ex) > 1 else []))
            for g in gs[1:]:
                for c in GIM[g][5].split(','):
                    if c not in cnt.split(','): cnt += ',' + c
            name += f' {blk}'
            el = S10[sl][6] if n <= 20 else old[n]['Elite']
            bo = old[n]['Boss']
        if n == 15: cnt = 'laser,drone,tesla'     # 12-01 7차 보정
        if n == 5: en = 'jelly,split,sdrone'      # 12-01 5차 보정 (15 · 25 … 는 그대로)
        if RESIST_OFF: res = None      # 12-03 상성 개편
        rows.append(dict(Stage=n, Name=name, Enemies=en, Swarm=sw, Elite=el, Boss=bo, Weak=weak, Resist=res, Gimmick=gim, Counter=cnt, Hp_Mul=smooth_hp_mul(n) if HP_MUL_SMOOTH else round(hm[n] * STAGE_X.get(n, 1), 4), Atk_Mul=smooth_hp_mul(n)))   # 12-04 사용자 요청: 공격력도 체력과 같은 곡선 (Config Stage_Atk_Mul_On 0 = 안 곱함)
    return rows


STRINGS = [
    ('gim_meteor_rush', '유성 폭격'), ('gimd_meteor_rush', '운석이 갈수록 쏟아지며 충돌 피해 5배! 물리 관통, 넉백 추천'),
    ('gim_regen_swarm', '재생 군체'), ('gimd_regen_swarm', '적이 매초 체력을 회복! 불 속성, 화상으로 회복을 막으세요'),
    ('gim_hyper_rush', '초고속 쇄도'), ('gimd_hyper_rush', '적이 매우 빠르게 돌진! 중력 감속, 점액으로 막으세요'),
    ('gim_shield_wall', '에너지 방벽'), ('gimd_shield_wall', '적이 주기적으로 보호막 생성! 번개 마비, 빙결로 깨세요'),
    ('gim_split_flood', '분열 증식'), ('gimd_split_flood', '적이 죽으면 더 많이 분열! 둔화하면 분열이 줄고 피해 증가'),
    ('gim_heavy_armor', '중장갑 요새'), ('gimd_heavy_armor', '적 장갑이 매우 단단함! 번개, 장갑 분쇄와 방어 파쇄 필수'),
    ('gim_titan_boss', '거대 괴수 강림'), ('gimd_titan_boss', '강력한 엘리트와 보스 등장! 집중 빔, 단일 극딜 필수'),
    ('gim_phase_blink', '광학 점멸 함대'), ('gimd_phase_blink', '직선 탄환 회피와 순간이동! 유도, 빔, 벌집으로 공략'),
    ('gim_weak', '약점'), ('gim_resist', '저항'), ('gim_counter', '추천'), ('gim_miss', '빗나감'),
    ('refresh_free', '무료 새로고침'), ('refresh_ad', '새로고침 남은 횟수 {0}/{1} (무료 먼저, 그다음 광고)'),
    ('stage_weak_hint', '약점 {0} 피해 {1}배'),      # 12-03 상성 개편 (rev11_tables.py 와 같게)
]


if __name__ == '__main__':
    for d in CARD + TURRET:
        assert not (set((d.get('Name') or '') + (d.get('Desc') or '') + (d.get('Info') or '')) & BAD), d
    for k, v in STRINGS: assert not (set(v) & BAD), k
    p = os.path.join(TB, 'Turret.xlsx'); wb = load_workbook(p); ws = wb['Turret']
    print('Turret', upsert(ws, 'Id', TURRET))
    ws = wb['Turret_Level']; head = [c.value for c in ws[1]]
    for r in range(2, ws.max_row + 1):
        lv = ws.cell(r, 1).value
        if not lv: continue
        a, b = turret_lv(int(lv)); ws.cell(r, head.index('Dmg_Bonus') + 1).value = a; ws.cell(r, head.index('Cd_Mul') + 1).value = b
    ws.cell(1, len(head)).value = '레벨당 피해 +6% (카드 피해와 따로 곱함) · 쿨 10레벨마다 -6% (11-30) · Shards/Gold = 다음 레벨 비용'
    wb.save(p)

    p = os.path.join(TB, 'Skin.xlsx'); wb = load_workbook(p); ws = wb.active
    r = upsert(ws, 'Id', [dict(Id=k, Ult_Rate=v) for k, v in SKIN_ULT.items()]); print('Skin', r); assert r[1] == 0; wb.save(p)      # 13차

    p = os.path.join(TB, 'Card.xlsx'); wb = load_workbook(p); ws = wb['Card']
    r = upsert(ws, 'Id', CARD); print('Card', r); assert r[1] == 0; wb.save(p)

    p = os.path.join(TB, 'Config.xlsx'); wb = load_workbook(p); ws = wb.active
    print('Config', upsert(ws, 'Key', [dict(Key=k, Value=v, Note=n) for k, v, n in CONFIG])); wb.save(p)

    p = os.path.join(TB, 'Enemy.xlsx'); wb = load_workbook(p); ws = wb['Enemy']
    ensure_col(ws, 'Trait')
    print('Enemy', upsert(ws, 'Id', ENEMY))
    r = upsert(ws, 'Id', [dict(Id=k, Exp=v) for k, v in ENEMY_EXP.items()]); print('Enemy Exp', r); assert r[1] == 0      # 12-02 경험치
    if RESIST_OFF:      # 12-03 상성 개편: 표에 있는 모든 적의 저항을 비움 (ENEMY 목록에 없는 적 포함)
        ri = [c.value for c in ws[1]].index('Resist') + 1; n = 0
        for r in range(2, ws.max_row + 1):
            if ws.cell(r, 1).value and ws.cell(r, ri).value not in (None, ''): ws.cell(r, ri).value = None; n += 1
        print('Enemy Resist 비움', n)
    ws.cell(1, len([c.value for c in ws[1]])).value = 'Hp_Mul · Atk_Mul 은 스테이지 기본값에 곱함 · Weak/Resist 배율 = Config Weak_Mul · Resist_Mul · Armor 받는 피해 감소 · Trait = regen:초당% shield aura blink dodge:확률 phase crash:배율 chill ranged:공속 dash'
    wb.save(p)

    p = os.path.join(TB, 'Stage.xlsx'); wb = load_workbook(p); ws = wb['Stage']
    for c in ('Resist', 'Gimmick', 'Gimmick_Desc', 'Counter', 'Atk_Mul'): ensure_col(ws, c)
    head = [c.value for c in ws[1]]
    old = {ws.cell(r, 1).value: {h: ws.cell(r, i + 1).value for i, h in enumerate(head) if h} for r in range(2, ws.max_row + 1)}
    print('Stage', upsert(ws, 'Stage', stage_rows(old)))
    ws.cell(1, len(head)).value = 'Enemies = 섞여 나오는 적 · Swarm = 무리 · Elite = 중간 보스 · Boss = 마지막 보스 · Weak/Resist = 스테이지 약점/저항 · Gimmick = 던전 기믹(쉼표로 2개) · Gimmick_Desc = 비우면 String gimd_ 글 · Counter = 추천 터렛(첫 카드 보장 순서)'
    wb.save(p)

    p = os.path.join(TB, 'String.xlsx'); wb = load_workbook(p); ws = wb['String']
    print('String', upsert(ws, 'Key', [dict(Key=k, KO=v) for k, v in STRINGS])); wb.save(p)
    print('ok')
