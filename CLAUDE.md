# 카피바라 지구를 지켜라! (폴더·코드 이름 Earth_Defence)

## ▶ 재개 메모 [Claude] (2026-12-04 저녁 — 사용자 직접 요청 여러 개, 창 끄기 전)
- **자동 시험 · 밸런스 측정은 안 돌림** (사용자 "테스트는 내가 할게"). AAB 굽지 말 것 (마지막 = 4번 1.0.4). push 는 사용자 몫. 하다 만 작업 없음.
- 커밋 (오늘 저녁): 점액 장판 테두리 원 뺌 (c0b8531) · 스테이지 3 점액 피해 = Gim_Hyper_Amp 30 + 피해 숫자 적 · 터렛별 합침 (Num_Merge_By_Turret) + 치트 [스테이지 이동] (Cheat.JumpTo) · Hp_Mul 1~100 계속 오름 (caa3567, rework1130_tables.py smooth_hp_mul) · 적 공격력 Atk_Mul 칸 (86136de, Stage_Atk_Mul_On) · 시험용 4배속 (0bc8f4b, Speed_Test_4x · 치트 빌드만) · 카드 글자 줄이기 (3660df0) · 바닥 지구 단순화 + 기지 0.8배 (923a0ec, Base_Scale · Base_Turret_Scale, 그림 도구 tools/earth_simple_v.py) · 상자 확률 창을 표로 (67e3523) · `장비_회로_옵션_정리.html` (5a2b783, tools/gear_chip_doc.py — 표 바꾸면 다시 돌림) · 회로 1:1 맞춤 (90e3a48) → **사용자 "원복" 으로 되돌림 (ffc6a84)**.
- **커밋 안 한 것**: Config · Card · Enemy · Stage · Turret 의 xlsx/csv — 사용자가 직접 고친 값과 같은 파일이라. 그 안에 제가 넣은 Config 줄 (Gim_Hyper_Amp 30 · Num_Merge_By_Turret 1 · Stage_Atk_Mul_On 1 · Speed_Test_4x 1 · Base_Scale 0.8 · Base_Turret_Scale 0.8) 도 있음 — 도구(rework1130_tables.py REV13_USER_CONFIG)엔 커밋됨. 사용자 `Card - 복사본.xlsx` 도 그대로 (표 변환기가 읽음).
- 확인만 하고 안 고친 것: 별 회로 1등급(+0.3)은 실제 별 0 · 첫 카드 · 새로고침 회로 값이 소수(정수로 쓰는지 안 봄).
- **사용자 답 대기**: 스테이지 10 벽 · Card 복사본 처리 · 사용자가 표에 직접 넣은 값을 도구에 옮길지 · Config 커밋 여부 · 엘리트 체력 · 보스 소환 스위치 · Mon_Atk_Growth 를 체력 성장과 맞출지.
- **재개 첫 순서**: ① `git status -sb` ② 사용자 실플레이 의견 받기 ③ 위 답 대기 항목.

## ▶ 재개 메모 [Claude] (2026-12-04 오후 — 사용자 직접 요청 4가지: 운석 · 공속 · 20레벨 · 2배 어렵게)
- 요청 = "유성 떨어지는 속도 0.5배 // 타워 모든 공속 0.5배 // 20렙 3분 40초 // 밸런스 지금보다 2배 어렵게 // 테스트는 내가 할 테니 안 돌려도 돼" (창이 꺼져 새 세션에서 이어서 끝냄). **자동 시험은 안 돌림** (옛 시험 줄 중 경험치 · 적 체력 · 쿨다운 값을 보는 줄은 실패할 수 있음).
- 값 = `tools/rework1130_tables.py` REV13_USER_CONFIG: Meteor_Speed_Mul 0.5 → 0.25 · 새 Turret_Cd_Mul 2 (Run.Cooldown 끝에 곱함, 대장 카피 포함, 1 = 예전) · Mon_HP_Base 80 → 160 (해석: "2배 어렵게" = 적 체력 2배 — 공속 0.5배와 겹쳐 처치 시간은 4배) · Exp_Base 16 → 10.
- 20레벨 측정 (기지 안 죽음 · 스테이지 1~20 · 6판 · 섞어, Logs/Bal/rework_rev13u0 · u1 · u_b10 · u_b11): 16 = 평균 5:05 (12/20 곳만) · 8 = 3:04 · **10 = 3:45 (중앙 3:25)** · 11 = 3:59.
- 문제: **스테이지 10 (강철 요새 · 보호막) 은 대장 카피 혼자 480초 동안 한 마리도 못 잡아 레벨 2 도 못 감** (13차 1차 땐 첫 레벨 26초) — 사용자 결정 대기.
- 사용자 파일: `Earth_Defence/Table/Card - 복사본.xlsx` (14:08, 6장 줄임: r_up 관통 1 · h_bB 벌 1 · m_bA 1 · m_cA1 +1 · c_bA 2 · c_cA1 +1) — 표 변환기가 폴더의 xlsx 를 모두 읽어 Card.csv 가 복사본 값이 됨 · 원본 Card.xlsx 는 그대로. 커밋 안 함, 원본에 옮길지 사용자에게 물음.
- AAB 굽지 말 것 (마지막 = 4번 1.0.4). push 는 사용자 몫.

## ▶ 재개 메모 [Claude] (2026-12-04 — 13차 터렛 DPS 개편 1차 반영 · 측정 4/11, 49ebc27)
- 요청 = "밸런스 값 다시 잡아줘 — Gemini 통해서 요청사항 올렸어" = `요청 사항/13차_터렛DPS_개편_적용명세.md` 값 그대로 (rework1130_tables.py TURRET · REV13_CONFIG · STAGE_X 1/2/9 · d_acid 4 · SKIN_ULT 13 = Skin.xlsx Ult_Rate 를 이제 이 도구가 씀) + 시험 3파일 기대값 + 불 속성 기본 화상 시험을 표 값으로.
- 보고 = **`13차_터렛DPS_개편_1차_결과.html`** (키 earthdef-rev13a-r-1204, 결정 r13a-next · 확인 r13a-play) · Gemini 전달 = **`요청 사항/13차_터렛DPS_개편_2차_Gemini_요청서.md`** · 도구 `tools/report_rev13.py <N> "<시험>"` (CHANGES[N] 에 바뀐 값 더할 것, 라벨 rev13a/b…) + 해석 Logs/Bal/rev13a_note.html · 측정 스크래치 run_measure13a.sh (turret · feature · rework 공식 18판 · god · surv · endless · 30일 4씨앗 + 광고).
- 결과 4/11: 합격 = 스테이지 1 섞어 13 · 20레벨 3:03 · 30일 39 · 39 · 시험 21종 851줄 오류 0 · 안드로이드 컴파일. **불합격 = 시작 50초 안 패배 10 → 129판 (4~20 섞어 51 → 21%)** — 터렛 실측 피해가 12차의 0.11(미사일)~0.62(대장 카피)배인데 일반 몬스터 체력은 76 → 80 · 단일 편차 4.03 · 물량 4.78 · k50 A 2.91 (관통포 8.02) · 벼락탑 A/B 2.08 · Lv 2 16.1초 · 1~100 64/69.
- **사용자 지시대로 2차 명세 `요청 사항/13차_터렛DPS_개편_2차_적용명세.md` (마지막 줄 `<!-- 작성 완료 -->`) 가 오면 묻지 말고 반영 → 시험 21종 → 측정 rev13b → report_rev13.py 2.** 12차 마감으로 돌아갈 자리 = e640a5a 표 값. AAB 굽지 말 것 (마지막 = 4번 1.0.4). push 는 사용자 몫.

## ▶ 재개 메모 [Claude] (2026-12-04 — 요청 사항_14 10가지 반영, cb54afc)
- 요청 = "요청 사항 14 부분 확인하고 수정해줘" = `요청 사항/요청 사항_14.pptx` (사용자 4장). 직접 요청이라 UI 모양 · 탈것 숫자도 제가 정한 첫 값 (보고 첫머리). 보고 = **`요청사항_14_결과.html`** (키 earthdef-req14-1204, 캡처 `캡쳐본 모음/요청사항_14/`, 도구 `tools/report_req14.py <전 폴더> "<시험>"`) — 확인 r14-stage · cp · tag · active · hp · result · story / 결정 r14-mount · r14-refresh.
- 넣은 것: 로비 스테이지 칸 452 (◀ 별 ▶ · 보통/엘리트 · StageInfo · StoryReplay, 11차 [접기] 뺌) + `Lobby.ShowStageInfo()` 팝업 (StageInfoBody/Dungeon · EnemyBox — 예전 칸 안 이름 그대로) · `CombatPower.Badge` 심플 (pill_dark · 연한 금색, 토스트는 그대로) · 터렛 탭 전투력 목록 위 · Section 띠 badge · `Looks.ActiveBlock`(코스튬 · 돔 · 미리 보기) · 탈것 12종 shield_pct → crit · reduce → base_atk (rev11_tables.py MOUNT_11 → _swap, 점수 같게 0.5 단위) · BattleUI 기지 체력바(하트 · 색 · 30% 아래 두근) · 결과 창(ResultInfo 3칸 · RewardBox 줄) · Story 글 세로 가운데 · Refresh_Free 0 · Refresh_Ad 2.
- 시험: 새 `PlayTest.RunR14`(Editor/PlayTest14.cs) 20 + 21종 851줄 오류 0 · 안드로이드 컴파일 실제 · 시험 광고 성공. 옛 검사 고침: 기본 시험 새로고침(광고 2) · 리워크/Rev11 로비 칸 검사 → 팝업에서 봄 · R10 탈것 값. 밸런스는 다시 안 잼 (탈것이 방어 → 공격).
- **AAB 굽지 말 것** (마지막 = 4번 1.0.4). push 는 사용자 몫.
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 요청사항_14_결과.html` → 반영 ② `12차_밸런스_9차_결과.html` r12i-next ③ #12 바닥 그림이 오면 넣기.

## ▶ 재개 메모 [Claude] (2026-12-03 밤 — 12차 밸런스 2차 반영 · 7/9, 3차 요청서 · 반복 지시)
- 요청 = "12차 밸런스 2차 적용 명세 확인해줘" = `요청 사항/12차_밸런스_2차_적용명세.md` (Antigravity) 값 그대로: Config 5 (Mon_HP_Base 76 · Run_HP_Ramp 5 · Mon_Atk_Base 48 · Gim_Regen_Burn 35 · Gim_Dodge 0.5 = rework1130_tables.py REV12B_CONFIG) · STAGE_X 6곳 · 카드 글 2 · 시험 3파일 (PlayTestBal 30일 시뮬 엘리트 = `Meta.NextEliteStage`). 커밋 91e6762.
- 보고 = **`12차_밸런스_2차_결과.html`** (키 earthdef-rev12b-r-1203, 결정 r12b-next · 확인 r12b-play) · Gemini 전달 = **`요청 사항/12차_밸런스_3차_Gemini_요청서.md`** (`tools/report_rev12b.py "<시험>"` + Logs/Bal/rev12b_note.html). 측정 = 스크래치 run_measure12b.sh (rework_rev12b* · feature/turret_rev12b · bal_rev12bp_1000/5000 · bal_aff6bp_1000 = 새 시뮬 6차 근사).
- 결과 7/9: 50초 안 패 40 → 11 · 4~20 섞어 51% · 11 = 6 · 18 = 11 · Lv 2 12.4초 · 20레벨 3:21 · 69/69 · k50 1.95/1.83 · A/B 12/12 · 시험 20종 831줄 · 안드로이드 컴파일 성공. **미달 = 스테이지 1 섞어 7/18 그대로** (진 시각이 늦어짐, Run_HP_Ramp 5 가 140초 뒤 체력을 올림) · **30일 진행 7일 47 · 30일 87** (새 시뮬이 엘리트를 하면서 빨라짐 — 목표 75~83 은 옛 시뮬 기준, 새 시뮬 6차 근사 = 54 · 88).
- **사용자 지시 (12-03 밤)**: "끝나면 gemini 에 명세서 보내주고, gemini 가 또 명세를 보내면 또 검토 — 100% 문제가 없을 때까지" → 3차 · 4차 … 명세가 오면 묻지 말고 반영 → 시험 20종 → 측정 → 판정, 불합격이면 다음 차 요청서. 값은 명세대로만 (Claude 는 밸런스 설계 안 함). 명세 감시는 세션이 끝나면 꺼짐 → 재개 때 다시 켜기.
- **3차 (12-03 밤)**: `요청 사항/12차_밸런스_3차_적용명세.md` 그대로 (Chapter_Step_HP 1.09 · Gim_Split_Chance 0.25 · STAGE_X 1 0.80 · 2 1.10 · 12 1.38 · 19 1.16 · 20 0.95, 커밋 a2a6b60) → 7/9: 스테이지 1 섞어 8/18 · 이긴 판 체력 95% · 30일 씨앗 5000 1일 10 (씨앗 1000 = 13 · 38 · 75 목표 안). 보고 `12차_밸런스_3차_결과.html` (키 earthdef-rev12c-r-1203) · 전달 `요청 사항/12차_밸런스_4차_Gemini_요청서.md` · 도구 `tools/report_rev12n.py <N> "<시험>"` (CHANGES[N] 에 바꾼 값 추가) · 측정 스크래치 run_measure12c.sh (라벨 rev12c → 4차 rev12d).
- **4차 (12-03 밤)**: 명세 그대로 (Gim_Rush_Crash 1.25 · Chapter_Step_HP 1.08 · STAGE_X 1 0.86 · 20 0.96 · gimd_meteor_rush 5배, 커밋 65d249d) → 7/9: 스테이지 1 섞어 8/18 (체력 80% 풀림) · 30일 씨앗 1000 7일 44 · 씨앗 5000 1일 9 (참고 씨앗 3000 · 7000 = 1일 11 · 12, 1일 값은 씨앗 운이 큼 → 기준을 평균으로 둘지 요청서에서 물음). 보고 `12차_밸런스_4차_결과.html` · 전달 `요청 사항/12차_밸런스_5차_Gemini_요청서.md` · 측정 스크래치 run_measure12d.sh (5차 = rev12e).
- **5차 (12-03 밤)**: 명세 그대로 (Gim_Rush_Break_Amp 155 · STAGE_X 1 0.80, 커밋 978feee) → 7/9: 스테이지 1 섞어 7/18 · 이긴 판 체력 97% (섞어는 2~5차 내내 7~8, 고른 터렛이 늘 같음) · 30일 씨앗 5000 30일 74 (평균 11.0 · 38.5 · 76.5 는 안). 30일 기준 = 5차부터 두 씨앗 평균 + 둘 다 30일 75~83 (report_rev12n.py N≥5). 전달 `요청 사항/12차_밸런스_6차_Gemini_요청서.md` · 측정 스크래치 run_measure12e.sh (참고 씨앗 3000 · 7000 포함, 6차 = rev12f).
- **6차 (12-03 밤) = 9/9 합격 → 자동 반복 멈춤**: 명세 그대로 (Gim_Rush_Break_Amp 135 · Chapter_Step_HP 1.07 · STAGE_X 1 0.70 · 20 0.97, 커밋 e748a73) → 스테이지 1 섞어 11/18 · 체력 84% · 안 고름 4 (상한과 같음) / 30일 평균 12.0 · 38.5 · 79.0. 기준 밖: 유성 폭격 11 섞어 7 → 5 · 16 11 → 8. 보고 `12차_밸런스_6차_결과.html` (키 earthdef-rev12f-r-1203, 결정 r12f-next = ① 직접 플레이 → AAB 결정 추천 ② 7차) · 판정 전달 `요청 사항/12차_밸런스_7차_Gemini_요청서.md` (회신 없이 마감 가능). **재개 첫 순서 = `PYTHONUTF8=1 python tools/todo_checks.py 12차_밸런스_6차_결과.html` 의 r12f-next · 7차 적용명세가 오면 반영 · #12 바닥 그림.**
- **7차 (12-04, 사용자 "무과금 30일 80 → 40")**: `요청 사항/12차_밸런스_7차_적용명세.md` 경제 19키 그대로 (rework1130_tables.py REV12_7_CONFIG, 커밋 1865875) → **1/4**: 30일 48 · 47 (평균 47.5, 기준 37~43) · 14일 평균 34 (기준 23~33) · 1일 4 · 7일 23 은 안 · 시험 831줄 오류 0 (3차 무한 모드 검사 줄을 표 값으로) · 컴파일 성공. 보고 `12차_밸런스_7차_결과.html` (키 earthdef-rev12g-r-1204) · 전달 `요청 사항/12차_밸런스_8차_Gemini_요청서.md` · 도구 `tools/report_rev12_7.py "<시험>" [라벨] [차수]` (경제 판정) · 측정 스크래치 run_measure12g.sh (30일 4씨앗 + 광고 봄, 전투는 6차 승계). **사용자 지시 = 모두 합격할 때까지 반복 → 8차 명세가 오면 묻지 말고 반영 (라벨 rev12h).**
- **8차 (12-04)**: 경제 8키 그대로 (REV12_8_CONFIG: Base_Cost_Growth 1.17 · 골드 증가율 1.01 · Kill_Gold 0.22 · Gear_Up_Gold 1500 · 1.25 · 조각 2 · 0.15, 커밋 cd4b147) → **1/4**: 30일 32 · 34 (평균 33, 이번엔 느림) · 1일 평균 2.5 · 시험 고침 (무한 모드 4분 골드 = 표 식). 보고 `12차_밸런스_8차_결과.html` · 전달 `요청 사항/12차_밸런스_9차_Gemini_요청서.md` · 도구 `report_rev12_7.py "<시험>" rev12h 8` (9차 = rev12i, CH 에 9차 값 더할 것). **9차 명세가 오면 묻지 말고 반영.**
- **9차 (12-04) = 4/4 합격 → 자동 반복 멈춤**: 7차 · 8차 보간 7키 그대로 (REV12_9_CONFIG: Base_Cost_Growth 1.16 · 골드 증가율 1.017 · Kill_Gold 0.25 · Gear_Up_Gold 1050 · 1.22 · Win_Shards_Per_Stage 0.2) → 무과금 30일 39 · 42 (평균 40.5) · 1일 3.0 (하한과 같음, 씨앗 1000 첫날 2) · 7일 21.5 · 14일 29 · 참고 씨앗 7000 30일 47 · 광고 봄 48. 시험 831줄 오류 0 · 컴파일 성공. 보고 `12차_밸런스_9차_결과.html` (키 earthdef-rev12i-r-1204, 결정 r12i-next = ① 직접 플레이 → AAB 결정 추천 ② 10차) · 판정 전달 `요청 사항/12차_밸런스_10차_Gemini_요청서.md` (회신 없이 마감 가능). **재개 첫 순서 = `PYTHONUTF8=1 python tools/todo_checks.py 12차_밸런스_9차_결과.html` 의 r12i-next · 10차 적용명세가 오면 반영 (rev12j) · #12 바닥 그림.**
- **AAB 굽지 말 것** (마지막 = 4번 1.0.4).
- **재개 첫 순서**: ① `요청 사항/12차_밸런스_3차_적용명세.md` (마지막 줄 `<!-- 작성 완료 -->`) 가 있으면 반영 → 시험 (스크래치 run_all12b.sh) → 측정 (run_measure12b.sh 를 rev12c 로) → report_rev12b.py 를 3차 판으로 ② 없으면 감시 다시 켜고 기다림 ③ #12 바닥 그림이 오면 넣기.

## ▶ 재개 메모 [Claude] (2026-12-03 저녁 — 12차 수정안 14개 반영 · 측정 · 2차 요청서)
- 요청 = "12차 수정안 작업 후 반영해줘" = `요청 사항/12차_수정안_기획서.md` (Antigravity #1~#15). 결정 칸이 없어 **기획서 기본값 그대로** (해석은 보고 첫머리). 보고 = **`12차_수정안_결과.html`** (키 earthdef-rev12-r-1203, 캡처 `캡쳐본 모음/12차_수정안/`) — 결정 r12-bal · 확인 r12-play · r12-star · r12-cp. Gemini 전달 = **`요청 사항/12차_밸런스_Gemini_요청서.md`** (`tools/report_rev12.py "<시험>"` + 해석 글 Logs/Bal/rev12_note.html).
- 커밋 2260716 (구현) · 16539b2 (측정 · 보고). **#12 바닥 그림은 Antigravity 대기** — 오면 `Art/Bg/ground_earth_v.png` 1:1 교체 + RunRev12 · RunArt 촬영.
- 넣은 것: 새 `Game/CombatPower.cs` (전투력 · 토스트) · 별 = `SaveData.stageStars` (옛 세이브는 eliteBest 까지 별 3, 나머지 1) · `Meta.EliteOpen` 별 3개 · Config 19 (rev11_tables.py, 모두 0 = 예전 스위치) · 표 missile 445/475 · bolt 170 · Mon_HP_Base 90 · Mon_Atk_Base 52.
- **해석 1**: 기획서 STAGE_X 2 · 3 표(1.11 · 1.16)는 6차 값을 1.24 · 1.20 으로 잘못 적어 나온 것 → 목표 배율(1.30 · 1.40배)이 되게 **1.04 · 1.01** (rework1130_tables.py).
- 시험: 새 `PlayTest.RunRev12`(Editor/PlayTestRev12.cs) 28 + 기존 19종 오류 0 (옛 검사 4곳을 12차 규칙으로: 대장 카피 끝까지 가는 시간 · 11차 범위 검사 · 리워크 주석이 yield 를 덮은 것 · 전투력 알약 테두리 이름 CpFrame) · 안드로이드 컴파일 실제 · 시험 광고 성공.
- 측정: Lv 2 13.6초 · 20레벨 3:21 · k50 1.95/2.00 · A/B 12/12 통과. **스테이지 1 무강화 섞어 7/18 (기획서 50~75% 미달)** · 2~20 섞어 42~56% · 3 · 4 · 5 · 8 · 15 · 18 에 50초 안에 지는 판. 진행 30일 77~80 (6차 근사 87). 대장 카피 산탄(A)은 허수아비 장면에 안 닿아 0 (측정 한계). 값은 안 바꿈.
- **AAB 굽지 말 것** (마지막 = 4번 1.0.4).
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 12차_수정안_결과.html` (r12-bal 추천 ① Gemini 2차) ② `요청 사항/12차_밸런스_2차_적용명세.md` (마지막 줄 `<!-- 작성 완료 -->`) 가 오면 반영 → 시험 → 측정 묶음(스크래치 run_measure12.sh 와 같은 명령) → report_rev12.py 를 2차 판으로 ③ 바닥 그림이 오면 넣기.

## ▶ 재개 메모 [Claude] (2026-12-03 마무리 — 상성 개편 6차 · 스토리 컷 12장 끝, 12차 수정 기획서는 아직 안 함)
- **상태**: 하다 만 작업 없음 · Unity 닫힘 · 명세 감시 꺼짐 · 커밋 099af79 까지 (이 메모 커밋 포함 **push 는 사용자 몫**, `! git push`). 커밋 안 한 것 = Antigravity · 사용자 파일 (GEMINI.md · 요청 사항 문서 · 옮겨진 옛 보고서 등).
- **오늘 한 것**: 상성 개편 · 경험치 완화 1~6차 명세 반영 · 측정 (6차 = 공식 씨앗 7/7, 새 씨앗 카운터 44% 는 측정 방식 탓 — Antigravity 도 "6차 확정 권장") · 11차 스토리 컷 남은 5장 → 12컷 완성 (7b010f3).
- **사용자 결정 대기**: `밸런스_상성개편_6차_결과.html` a6-next (① 6차 확정 · 직접 플레이 추천 ② 7차 ③ 4차로 되돌림) · a6-feel. 그 전 차수 결과 문서들의 결정 칸도 비어 있음. **AAB 굽지 말 것** (사용자 결정 전, 마지막 AAB = 4번 1.0.4).
- **다음 요청 (12-03 끝에 받았으나 시작 전 중단)**: "12차 수정 기획서 보고 내용 반영해줘" — 파일을 아직 찾지도 않음 (루트나 `요청 사항/` 에서 "12차" 기획서 md/html 을 찾을 것).
- **재개 첫 순서**: ① `git status -sb` · 맨 위 [Antigravity] 메모 확인 ② 12차 수정 기획서를 찾아 읽고 반영 → 시험 → 결과 HTML ③ `PYTHONUTF8=1 python tools/todo_checks.py 밸런스_상성개편_6차_결과.html` 의 a6-next ④ `요청 사항/밸런스_상성개편_경험치완화_7차_적용명세.md` 가 오면 같은 방식 (report_aff6.py → aff7 판).

## ▶ 재개 메모 [Claude] (2026-12-03 낮 3 — 상성 개편 6차 반영 · 공식 7/7, 새 씨앗 카운터만 44%)
- 요청 = "Gemini 밸런스 명세가 오면 체크해서 적용 · 검증" → `요청 사항/밸런스_상성개편_경험치완화_6차_적용명세.md` 값 그대로 (Gimmick.cs 대장 카피 gun 다시 뺌 · Gim_Rush_Break_Amp 120 · STAGE_X 1 1.27 + PlayTestRework). 5차 커밋은 되돌리지 않고 그 위에 (명세대로).
- 보고 = **`밸런스_상성개편_6차_결과.html`** (키 earthdef-aff6-r-1203, 결정 a6-next · 확인 a6-feel) · Gemini 전달 = `요청 사항/밸런스_상성개편_경험치완화_7차_Gemini_요청서.md` (`tools/report_aff6.py "<시험>"` + Logs/Bal/aff6_note.html).
- 결과: **공식 씨앗 7/7** (스테이지 1 카운터 11 · 섞어 12 · 아무거나 3 · 안 고름 3 · 스테이지 6 안 고름 4) · 새 씨앗 54판 섞어 81% · 아무거나 20% · 안 고름 19% 통과 · **카운터 44% 미달** — 스테이지 1 카운터 고르기는 대장 카피 + 관통포 2기만 씀 (추천 = 관통포 하나), 진 판 30 중 23 이 100초 전. 숫자보다 측정 방식 · 추천 구성 문제에 가까움. 시험 799줄 · 안드로이드 컴파일 성공.
- 추천(a6-next ①) = 6차로 확정 · 직접 플레이 뒤 결정. **AAB 굽지 말 것** (사용자 결정 전).
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 밸런스_상성개편_6차_결과.html` 의 a6-next ② `요청 사항/밸런스_상성개편_경험치완화_7차_적용명세.md` 가 오면 같은 방식 (report_aff6.py → aff7 판).

## ▶ 재개 메모 [Claude] (2026-12-03 낮 2 — 상성 개편 5차 반영 · 후퇴 5/7, 되돌릴지 사용자 결정)
- 요청 = "Gemini 밸런스 명세가 오면 체크해서 적용 · 검증" → `요청 사항/밸런스_상성개편_경험치완화_5차_적용명세.md` 값 그대로 (Gimmick.cs 1줄 = 유성 폭격 파쇄 보너스에 대장 카피 gun 포함 · Gim_Rush_Break_Amp 75 · STAGE_X 1 1.21 · 16 1.58 + PlayTestRework). 커밋 fa387cc (**4차 = 3c0a859, 공식 7/7 — 돌아갈 자리**).
- 보고 = **`밸런스_상성개편_5차_결과.html`** (키 earthdef-aff5-r-1203, 결정 a5-next · 확인 a5-feel) · Gemini 전달 = `요청 사항/밸런스_상성개편_경험치완화_6차_Gemini_요청서.md` (`tools/report_aff5.py "<시험>"` + Logs/Bal/aff5_note.html).
- 결과 **5/7 (4차 7/7 에서 후퇴)**: 대장 카피는 모든 고르기에 늘 있어서 +75% 가 아무거나 · 안 고름까지 올림 → 스테이지 1 카운터 18 · 섞어 17 (상한 16) · 아무거나 8 (기준 4) · 스테이지 6 안 고름 7. 새 씨앗 54판 섞어 93% · 아무거나 50% · 안 고름 39%. 나머지 16곳은 4차와 같음. 시험 799줄 · 안드로이드 컴파일 성공.
- 추천(a5-next ①) = 5차 커밋 되돌려 4차로. **AAB 굽지 말 것.**
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 밸런스_상성개편_5차_결과.html` 의 a5-next (① 4차로 되돌림 = `git revert fa387cc` 뒤 표 변환 · 시험 ② 6차 대기 ③ 4차로 되돌린 뒤 6차) ② `요청 사항/밸런스_상성개편_경험치완화_6차_적용명세.md` 가 오면 a5-next 답에 맞춰 반영 (report_aff5.py → aff6 판).

## ▶ 재개 메모 [Claude] (2026-12-03 낮 — 상성 개편 4차 반영 · 공식 7/7, 스테이지 1 새 씨앗 미달 → 5차 요청서)
- 요청 = "Gemini 밸런스 명세가 오면 체크해서 적용 · 검증" → `요청 사항/밸런스_상성개편_경험치완화_4차_적용명세.md` 값 그대로 (Config 2: Gim_Titan_Beam_Amp 200 · Gim_Titan_Boss_HP 3.3 + PlayTestRework RwConfig · 게임 코드 0줄). 표 = `tools/rework1130_tables.py` AFF4_CONFIG → `tools/rev11_tables.py`.
- 보고 = **`밸런스_상성개편_4차_결과.html`** (키 earthdef-aff4-r-1203, 결정 a4-next · 확인 a4-feel) · Gemini 전달 = **`요청 사항/밸런스_상성개편_경험치완화_5차_Gemini_요청서.md`** (`tools/report_aff4.py "<시험>"` + Logs/Bal/aff4_note.html · 새 씨앗 표 포함). 측정 = rework_aff4* · aff4_s1_11000/13000/15000 (스테이지 1 새 씨앗) · feature_aff4 · turret_aff4 (스크래치 run_measure4.sh).
- 결과: **공식 씨앗 7/7 합격** (스테이지 7 카운터 15 · 섞어 12 · 안 고름 6 · 격차 33%p, 바뀐 곳은 7 · 17 뿐) · 시험 799줄 · 안드로이드 컴파일 성공. **새 씨앗 54판 스테이지 1 = 카운터 26/54 (48%, 기준 61~89%) · 아무거나 13/54 (24%, 기준 22%)** · 섞어 78% · 안 고름 30% 통과. 카운터 진 판 28 중 15 가 100초 전 (48~97초). 값은 안 바꿈.
- **AAB 굽지 말 것** (사용자 결정 a4-next 전). 명세 감시는 세션이 끝나면 꺼짐.
- **재개 첫 순서**: ① `요청 사항/밸런스_상성개편_경험치완화_5차_적용명세.md` (마지막 줄 `<!-- 작성 완료 -->`) 가 있으면 같은 방식 (report_aff4.py 를 aff5 판으로: aff4→aff5 · aff3→aff4 · 차수 한 칸씩, 새 씨앗 측정 포함) ② 없으면 `PYTHONUTF8=1 python tools/todo_checks.py 밸런스_상성개편_4차_결과.html` 의 a4-next (① 7/7 확정 · ② 5차 · ③ 되돌림).

## ▶ 재개 메모 [Claude] (2026-12-03 오전 2 — 상성 개편 3차 마감 반영 · 6/7, 4차 요청서 넘김)
- 요청 = "Gemini 밸런스 명세가 오면 체크해서 적용 · 검증" → `요청 사항/밸런스_상성개편_경험치완화_3차_적용명세.md` 값 그대로 (Config 5: Gim_Rush_Break_Amp 65 · Gim_Titan_Boss_HP 3.15 · Gim_Titan_Beam_Amp 125 · Gim_Dodge 0.6 · Gim_Split_Chance 0.3 + STAGE_X 7곳 1 1.15 · 5 1.08 · 7 0.82 · 8 0.88 · 11 1.32 · 15 1.10 · 18 1.06 + PlayTestRework 상수 · 게임 코드 0줄). 커밋 0cce74f. 표 = `tools/rework1130_tables.py` AFF3_CONFIG · STAGE_X → `tools/rev11_tables.py`.
- 보고 = **`밸런스_상성개편_3차_결과.html`** (키 earthdef-aff3-r-1203, 결정 a3-next · 확인 a3-feel) · Gemini 전달 = **`요청 사항/밸런스_상성개편_경험치완화_4차_Gemini_요청서.md`** (`tools/report_aff3.py "<시험>"` + Logs/Bal/aff3_note.html). 측정 = rework_aff3* · feature_aff3 · turret_aff3 (스크래치 run_measure3.sh).
- 결과 6/7: 스테이지 1 카운터 12 · 섞어 13 · 아무거나 3 · 안 고름 4 (풀림) · 안 고름 6판 이하 19/19 · 섞어 11/11 · 20레벨 201초 · k50 2.33 · A/B 12/12 · 시험 799줄 · 안드로이드 컴파일 성공. **남은 것 = 스테이지 7 섞어 10 - 안 고름 6 격차 22%p (기준 25%p)**, 진 판은 모두 보스. 기준표 밖 = 5 카운터 6/18 그대로 · 8 안 고름 6 (상한과 같음). 값은 안 바꿈.
- **AAB 굽지 말 것** (마감 전). 명세 감시는 세션이 끝나면 꺼짐.
- **재개 첫 순서**: ① `요청 사항/밸런스_상성개편_경험치완화_4차_적용명세.md` (마지막 줄 `<!-- 작성 완료 -->`) 가 있으면 같은 방식 (report_aff3.py → aff4 판은 aff3→aff4 · aff2→aff3 로 바꿔 만듦) ② 없으면 `PYTHONUTF8=1 python tools/todo_checks.py 밸런스_상성개편_3차_결과.html` 의 a3-next.

## ▶ 재개 메모 [Claude] (2026-12-03 오전 — 상성 개편 2차 보정 반영 · 5/7, 3차 요청서 넘김)
- 요청 = "Gemini 밸런스 명세가 오면 체크해서 적용 · 검증" → `요청 사항/밸런스_상성개편_경험치완화_2차_적용명세.md` 값 그대로 (Turret missile 530/595 · cannon 395/350 + Config 13: 새 Gim_Rush_Break_Amp 35 · Gim_Titan_Beam_Amp 65 · Titan_Boss_HP 2.65 · Regen 3.5/2/55 · Hyper 1.65/65 · Shield 8/28 · Split 0.35/230 · Dodge 0.72 + STAGE_X 18곳 + `Battle.GimAmp(터렛, 적)` · Combat.cs 가 부름 + PlayTestRework 값 · 새 검사 2줄). 커밋 499d59c. 표 = `tools/rework1130_tables.py` AFF2_CONFIG · STAGE_X → `tools/rev11_tables.py` 순서.
- 보고 = **`밸런스_상성개편_2차_결과.html`** (키 earthdef-aff2-r-1203, 결정 a2-next · 확인 a2-feel) · Gemini 전달 = **`요청 사항/밸런스_상성개편_경험치완화_3차_Gemini_요청서.md`** (둘 다 `tools/report_aff2.py "<시험>"` + 해석 글 Logs/Bal/aff2_note.html). 측정 자료 = Logs/Bal/rework_aff2* · feature_aff2 · turret_aff2 (측정 묶음 = 스크래치 run_measure2.sh = exp_measure 4번 + bal_turret feature/turret).
- 결과 5/7: 안 고름 6판 이하 3/19 → 18/19 (스테이지 7 만 9/18) · 섞어 11/11 · 20레벨 201초 · k50 A 2.34 · B 2.34 · A/B 12/12 · 시험 19종 799줄 오류 0 · 안드로이드 컴파일 성공. 불합격 = 스테이지 1 카운터 9 · 섞어 10/18 (72~78초 패배 4판 그대로) · 스테이지 7 안 고름 9. 기준표 밖 = 5 카운터 17 → 6 · 8 카운터 7 · 18 섞어 6 · 카운터 8. 값은 안 바꿈.
- **AAB 굽지 말 것** (마감 전). 명세 감시는 세션이 끝나면 꺼짐.
- **재개 첫 순서**: ① `요청 사항/밸런스_상성개편_경험치완화_3차_적용명세.md` (마지막 줄 `<!-- 작성 완료 -->`) 가 있으면 같은 방식으로 반영 → 시험 19종 → 측정 aff3 → report_aff2.py 를 aff3 판으로 ② 없으면 `PYTHONUTF8=1 python tools/todo_checks.py 밸런스_상성개편_2차_결과.html` 의 a2-next.

## ▶ 재개 메모 [Claude] (2026-12-03 아침 — 상성 개편 · 초반 선택지 완화 1차 반영 · 기준선 5/7)
- 요청 = "Gemini 밸런스 명세가 오면 체크해서 적용 · 검증" → `요청 사항/밸런스_상성개편_경험치완화_1차_적용명세.md` 값 그대로 (Config 7: Exp_Base 16 · Exp_Growth 1.15 · Weak_Mul 1.5 · Resist_Mul 1 · Non_Weak_Mul 1 · Guardian_Min/Max_Aff 0 + Stage 100 · Enemy 19 Resist 비움 + stage_weak_hint + Lobby 저항 배지 숨김 + Gimmick 기본값 + 시험 3곳). 커밋 ac849e9. 표 = `tools/rework1130_tables.py` AFF15_CONFIG · RESIST_OFF → `tools/rev11_tables.py` 순서.
- 보고 = **`밸런스_상성개편_1차_결과.html`** (키 earthdef-aff1-r-1203, 결정 af-next · 확인 af-feel · af-ui, 캡처 `캡쳐본 모음/상성개편_1차/`) · Gemini 전달 = **`요청 사항/밸런스_상성개편_경험치완화_2차_Gemini_요청서.md`** (둘 다 `tools/report_aff1.py "<시험>"` + 해석 글 Logs/Bal/aff1_note.html). 측정 자료 = Logs/Bal/rework_aff1* · feature_aff1 · turret_aff1.
- 결과 5/7: 합격 = 첫 카드 7.4 → 10.7초 · 20레벨 평균 200초(1~100 표본 69/69) · 섞어 11/11 · k50 A 2.80 · B 2.19 · A/B 12/12 · 시험 19종 797줄 오류 0 · 안드로이드 컴파일(실제 · 시험 광고) 성공. 불합격 = 스테이지 1 카운터 15 → 7 · 섞어 11 → 9 / 안 고름 2~20 에서 6판 이하 3/19 (아무거나 평균 13/18). 값은 안 바꿈 (2차는 Gemini).
- **AAB 굽지 말 것** (2차 마감 전). 명세 감시는 세션이 끝나면 꺼짐 — 내가 쓴 요청서 파일은 감시에서 뺌.
- **재개 첫 순서**: ① `요청 사항/밸런스_상성개편_경험치완화_2차_적용명세.md` (마지막 줄 `<!-- 작성 완료 -->`) 가 있으면 같은 방식으로 반영 → 시험 19종 → `bash tools/exp_measure.sh aff2 …`(공식 18판 · god · surv · endless) + bal_turret feature/turret → report ② 없으면 `PYTHONUTF8=1 python tools/todo_checks.py 밸런스_상성개편_1차_결과.html` 의 af-next.

## ▶ 재개 메모 [Claude] (2026-12-02 밤 2 — 11차 결과 의견 7칸 반영 + 11차 아트 25장 넣음)
- 요청 = "수정안 결과 확인해줘" = `11차_수정안_결과.html` 의견 7칸. 보고 = **`11차_의견_반영_결과.html`** (키 earthdef-rev11fb-1202, 캡처 `캡쳐본 모음/11차_의견_반영/`) — 확인 칸 fb-fold · fb-gear · fb-bar · fb-hit · fb-shake · fb-art. 보고서 `tools/report_rev11fb.py <의견 전 캡처> <아트 전 캡처> "<시험>" "<밸런스>"`.
- 의견: v11-speed 그대로(Speed_Need_NoAds 1) · v11-dome 이미 그렇게(확인만) · v11-stage 접기/펼치기 단추(`Lobby.StageFold` PlayerPrefs stage_fold, 접으면 몬스터 · 보스 줄만 숨김, 시험은 PlayTestRunner.Start 에서 펼침) · v11-font 장비 탭 능력치 6칸만 11차 전으로(이름 26 · 값 32 갈색) · v11-play 큰 체력바(BattleUI.BuildBossBar/BossBarStep · Battle.BossBarOf = 그 적 머리 위 줄 숨김) + 타격감(Enemy.HitReact/HitVisual 그림만 · Fx.Shake 그릴 때만 카메라) — 직접 요청이라 바로 함(아트 · 기획 숫자는 제가 정한 첫 값).
- Config = Boss_Bar_On · Boss_Bar_Trail_Wait 0.35 · Hit_Fx_On · Hit_Punch 0.16 · Hit_Recoil 0.09 · Hit_Shake (rev11_tables.py) · 글자 stage_fold · stage_unfold · boss_bar_hp.
- 밸런스: 같은 공식 씨앗 80줄이 rework_rv11 과 한 칸도 안 다름(rework_rvfb) = 7/7 그대로.
- 11차 아트: `요청 사항/11차_아트/` 25장(Bg 10 · Icon 7 · Fx/steam · Story 7) 넣음 + World.SteamStep `Art.Fx("steam") ?? puff`. **남은 스토리 5컷(pro_07 · pro_08 · epi_01 · epi_03 · epi_04)은 Gemini 가 그리면 Art/Story/ 에 파일만 넣으면 됨** (지금은 액자 숨김).
- 시험 19종 795줄 오류 0 · 안드로이드 컴파일(실제 · 시험 광고) 성공. 시험 고침: 3차 무한 모드 끝(0.3초 사이 카드 창이 뜨면 안 끝남 → 먼저 고름). **AAB 안 구움** (마지막 = 4번 1.0.4).
- 상태(12-02 마무리): 커밋 b8dd149 · 282919e 모두 push 끝 · 하다 만 작업 없음 · Unity 는 사용자가 연 에디터만 켜져 있음(배치 시험 전엔 닫아 달라고 할 것). 커밋 안 한 것 = Antigravity · 사용자 파일(GEMINI.md · 요청 사항/11차_아트 · 완료 사항 모음 이동분 등).
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 11차_의견_반영_결과.html` ② 남은 스토리 5컷이 오면 넣고 RunR9 · RunRev11 촬영 ③ AAB 여부는 사용자가 정함.

## ▶ 재개 메모 [Claude] (2026-12-02 밤 — 11차 수정안 17개 반영 · 밸런스 7/7)
- 요청 = "11차 기획안 및 md파일 보고 내용을 적용해줘" = `요청 사항/11차_수정안_기획서.md` (Antigravity, #1~#17). 기획서 HTML 결정 칸이 비어 있어 **명세 기본값 · 추천값 그대로** (보고 첫머리에 해석). 보고 = **`11차_수정안_결과.html`** (키 earthdef-rev11-r-1202, 캡처 `캡쳐본 모음/11차_수정안/` 전·뒤 15쌍) — 확인 칸 v11-speed · v11-dome · v11-stage · v11-font · v11-look · v11-art · v11-play.
- 넣은 것: 온천 김(World SteamStep · Earth_Steam_On) · 스토리 Cut 칸 + [이전]/[다음] + 줄 번호 + 로비 [스토리 다시 보기] · 스테이지 칸 늘 펼침 · 가운데 · 추천 터렛 화면에서 뺌(표 Counter 남김) · 엘리트 설명 따로(gimd_elite_*) · UIKit EmphLabel · FrameBox · AutoShrink(MinFit 0.75) · 작은 글씨 26~28 · ~요 단문화 · 외형 5등급 · 테두리 · 코스튬 액티브 27종(왼쪽 단추) · 돔 액티브 2회(오른쪽, 기본 돔 없음 · 예전 자동 효과 뺌 · 별바다/황금도 단추) · 배속 = 광고 제거만(Speed_Need_NoAds) · 타이틀 1.3배 · 끈끈이 반투명 0.32/0.48 · 바닥층 3.
- 표 = `tools/rev11_tables.py` (**iap1 · look_stats · card6 · fix9 · story46_apply 를 다시 돌리면 11차 값이 되돌아감 → rev11_tables.py 를 마지막에 다시**) · 보고서 `tools/report_rev11.py <전 폴더> "<시험>" "<밸런스>"` · 밸런스 판정 `tools/bal_rev11.py` (rework_rv11 ↔ xb2).
- 시험: 새 `PlayTest.RunRev11`(Editor/PlayTestRev11.cs) 16 · 19종 784줄 오류 0 · 안드로이드 컴파일(실제 · 시험 광고) 성공. 옛 값 검사 줄(3차 스테이지 칸 480 · 7차 게스트 글 · 8차 외형 설명 20자 · 10 외형 능력치)은 11차 명세 값으로.
- 밸런스(공식 18판, 버닝 · 돔 바뀜): 7/7 — 스테이지 1 카운터 15 · 섞어 11(13 → 11, 하한과 같음) · 섞어 11/11 · 안 고름 19/19. 값은 안 바꿈.
- 찾아 고친 것: 한 줄 주석 뒤에 코드가 묻혀 순찰 글이 제목과 겹침(Lobby patrolT · 탭 이름 · GearTab 능력치 3곳) · 장비 능력치 갈색 글자 + 갈색 테두리로 뭉개짐 → 흰 글자.
- 그림 대기(Gemini, 저장 경로 정해지면): earth_big · ground_earth_v · dome 8 · framed 7 · Art/Story 12컷 · (제안) 온천 김 전용 그림 — 없으면 예전 그림 · 액자 숨김으로 돌아감.
- **AAB 안 구움** (마지막 = 4번 1.0.4, 11차 변경은 안 들어감). 배속 잠금은 폰 결제가 꺼져 있어 테스터가 못 씀 → 비공개 테스트 동안 Speed_Need_NoAds 0 추천(v11-speed).
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 11차_수정안_결과.html` ② 그림이 오면 넣고 RunRev11 · Run 으로 전·뒤 촬영 ③ 아래 12-02 오전 메모(경험치 2차 결과 확인 칸).

## ▶ 재개 메모 [Claude] (2026-12-02 오전 — 경험치 20레벨 밸런스 2차 보정 반영 · 7/7 합격)
- 요청 = "1번(Gemini 보정 명세)으로 진행, 들어오면 이어서 반영" → 2차 명세 `요청 사항/경험치_20레벨_밸런스_2차_보정_적용명세.md` 값 그대로(Card 콤보 7장 cb_g_m · cb_g_b · cb_g_l · cb_g_d · cb_g_h · cb_r_b · cb_r_l + Stage 1 Hp_Mul 1.15 → 1.23 · 게임 코드 0줄 · 시험 상수 2곳). 보고 = **`경험치_20레벨_밸런스_2차_보정_결과.html`** (키 earthdef-exp20bal2-r-1202, 결정 ec-next · 확인 ec-feel · ec-text) — `tools/report_exp3.py "<시험>"` + 해석 글 Logs/Bal/exp3_note.html. 측정 자료 = Logs/Bal/rework_xb2* · feature_xb2 · turret_xb2.
- **결과 7/7**: 스테이지 1 카운터 15 · 섞어 13 · 아무거나 0 · 안 고름 1 / 18 (180판 합 카운터 82% · 섞어 72%) · 섞어 11/11 · 안 고름 19/19 · k50 A 2.35 · B 2.82배 · A/B 12/12 · 시험 16종 685줄 오류 0 · 20레벨 시각 그대로.
- 경계: 스테이지 4 안 고름 2 → 4/18 (상한과 같음, 새 씨앗 13%) · 스테이지 5 안 고름 새 씨앗 19% · k50 B 2.82 (관통포 B 13.17 → 16.75). 꿀벌 탄환 글자 "처치하면 20% 벌 1마리" 는 명세 그대로(ec-text 확인).
- **새 AAB 는 아직 안 구움** — 사용자가 ec-next 로 정함. 지난 AAB 는 2번(1.0.2).
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 경험치_20레벨_밸런스_2차_보정_결과.html` (ec-next · ec-feel · ec-text) ② 아래 12-01 마무리 메모의 확인 문서 3개.

## ▶ 재개 메모 [Claude] (2026-12-02 아침 — 경험치 20레벨 밸런스 보정 반영 · 6/7, 스테이지 1 섞어 한 판)
- 요청 = "1번(Gemini 보정 명세)으로 진행, 들어오면 이어서 반영" → `요청 사항/경험치_20레벨_밸런스_보정_적용명세.md` 값 그대로 반영(표 4종 · 게임 코드 0줄 · 시험 상수 4곳). 보고 = **`경험치_20레벨_밸런스_보정_결과.html`** (키 earthdef-exp20bal-r-1202, 결정 eb-next · 확인 eb-feel) · Gemini 전달 = **`요청 사항/경험치_20레벨_밸런스_2차_Gemini_요청서.md`** (둘 다 `tools/report_exp2.py "<시험>"` + 해석 글 Logs/Bal/exp2_note.html).
- 결과: 스테이지 4 섞어 12 · 5 섞어 14 · 안 고름 19/19 · k50 2.58배 · A/B 12/12 · 시험 16종 685줄 오류 0 · 20레벨 시각 그대로(평균 200초). **남은 것 = 스테이지 1 섞어 10/18** (카운터 16). 180판 합치면 카운터 87% · 섞어 58% = 경계선. 체력만 낮추면 카운터 18/18, r_dmg 70 은 공식 16 · 12 지만 새 씨앗 94 · 59% → 섞어만 올리는 손잡이가 필요.
- 값은 안 바꿈. **정해질 때까지 AAB 굽지 말 것.** Gemini 명세 감시는 세션이 끝나면 꺼짐.
- 시험용 복사본 주의: 측정이 도는 원본을 robocopy 하면 잠긴 파일에서 30초씩 끝없이 재시도 → `/R:0 /W:0` 으로, 측정 시작 전에 먼저 복사.
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 경험치_20레벨_밸런스_보정_결과.html` ② `요청 사항/경험치_20레벨_밸런스_2차_보정_적용명세.md` (마지막 줄 `<!-- 작성 완료 -->`) 가 있으면 반영 · 공식 18판 다시 ③ 아래 12-01 마무리 메모.

## ▶ 재개 메모 [Claude] (2026-12-02 — 경험치 20레벨 재산정 반영 · 밸런스 3/6)
- 요청 = `요청 사항/경험치_20레벨_재산정_적용명세.md` (권장안) 적용 → 표 · `Battle.NeedOf` 명세 그대로 넣음. 보고 = **`경험치_20레벨_반영_결과.html`** (키 earthdef-exp20r-1202, 결정 ex-next · 확인 ex-feel) · Gemini 전달 = **`요청 사항/경험치_20레벨_밸런스_Gemini_요청서.md`** (둘 다 `tools/report_exp.py "<시험>"` + 해석 글 Logs/Bal/exp_note.html).
- 결과: 20레벨 = 스테이지 1~20 평균 약 200초(189~212) · 1~100 표본 23곳 전원(173~213초) · 엘리트 군단 약 2:20 · 무한 약 4:05(8분 Lv 23). 시험 16종 685줄 오류 0.
- **밸런스는 어긋남(값은 안 바꿈)**: 스테이지 1 섞어 13 → 8/18 · 카운터 17 · 4 섞어 11 → 6 · 5 섞어 16 → 8(새 씨앗 63%) · k50 A 3.28 · B 3.09. 원인 = Lv15 가 57 → 92초로 늦어 30~150초가 약해짐. **결정 전 AAB 굽지 말 것.**
- 도구: `bash tools/exp_measure.sh <label> <스테이지> <판> <씨앗> <고르기> "<set>"` (lvT = Lv 2 · 5 · 10 · 15 · 17 · 18 · 19 · 20 · 23 시각 · set=Test_God:1 · Test_Mode:1/2 · Enemy.<id>.exp). 옛 경험치를 set 으로 넣으면 v12 승수와 똑같이 재현됨. fix6_tables.py 를 다시 돌리면 Endless_Exp_Mul 2.5 로 되돌아감.
- 되돌리기: Exp_Growth 1.17 · Endless_Exp_Mul 2.5 · Exp_Per_Stage 0 · Gim_Titan_Exp_Need 1 + 적 Exp 이전 값.
- **사용자 결정(12-02)**: ex-next = ① Gemini 보정 명세 — 들어오면 묻지 말고 이어서 반영 · 시험 · 다시 측정 · 보고 (감시는 세션이 끝나면 꺼짐 → 재개 때 다시 켜기).
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 경험치_20레벨_반영_결과.html` → ex-feel 의견 ② `요청 사항/경험치_20레벨_밸런스_보정_적용명세.md` 가 오면 반영 · 공식 18판 다시 ③ 아래 12-01 마무리 메모.

## ▶ 재개 메모 [Claude] (2026-12-01 마무리 — 내일 이어서)
- **상태**: 하다 만 작업 없음 · 974b4ec 까지 push 끝(이 메모 커밋만 남음, push 는 사용자) · Earth_Defence · tools 작업본 깨끗. 오늘 커밋 = 인앱 1차 · 2차 · 밸런스 10 · 11차 · 스토리 67편 · 운석 개편 · 외형/탈것 능력치.
- **사용자 확인 대기 (마무리 때 모두 비어 있음)**: `인앱_상품_적용_결과_2.html` 4칸 · `운석_능력치_스토리_결과.html` 6칸 · `외형_탈것_능력치_기획서.html` 4칸.
- **안 한 것**: 폰 실기기 확인 · 능력치를 입은 상태의 승률 · 과금 성장 속도 다시 재기 · 21 스테이지부터 측정 · 새 AAB (지난 AAB 는 2번 1.0.2, 오늘 변경은 안 들어감 — 구울지는 사용자가 정함).
- **재개 첫 순서**: ① `git status -sb` 와 다른 세션 확인 ② 위 세 문서를 `PYTHONUTF8=1 python tools/todo_checks.py <문서>` 로 읽어 반영 (비어 있으면 "세 문서 보셨나요?" 하고 물음) ③ 추천 = 직접 플레이 의견 → 밸런스 손보기 → 새 AAB 여부 결정 ④ 클라우드 저장(C-4, 사용자 Play 게임즈 설정) → 결제(C-5).
- 커밋 안 된 것(제 것 아님): CLAUDE.md 협업 규칙 · [Antigravity] 메모 · GEMINI.md · 옮겨진 옛 보고서 등 Antigravity · 사용자 파일.

## ▶ 재개 메모 [Claude] (2026-12-01 저녁 — 인앱 2차(의견 7개) 옮김 · 외형/탈것 능력치 대조)
- 요청 = "외형 탈것 능력치 기획서 적용" (다른 세션 bin-2b 가 4c2d4a8 에서 이미 넣음 → 표 44줄을 명세와 대조 = 모두 같음, 다시 안 함) + "인앱 2차도 이어서 옮겨줘" (앞 세션이 시험 뒤 멈춘 것을 지금 HEAD 위에 합침). 보고 = **`인앱_상품_적용_결과_2.html`** (키 earthdef-iap2-1201, 캡처 `캡쳐본 모음/인앱_상품_2/`) — 확인 칸 4개(i2-tabs · i2-icon · i2-free · i2-cloud).
- 바뀐 것: 상점 4칸(ShopTab.sub 0 패키지 · 1 장비 · 2 재화 · 3 다이아) · 무료 외형 Look 표 Free 칸(rain attend:7 · ladybug stage:10, 다이아로 안 팖 · 영구) = Store.ClaimFreeLook/FreeText · Lobby.Intro → ShowFreeLook([착용]/[나중에]) · 조각 아이콘 초록 퍼즐(`tools/shard_icon.py`, earth_export.py icon 을 다시 돌리면 덮임). 표 = `tools/iap1_tables.py`(FREE · STRINGS) · 보고서 `tools/report_iap2.py`.
- 시험: RunIap 50 · R10 35 · 기본 137 · 3차 107 · Closed 24 · Open 30 · MountFx 34 · Rework 53 · 9차 52 · 7차 24 · 확장 24 · 아트 4 = 574줄 오류 0 · 안드로이드 컴파일(실제 · 시험 광고) 성공. 폰에서는 아직 안 봄.
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 인앱_상품_적용_결과_2.html` · `운석_능력치_스토리_결과.html` · `외형_탈것_능력치_기획서.html` → 반영 ② 클라우드 저장(C-4, 사용자 Play 게임즈 설정) → 결제(C-5) ③ 아래 밸런스 메모.

## ▶ 재개 메모 [Claude] (밸런스 합격 반복 — 12-01 운석 개편 · 코스튬/탈것 능력치 · 스토리 67편 적용, 7/7)
- **12-01 저녁 사용자 요청 3가지 적용 · 커밋**: ① 운석 속도 0.5배 + 갈수록 쏟아짐 (Config Meteor_* · `Battle.PourStep/Pour/PourMul` · `EnemyRow.Falling` · `Enemy.pour` — 끄기 Meteor_Speed_Mul 1 · Meteor_Pour_Mul 1) ② 코스튬 26 · 탈것 16 능력치 (`tools/look_stats_tables.py` 가 `요청 사항/외형_탈것_능력치_적용명세.md` 의 파이썬 블록을 읽음) ③ 스토리 67편 349줄 (`tools/story46_apply.py` + 원본 `스토리_개정_1201.csv`). 보고 = **`운석_능력치_스토리_결과.html`**(키 earthdef-meteor-1201, `tools/report_meteor.py`) — 확인 칸 mt-feel · mt-scope · mt-extra · mt-bal · st-s5 · lk-play. 운석 뒤 다시 맞춘 값 = planet 1.45 · STAGE_X 1: 1.33 · Guardian_Max_Aff 1.12 (공식 18판 7/7, k50 2.88 로 빠듯). 시험 16종 670줄.
- **사용자 결정(12-01)**: "일단 이대로 확정 후, 직접 플레이를 해보고 나중에 수정할 것인지 결정 // 스토리 46편에 대한 대사는 gemini에서 요청" → 11차 확정(21 스테이지부터는 안 잼) · 사용자가 직접 플레이 · Claude 는 대사를 쓰지 않음. 전달 = **`요청 사항/스토리_46편_Gemini_요청서.md`**(`tools/story46_request.py`, 46편 + 어긋난 18편 + 정할 것 4가지). 돌아올 파일 = `요청 사항/스토리_46편_대사.csv` + `스토리_46편_적용명세.md`(마지막 줄 `<!-- 작성 완료 -->`).
- **사용자 지시(12-01)**: 4차 ~ 10차 명세가 들어올 때마다 묻지 말고 반영 → 시험 → 재측정 → 불합격이면 다음 차 Gemini 요청서 → 다음 명세 감시. **10차까지 재고도 불합격이 남으면 그때까지 자료로 Claude 가 값을 직접 바꿔 합격까지 마무리**(기준은 안 낮춤 · 바꾼 값 표로 · 새 씨앗으로 재현 확인). 합격하면 스토리 46편. **합격 전 AAB 굽지 말 것.** 감시는 세션이 끝나면 꺼짐 → 재개 때 다시 켜기.
- **11차(Claude 직접 조정, 사용자 허락)**: 공식 18판 7/7(St.1 16 · 11 · 1 · 0 · 섞어 11/11 · 안 고름 19/19 · k50 1.97/2.05 · A/B 12/12 · 시험 619줄) + 새 씨앗 54판(St.1 254판)도 모두 기준 안. 보고 = **`밸런스_11차_직접조정_결과.html`**(바꾼 값 전부). 표 = rework1130_tables.py R11 · STAGE_X · r_dmg/r_dmg2/r_up · planet 2.2 · jelly_king 1.3. **측정이 이제 같은 씨앗 = 같은 결과**(ReworkMeasure: b.enabled=false · captureDeltaTime · InitState) · `seed=3 probeN=18` = 공식 씨앗 한 번에 · RwOver(Card/Enemy/Stage/Turret). 10차까지 숫자는 옛 방법이라 그대로 비교 못 함.
- **10차**: 명세 3건 반영, 공식 5/7(St.6 섞어 8/18 · 탈것 시험 1줄 흔들림). 보고 = `밸런스_10차_보정_반영_결과.html`.
- **같은 날 다른 세션(bin-a9)이 인앱 상품을 원본에 커밋**(2106a91) — 표는 파일째 복사하지 말고 도구를 원본에서 돌릴 것.
- **9차**: 명세 전부 넣음(표 R9 · 추천 St.9 missile · St.10 bolt · `Lobby.EnemyTile` 약점 표시 = 스테이지 약점). 6/7 — 섞어 St.4 만 8/18. 72판 합: St.10 65%(풀림) · St.4 57% · St.9 54%(그대로) · St.1 카운터 89% · 섞어 64%. 진단: Stage 4 · 9 `Hp_Mul` x0.9 가 섞어 12~14 · 9~14. 측정 도구 `set=Stage.4.hp:0.9 · Enemy.<id>.hp/armor/speed/atk · Turret.<id>.cd`(RwOver). 시험 619줄. 보고 = `밸런스_9차_보정_반영_결과.html` · 전달 = `요청 사항/밸런스_10차_보정_Gemini_요청서.md`.
- **8차**: 명세 전부 넣음(표 R8 2줄 · `Battle.Affinity` = 스테이지 약점이 있으면 적 고유 약점은 안 먹음). 공식 18판 **7/7 합격**(St.1 14 · 14 · 2 · 1 · 섞어 11/11 · 안 고름 19/19 · k50 2.27/2.26 · A/B 12/12 · 시험 618줄). **새 씨앗 54판까지 합치면 St.10 섞어 27/72(38%) 미달** · St.4 51% · St.9 54% · St.1 아무거나 22% 경계 → 9차 요청서를 따로 씀. 8차 커밋이 합격판(돌아올 자리). 로비 [적 정보]의 적마다 약점 표시가 이제 스테이지 안에선 안 맞음(Gemini 에 물음). 보고 = `밸런스_8차_보정_반영_결과.html` · 전달 = `요청 사항/밸런스_9차_보정_Gemini_요청서.md`.
- **7차**: 명세 전부 넣음(표 R7 · 게임 코드 0줄 · St.15 추천에 drone). 통과 = **섞어 11/11** · k50 1.86/2.47배 · A/B 12/12 · 시험 617줄. 불합격 = St.1(카운터 16/18 · 섞어 10/18 = 한 판 모자람) · St.1 아무거나 5/18(한 판 넘음) · 안 고름 11(5) · 15(5). 54판 합 St.1 = 76 · 67 · 28 · 6%, St.11 안 고름 31%(확실), St.15 11%(우연). 보고 = `밸런스_7차_보정_반영_결과.html` · 전달 = `요청 사항/밸런스_8차_보정_Gemini_요청서.md`.
- **6차**: 명세 전부 넣음(표 R6 · `Gim_Split_Slow` 0.3 · St.1 남은 체력 기준 Gemini 가 25~90% 로). 통과 = St.1 아무거나/안 고름 · k50 2.17/2.18배 · A/B 12/12 · 시험 617줄. 불합격 = St.1(카운터 17/18 = 상한 한 판 넘음 · 섞어 12/18) · 섞어 7(6/18) · 안 고름 5(5) · 15(6). 진단: 안 고름 5 · 15 는 `Guardian_Min_Aff` 0.45 로만 풀림(0 · 1) · St.7 은 jelly_king 0.98 탓 추정. 보고 = `밸런스_6차_보정_반영_결과.html` · 전달 = `요청 사항/밸런스_7차_보정_Gemini_요청서.md`.
- **5차**: 명세 전부 넣음(표 R5 · 새 코드 `Battle.SplitSlowed` = 분열 증식 둔화 카운터, 끄기 `Gim_Split_Slow_Amp` 0 · Stage 5 만 sdrone). **St.1 남은 체력 기준을 Gemini 가 20~55% → 25~80% 로 바꿈**(report_bal.py HP1). 통과 = St.1 아무거나/안 고름 · k50 2.41/2.62배 · A/B 12/12 · 시험 617줄. 불합격 = St.1(카운터 14/18 체력 85% · 섞어 9/18) · 섞어 6(8/18) · 안 고름 4(5) · 5(8) · 15(5). 흔들림 큼(진단 씨앗에선 St.1 15 · 13). mecha_crab 은 41~60 보스이기도 함. 보고 = `밸런스_5차_보정_반영_결과.html` · 전달 = `요청 사항/밸런스_6차_보정_Gemini_요청서.md`.
- **4차(명세 = `요청 사항/밸런스_4차_보정_적용명세.md`)**: 전부 넣음(표 R4 · 게임 코드 0줄 · 측정 `RwPick` avoid = 대장 카피 카드도 피함, 예전 방식은 avoidold). 통과 = St.1 아무거나/안 고름 · k50 1.87/2.79배 · A/B 12/12 · 시험 15종 614줄. 불합격 = St.1(카운터 14/18 · 섞어 10/18, 이긴 판 체력 75 · 70%) · 섞어 4(8/18) · 5(3/18) · 안 고름 5 · 7 · 11 · 17 · 18. 보고 = `밸런스_4차_보정_반영_결과.html` · 전달 = `요청 사항/밸런스_5차_보정_Gemini_요청서.md`.
- 도구: `tools/report_bal.py N "<시험 한 줄>" [진단.md]` (차수 공용 보고서 + N+1차 요청서) · 자료 `Earth_Defence/Logs/Bal/rework_vN_{3000,5000,7000} · turret_vN · feature_vN · rework_vN_r_*`(진단) · 시험 검사 줄은 이제 표 값을 읽어 비교(명세 값은 RwTurret · RwConfig · RwCard 줄만 고치면 됨).
- 주의: 시험용 복사본은 xlsx 가 csv 를 다시 만들므로 **xlsx 도 같이 복사**(csv 만 복사했다가 3차 값으로 진단을 재고 버림).
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 운석_능력치_스토리_결과.html` → 반영 ② 플레이 의견 → 값 조정(rework1130_tables.py RM · R11 · STAGE_X, 측정 `seed=3 probeN=18`) ③ (인앱 2차는 12-01 저녁 커밋함 — 위 메모) ④ 21 스테이지부터 측정 · AAB 는 사용자가 정하면.

## ▶ 재개 메모 [Claude] (2026-12-01 오후 — 인앱 상품 1단계 적용)
- 요청 = "인앱 상품 적용해줘" = `인앱_상품_기획서.html` (Antigravity v1.1) 1단계: 원화 15종 + 외형 다이아 가격표. 보고 = **`인앱_상품_적용_결과.html`** (키 earthdef-iap1-1201, 캡처 `캡쳐본 모음/인앱_상품/`, Play Console 15종 [복사] 표 포함) — 확인 칸 7개(ip-look · ip-cosstat · ip-free · ip-cloud · ip-miss · ip-icon · ip-balance). `남은_작업.html` C-5 상품 표도 15개로 고침.
- 표 = `tools/iap1_tables.py` (Shop.xlsx Product 시트 주인 — 새 칸 Group · Icon · Limit · Rewards · Daily_Rewards · Desc / Skin · Frame · Look 가격 / Config Boost_Patrol_Mul · Boost_Patrol_Hours · Boost_Stamina / String 17) → `TableConverter.RunBatch`. 보고서 = `tools/report_iap1.py <캡처 폴더> "<시험>"`.
- 코드: Tables.ProductRow(rewards · daily · limit) · Store(GiveOne · SoldOut · WeekCount · PassUntil/PassDue/ClaimPasses · LastGot · Grant) · SaveData.PatrolMaxSec/PatrolGold(방위 특권은 켜져 있던 만큼 2배) · Meta.StaminaMax · Lobby.Intro(출석 뒤 패스 자동 받기) · ShopTab.ProductCard. 구매 기록 = iapOnce "once: · week: · month: · pass: · passday: · goldboost:" (세이브 판 그대로).
- 해석(보고 첫머리): 30일 상품 = 산 날 포함 딱 30번, 접속 안 한 날은 사라짐 · 주 = 월요일 · 순찰 2배는 골드 주머니에 안 걸림 · 광고 제거 되살리기 땐 다이아 안 줌 · 터렛 조각 든 상품에도 [확률]. 안 넣음: 2단계 · 코스튬/탈것 능력치 · 무료 체험(노란 우비 · 무당벌레).
- 폰 결제는 아직 꺼짐(라이선스 키 없음) — 실제 결제 시험 못 함. 추천 = 클라우드 저장(C-4) 먼저, 그다음 결제(C-5).
- 시험: 새 `PlayTest.RunIap`(Editor/PlayTestIap.cs) 44 · 기본 137 · 3차 107 · Closed 24 · R10 33 · Open 30 · 7차 24 · 리밸런싱 49 = 448줄 오류 0 · 안드로이드 컴파일(실제 · 시험 광고) 성공.
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 인앱_상품_적용_결과.html` ② 라이선스 키가 오면 IapTools.SetKeyFromFileBatch → 시험 결제 ③ 밸런스 메모 순서.

## ▶ 재개 메모 [Claude] (2026-12-01 새벽 — 밸런스 3차 보정 반영 · 다시 측정 = 7개 중 2개 통과 · 4차 명세 기다림)
- 요청 = `요청 사항/밸런스_3차_보정_적용명세.md` (사용자 "Gemini 가 3차 문서를 넣으면 이어서 작업"). 보고 = **`밸런스_3차_보정_반영_결과.html`** (키 earthdef-bal3-result-1201, 결정 b3r-next 대기) · Gemini 전달 = **`요청 사항/밸런스_4차_보정_Gemini_요청서.md`** (둘 다 `tools/report_rework3.py "<시험>"` 이 만듦).
- **결과**: 명세 전부 넣음 · 시험 15종 614줄 오류 0. 통과 = k50 격차(5.00 → 2.06배) · 자동 시험. 불합격 = 스테이지 1(카운터 5/18 · 섞어 2/18 · 안 고름 12/18) · 섞어 50% 미달 5 · 6 (나머지 9/11 통과) · 안 고름 22% 넘음 10곳 · A/B 레이저 포 · 불바퀴. 값은 임의로 안 바꿈. **AAB 굽지 말 것 · 스토리 46편은 합격 뒤.**
- 진단: 유성 폭격은 하나씩 되돌려도 안 풀리고 대장 카피 상한(Guardian_Max_Aff)을 끌 때만 대체로 올라감. 1 · 6 은 늘 안 고름 > 카운터.
- 코드: Battle.Affinity(t, e) 상한 · Combat.Hit(보호막 파쇄 +35% · 불 폭발 화상) · TurretUnit.MissileHit 충격파. 끄기: Guardian_Max_Aff 0 · Bolt_Shield_Bonus 0. 표 = rework1130_tables.py R3. 명세 밖에서 맞춘 글자 3곳(불바퀴 45번 · 코일 세 번 · 유성 폭격 7배).
- **사용자 12-01: "4차도 들어오면 이어서 + 모든 판정이 합격될 때까지 계속"** → 4차 · 5차 … 명세가 들어올 때마다 묻지 말고 반영 → 시험 → 재측정 → 불합격이면 다음 차 Gemini 요청서 → 다음 명세 감시 (감시는 세션이 끝나면 꺼짐 → 재개 때 다시 켜기). 값은 Gemini 명세대로만 — **단, 10차까지 반영 · 측정하고도 불합격이 남으면 그때까지의 측정 자료로 Claude 가 값을 직접 바꿔 합격까지 마무리 (사용자 12-01 허락)**. 그 뒤 스토리 46편.
- **재개 첫 순서**: ① `요청 사항/밸런스_4차_보정_적용명세.md` (마지막 줄 `<!-- 작성 완료 -->`) 있으면 같은 방식으로 반영 · 측정(pols 4종 x 씨앗 3000/5000/7000) ② 없으면 `PYTHONUTF8=1 python tools/todo_checks.py 밸런스_3차_보정_반영_결과.html` 의 b3r-next 대로 ③ 합격/확정이면 스토리 46편.

## ▶ 재개 메모 [Claude] (2026-11-30 밤 3 — 밸런스 2차 보정 반영 · 다시 측정 = 불합격 · 3차 명세 기다림)
- 요청 = `요청 사항/밸런스_2차_보정_적용명세.md` 반영 · mode=rework · 터렛 재측정 (스토리 46편은 합격 뒤) + "Gemini 에 보낼 문서 → Gemini 가 3차 문서를 넣으면 이어서 작업". 보고 = **`밸런스_2차_보정_반영_결과.html`** (키 earthdef-bal2-result-1130) · Gemini 전달 = **`요청 사항/밸런스_3차_보정_Gemini_요청서.md`** (`tools/bal3_handoff.py`).
- **결과: 명세는 전부 넣음 · 시험 15종 611줄 오류 0 · 합격 기준은 불합격** — 카운터 50% 미달 2 · 4 · 5 · 9 · 10 · 14 · 20, 스테이지 1 은 너무 쉬움(15/16 · 체력 84%), k50 격차 5.0배. 값은 임의로 안 바꿈. **이 상태로 AAB 굽지 말 것.**
- 진단(게임에 안 넣음): 일반 적 + 보스 체력 x0.7 로도 2 · 4 · 9 그대로 · 2 는 다른 터렛도 3기까지 놓으면(섞어) 0/18 → 5/12 · 폭발까지 화상(D)도 효과 없음.
- 코드: Battle.Affinity(t, e) 하한 · Combat.Hit/OnHit(기본 화상 · 보호막 즉파쇄 · 코일 장갑 약화) · Enemy.Burn/WeakenArmor · Guardian_Burn_Time. 끄기: Guardian_Min_Aff 0 · Fire_Base_Burn_Sec 0 · Bolt_Break_Shield 0(새 스위치) · Armor_Weaken_Sec 0. 표 = `tools/rework1130_tables.py`(1차와 한 표, 2차 줄은 R2). 해석: 번개는 보호막을 먼저 깨고 피해가 그대로 들어감.
- 측정 도구: args `pols=counter,random,avoid,mixed` · `lines=A,B`(k50 B 줄) · 결과에 first(첫 레벨업) · gshare · deck. 보고서 `tools/report_rework2.py "<시험>"`.
- 방식: 원본과 부딪치지 않게 스크래치 복사본(git archive HEAD + Library robocopy, productName 바꿔 세이브 따로)에서 고치고 시험한 뒤 옮김. 같은 폴더에서 다른 Claude 세션이 아트 v2 를 반영 중이었음. Git Bash 에서 `sed -i` 는 CRLF 를 LF 로 바꿈 → 파이썬으로.
- **재개 첫 순서**: ① `요청 사항/밸런스_3차_보정_적용명세.md` 가 있고 마지막 줄이 `<!-- 작성 완료 -->` 면 → rework1130_tables.py 값을 고쳐 다시 돌림 + `TableConverter.RunBatch` + 코드 + RunRework 검사 줄 → mode=rework(씨앗 3000 · 5000 · 7000) + 터렛/k50 → 보고 ② 의견 `PYTHONUTF8=1 python tools/todo_checks.py 밸런스_2차_보정_반영_결과.html` ③ 합격하면 스토리 46편.

## ▶ 재개 메모 [Claude] (2026-11-30 밤 2 — 아트 퀄업 v2 91장 반영)
- 요청 = "이미지 퀄업 관련 md문서 만들었어 내용 확인 후 게임에 적용해줘" = `요청 사항/아트_퀄업_v2_통합_적용명세.md` (Antigravity). 보고 = **`아트_퀄업_v2_반영_결과.html`** (키 earthdef-art2-1130, 전·뒤 `캡쳐본 모음/아트_퀄업_v2/`) — 확인 칸 6개(a2-planet · a2-body · a2-glow · a2-field · a2-look · a2-store).
- 반영: Icon 44 + framed 7 · Bg 16 · Fx 12 · Enemy 12 = 91장 1:1 교체 (코드 0줄 · .meta 그대로 · **UI_v2 25장은 안 넣음** = v1 유지 확정). **earth_export.py 다시 돌리면 옛 그림으로 덮임.**
- 찾은 것(안 고침, 그림은 Gemini): 떠돌이 행성 고리가 입을 가림 · 보스 몸이 조금 작아짐(맞는 범위는 예전) · 일부 아이콘 뒤 빛이 고른 원판 · field 물결선은 늘어나면 깨질 수 있음(지금 안 쓰임).
- 시험: 새 `PlayTest.RunArt`(Editor/PlayTestArt.cs, 크기 4줄 + 34장면 촬영) · 명세 7종 + 9차 · 시험장 · 3차 · Closed 오류 0. 보고서 = `tools/report_art.py <전 폴더> "<시험 한 줄>"`.
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 아트_퀄업_v2_반영_결과.html` ② 아래 밸런스 메모 rw-next 결정 ③ 스토어 스크린샷은 이 그림이 든 빌드가 나갈 때 다시.

## ▶ 재개 메모 [Claude] (2026-11-30 밤 — 밸런스 리밸런싱 명세 반영 · 실측 불합격)
- 요청 = "밸런스 검증 문서 올렸어 이거 참고해서 데이터 수정해줘" = `밸런스_검증_및_리밸런싱_기획명세.html` (Antigravity, 키 earthdef-bal-rework-1130, 결정: 방안 B · 추천대로 · 제안대로 · 채택 · 채택). 보고 = **`밸런스_리밸런싱_반영_결과.html`** (키 earthdef-rework2-1130, 캡처 `캡쳐본 모음/리밸런싱_1130/`) — 확인 칸 5개(rw-next · rw-story · rw-burn · rw-ui · rw-interp).
- **명세 값 그대로 넣었고, 그대로는 스테이지 2~5 · 8~10 · 12~15 · 18~20 을 카운터로도 못 깸 (대부분 18~35초 패배)** — 원인: 판 시작은 대장 카피 혼자(초당 70% x 비약점 0.65)인데 일반 적 체력이 너무 큼. 값은 임의로 안 바꿈 → 사용자 결정(rw-next: ① Gemini 2차 명세 추천 ② 임시 가정 B ③ 되돌리기) 대기. **이 상태로 AAB 굽지 말 것.**
- 표 = `tools/rework1130_tables.py` (Turret · Turret_Level · Card · Config · Enemy 새 칸 Trait · Stage 새 칸 Resist/Gimmick/Gimmick_Desc/Counter · String). 이 뒤로 balance2_apply · expansion_tables · balance2_tables · card6_tables 를 다시 돌리면 되돌아감. `fix9_tables.upsert` 가 빈 칸을 못 덮던 결함 고침(카드 숨은 수치의 원인).
- 코드: 새 `Game/Gimmick.cs` (Battle.Gim · Affinity · GimAmp · EliteTimes · SplitKill · FirstWeak / Enemy partial 재생 · 보호막 · 점멸 · 회피 · 돌진 · 정찰선 · 서리) · Run.MetaMul(Dmg_Bracket) · Run.EnsureCounter · TeslaBolt 과부하 · Lobby.RefreshDungeon(스테이지 칸 +124/180) · BattleUI 기믹 1줄/일시정지/왕관 3 · 무료 새로고침. 끄기 스위치: Gimmick_On 0 · Dmg_Bracket 0 · First_Weak_Card 0 · Refresh_Free 0 · Non_Weak_Mul 1.
- 측정: `mode=rework` (Editor/PlayTestRework.cs ReworkMeasure — args.txt probe=스테이지들 · probeN · set=Config 덮어쓰기, 20스테이지 6판씩 약 1~2분) → Logs/Bal/rework_<label>.json · 터렛 측정에 장면 one(허수아비 하나) 추가. 보고서 = `tools/report_rework.py "<시험 한 줄>"`.
- 찾은 것(안 고침): Config Burn_Time 을 버닝(8초)과 적 화상이 같이 씀 · 스토리 46편이 옛 약점을 말함.
- 시험: 새 `PlayTest.RunRework` 34 · 기본 · 카드 6축 · R12 · 시험장 · 발사체 · 확장 · 3차 · 9 · 10 · 11 · Open · Closed · MountFx 오류 0 (옛 값 검사 줄은 새 명세로).
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 밸런스_리밸런싱_반영_결과.html` → rw-next 대로 ② 2차 명세가 오면 rework1130_tables.py 값을 고쳐 다시 돌림 + 표 변환(TableConverter.RunBatch) + mode=rework 다시 측정 ③ 아래 메모 순서.

## ▶ 재개 메모 [Claude] (2026-11-30 — 발사체 v2 16종 반영)
- 요청 = 아래 [Antigravity] 메모 + `요청 사항/발사체_v2/README_ClaudeCode_적용명세.md` 대로 반영 · 시험 · 캡처. 보고 = **`발사체_v2_반영_결과.html`** (키 earthdef-proj2-1130, 전·뒤 캡처 `캡쳐본 모음/발사체_v2/`) — 확인 칸 5개(p2-look · p2-ap · p2-slime · p2-mirror · p2-vortex).
- 반영: `Art/Fx/` 교체 13 + 새 3 (cannonball_ap · slime_pool · mirror_drone) · 코드 4곳 명세대로 (Art.ShotPivot · Attacks ShotColor/exhaust · TurretUnit 철갑 그림 · Attacks29 점액/거울 · Attacks2 소용돌이 덧칠 뺌).
- 판단(보고 첫머리): 점액 범위 고리 옅게(0.25) 남김 · 거울 드론은 바로 세워 ±12° (예전 45° 마름모 — 요청 밖) · 철갑 포탄 1.15배.
- 시험: 새 `PlayTest.RunProj`(Editor/PlayTestProj.cs, 그림 16종 크기 · 피벗 · 덧칠 없음 + 4장면 촬영 pv2_*) 6 · 기본 137 · 카드 6축 48 · R12 38 · 시험장 23 오류 0. 그림 넣기 전에 먼저 돌려 새 검사 실패(9개) 확인 · 전 캡처 = 세션 스크래치 proj_before. 보고서 = `tools/report_proj2.py <전 폴더> "<시험 한 줄>"`.
- 커밋 안 한 것: Antigravity 메모 · `요청 사항/발사체_v2/` · `타워_발사체_리소스_정리.html` 등 Antigravity 파일.
- 상태(11-30 마무리): 커밋 b1f7570 + 이 메모 · **push 는 사용자 몫** (`! git push`) · Unity 닫힘 · 하다 만 작업 없음.
- **재개 첫 순서**: ① 보고서 의견 `PYTHONUTF8=1 python tools/todo_checks.py 발사체_v2_반영_결과.html` · `강화카드_6축_반영_결과.html` → 반영 (그림 수정은 Gemini 몫, 오면 넣고 RunProj 로 전·뒤 촬영) ② 카드가 바뀐 뒤 밸런스 다시 재기 — Gemini 가 정하면 측정만 (`bash tools/bal_run.sh`, 씨앗 2개 이상) ③ 비축 6종 카드 72장은 검토 끝나면 card6_tables.py 방식으로 ④ 11-21 메모의 비공개 테스트 순서 (3번 AAB 이후 변경 = 업데이트로).
- 주의(11-30): 파이썬으로 같은 파일을 `open(p,"wb").write(f(open(p,"rb").read()))` 처럼 한 줄에 읽고 쓰면 쓰기 열기가 먼저 파일을 비움 → 작업본 CLAUDE.md 를 비웠다가 이 대화에 남은 원문으로 되살림. 읽기 · 쓰기는 따로.

## ▶ 재개 메모 [Claude] (2026-11-29 밤 2 — 터렛 시험장: 강화 고르기 · 메뉴 접기)
- 요청 = "테스트씬에서 타워 배치 후 클릭해서 강화 선택 + 상단 메뉴를 접어 적을 넓게". 씬 `Assets/Scenes/TurretLab.unity` (메뉴 지구 방위대 › 터렛 시험장 열기).
- 놓인 터렛(대장 카피 포함)이나 이름표를 누르면 **강화 고르기 창** `UI/LabCards.cs` — 일반 [-][+] · 돌파 A/B · 연계(그 줄 돌파가 있어야) · 콤보(짝 없이도) · 카드 없음 · 모두 최대 · 빼기. 규칙 = `Lab.Toggle / Lab.Retier` (돌파를 빼면 그 줄 연계도 빠짐, 단계 = 1 + 돌파 수). 예전 "이름표 누르면 빼기"는 창 안 [빼기]로 옮김.
- **[메뉴 접기]** = 위 판 · 터렛 판을 숨기고 얇은 띠(속도 · 적 · 메뉴 펴기, 누를 때마다 다음)만 · Hud_H = Config `Lab_Hud_H_Fold` 140 → 적이 화면 위(약 10.6)부터 나옴 · `World.RefreshTop()`.
- 함께 고친 것: 터렛 17종이라 터렛 판 셋째 줄이 판 밖으로 넘치고 안내 글이 겹치던 것 → 판 높이를 줄 수에 맞춤 (펼친 Hud_H 도 그만큼). 광자 거울은 카드를 빼면 개수가 줄어듦.
- 글자 · Config = `tools/lab_tables.py`. 시험 RunLab 13 → 21줄 오류 0 (시험이 TurretLab.unity 를 다시 저장 → 되돌림).

## ▶ 재개 메모 [Claude] (2026-11-29 밤 — 터렛 강화 카드 6축 · 오픈 12종 144장)
- 요청 = "터렛 강화카드_6축_선정안 보고 정식 오픈 12종 일반 강화 · 돌파 · 연계 적용" (Antigravity 확정안 `터렛_강화카드_6축_선정안.html`, 키 earthdef-card-6axis-1128). 보고 = **`강화카드_6축_반영_결과.html`** (키 earthdef-card6-1129, 캡처 `캡쳐본 모음/강화카드_6축/`) — 확인 칸 7개(c6-play · c6-drone · c6-bolt · c6-interp · c6-art · c6-balance · c6-reserve).
- 표 = `tools/card6_tables.py` (CARDS 144 · CONFIG 61 · 옛 카드 32장 지움 · 콤보 cb_* 는 그대로) → Unity `TableConverter.RunBatch`. 보고서 = `tools/report_card6.py "<시험 한 줄>"` (표 도구를 그대로 읽음).
- 기본 개편: 끈끈이 드론 = 원형 점액 `SlimePool` (Game/Attacks29.cs · Config Drone_Slime 1, 0 = 예전 감속선 · 기본 피해는 예전대로 Drone_Slime_Base_Dmg 1) · 벼락탑 = 단발 강타 `Strike.single` (Bolt_Single 1 · 한 번 = Rate x Bolt_Strike_Mul 5).
- 새 기믹 코드: TurretUnit(샷건 · 거점 · 꼬치구이 · 비상 출격 · 거울 유지 · 집중 유도탄 lockT · 구리선 · 볼링 · 영거리 · 철갑 · 작은 소용돌이 · 체인 확장 · 보조 번개 · 이중/추가 낙뢰 · 아크) · Attacks(Beam 한 방향 휘두르기 · 피니시 · 거울 산란 / Strike 단발 · 추격 · 구리선 / Bee 말벌 · 페로몬) · Attacks2(FocusBeam 밧줄 · 멜트다운 · 연결 빔 · 원형 공간 / Vortex 압착 · 텔레포트 / FireWheel 반사 가속 · 타이어) · Combat(boss_dmg · hp_hi_dmg · shred · armor_strip · sting · explode_mul · 구리선) · Enemy(shred · armorOff · HoldSlow · Respawn · 페로몬).
- 해석(보고 첫머리): 폭발탄 1.5배 = 총알 피해 · 방어력 감소 = 받는 피해 증가 · 보호막 분쇄 = 장갑만 · 구리선 = 가장 가까운 1기 · 집중 유도탄 x1.3 · 원형 공간 20→40% · 거울은 레이저와 목표 사이 · 비축 6종 안 넣음 · 새 그림 없음 · 밸런스 안 잼.
- 시험: 새 `PlayTest.RunCard6`(Editor/PlayTestCard6.cs) 48 · 기본 137 · R12 38 · 시험장 13 · 3차 107 오류 0. 기본 "3분 30초 보스"는 보스가 나온 직후에 보게 고침. **시험 도는 중 .cs 를 고치면 다시 읽기로 시험이 깨짐(이번에도 시험장 시험이 한 번 깨짐) — 기다릴 땐 손대지 말 것.** 시험장 시험이 TurretLab.unity 를 다시 저장 → 되돌림.
- 커밋 안 한 것(다른 작업): CLAUDE.md 협업 규칙 칸 · GEMINI.md · Antigravity 문서들(선정안 · 아이디어 · 오픈 스펙 · 몬스터 · 돌파 연계 제작조건 등) · `완료 사항 모음_HTML/` 이동분.
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 강화카드_6축_반영_결과.html` → 반영 ② 밸런스 다시 재기는 Gemini 가 정하면 측정만 ③ 아래 탈것 메모 순서.

## ▶ 재개 메모 [Claude] (2026-11-29 — 탈것 이동 효과 오픈 9종)
- 요청 = "탈것_이동효과_기획서 보고 적용" (Antigravity 기획서, 결정 키 earthdef-mountfx-1129: 안 B · 오픈 9종부터 · 전투 + 로비 + 미리 보기 공회전 · 전투 65% · 디테일은 나중). 보고 = **`탈것_이동효과_결과.html`** (키 earthdef-mountfx2-1129, GIF · 캡처 `캡쳐본 모음/탈것_이동효과/`) — 확인 칸 6개(mf-play · mf-legs · mf-flame · mf-ring · mf-tap · mf-next).
- 구조: Look 표 Mount `Move_Fx`(quad · short_quad · bug · jet · star · broom · boat · swim · steam, 비축 7종은 빈 칸 = 예전 그대로) · `Game/LookRig.cs` MountRig = 루트(늘 수평, LateUpdate 에서도) → Visual → Hinge_<조각> · 효과 `Fx.Mount`(순서 3) · LookView 조각 겹치기 + `LookAnim`(미리 보기만, anim=true 는 GearTab · ShopTab Preview) · Config Mount_Move_Fx · Mount_Fx_Scale · Mount_Tilt_Max · Mount_Fx_Battle 0.65 · Mount_Move_Ref_Battle 3 · _Lobby 0.8.
- 그림: `tools/look_art.py` SPLIT(유니콘 · 코기 · 무당벌레 다리 4장씩 · 서프보드 불꽃 fx · 해마 fin) · ANCHORS → `export` 가 `Resources/Art/Char/mount_parts.txt` 도 씀 (PowerShell). 표 = `tools/mountfx_tables.py` · GIF = `tools/mountfx_gif.py`.
- 해석(보고 첫머리): 다리 2장 → 4장 · 서프보드 서 있을 때 불꽃 절반 길이 · 오리 보트 링 → 물보라 · 미리 보기 동물 앞발 톡(요청 밖) · 기획서에 없는 숫자는 처음 값(Gemini 검토용 표).
- 고친 결함: 전투 이동 중 탈것이 한 프레임씩 몸 기울기를 따라 ~1° 기울던 것 → MountRig.LateUpdate.
- 시험: 새 `PlayTest.RunMountFx`(Editor/PlayTestMountFx.cs) 34 · R10 · 기본 137 · Closed 24 오류 0. 에디터 폴더 MonoBehaviour 는 AddComponent 안 됨 → 프레임 끝 측정은 PlayTestRunner.LateUpdate(DefaultExecutionOrder 32000).
- 커밋 882d741 + 이 메모 · **push 는 사용자 몫** · Unity 닫힘. 커밋 안 한 것(다른 작업): CLAUDE.md 협업 규칙 칸 · GEMINI.md · `탈것_이동효과_기획서.*` 등 Antigravity 문서들 · 타워 문서 이동.
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 탈것_이동효과_결과.html` → 반영 ② 비축 7종(3단계)은 업데이트로 열 때 ③ 11-22 메모의 순서.

## ▶ 재개 메모 (2026-11-22 마무리 — 타워 전체 정리 반영)
- 요청 = "타워_전체_정리.html 보고 게임 내 반영" (원본 `타워 추가 컨셉.xlsx` + 문서 ✎ 의견 6개, 키 earthdef-towers-1120). 보고 = **`타워_반영_결과.html`** (키 earthdef-tower12-1122, 캡처 `캡쳐본 모음/타워_반영_1122/`) — 확인 칸 7개(t-drone · t-rail · t-dome · t-crit · t-focus · t-play · t-balance).
- 바뀐 것: 해금 5/10/15/20 · 멀티샷 → "한 발 더"(followup · followup_mul, TurretUnit.Queue/PendStep) · 드론 감속선(Field line · Drone_Line_*) · 레이저 펄스 둔화 · 번개 확장 다시 치기(recast_prob) · 집중 빔 처치까지(Focus_Hold*) · 코일 기본 1번 + 튕김 70% · 신속 바퀴 · 밀집 군집 작은 벌 · 의견 6개(Resist 0.5 · 대장 카피 10%/0.3초/탄속 20/Lv45 0.15 · 치명 사격 · 폭발탄 5% · 관통포 관통 3 · tc_rail_star → cd_sec · 돔 빙결 보스 포함 2초 + 취약 30% + 한 판 1번).
- 새 타워 6종 (Kind boomerang · frost · flame · saw · meteor · prism): `Game/Attacks12.cs`(Boomerang · Frost.Blast · SawBlade · MeteorFall · MeteorVolley · DelayBlast) · `Game/Battle12.cs`(증폭탑 버프 PrismPulse · BuffCdPct · BuffCrit · 표식 markUntil) · 필살기 6 = TurretUnit.CastUlt. 카드 90 · 스킨 6 · 회로 18. Turret_Soon 시트 비움.
- 도구: 표 `tools/fix12_tables.py`(Id 기준 덮어씀) · 효과 그림 `tools/fix12_art.py`(PowerShell) · 스킨 그림 `tools/skin_preview.py`.
- 시험: 새 `PlayTest.RunR12`(Editor/PlayTest12.cs) 38 · 기본 137 · 시험장 13 · 3차 107 · 7차 24 · 8차 28 · 9차 52 · 10 33 · 11 11 · 확장 22 · Closed 24 — 오류 0. (3차 "월 1회 패키지"는 11-21 결제 규칙 바뀐 뒤 옛 검사였던 것 고침)
- 해석(보고 첫머리): 감속선 기본 피해 남김(Drone_Line_Base_Dmg 0 = 엑셀대로) · 관통 3 = 최대 4마리 · 돔 취약 +30% 는 제가 정한 숫자 · 치명 사격 +30% · 집중 빔 최대 8초 · 히든 타워 8종은 안 넣음 · 밸런스 안 잼.
- 커밋 안 한 것(다른 작업): `장비_회로_*.html` · Icon/chip·g_* 그림 변경 · `타워 추가 컨셉.xlsx` · `타워_전체_정리.html`.
- 상태(마무리): 커밋 a8138b6 + 이 메모 · **push 는 사용자 몫** (`! git push`, 11-21 치트 커밋 포함) · Unity 닫힘 · 하다 만 작업 없음.
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 타워_반영_결과.html` → 반영 ② 밸런스 다시 재기(새 타워 · 대장 카피 약해짐) ③ 아래 11-21 마무리 메모의 비공개 테스트 순서 (2번 AAB 에는 이번 변경이 없음 — 업데이트로 3번).

## ▶ 재개 메모 (2026-11-21 마무리 — 비공개 테스트 B 단계 진행 중)
- **남은 일 = `남은_작업.html` 하나** (키 earthdef-todo-1121 · `PYTHONUTF8=1 python tools/todo_checks.py 남은_작업.html`). 끝난 문서는 모두 `완료 사항 모음_HTML/`.
- **비공개 테스트 진행 (사용자, Play Console = Cachisi 계정 `/u/1/`, 앱 id 4974878942316119318)**:
  - A 끝: AdMob 앱 ~4098932532 · 보상형 reward_main /1611780664 · 테스트 기기 등록 · 대행업체 = 예전 업체 그대로 · Play Console 앱 만들기(패키지 com.zkfpf.earthdefence).
  - B-1 앱 콘텐츠: 광고 · 개인정보처리방침 조치됨, 나머지 진행 중 (데이터 보안은 2단계 일부 임시 저장 상태 — 제가 화면을 읽다 [다음]을 눌러 생겼을 수 있음, 값은 맞음). 답 = `스토어 등록/앱_콘텐츠_답안.html` (11-21 실제 화면으로 고침: "로그인 세부정보" = 아니요 · 판매자 상태 예 + 서비스 약관 URL 선택 · 데이터 보안 5단계 5유형 · 진단 추가).
  - B-2 스토어 등록 = `스토어 등록/스토어_등록정보.html` + 스크린샷 8 · 그래픽 이미지 · 아이콘 (촬영 `PlayTest.RunStore` → `tools/store_graphics.py`).
  - B-3 내부 테스트: **1번(1.0.1) 올림 19:44** (테스터 목록 "결제테스트" = zkfpf1 체크됨 · 참여 링크 https://play.google.com/apps/internaltest/4701111733734787038 — zkfpf1 은 "You're a tester", 19:53 엔 스토어 아직 "찾을 수 없음" = 퍼지는 중). Play 경고 "필수 하드웨어 기능 screen.portrait" → **2번 AAB `earthdefence-1.0.2-2.aab` (코드 2) 구움 · 점검 통과 — 사용자가 내부 테스트에 새로 올릴 차례**, 비공개(B-5)도 2번.
  - 개인정보처리방침 배포 끝: https://survival-ranking.jeongsan-license.workers.dev/earthdefence-privacy (불도깨비 서버 D:\00 Survival\server, Version 9a1894eb, 그 저장소 커밋 d71285b — kachigun-privacy.html 의 남의 변경은 커밋 안 함).
- **오늘 게임에 넣은 것**: 코스튬 27 · 탈것 16 · 새 적 16(챕터 보스 4) · 챕터 하늘 · 곧 열리는 터렛 6(그림만) · 대장 카피 좌우 이동 · 버닝 · 얼음 파동 · 속도 x0.5~x2 · 스토리 개편안(102편 · 엔딩) · 실제 AdMob · 결제 코드(키 없음 = 꺼짐) · 업로드 키(`키 보관/`, 사용자 백업 필요) · 앱 아이콘 · AndroidManifestFix(portrait 선택사항) · 빌드 때만 앱 이름 "카피바라 지구를 지켜라".
- 시험: 기본 137 · 9차 52 · 10 31 · 확장(+스토리) 22 · R11 14 · Closed 17 · Store 촬영 — 오류 0 (기본 시험 "스테이지 1 보상" 가끔 실패 원인 = 골드를 보스 빨리 감기 뒤에 잼 → 고침).
- 상태: 커밋 74ccd2c + 이 메모 · **push 는 사용자** · Unity 닫힘 · 하다 만 작업 없음.
- **재개 첫 순서**: ① 사용자에게 "내부 테스트에 2번 올렸는지 · 폰에 앱이 보이는지 · 경고가 사라졌는지" 묻고 필요하면 Chrome 으로 확인 ② B-1 남은 선언 · B-2 · B-4(비공개 트랙 · 대행 명단) · B-5(검토 전송 — [저장]만 말고 [전송]) Chrome 으로 같이 ③ `남은_작업.html` 결정 12개 ④ 10차 수정안(프리셋 이름 · 프리셋 회로 보기 · 초기화 · 스테이지 넘기기 치트 · 돔 안 온천 카피바라) → 테스트 중 업데이트 1번째.

## ▶ 재개 메모 (2026-11-21 오후 4 — AdMob 확인 · 1번 AAB · 스토리 개편안 · 문서 정리)
- **남은 일은 `남은_작업.html` 하나** (키 earthdef-todo-1121) — 비공개 테스트 A-4 · B · C · D 상세 + 결정 대기 12 + 다음 개발 순서. 끝난 문서는 모두 `완료 사항 모음_HTML/` (스토리_개편안 폴더 · 소리_검토 폴더 포함, 링크 ../ 고침 · 깨진 링크 0). 맨 위엔 남은_작업 · 히든_타워_기획서(아직 적용 안 함)만.
- AdMob(크롬 확인): 앱 ca-app-pub-5299482082775448~4098932532 · 보상형 reward_main …/1611780664 · 테스트 기기 "테스트 계정". 상태 "검토 필요 · 스토어 추가 필요"는 출시 전이라 정상 → 출시 뒤 [스토어 추가]. set_admob.py 로 넣음.
- **1번 AAB** = `Earth_Defence/Builds/earthdefence-1.0.1-1.aab` (코드 1, 아직 안 올림) — aab_check 모두 통과 · 홈 화면 이름은 빌드 때만 "카피바라 지구를 지켜라"(BuildAab.AppName, 에디터 제품 이름은 "!" 그대로 — 에디터 세이브 때문).
- 스토리 개편안 적용: Story.xlsx = `완료 사항 모음_HTML/스토리_개편안/Story_New.xlsx` (String_Add 시트 뺌) · who_ 보스 이름 4 · 엔딩(로비, best ≥ 100, 한 번) · **스토리 원본 = 완료 사항 모음_HTML/스토리_개편안/generate_story_data.py** (fix9_tables.py 는 --old-story 때만 옛 대사). 시험 RunExpand 에 스토리 4줄.
- **재개 첫 순서**: ① `python tools/todo_checks.py 남은_작업.html` ② 스토어 등록 자료 · 앱 콘텐츠 답안([복사] HTML) · 방침 파일(배포는 허락 뒤) ③ 사용자 A-4 · B 단계 (Chrome 으로 확인) ④ 10차 수정안.

## ▶ 재개 메모 (2026-11-21 오후 3 — 전투 요청 3개)
- 요청(대화) = ① 대장 카피 좌우 이동 ② 대장 카피 · 돔 특수 능력 단추 ③ 속도 x0.5 · x2. 보고 = `전투_요청_결과.html` (키 earthdef-battle11-1121, 캡처 `캡쳐본 모음/전투_요청_1121/`).
- ① Config Guardian_Fixed 0 (±Guardian_X_Max 1.5) ② `Game/BattleSkills.cs` (Battle 은 이제 partial): 버닝(UseBurn · BurnCdMul → TurretUnit · BurnDmgMul → Combat.Calc) · 얼음 파동(UseDome: Paralyze · 보스는 AddSlow · Combat.Raw %) · BattleUI SkillButton(왼쪽 · 오른쪽, 바깥 터렛 위 Skill_Btn_X/Y) · 아이콘 `tools/skill_icons.py` ③ BattleUI.ToggleSpeed 0.5/1/1.5/2 · Battle.LastSpeed. 표 = `tools/fix11_tables.py`.
- 시험: `PlayTest.RunR11`(Editor/PlayTest11.cs) 14 · 기본 137 x2 · 9차 · 10 · 확장 오류 0. 기본 시험 "스테이지 1 보상" 가끔 실패 원인 = 골드를 보스 빨리 감기 뒤에 재서 → 앞에서 재게 고침.

## ▶ 재개 메모 (2026-11-21 오후 2 — 콘텐츠 확장 그림 적용)
- 요청 = "콘텐츠 확장 제언서 보고 타워 몬스터 배경 이미지 추가해서 배치" + `콘텐츠_확장_제안서.html` 의견(몬스터 · 보스 이미지만 배치 · 하늘 그대로 · 바닥은 지구만 · 타워 이미지만). 보고 = `콘텐츠_확장_적용_결과.html` (키 earthdef-expand2-1121, 캡처 `캡쳐본 모음/콘텐츠_확장_적용/`).
- 새 적 16(기믹 없음, 비슷한 기존 적 능력치) · 스테이지 21~100 배치(원래 값 Stage *_Pre 칸, `tools/expansion_tables.py --revert`) · 챕터 하늘 Bg/sky_ch2~5 · 하늘 행성 Bg/planet_ch3~5 (World.SetChapter, Config Chapter_Bg · Chapter_Len) · 타워 6 = Turret_Soon 시트 → 터렛 탭 맨 아래만 (Turret_Soon_Show). 그림 = `tools/expansion_export.py`(PowerShell, 시안 도구 expansion_art.py 함수 씀).
- 시험 RunExpand 18 · 기본 137 오류 0. 커밋 d096a1a. 남은 확인: 스토리 s31 · s40 대사가 새 보스와 어긋남(x-story) · 도전 탭 무한 · 엘리트 군단은 예전 적 그대로.

## ▶ 재개 메모 (2026-11-21 오후 — 비공개 테스트 준비 · 광고 · 결제 · AAB 도구)
- 요청 = "비공개 테스트 진행할 수 있게 준비 — AdMob 붙이는 법부터 모두 상세하게" + "UI 다듬기 · 밸런스 · 상품 추가 · 타워 시스템 개선을 비공개 테스트 때 업데이트로 해도 되나" → 된다(구글 answer/14151465 · 9845334 11-21 다시 읽음, 문서 맨 위 "질문 답").
- 문서 = `비공개_테스트_준비.html` 11-21 판 (키 **earthdef-closed-1121**, 옛 판 = 세션 스크래치 비공개_테스트_준비_before_1121.html). 확인 칸: h-cheat · h-name(빌드 때만 느낌표 빼기 추천 — 체크되면 BuildAab/BuildApk Setup 에서 productName 바꾸고 되돌리기) · h-login · h-list · h-real · A-1 ~ D-2.
- 코드: `Core/AdService.cs`(Ads · AdIds · MainThread · AdMob — 카치건 것, 에디터 Draft) · `Core/Iap.cs`(Unity IAP 5.4.4, Store.Grant 로 지급, 주문 번호 iapOnce "order:…", 광고 제거 되살림) · Store.AccountOn(폰 = 가짜 로그인 · 클라우드 숨김, SimulateDevice) · Iap.SimulateNoStore · 패키지 com.google.ads.mobile 11.5.0(OpenUPM) · com.unity.purchasing 5.4.4 · Plugins/Android gradle 템플릿 · GoogleMobileAds/Resources 설정 · `UnityPurchasing/generated/GooglePlayTangle.cs` = 자리만(키 없음).
- 도구: Editor/BuildAab.cs(메뉴 지구 방위대 › AAB 빌드, 배치 `EarthDef.EditorTools.BuildAab.Build`) · IapTools.cs(결제 키 넣기 · `CompileAndroidBatch` · 점검) · AppIconSetup.cs · BuildApk 는 늘 EARTH_TEST_ADS(시험 광고) · `tools/aab_check.py [--prod]` · `tools/set_admob.py 앱ID 단위ID` · `tools/app_icon.py`(PowerShell) · `tools/closed1_tables.py`(String 11 · Config Cheat_On 1).
- 업로드 키 = `키 보관/upload.keystore` + `비번.txt`(git 밖, 출력 금지) · 별칭 earthdefence · SHA-1 99:DA:70:F9:F1:4D:AE:DC:83:6E:29:B9:02:38:D8:0D:46:FA:F0:E9 — 사용자 백업 필요.
- 시험: 새 `PlayTest.RunClosed`(Editor/PlayTestClosed.cs) 17줄 · 기본 137(첫 돌림 "스테이지 1 보상" 1번 실패 → 다시 통과) · 7차 24 오류 0 · 안드로이드 컴파일(실제 · 시험 광고) 통과.
- **재개 첫 순서**: ① A-1 AdMob 번호 받으면 `set_admob.py` → `BuildAab.Build`(버전 1.0.1 · 코드 1) → `aab_check` 모두 통과 ② 확인 칸 읽기(h-name 체크면 빌드 이름 처리) ③ 스토어 글 · 스크린샷 · 그래픽 이미지 · 앱 콘텐츠 답안 · 출시 노트([복사] HTML, `스토어 등록/`) · 방침 파일(배포는 허락 뒤) ④ 코스튬 추가 결과 · 10차 수정안(아래 메모).

## ▶ 재개 메모 (2026-11-21 — 코스튬 · 탈것 추가)
- 요청 = 대화 "이미지를 수정하고 몇 개 추가 — 요청 사항에 넣음" = `요청 사항/costume_zoom · mount_zoom · bonus_costumes · bonus_mounts.png` (look_art.py 의 시안 그림). 고친 그림은 이미 내보내져 있었음(다시 내보내도 같음). 시안 코스튬 8 · 탈것 6 을 look_art.py 에서 COSTUMES · MOUNTS 에 합침 → 코스튬 27 · 탈것 16 + 없음.
- 보고 = `코스튬_탈것_추가_결과.html` (키 earthdef-look2-1121). 시험 코스튬 33 · 기본 137 오류 0 (기본 "스테이지 1 보상"은 첫 돌림 1번 실패 → 다시 통과). 둥실 검사는 6번 재서 폭으로 고침.
- 커밋 cd8f445 · push 는 사용자 몫(ahead 2). 커밋 안 한 것: `10차 수정안.docx` · 루트 `look_sheet.jpg` · 타워/회로 정리 · 히든 타워 (다른 작업).
- **재개 첫 순서**: ① 추가 결과 의견 ② 10차 수정안 진행 여부 (추천 바로) ③ 능력치 · 얻는 법 결정.

## ▶ 재개 메모 (2026-11-20 밤 — 코스튬 · 탈것 끝)
- 요청 = 대화로 "외형 메뉴에 코스튬 · 탈것 (착용하면 능력치 — 미정) · 탈것은 전투 · 장비 화면에 · 코스튬 + 탈것 = 최종 모습" + 참고 `요청 사항/코스튬.png · 탈것.png`. 보고 = `코스튬_탈것_결과.html` (키 earthdef-look-1120, 캡처 `캡쳐본 모음/코스튬_탈것_캡처/`).
- 시험: 기본 137 · 7차 24 · 9차 52 · **코스튬 31 (`PlayTest.RunR10`, Editor/PlayTest10.cs)** 오류 0. 기본 · 7차 시험의 장비 탭 검사는 LookView(자식 Body) 기준으로 고침.
- 구조: 코스튬 = 몸 그림 통째 (Char/costume/<id> · _float · _gun · _ui, 피벗 Art.CostumeFoot) · 탈것 = 뒤 층 + 앞 층(Char/mount/<id> · _f, 피벗 = 자리 Art.MountSeat) → `Game/LookRig.cs` MountRig(전투 TurretUnit.MakeMount · 로비 LobbyWalker — 뒤 4 < 몸 5 < 앞 6 < 총 7, 몸이 젖혀도 탈것 수평, Bob 둥실) · LookView(UI 겹치기, Art.DrawnRect = look_bounds.txt 로 여백 빼고 맞춤). 외형 탭 sub 2 · 3 + 미리 보기(Looks.previewCostume/Mount). 능력치 = Loadout.Build 에서 착용 중 Stat1/Val1 · Stat2/Val2. 세이브 costume · mount · costumes · mounts. Store.BuyLook(사면 바로 착용) · WearLook.
- 표 = `Earth_Defence/Table/Look.xlsx` (Costume · Mount, **능력치 칸 비움 = "능력치 준비 중"**, 가격 300/500 임시) · `tools/fix10_tables.py` (다시 돌려도 손으로 넣은 값 유지, Lift 만 새로) · Config Mount_Battle_Scale · Mount_Lobby_Scale 0.8 · Mount_Lift_Mul · Mount_Bob · Mount_Bob_Amp.
- 그림 = `tools/look_art.py` (PowerShell: `export [id…]` → 그림 + look_pivots.json(Lift) + look_bounds.txt · `sheet` → tools/_preview/look_sheet.png). 그림을 바꾸면 export → fix10_tables.py → 표 변환. 손 소품(지팡이 · 우산 · 칼 …)은 총을 들어서 뺌.
- 해석(보고 첫머리): 기본 우주복 = 코스튬 "우주 대원" · 탈것 그림 속 의상은 코스튬이 맡음 · 얻는 법 = 다이아(요청 밖) · 로비 · 터렛 카드 · 스토리 얼굴도 같은 모습.
- 손대지 않은 것: **`요청 사항/10차 수정안.docx`** (작업 중에 새로 들어옴 — 다음 요청일 것) · `회로_전체_정리.html` · `타워_전체_정리.html` · `히든_타워_기획서.*` (다른 작업).
- 상태(마무리): 커밋 fbf91a9 · 사용자가 push 끝 (이 메모 커밋만 ahead 1) · Unity 닫힘 · 하다 만 작업 없음. 사용자 "오늘 작업은 이만 마무리" — 10차 수정안은 아직 시작 안 함.
- **재개 첫 순서**: ① 코스튬_탈것_결과 의견 (능력치 · 얻는 법 결정) ② 10차 수정안.docx 읽기 ③ 9차 결과 · 스토리 대사 의견 (아래 메모).

## ▶ 재개 메모 (2026-11-20 새벽 — 9차 수정안 반영 끝)
- 요청 = `요청 사항/9차 수정안.docx` (9줄 + 대화창 그림). 사용자 "수정할 게 많아서 비공개 테스트는 조금 미룸". 보고 = `9차_수정안_결과.html` (키 earthdef-req9-1120, 캡처 `캡쳐본 모음/9차_수정안_캡처/`) + **`스토리_대사_검토.html`** (키 earthdef-story-1120, 101편 + 로비 말풍선 — 편마다 체크 · 의견). 의견 읽기 `PYTHONUTF8=1 python tools/todo_checks.py <문서>`.
- 시험: 기본 137 · 시험장 13 · 3차 107 · 7차 24 · 8차 28 · **9차 52 (`PlayTest.RunR9`, Editor/PlayTest9.cs)** 오류 0. **7차 · 8차 시험은 Battle_Vertical 0(사령탑)으로 돎** = 되돌리기 스위치 확인용. 기본 시험 "스테이지 1 보상" 흔들림은 이번엔 두 번 다 통과(첫 돌림 1번 실패 — 골드 차이 0, 원인 못 찾음).
- 바뀐 것: ① 전투 = 예전 돔 방식(아래 가운데 돔 · 터렛 4칸 땅 위 한 줄 · 적 위에서 곧게 · 머리 위 90° · 장판 가로 · 적 속도 1배) — `World.V` (Config **Battle_Vertical** 1 · 0 = 사령탑) · World.ApplyLayout (SetLobby 때 바뀌었으면 다시) · 바닥 Bg/ground_earth_v(8차 지구를 가운데로 + 기지 건물) · 외형 이름 "OO 돔" · 목록 아이콘 Icon/framed_<id> ② 스토리 `UI/Story.cs` StoryView (처음 시작 = Title.Enter · 스테이지 = Game.TryStart, 스태미나 먼저 · 스테이지는 처음 한 번 Story_Stage_Repeat) · 설정 "스토리 건너뛰기"(S.storySkip) · [건너뛰기] · 뒤로 가기 ③ 로비 말풍선 LobbyTalk (전투 탭 · 누르면 한마디) ④ 도감 `Core/Codex.cs` + `UI/CodexUI.cs` (세이브 codex) ⑤ 회로 프리셋 3개 ChipPreset (세이브 chipPresets, uid@자리).
- 표 = `tools/fix9_tables.py` (Story.xlsx 새로: Story · Lobby_Talk 시트 — **다시 돌리면 Story 시트를 새로 씀, 대사 고치면 이 파일에 옮길 것**) · 그림 `earth_export.py groundv story9` (PowerShell) · 보고서 `tools/report9.py <숫자 6개>`.
- 해석(보고 첫머리): 복구 = 돔 방식 + 8차 지구 바닥 · 달토끼 등 뒤 요청은 유지 · 대장 카피 고정 유지 · 스테이지 스토리 처음 한 번 · 세계관(젤리 여왕이 온천을 노림 · 달토끼 · 100에서 화해) · 도감은 이번부터 기록 · 대화창 [건너뛰기]는 요청 밖.
- 마무리 때: 사용자가 지난 보고서 14개(2차~8차 결과 · 밸런스 1~3차 · 요청05 · 전투UI_제안 · 전투배치 2개)를 `완료 사항 모음_HTML/` 로 옮겨 둔 것을 커밋 + 그 안의 그림 링크 191개를 `../` 로 고침(깨진 링크 0). **7차 · 8차 의견은 이제 `완료 사항 모음_HTML/7차_수정안_결과.html` 등에서 읽음** (체크 · 의견은 브라우저 저장이라 옮겨도 그대로).
- 건드리지 않은 것(커밋 안 함): `히든_타워_기획서.html · .md` (다른 작업에서 생김) · 루트의 `코스튬.png` 등 사용자가 새로 넣은 그림 (다음 요청 재료일 수 있음 — 재개 때 물어볼 것).
- 상태: 커밋함 · **push 는 사용자 몫** (`! git push`) · Unity 닫힘 · 하다 만 작업 없음.
- **재개 첫 순서**: ① 9차 결과 · 스토리 대사 의견 읽기 → 반영 (대사는 fix9_tables.py 에 넣고 다시 돌림 + 표 변환) ② 8차 · 7차 결과 의견 (`완료 사항 모음_HTML/`) ③ `비공개_테스트_준비.html` 결정 ④ 밸런스 3차 재측정(세로 전장으로 돌아옴 — 적 속도 1배).

## ▶ 재개 메모 (2026-11-19 밤 — 8차 수정안 반영 끝)
- 요청 = `요청 사항/8차 수정안.docx` (12줄 + 결과 창 그림). 보고 = `8차_수정안_결과.html` (키 earthdef-req8-1119, 캡처 `캡쳐본 모음/8차_수정안_캡처/`, 전 = before_*). 의견 읽기 `PYTHONUTF8=1 python tools/todo_checks.py 8차_수정안_결과.html`.
- 시험: 기본 137 · 시험장 13 · 3차 107 · 7차 24 · **8차 28 (`PlayTest.RunR8`, Editor/PlayTest8.cs)** 오류 0. 기본 시험 "스테이지 1 보상 · 다음 스테이지 열림" 이 한 번 실패 → 다시 돌리니 통과(원인 못 찾음, 메시지에 best · stage · 골드 · 첫 클리어 값을 찍게 해 둠). **시험 도는 중 스크립트를 고치면 Unity 가 다시 읽어 시험이 깨짐 — 기다릴 땐 파일 손대지 말 것.**
- 바뀐 것: 타이틀 [게임 시작] 아래 · 0.7배(Title_Btn_Bottom · Title_Btn_Scale) · 로비 [전투 시작] · 순찰 아래 탭 바로 위(Lobby_Btn_Bottom 1 · Lobby_Btn_Gap) · 별똥별 느리게(Shoot_Star_Speed_* 4.5~6.5 · Shoot_Star_Life_*) · 달토끼 오른쪽 위(Moon_X 4.3, 운석보다 뒤) · 전투 바닥 = 지구 윗면 Bg/ground_earth + 일반 행성(tower_art.earth_ground · planet, World.FloorY = EG_CX -3.4 · EG_R 32) · 끈끈이 장판 세로(Field_Vertical 1, Battle.CrowdX, 필살기도) · 전투 위 줄 "약점 X"(BattleUI Weak · WeakLabel) · 결과 창 RewardBox · 장비 탭 Float2D.InPlace(제자리 위아래) · 외형 설명 짧게(Frame Desc · skin_ult · skin_bonus) · 종료(설정 [게임 종료] → Quit.Ask · 폰 뒤로 가기 BackKey · Popup.CanClose).
- 표 = tools/fix8_tables.py (Config 11 · 글자 6 · Frame 설명 7 · 드론 설명) · 보고서 = tools/report8.py <before 폴더> <숫자 5개>.
- 해석(보고 첫머리): 달은 운석보다 뒤 · 지구 그림 → 살구색 줄무늬 행성(고리 없음) · 종료 = 설정 + 뒤로 가기 · 세로 장판 밸런스는 3차 재측정 때.
- 상태: 커밋함 · **push 는 사용자 몫** — 재개 때 `git status -sb` 로 확인 · Unity 닫힘.
- **재개 첫 순서**: ① 8차 결과 의견 읽기 → 반영 ② 7차 결과 의견(아직 비어 있음) ③ `비공개_테스트_준비.html` 결정(아래 11-19 메모) ④ 전투UI_제안 · 밸런스 3차 재측정.

## ▶ 재개 메모 (2026-11-19 밤 — 비공개 테스트 준비 문서 다시 씀)
- 사용자: 테스터 = **대행업체(설치 · 실행만, 플레이 안 함)** · 결정 9개 체크(Cachisi 계정 · 패키지 그대로 · 결제 코드 · 게스트 · 치트 "추가해도 무방" · 이름 "카피바라 지구를 지켜라" · 주기적 업데이트). ④ 광고만 남음.
- `비공개_테스트_준비.html` 새 판(키 **earthdef-closed-1119b**, 옛 판 백업 = 세션 스크래치 비공개_테스트_준비_before.html): 위험(구글 문서 "참여 부족"도 거절 사유) · 대책(본인 직접 플레이 메모 · 사전 출시 보고서 · vitals · 신청서는 사실대로) · 직접 할 일 A(AdMob 앱 · 테스트 기기 · 대행 문의 · 앱 만들기) B(앱 콘텐츠 · 스토어 · 내부 → 비공개 · 링크) C(점검 · 직접 플레이 · 업데이트 · Play 게임즈 · 결제 상품 8개) D(마지막 빌드 · 신청).
- 해석 확인 대기: h-cheat(테스트 판 켬 · 프로덕션 전 끔) · h-name(느낌표 없음) · h-list(명단은 옛 계정에 있음 → Cachisi 에 새 목록) · h-real(지인 2~3명) · 라이선스 테스터는 본인만.
- todo_checks.py: label 뒤에 단계 설명이 붙은 항목도 읽게 고침.

## ▶ 재개 메모 (2026-11-19 — 비공개 테스트 준비)
- 사용자 "지금 비공개 테스트 열고 테스트 기간에 UI · 밸런스 · 콘텐츠 해도 되나?" → 된다(구글 answer/14151465: 14일은 테스터 참여로 셈 · 업데이트 권함 · 신청서가 "바꾼 것"을 물음). 결정 문서 = `비공개_테스트_준비.html` (키 earthdef-closed-1119, 결정 10 + 직접 3).
- 찾은 것: 폰에서도 광고 [초안] = 바로 보상(Ads.Draft true) · 구글 연동 가짜("draft-user") · 결제는 폰에서 꺼짐 · 개발용 키 · 아이콘 기본 · AAB 도구 없음 · 광고/결제/GPGS 패키지 없음.
- 재개 첫 순서: 결정 읽기 → 추천대로면 업로드 키 · BuildAab/aab_check(카치건) · 광고 11.5.0 · IAP 5 · [초안] 숨김 · 아이콘 · 스토어 그림 · 방침(배포는 허락 뒤) · 답안 → 1번 AAB.

## ▶ 재개 메모 (2026-11-18 밤 — 7차 수정안 반영 끝)
- 요청 = `요청 사항/7차 수정안.docx` (13줄 — 앞 5줄 로비, "전투 입장에서" 아래 7줄 전투로 읽음). 보고 = `7차_수정안_결과.html` (키 earthdef-req7-1118, 캡처 `캡쳐본 모음/7차_수정안_캡처/`, 전 = before_*). 의견 읽기 `PYTHONUTF8=1 python tools/todo_checks.py 7차_수정안_결과.html`.
- 시험: 기본 137 · 시험장 13 · 3차 107 · **7차 25 (`PlayTest.RunR7`, Editor/PlayTest7.cs)** 오류 0. 다른 시험은 PlayTestRunner.Start 에서 타이틀을 바로 넘김.
- 바뀐 것: 타이틀(UI/Title.cs · Game.ToTitle · Config Title_On) → [게임 시작] → 구글 [초안] / 게스트(저장 안 됨 확인 창) · 로비 = World.SetLobby(사령탑 · 달 바닥 · 달 숨김 · Bg/sky_plain · 큰 지구 Bg/earth_big · 별똥별 StarStep) · LobbyWalker 는 지구 면(World.EarthSurf · EarthTilt) 위 · 로비 단추 가운데(Lobby_Btn_X 0 · Dome_Top_Y -2, 스테이지 칸과 안 겹치게 내려옴) · 장비 탭 Float2D(Char/guardian_float, 총 없음) · 전투: 사령탑 가늘게(SlotXPos -3.9 · 대장 카피 -2.9 발코니 — 탄도가 터렛 안 지남) · 달 Bg/moon 따로(왼쪽 위 PlaceMoon · Moon_X · Moon_Below_Hud) · 땅 1080x700 큰 지구 · Hud_H 300(= Lv 게이지 아래) · 적 Fade in(World.FadeTop · Enemy_Fade_Len · Spawn_Below_Hud 0.45) · 자리 고르기 안내 가운데 크게(Slot_Tip_X) · [카드 다시 고르기] 뺌(Battle.SlotBack 없앰).
- 표 = tools/fix7_tables.py (Config 14 · 글자 14) · 그림 = tools/tower_art.py earth()/lobby_earth/shooting_star/moon_disk · earth_art.sky(moon, plain) · guardian_float → `earth_export.py bg char tower`. 보고서 = tools/report7.py. 고치기 전 그림 = 세션 스크래치 art_before7 (지워질 수 있음, git 에도 있음).
- 해석(보고 첫머리): 전투 "떨어지는 별똥별" = 적(운석) · 게스트 = 이 폰엔 저장(계정엔 안 됨) · 외형 탭 목록 그림은 그대로 · 지지대는 폭만 줄이고 칸 높이 그대로(밸런스 그대로).
- 상태(마무리): 커밋 c97c922 + 이 메모 커밋 · **push 는 사용자 몫(ahead 2)** — 재개 때 `git status -sb` 로 확인, 남아 있으면 `! git push` 부탁 · 작업 트리 깨끗 · 하다 만 작업 없음 · Unity 닫힘.
- **재개 첫 순서**: ① 7차 결과 의견 읽기 → 반영 (비어 있으면 "7차_수정안_결과 보셨나요? 해석 4가지(전투 별똥별 = 운석 · 게스트 = 폰엔 저장 · 외형 목록 그림 유지 · 지지대 폭만) 괜찮을까요?" 하고 물음) ② 그 전 결정 대기(아래 오후 메모: a-play · a-slot1 · a-ui) ③ 전투UI_제안 사령탑 기준으로 다시 ④ 밸런스 3차 재측정 (Hud_H 300 으로 적 나오는 줄이 0.4칸 낮아짐 — 측정에 반영됨).

## ▶ 재개 메모 (2026-11-18 오후 — 전투 배치 적용 끝)
- 시안 2판 의견(키 earthdef-layout2-1118): 이대로 · 머리만 45° · 대장 카피 고정(+ "터렛을 고를 때 자리를 고르는 흐름") · 로비/외형 사령탑. → 게임에 옮김.
- 보고 = `전투배치_적용_결과.html` (키 earthdef-layout3-1118, 캡처 `캡쳐본 모음/전투배치_적용/`). 결정 대기: a-play(직접 해 본 느낌) · a-slot1(빈 칸 1개도 묻기? 추천 바로) · a-ui(전투UI_제안을 사령탑 기준으로 고쳐 다시 — 추천) → 그다음 밸런스 3차 새 배치로 다시 측정.
- 구조: World.SlotPos(1~4 위 2 · 아래 2) · GuardianPos · ShieldX(방어선 세로줄) · OnField · 사령탑 그림 Bg/tower_<외형>(피벗 왼쪽 아래 40px = 땅) · 달 바닥 Bg/ground_moon. Enemy = basePos 가 dir 로 + 옆 흔들림 · Aim(target) · Remain/VY(예전 높이 기준 = Shield_Y + 남은 거리 → Pos_Near/Far · 얼림) · Knock = 온 길로. Battle.SpawnPoint/AimTarget/Swarm/BigSpawn · St.Slot · PlaceAt · SlotBack · NoSlotPick(시험 · 측정은 true). Run.FreeSlotList(Slot_Order 2314). TurretIdle 머리(NewHead · SetAim · TipWorld, 대포 · 미사일 · 레이저 · 관통포) · TurretUnit.HeadStep. BattleUI 위 줄 = 방주 항로 막대 · 체력판 달 바닥 · ShowSlotPick.
- 표 tools/layout2_tables.py (Config 15 · 글자 2 · 외형 이름 "OO 사령탑") · 그림 tools/tower_art.py → `earth_export.py tower` (frames 도 tower 로 — 예전 돔 아이콘이 덮어쓰지 않게). 시안 tools/layout_mock.py command(K=.75).
- 밸런스: 새 배치 1회 측정(씨앗 1000, 120일) 30일 39 · 60일 50 · 90일 60 · 120일 71 (예전 39 · 47 · 59 · 69) — 진행 속도 거의 같음 · 처음 승률은 낮아짐(4~10 100→67%). Enemy_Speed_Mul 0.72. 시험 세이브로 스테이지 10 을 40초 못 버팀 → 별똥별 시험은 기지 체력 채우며.
- 시험: 기본 137 · 시험장 13 · 3차 107 오류 0.
- 상태: 커밋 ff702b5 · 사용자가 push 끝(origin/master 와 같음) · 작업 트리 깨끗 · 하다 만 작업 없음.
- **재개 첫 순서**: ① `PYTHONUTF8=1 python tools/todo_checks.py 전투배치_적용_결과.html` 로 a-play · a-slot1 · a-ui 읽기 (비어 있으면 "전투배치_적용_결과 보셨나요? 빈 칸 1개일 땐 바로 놓기 · 전투UI_제안 사령탑 기준으로 고치기 — 추천대로 갈까요?" 하고 물음) → ② a-slot1 이 추천대로면 Battle.Choose 에서 FreeSlotList.Count>=2 조건 그대로(이미 1칸이면 바로 놓음) · 다르면 Config 하나로 → ③ `전투UI_제안.html`(키 earthdef-battleui-1118, 체크 0) 의 돔 기준 항목을 사령탑 배치로 고쳐 다시 드림(고치기 전 스크래치 백업) → ④ 밸런스 3차 다시 측정(씨앗 2개 이상, `bash tools/bal_run.sh` — 처음 승률 4~10 · 31~40 이 낮아진 것 · 무한 첫 1분 8칸 · 별똥별 시험) + `밸런스_3차.html` 결정 b3-tier · b3-noads · b3-turret.

## ▶ 재개 메모 (2026-11-18 아침 — 전투 배치 2판)
- 1판 의견(키 earthdef-layout-1118): ③ 배치 + ② 방주 위 줄(항로 막대) · 등대 → **우주 사령탑** · 대장 카피 가운데 · 위 2 아래 2 · 터렛 45° · 운석 오른쪽 위 → 왼쪽 아래 · 순서 = 배치 → 전투 UI 제안 → 밸런스 3차.
- 2판 = `전투배치_시안.html` (키 earthdef-layout2-1118, 그림 `캡쳐본 모음/전투배치_시안/command.png` · `tilt.png`, `tools/layout_mock.py command tilt`). 결정 대기: l2-ok · l2-tilt(추천 B 머리 조각만 45°, 쏠 때 적 쪽으로) · l2-move(추천 가운데 고정) · l2-look(로비 · 외형 7종 사령탑으로).
- 해석(보고 첫머리): 운석은 모두 같은 방향이면 아래쪽이 바닥에 떨어져 사령탑 여러 높이를 겨눔 · 바닥 = 달 + 지평선 지구 · 체력 = 사령탑 아래 이름판(② 방식). 지난 판 문서 백업 = 세션 스크래치 전투배치_시안_before_2판.html.
- 사용자 "사령탑 크기 절반" → `command(K=.5)`: 탑 그림만 절반(터렛 · 대장 카피 · 적은 그대로), 4칸 "&gt;" 모양(위 칸 버팀대는 위에서 당김 · 맨 아래 칸은 달 바닥) · 체력판은 바닥으로. 전 = command_full.png. → 다시 "1.5배만 · 벽에 최대한 붙여" → **K .75 · BX = 14 + 88K(왼쪽 벽)** · 4칸 탑 옆 한 줄(SX = BX+150) · 공격 표적 다시 고름. 절반 판 = command_half.png.
- 다음: 승인되면 게임에 옮김(적 나오는 자리 · 방향 · 터렛 칸 · 머리 돌리기 · 그림 · 위 줄) → 시험 → 전투UI_제안 → 밸런스 3차 다시 측정.

## ▶ 재개 메모 (2026-11-18 — 밸런스 3차 · 지금까지 검토)
- 사용자 의견(밸런스_2차.html): 성장 패스 제외 · **골드 부스터 30일 추가** · 골드 주머니 OK · 진행 "제안대로" · 후반 성장(새 장비 · 동료)은 나중 · **무과금 = 광고 아예 안 봄** · 나머지 밸런스 지금.
- 보고 = `밸런스_3차.html` (키 earthdef-bal3-1117, 캡처 `캡쳐본 모음/밸런스_3차/`). 결정 대기: b3-tier(과금 단계 정의) · b3-noads(광고 제거 = 광고 보상 공짜 그대로?) · b3-turret(시험장 손맛).
- 검토에서 찾아 고친 것(보고서 표): 계단이 장 첫 스테이지에 몰려 70 에서 43일 → bal_fit STEP 0.5 + 70 이후 계단 높이 절반 · 테마별 어려움 보정 · bal_fit 이 1~8 흐름을 후반 자료로 계산하던 결함 · 터렛 5배 차이 → 1.3배(tools/balance3_turrets.py, 대포 · 관통포 · 미사일은 재장전 줄임) · 효과 없는 카드(불바퀴 지속 연장 · 정밀 조준) · 장비 후반 비중 8% → Gear_Lv_Growth 1.02 · 회로 고정 값 → 기지 값 %(base_atk · base_hp · shield_pct) · 방어력 = 비율(Reduce_K 240) · 엘리트 난이도 = 보통 n+10 의 적(Elite_Mode_Offset) · 무한 모드 · 엘리트 군단 골드 식 · 미션 · 출석 보상 진행에 맞춰(Reward_Scale).
- 새 상품: 골드 부스터 p_boost [초안] (Kind boost, iapOnce "goldboost:끝나는 시각", 다시 사면 이어 붙음, Battle.End 판 골드 x Gold_Boost_Mul) · 골드 금고 i_gold3 (다이아 1,500 · 순찰 100시간치 · 하루 3번).
- 표 도구: tools/balance3_tables.py(Config · 회로 · 카드 · 상점 · 글자) · tools/balance3_turrets.py · 스테이지 배율 tools/bal3_stage_mul.txt → tools/balance2_apply.py. 터렛 측정 `bash tools/bal_turret.sh <이름> "" feature`(주력 터렛 k50) · `… turret`(초당 피해 · 카드별).
- 측정 도구 3차: 광고 기본 안 봄(ads=1 이면 봄, 광고 제거 사면 자동) · 도전 모드 · 엘리트 난이도 도전/골드 벌기 · rate=/cd= 덮어쓰기 · stopAtTop=0. **한 번 잰 값이 ±30% 흔들림**(씨앗과 무관한 무작위 + 후반 힘 정체) → 씨앗 2개 이상으로 볼 것.
- 결과: 무과금(광고 안 봄) 100 = 305 · 402일(평균 353, 목표 360) — 단 70~80 에서 한 스테이지 46~67일 머묾(120일쯤 터렛 · 장비 최대 → 후반 성장 업데이트 때 다시 맞춤) · 광고 봄 224 · 소(월 패키지) 314 · 중(+광고 제거 + 부스터) 175 · 대(+산더미 엿새마다) 86~138일 (과금은 70 이후 계단 낮추기 전 배율로 잼).
- **측정 도구 결함(못 고침)**: 공략 비교(probe)를 많이 넣은 측정은 후반이 빨라짐(180일 ↔ 300일+) → 최종 값은 probe 1개로 잼. 원인 후보: 세이브 되돌리기 · 실제 시계(SaveData.Now) · Store rnd(TickCount).
- 시험: 기본 121 · 시험장 13 · 3차·6차·밸런스 107줄 오류 0.

## (지난) 재개 메모 (2026-11-17 저녁 — 밸런스 2차)
- 사용자 의견(밸런스_1차.html): 무과금 100 = 360일 · 하루 1시간 30분(18판) · 약점으로 구성 + 배율 상승 · 보스 추천대로 · "10 스테이지마다 툭툭 20 부터" · 과금 소 300 / 중 200 / 대 100일 · 장인이 약점 · 돌파로 빌드를 깎아 깨는 느낌.
- 보고 = `밸런스_2차.html` (키 earthdef-bal2-1117, 캡처 `캡쳐본 모음/밸런스_2차/`). 결정 대기: **b2-bm 과금 단계 맞추는 방법**(지금 상점으론 하루 3,000 다이아≈월 100만 원도 243일 — 성장 패스 · 골드 부스터 등 과금 전용 성장 상품 + 단계별 월 금액을 정해 달라고 함) · b2-late(120일쯤 터렛 45 · 장비 궁극 70 이 다 차 후반은 기지 레벨만 → 후반 성장 거리) · b2-ads(무과금 = 광고 다 봄 가정).
- 게임 쪽: 스테이지 약점 Stage 표 Weak(이 스테이지 적 모두 그 속성에 약함, Combat) · 적 구성 60% 이상 그 약점(tools/balance2_tables.py, 원래 = Enemies_Old 칸) · Weak_Mul 2 · 보스 분노(Boss_Rage_*, Enemy.cs) · 계단(Chapter_Step_From 20 · Chapter_Step_Atk 1.2, 체력 계단은 Stage 표 Hp_Mul) · 로비 [적 정보] 약점 안내 · 상점 골드 주머니 = 순찰과 같은 식(SaveData.PatrolGoldHour — 1차 때 곱 성장 빠뜨렸던 것).
- 맞춘 방법: 목표 날짜표 D(s)=360((s-8)/92)^2.2 → `tools/bal_fit.py` 가 측정의 P(날짜) · 필요한 힘으로 스테이지 배율을 거꾸로 계산(5번 되풀이 + 후반 0.9배) → `tools/bal2_stage_mul.txt` → `tools/balance2_apply.py`. 결과: 무과금 씨앗 1000 = 365일 · 5000 = 420일에 98 (후반은 힘이 거의 안 올라 운에 따라 흔들림).
- 측정 도구 2차: 하루 18판 · 광고 다 봄 · 지면 힘 +10% 까지 빠른 골드 벌기(전투 없이 지난 승리의 처치 · 시간으로 보상) · 다이아 쓰기 · 과금(buy=상품:며칠 · diaDay=N) · stageMulFile. 360일 한 번 ≈ 5~8분. 약점 노림 ↔ 아무거나 83 : 41 / 160 (1차 75 : 89).
- 시험: 기본 121 · 시험장 13 · 3차·6차 97줄 오류 0 (시험 쪽 고침: 약점 배율 비교 때 스테이지 약점 비움 · 필살기 스테이지 12 → 3 · 무한 모드 15 → 5 · 순찰 오차 비율).

## (지난) 재개 메모 (2026-11-17 낮 — 밸런스 1차)
- 사용자 "참고 영상 수준으로 1차 · 제안 · 쉽게 깨기보단 맞으면서 공략으로 깨게". 보고 = `밸런스_1차.html` (키 earthdef-bal1-1117, 영상 모음 `캡쳐본 모음/밸런스_1차/`). 결정 대기: b-pace(100 스테이지 기간 — 추천 1차 그대로 ~40일 + 엘리트 · 무한으로 늘리기) · b-day(하루 12판 가정) · 제안 b-theme(스테이지마다 주 약점 → 공략 축, 2차 추천) · b-boss.
- 영상(②4~6 · ③10~12, 15초마다 잘라 봄): 원작은 기지 체력이 한 번도 안 깎임 · 한 판 ~5분 · 5분 무렵 레벨 20.
- 측정 = `PlayTest.RunBal` (Editor/PlayTestBal.cs, 한 판 0.5초): 새 세이브로 하루 N판 다음 스테이지 도전(지면 골드 벌기 → 다시) · 판 사이 장비 · 합성 · 회로 · 가장 싼 강화 · 순찰 · 무료 상자 · 출석, 무과금. 공략 비교(probe) · 고르기 규칙 겨루기(tour). `bash tools/bal_run.sh <이름> <일수> "<Key:값;…>" [probe] [판] [씨앗]` → `tools/bal_summary.py` · `tools/bal_loss.py` · 보고서 `tools/balance_report.py`. 결과 json = Earth_Defence/Logs/Bal (git 밖).
- 1차 값 = `tools/balance1_apply.py` (Config 20개, 새 손잡이: Win_Gold_Growth · Patrol_Gold_Growth · Base_Atk_Growth · Base_HP_Growth · Early_Stage_N · Early_HP_Mul · Ten_Stage_HP_Mul — 1 이면 예전). 표 백업 = 세션 스크래치 table_before_bal1 (지워질 수 있음, git 에도 있음).
- 결과(씨앗 3개): 100 스테이지 37~43일(지금 = 90일에 39) · 1~3 처음에 깸 · 31 이후 이긴 판 체력 45~79% · 11~30 은 아직 조금 쉬움(90%). **카드를 규칙대로 골라도 아무거나와 비슷**(75 vs 89 / 168) → 공략 축은 b-theme 로.
- 주의: 실행마다 흔들림이 커서 씨앗 3개로 볼 것 · BATCH_TIMEOUT 늘림(unity_batch.sh) · bal 모드는 PlayTest 시간 제한 7000초.

## (지난) 재개 메모 (2026-11-17 아침 — 성능 점검 마무리 + 6차 수정안 15개)
- 어제 밤 끊긴 곳 = 성능 점검 · 결함 고침(시험 · 커밋 전) → 시험 1줄(Fx 물체 이름 "fx_" 붙음) 고쳐 커밋 8b4e9ce. 측정 `PlayTest.RunPerf` → `Earth_Defence/Logs/Perf/perf_<label.txt>.json` (before · after3). 시험 4개를 연달아 돌린 직후 재면 PC 부하로 탭 · 프레임 값이 1.5~2배 나옴 → 한 번 더 재서 확인.
- 요청 = `요청 사항/6차 수정안.docx`. 보고 = `6차_수정안_결과.html` (키 earthdef-req6-1117, 캡처 `캡쳐본 모음/6차_수정안_캡처/`, 전 = before_*.png). 시험 120 + 13 + 95 오류 0. 표 = tools/fix6_tables.py.
- 바뀐 것: Num.Res(100만부터 K · UIKit.Fit 로 칸 안) · 위 줄 숫자 오른쪽 · 순찰 = 600x150 단추 → Lobby.PatrolPopup(받기 / 광고 2배) · 설정 프레임 · 도움말 다시 보기 제거(프레임 늘 60) · 토스트 흐려짐(Toast_Fade) · 상점 3패널(ShopTab.sub 다이아 · 장비 · 재화) · 월 1회 패키지 p_month(Kind monthly, iapOnce "month:id:yyyyMM") · 상자 전설까지(Box_Grade_Max) · 천장 55(Box_Pity, SaveData pityGear · chipPity) · 무한 모드 Endless_Exp_Mul 2.5 · Endless_Exp_From 5 · Endless_Pick_Gap 8 · 터렛 외형 바뀐 그림만 · 기지 외형 돔 7종(earth_art.dome_variant → Bg/dome_<id> · Icon/frame_<id>, `earth_export.py frames`) · 장비 탭 Hover3D(둥실 + 몸 돌림 + 그늘 · 발밑 그림자).
- 해석(보고 첫머리): 월 1회 패키지는 참고영상.txt 메모를 보고 넣음(확인 대기) · K 대문자 · 천장은 다이아 상자만 종류별.
- 주의: 무한 모드 시험은 스테이지 15 (30 은 시험 세이브 전력으론 대장 카피 혼자 겨우 잡아 결과가 흔들림) · 주아에 '·' 없음 → 표 글자에 쓰지 말 것.

## (지난) 재개 메모 (2026-11-17 밤 — 치트 · 코어 그림 · 요청 사항_05)
- 치트 = UI/Cheat.cs (설정 창 맨 아래 [치트] — 에디터 · 개발용 빌드 · Config Cheat_On 1). 장비(등급 · 부위) · 회로 · 터렛 조각 · 강화 부품. **스토어 빌드 전 Cheat_On 0 확인**.
- 코어 그림 = gear_tiers.core (세로 에너지 캡슐, 육각 부품과 구분). 빈 칸 g_core 도 같은 그림.
- 요청 = `요청 사항/요청 사항_05.pptx` (슬라이드 6장 · 그림에 글 상자로 지시). 보고 = `요청05_결과.html` (키 earthdef-req5-1117, 캡처 `캡쳐본 모음/요청05_캡처/`). 시험 120 + 13 + 78 오류 0. 표 = tools/fix5_tables.py.
- 바뀐 것: 토스트 글자만 · 아래 탭 판 안 · 적 약점 → [적 정보] 안(스테이지 칸 300) · 터렛 정보 칸(능력 · 설명 · 돌파, Lobby.Section) · 장비 능력치 판 아래 3x2 · 부품 "강화 재료" · 부위 창 다시 배치 · GearTab.Equipped(착용되었습니다) · ChipConfirm(확인/취소) · 상점 광고 제거(Product Kind noads, iapOnce "noads", Store.NoAds) · parts_box · shard_box(하루 10) · 큰 골드 · Lv 표시 UI/badge(돌파 단계 붉게) · 마지막 보석 gem_red_* · 돌파 카드 붉은 GlowPulse.

## (지난) 재개 메모 (2026-11-17 — 4차 수정안 21개 반영)
- 요청 = `요청 사항/4차 수정안.docx`. 보고 = `4차_수정안_결과.html` (키 earthdef-req4-1117, 캡처 `캡쳐본 모음/4차_수정안_캡처/`, 전 = before_*.png). 시험 120 + 13 + 67 오류 0. 결정 대기 r4-art.
- 표 = tools/fix4_tables.py (회로 이름 짧게 · 장비 이름 = 등급 이름 + 그림 이름 · Chip_Prefix 비움 · Config Attend_Auto 1 · Patrol_Ad_Mul 2). 아이콘 = tools/gear_tiers.py (등급마다 모양 늘어남, 224px, `TIERS_ONLY=1` 이면 등급 아이콘만).
- 코드: UIKit.SoftOutline(8방향 글자 테두리 — Unity Outline 은 4방향이라 찢겨 보였음) · Art.Soft 진하게 · 팝업 제목 띠 90 · Toast.Show(s, life) 는 로비 전투 탭이면 Lobby.ToastSpot(스테이지 칸 ↔ [전투 시작] 사이) · 탭 7개(Tabs 끝에 "looks", 보이는 순서 TabOrder) · Looks.Build(탭 화면) · 순찰은 [전투 시작] 아래 + [광고 2배] · 출석 자동 받기(Intro) · Lobby.LvTable · GearTab.GearUpPopup · ChipWindow 새 모양 · Gear.StatName 끝 "-" 뗌(StatVal reduce 가 "-6").
- 해석(보고 첫머리): 출석 = 자동 받고 토스트 · 순찰도 같은 자리 토스트 · 등급 통일 = 장비 이름 앞 말을 등급 이름으로.

## (지난) 재개 메모 (2026-11-17 — 3차 수정안 10개 반영)
- 요청 = `요청 사항/3차 수정안.docx`. 보고 = `3차_수정안_결과.html` (키 earthdef-req3-1117, 캡처 `캡쳐본 모음/3차_수정안_캡처/`, 전·뒤 = before_*.png). 시험 120 + 13 + 54 오류 0. 결정 대기 r3-art (아트 퀄업 더 할 화면).
- 표 = tools/fix3_tables.py (칩 → 회로 · 스킨 → 외형 · Gear.xlsx Gear_Name 부위x등급 이름 · Gear_Grade Chip_Prefix). 코드: GearItem.Name/Icon(g_<부위>_<등급>) · ChipItem.Name/Icon(chip_<등급>) · Art.TurretIcon(외형 끼우면 외형 그림) · GearTab.ChipPlace(착용 안내 창) · 작은 회로 칸 UI/minislot · Looks.Open(외형 메뉴, 로비 위 줄 붓 단추, 상점·터렛 탭에선 뺌) · GlowPulse(영웅 이상 획득 빛, UI/glow_frame).
- 그림: earth_export.py GRADE_PAL · grade_icon · gq_* (icon) · card() 명암 + 윤기 (ui). 고치기 전 UI 그림은 세션 스크래치 ui_before (지워질 수 있음).
- 시험 고침: 소용돌이포 필살기가 가끔 0번 → 시험에서 사거리 안에 적을 둠.

## (지난) 재개 메모 (2026-11-17 — 2차 수정안 17개 반영)
- 요청 = `요청 사항/2차 수정안.docx`. 보고 = `2차_수정안_결과.html` (키 earthdef-req2-1117, 캡처 `캡쳐본 모음/2차_수정안_캡처/`). 시험 120 + 13 + 47 오류 0.
- 표 고치기 tools/fix2_tables.py · 아이콘 입체감 = earth_export.py pop3d (FLAT_ICONS 는 뺌) · 장비 그림 gx_* · 달토끼 earth_art.moon_rabbit + World · 돌파 붉은색 = SpriteHue _SetHue (Config Break_Hue · Break_Sat) · 보스 크기 Config Elite_Size_Mul 3 · Boss_Size_Mul 3.5.
- 해석: "기지 끼움 – 변경" = 외형 단추 "변경 / 사용 중" · 돌파 붉은색이 스킨 색보다 먼저.

## (지난) 재개 메모 (2026-11-17 — 3차 구현 끝)
- 사용자 "동료 액티브 스킬 빼고 3차 (동료는 출시 뒤)". 끝낸 것: 다이아 · 기지 외형 6종(Frame.xlsx, 효과 부활 · 별똥별 · 얼림 · 반격 · 회복 · 골드, 별 1~5) · 터렛 스킨 11종(Skin.xlsx, 셰이더 SpriteHue · UI 그림 tools/skin_preview.py · 필살기 · 피해 +10%) · 도전 탭(무한 모드 · 엘리트 군단, 하루 입장) · 상점 탭(Shop.xlsx 다이아 [결제 초안] · 상자 확률 · 무료/광고 상자 · 스태미나 · 골드 · 스킨 · 외형) · 결과 창 광고 2배 [초안] · 설정 구글 계정 · 클라우드 [초안]. 표 = tools/phase3_tables.py. 코드 Game/Store.cs · UI/ShopTab.cs(+ChallengeTab).
- 시험: 기존 120줄 · 시험장 13줄 · 3차 37줄(`PlayTest.RunP3`) 모두 오류 0. 캡처 `3차_캡처/`.
- 보고 = `3차_구현_결과.html` (키 earthdef-3rd-1117, 캡처 `캡쳐본 모음/3차_캡처/`). 다음 추천 = 밸런스 시뮬레이터 → 영어 → 출시 준비 (결정 t-next 대기).
- 폴더: 사용자가 끝난 보고서는 `완료 사항 모음_HTML/`, 캡처는 `캡쳐본 모음/` 로 옮김 → 새 보고서는 루트, 캡처는 `캡쳐본 모음/<이름>/` 에. 옮긴 문서 링크는 ../ 로 고쳐 둠.

## (지난) 재개 메모 (2026-11-16 밤 — 2차 의견 반영 2번째 + 터렛 시험장)
- 보고 = `2차_반영2_결과.html` (키 earthdef-fb3-1116, 캡처 `2차_반영2_캡처/`). 소리는 사용자가 나중에 체크 (`소리_검토.html` 그대로). 시험 120줄 + 시험장 13줄 오류 0.
- 반영: 로비(약점 → 보통/엘리트 → 나오는 적 접기 · 순찰/전투 시작은 돔 꼭대기 Config Dome_Top_Y 위) · 설명 창 작게 · 속성 태그 글자 가운데 · 단계 표시 "Lv.N + 보석"(Icon gem_on/off) · 고른 카드 창 구분선.
- **터렛 시험장** = 씬 `Assets/Scenes/TurretLab.unity` (Game/Lab.cs 규칙 · Game/LabBoot.cs · UI/LabUI.cs, 메뉴 지구 방위대 › 터렛 시험장 열기). 시험 `bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunLab --play`. 씬에 붙는 MonoBehaviour 는 파일 이름 = 클래스 이름 (Lab.cs 안에 LabBoot 를 두었다가 "스크립트 없음"이 났음).
- Turret.xlsx: 사용자가 고친 관통포 Speed 18 · 찌릿 코일 Duration 1 은 유지, Unlock 만 5~25 로 되돌림 (사용자 "Unlock 부분만 원상 복구 · 나머지는 그대로").
- push 는 자동 승인에서 막힘 → 끝날 때 사용자에게 `! git push`.

## (지난) 재개 메모 (2026-11-16 저녁 — 2차 의견 반영 + 소리)
**사용자 "2차 결과 확인하고 소리 작업 — 카치건과 비슷한데 잔잔 · 약간 몽환"** → 의견 14개 반영 + 소리. 보고 = `2차_반영_결과.html` (키 earthdef-fb2-1116, 캡처 `2차_반영_캡처/`) + `소리_검토.html` (키 earthdef-sound-1116, wav `소리_검토/`, 고치기 전 `소리_검토/before/`). 시험 120줄 오류 0. 커밋 ffdc049.
- 소리 = `Core/Audio.cs` 코드 합성: 배경음 로비 68 · 전투 84 · 보스 96 BPM (패드 + 첼레스타 + 메아리 + 잔향, 두 바퀴로 이음새 없음) · 효과음 29. 음량 Config Bgm_Volume 0.7 · Sfx_Volume 0.75 x 설정. 뽑기 `bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunSound --play` → `PYTHONUTF8=1 python tools/sound_review.py` (측정 + 소리_검토.html 다시 만듦). 폰 스피커는 400Hz 아래 안 들림 → 낮은 소리는 한 옥타브 위를 섞음.
- 판단(보고 첫머리): Turret.xlsx Unlock 이 0 으로 바뀌어 있어 5~25 로 되돌림 · Stamina_Max 30 → Base 30 · Per_Stage 1 · Cap 80 · "열린다는 멘트 제거" = 전투 탭 "다음 터렛" 칸만 뺌.
- **GitHub**: origin = JeongJoongHee/EarthDefence · 첫 push 는 사용자가 함(11-16 저녁, master 추적). 내 push 는 자동 승인에서 막힘 → 끝날 때 사용자에게 `! git push` 부탁 (허용하려면 settings 에 git push 규칙).
- 다음 = 두 문서 의견 대기 → 그다음 추천 3차 (기지 외형 · 동료 스킬 · 스킨 · 무한 모드 · 상점 · 광고 · 결제 [초안] · 구글 로그인) → 밸런스.

## (지난) 재개 메모 (2026-11-16 오후 — 2차 구현 끝)
**사용자 "2차 작업 진행해줘" → 2차 끝.** 보고 = `2차_구현_결과.html` (키 earthdef-2nd-1116, 캡처 `2차_캡처/`, 대기 효과 GIF `2차_캡처/idle/`) — 의견 읽기 `PYTHONUTF8=1 python tools/todo_checks.py 2차_구현_결과.html`. 자동 시험 112줄 오류 0. 커밋 1fe21ee.
- **git 만들었음** (로컬, 커밋은 내가). 첫 커밋 b7a8ff4 = 2차 전 세이브 포인트. GitHub 은 결정 대기(p-github).
- 2차 = 터렛 5종(쾅쾅 대포 · 집중 빔 · 소용돌이포 · 불바퀴 · 찌릿 코일, 스테이지 5·10·15·20·25 로 열림) · 카드 89장 · 장비 6부위 7등급 · 칩 68 · 엘리트 난이도 · 스테이지 100 · 스태미나 · 출석 7일 · 일일 미션 7 · 설정 · 도움말 6 · 로비 탭 4개.
- 보고 첫머리 해석: 소리 아직 안 함(다음 추천) · 다이아는 3차 상점 때(칩 칸은 스테이지로 열림 · 합성은 같은 것 3개) · 장비 특수 스킬은 칩이 맡음 · 스태미나 60/5/8/6분 처음 값 · 출석은 첫날부터.
- 결정 대기: p-github · p-next(추천 ① 소리 → ② 3차 → 밸런스). 재개 첫 질문: "2차 보셨나요? 다음은 소리부터 할까요?"
- 2차 주의: 표는 `tools/phase2_tables.py`(없는 줄·칸만 더함) · 로비 Intro(출석 → 새 터렛 알림 → 도움말)는 시험에서 `Lobby.NoIntro` 로 끔 · `Popup.CloseAll` 은 닫기 뒤 할 일을 부르지 않음 · 쾅쾅 대포 · 소용돌이포는 사거리가 짧아 시험에서 사거리 안에 적을 둠.

## (지난) 재개 메모 (2026-11-16 마무리)
**오늘 끝낸 것 (전부 사용자 확인 "문제없음")**: 1차 수정안(아트 퀄업) 1~3차 + 터렛 대기 효과 6종. 마지막 자동 시험 오류 0.
- 대장 카피 = 카치건 몸 + 우주복 · 0.75배 · 총이 따로 돌아 적을 겨눔 · 무게감 이동 · 쏠 때 몸 안 튐
- 네온 탄 · 레이저 · 낙뢰(끝 가늘게) · 미사일 · 불꽃 튐 · 총구 섬광 / 관통탄 크고 주황 / 작은 레이저 · 소형 미사일 · 벌은 각 터렛에서 / 피해 숫자 카치건 방식 / 적은 위쪽 UI 아래에서
- 터렛 대기 효과 6종(벼락 치직 · 레이저 빛 고리 · 관통포 바퀴 0.5배 · 드론 프로펠러 · 벌집 둘레 벌 · 미사일 재장전) · 터렛 아래 빛 고리는 뺌(놓일 때 톡 커짐은 유지)

**다음 할 일 (사용자 답 대기 — `1차_구현_결과.html` 결정 칸이 아직 비어 있음)**
1. f-git: git 저장소 만들기 (추천: 로컬 git + 커밋은 내가, GitHub 비공개는 사용자 확인) — **아직 git 없음, 오늘 변경도 커밋 안 됨**
2. f-next: 다음 순서 추천 = ① 소리(배경음 · 효과음 · 보스 곡, 1차 범위였는데 못 함) → ② 2차(장비 · 칩 · 엘리트 난이도 · 스테이지 100 · 스태미나 · 나머지 터렛 6종 · 출석 · 설정 · 튜토리얼). 밸런스는 맨 마지막
3. 재개 첫 질문: "git 만들까요? 다음은 소리부터 할까요?" (+ `1차_구현_결과.html` 의 f-play · f-cards 등 확인 칸)

**오늘 만든 도구 · 주의**
- Unity 가 열려 있으면 배치가 막힘 → `bash tools/compile_check.sh`(컴파일만) · 기다릴 땐 "Unity 프로세스가 15초 동안 없음"으로 (창 제목은 스크립트 다시 읽는 중 바뀜)
- 빛 더하기 셰이더 `Resources/Shaders/SpriteAdd.shader` = UnitySprites.cginc SpriteVert (Unity 6 은 SpriteRenderer 색 · 뒤집기를 _RendererColor · _Flip 으로 넘김 — 꼭짓점 색만 읽으면 빛이 다 흰색). 빛 더하기는 밝은 바탕(풀밭 · 기지)에서 하얗게 타니 빛은 조각 뒤에 · 장판 · 터렛 고리는 보통 그리기
- 대기 효과 촬영 `PlayTest.RunIdle` → `PYTHONUTF8=1 python tools/idle_gif.py [출력] [터렛…]` · 그림 전·뒤 `tools/art_compare.py`
- 대장 카피 값: `earth_export.py char` 가 찍는 숫자 → Art.cs GuardianFoot/Hand · GunPivot/Muzzle
- Config 새 값: Hud_H · Spawn_Below_Hud · Guardian_Smooth · Idle_Fx

<details><summary>11-16 세부 (단계별)</summary>

###  (2026-11-16 밤 — 터렛 대기 효과 2단계 · 셰이더 색 고침)
- 보고 = `터렛_대기_효과_2단계.html` (키 earthdef-idle2-1116, GIF `대기효과_시안/`). 6종 모두 대기 효과(관통포 바퀴 · 드론 프로펠러/둥실/눈 · 벌집 둘레 벌 · 미사일 재장전) · 터렛 아래 빛 고리 뺌(놓일 때 톡 커짐은 유지).
- **셰이더 고침**: SpriteAdd 가 꼭짓점 색만 읽어 Unity 6 의 _RendererColor · _Flip(SpriteRenderer.color · flip)을 못 받았음 → 네온 빛이 전부 흰색 · 사라지기 없음이었음. UnitySprites.cginc SpriteVert 로 고침 + 시험 검사 줄. 확인받은 밝기(투명도 1)에 맞춰 낙뢰 · 레이저 투명도 다시 올림.
- 의견 반영: 관통포 바퀴 0.5배 · 드론 프로펠러 = 관통포와 같은 빠르기(TurretIdle.SpinDeg) · 벌집 · 미사일 · 색 네온은 문제없음 → 터렛 대기 효과 끝.
- 촬영 묶음: s0 = 레이저 · 벼락 · 관통포 · 드론 / s1 = 벌집 · 미사일 (`PlayTest.RunIdle` → `tools/idle_gif.py`).

###  (2026-11-16 밤 — 터렛 대기 효과 1단계 시안)
- 질문 "터렛이 작동하는 느낌" → `터렛_대기_효과_검토.html`(가능 · 방법 · 6종 안) → "진행해줘" → 1단계 시안 = 벼락탑 · 레이저 포. 보고 = `터렛_대기_효과_시안.html` (키 earthdef-idle1-1116, GIF `대기효과_시안/`). 다음 = s-next(2단계: 관통포 바퀴 · 드론 프로펠러 · 벌집 둘레 벌 · 미사일 재장전).
- 구조: 터렛 그림을 받침(Turret/<id>_base) + 조각(같은 캔버스 · 같은 피벗)으로 나눔(earth_art t_laser_base/crystal · laser_ring · t_bolt_base/orb · spark_arc) → `Game/TurretIdle.cs` 가 코드로 움직임 · 세기 = 쉬는 동안 0.4 → 충전(TurretUnit.Charge01)으로 0.85 → 쏠 때 1 · Config Idle_Fx(0 = 끄기).
- 촬영: `bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunIdle --play` → `PYTHONUTF8=1 python tools/idle_gif.py` (끔/켬 3초씩 GIF). 빛 더하기 빛은 조각 뒤에 둘 것(앞이면 하얗게 탐).
- Unity 가 열려 있는지 기다릴 땐 창 제목이 아니라 "프로세스가 15초 동안 없음"으로 (스크립트 다시 읽기 중 제목이 바뀌어 잘못 시작했었음).

###  (2026-11-16 저녁 — 1차 수정안 3차 반영 끝)
- 보고 = `1차_수정안_결과_3.html` (키 earthdef-fix3-1116, 캡처 `1차_수정3_캡처/`) — 의견 읽기 `PYTHONUTF8=1 python tools/todo_checks.py 1차_수정안_결과_3.html`.
- 3차: 대장 카피 0.75배(earth_export GK 2.4 → 1.8, Art.cs GuardianHand/GunMuzzle 도 같이) · 관통탄 1.4배 주황 창(SHOT_HEAD shell 176/232) · 벼락 양 끝 가늘게(lightning taper) · 벌은 벌집에서(Combat.HiveHead) · 터렛 아래 속성 색 빛 고리 Fx/pad(보통 그리기 — 빛 더하기는 풀밭에서 하얗게 탐) + 놓일 때 톡 커짐·링·불꽃(TurretUnit.MakePad/Update). 시험 오류 0.

###  (2026-11-16 오후 — 1차 수정안 의견 7개 반영 끝)
- 보고 = `1차_수정안_결과_2.html` (키 earthdef-fix2-1116, 캡처 `1차_수정2_캡처/`) — 의견은 `PYTHONUTF8=1 python tools/todo_checks.py 1차_수정안_결과_2.html`. 결정 대기: y-bee(벌도 벌집에서 나가게?).
- 대장 카피 = 카치건 몸(BODY_D) + 우주복 · 총은 따로(Char/guardian_gun, 피벗 = 뒤 손) → TurretUnit.AimStep 이 적 쪽으로 돌림 · 몸 뒤집기 · 높이 겨누면 뒤로 젖힘(최대 14°, 총은 몸 기준 62°까지 = 주둥이 안 가림) · 쏠 때 몸 반동 없음(총만) · 이동 SmoothDamp(Config Guardian_Smooth). 카드용 한 장 = Char/guardian_ui. 값은 `earth_export.py char` 가 찍는 숫자를 Art.cs Guardian*/Gun* 에.
- 작은 레이저 = 레이저 포에서(Combat hit_laser) · 소형 미사일 = 미사일 터렛에서 · 피해 숫자 = 카치건 방식(Fx.Number key 합치기, 치명 붉은 주황, "치명!" 글자 뺌) · 적 = 위쪽 UI 아래(World.PlayTop, Config Hud_H · Spawn_Below_Hud).
- Unity 가 열려 있으면 `bash tools/compile_check.sh` (카치건 것 복사) 로 컴파일만.

###  (2026-11-16 — 1차 수정안 아트 퀄업 끝)
- 요청 = `요청 사항/1차 수정안.docx` (대장 카피 자세 · 탄 네온 · 미사일 · 전체 마감). 보고 = `1차_수정안_결과.html` (키 earthdef-fix1-1116, 전·뒤 그림 `1차_수정_캡처/`) — 의견은 `PYTHONUTF8=1 python tools/todo_checks.py 1차_수정안_결과.html`.
- 대장 카피: 옆모습 + 레이저 소총 오른쪽 위(로컬 260x300 · 발 y 292 · 몸 x 108 · 총구 GUN_TIP 하나) → 적이 왼쪽이면 flipX (TurretUnit.faceLeft). Art.cs GuardianFoot/Muzzle 값은 earth_art 의 G_* 와 같이 바꿀 것.
- 네온: `Resources/Shaders/SpriteAdd.shader`(빛 더하기, Art.Additive) · Fx.Glow/Sparks/Muzzle · 탄 그림은 꼬리 포함 → 머리 피벗(Art.ShotPivot = earth_export SHOT_HEAD) · 장판은 빛 더하기 빼야 함(겹치면 하얗게 탐).
- 마감: earth_art `WOB`(흔들림 줄임) · `G()` 명암 그라데이션 · `blur()` 빛 번짐 · 그림 전·뒤 모음 `tools/art_compare.py`. 고치기 전 백업 = 세션 스크래치 before_1116 (지워질 수 있음).
- 시험 오류 0 (가디언 몸 돌리기 · 불꽃 · 탄 피벗 등 9줄 추가). 결정 대기: x-bright(빛 세기) · x-nums(피해 숫자 합치기). 여전히 남은 것: 소리 · git(f-git).

</details>

## (지난) 재개 메모 (2026-11-15 저녁 — 1차 구현 끝)
- **1차 끝**: 자동 시험 42줄 통과 · 오류 0 (`bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.Run --play`, 화면 Earth_Defence/Logs/PlayTest/ → 보고용 사본 `1차_캡처/`). 보고 = `1차_구현_결과.html` (키 earthdef-1st-1115) — 의견은 `PYTHONUTF8=1 python tools/todo_checks.py 1차_구현_결과.html`.
- 샘플 2판 = 대장 카피 앞모습 우주인(사용자 참고 링크 느낌, 그림은 새로 그림) — `샘플_화면.html` s-hero2 확인 대기.
- 해석(보고 첫머리): 카드 규칙 원작대로 · 별 4개면 돌파를 골라야 다음 강화 · 새 터렛 = 별 1 · 사거리 x1.3(Range_Scale) · 밸런스는 처음 값(스테이지 1 너무 쉬움).
- **못 한 것: 소리** (1차 범위에 적었음) → 다음 추천 ① 소리 ② 2차. git 은 사용자 확인 대기(f-git).

## 코드 구조
- `Earth_Defence/Assets/Scripts/` Core(Tables · SaveData · Art · **Items**(장비 · 칩 · Loadout 2차)) · Game(Boot(+Game 흐름 · TryStart 스태미나 · UIRoot · Ads[초안]) · World · Battle(+엘리트 난이도 · 떨어지는 장비/칩) · Run(카드 · 별 · 돌파 · 칩 효과) · TurretUnit(+가디언 총 · 2차 5종 쏘기) · TurretIdle(대기 효과 11종) · Attacks · **Attacks2**(2차: 기뢰 · 집중 빔 · 소용돌이 · 불바퀴 · 찌릿 번개) · Combat(피해 공식 · 조건 칩 · 효과) · Enemy(+밀어내기) · Fx · **Meta**(터렛/기지 강화 · 순찰 · 스태미나 · 미션 · 출석 · 터렛 열림)) · UI(UIKit(+Scroll) · Popup · Lobby(위 줄 + 탭 4개: 전투 · 터렛 · 장비 · 미션) · **GearTab** · **MissionTab**(+Settings · Toast · Tutorial) · BattleUI) · Editor(SceneBuilder · PlayTest(+Phase2) · TableConverter · XlsxReader · ArtImport)
- 2차 표: `tools/phase2_tables.py` 가 기존 xlsx 에 **없는 줄 · 칸만 더함**(손으로 고친 값 지킴) + Gear · Chip · Mission.xlsx 새로. 칩 키는 카드와 같은 키(scope turret · all)거나 board · cond · card 키 (PlayTest 가 모르는 키를 잡음)
- 씬엔 카메라 + Boot 만. 씬 다시 만들기 = `bash tools/unity_batch.sh EarthDef.EditorTools.SceneBuilder.BuildAll` (표 변환 포함).
- 표: `Earth_Defence/Table/*.xlsx` (처음 값 `tools/make_tables.py`, --force 는 손으로 고친 값을 지움) · 그림: `tools/earth_export.py` (PowerShell) → Resources/Art.
- 주아 글꼴에 · × → ◀ ▶ ∞ 없음 → 화면 글자에 쓰지 말 것 (PlayTest 가 잡음).

## 무엇
- 참고: `Galaxy Defense 벤치마킹 게임 기획서.pdf`(원작 Galaxy Defense: Fortress TD 를 옮긴 문서) + `참고영상.txt`(유튜브 4개).
- 세로 화면 로그라이크 타워 디펜스 + 방치 성장: 아래 돔 기지 · 위에서 적 · 레벨업 카드 3장 · 별 4개 돌파 · 콤보 카드.
- **원칙**: 시스템만 참고. 게임 이름 · 세계관 · 터렛/카드/적 이름 · 그림 · UI 세부 · 음악은 전부 새로(원작 이름 쓰지 않음, 이름안은 계획 ⑦). 기획서 숫자는 표의 처음 값, 밸런스는 마지막.
- 전투는 고정 시간 간격 + 월드 좌표(화면 크기 무관).

## 폴더
- Unity 프로젝트: `Earth_Defence/` (Unity 6000.0.84f1, URP 2D, 씬 Assets/Scenes/Main.unity) — 에디터 `C:\Program Files\Unity Hub\6000.0.84f1\Editor\Unity.exe`
- **APK (폰 시험용, 11-18)**: 메뉴 지구 방위대 › APK 빌드 (폰에 바로 설치)... 또는 `BATCH_TIMEOUT=2400 bash tools/unity_batch.sh EarthDef.EditorTools.BuildApk.Build`(개발용 빌드 = BuildDev) → `Earth_Defence/Builds/earthdefence-1.0.N[-dev].apk`. 개발용 키 서명 · 패키지 com.zkfpf.earthdefence 는 **임시**(첫 AAB 전에 사용자 결정) · 앱 아이콘 아직 없음(Unity 기본). 빌드 대상은 이제 Android.
- `tools/todo_checks.py` HTML 체크·의견 읽기 (카피바라 타워에서 복사)
- `tools/doodle_kit.py`(화풍 스킬 복사) · `tools/earth_art.py`(게임 그림, **PowerShell 에서** `$env:PYTHONUTF8='1'; python tools/earth_art.py sample`) · `tools/fonts/Jua-Regular.ttf`
- 영상에서 본 것: 터렛 칸 = 가디언 + 4 · 카드 3장 + 광고 새로고침 1/1 · 한 판 약 5분(레벨 20) · 별 4칸 + 단계 숫자.
