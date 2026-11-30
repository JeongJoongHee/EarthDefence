# -*- coding: utf-8 -*-
"""11-30 2차 실측 → Gemini 에게 넘길 3차 보정 요청서 (요청 사항/밸런스_3차_보정_Gemini_요청서.md)
사용: PYTHONUTF8=1 python tools/bal3_handoff.py   (자료 = Earth_Defence/Logs/Bal/rework_v2_* · turret_v2 · feature_v2 · feature_v1ab)"""
import json, csv, collections, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = 'Earth_Defence/Logs/Bal/'
J = lambda n: json.load(open(B + n + '.json', encoding='utf8'))
st = list(csv.DictReader(open('Earth_Defence/Assets/Resources/Tables/Stage.csv', encoding='utf-8-sig')))
raw = J('rework_v2_s1_20') + J('rework_v2_s1_20_b') + J('rework_v2_wb')
F = [2, 4, 5, 9, 10, 14, 20]


def g(d, s, p):
    r = [x for x in d if x['stage'] == s and x['policy'] == p]
    if not r: return None
    n = sum(x['n'] for x in r); w = sum(x['win'] for x in r); dk = collections.Counter()
    for x in r:
        for q in x['deck'].split():
            k, v = q.split(':'); dk[k] += int(v)
    return dict(n=n, w=w, hp=sum(x['hp'] * x['win'] for x in r) / w if w else 0, t=sum(x['time'] * x['n'] for x in r) / n, first=sum(x['first'] * x['n'] for x in r) / n,
                gs=sum(x['gshare'] * x['n'] for x in r) / n, lv=sum(x['lv'] * x['n'] for x in r) / n, reach=sum(x['reach'] for x in r), dk=dk,
                loss=sorted(int(v) for x in r for v in x['loss'].split(',') if v), bl=[x['bossLeft'] for x in r if x['bossLeft']])


def c(m): return '-' if not m else f"{m['w']}/{m['n']}" + (f" (체력 {m['hp']:.0%})" if m['w'] else f" ({m['t']:.0f}초)")


w = lambda m: '-' if not m else f"{m['w']}/{m['n']}"
o = []; P = o.append
P("""# 밸런스 3차 보정 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-11-30 밤 · 2차 명세(`요청 사항/밸런스_2차_보정_적용명세.md`)를 전부 게임에 넣고 다시 잰 결과
- **사람이 보는 보고서**: `밸런스_2차_보정_반영_결과.html` (키 `earthdef-bal2-result-1130`)
- **원자료**: `Earth_Defence/Logs/Bal/rework_v2_*.json` · `turret_v2.json` · `feature_v2.json` · `feature_v1ab.json`
- **요청**: 아래 실측을 보고 **3차 명세**를 써 주세요 → **파일 이름 `요청 사항/밸런스_3차_보정_적용명세.md`**. Claude 가 이 이름을 지켜보다가 들어오면 반영 · 시험 · 재측정합니다. 다 쓴 뒤 **마지막 줄에 `<!-- 작성 완료 -->`** 를 넣어 주세요 (쓰는 도중에 시작하지 않게).
- Claude 는 값을 바꾸지 않았습니다. 스토리 46편은 합격 뒤입니다. 이 상태로 AAB 를 굽지 않습니다.

---

## 1. 2차 명세 기준 판정 (자동 시험 15종 611줄은 오류 0)

| 2차 명세 4절 기준 | 실측 | 판정 |
|---|---|---|""")
s1 = {p: g(J('rework_v2_s1'), 1, p) for p in ('counter', 'random', 'avoid')}
P(f"| St.1 카운터 60~85% · 남은 체력 20~45% | {s1['counter']['w']}/16 · 체력 {s1['counter']['hp']:.0%} | 불합격 (너무 쉬움) |")
P(f"| St.1 아무거나 0~17% | {s1['random']['w']}/16 | 불합격 |")
P(f"| St.2~10 · 14 · 20 카운터 50~100% | 통과 3 · 6 · 7 · 8 / 실패 {' · '.join(map(str, F))} | 불합격 |")
P("| 같은 스테이지 안 고름 0~17% (1 · 6 예외) | 5 만 4/18 (22%) | 불합격 |")
P("| k50 최대/최소 3.0배 이내 | A 줄 5.00배 · B 줄 5.01배 (1차 같은 도구 3.79 · 3.38) | 불합격 (더 벌어짐) |")
P("""
## 2. 스테이지 1~20 (씨앗 3000 · 5000 = 12판, 1~10 · 14 · 20 은 7000 까지 18판)

칸 = 이긴 판/판 수 (이긴 판 남은 체력, 0승이면 평균 끝난 시각). 첫 = 카운터의 첫 레벨업 시각. 1차 = 카운터 6판.

| St | 기믹 | 약점/저항 | 추천 | 1차 | 카운터 | 아무거나 | 안 고름 | 첫(초) |
|---|---|---|---|---|---|---|---|---|""")
old = J('rework_s1_20')
for n in range(1, 21):
    s = st[n - 1]; oc = next(x for x in old if x['stage'] == n and x['policy'] == 'counter'); m = g(raw, n, 'counter')
    P(f"| {n} | {s['Gimmick']} | {s['Weak']}/{s['Resist']} | {s['Counter']} | {oc['win']}/6 ({oc['time']}초) | {c(m)} | {c(g(raw, n, 'random'))} | {c(g(raw, n, 'avoid'))} | {m['first']:.1f} |")
P("""
- 안 골라도 17% 넘게 이기는 곳: 1 · 6 · 11 · 16 (유성 폭격 전부) + 5 · 13 · 17 · 18.
- 6 은 카운터(12/18)가 안 고름(17/18)보다 **못함**. 2 도 카운터(0/18)가 아무거나(6/18)보다 못함.
- 첫 레벨업 8초 초과: 4 · 7 · 8 · 10 · 14 · 17 · 18 · 20 (명세 예상 6~8초).

## 3. 실패한 스테이지 — 어떻게 지는가

놓은 터렛 = 그 터렛이 있던 판 수(합친 판 중). 대장 카피 비중 = 전체 피해 중.

| St | 고르기 | 승 | 보스까지 | 평균 레벨 | 대장 카피 비중 | 놓은 터렛 | 진 시각(초) | 보스 남은 체력 (보스전에서 진 판 평균 · 씨앗마다) |
|---|---|---|---|---|---|---|---|---|""")
for n in F:
    for p in ('counter', 'avoid'):
        m = g(raw, n, p)
        P(f"| {n} | {'카운터' if p == 'counter' else '안 고름'} | {m['w']}/{m['n']} | {m['reach']}/{m['n']} | {m['lv']:.0f} | {m['gs']:.0%} | {' '.join(f'{k} {v}' for k, v in m['dk'].most_common(6) if k != 'guardian')} | {' '.join(map(str, m['loss']))} | {' '.join(f'{b:.0%}' for b in m['bl'])} |")
mx = J('rework_v2_mixed'); D = {k: J('rework_v2_' + k) for k in 'abcd'}
P("""
## 4. 진단 (게임에 안 넣고 측정 때만 바꾼 것 — 씨앗 3000)

- **섞어** = 카운터처럼 고르되 다른 터렛도 3기까지 먼저 놓음 (12판). **카운터** 고르기는 추천 터렛 1기에 카드를 몰아 대장 카피 포함 2~3기로 끝나는 판이 많습니다.
- A = `Mon_HP_Base 43.4 · Elite_HP_Mul 97.14 · Boss_HP_Mul 357.1` (일반 적만 x0.7) · B = `Boss_HP_Mul 175` (보스만 x0.7) · C = `43.4 · 97.14 · 250` (일반 + 보스 x0.7). A~D 는 6판씩.
- D = 불 속성 **폭발**에 휩쓸린 적도 기본 화상 (2 · 9 만)

| St | 2차 카운터 | 2차 섞어 | A 카운터 | A 섞어 | B 카운터 | B 섞어 | C 카운터 | C 섞어 | C 안 고름 | D 카운터/섞어 |
|---|---|---|---|---|---|---|---|---|---|---|""")
for n in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 20]:
    P(f"| {n} | {w(g(raw, n, 'counter'))} | {w(g(mx, n, 'mixed'))} | " + ' | '.join(w(g(D[k], n, p)) for k in 'abc' for p in ('counter', 'mixed')) + f" | {w(g(D['c'], n, 'avoid'))} | {w(g(D['d'], n, 'counter'))} / {w(g(D['d'], n, 'mixed'))} |")
P("""
**확인한 사실**
1. 2 · 4 · 9 는 일반 적 + 보스 체력을 같이 30% 낮춰도(C) 카운터 1/6 · 0/6 · 2/6. 10 · 14 · 20 은 C 에서 2/6 · 4/6 · 3/6.
2. 2 · 9 는 폭발까지 화상을 붙여도(D) 카운터 0/6 · 0/6. 같은 2 에서 터렛을 3기까지 놓으면(섞어) 5/12.
3. 1차 가정 B 때 못 깨던 2 · 4 · 5 · 9 · 10 중 5 만 뚜렷이 나아짐 (0/6 → 8/18).
4. 새 기본 카운터 3종은 단위 시험에서 작동함 (미사일 직격 화상 2.5초 · 벼락탑 1발에 보호막 파괴 + 6초 정지 · 코일 장갑 0.35 → 0.175 4초).
5. 유성 폭격은 대장 카피(물리 = 약점 2.2배)가 늘 있어 안 고름이 이김 (St.1 안 고름에서 대장 카피 피해 비중 81%).

**Claude 추정 (확인 안 함)**
- 2 · 9: 미사일은 3.8초에 1마리만 직격해 기본 화상이 무리에 거의 안 퍼지고, 그보다 미사일 1기 화력이 무리에 모자람.
- 4 · 10: 벼락탑 1기(6.5초 · 세로줄 하나)로 초반 물량이 모자람. 보호막은 보호막 위성(과 그 둘레) · 엘리트 · 보스에만 생겨 초반 패배와는 상관이 작음.

## 5. 터렛 단독 실측

| 터렛 | 하나 %/초 1차→2차 | 허수아비15 1차→2차 | k50 A/B 1차 | k50 A/B 2차 | 돌파 A/B 초당 피해(허수아비15) 2차 | A·B 차이 배수 (허수아비15 / 보스 / 무리) 1차 → 2차 |
|---|---|---|---|---|---|---|""")
t1, t2, f1, f2 = J('turret_after1130'), J('turret_v2'), J('feature_v1ab'), J('feature_v2')
T = lambda d, t, k: next(x for x in d if x['turret'] == t and x['cfg'] == k)
K = lambda d, t, l: next(x['k50'] for x in d if x['turret'] == t and x['line'] == l)
for t in 'guardian rail laser drone hive missile bolt cannon focus vortex wheel tesla'.split():
    x, y = T(t1, t, 'base'), T(t2, t, 'base'); r = []
    for d in (t1, t2):
        a, b = T(d, t, 'A'), T(d, t, 'B'); r.append(' / '.join(f"{max(a[k], b[k]) / min(a[k], b[k]):.1f}" for k in ('dummy', 'boss', 'swarm')))
    a, b = T(t2, t, 'A'), T(t2, t, 'B')
    P(f"| {t} | {x['one']} → {y['one']} | {x['dummy']} → {y['dummy']} | {K(f1, t, 'A'):.2f}/{K(f1, t, 'B'):.2f} | {K(f2, t, 'A'):.2f}/{K(f2, t, 'B'):.2f} | {a['dummy']:,.0f} / {b['dummy']:,.0f} | {r[0]} → {r[1]} |")
P("""
- k50 은 1차 ↔ 2차 **절대값 비교 금지** (적 체력 기준 210 → 62). 같은 차수 안의 터렛 사이 비율만 봐 주세요.
- **2차 명세가 근거로 쓴 관통포 k50 6.58 은 같은 1차 값으로 다시 재니 5.46** 이었습니다 — 한 번 잰 k50 은 이만큼(약 17%) 흔들릴 수 있습니다.
- k50 은 A/B 차이를 못 봅니다 (두 돌파 카드가 같이 나왔을 때 무엇을 먼저 고르느냐만 다름). A/B 는 초당 피해로 판단해 주세요.
- 끈끈이 드론 2차 k50 은 탐색 상한(약 23) 근처라 더 높을 수 있습니다. 소용돌이포 · 불바퀴의 "하나" 장면은 움직이는 물체라 못 잽니다.

## 6. 3차 명세에 꼭 정해 주실 것

1. **카운터 고르기 정의**: 합격 판정을 지금 "카운터"(추천 1기 몰아주기)로 볼지 "섞어"(추천 + 3기까지)로 볼지. 2 의 결과가 크게 달라집니다 (0/18 과 5/12).
2. 2 · 4 · 9 · 10: 체력 말고 무엇으로 풀지 (카운터 터렛 화력 · 추천 터렛 조합 · 적 구성 · 초반 물량 · 추천 2종 보장 등).
3. 1 · 6 · 11 · 16: 대장 카피가 약점 속성이라 안 고름이 이기는 것을 허용할지(명세 예외는 1 · 6 만) 막을지. St.1 은 카운터 남은 체력이 84% 로 목표(20~45%)와 멉니다.
4. 5 · 13 · 17 · 18: 안 골라도 이기는 정도를 허용할지 (13 · 17 · 18 은 2차 기준표 밖).
5. 터렛 k50 격차 기준 3.0배를 유지할지 · 유도 미사일 무리 장면 A/B 6.5배 · 쾅쾅 대포 무리 장면 5.4배.
6. 번개 보호막 파쇄 순서: Claude 는 "먼저 깨고 피해가 그대로 들어감"으로 넣었습니다 (명세에 순서 없음). 다르면 적어 주세요.
7. 합격 판정 판 수: 6판으로는 한두 판에 판정이 뒤집힐 수 있어 씨앗 3개(18판)를 권합니다.

## 7. 쓸 수 있는 손잡이

- Config: `Mon_HP_Base 62` `Run_HP_Ramp 4` `Elite_HP_Mul 68` `Boss_HP_Mul 250` `Ten_Stage_HP_Mul 1.15` `Exp_Base 5` `Exp_Growth` `Spawn_Rate_Start 1.05` `Spawn_Rate_End 3.5` `Weak_Mul 2.2` `Non_Weak_Mul 0.65` `Resist_Mul 0.35` `Guardian_Min_Aff 0.65` `Fire_Base_Burn_Sec 2.5` `Fire_Base_Burn_Rate 12` `Armor_Weaken_Sec 4` `Armor_Weaken_Mul 0.5` `Bolt_Break_Shield 1`(새 스위치) · `Gim_*` 전부
- Stage 표: Enemies · Swarm · Elite · Boss · Weak · Resist · Gimmick · Counter(첫 카드 보장 순서) · Hp_Mul / Turret · Turret_Level · Card · Enemy 표
- 코드가 필요한 규칙은 파일 · 조건 · 숫자(Config 키 이름)까지 적어 주세요. 0 이면 꺼지는 스위치로 넣겠습니다.
- **후보가 여러 개면 "후보 A/B/C: Config 키:값" 으로 적어 주세요.** Config 값은 표를 고치지 않고 먼저 재서(12스테이지 x 6판 약 2분) 비교표를 드릴 수 있습니다.
- 글자: 주아 글꼴에 없는 … · — × → ∞ ◀ ▶ 는 화면 문구에 쓰지 말아 주세요.
""")
t = '\n'.join(o)
f = open('요청 사항/밸런스_3차_보정_Gemini_요청서.md', 'w', encoding='utf-8'); f.write(t); f.close()
print('ok', len(t))
