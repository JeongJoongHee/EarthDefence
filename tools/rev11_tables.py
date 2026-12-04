# -*- coding: utf-8 -*-
"""12-02 11차 수정안 (요청 사항/11차_수정안_기획서.md — Antigravity 명세) 표 반영
- Config: 온천 김 · 타이틀 대장 카피 1.3배 · 끈끈이 반투명 · 코스튬 액티브 · 배속
- String: ~요 문구 간결화 (명세 3.4절 (4)) + 보통/엘리트 기믹 설명 (3.1절) + 11차 새 키
- Turret Info 18 · Card Desc 23(+cb_g_h) · Skin Ult_Desc 16 (3.4절 (1)~(3))
- Frame: 돔 액티브 (Uses · Duration · Skill_Name 새 칸, 5.2절)
- Look: Costume/Mount 등급(Grade) · 다이아 가격 · 능력치 (4.2~4.3절) + Costume 액티브 스킬 7칸 (5.1절)
- Shop Product p_noads 설명 (6절) · Story 새 칸 Cut (2.1절, 프롤로그 8컷 · 에필로그 4컷)
사용: PYTHONUTF8=1 python tools/rev11_tables.py   그다음 Unity 배치 TableConverter.RunBatch
주의: 이 뒤에 iap1_tables.py(가격) · look_stats_tables.py(능력치) · card6_tables.py(카드 글) · fix9_tables.py / story46_apply.py(스토리 — Cut 칸이 지워짐)를
      다시 돌리면 11차 값이 되돌아감 → 다시 돌렸다면 이 도구를 마지막에 한 번 더.
주아 글꼴에 · × → — … ◀ ▶ ∞ 없음 → 화면 글자에 안 씀 (아래 check_glyphs 가 확인)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase2_tables import TB
from fix9_tables import upsert
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))

CONFIG = [
    ('Earth_Steam_On', 1, '11차 #1 #5: 지구 유자 온천 김 모락모락 (로비 지구 위 · 전투 기지 온천) · 0 = 끔'),
    ('Title_Walker_Scale', 1.3, '11차 #12: 타이틀 화면에서 지구 위를 걷는 대장 카피 크기 배율 (로비에 들어가면 1)'),
    ('Slime_Alpha', 0.32, '11차 #15: 끈끈이 점액 본체 최대 알파 (반투명으로 유성을 가리지 않게)'),
    ('Slime_Rim_Alpha', 0, '12-04 사용자 요청: 끈끈이 점액 범위 고리(둘레 보라 원) 없앰 0.48 -> 0 (0 = 안 보임)'),
    ('Field_Alpha', 0.35, '11차 #15: 예전 감속선(Drone_Slime 0) 최대 알파'),
    ('Basic_Costume_Skill', 1, '11차 #13: 기본 코스튬(우주 대원)도 액티브 스킬(버닝) 단추를 보임 · 0 = 숨김'),
    ('Skill_Yuzu_Haste', 25, '11차 #13: yuzu_blessing(유자 축복) 액티브의 아군 공속 +%'),
    ('Skill_Yuzu_Shield', 12, '11차 #13: yuzu_blessing 의 Val1 이 0 이면 회복 대신 기지 보호막 최대 체력 %'),
    ('Skill_Knock', 1.0, '11차 #13: burst_vuln(충격파) 액티브가 적을 밀어내는 거리(칸, 보스 제외)'),
    ('Speed_Allow_Half', 0, '11차 #16: 1 = 배속 단추에 x0.5 도 (예전) · 0 = x1 > x1.5 > x2'),
    ('Speed_Need_NoAds', 1, '11차 #16: 1 = 전투 배속은 광고 제거를 산 사람만 · 0 = 누구나 (예전)'),
    # 12-02 11차 결과 의견 (v11-play): 보스 체력바 · 타격감
    ('Boss_Bar_On', 1, '11차 의견: 보스 · 중간 보스 체력바를 화면 위(기믹 줄 아래)에 크게 (얼굴 · 이름 · % · 따라오는 흰 줄 · 10% 눈금) · 0 = 예전 머리 위 작은 줄'),
    ('Boss_Bar_Trail_Wait', 0.35, '11차 의견: 보스 체력바 흰 줄이 깎인 뒤 따라오기 시작할 때까지 초'),
    ('Hit_Fx_On', 1, '11차 의견 타격감: 맞으면 찌그러졌다 튀어 오름 · 뒤로 살짝 밀림(그림만) · 흰 번쩍 진하게 · 0 = 예전 (위치 · 피해 · 판정은 그대로)'),
    ('Hit_Punch', 0.16, '11차 의견: 맞을 때 찌그러짐 크기 (일반 적, 중간 보스 x0.5 · 보스 x0.35 · 치명 x1.6)'),
    ('Hit_Recoil', 0.09, '11차 의견: 맞을 때 뒤로 밀리는 그림 거리(칸, 일반 적 · 중간 보스 x0.4 · 보스 x0.25 · 치명 x1.6) — 실제 위치는 그대로'),
    ('Hit_Shake', 1, '11차 의견: 치명타가 보스 · 중간 보스에 맞을 때 · 보스/중간 보스를 잡을 때 화면 흔들림 (그리기만, 판정 그대로) · 0 = 끔'),
]

# 12-03 12차 수정안 (요청 사항/12차_수정안_기획서.md, Antigravity) — 조작 · 연출 · UI · 새 시스템 손잡이 (밸런스 값은 rework1130_tables.py REV12)
CONFIG += [
    ('Guardian_X_Max', 4.3, '12차 #2: 대장 카피 좌우 이동 범위(±칸, 지구 곡면을 따라 내려감) · 11차 1.5'),
    ('Guardian_Move', 5.8, '12차 #3: 끌 때 좌우 이동 속도(칸/초) — 묵직하게 · 11차 14'),
    ('Guardian_Smooth', 0.34, '12차 #3: 대장 카피가 목표에 닿는 시간(초) · 클수록 묵직 · 11차 0.22'),
    ('Sweep_Fit_Screen', 1, '12차 #4: 휩쓸기 레이저(l_bB)를 머리에서 화면 양 끝까지 재서 휘두름 · 0 = 예전 고정 각도(Sweep_From/To)'),
    ('Sweep_Margin_X', 0.55, '12차 #4: 휩쓸기 끝을 화면 가장자리에서 안쪽으로 당기는 칸'),
    ('Sweep_Target_Y', 6.5, '12차 #4: 휩쓸기 각도를 잴 높이(월드 y)'),
    ('Clear_Stars_On', 1, '12차 #5: 보통 스테이지 별 (기지 체력 100% = 3 · 50% 이상 = 2 · 그 아래 = 1) · 별 3개 스테이지만 엘리트 · 0 = 예전(보통을 깨면 엘리트)'),
    ('Story_Box_Y', 56, '12차 #6: 스토리 대화창 아래 끝 높이(px) · 11차 150'),
    ('Story_Cut_Top', 172, '12차 #6: 스토리 그림 액자 위 끝(px, 화면 위에서)'),
    ('Skill_Btn_Corner', 1, '12차 #7: 액티브 단추 = 화면 왼쪽 아래(버닝) · 오른쪽 아래(돔) 모서리 · 0 = 예전 바깥 터렛 위'),
    ('Skill_Btn_Side_Margin', 26, '12차 #7: 모서리 단추의 옆 여백(px)'),
    ('Skill_Btn_Bottom_Margin', 26, '12차 #7: 모서리 단추의 아래 여백(px)'),
    ('Dome_Hit_Fx', 1, '12차 #8: 돔이 맞으면 붉게(보호막만 맞으면 하늘색) 번쩍 · 체력바 흔들림 · 따라오는 연한 줄 · 피해 숫자 · 0 = 끔'),
    ('Shotgun_Life_Mul', 1, '12차 #9: 산탄 총알 수명 배율 (사거리 = Shotgun_Range_Mul 로 줄이고 수명은 그대로)'),
    ('Focus_Missile_Aim', 1, '12차 #10: 단일 집중 유도탄 첫 발 목표 직조준 · 선회 강화 · 바깥 칸은 안쪽으로 휨 · 0 = 예전'),
    ('Homing_Edge_Pad', 2, '12차 #10: 유도탄이 목표가 살아 있으면 화면 밖 이만큼(칸)까지 안 사라짐'),
    ('Charge_Burst_Fx', 1, '12차 #11: 충전 사격 발동 때 금빛 3연타 · 흔들림 · 충전 시간 동안 대장 카피 둘레 금빛 기운 · 0 = 예전'),
    ('Charge_Aura_Size', 2, '12차 #11: 충전 기운 크기 배율'),
    ('Combat_Power_On', 1, '12차 #15: 전투력 표시(로비 전투 · 터렛 · 장비 탭) + 오르면 토스트 · 0 = 숨김'),
]
# 12-04 요청 사항_14 (사용자 pptx): "무료 새로고침 없음 // 광고를 보고 새로고침" — 무료 1번을 광고 1번으로 (한 판 새로고침 수 2번 그대로)
CONFIG += [
    ('Refresh_Free', 0, '요청 사항_14: 무료 새로고침 없음 (11-30 방안 B 1 → 0)'),
    ('Refresh_Ad', 2, '요청 사항_14: 판마다 광고 새로고침 횟수 1 → 2 (무료였던 1번을 광고로 · 1 = 광고 1번만)'),
]

STRINGS = [
    ('stage_fold', '접기'), ('stage_unfold', '펼치기'), ('boss_bar_hp', '{0}%'),
    ('pick_card', '카드 1장 선택'), ('boss_card', '보스 처치! 추가 카드 선택'), ('win', '지구 방어 성공!'), ('lose', '방어선 붕괴'),
    ('elite_locked', '보통 체력 100% (별 3개) 클리어 시 해금'), ('stamina_lack', '스태미나 부족'), ('unlock_at', '스테이지 {0} 클리어 시 해금'),
    ('unlocked', '신규 터렛 해금!'), ('no_chip', '장착 가능한 회로 없음'), ('attend_done', '오늘 수령 완료'),
    ('tut_move', '화면을 좌우로 끌면 대장 카피 이동'), ('tut_card', '카드 1장 선택, 동일 터렛 선택 시 별 누적'),
    ('tut_star', '별 4개 달성! 돌파 카드로 터렛 진화'), ('tut_turret', '전투 보상으로 얻은 조각으로 터렛 강화'),
    ('tut_gear', '신규 장비 획득! 장비 탭에서 장착'), ('tut_elite', '엘리트 난이도 개방! 고강도 전투, 보상 2배'),
    ('reward_get', '보상 획득!'), ('lab_hint', '터렛 드래그 배치, 배치된 터렛 터치 시 강화 설정'),
    ('ch_endless_desc', '생존 시간 비례 골드, 다이아 대량 획득'), ('ch_survival_desc', '3분 보스 러시 생존 시 다이아, 장비, 회로 획득'),
    ('ch_no_ticket', '일일 입장 횟수 소진'), ('survival_win', '엘리트 군단 격퇴 성공!'), ('no_dia', '다이아 부족'), ('iap_off', '결제 준비 중'),
    ('got_double', '보상 2배 수령 완료!'), ('cloud_none', '클라우드 저장 기록 없음'), ('cloud_saved', '클라우드 저장 완료'),
    ('cloud_cmp', '적용할 데이터 선택'), ('merge_none', '합성 가능한 재료 없음'), ('merge_can', '{0}회 합성 가능'),
    ('up_next_cd', 'Lv {0} 달성 시 공격 속도 상승'), ('chip_where', '장착 슬롯 선택'), ('chip_tap_slot', '빈 칸은 장착, 사용 중인 칸은 교체'),
    ('cheat_note', '개발 시험용 메뉴 (출시 빌드 Config Cheat_On 0 숨김)'), ('chip_confirm_q', '{0} {1}번 칸 장착 확인'),
    ('chip_swap', '기존 회로 {0} 가방 반환'), ('parts_info', '부품: 장비 강화 재료 (분해, 상점 상자 획득)'),
    ('patrol_popup', '누적 순찰 시간 {0}'), ('patrol_wait', '순찰 중 ({0} 후 수령 가능)'), ('patrol_max', '최대 {0}시간 누적'),
    ('stage_weak_hint', '약점 {0} 피해 {1}배'), ('boss_rage', '보스 광폭화!'),
    ('slot_pick', '{0} 배치 슬롯 선택'), ('slot_pick2', '배치할 빈 칸 선택'),
    ('title_sub', '우주 운석으로부터 따끈한 유자 온천 지구를 사수하라!'), ('title_enter_desc', '구글 계정 연동 시 진행 기록 안전 보호'),
    ('title_guest_warn', '게스트 모드 주의!'),
    ('title_guest_desc', '게스트는 앱 삭제, 기기 변경 시 기록이 소멸됩니다.\n설정에서 언제든 구글 계정을 연동할 수 있습니다.'),
    ('quit_ask', '게임을 종료하시겠습니까?'), ('preset_saved', '프리셋 {0} 저장 완료'), ('preset_loaded', '프리셋 {0} 적용 완료'),
    ('preset_missing', '프리셋 {0} 적용 (부족한 회로 {1}개 제외)'), ('preset_nothing', '저장된 프리셋 없음'),
    ('look_tap_tip', '항목 터치 시 상단 미리 보기'), ('look_no_mount', '탈것 미탑승 (기본 보행)'),
    ('ad_loading', '광고 준비 중, 잠시 후 재시도'), ('ad_fail', '광고 호출 실패, 잠시 후 재시도'), ('iap_restored', '{0} 구매 복원 완료'),
    ('iap_connecting', '스토어 연결 중, 잠시 후 재시도'), ('iap_deferred', '결제 승인 대기 중'), ('iap_invalid', '결제 검증 실패'),
    ('iap_cancel', '결제 취소됨'), ('iap_pending', '이전 결제 처리 중'), ('iap_fail', '결제 실패'),
    ('cheat_reset_ask', '모든 진행 데이터를 초기화하고 타이틀로 돌아갑니다.\n초기화 후 복구 불가'), ('cheat_reset_done', '데이터 초기화 완료'),
    ('dome_spent', '이번 전투 사용 횟수 소진'), ('shard_rate_note', '터렛 조각: 해금된 터렛 중 균등 확률 획득'),
    ('free_attend', '출석 {0}회 달성 보상 ({1}/{0})'), ('free_why_attend', '출석 {0}회 달성 보상'), ('free_why_stage', '스테이지 {0} 클리어 보상'),
    # 11차 새 키
    ('story_prev', '이전'), ('enemy_normal_head', '일반 몬스터'), ('elite_head_short', '중간 보스'), ('boss_head_short', '보스'),
    ('elite_stage_sub', '적 물량 1.25배, 강함 +10단계  |  골드, 조각 2배, 드롭 등급 상승'),
    ('speed_need_noads', '영구 광고 제거 구매 시 배속 사용 가능'), ('dome_full_hp', '기지 체력이 이미 가득 참'),
    ('look_active_fmt', '액티브: {0} ({1})'), ('story_replay', '스토리'), ('story_replay_pro', '프롤로그 다시 보기'),
    ('story_none', '이 스테이지는 스토리 없음'), ('look_grade_0', '기본'), ('skill_none', '액티브 없음'),
    # 12-03 12차 (기획서 4.1 · 4.2 · 3.x 문구 그대로, elite_locked 는 위 줄을 12차 문구로)
    ('clear_star_3', '체력 100% 완벽 클리어! 엘리트 개방'), ('clear_star_need', '남은 체력 {0}% - 100% 클리어(별 3개) 시 엘리트 개방'),
    ('charge_burst', '충전 폭주!'), ('cp_label', '전투력 {0}'), ('cp_up', '전투력 +{0} ({1})'),
    # 12-04 요청 사항_14
    ('stage_info', '스테이지 정보'), ('look_active_tag', '액티브'), ('frame_active_tag', '액티브 {0}회'),
    ('refresh_ad', '광고 새로고침 남은 횟수 {0}/{1}'),
    ('res_stage', '스테이지'), ('res_kills', '처치'), ('res_lv', '레벨'), ('res_time', '버틴 시간'), ('res_mode', '모드'), ('res_reward', '획득 보상'),
]

# 3.1절 보통(gimd_*) · 엘리트(gimd_elite_*) 기믹 설명
GIM = [
    ('meteor_rush', '운석 물량 쇄도, 충돌 피해 5배! 물리 관통 유효', '강화 운석 폭우 1.25배! 충돌 즉사 주의, 보상 2배'),
    ('regen_swarm', '적 초당 체력 재생! 불 속성 화상으로 회복 차단', '고체력 재생 군단 쇄도! 화상 지속 화력 필수, 보상 2배'),
    ('hyper_rush', '적 이동 속도 급증! 중력 감속과 점액 장판 유효', '초고속 증원 부대 1.25배! 광역 감속 제어 필수, 보상 2배'),
    ('shield_wall', '주기적 보호막 생성! 번개 공격으로 즉시 파쇄', '고내구 방벽 부대 쇄도! 번개 연쇄 파쇄 필수, 보상 2배'),
    ('split_flood', '처치 시 추가 분열! 둔화 걸면 분열 억제, 피해 증가', '대규모 분열 물량전! 감속 장판과 빛 광역 필수, 보상 2배'),
    ('heavy_armor', '적 전체 높은 장갑! 번개 약화와 방어 파쇄 유효', '중장갑 정예군 강림! 장갑 무시, 약화 세팅 필수, 보상 2배'),
    ('titan_boss', '중간 보스 3회, 초대형 보스 출현! 단일 집중 화력 유효', '초거대 정예 괴수 연속 강림! 극딜 화력 필수, 보상 2배'),
    ('phase_blink', '직선 탄 회피와 순간이동! 유도탄, 빔, 벌집 유효', '고속 점멸 회피단 1.25배! 확정 명중 무기 필수, 보상 2배'),
]

TURRET_INFO = {
    'guardian': '가까운 적 고속 연사. 드래그로 좌우 이동, 충전 시 강화탄 발사',
    'rail': '직선 관통 포탄 발사. 돌파 시 폭발탄 또는 분열탄 강화',
    'laser': '2초간 직선 관통 레이저 조사. 돌파 시 다중 갈래 또는 휩쓸기 강화',
    'drone': '적 밀집 지점에 반투명 점액 투하. 범위 내 적 지속 감속, 피해',
    'hive': '유도 벌 로봇 3기 출격. 적을 추적하며 각 7회 타격',
    'missile': '추적 미사일 광역 폭발. 돌파 시 보조 미사일 또는 고열 화상 추가',
    'bolt': '최장 사거리 세로줄 단발 강타 낙뢰. 에너지 보호막 즉시 파쇄',
    'cannon': '근중거리 대구경 폭발 포탄. 범위 적 밀쳐내기 (보스 제외)',
    'focus': '단일 대상 끝까지 집중 조사. 유지 시간에 비례해 피해 증폭',
    'vortex': '주변 적을 끌어모으는 중력장 발사. 광역 폭발 타워와 최고 궁합',
    'wheel': '벽과 방어막에 튕기는 화염 바퀴 사출. 최대 45회 타격',
    'tesla': '3회 연쇄 폭발 번개 발사, 적 장갑 약화. 단독 보스 추가 낙뢰',
    'boomerang': '직선 왕복 관통 부메랑 투척. 복귀 경로 적 재타격',
    'frost_cannon': '광역 폭발 서리 포탄 발사. 피격 적 전체 피해 및 감속',
    'flamethrower': '직선 관통 화염 방사. 경로 위 지속 화상 지대 생성',
    'plasma_saw': '적중 지점에 3초 지속 회전 톱날 생성. 기본 장갑 무시 30%',
    'meteor_mortar': '적 밀집 구역에 유성 3연속 광역 폭격',
    'prism_beacon': '비공격 지원탑. 9초마다 5초간 아군 전체 피해 대폭 증폭',
}
CARD_DESC = {
    'l_bB': '배치 위치 반대편까지 전장 전체 레이저 휩쓸기', 'h_wasp': '7회 사격 대신 강력한 단발 자폭 타격',
    'f_rope': '조사 대상 대폭 감속 및 지속 밀쳐내기', 'v_tele': '1.5초 포획 시 30% 확률로 상단 강제 송환',
    'w_accel': '벽, 방어막 반사마다 이동 속도 가속', 't_strip': '번개 폭발 적중 시 적 장갑 영구 제거',
    'cb_g_h': '총알 피해 +40%, 연사 속도 +10%, 처치 시 20% 확률 벌 소환',
}
NEW_CARD_DESC = '빈 칸에 새 터렛 배치'      # new_* 18장
SKIN_ULT = {
    'sk_rail': '거대 관통 광선 직선 일소', 'sk_laser': '3줄 레이저 전장 휩쓸기', 'sk_drone': '점액 장판 3개 동시 투하',
    'sk_hive': '벌 로봇 15기 일제 출격', 'sk_missile': '미사일 12발 전장 융단 폭격', 'sk_bolt': '낙뢰 7줄 동시 강타',
    'sk_cannon': '특대 포탄 광역 폭발, 밀쳐내기', 'sk_focus': '집중 빔 3줄 동시 조사', 'sk_wheel': '불바퀴 6개 동시 사출',
    'sk_tesla': '3줄 번개 각 12회 연쇄 타격', 'sk_boomerang': '대형 부메랑 2개 교차 휩쓸기', 'sk_frost_cannon': '중앙 특대 눈꽃탄 광역 빙결',
    'sk_flamethrower': '3갈래 화염 방사 및 용암 지대', 'sk_plasma_saw': '초대형 흡인 톱날 지속 절삭', 'sk_meteor_mortar': '밀집 구역 대형 유성 6발 폭격',
    'sk_vortex': '초대형 블랙홀 전장 전체 흡인',
}

# 5.2절 돔 액티브: Id → (Enabled, Skill_Name, Effect, Uses, Base, Per_Star, Duration, Cooldown, Price_Dia, Desc)
FRAME = {
    'basic':   (1, '', 'none', 0, 0, 0, 0, 0, 0, '특수 능력 없음'),
    'frost':   (1, '얼음 파동', 'freeze_all', 2, 3, 0.5, 0, 20, 2000, '액티브(2회): 적 전체 {0}초 빙결'),
    'prism':   (1, '무지개 증폭', 'atk_buff', 2, 100, 20, 5, 20, 2500, '액티브(2회): 5초간 전체 공격력 +{0}%'),
    'thorn':   (1, '가시 무적', 'invuln', 2, 5, 0.75, 0, 20, 1500, '액티브(2회): {0}초간 적 공격 무시(무적)'),
    'bloom':   (1, '생명의 꽃', 'heal_pct', 2, 20, 4, 0, 20, 1500, '액티브(2회): 기지 체력 {0}% 즉시 회복'),
    'starsea': (0, '별똥별 폭격', 'starfall_act', 2, 600, 150, 0, 20, 2200, '액티브(2회): 전체 적 {0}% 유성 폭격'),
    'gold':    (0, '황금 섬광', 'gold_act', 2, 2, 0.4, 8, 20, 1800, '액티브(2회): 전체 {0}초 정지, 8초 골드 2배'),
}

# 4.2절 코스튬: Id → (Grade, Price_Dia, Stat1, Val1, Stat2, Val2)   + 5.1절 액티브 (Skill_Name, Kind, Val1, Val2, Dur, Cd, Desc)
COSTUME = {
    'basic': (0, 0, None, None, None, None), 'rain': (1, 500, 'base_atk', 3, 'reduce', 4),
    'ninja': (2, 600, 'cd', 2, 'crit', 2.5), 'sleepy': (2, 600, 'base_atk', 3, 'cd', 2),
    'lion': (3, 1200, 'base_atk', 6, 'crit_dmg', 15), 'dino': (3, 1200, 'base_atk', 6, 'base_hp', 3.5), 'duck': (3, 1200, 'base_atk', 5, 'crit', 4),
    'panda': (4, 2000, 'base_atk', 8, 'reduce', 10), 'king': (4, 2000, 'base_atk', 8, 'cd', 3), 'onsen': (5, 3500, 'base_atk', 10, 'base_hp', 6),
    'chef': (2, 600, 'cd', 2, 'crit_dmg', 12), 'bee': (2, 600, 'cd', 2, 'crit', 2.5), 'farmer': (2, 600, 'base_atk', 3, 'base_hp', 3),
    'winter': (2, 600, 'base_hp', 3, 'reduce', 6), 'detective': (3, 1200, 'crit', 4.5, 'crit_dmg', 16), 'bunny': (3, 1200, 'cd', 3, 'base_atk', 4),
    'frog': (3, 1200, 'crit', 3.5, 'shield_pct', 4), 'strawberry': (3, 1200, 'base_atk', 6, 'crit_dmg', 15),
    'gnome': (4, 2000, 'cd', 3.5, 'base_hp', 6), 'pirate': (4, 2000, 'base_atk', 8, 'crit', 4.5), 'knight': (4, 2000, 'base_atk', 7, 'reduce', 12),
    'shark': (4, 2000, 'crit', 5.5, 'crit_dmg', 28), 'pumpkin': (4, 2000, 'base_atk', 7, 'shield_pct', 5), 'cowboy': (4, 2000, 'base_atk', 7.5, 'cd', 3),
    'wizard': (5, 3500, 'base_atk', 10, 'crit_dmg', 32), 'hero': (5, 3500, 'base_atk', 10, 'crit', 5.5), 'angel': (5, 3500, 'base_atk', 9, 'shield_pct', 6),
}
SKILL = {
    'basic': ('버닝', 'overdrive', 60, 25, 6, 45, '6초간 대장 공속 +60%, 피해 +25%'),
    'rain': ('우비 방수막', 'shield_haste', 8, 15, 6, 45, '기지 보호막 8%, 6초간 전체 공속 +15%'),
    'ninja': ('그림자 속사', 'overdrive', 110, 45, 6, 42, '6초간 대장 공속 +110%, 피해 +45%'),
    'sleepy': ('별빛 집중', 'shield_haste', 10, 22, 6, 42, '기지 보호막 10%, 6초간 전체 공속 +22%'),
    'lion': ('사자의 포효', 'burst_vuln', 280, 25, 6, 40, '전체 충격파 280% 밀쳐내기, 6초 취약 +25%'),
    'dino': ('공룡 화염탄', 'meteor_burn', 320, 25, 6, 40, '전체 화염 폭발 320%, 6초간 전체 피해 +25%'),
    'duck': ('오리 응원단', 'team_crit', 20, 45, 7, 40, '7초간 전체 치명 확률 +20%, 치명 피해 +45%'),
    'panda': ('대나무 수호진', 'shield_haste', 18, 32, 7, 38, '기지 보호막 18%, 7초간 전체 공속 +32%'),
    'king': ('왕의 총공격', 'yuzu_blessing', 0, 40, 7, 38, '기지 보호막 12%, 7초간 전체 피해 +40%, 공속 +25%'),
    'onsen': ('황금 유자 온천', 'yuzu_blessing', 12, 55, 8, 36, '체력 12% 회복, 8초간 전체 피해 +55%, 공속 +25%'),
    'chef': ('화구 가열', 'meteor_burn', 220, 18, 6, 42, '전체 화염 220%, 6초간 전체 피해 +18%'),
    'bee': ('일벌 가속', 'overdrive', 100, 40, 6, 42, '6초간 대장 공속 +100%, 피해 +40%'),
    'farmer': ('풍년 새참', 'shield_haste', 12, 18, 6, 42, '기지 보호막 12%, 6초간 전체 공속 +18%'),
    'winter': ('포근 목도리', 'shield_haste', 14, 16, 6, 42, '기지 보호막 14%, 6초간 전체 공속 +16%'),
    'detective': ('약점 간파', 'team_crit', 22, 40, 7, 40, '7초간 전체 치명 확률 +22%, 치명 피해 +40%'),
    'bunny': ('토끼 질주', 'shield_haste', 12, 28, 7, 40, '기지 보호막 12%, 7초간 전체 공속 +28%'),
    'frog': ('도약 충격파', 'burst_vuln', 260, 25, 6, 40, '전체 충격파 260% 밀쳐내기, 6초 취약 +25%'),
    'strawberry': ('달콤 폭발', 'meteor_burn', 300, 25, 6, 40, '전체 달콤 폭발 300%, 6초간 전체 피해 +25%'),
    'gnome': ('숲의 숨결', 'yuzu_blessing', 8, 32, 7, 38, '체력 8% 회복, 7초간 전체 피해 +32%, 공속 +25%'),
    'pirate': ('함포 일제사격', 'meteor_burn', 450, 35, 7, 38, '전체 포격 450%, 7초간 전체 피해 +35%'),
    'knight': ('성기사 방벽', 'shield_haste', 22, 28, 7, 38, '기지 보호막 22%, 7초간 전체 공속 +28%'),
    'shark': ('광란의 이빨', 'team_crit', 28, 65, 7, 38, '7초간 전체 치명 확률 +28%, 치명 피해 +65%'),
    'pumpkin': ('유령 비명', 'burst_vuln', 380, 35, 7, 38, '전체 충격파 380% 밀쳐내기, 7초 취약 +35%'),
    'cowboy': ('황야의 속사', 'overdrive', 160, 80, 7, 36, '7초간 대장 공속 +160%, 피해 +80%'),
    'wizard': ('메테오 스톰', 'meteor_burn', 650, 50, 8, 36, '전체 운석 폭격 650%, 8초간 전체 피해 +50%'),
    'hero': ('히어로 각성', 'team_crit', 35, 90, 8, 36, '8초간 전체 치명 확률 +35%, 치명 피해 +90%'),
    'angel': ('천상의 축복', 'yuzu_blessing', 15, 48, 8, 36, '체력 15% 회복, 8초간 전체 피해 +48%, 공속 +25%'),
}
# 12-04 요청 사항_14 "탈것의 옵션을 시작 보호막과 방어력은 제거하고 공격 관련 옵션으로 변경":
#   시작 보호막(shield_pct) → 치명 확률(crit) · 방어력(reduce) → 기지 공격력(base_atk), 같은 점수 (명세 1단위 가중치 shield 0.90 / crit 0.80 · reduce 0.35 / base_atk 0.70, 0.5 단위 반올림)
#   한 줄에 같은 키가 겹치면 다른 공격 키 (예전 값 = MOUNT_11)
MOUNT_11 = {
    'none': (0, 0, None, None, None, None), 'ladybug': (1, 700, 'base_hp', 4, 'reduce', 6),
    'star': (2, 800, 'shield_pct', 4, 'cd', 2), 'seahorse': (2, 800, 'base_hp', 4, 'shield_pct', 3.5),
    'broom': (3, 1500, 'base_hp', 6, 'crit', 4), 'surf': (3, 1500, 'shield_pct', 5, 'cd', 3), 'duckboat': (3, 1500, 'base_hp', 6, 'shield_pct', 4.5),
    'unicorn': (4, 2500, 'base_hp', 9, 'shield_pct', 6), 'corgi': (4, 2500, 'base_hp', 8, 'cd', 3.5), 'tub': (5, 4000, 'base_hp', 11, 'reduce', 18),
    'cloud': (2, 800, 'shield_pct', 4, 'reduce', 7), 'carpet': (3, 1500, 'shield_pct', 5, 'reduce', 11), 'plane': (4, 2500, 'base_hp', 7.5, 'base_atk', 7.5),
    'whale': (4, 2500, 'base_hp', 10, 'reduce', 10), 'hoverbike': (5, 4000, 'reduce', 20, 'cd', 5.5), 'trex': (5, 4000, 'base_hp', 11, 'base_atk', 9),
    'ufo': (5, 4000, 'base_hp', 10, 'shield_pct', 8.5),
}
PT = {'base_atk': 0.70, 'cd': 1.25, 'crit': 0.80, 'crit_dmg': 0.16, 'base_hp': 0.75, 'shield_pct': 0.90, 'reduce': 0.35}
SWAP = {'shield_pct': ('crit', 'base_atk'), 'reduce': ('base_atk', 'crit')}      # 바꿀 키 (첫째가 겹치면 둘째)
def _swap(row):
    g, pr, k1, v1, k2, v2 = row
    def one(k, v, other):
        if k not in SWAP: return k, v
        nk = SWAP[k][0] if SWAP[k][0] != other else SWAP[k][1]
        return nk, round(v * PT[k] / PT[nk] * 2) / 2
    k1n, v1n = one(k1, v1, k2) if k1 else (k1, v1)
    k2n, v2n = one(k2, v2, k1n) if k2 else (k2, v2)
    return (g, pr, k1n, v1n, k2n, v2n)
MOUNT = {k: _swap(v) for k, v in MOUNT_11.items()}
# 2.1절 컷 (Id, Seq 구간, Cut)
CUTS = [('prologue', 1, 1, 'pro_01_earth_vein'), ('prologue', 2, 2, 'pro_02_peaceful_onsen'), ('prologue', 3, 3, 'pro_03_frozen_stars'),
        ('prologue', 4, 4, 'pro_04_rabbit_scope'), ('prologue', 5, 7, 'pro_05_armada_rush'), ('prologue', 8, 9, 'pro_06_queen_vs_capy'),
        ('prologue', 10, 11, 'pro_07_dome_awaken'), ('prologue', 12, 13, 'pro_08_captain_ready'),
        ('epilogue', 1, 4, 'epi_01_king_melt'), ('epilogue', 5, 6, 'epi_02_yuzu_gift'), ('epilogue', 7, 10, 'epi_03_galaxy_warm'), ('epilogue', 11, 13, 'epi_04_grand_party')]
NOADS_DESC = '광고 없이 즉시 보상, 전투 배속 해금'


def ensure_col(ws, name):
    """칸이 없으면 메모(빈 머리 · '메모' · 긴 설명) 칸 앞에 끼움. 칸 번호(1부터)를 돌려줌"""
    head = [c.value for c in ws[1]]
    if name in head: return head.index(name) + 1
    at = len(head) + 1
    for i, h in enumerate(head):
        if h is None or (isinstance(h, str) and (h.startswith('메모') or len(h) > 30)): at = i + 1; break
    ws.insert_cols(at); ws.cell(1, at).value = name
    return at


def set_rows(ws, key, values):
    """values = {id: {칸: 값}} — 없는 줄은 오류"""
    head = [c.value for c in ws[1]]; ki = head.index(key) + 1
    at = {ws.cell(r, ki).value: r for r in range(2, ws.max_row + 1) if ws.cell(r, ki).value}
    miss = set(values) - set(at); assert not miss, (ws.title, miss)
    for i, d in values.items():
        for k, v in d.items(): ws.cell(at[i], head.index(k) + 1).value = v
    return len(values)


def all_texts():
    out = [v for _, v in STRINGS] + [x for g in GIM for x in g[1:]] + list(TURRET_INFO.values()) + list(CARD_DESC.values()) + [NEW_CARD_DESC]
    out += list(SKIN_ULT.values()) + [f[1] + f[9] for f in FRAME.values()] + [s[0] + s[6] for s in SKILL.values()] + [NOADS_DESC]
    return out


def check_glyphs():
    from fontTools.ttLib import TTFont
    cmap = TTFont(os.path.join(HERE, 'fonts', 'Jua-Regular.ttf')).getBestCmap()
    bad = sorted({ch for s in all_texts() for ch in s if ch not in '\n' and ord(ch) not in cmap})
    assert not bad, '주아 글꼴에 없는 글자: ' + repr(bad)
    print('글꼴 확인: 새 글자', len(all_texts()), '줄 모두 주아에 있음')


def main():
    check_glyphs()
    wb = load_workbook(os.path.join(TB, 'Config.xlsx')); print('Config', upsert(wb.active, 'Key', [dict(Key=k, Value=v, Note=n) for k, v, n in CONFIG])); wb.save(os.path.join(TB, 'Config.xlsx'))

    p = os.path.join(TB, 'String.xlsx'); wb = load_workbook(p)
    rows = [dict(Key=k, KO=v) for k, v in STRINGS]
    for g, n, e in GIM: rows += [dict(Key='gimd_' + g, KO=n), dict(Key='gimd_elite_' + g, KO=e)]
    print('String', upsert(wb['String'], 'Key', rows)); wb.save(p)

    p = os.path.join(TB, 'Turret.xlsx'); wb = load_workbook(p)
    print('Turret Info', set_rows(wb['Turret'], 'Id', {k: {'Info': v} for k, v in TURRET_INFO.items()})); wb.save(p)

    p = os.path.join(TB, 'Card.xlsx'); wb = load_workbook(p); ws = wb['Card']
    head = [c.value for c in ws[1]]; ids = [ws.cell(r, 1).value for r in range(2, ws.max_row + 1)]
    d = dict(CARD_DESC); d.update({i: NEW_CARD_DESC for i in ids if isinstance(i, str) and i.startswith('new_')})
    print('Card Desc', set_rows(ws, 'Id', {k: {'Desc': v} for k, v in d.items()})); wb.save(p)

    p = os.path.join(TB, 'Skin.xlsx'); wb = load_workbook(p)
    print('Skin Ult_Desc', set_rows(wb['Skin'], 'Id', {k: {'Ult_Desc': v} for k, v in SKIN_ULT.items()})); wb.save(p)

    p = os.path.join(TB, 'Frame.xlsx'); wb = load_workbook(p); ws = wb['Frame']
    for c in ('Skill_Name', 'Uses', 'Duration'): ensure_col(ws, c)
    vals = {}
    for i, (en, sn, ef, us, bv, ps, du, cd, pr, ds) in FRAME.items():
        vals[i] = dict(Enabled=en, Skill_Name=sn or None, Effect=ef, Uses=us, Base=bv, Per_Star=ps, Duration=du, Cooldown=cd, Price_Dia=pr, Desc=ds)
    print('Frame', set_rows(ws, 'Id', vals))
    for c in ws[1]:
        if isinstance(c.value, str) and c.value.startswith('효과 값'):
            c.value = ('효과 값 = Base + Per_Star x (별-1) · 11차: 모두 전투 오른쪽 단추 액티브 (Uses = 한 판 횟수 · Cooldown = 다음 사용까지 초 · Duration = 지속 초) · '
                       'Effect: none(단추 숨김) · freeze_all(빙결 {0}초) · atk_buff(공격력 +{0}%) · invuln({0}초 무적) · heal_pct(체력 {0}% 회복) · starfall_act · gold_act · Tint = 돔 색 · Glow = 둘레 빛')
    wb.save(p)

    p = os.path.join(TB, 'Look.xlsx'); wb = load_workbook(p)
    for sheet, table in (('Costume', COSTUME), ('Mount', MOUNT)):
        ws = wb[sheet]; ensure_col(ws, 'Grade')
        extra = ('Skill_Name', 'Skill_Kind', 'Skill_Val1', 'Skill_Val2', 'Skill_Dur', 'Skill_Cd', 'Skill_Desc') if sheet == 'Costume' else ()
        for c in extra: ensure_col(ws, c)
        vals = {}
        for i, (g, pr, s1, v1, s2, v2) in table.items():
            row = dict(Grade=g, Price_Dia=pr, Stat1=s1, Val1=v1, Stat2=s2, Val2=v2)
            if sheet == 'Costume':
                sn, kd, a, b, du, cd, ds = SKILL[i]
                row.update(Skill_Name=sn, Skill_Kind=kd, Skill_Val1=a, Skill_Val2=b, Skill_Dur=du, Skill_Cd=cd, Skill_Desc=ds)
            vals[i] = row
        print(sheet, set_rows(ws, 'Id', vals))
        for c in ws[1]:
            if isinstance(c.value, str) and c.value.startswith('메모') and 'Grade' not in c.value:
                c.value += ' · 11차: Grade = 0 기본 · 1 일반 · 2 고급 · 3 희귀 · 4 영웅 · 5 전설 (장비 등급 색과 같은 테두리, 목록은 등급 순)' + (
                    ' · Skill_* = 전투 왼쪽 단추 액티브 (Kind: overdrive · shield_haste · burst_vuln · meteor_burn · team_crit · yuzu_blessing)' if sheet == 'Costume' else '')
    wb.save(p)

    p = os.path.join(TB, 'Shop.xlsx'); wb = load_workbook(p)
    print('Shop p_noads', set_rows(wb['Product'], 'Id', {'p_noads': {'Desc': NOADS_DESC}})); wb.save(p)

    p = os.path.join(TB, 'Story.xlsx'); wb = load_workbook(p); ws = wb['Story']
    ci = ensure_col(ws, 'Cut'); head = [c.value for c in ws[1]]
    ii, si = head.index('Id') + 1, head.index('Seq') + 1; n = 0
    for r in range(2, ws.max_row + 1):
        sid, seq = ws.cell(r, ii).value, ws.cell(r, si).value
        cut = next((c for i, a, b, c in CUTS if i == sid and seq is not None and a <= int(seq) <= b), None)
        ws.cell(r, ci).value = cut; n += cut is not None
    print('Story Cut', n, '줄'); wb.save(p)
    print('ok')


if __name__ == '__main__':
    main()
