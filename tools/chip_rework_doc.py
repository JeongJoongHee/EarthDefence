# -*- coding: utf-8 -*-
"""12-04 사용자 "Gemini 보고서(갤럭시 디펜스 장비 · 칩 분석)를 바탕으로 회로 옵션을 재산정해서 html 문서로"
→ 프로젝트 루트 `회로_옵션_재산정.html` (제안서 — 표는 안 바꿈)

계산은 게임 코드와 같은 식 (Core/Items.cs Loadout · Game/Combat.cs Calc · CondBonus):
  공격력 = 기지 공격력 x (1 + base_atk%) + 장비 공격력 x (1 + atk_pct%)
  조건 · 속성 피해 회로 = 카드 피해와 같은 "일반 브래킷"에 더함 → 카드 피해가 클수록 묽어짐
  치명 = 확률 x (배율 - 1) · 치명 체력 % = 치명 때 min(최대 체력 x %, 피해 x (Crit_Hp_Cap - 1))
  가속 = 공속 % · 회로 값 = Max x 등급 / 7 (ChipRow.Val)
상태(7일 · 30일 · 후반)는 Logs/Bal/bal_rev12ip_1000.json (12차 9차 무과금 30일 측정) 의 기지 레벨 · 장비.
사용: PYTHONUTF8=1 python tools/chip_rework_doc.py
"""
import csv, html, os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TB = os.path.join(ROOT, 'Earth_Defence', 'Assets', 'Resources', 'Tables')
OUT = os.path.join(ROOT, '회로_옵션_재산정.html')
E = html.escape


def rows(name):
    with open(os.path.join(TB, name + '.csv'), encoding='utf-8-sig') as f:
        return [r for r in csv.DictReader(f) if (r.get(list(r.keys())[0]) or '').strip()]


CFG = {}
for r in rows('Config'):
    k = list(r.values())
    CFG[k[0]] = k[1]
C = lambda k, d=0.0: float(CFG.get(k) or d)
GRADE = {int(r['Grade']): r for r in rows('Gear_Grade')}
PARTS = rows('Gear_Part')
PART_KO = {p['Part']: p['Name'] for p in PARTS}
PART_SHORT = {'weapon': '무기', 'helmet': '헬멧', 'suit': '우주복', 'shield': '방패', 'core': '코어', 'boots': '부츠', 'all': '모두'}
CHIPS = rows('Chip')
TOP = int(C('Chip_Grade_Top', 5))       # 지금 가장 높은 등급 (전설)


def chip_val(mx, q):
    v = mx * q / 7.0
    return round(v) if mx >= 20 else round(v, 3 if mx < 1 else 1)


# ---------- 진행 상태 (12차 9차 무과금 30일 측정, 씨앗 1000) ----------
def state(name, base_lv, gear):   # gear = [(등급, 레벨)] x 6 (Gear_Part 순서)
    atk_b = round(C('Atk_Base', 100) * C('Base_Atk_Growth', 1) ** (base_lv - 1) + C('Base_Atk_Per_Lv') * (base_lv - 1))
    hp_b = round(C('Base_HP', 3000) * C('Base_HP_Growth', 1) ** (base_lv - 1) + C('Base_HP_Per_Lv') * (base_lv - 1))
    tot = {}
    grow = C('Gear_Lv_Growth', 1)
    for p, (g, lv) in zip(PARTS, gear):
        if not g:
            continue
        mul = float(GRADE[g]['Mul'])
        for i in (1, 2):
            st = p[f'Stat{i}']
            v = (float(p[f'Base{i}']) + float(p[f'Per_Lv{i}']) * (lv - 1)) * mul
            if st in ('atk', 'hp'):
                v *= grow ** (lv - 1)
            tot[st] = tot.get(st, 0) + v
    crit = C('Crit_Rate', 0.05) + tot.get('crit', 0) / 100 + 0.05          # + 카드 치명 몇 장 (가정 +5%p)
    cm = C('Crit_Dmg', 1.5) + tot.get('crit_dmg', 0) / 100
    return dict(name=name, base_lv=base_lv, atk_b=atk_b, atk_g=tot.get('atk', 0), hp_b=hp_b, hp_g=tot.get('hp', 0),
                reduce=tot.get('reduce', 0), crit=min(1, crit), cm=cm, gear=gear)


def parse_gear(s):
    out = []
    for t in s.split():
        out.append((0, 0) if t == '-' else tuple(int(x) for x in t.split('/')))
    return out


bal = json.load(open(os.path.join(ROOT, 'Earth_Defence', 'Logs', 'Bal', 'bal_rev12ip_1000.json'), encoding='utf-8'))
day = {d['day']: d for d in bal['days']}
STATES = [state('7일', day[7]['baseLv'], parse_gear(day[7]['gear'])),
          state('30일', day[30]['baseLv'], parse_gear(day[30]['gear'])),
          state('후반', 109, [(6, 60)] * 6)]
S30 = STATES[1]

# ---------- 가정 (문서에 그대로 보여 줌) ----------
B = 1.5          # 카드 피해 브래킷 (한 판 카드 일반 피해 합 +150%)
SH = dict(elite=0.35, early=0.40, hp70=0.45, debuff=0.45, near=0.20, low_hp=0.05, boss_on=0.40,
          elem=0.30, turret=0.20, nonguard=0.80, dur=0.30, cards=10, turrets=4, heal_kills=2, breaks=3, hit=1.5)
ASSUME = [
    ('카드 피해 브래킷', '+150%', '한 판 일반 카드 피해 합. 조건 · 속성 회로는 여기에 더해져 묽어짐 (Combat.Calc ordinary)'),
    ('보스 · 엘리트 몫', '35%', '한 판 피해 중 중간 보스 · 보스에게 넣는 몫'),
    ('처음 2분 몫', '40%', '한 판 4분 중 앞 2분 피해 몫 (보스는 2분 뒤라 벽에는 안 걸림)'),
    ('체력 70% 넘는 적 몫', '45%', '선제 회로'),
    ('상태이상 걸린 적 몫', '45%', '드론 · 서리 · 마비 · 화상 덱 기준'),
    ('기지 근처 적 몫', '20%', '근접 방어'),
    ('기지 체력 30% 아래', '5%', '역습 — 거의 안 걸림'),
    ('보스가 있는 시간', '40%', '긴장'),
    ('한 속성 몫', '30%', '대장 카피(물리) + 터렛 4기 중 같은 속성 1~2기'),
    ('터렛 하나 몫', '20%', '터렛 전용 회로'),
    ('평균 고른 카드 수', '10장', '수집 회로 (한 판 동안 0 → 19장, 평균)'),
    ('치명 확률', '기본 5% + 장비 코어 + 카드 5%p', '상태마다 장비로 계산'),
    ('회복 기회', '보스 · 중간 보스 2번 · 돌파 3번', '회복 · 돌파 회복'),
    ('적 한 방', '기지 체력 1.5%', '반사막 한 번 = 이만큼 막음'),
]

# ---------- 가치 계산 (전설 = TOP 등급 회로 1개를 더 끼웠을 때) ----------
def value(stat, v, st, scope='board', turret=''):
    """돌려줌 (종류, 기대 %) — 종류 = 공격 · 방어 · 유틸"""
    atk_tot = st['atk_b'] + st['atk_g']
    hp_tot = st['hp_b'] + st['hp_g']
    cr, cm = st['crit'], st['cm']
    ex = 1 + cr * (cm - 1)
    br = lambda x, share=1.0: x / 100 * share / (1 + B) * 100
    if scope == 'turret':
        if stat == 'dmg':
            return '공격', br(v, SH['turret'])
        return '유틸', None
    if scope == 'all':
        if stat == 'cd':
            return '공격', v
        if stat == 'dur':
            return '공격', v * SH['dur']
        return '유틸', None
    if scope == 'cond':
        share = {'dmg': 1, 'hp70': SH['hp70'], 'elite_dmg': SH['elite'], 'early': SH['early'], 'low_hp': SH['low_hp'],
                 'debuff': SH['debuff'], 'near': SH['near'], 'boss_on': SH['boss_on']}
        if stat.startswith('el_'):
            return '공격', br(v, SH['elem'])
        if stat == 'per_turret':
            return '공격', br(v * SH['turrets'])
        if stat == 'per_card':
            return '공격', br(v * SH['cards'])
        return '공격', br(v, share.get(stat, 1))
    # board · card
    if stat == 'base_atk':
        return '공격', st['atk_b'] * v / 100 / atk_tot * 100
    if stat == 'atk_pct':
        return '공격', st['atk_g'] * v / 100 / atk_tot * 100
    if stat == 'atk_all':
        return '공격', v
    if stat == 'crit':
        return '공격', min(v / 100, 1 - cr) * (cm - 1) / ex * 100
    if stat == 'crit_dmg':
        return '공격', cr * v / 100 / ex * 100
    if stat == 'crit_hp':      # 보스 · 엘리트는 최대 체력이 커서 상한(피해 x 3)에 걸림 → 그 몫만 셈
        return '공격', cr * (C('Crit_Hp_Cap', 4) - 1) * SH['elite'] / ex * 100
    if stat == 'extra_shot':
        return '공격', min(v, C('Extra_Shot_Max', 0.5) * 100) * SH['nonguard']
    if stat == 'base_hp':
        return '방어', st['hp_b'] * v / 100 / hp_tot * 100
    if stat == 'hp_all':
        return '방어', v
    if stat == 'reduce':
        k = C('Reduce_K', 240)
        return '방어', ((k + st['reduce'] + v) / (k + st['reduce']) - 1) * 100
    if stat == 'shield_pct':
        return '방어', v
    if stat == 'immune':
        return '방어', round(v) * SH['hit']
    if stat == 'heal_elite':
        return '방어', v * SH['heal_kills']
    if stat == 'heal_break':
        return '방어', v * SH['breaks']
    return '유틸', None


# ---------- 원작 (Gemini 보고서 "갤럭시 디펜스 장비 · 칩 시스템 분석", 12-04 21:40) ----------
REPORT = {   # 우리 회로 id → (원작 옵션, 원작 확인 값, 원작 부위)
    'ch_atk': ('고정 공격력 +', '+70 ATK (궁극)', '모두 6부위'),
    'ch_atk_w': ('레벨 비례 공격력', '+70 ATK +2/레벨 (최대 +130, 궁극)', '무기'),
    'ch_atk_pct': ('칩 공격력 배율', '칩 공격력 300% (궁극)', '갑옷'),
    'ch_crit': ('치명타 확률', '+7% (궁극)', '모두 6부위'),
    'ch_crit_dmg': ('치명타 피해', '+70% (궁극)', '코어 · 부츠'),
    'ch_crit_hp': ('치명 때 최대 체력 피해', '8% (치피 4배 상한, 궁극)', '코어 · 부츠'),
    'ch_early': ('초반 2분 피해', '+84% (궁극)', '방패 · 투구 · 갑옷'),
    'ch_per_turret': ('배치 포탑 수 비례 피해', '포탑당 +18% (궁극, 4기 = +72%)', '투구'),
    'ch_phys': ('물리 피해', '+21% (궁극)', '갑옷 · 무기 · 부츠'),
    'ch_bolt': ('전기 피해', '+20%+ (전설)', '미확인'),
    'ch_cd': ('포탑 쿨다운 감소', '3% (낮은 등급 예시)', '부츠 · 방패 등'),
    'ch_hp70': ('체력 70% 이상 적 피해', '수치 미기재', '미확인'),
    'ch_elite': ('보스 · 엘리트 피해', '수치 미기재', '미확인'),
    'ch_debuff': ('디버프 대상 피해', '수치 미기재', '미확인'),
    'ch_near': ('적 근접도 비례 피해', '수치 미기재', '미확인'),
    'ch_heal_elite': ('엘리트 · 보스 처치 회복', '일정 %', '미확인'),
    'ch_heal_break': ('레벨업마다 회복', '일정 %', '미확인'),
    'ch_immune': ('초기 피해 면역', '수치 미기재 (해외 가이드)', '미확인'),
    'tc_guardian_dmg': ('수호자 피해', '+35% (궁극, 6부위 +210%)', '모두 6부위'),
    'tc_guardian_sp': ('수호자 탄환 관통', '관통 +1 · 피해 +20% (궁극)', '방패'),
    'tc_rail_dmg': ('레일건 피해', '+30%+ (전설)', '미확인'),
    'tc_drone_dmg': ('교란형 드론 피해', '+40%+ (전설)', '미확인'),
    'tc_tesla_sp': ('테슬라 폭발 범위', '+40% (전설)', '미확인'),
    'tc_laser_sp': ('레이저 디버프 시간', '+0.5초 (전설)', '미확인'),
}

# ---------- 재산정안 ----------
# id → dict(max=새 Max, parts=새 부위, stat=새 Stat, why=이유) — 없는 키는 그대로
PROP = {
    'ch_atk': dict(stat='atk_all', max=7, desc='공격력 +{0}%',
                   why='기지 공격력 % 라서 30일 차엔 전체 공격력의 23% 에만 걸려 1개 +1.6% 뿐. 원작처럼 "모두 6부위에 겹치는 기본 공격 회로"가 제 몫을 하게 전체 공격력 % 로 (전설 +5%)'),
    'ch_atk_w': dict(stat='atk_all', max=14, desc='공격력 +{0}%',
                     why='무기 전용이라 일반 공격의 2배 (원작 무기 레벨 비례 공격력 자리) — 전설 +10%'),
    'ch_atk_pct': dict(max=28,
                       why='장비 공격력(30일 차 전체의 77%)을 통째로 키워 전설 1개가 피해 +55% — 다른 공격 회로의 14배. 원작 갑옷 300% 처럼 "우주복 대표 회로"로 남기되 일반 회로 약 3개 몫으로 (전설 +20% = 피해 약 +15%)'),
    'ch_crit_hp': dict(parts='boots,core',
                       why='원작과 같이 코어 · 부츠만. 보스에겐 상한(피해 x4)에 바로 걸려 2개째부터는 거의 안 늘어남 → 값은 그대로'),
    'ch_hp70': dict(max=42, why='조건이 넓은데(적 절반 가까이) 전설 +50% → 기대 +9%, 일반 회로의 2배 → 전설 +30%'),
    'ch_elite': dict(max=84, why='전설 +100% 로 기대 +14% — 가장 센 공격 회로. 벽(보스)을 이 회로 하나로 넘게 됨 → 전설 +60% (그래도 보스엔 일반 회로의 약 1.7배)'),
    'ch_near': dict(max=70, why='조건이 좁아(20%) 기대 +2.4% → 전설 +50%'),
    'ch_per_turret': dict(max=8.4, why='원작 투구 대표 회로(포탑당 +18%, 4기 +72%)인데 우리는 터렛당 +3.2% → 기대 +5% 남짓. 헬멧 대표 회로로 전설 터렛당 +6% (4기 +24%)'),
    'ch_per_card': dict(max=1.4, why='평균 10장 기준 기대 +2.8% → 전설 카드당 +1%'),
    'ch_extra': dict(max=7, why='전설 +4.3% → +5% (상한 Extra_Shot_Max 50% 그대로)'),
    'tc_*_dmg': dict(max=70, why='터렛 하나에만 걸려 전설 +30% = 기대 +2.4% (모든 피해 회로보다 약함). 보고서 전설 값(레일건 +30%+ · 드론 +40%+)에 맞춰 전설 +50%, 6부위 다 끼우면 그 터렛 +300% (원작 수호자 +210% 과 비슷한 "주력 터렛 몰빵")'),
    'ch_hp': dict(stat='hp_all', max=7, desc='기지 체력 +{0}%',
                  why='기지 체력 % 라서 30일 차엔 전체 체력의 31% 에만 걸려 +3% → 공격과 같이 전체 체력 % (전설 +5%)'),
    'ch_shield': dict(max=21, why='전설 1개가 시작 보호막 20% (체력 +20% 와 같음) — 방어 회로의 4배 → 전설 15% (대표 회로 3배)'),
    'ch_immune': dict(max=4.2, parts='suit,shield',
                      why='모든 부위에 끼울 수 있어 6부위면 처음 30번(보스 한 방 포함) 피해 없음 → 우주복 · 방패만 · 전설 3번'),
    'ch_heal_break': dict(max=8.4, why='돌파 3번이면 전설 1개 = 25% 회복 → 전설 6% (18%)'),
    'ch_dmg': dict(max=17.5, why='모든 피해 + 인데 카드 피해 브래킷(+150%)에 묽어져 전설 +10% = 기대 +4% → 기준(+5%)에 맞춰 전설 +12.5%'),
    'ch_refresh': dict(max=2.8, why='전설 4번(무료 0 + 광고 2 보다 많음) → 전설 2번'),
}

RULES = [
    ('r-one', '같은 회로는 한 부위에 1개만 (최대 6겹)', True,
     '지금은 같은 회로를 36칸에 다 끼울 수 있음 (예: "보스 사냥" 전설 18개 = 보스 피해 +1,800%). 보고서: 원작은 '
     '"서로 다른 부위에 끼운 같은 계열 칩이 합산" — 부위 안에서는 6칸이 모두 다른 옵션 (수호자 극대화 세팅도 부위마다 6종). '
     '이 규칙이 있어야 회로 값을 원작 수준으로 둘 수 있음.',
     '코드 1곳 (Gear.CanPut: 같은 부위에 같은 id 가 있으면 못 끼움 · 바꿔 끼우기는 됨) + 세이브에 이미 겹쳐 끼운 것은 불러올 때 두 번째부터 빼서 가방으로'),
    ('r-all', '공격 · 체력 회로를 "기지 값 %" → "전체 값 %" 로', True,
     '기지 공격력 · 체력은 30일 차에 전체의 23% · 31% 뿐이라 같은 % 라도 거의 안 오름 (7일 차 45% → 후반 26%로 계속 줄어듦). '
     '원작 기본 공격 칩(+70 ATK)은 전체 공격력에 그대로 더해짐.',
     '코드 몇 줄 (Loadout 에 atk_all · hp_all 키: AtkOf · HpOf 끝에 곱함) — 장비 공격력 % (atk_pct) 는 그대로 둠'),
    ('r-value', '회로 1개 가치 기준 = 30일 차 전설 1개가 피해(또는 체력) +5% 안팎', True,
     '5% 는 "회로를 고르지 않고 무작위로 끼울 때 회로 1개 평균 가치"가 지금과 같게 되는 값 (= 막 맞춘 30일 진행을 흔들지 않음). '
     '조건 회로는 조건 안에서 크게(원작처럼), 기대값은 4~9%. 부위 대표 회로(우주복 장비 공격력 · 헬멧 포대 · 코어/부츠 처형)는 '
     '일반 회로 2~3개 몫(+10~15%) — 보고서의 부위별 고유 칩 구조.',
     '표 값만 (Chip.xlsx Max · Parts · Stat)'),
    ('r-curve', '등급 곡선: 지금 그대로 (1~5 등급 = Max x 등급/7)', False,
     '보고서: 원작은 높은 등급에서 "수치 폭증". 하지만 지금은 전설(5)이 최고라 곡선을 바꾸면 1~4 등급만 약해져 '
     '7일 · 14일 진행이 느려짐. 신화 · 궁극(6~7)을 여는 업데이트 때 장비 배율 모양(전설 x1.41 · x1.96)으로 바꾸는 걸 추천.',
     '지금은 안 바꿈 — 6~7 등급을 열 때 ChipRow.Val 을 Gear_Grade Mul 비율로'),
]

NEW = [   # 보고서에서 가져올 새 회로 (코드 필요)
    ('nc-crit10', '대박 치명', '무기', '{0}% 확률로 치명 피해 10배', '3% (원작 궁극)', 1.4,
     lambda st, v: v / 100 * (10 - (1 + st['crit'] * (st['cm'] - 1))) / (1 + st['crit'] * (st['cm'] - 1)) * 100,
     '원작 무기 고유 칩(궁극 3%). 원작 값 그대로면 전설 2.1% = 피해 +16% 로 기준의 3배가 넘음 → Max 1.4 (전설 1%, 무기 대표 회로 수준). 다단 히트 터렛(벌집 · 불바퀴)이 이득'),
    ('nc-hithp', '체력 비례 타격', '방패', '맞힐 때 적 최대 체력 {0}% 피해 더 (원래 피해의 15% 까지)', '4% (원작 궁극, 원래 피해 x2 까지)', 2,
     lambda st, v: (SH['elite'] * 0.15 + (1 - SH['elite']) * min(0.15, v / 100 / 0.15)) * 100,
     '원작 방패 고유 칩. 원작대로 상한 x2 면 보스전 피해 +100% (기대 +40% 넘음) → 상한을 원래 피해의 15% 로 · Max 2. 일반 적은 한 방이 체력 15% 쯤이라 가정'),
    ('nc-charge', '충전', '코어', '적을 잡을 때마다 대장 카피 충전 +{0}', '+20 포인트 (원작 궁극)', 20, None,
     '원작 코어 고유 칩. 대장 카피 돌파 B(충전 사격 · Charge_Need 130) 를 고른 판에서만 의미 — 처치 6~7번이면 충전 1번'),
    ('nc-bullet', '카피 탄환', '헬멧', '대장 카피 총알 +1 (피해 그대로)', '탄환 +1 · 피해 +30% (원작 궁극)', 1, None,
     '원작 헬멧 고유 칩. 카드 "총알 +1"(-15% 페널티)을 페널티 없이 — 대장 카피 피해 거의 2배라 전설(5)부터만 나오게'),
    ('nc-debuffdur', '상태이상 연장', '모두', '상태이상 지속 시간 +{0}%', '+20% (원작 서사)', 28, None,
     '보고서의 디버프 지속 +20%(서사). 우리 "약점 공략"(상태이상 적 피해 +) 과 짝'),
]

# ---------- 계산 ----------
def expand(r):
    """표 줄 → (id, 이름, scope, turret, stat, max, parts, weight, desc)"""
    return dict(id=r['Id'], name=r['Name'], scope=r['Scope'], turret=r['Turret'], stat=r['Stat'],
                max=float(r['Max']), parts=r['Parts'], weight=int(r['Weight'] or 0), desc=r['Desc'])


def proposed(c):
    p = PROP.get(c['id']) or (PROP['tc_*_dmg'] if c['scope'] == 'turret' and c['stat'] == 'dmg' else None)
    n = dict(c)
    if p:
        for k in ('max', 'parts', 'stat', 'desc'):
            if k in p:
                n[k] = p[k]
    return n, (p or {}).get('why', '')


def fmt(v, nd=1):
    if v is None:
        return '-'
    if abs(v - round(v)) < 1e-9:
        return f'{int(round(v)):,}'
    return f'{v:,.{nd}f}'


def parts_ko(s):
    return ' · '.join(PART_SHORT.get(x, x) for x in s.split(','))


chips = [expand(r) for r in CHIPS]
open_turrets = {t['Id'] for t in rows('Turret') if str(t.get('Enabled', '1')).strip() not in ('0', '')} | {'guardian'}
table = []
for c in chips:
    if c['scope'] == 'turret' and c['turret'] not in open_turrets:
        continue
    n, why = proposed(c)
    v0, v1 = chip_val(c['max'], TOP), chip_val(n['max'], TOP)
    k0, e0 = value(c['stat'], v0, S30, c['scope'], c['turret'])
    k1, e1 = value(n['stat'], v1, S30, n['scope'], n['turret'])
    table.append(dict(c=c, n=n, why=why, v0=v0, v1=v1, kind=k1, e0=e0, e1=e1))

# 무작위로 끼울 때 (30일 측정처럼 고르지 않고) 회로 1개 평균 가치 — 무게(Weight)로 평균, 공격 · 방어 따로
def avg(kind, key):
    w = s = 0
    for t in table:
        if t['kind'] != kind or t[key] is None:
            continue
        w += t['c']['weight']; s += t['c']['weight'] * t[key]
    return s / w if w else 0


AVG = {k: (avg(k, 'e0'), avg(k, 'e1')) for k in ('공격', '방어')}

# 겹치기 최대 (30일 · 전설): 지금 = 끼울 수 있는 칸 전부 · 재산정 = 부위마다 1개
def stack_max(c, rule_one):
    parts = [p['Part'] for p in PARTS] if c['parts'] == 'all' else c['parts'].split(',')
    return len(parts) * (1 if rule_one else 6)


STACK_IDS = ['ch_elite', 'ch_hp70', 'ch_early', 'ch_crit', 'ch_crit_dmg', 'ch_fire', 'ch_atk_pct', 'tc_guardian_dmg', 'ch_immune', 'ch_refresh']
stack_rows = []
for t in table:
    if t['c']['id'] in STACK_IDS:
        n0, n1 = stack_max(t['c'], False), stack_max(t['n'], True)
        stack_rows.append((t, n0, n1, t['v0'] * n0, t['v1'] * n1))
stack_rows.sort(key=lambda x: STACK_IDS.index(x[0]['c']['id']))

# 상태별 (7일 · 30일 · 후반) 대표 회로 가치
STATE_IDS = ['ch_atk', 'ch_atk_w', 'ch_atk_pct', 'ch_hp', 'ch_crit', 'ch_crit_dmg', 'ch_dmg']

# ---------- HTML ----------
CSS = open(os.path.join(ROOT, '완료 사항 모음_HTML', '요청사항_14_결과.html'), encoding='utf-8').read().split('<style>')[1].split('</style>')[0]
CSS += """
  .k{font-size:12px;border-radius:5px;padding:0 5px;font-weight:bold}
  .k.a{background:#fbe6e0;color:#a33b2a}.k.d{background:#e4eef8;color:#2f5f8a}.k.u{background:#efeae2;color:#7a6a5c}
  td.num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
  td.up{color:#3f7a3a;font-weight:bold} td.dn{color:#a33b2a;font-weight:bold}
  .barw{display:inline-block;height:10px;border-radius:3px;vertical-align:middle;margin-right:6px}
  .kpis{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}
  .kpi{background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 14px;min-width:180px;flex:1}
  .kpi b{display:block;font-size:22px} .kpi span{color:var(--soft);font-size:13px}
  tr.same td{color:#9a8c7e}
  details summary{cursor:pointer;font-weight:bold;margin:10px 0}
"""


def bar(v, mx, color):
    if v is None:
        return ''
    w = max(2, min(160, v / mx * 160)) if mx else 2
    return f'<span class="barw" style="width:{w:.0f}px;background:{color}"></span>'


def kind_tag(k):
    return {'공격': '<span class="k a">공격</span>', '방어': '<span class="k d">방어</span>'}.get(k, '<span class="k u">유틸</span>')


H = []
w = H.append
w('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">')
w('<title>회로 옵션 재산정 (갤럭시 디펜스 칩 분석 기준)</title><style>' + CSS + '</style></head><body><main>')
w('<h1>회로 옵션 재산정안</h1>')
w('<p class="note">근거 = Gemini 딥리서치 보고서 「갤럭시 디펜스 장비 · 칩 시스템 분석」(12-04 21:40) · 지금 표 = <code>Chip.csv</code> · '
  '상태 = 12차 9차 무과금 30일 측정 (<code>Logs/Bal/bal_rev12ip_1000.json</code>) · 도구 <code>tools/chip_rework_doc.py</code> (표가 바뀌면 다시 돌림). '
  '<b>제안서입니다 — 표는 아직 안 바꿨습니다.</b></p>')

# 한눈에
up = [t for t in table if t['e0'] is not None and t['e1'] is not None and t['e1'] > t['e0'] * 1.05]
dn = [t for t in table if t['e0'] is not None and t['e1'] is not None and t['e1'] < t['e0'] * 0.95]
w('<div class="tip green"><b>한눈에</b><ul>')
w('<li><b>우리 회로 값은 이미 원작 궁극 값과 거의 같습니다</b> (치명 7 · 치명 피해 70 · 처형 8 · 기선 84 · 물리 21). 문제는 값이 아니라 <b>겹치는 규칙과 기준</b>입니다.</li>')
w('<li><b>가장 큰 문제 ① 겹치기 제한이 없음</b> — 같은 회로를 36칸에 다 끼울 수 있어 "보스 사냥" 전설 18개면 보스 피해 +1,800%. 원작은 부위마다 다른 옵션 6개 → <b>같은 회로는 부위당 1개(최대 6겹)</b> 를 추천.</li>')
t_pct = next(t for t in table if t['c']['id'] == 'ch_atk_pct'); t_atk = next(t for t in table if t['c']['id'] == 'ch_atk')
w(f'<li><b>② 공격 회로끼리 가치 차이가 너무 큼</b> — 30일 차 전설 1개 기준 "공격 증폭"(장비 공격력 %) 피해 +{t_pct["e0"]:.0f}% ↔ "공격"(기지 공격력 %) +{t_atk["e0"]:.1f}% (약 {t_pct["e0"]/t_atk["e0"]:.0f}배). '
  '기지 값 % 회로는 기지 몫이 줄수록 쓸모가 없어짐 → <b>전체 공격력 · 체력 %</b> 로.</li>')
w(f'<li><b>③ 재산정 기준</b> — 30일 차 전설 1개 = 피해(체력) <b>+5% 안팎</b>, 부위 대표 회로는 2~3배 (5% = 무작위로 끼울 때 평균이 지금과 같아지는 값). 이 기준으로 {len(PROP) + 0}개 항목(터렛 전용 피해 12종은 한 줄)을 고침 · 오름 {len(up)} · 내림 {len(dn)}.</li>')
w(f'<li><b>밸런스 영향(추정)</b> — 무작위로 끼울 때 회로 1개 평균: 공격 {AVG["공격"][0]:.1f}% → {AVG["공격"][1]:.1f}% · 방어 {AVG["방어"][0]:.1f}% → {AVG["방어"][1]:.1f}%. '
  f'(공격 {(AVG["공격"][1]/AVG["공격"][0]-1)*100:+.0f}% · 방어 {(AVG["방어"][1]/AVG["방어"][0]-1)*100:+.0f}% — 줄어든 몫은 대부분 "공격 증폭" · "보스 사냥" · 보호막 · 돌파 회복을 내린 것). '
  '30일 진행이 조금 느려질 수 있어 <b>적용하면 30일 측정을 다시 돌려 확인</b>합니다 (회로를 고르지 않고 등급 순으로 끼우는 측정).</li>')
w('<li><b>새 회로 5종 (2단계, 코드 필요)</b> — 원작 부위 고유 칩(무기 대박 치명 · 방패 체력 비례 타격 · 코어 충전 · 헬멧 카피 탄환 · 상태이상 연장). 결정 칸에서 고르면 넣음.</li>')
w('</ul></div>')

# 1. 보고서 요약
w('<h2>1. 보고서에서 가져온 기준 (원작 갤럭시 디펜스)</h2>')
w('<table><tr><th>항목</th><th>원작</th><th>우리 게임 지금</th></tr>')
for a, b, c in [
    ('부위 · 칸', '6부위 x 6칸 = 36칸', f'6부위 x 6칸 = 36칸 (칸은 최고 스테이지로 열림: {", ".join(CFG.get(f"Chip_Slot_{i}", "?") for i in range(1, 7))})'),
    ('같은 옵션 겹치기', '서로 다른 부위의 같은 계열 칩이 합산 (부위 안은 서로 다른 옵션 — 극대화 세팅도 부위마다 6종)', '<b>제한 없음</b> — 같은 회로를 끼울 수 있는 칸 전부에'),
    ('등급', '7단계 (일반 · 초록 · 희귀 · 서사 · 전설 · 최상급 · 궁극), 높은 등급에서 수치 폭증', f'7단계, 값 = Max x 등급/7 (직선) · 지금 최고 {GRADE[TOP]["Name"]}({TOP}) = 궁극의 {TOP}/7'),
    ('합성', '같은 부위 · 같은 등급 5개 → 무작위 상위 칩 1개 (함정)', f'같은 회로 · 같은 등급 {CFG.get("Merge_N")}개 → 그 회로 한 등급 위 (확정)'),
    ('옵션 바꾸기', '전설부터 에칭 용액으로 리롤', '없음'),
    ('부위 고유 칩', '갑옷 = 칩 공격력 300% · 무기 = 3% 확률 치피 10배 · 레벨 비례 공격 · 투구 = 포탑당 +18% · 탄환 +1 · 방패 = 체력 4% 타격 · 관통 · 코어/부츠 = 치피 +70% · 치명 때 체력 8%',
     '우주복 = 장비 공격력 % · 무기 = 무기 공격 · 헬멧 = 포대 · 방패 = 회복 · 새로고침 · 코어 = 돌파 확률 · 코어/부츠 = 치명 피해 · 처형'),
    ('궁극 36칸 극대화 (보고서 수치)', '공격 +550 → x3 = +1,650 · 초반 2분 +252% · 수호자 +210% · 치명 42% · 치피 +140% · 처형 16%(상한 4배)', '아래 3절 표'),
]:
    w(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>')
w('</table>')
w('<div class="tip gray">보고서 스스로 밝힌 한계: 모든 칩의 등급별 수치표 · 장비 레벨당 상승량은 공개 자료에 없음 → 등급별 값은 궁극 실측 몇 개 + 전설 사례(전기 +20%+ · 레일건 +30%+ · 드론 +40%+ · 테슬라 범위 +40%)만 근거로 씀.</div>')

# 2. 상태 · 가정
w('<h2>2. 계산에 쓴 상태 · 가정</h2>')
w('<table><tr><th>상태</th><th>기지 Lv</th><th>기지 공격력</th><th>장비 공격력</th><th>기지 몫</th><th>기지 체력</th><th>장비 체력</th><th>치명 확률 · 배율</th><th>장비 (등급/Lv)</th></tr>')
for st in STATES:
    gs = ' '.join(f'{g}/{l}' if g else '-' for g, l in st['gear'])
    w(f'<tr><td>{st["name"]}</td><td class="num">{st["base_lv"]}</td><td class="num">{st["atk_b"]:,.0f}</td><td class="num">{st["atk_g"]:,.0f}</td>'
      f'<td class="num">{st["atk_b"]/(st["atk_b"]+st["atk_g"])*100:.0f}%</td><td class="num">{st["hp_b"]:,.0f}</td><td class="num">{st["hp_g"]:,.0f}</td>'
      f'<td class="num">{st["crit"]*100:.0f}% · x{st["cm"]:.2f}</td><td>{gs}</td></tr>')
w('</table><p class="note">후반 = 기지 Lv 109 · 신화 Lv 60 장비 6개. 장비 순서 = 무기 · 헬멧 · 우주복 · 방패 · 코어 · 부츠. 아래 "가치"는 <b>30일</b> 상태에서 전설 회로 1개를 더 끼웠을 때 늘어나는 피해(공격) · 버티는 양(방어) %.</p>')
w('<details><summary>가정 (보스 몫 · 조건 몫 등)</summary><table><tr><th>가정</th><th>값</th><th>설명</th></tr>')
for a, b, c in ASSUME:
    w(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>')
w('</table></details>')

w('<h3>상태가 바뀌면 — 기지 값 % 회로가 점점 약해짐</h3><table><tr><th>회로</th>')
for st in STATES:
    w(f'<th>{st["name"]} 지금</th><th>재산정</th>')
w('</tr>')
for cid in STATE_IDS:
    t = next(x for x in table if x['c']['id'] == cid)
    w(f'<tr><td>{E(t["c"]["name"])} <span class="note">({parts_ko(t["c"]["parts"])})</span></td>')
    for st in STATES:
        e0 = value(t['c']['stat'], t['v0'], st, t['c']['scope'])[1]
        e1 = value(t['n']['stat'], t['v1'], st, t['n']['scope'])[1]
        w(f'<td class="num">+{e0:.1f}%</td><td class="num">+{e1:.1f}%</td>')
    w('</tr>')
w('</table>')

# 3. 겹치기
w('<h2>3. 겹치기 — 지금 최대 vs 재산정 최대 (전설)</h2>')
w('<table><tr><th>회로</th><th>끼울 수 있는 부위</th><th class="num">지금 칸 수</th><th class="num">지금 최대</th><th class="num">재산정 칸 수</th><th class="num">재산정 최대</th><th>원작 궁극 극대화</th></tr>')
for t, n0, n1, m0, m1 in stack_rows:
    unit = '번' if t['c']['stat'] == 'immune' or t['c']['stat'] == 'refresh' else ('%p' if t['c']['stat'] == 'crit' else '%')
    rep = REPORT.get(t['c']['id'], ('', '', ''))
    w(f'<tr><td>{E(t["c"]["name"])}</td><td>{parts_ko(t["c"]["parts"]) if t["c"]["parts"] == t["n"]["parts"] else parts_ko(t["c"]["parts"]) + " → <b>" + parts_ko(t["n"]["parts"]) + "</b>"}</td>'
      f'<td class="num">{n0}</td><td class="num dn">{fmt(m0)}{unit}</td><td class="num">{n1}</td><td class="num">{fmt(m1)}{unit}</td><td>{E(rep[1])}</td></tr>')
w('</table><p class="note">"치명" 은 100% 가 넘으면 의미 없음. 지금 규칙이면 공략은 "제일 센 회로 하나로 36칸 채우기"가 되어 다른 회로를 고를 이유가 없어짐.</p>')

# 4. 재산정 표
w('<h2>4. 회로별 재산정 (전설 = 지금 최고 등급 기준)</h2>')
w('<p class="note">값은 전설(5등급). Max 는 표 칸(7등급 값) — 회로 값 = Max x 등급/7 그대로. 가치 막대 = 30일 차 전설 1개. '
  '<span class="k a">공격</span> 피해 % · <span class="k d">방어</span> 버티는 양 % · <span class="k u">유틸</span> 값 비교 밖(그대로).</p>')
mxv = max([t['e0'] or 0 for t in table] + [t['e1'] or 0 for t in table if t['c']['id'] != 'ch_atk_pct'])
w('<table><tr><th>회로</th><th>부위</th><th>효과 (전설)</th><th class="num">Max</th><th>30일 가치 지금 → 재산정</th><th>원작 (보고서)</th><th>이유</th></tr>')
groups = [('공격 · 기본', lambda t: t['c']['scope'] == 'board' and t['kind'] == '공격'),
          ('공격 · 조건 / 속성', lambda t: t['c']['scope'] in ('cond', 'all')),
          ('터렛 전용', lambda t: t['c']['scope'] == 'turret'),
          ('방어', lambda t: t['kind'] == '방어'),
          ('카드 (유틸)', lambda t: t['c']['scope'] == 'card')]
shown = set()
for gname, f in groups:
    rows_g = [t for t in table if f(t) and t['c']['id'] not in shown]
    if not rows_g:
        continue
    w(f'<tr><th colspan="7" style="background:#efe4cf">{gname}</th></tr>')
    tc_done = False
    for t in rows_g:
        shown.add(t['c']['id'])
        c, n = t['c'], t['n']
        is_tc = c['scope'] == 'turret'
        if is_tc and c['stat'] == 'dmg':
            if tc_done:
                continue
            tc_done = True
            nm = '터렛 피해 (12종 공통 tc_*_dmg)'
        else:
            nm = c['name']
        changed = (c['max'] != n['max'] or c['parts'] != n['parts'] or c['stat'] != n['stat'])
        if is_tc and not changed:
            continue
        d0 = c['desc'].replace('{0}', fmt(t['v0'])); d1 = n['desc'].replace('{0}', fmt(t['v1']))
        eff = E(d0) if not changed or d0 == d1 else f'{E(d0)}<br>→ <b>{E(d1)}</b>'
        mx = fmt(c['max'], 2) if c['max'] == n['max'] else f'{fmt(c["max"], 2)} → <b>{fmt(n["max"], 2)}</b>'
        pt = parts_ko(c['parts']) if c['parts'] == n['parts'] else f'{parts_ko(c["parts"])} → <b>{parts_ko(n["parts"])}</b>'
        if t['e0'] is None:
            val = kind_tag(t['kind'])
        else:
            col0, col1 = '#d9c9b2', ('#3f7a3a' if t['e1'] >= t['e0'] else '#c0563f')
            val = (f'{kind_tag(t["kind"])} {bar(t["e0"], mxv, col0)}+{t["e0"]:.1f}%<br>'
                   f'<span style="margin-left:42px"></span>{bar(t["e1"], mxv, col1)}<b>+{t["e1"]:.1f}%</b>' if changed else
                   f'{kind_tag(t["kind"])} {bar(t["e0"], mxv, col0)}+{t["e0"]:.1f}%')
        rep = REPORT.get(c['id']) or (REPORT.get('tc_guardian_dmg') if is_tc and c['stat'] == 'dmg' else None)
        rp = f'{E(rep[0])}<br><span class="note">{E(rep[1])} · {E(rep[2])}</span>' if rep else '<span class="note">해당 없음</span>'
        w(f'<tr class="{"" if changed else "same"}"><td>{E(nm)}<br><code>{E(c["id"])}</code></td><td>{pt}</td><td>{eff}</td><td class="num">{mx}</td>'
          f'<td style="white-space:nowrap">{val}</td><td>{rp}</td><td>{E(t["why"]) if changed else "그대로"}</td></tr>')
w('</table>')
w('<p class="note">터렛 별(시작 별 +) · 특수(관통 · 틱 · 범위 등) 회로 24종은 그대로 둠 — 피해 % 로 비교할 수 없고, 보고서도 전설 사례만 있음 (테슬라 범위 +40% · 레이저 디버프 +0.5초). 전체 값은 <code>장비_회로_옵션_정리.html</code>.</p>')

# 5. 규칙
w('<h2>5. 바꿀 규칙</h2><table><tr><th>규칙</th><th>까닭 (보고서 · 계산)</th><th>바꿀 것</th></tr>')
for rid, title, rec, why, how in RULES:
    w(f'<tr><td><b>{E(title)}</b>{"" if rec else " <span class=\"chg\">지금은 안 함</span>"}</td><td>{E(why)}</td><td>{E(how)}</td></tr>')
w('</table>')

# 6. 새 회로
w('<h2>6. 새 회로 후보 (보고서의 부위 고유 칩 · 코드 필요)</h2>')
w('<table><tr><th>이름</th><th>부위</th><th>효과</th><th>원작 값</th><th>제안 Max</th><th>30일 가치 (추정)</th><th>메모</th></tr>')
for nid, name, part, desc, rep, mx, fv, memo in NEW:
    ev = fv(S30, chip_val(mx, TOP)) if fv else None
    w(f'<tr><td>{E(name)}</td><td>{part}</td><td>{E(desc.replace("{0}", fmt(chip_val(mx, TOP))))} <span class="note">(전설)</span></td><td>{E(rep)}</td>'
      f'<td class="num">{fmt(mx)}</td><td class="num">{"+%.1f%%" % ev if ev is not None else "유틸"}</td><td>{E(memo)}</td></tr>')
w('</table>')

# 7. 바꿀 표 칸
w('<h2>7. 적용하면 바뀌는 표 칸 (Chip.xlsx)</h2><p class="note">결정 칸에서 "재산정 적용"을 고르면 이 값 그대로 넣고, 자동 시험 + 30일 진행 측정을 다시 돌려 결과를 드립니다.</p>')
w('<table><tr><th>Id</th><th>칸</th><th>지금</th><th>바꿀 값</th></tr>')
for t in table:
    c, n = t['c'], t['n']
    for k, col in (('stat', 'Stat'), ('max', 'Max'), ('parts', 'Parts'), ('desc', 'Desc')):
        if c[k] != n[k]:
            w(f'<tr><td><code>{c["id"]}</code></td><td>{col}</td><td>{E(str(fmt(c[k], 2) if k == "max" else c[k]))}</td><td><b>{E(str(fmt(n[k], 2) if k == "max" else n[k]))}</b></td></tr>')
w('</table>')

# 결정
w('<h2>8. 결정 · 확인</h2><div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div><ul class="todo">')
DEC = [
    ('cr-apply', '결정', '재산정 적용 — 1~4절 값 · 규칙 그대로 표에 넣고 시험 · 30일 측정 (추천)', '고칠 값이 있으면 의견에 "회로 이름 → 값"'),
    ('cr-one', '결정', '같은 회로는 한 부위에 1개 (최대 6겹) — 추천', '이미 겹쳐 끼운 세이브는 불러올 때 두 번째부터 가방으로'),
    ('cr-all', '결정', '공격 · 체력 회로를 전체 값 % 로 (ch_atk · ch_atk_w · ch_hp) — 추천', '안 고르면 기지 값 % 그대로 두고 Max 만 올림 (상태마다 가치가 달라짐)'),
    ('cr-pct', '확인', '우주복 "공격 증폭" 전설 71% → 20% (가장 크게 내림)', '원작처럼 압도적인 1개로 남기려면 의견에 값 (예: 30%)'),
    ('cr-curve', '결정', '등급 곡선은 지금 그대로, 신화 · 궁극을 열 때 장비 배율 모양으로 — 추천', ''),
    ('cr-new', '결정', '새 회로 5종 중 넣을 것 (의견에 이름 — 추천: 대박 치명 · 체력 비례 타격 · 카피 탄환)', '6절 표'),
    ('cr-reroll', '결정', '원작의 "옵션 바꾸기(에칭 용액)" 같은 재설정은 안 넣음 — 추천 (우리는 같은 회로 3개 합성이라 원하는 옵션을 키울 수 있음)', ''),
]
for did, tag, txt, why in DEC:
    w(f'<li data-id="{did}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{E(txt)}{f"<span class=\"why\">{E(why)}</span>" if why else ""}</span></label></li>')
w('</ul>')
script = open(os.path.join(ROOT, '완료 사항 모음_HTML', '요청사항_14_결과.html'), encoding='utf-8').read()
script = script[script.rfind('<script>'):script.rfind('</script>') + 9]
script = script.replace("earthdef-req14-1204", "earthdef-chiprw-1204")
w(script)
w('</main></body></html>')
open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(H))
print('->', OUT)
print('평균 가치 (공격 · 방어):', {k: (round(a, 2), round(b, 2)) for k, (a, b) in AVG.items()})
for t in table:
    if t['e0'] is not None:
        print(f"{t['c']['id']:22s} {t['kind']} {t['v0']:>7} -> {t['v1']:>7}  {t['e0']:6.2f} -> {t['e1']:6.2f}")
