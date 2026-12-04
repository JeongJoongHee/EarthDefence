using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 11-30 「밸런스_검증_및_리밸런싱_기획명세」 반영 시험: bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunRework --play
    /// ① 표 ② 피해 공식(곱연산 분리 · 상성 3단계) ③ 던전 기믹 8종 · 적 고유 기믹 ④ 방안 B(첫 카드 · 무료 새로고침) ⑤ 화면 — Logs/PlayTest/rw_*.png
    /// 측정(승률)은 RunBal 의 mode=rework (아래 ReworkMeasure) → Logs/Bal/rework_&lt;label&gt;.json
    /// </summary>
    public partial class PlayTestRunner
    {
        /// <summary>문서 2.1 표: 터렛 Rate · Rate2 · Cooldown</summary>
        const string RwTurret = "guardian:10:0:0.25 rail:70:0:1.5 laser:30:0:7.5 drone:10:0:6.5 hive:20:0:8 missile:15:15:0.65 bolt:50:0:1.5 cannon:55:45:2.2 focus:10:0:9 vortex:30:0:7.5 wheel:30:0:10.5 tesla:40:0:2";      // 12-04 13차 터렛 DPS 개편
        const string RwConfig = "Meteor_Speed_Mul:0.5 Early_Stage_N:0 Early_HP_Mul:1 Mon_HP_Base:80 Mon_HP_Growth:1.085 Mon_Atk_Base:48 Mon_Atk_Growth:1.045 Crash_Mul:4 Elite_HP_Mul:35 Boss_HP_Mul:132 Boss_Atk_Mul:4.5 Run_HP_Ramp:2.6 " +
            "Ten_Stage_HP_Mul:1.08 Chapter_Step_Atk:1.15 Weak_Mul:1.5 Non_Weak_Mul:1 Resist_Mul:1 Spawn_Rate_Start:1.05 Spawn_Rate_End:3.5 Focus_Hold_Max:7 Focus_Base_Ramp_Max:1.2 Guardian_Cd_Lv_Scale:1.25 Cannon_AP_Mul:3.4 " +
            "Cannon_AP_Cd:1.1 Wasp_Mul:8.5 Wasp_Blast:0.5 Shotgun_Pellets:11 Shotgun_Range_Mul:0.25 Charge_Mul:3.2 Melt_Mul:1.75 Refresh_Free:0 Refresh_Ad:2 " +      // 12-04 요청 사항_14: 무료 1번 > 광고
            "Exp_Base:16 Exp_Growth:1.15 Endless_Exp_Mul:1.65 Exp_Per_Stage:0.005 Gim_Titan_Exp_Need:0.72 Meteor_Pour_Reward:0 Guardian_Min_Aff:0 Burn_Time:3 Guardian_Burn_Time:8 Fire_Base_Burn_Sec:2.5 Fire_Base_Burn_Rate:3 Armor_Weaken_Sec:5 Armor_Weaken_Mul:0.3 Gim_Regen:3.5 Gim_Regen_Big:2 Gim_Regen_Burn:35 " +
            "Gim_Shield_Gap:8 Gim_Shield_Pct:28 Gim_Shield_Stop:7 Gim_Shield_Aura:1.4 Gim_Split_Chance:0.25 Chapter_Step_HP:1.07 Gim_Armor_Add:0.25 Gim_Armor_Max:0.6 Gim_Rush_Speed:1.16 Gim_Rush_Crash:1.25 Gim_Rush_Swarm:1.4 Wheel_Trail_Rate:5 " +
            "Guardian_Max_Aff:0 Gim_Split_Slow:0.3 Bolt_Shield_Bonus:1.5 Gim_Split_Slow_Amp:230 Gim_Titan_Boss_HP:3.3 Gim_Blink_Gap:5 Gim_Dodge:0.5 Gim_Hyper_Speed:1.65 Gim_Hyper_Amp:65 Gim_Rush_Break_Amp:135 Gim_Titan_Beam_Amp:200 Drone_Slime_R:1.35 Guardian_X_Max:4.3 Guardian_Move:5.8 Guardian_Smooth:0.34 Missile_Focus_Mul:1.65 Focus_Aoe_Mul:0.35 Mini_Vortex_Mul:0.7";
        /// <summary>문서 2.3: 카드 id:키=값,키=값 (이 키만 있어야 함)</summary>
        const string RwCard = "b_cd:cd=20 r_dmg:dmg=65 r_dmg2:dmg=110 r_up:dmg=55,pierce=3 l_cB2:dmg=75,dur=35 h_cA1:sting=25,slow=20 c_cB1:range=35,armor_pen=35 c_cB2:crit=30,crit_dmg=50 t_cA1:mini_bolt=0.35 t_bA:mini_bolt=0.35 t_cB2:shred=40 r_cB1:split=1 m_bB:focus_missile=1 m_cB1:dmg=80 c_bB:ap_shell=1,pierce=2 b_bA:extra_bolt=0.35 b_cA1:extra_bolt=0.35 v_bA:mini_vortex=0.5 v_cA1:mini_vortex=0.3 w_bB:shred=35,dmg=30 w_cB1:shred=20 h_count:hits=2,cd=10 h_bB:sub_bee=2 d_sub:area=25 d_bB:sub_slime=2 " +
            "g_pierce:pierce=1 r_cB2:split_dmg=30,split_pierce=1 d_acid:slime_dmg=4 r_skewer:skewer=0.4 r_accel:pierce_ramp=15 f_bA:focus_ramp=120 f_cA2:focus_ramp=130 v_crush:crush=10";

        /// <summary>12-02 경험치 재산정 명세 2-3: 적 36종 Exp</summary>
        const string RwExp = "pebble:1 jelly_mini:1 lava_mini:1 crack:3 split:1 lava_slime:1 fire:3 moth:3 spider:3 sdrone:3 frost_mite:3 bomb_rock:3 blink_bug:3 ice:3 iron:3 beetle:3 jelly:3 ufo:3 shooter_ufo:3 shield_bot:3 heal_jelly:3 mirror_cube:3 " +
            "big:30 magma_titan:23 moth_king:35 beetle_steel:35 mother:35 cryo_golem:35 carrier_pod:35 prism_core:35 planet:50 queen:50 frost_emperor:50 mecha_crab:50 ring_wyrm:50 jelly_king:50";

        static double Inv(string s) => double.Parse(s, CultureInfo.InvariantCulture);

        Enemy RwSpawn(string id, Vector2 p, bool hold = true) { var e = B.Spawn(id, p); e.hold = hold; B.Tick(Battle.StepSec); return e; }
        static void Ticks(float sec) { int n = Mathf.CeilToInt(sec * 60); for (int i = 0; i < n; i++) { if (B == null || B.st != Battle.St.Play) return; B.Tick(Battle.StepSec); B.baseHp = B.baseMax; } }
        /// <summary>적이 저절로 안 나오고 경험치도 안 쌓이는 빈 전장 (시험용)</summary>
        IEnumerator RwField(params string[] gims)
        {
            Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
            Game.StartStage(1, 4242); yield return null; Tutorial.CloseCur();
            B.lo.cond.Clear(); B.SetGimmicks(gims); B.stage.weak = ""; B.stage.resist = "";
            foreach (var e in B.enemies) e.dead = true;
            B.Tick(Battle.StepSec);
        }

        IEnumerator ReworkSteps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            var S = SaveData.Cur;
            var font = Object.FindAnyObjectByType<Text>()?.font;
            Lobby.NoIntro = true; Popup.CloseAll();
            S.best = 100; S.stamina = 999; Battle.LastSpeed = 1f;

            // ---------- ① 표 ----------
            {
                var bad = new List<string>();
                foreach (var q in RwTurret.Split(' ')) { var p = q.Split(':'); var r = Tables.TurretById[p[0]]; if (System.Math.Abs(r.rate - Inv(p[1])) > 0.01 || System.Math.Abs(r.rate2 - Inv(p[2])) > 0.01 || System.Math.Abs(r.cd - Inv(p[3])) > 0.001) bad.Add(p[0]); }
                Check(bad.Count == 0, $"터렛 12종 Rate · Rate2 · 쿨 = 명세 2.1 {string.Join(" ", bad)}");
                bad.Clear();
                foreach (var q in RwConfig.Split(' ')) { var p = q.Split(':'); if (System.Math.Abs(Tables.C(p[0], -999) - Inv(p[1])) > 1e-6) bad.Add(p[0] + "=" + Tables.C(p[0], -999)); }
                Check(bad.Count == 0, $"Config {RwConfig.Split(' ').Length}개 = 명세 3.1 · 5.1 {string.Join(" ", bad)}");
                bad.Clear();
                foreach (var q in RwCard.Split(' '))
                {
                    var p = q.Split(':'); var c = Tables.CardById[p[0]]; var want = p[1].Split(',');
                    bool ok = c.stats.Count == want.Length;
                    foreach (var w in want) { var kv = w.Split('='); if (!c.stats.Exists(x => x.key == kv[0] && System.Math.Abs(x.val - Inv(kv[1])) < 1e-6)) ok = false; }
                    if (!ok) bad.Add(p[0]);
                }
                Check(bad.Count == 0 && Tables.CardById["b_cd"].max == 2 && Tables.CardById["g_pierce"].max == 2 && Tables.CardById["c_bB"].desc.Contains("3.4배"), $"카드 결함 10건 + 수치 = 명세 2.3 (숨은 키 없음) {string.Join(" ", bad)}");
                var l1 = Tables.Lv(1); var l45 = Tables.Lv(45);
                Check(l1.dmgBonus == 0 && System.Math.Abs(l45.dmgBonus - 2.64) < 1e-6 && l45.cdMul == 0.76 && Tables.Lv(9).cdMul == 1 && Tables.Lv(10).cdMul == 0.94, $"터렛 레벨: Lv45 피해 +{l45.dmgBonus * 100:0}% · 쿨 x{l45.cdMul}");
                var g45 = new TurretInst { row = Tables.TurretById["guardian"], metaLv = 45 }; g45.Recalc();
                Check(Mathf.Abs(g45.Cooldown - 0.175f) < 0.002f, $"대장 카피 Lv45 쿨 {g45.Cooldown:0.000}초 (x0.70)");
                bad.Clear(); var gid = new HashSet<string>(); var chs = new HashSet<char>(); int two = 0;
                foreach (var st in Tables.Stages)
                {
                    if (st.gimmicks.Length == 0 || st.weak == "" || !string.IsNullOrEmpty(st.resist)) bad.Add("s" + st.stage);      // 12-03 상성 개편: 저항은 비어 있어야 함
                    if (st.gimmicks.Length == 2) two++;
                    foreach (var g in st.gimmicks) { gid.Add(g); if (L.T("gim_" + g) == "gim_" + g || L.T("gimd_" + g) == "gimd_" + g) bad.Add(g); foreach (char ch in L.T("gim_" + g) + L.T("gimd_" + g)) if (ch > ' ' && font && !font.HasCharacter(ch)) chs.Add(ch); }
                    foreach (var c in st.counter) if (!Tables.TurretById.ContainsKey(c)) bad.Add(st.stage + ":" + c);
                    foreach (var e in st.enemies) if (!Tables.Enemies.ContainsKey(e)) bad.Add(st.stage + ":" + e);
                    if (!Tables.Enemies.ContainsKey(st.swarm) || !Tables.Enemies.TryGetValue(st.elite, out var el) || !el.IsElite || !Tables.Enemies.TryGetValue(st.boss, out var bo) || !bo.IsBoss) bad.Add(st.stage + " 무리/엘리트/보스");
                    foreach (char ch in st.name) if (ch > ' ' && font && !font.HasCharacter(ch)) chs.Add(ch);
                }
                Check(bad.Count == 0 && gid.Count == 8 && two == 20, $"스테이지 100개: 기믹 {gid.Count}종 · 복합 {two} · 약점 · 카운터 · 적 있음 · 저항 없음 {string.Join(" ", bad)}");
                Check(chs.Count == 0, $"기믹 글 · 던전 이름 글자가 글꼴에 있음 {string.Join("", chs)}");
                bad.Clear();
                foreach (var kv in new Dictionary<int, double> { [1] = 210, [5] = 473, [10] = 938, [20] = 2734, [30] = 7138, [50] = 36612, [70] = 172828, [100] = 1307550 })
                {   // 명세 3.2 "기준 BaseHP"
                    double hp = Tables.C("Mon_HP_Base") * System.Math.Pow(Tables.C("Mon_HP_Growth"), kv.Key - 1) * Battle.StageHpMul(kv.Key) * (kv.Key % 10 == 0 ? Tables.C("Ten_Stage_HP_Mul", 1) : 1);
                    double ten = (kv.Key % 10 == 0 ? Tables.C("Ten_Stage_HP_Mul", 1) / 1.15 : 1) * (kv.Key == 1 ? 1.00 : kv.Key == 5 ? 1.08 : kv.Key == 10 ? 1.12 : kv.Key == 20 ? 0.97 : 1);     // 명세 3.2 표는 10의 배수에 1.15 — 4차 보정부터 Config 비율만큼
                    if (System.Math.Abs(hp / (kv.Value * Tables.C("Mon_HP_Base") / 210 * ten) - 1) > 0.01) bad.Add($"{kv.Key}:{hp:0}");
                }
                Check(bad.Count == 0, $"기준 BaseHP = 명세 3.2 x {Tables.C("Mon_HP_Base")}/210 · 10의 배수 x {Tables.C("Ten_Stage_HP_Mul")}/1.15 · 12-03 13차 1 x1.00, 5 x1.08, 10 x1.12, 20 x0.97 (8점) {string.Join(" ", bad)}");
            }

            // ---------- ② 피해 공식 ----------
            yield return RwField();
            {
                var t = B.run.turrets[0]; t.picks.Clear(); t.Recalc();
                double R(int lv, string card) { t.metaLv = lv; t.picks.Clear(); double a = MinCalc(t, "moth"); t.picks[card] = 1; t.Recalc(); double b = MinCalc(t, "moth"); t.picks.Clear(); t.Recalc(); t.metaLv = 1; return b / a; }
                double r1 = R(1, "g_dmg"), r45 = R(45, "g_dmg");
                Check(System.Math.Abs(r1 - 1.5) < 0.01 && System.Math.Abs(r45 - 1.5) < 0.01, $"피해 +50% 카드: Lv1 x{r1:0.00} · Lv45 x{r45:0.00} (같음)");
                Tables.SetC("Dmg_Bracket", 0); double old45 = R(45, "g_dmg"); Tables.SetC("Dmg_Bracket", 1);
                Check(old45 < 1.2, $"Dmg_Bracket 0 = 예전 공식 (Lv45 x{old45:0.00})");
                double non0 = MinCalc(t, "moth");
                B.stage.weak = "bolt"; double non = MinCalc(t, "moth"); B.stage.weak = "phys"; double wk = MinCalc(t, "moth"); B.stage.weak = "bolt"; B.stage.resist = "phys"; double rs = MinCalc(t, "moth");
                B.stage.weak = ""; B.stage.resist = "";
                double GClamp(double k) { double lo = Tables.C("Guardian_Min_Aff", 0), hi = Tables.C("Guardian_Max_Aff", 0); if (lo > 0) k = System.Math.Max(k, lo); if (hi > 0) k = System.Math.Min(k, hi); return k; }      // 12-03: 하한 · 상한 0 = 끔
                Check(System.Math.Abs(wk / non0 - GClamp(Tables.C("Weak_Mul"))) < 0.02 && System.Math.Abs(non / non0 - GClamp(Tables.C("Non_Weak_Mul"))) < 0.02 && System.Math.Abs(rs / non0 - GClamp(Tables.C("Resist_Mul"))) < 0.02 && System.Math.Abs(wk / non0 - 1.5) < 0.02 && System.Math.Abs(non / non0 - 1) < 0.02 && System.Math.Abs(rs / non0 - 1) < 0.02, $"대장 카피 상성: 약점 x{wk / non0:0.00} · 비약점 x{non / non0:0.00} · 저항 x{rs / non0:0.00} (하한 {Tables.C("Guardian_Min_Aff")} · 상한 {Tables.C("Guardian_Max_Aff")})");
                double gLo = Tables.C("Guardian_Min_Aff"), gHi = Tables.C("Guardian_Max_Aff"); Tables.SetC("Guardian_Min_Aff", 0); B.stage.resist = "phys"; B.stage.weak = "bolt"; double rs0 = MinCalc(t, "moth"); Tables.SetC("Guardian_Min_Aff", gLo); B.stage.weak = B.stage.resist = "";
                var rl0 = new TurretInst { row = Tables.TurretById["rail"], metaLv = 1 }; rl0.Recalc();
                double rn = MinCalc(rl0, "moth"); B.stage.weak = "bolt"; double rnw = MinCalc(rl0, "moth"); B.stage.resist = "phys"; double rr = MinCalc(rl0, "moth"); B.stage.resist = ""; B.stage.weak = "phys"; double rw = MinCalc(rl0, "moth");
                {   // 8차: 스테이지 약점이 있으면 적 고유 약점은 안 먹음 (보스 planet 은 번개 약점)
                    var bl0 = new TurretInst { row = Tables.TurretById["bolt"], metaLv = 1 }; bl0.Recalc();
                    B.stage.weak = ""; double own = MinCalc(bl0, "planet"), n0 = MinCalc(bl0, "moth") * (1 - Tables.Enemies["planet"].armor) / (1 - Tables.Enemies["moth"].armor); B.stage.weak = "phys"; double cut = MinCalc(bl0, "planet");
                    Check(System.Math.Abs(cut / own - Tables.C("Non_Weak_Mul") / Tables.C("Weak_Mul")) < 0.005, $"스테이지 약점(물리)일 때 번개 → 떠돌이 행성 x{Tables.C("Non_Weak_Mul")} (스테이지 약점 없으면 x{own / n0:0.00})");
                }
                Tables.SetC("Guardian_Max_Aff", 0); double wk0 = MinCalc(t, "moth"); Tables.SetC("Guardian_Max_Aff", gHi); B.stage.weak = B.stage.resist = "";
                Check(System.Math.Abs(rw / rn - Tables.C("Weak_Mul")) < 0.02 && System.Math.Abs(wk0 / non0 - Tables.C("Weak_Mul")) < 0.02 && System.Math.Abs(rw / rn - 1.5) < 0.02, $"약점 1.5배 (12-03) · 상한 끈 대장 카피도 같음: 관통포 약점 x{rw / rn:0.00} · 상한 끄면 대장 카피도 x{wk0 / non0:0.00}");
                Check(System.Math.Abs(rs0 / non0 - Tables.C("Resist_Mul")) < 0.02 && System.Math.Abs(rr / rn - Tables.C("Resist_Mul")) < 0.02 && System.Math.Abs(rnw / rn - Tables.C("Non_Weak_Mul")) < 0.02 && System.Math.Abs(rr / rn - 1) < 0.02 && System.Math.Abs(rnw / rn - 1) < 0.02, $"저항 · 비약점 1배 (12-03): 관통포 비약점 x{rnw / rn:0.00} · 저항 x{rr / rn:0.00} · 하한 끄면 대장 카피도 x{rs0 / non0:0.00}");
            }

            // ---------- ③ 기믹 ----------
            double expKeep = Tables.C("Exp_Base", 8); Tables.SetC("Exp_Base", 1e9);
            double s0 = Tables.C("Spawn_Rate_Start"), s1 = Tables.C("Spawn_Rate_End"), gap0 = Tables.C("Wave_Len"); var gRow = Tables.TurretById["guardian"]; float gr0 = gRow.range;
            Tables.SetC("Spawn_Rate_Start", 0); Tables.SetC("Spawn_Rate_End", 0); Tables.SetC("Wave_Len", 99999); gRow.range = 0.01f;

            float Drop(string id, float sec) { var e = B.Spawn(id, new Vector2(0, 7)); B.Tick(Battle.StepSec); float y = e.Pos.y; Ticks(sec); float d = y - e.Pos.y; e.dead = true; B.Tick(Battle.StepSec); return d; }
            yield return RwField(); float d0 = Drop("pebble", 1f), m0 = Drop("spider", 1f);
            yield return RwField("meteor_rush"); float d1 = Drop("pebble", 1f);
            Check(Mathf.Abs(d1 / d0 - Tables.Cf("Gim_Rush_Speed", 1)) < 0.03f, $"유성 폭격: 운석 속도 x{d1 / d0:0.00}");
            {
                double Crash(string id) { B.baseHp = B.baseMax = 1e7; B.shield = 0; B.immune = 0; var e = B.Spawn(id, new Vector2(0, World.ShieldY + 1.2f)); double a = e.atk, h0 = B.baseHp; for (int i = 0; i < 400 && !e.dead; i++) B.Tick(Battle.StepSec); return (h0 - B.baseHp) / a / B.lo.ReduceMul; }
                double c1 = Crash("pebble"), c2 = Crash("bomb_rock");
                Check(System.Math.Abs(c1 - Tables.C("Crash_Mul") * Tables.C("Gim_Rush_Crash")) < 0.1 && System.Math.Abs(c2 - Tables.C("Crash_Mul") * Tables.C("Gim_Rush_Crash") * 1.3) < 0.13 && L.T("gimd_meteor_rush").Contains($"피해 {System.Math.Round(Tables.C("Crash_Mul") * Tables.C("Gim_Rush_Crash"), 1)}배"), $"유성 폭격: 충돌 x{c1:0.00} (안내 글과 같음) · 화산 폭탄 운석 x{c2:0.00}");
            }
            {   // 12-01 사용자 요청: 운석 속도 x0.5 · 갈수록 쏟아짐
                double sp = Tables.C("Meteor_Speed_Mul"); Tables.SetC("Meteor_Speed_Mul", 1); yield return RwField(); float f1 = Drop("pebble", 1f), fm = Drop("spider", 1f); Tables.SetC("Meteor_Speed_Mul", sp); float f2 = Drop("pebble", 1f), fm2 = Drop("spider", 1f);
                Check(sp == 0.5 && Mathf.Abs(f2 / f1 - 0.5f) < 0.03f && Mathf.Abs(fm2 / fm - 1) < 0.03f && !Tables.Enemies["big"].Falling && !Tables.Enemies["planet"].Falling, $"운석 속도 x{f2 / f1:0.00} · 다른 적은 그대로 x{fm2 / fm:0.00} · 중간 보스와 보스는 그대로");
                B.time = 0; float p0 = B.PourMul; B.time = 105; float p1 = B.PourMul; B.time = 210; float p2 = B.PourMul; B.time = 1;
                Check(Mathf.Abs(p0 - 1) < 1e-3f && p1 > 1.2f && p2 > p1 + 0.5f && Mathf.Abs(p2 - Tables.Cf("Meteor_Pour_Mul")) < 1e-3f, $"쏟아지는 배수: 시작 x{p0:0.0} → 105초 x{p1:0.0} → 210초 x{p2:0.0}");
                double g0 = B.goldGot; var q = RwSpawn("pebble", new Vector2(0, 4)); q.pour = true; Combat.Raw(q, q.hp + 1, false, B.run.turrets[0]); B.Tick(Battle.StepSec); double g1 = B.goldGot; var q2 = RwSpawn("pebble", new Vector2(0, 4)); Combat.Raw(q2, q2.hp + 1, false, B.run.turrets[0]); B.Tick(Battle.StepSec);
                Check(System.Math.Abs(g1 - g0) < 1e-6 + Tables.C("Meteor_Pour_Reward") && B.goldGot > g1, "덤 운석은 골드가 없음 · 본래 운석은 그대로");
            }
            yield return RwField("hyper_rush"); float m1 = Drop("spider", 0.8f) / 0.8f;
            Check(Mathf.Abs(m1 / m0 - Tables.Cf("Gim_Hyper_Speed", 1.65f)) < 0.05f, $"초고속 쇄도: 속도 x{m1 / m0:0.00}");
            {
                var e = RwSpawn("moth", new Vector2(0, 3)); var t = B.run.turrets[0]; e.hp = e.maxHp = 1e9;
                double Calc() { double b = double.MaxValue; for (int i = 0; i < 40; i++) { double d = Combat.Calc(t, e, 100, out bool cr); if (!cr) b = System.Math.Min(b, d); } return b; }
                double a0 = Calc(); e.HoldSlow(0.35f, 5f); double a1 = Calc();
                Check(System.Math.Abs(a1 / a0 - (1 + Tables.C("Gim_Hyper_Amp", 65) / 100.0)) < 0.01, $"초고속 쇄도: 둔화 30% 이상 받는 피해 x{a1 / a0:0.00}");
            }
            yield return RwField("regen_swarm");
            {
                var e = RwSpawn("moth", new Vector2(0, 3)); e.hp = e.maxHp * 0.5; double h0 = e.hp; Ticks(2f); double up = (e.hp - h0) / e.maxHp * 100;
                e.Burn(1e-6, 5f, null); double h1 = e.hp; var t = B.run.turrets[0]; Ticks(1f); double up2 = (e.hp - h1) / e.maxHp * 100;
                double b1 = double.MaxValue, b2 = double.MaxValue;
                for (int i = 0; i < 40; i++) { double d = Combat.Calc(t, e, 100, out bool cr); if (!cr) b1 = System.Math.Min(b1, d); }
                var e2 = RwSpawn("moth", new Vector2(1.5f, 3)); e2.hp = e2.maxHp;
                for (int i = 0; i < 40; i++) { double d = Combat.Calc(t, e2, 100, out bool cr); if (!cr) b2 = System.Math.Min(b2, d); }
                Check(System.Math.Abs(up - 2 * Tables.C("Gim_Regen")) < 0.3 && up2 <= 0.001 && System.Math.Abs(b1 / b2 - 1 - Tables.C("Gim_Regen_Burn") / 100) < 0.02, $"재생 군체: 2초에 +{up:0.0}% · 화상 중 +{up2:0.00}% · 화상 받는 피해 x{b1 / b2:0.00}");
                var bo = RwSpawn("queen", new Vector2(0, 5)); bo.hp = bo.maxHp * 0.8; double bh = bo.hp; Ticks(1f);
                Check(System.Math.Abs((bo.hp - bh) / bo.maxHp * 100 - Tables.C("Gim_Regen_Big")) < 0.1, $"재생 군체: 보스 1초 +{(bo.hp - bh) / bo.maxHp * 100:0.0}%");
            }
            yield return RwField("shield_wall");
            {
                Enemy.ShieldsMade = 0; Enemy.ShieldsBroken = 0;
                var bo = RwSpawn("queen", new Vector2(0, 5)); var mo = RwSpawn("moth", new Vector2(3, 5)); Ticks(Tables.Cf("Gim_Shield_Gap", 12) + 0.2f);
                double sh = bo.eShield / bo.maxHp * 100, hp0 = bo.hp; bo.Damage(bo.maxHp * 0.1); bool absorbed = System.Math.Abs(bo.hp - hp0) < 1e-6;
                bo.Paralyze(1f); bool broke = bo.eShield == 0 && bo.ShieldStopped && !bo.Paralyzed;
                Check(System.Math.Abs(sh - Tables.C("Gim_Shield_Pct")) < 0.1 && absorbed && broke && mo.eShield == 0, $"에너지 방벽: 보스 보호막 {sh:0}% · 피해 먼저 받음 · 마비에 깨짐 + 7초 정지 · 일반 적은 없음");
                var sb = RwSpawn("shield_bot", new Vector2(-2, 3)); var near = RwSpawn("pebble", new Vector2(-1.2f, 3)); near.hold = true; Ticks(Tables.Cf("Gim_Shield_Gap", 12) + 0.2f);
                Check(sb.eShield > 0 && near.eShield > 0, $"보호막 위성: 자신 {sb.eShield / sb.maxHp * 100:0}% + 둘레 적 {near.eShield / near.maxHp * 100:0}%");
                yield return Wait(0.2f); Capture("rw_1_shield");
            }
            yield return RwField("split_flood");
            {
                int n0 = B.enemies.Count; var e = RwSpawn("split", new Vector2(0, 3)); Combat.Raw(e, e.hp + 1, false, B.run.turrets[0]); B.Tick(Battle.StepSec); B.Tick(Battle.StepSec);
                int mini = B.enemies.FindAll(x => !x.dead && x.row.id == "jelly_mini").Count;
                Battle.GimSplits = 0; for (int i = 0; i < 200; i++) { var m = B.Spawn("moth", new Vector2(0, 5)); B.Tick(Battle.StepSec); Combat.Raw(m, m.hp + 1, false, B.run.turrets[0]); foreach (var x in B.enemies) if (x.row.id == "jelly_mini") x.dead = true; B.Tick(Battle.StepSec); }
                Check(mini == 3 && Battle.GimSplits > 200 * Tables.C("Gim_Split_Chance") * 0.4 - 1 && Battle.GimSplits < 200 * Tables.C("Gim_Split_Chance") * 1.8 + 3, $"분열 증식: 분열 젤리 {mini}마리로 · 일반 적 200 처치에 꼬마 {Battle.GimSplits} ({Tables.C("Gim_Split_Chance") * 100:0}%)");
            }
            yield return RwField("split_flood");
            {   // 5차: 둔화 카운터
                var e = RwSpawn("moth", new Vector2(0, 3)); var t = B.run.turrets[0]; e.hp = e.maxHp = 1e9;
                double Calc() { double b = double.MaxValue; for (int i = 0; i < 40; i++) { double d = Combat.Calc(t, e, 100, out bool cr); if (!cr) b = System.Math.Min(b, d); } return b; }
                double a0 = Calc(); e.HoldSlow(0.2f, 5f); double a2 = Calc(); e.HoldSlow(0.3f, 5f); double a1 = Calc(); e.dead = true;
                Check(System.Math.Abs(a1 / a0 - 1 - Tables.C("Gim_Split_Slow_Amp") / 100) < 0.01 && System.Math.Abs(a2 / a0 - 1) < 0.01, $"분열 증식: 둔화 30% 적 받는 피해 x{a1 / a0:0.00} · 20% 는 x{a2 / a0:0.00}");
                int Mini() { foreach (var x in B.enemies) x.dead = true; B.Tick(Battle.StepSec); var q = RwSpawn("split", new Vector2(0, 3)); q.HoldSlow(0.3f, 5f); Combat.Raw(q, q.hp + 1, false, t); B.Tick(Battle.StepSec); B.Tick(Battle.StepSec); return B.enemies.FindAll(x => !x.dead && x.row.id == "jelly_mini").Count; }
                int mSlow = Mini(); double am = Tables.C("Gim_Split_Slow_Amp"); Tables.SetC("Gim_Split_Slow_Amp", 0); int m0s = Mini(); Tables.SetC("Gim_Split_Slow_Amp", am);
                Check(mSlow == 2 && m0s == 3, $"분열 증식: 둔화 중 분열 {mSlow}마리 (끄면 {m0s}마리)");
            }
            yield return RwField("heavy_armor");
            {
                var e = RwSpawn("moth", new Vector2(0, 3)); var b2 = RwSpawn("beetle_steel", new Vector2(2, 5)); float a0 = e.Armor, a1 = b2.Armor; b2.StripArmor();
                Check(Mathf.Abs(a0 - Tables.Cf("Gim_Armor_Add", 0)) < 1e-3f && Mathf.Abs(a1 - Mathf.Min(Tables.Cf("Gim_Armor_Max", 0.6f), b2.row.armor + Tables.Cf("Gim_Armor_Add", 0))) < 1e-3f && b2.Armor == 0, $"중장갑 요새: 장갑 +{a0:0.00} · 상한 {a1:0.00} · 장갑 분쇄 뒤 {b2.Armor:0}");
            }
            // ---------- 2차 보정 (11-30 밤): 기본 카운터 3종 · 화상/버닝 시간 ----------
            TurretInst Inst(string id) { var q = new TurretInst { row = Tables.TurretById[id], metaLv = 1 }; q.Recalc(); return q; }
            yield return RwField();
            {
                var e = RwSpawn("moth", new Vector2(0, 3)); e.hp = e.maxHp = 1e9;
                Combat.Hit(Inst("missile"), e, 1); bool b1 = e.Burning; Ticks(2.3f); bool b2 = e.Burning; Ticks(0.3f); bool b3 = e.Burning;
                Combat.Hit(Inst("wheel"), e, 1); bool w = e.Burning; Ticks(2.7f);
                double h0 = e.hp; Combat.Hit(Inst("missile"), e, 0.0001); Ticks(2.7f); double pct = (h0 - e.hp) / Combat.Atk * 100;
                var e2 = RwSpawn("moth", new Vector2(1.5f, 3)); e2.hp = e2.maxHp = 1e9; Combat.Hit(Inst("rail"), e2, 1); bool noBurn = !e2.Burning;
                bool noProc; Combat.Hit(Inst("rail"), e2, 1, false); noProc = !e2.Burning; Combat.Hit(Inst("missile"), e2, 1, false); noProc &= e2.Burning; Ticks(2.7f);
                Check(b1 && b2 && !b3 && w && noBurn && noProc && System.Math.Abs(pct - Tables.C("Fire_Base_Burn_Rate") * 2.5) < 7 * Tables.C("Fire_Base_Burn_Rate") / 12, $"불 속성 기본 화상: 미사일 · 불바퀴 2.5초 (총 공격력 {pct:0.0}% = {Tables.C("Fire_Base_Burn_Rate")} x 2.5) · 폭발(곁가지)도 · 관통포는 없음");      // 12-04 13차: 표 값으로
                e.Burn(Combat.Atk * 0.4, 3f, null); Ticks(0.2f); h0 = e.hp; Combat.Hit(Inst("missile"), e, 0.0001); Ticks(1f); double strong = (h0 - e.hp) / Combat.Atk * 100; Ticks(1.5f); bool still = e.Burning;
                Check(strong > 35 && still, $"센 화상(40%/초 · 3초)에 기본 화상이 덮여도 유지: 1초 {strong:0}% · 2.7초 뒤에도 타는 중 {still}");
                Tables.SetC("Fire_Base_Burn_Sec", 0); Ticks(1f); Combat.Hit(Inst("missile"), e2, 1); bool off = !e2.Burning; Tables.SetC("Fire_Base_Burn_Sec", 2.5);
                Check(off, "Fire_Base_Burn_Sec 0 = 끔");
            }
            yield return RwField();
            {   // 3차: 단일 집중 유도탄 = 직격 + 작은 충격파 (둘레 적도 맞음)
                Force("new_missile"); Force("m_bB"); var mi = B.run.Get("missile");
                var e = RwSpawn("moth", new Vector2(0, 4)); e.hp = e.maxHp = 1e12; var n = RwSpawn("moth", new Vector2(0.9f, 4)); n.hp = n.maxHp = 1e12;
                Ticks(9f);
                bool both = e.hp < 1e12 && n.hp < 1e12; Check(both, $"집중 유도탄 작은 충격파: 노린 적 -{1e12 - e.hp:0} · 옆 적 -{1e12 - n.hp:0}");
            }
            yield return RwField("shield_wall");
            {
                var bo = RwSpawn("queen", new Vector2(0, 5)); bo.maxHp = bo.hp = 1e9; bo.GiveShield(); double s0v = bo.eShield;
                Combat.Hit(Inst("rail"), bo, 1); bool keep = bo.eShield > 0;
                double h0 = bo.hp; Combat.Seed(11); Combat.Hit(Inst("bolt"), bo, 100, false); double dBreak = h0 - bo.hp; bool broke = bo.eShield == 0 && bo.hp < h0 && bo.ShieldStopped;
                double h1b = bo.hp; Combat.Seed(11); Combat.Hit(Inst("bolt"), bo, 100, false); double dPlain = h1b - bo.hp;
                Check(System.Math.Abs(dBreak / dPlain - 1 - Tables.C("Bolt_Shield_Bonus")) < 0.005, $"번개 보호막 파쇄 보너스: 보호막이 있을 때 x{dBreak / dPlain:0.000}");
                Ticks(7.2f); bool again = !bo.ShieldStopped; bo.GiveShield(); Combat.Hit(Inst("tesla"), bo, 1); bool ts0 = bo.eShield == 0;
                Check(s0v > 0 && keep && broke && again && ts0, "에너지 방벽: 벼락탑 · 찌릿 코일은 카드 없이 보호막을 바로 깸 (피해도 그대로) · 관통포는 못 깸 · 7초 뒤 다시");
            }
            yield return RwField("heavy_armor");
            {
                var e = RwSpawn("moth", new Vector2(0, 3)); e.hp = e.maxHp = 1e9; float a0 = e.Armor; Combat.Hit(Inst("tesla"), e, 1); float a1 = e.Armor; Ticks(4.8f); float a2 = e.Armor; Ticks(0.4f); float a3 = e.Armor;
                var e2 = RwSpawn("moth", new Vector2(2, 3)); e2.hp = e2.maxHp = 1e9; Combat.Hit(Inst("bolt"), e2, 1); bool only = e2.Armor == a0;
                e2.StripArmor(); Combat.Hit(Inst("tesla"), e2, 1); Ticks(5.5f);
                Check(Mathf.Abs(a1 - a0 * 0.3f) < 1e-4f && a2 == a1 && a3 == a0 && only && e2.Armor == 0, $"찌릿 코일 장갑 약화: {a0:0.00} → {a1:0.000} (5초) → {a3:0.00} · 벼락탑은 없음 · 장갑 분쇄는 끝까지 0");
            }
            Check(Tables.Enemies["jelly_king"].T("regen") == 0 && string.IsNullOrEmpty(Tables.Enemies["jelly_king"].resist) && Tables.Enemies["heal_jelly"].T("regen") == 2f && Tables.Enemies["frost_emperor"].T("regen") == 1f && Mathf.Abs(Tables.Enemies["mecha_crab"].armor - 0.1f) < 1e-4f && Mathf.Abs(Tables.Enemies["jelly_mini"].speed - 1.15f) < 1e-4f && Tables.Stage(5).enemies.Length == 3 && Tables.Stage(5).enemies[2] == "sdrone" && Tables.Stage(15).enemies[2] == "lava_slime", "젤리 황제 재생 · 저항 없음 · 회복 젤리 2% · 빙하 황제 1% · 집게 요새 게 장갑 0.10 · 꼬마 젤리 속도 1.15 · 스테이지 5 정찰 드론(15 는 용암 젤리)");
            {   // 12-02 11차 #13: 버닝 = 기본 코스튬(우주 대원) 액티브 — 지속 = Look 표 Skill_Dur
                float dur = B.costume != null ? B.costume.skillDur : 6f;
                B.skillCdG = 0; bool used = B.UseBurn(); Ticks(dur - 0.4f); bool on = B.Burning; Ticks(0.6f);
                Check(used && on && !B.Burning && Mathf.Abs(dur - Tables.Cf("Burn_Time", 3f)) > 0.5f, $"버닝 {dur}초 (코스튬 Skill_Dur) · 적 화상 {Tables.Cf("Burn_Time", 3f)}초 (Burn_Time) 나뉨");
            }
            yield return RwField("titan_boss");
            {
                var times = B.EliteTimes; var el = RwSpawn("big", new Vector2(0, 4)); var p0 = el.Pos; el.Knock(2f); el.Pull(new Vector2(3, 8), 1f);
                var bo = B.Spawn("queen", new Vector2(0, 6)); B.SetGimmicks(); var bo2 = B.Spawn("queen", new Vector2(0, 6));
                Check(times.Length == 3 && times[0] == 60 && times[2] == 165 && (el.Pos - p0).sqrMagnitude < 1e-6f && System.Math.Abs(bo.maxHp / bo2.maxHp - Tables.C("Gim_Titan_Boss_HP")) < 0.001, $"거대 괴수: 엘리트 {string.Join("/", times)}초 · 안 밀림 · 보스 체력 x{bo.maxHp / bo2.maxHp:0.00}");
                bo.dead = bo2.dead = true;
            }
            yield return RwField();
            {   // 12-03 상성개편 2차: 유성 폭격 = 관통포 · 대포 피해 + · 거대 괴수 = 엘리트 · 보스에 집중 빔 · 레이저 피해 +
                double Mn(TurretInst q, Enemy x) { double b = double.MaxValue; for (int i = 0; i < 40; i++) { double d = Combat.Calc(q, x, 100, out bool cr); if (!cr) b = System.Math.Min(b, d); } return b; }
                double Rt(string gim, string tid, Enemy x) { var q = Inst(tid); B.SetGimmicks(); double a = Mn(q, x); B.SetGimmicks(gim); double b = Mn(q, x); B.SetGimmicks(); return b / a; }
                var pe = RwSpawn("pebble", new Vector2(0, 4)); pe.hp = pe.maxHp = 1e9;
                double ka = 1 + Tables.C("Gim_Rush_Break_Amp") / 100, rRail = Rt("meteor_rush", "rail", pe), rCan = Rt("meteor_rush", "cannon", pe), rGu = Rt("meteor_rush", "guardian", pe), rLa = Rt("meteor_rush", "laser", pe);
                Check(ka > 1 && System.Math.Abs(rRail - ka) < 0.01 && System.Math.Abs(rCan - ka) < 0.01 && System.Math.Abs(rGu - 1) < 0.01 && System.Math.Abs(rLa - 1) < 0.01, $"유성 폭격: 관통포 x{rRail:0.00} · 쾅쾅 대포 x{rCan:0.00} · (표 x{ka:0.00}) · 대장 카피 x{rGu:0.00} · 레이저 x{rLa:0.00}");
                var qn = RwSpawn("queen", new Vector2(0, 6)); qn.hp = qn.maxHp = 1e12; var mo = RwSpawn("moth", new Vector2(2, 4)); mo.hp = mo.maxHp = 1e9;
                double kt = 1 + Tables.C("Gim_Titan_Beam_Amp") / 100, fQ = Rt("titan_boss", "focus", qn), lQ = Rt("titan_boss", "laser", qn), fM = Rt("titan_boss", "focus", mo), rQ = Rt("titan_boss", "rail", qn);
                Check(kt > 1 && System.Math.Abs(fQ - kt) < 0.01 && System.Math.Abs(lQ - kt) < 0.01 && System.Math.Abs(fM - 1) < 0.01 && System.Math.Abs(rQ - 1) < 0.01, $"거대 괴수: 보스에 집중 빔 x{fQ:0.00} · 레이저 x{lQ:0.00} (표 x{kt:0.00}) · 일반 적 x{fM:0.00} · 관통포 → 보스 x{rQ:0.00}");
                pe.dead = qn.dead = mo.dead = true;
            }
            Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll(); Game.StartStage(7, 77); yield return null; Tutorial.CloseCur();
            { int seen = 0; foreach (var tt in B.EliteTimes) { B.time = tt - 0.05f; B.Tick(Battle.StepSec * 6); B.Tick(Battle.StepSec); if (B.enemies.Exists(x => x.row.IsElite)) seen++; foreach (var x in B.enemies) x.dead = true; B.Tick(Battle.StepSec); } Check(seen == 3, $"스테이지 7 (거대 괴수): 엘리트 {seen}번 나옴"); }
            yield return RwField("phase_blink");
            {
                Enemy.Blinks = 0; Enemy.Misses = 0; var e = B.Spawn("ufo", new Vector2(0, 7)); B.Tick(Battle.StepSec); Ticks(6.5f);
                int bl = Enemy.Blinks; e.dead = true; var f = RwSpawn("mirror_cube", new Vector2(0, 2)); f.hp = f.maxHp = 1e12;
                var rl = new TurretInst { row = Tables.TurretById["rail"], metaLv = 1 }; rl.Recalc();
                int hit = 0, shot = 300;
                for (int i = 0; i < shot; i++) { var p = new Projectile(rl, "shell", f.Pos + Vector2.down * 1.2f, Vector2.up, 30f, 1, 0); p.onHit = (q, x) => hit++; B.Add(p); B.Tick(Battle.StepSec); B.Tick(Battle.StepSec); B.Tick(Battle.StepSec); B.Tick(Battle.StepSec); }
                Ticks(0.3f); float miss = 1 - hit / (float)shot; int h2 = 0;
                for (int i = 0; i < 60; i++) { var p = new Projectile(rl, "missile", f.Pos + Vector2.down * 1.2f, Vector2.up, 20f, 1, 0) { turn = 5f, target = f }; p.onHit = (q, x) => h2++; B.Add(p); for (int k = 0; k < 6; k++) B.Tick(Battle.StepSec); }
                Ticks(0.3f);
                Check(bl > 0 && Mathf.Abs(miss - Mathf.Max(Tables.Cf("Gim_Dodge"), 0.4f)) < 0.12f && h2 == 60, $"광학 점멸: 순간이동 {bl}번 · 직선 탄 빗나감 {miss * 100:0}% ({Tables.Cf("Gim_Dodge") * 100:0}%) · 유도 탄 {h2}/60 맞음");
            }
            yield return RwField();
            {
                Enemy.Chills = 0; Enemy.RangedShots = 0; Force("new_rail");
                var m = B.Spawn("frost_mite", new Vector2(0, World.ShieldY + 1.6f)); Ticks(3f); int ch = Enemy.Chills; m.dead = true;
                B.LabRemove(1);      // 관통포를 빼야 시험 적을 안 쏨
                var u = B.Spawn("shooter_ufo", new Vector2(0, World.ShieldY + 4.5f)); u.hp = u.maxHp = 1e12; Ticks(6f); float rem = u.Remain; u.dead = true; B.Tick(Battle.StepSec);
                Check(ch == 1 && Enemy.RangedShots > 1 && rem > 1.5f, $"서리 진드기: 터렛 쿨 +1초 {ch}번 · 레이저 정찰선: 방어막 {rem:0.0}칸 앞에서 {Enemy.RangedShots}번 사격");
                var hj = RwSpawn("heal_jelly", new Vector2(0, 3)); hj.maxHp = 1e9; hj.hp = 5e8; double h0 = hj.hp; Ticks(1f); double jh = (hj.hp - h0) / hj.maxHp * 100; hj.dead = true;
                var ls = RwSpawn("lava_slime", new Vector2(0, 3)); Combat.Raw(ls, ls.hp + 1, false, B.run.turrets[0]); B.Tick(Battle.StepSec); B.Tick(Battle.StepSec);
                int lm = B.enemies.FindAll(x => !x.dead && x.row.id == "lava_mini").Count;
                Check(System.Math.Abs(jh - 2) < 0.2 && lm == 2, $"회복 젤리 1초 +{jh:0.0}% · 용암 젤리 → 꼬마 불똥 {lm}");
                // 코일: 보스 혼자 → 과부하 1번
                foreach (var x in B.enemies) x.dead = true; B.Tick(Battle.StepSec);
                var bo = RwSpawn("planet", new Vector2(0, 2)); bo.hp = bo.maxHp = 1e12; TeslaBolt.Overloads = 0; TeslaBolt.LastJumps = 0;
                var ts = new TurretInst { row = Tables.TurretById["tesla"], metaLv = 1 }; ts.Recalc(); ts.dmgDone = 0;
                B.Add(new TeslaBolt(ts, bo, new Vector2(0, -2), 0.2f, 2, 100, 0.9f)); Ticks(1f);
                Check(TeslaBolt.Overloads == 1 && TeslaBolt.LastJumps == 2, $"찌릿 코일: 보스 혼자면 과부하 {TeslaBolt.Overloads}번 (맞힘 {TeslaBolt.LastJumps}번 = 100% + 70%)");
            }
            Tables.SetC("Spawn_Rate_Start", s0); Tables.SetC("Spawn_Rate_End", s1); Tables.SetC("Wave_Len", gap0); gRow.range = gr0;
            Tables.Load(true);      // 스테이지 약점 등 시험 중 바꾼 것 되돌림

            // ---------- ④ 방안 B ----------
            {
                int ok = 0, all = 0; var miss = new List<string>();
                for (int st = 1; st <= 12; st++)
                {
                    S.best = st - 1;
                    for (int sd = 0; sd < 12; sd++)
                    {
                        var run = new Run(9000 + st * 100 + sd); var row = Tables.Stage(st); var of = run.Roll(3); run.EnsureCounter(of, row); all++;
                        if (of.Count == 3 && of.Exists(c => c.kind == "new" && (Tables.TurretById[c.turret].elem == row.weak || System.Array.IndexOf(row.counter, c.turret) >= 0))) ok++; else miss.Add(st.ToString());
                    }
                }
                Check(ok == all, $"첫 카드에 약점/추천 터렛 1장: 스테이지 1~12 x 12 = {ok}/{all} {string.Join(",", miss)}");
                S.best = 100;
                Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll(); Game.StartStage(1, 5150); yield return null; Tutorial.CloseCur();
                Tables.SetC("Exp_Base", 8); B.GainExp(50); B.Tick(Battle.StepSec); yield return Wait(0.4f);
                var fits = B.offer.Exists(c => c.kind == "new" && (Tables.TurretById[c.turret].elem == "phys"));
                Check(B.st == Battle.St.Pick && fits && B.run.refreshFree == 0 && B.run.refreshAd == 2, $"첫 레벨업: 물리 터렛 카드 있음 · 무료 새로고침 {B.run.refreshFree} (요청 사항_14 = 0) · 광고 {B.run.refreshAd}");
                Capture("rw_2_first_pick");
                B.Refresh(); yield return Wait(0.3f);
                Check(B.run.refreshAd == 1 && B.CanRefresh && B.offer.Exists(c => c.kind == "new" && Tables.TurretById[c.turret].elem == "phys"), "광고 새로고침 뒤에도 첫 카드 보장 · 광고 1번 남음");
                Capture("rw_3_refresh_ad");
            }
            Tables.SetC("Exp_Base", expKeep);

            // ---------- ④-2 경험치 (12-02 재산정) ----------
            {
                var bad = new List<string>(); var want = RwExp.Split(' ');
                foreach (var q in want) { var p = q.Split(':'); if (!Tables.Enemies.TryGetValue(p[0], out var er) || er.exp != int.Parse(p[1])) bad.Add(p[0]); }
                foreach (var er in Tables.Enemies.Values) if (er.IsElite && er.exp + (string.IsNullOrEmpty(er.split) ? 0 : er.splitN * Tables.Enemies[er.split].exp) != 35) bad.Add(er.id + " 실질");
                Check(bad.Count == 0 && want.Length == Tables.Enemies.Count, $"적 경험치 {want.Length}종 = 명세 2-3 · 엘리트 실질 35 {string.Join(" ", bad)}");
                bad.Clear(); double sum = 0; int[] tbl = { 16, 19, 22, 25, 28, 33, 38, 43, 49, 57, 65, 75, 86, 99, 114, 131, 150, 173, 199 };      // 12-03 상성 · 경험치 개편 1차 (16 · 1.15)
                for (int lv = 1; lv <= 19; lv++) { sum += Battle.Need(lv); if (Battle.Need(lv) != tbl[lv - 1]) bad.Add($"{lv}:{Battle.Need(lv)}"); }
                Check(bad.Count == 0 && sum == 1422, $"레벨별 필요 경험치 = 12-03 명세 1절 (합 {sum:0}) {string.Join(" ", bad)}");
                // 판에서 실제로 쓰는 값: 스테이지 1 · 7(거대 괴수) · 100 · 끔 · 무한 · 엘리트 군단
                var got = new Dictionary<string, List<double>>();
                foreach (var (nm, st, md, per, titan) in new[] { ("1", 1, "stage", 0.005, 0.72), ("7", 7, "stage", 0.005, 0.72), ("100", 100, "stage", 0.005, 0.72), ("7끔", 7, "stage", 0.0, 1.0), ("무한", 5, "endless", 0.005, 0.72), ("군단", 7, "survival", 0.005, 0.72) })
                {
                    Tables.SetC("Exp_Per_Stage", per); Tables.SetC("Gim_Titan_Exp_Need", titan);
                    Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll(); Game.StartStage(st, 31, false, md); Tutorial.CloseCur();
                    var l = got[nm] = new List<double>(); for (int lv = 1; lv <= 19; lv++) { l.Add(B.need); B.GainExp(B.need); }
                    Check(B.level == 20, $"경험치 {nm}: 필요한 만큼 얻으면 20레벨 (Lv{B.level} · 합 {System.Linq.Enumerable.Sum(l):0})");
                }
                Tables.SetC("Exp_Per_Stage", 0.005); Tables.SetC("Gim_Titan_Exp_Need", 0.72);
                bad.Clear(); bool titanOn = System.Array.IndexOf(Tables.Stage(7).gimmicks, "titan_boss") >= 0, titan100 = System.Array.IndexOf(Tables.Stage(100).gimmicks, "titan_boss") >= 0;
                for (int lv = 1; lv <= 19; lv++)
                {
                    double n = tbl[lv - 1]; int i = lv - 1;
                    if (got["1"][i] != n || got["7끔"][i] != n || got["군단"][i] != n) bad.Add("그대로" + lv);
                    if (got["7"][i] != (lv < 3 ? n : System.Math.Ceiling(n * 1.03 * 0.72))) bad.Add("7:" + lv);
                    if (got["100"][i] != (lv < 3 ? n : System.Math.Ceiling(n * 1.495))) bad.Add("100:" + lv);
                    if (System.Math.Abs(got["무한"][i] - n * (lv >= Tables.Ci("Endless_Exp_From", 5) ? 1.65 : 1)) > 1e-6) bad.Add("무한" + lv);
                }
                Check(bad.Count == 0 && titanOn && !titan100, $"Lv3 부터만 스테이지 · 거대 괴수 보정 (스테이지 100 Lv3 {got["100"][2]} · 스테이지 7 Lv19 {got["7"][18]}) · 끄면 예전 식 {string.Join(" ", bad)}");
            }

            // ---------- ⑤ 화면 ----------
            {
                foreach (int st in new[] { 1, 8, 84 })
                {
                    Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
                    S.stage = st; S.elite = false; Game.Lobby.Refresh(); yield return Wait(0.5f);
                    Game.Lobby.ShowStageInfo(); yield return Wait(0.3f);   // 12-04 요청 사항_14: 기믹 · 적 · 약점은 [스테이지 정보] 팝업으로 옮김
                    var row = Tables.Stage(st); bool bars = true; foreach (var g in row.gimmicks) if (!GameObject.Find("Gim_" + g)) bars = false;
                    var fitOk = true; foreach (var t in GameObject.Find("Dungeon").GetComponentsInChildren<Text>()) if (t.preferredWidth > t.rectTransform.rect.width + 4) fitOk = false;
                    // 12-02 11차 #3: 추천 터렛은 화면에서 뺌 · 일반 몬스터 · 중간 보스 · 보스 가운데 · 약점 배지
                    bool noCounter = true; foreach (var c in row.counter) if (GameObject.Find("Counter_" + c)) noCounter = false;
                    var card = GameObject.Find("StageCard").GetComponent<RectTransform>();
                    var ens = GameObject.Find("StageInfoBody/EnemyBox/Enemies").GetComponent<RectTransform>();
                    float minX = 1e9f, maxX = -1e9f; foreach (RectTransform c in ens) if (c.name.StartsWith("E_")) { minX = Mathf.Min(minX, c.anchoredPosition.x); maxX = Mathf.Max(maxX, c.anchoredPosition.x + c.sizeDelta.x); }
                    bool mid(string n) { var r = GameObject.Find("StageInfoBody/EnemyBox/" + n)?.GetComponent<RectTransform>(); return r == null || Mathf.Abs(r.anchoredPosition.x + r.sizeDelta.x / 2 - 480) < 1f; }
                    var wb = GameObject.Find("WeakBadge");
                    bool weakOk = string.IsNullOrEmpty(row.weak) || (wb && wb.GetComponentInChildren<Text>().text == L.T("gim_weak") && System.Array.Exists(wb.GetComponentsInChildren<Text>(), x => x.text.Contains("x1.5")));
                    weakOk &= GameObject.Find("ResistBadge") == null;      // 12-03 상성 개편: 저항 배지 안 보임
                    Check(bars && fitOk && GameObject.Find("DungeonRow") && noCounter && Mathf.Abs((minX + maxX) / 2 - 480) < 1f && mid("EliteBox") && mid("BossBox") && weakOk && card.sizeDelta.y <= 500,
                          $"로비 스테이지 {st}: 기믹 {row.GimmickName} · 글이 칸 안 · 추천 터렛 없음 · 적 · 중간 보스 · 보스 가운데 · 약점 배지 x1.5 · 저항 배지 없음 · 칸 높이 {card.sizeDelta.y:0}");
                    if (st == 8)
                    {   // 스테이지 약점이 있으면 적 칸 아래 약점 띠는 뺌 (아래 약점 배지 하나로)
                        int n = 0; foreach (RectTransform c in ens) if (c.name == "Weak") n++;
                        string normal = GameObject.Find("Gim_" + row.gimmicks[0]).GetComponentInChildren<Text>().text;
                        S.SetStars(st, 3); S.elite = true; S.eliteBest = Mathf.Max(S.eliteBest, 0); Game.Lobby.Refresh(); yield return Wait(0.3f);
                        Popup.CloseAll(); Game.Lobby.ShowStageInfo(); yield return Wait(0.3f);   // 12차 #5: 별 3개라야 엘리트
                        string elite = GameObject.Find("Gim_" + row.gimmicks[0])?.GetComponentInChildren<Text>().text ?? "";
                        bool sub = GameObject.Find("EliteSub") != null;
                        Capture("rw_4_lobby_s8_elite");
                        Popup.CloseAll(); S.elite = false; Game.Lobby.Refresh(); yield return Wait(0.3f);
                        Check(n == 0 && normal != elite && elite.Contains(L.T("gimd_elite_" + row.gimmicks[0])) && sub, $"보통/엘리트 설명이 다름: \"{normal}\" / \"{elite}\" · 적 칸 약점 띠 {n}");
                    }
                    Capture("rw_4_lobby_s" + st);
                }
                Lobby.enemiesOpen = false;
                Game.StartStage(84, 99); yield return null; Tutorial.CloseCur(); FF(3f, 2); yield return Wait(0.4f);
                Check(GameObject.Find("Gimmick") && GameObject.Find("Gimmick").GetComponent<Text>().text.Contains("+"), "전투 위: 복합 기믹 이름 1줄");
                Capture("rw_5_battle_s84");
                Object.FindAnyObjectByType<BattleUI>().ShowPause(); yield return Wait(0.4f); Capture("rw_6_pause_s84"); Popup.CloseAll();
                {   // 12-01 운석이 갈수록 쏟아지는 화면 (스테이지 1 · 추천대로 고름)
                    Game.ToLobby(); yield return null; Popup.CloseAll(); Game.StartStage(1, 4321); yield return null; Tutorial.CloseCur();
                    var r = new System.Random(5); int[] at = { 15, 60, 110, 160, 205 }; var cnt = new List<string>(); int k = 0; long kill0 = 0; int peak = 0;
                    while (k < at.Length && B != null && B.st != Battle.St.End)
                    {
                        for (int i = 0; i < 120 && B.time < at[k] && B.st != Battle.St.End; i++) { if (B.st == Battle.St.Pick) { B.Choose(RwPick(B, "mixed", r)); continue; } if (B.st == Battle.St.Pause) B.Pause(false); B.baseHp = B.baseMax; B.Tick(Battle.StepSec); }
                        if (B.time >= at[k]) { int rock = B.enemies.FindAll(x => !x.dead && x.row.Falling).Count; peak = Mathf.Max(peak, rock); cnt.Add($"{at[k]}초 {rock}개(처치 {B.kills - kill0})"); kill0 = B.kills; yield return Wait(0.05f); Capture("rw_8_pour_" + at[k]); k++; }
                        yield return null;
                    }
                    Log("운석 수 " + string.Join(" · ", cnt));
                    Check(k == at.Length, "스테이지 1 운석: " + string.Join(" · ", cnt));
                }
                Game.ToLobby(); yield return null; Popup.CloseAll(); Game.StartStage(7, 99); yield return null; Tutorial.CloseCur(); FF(6f, 2); yield return Wait(0.4f);
                Capture("rw_7_battle_s7");
            }
            running = false;
        }

        // ------------------------------------------------------------------ 측정 (mode=rework)
        static readonly (int st, float baseLv, float tLv, float atk)[] RwGrow = { (1, 1, 1, 0), (5, 8, 3, 40), (10, 16, 6, 100), (20, 32, 12, 260), (30, 50, 18, 650), (50, 85, 28, 2500), (70, 120, 36, 9000), (100, 170, 45, 40000) };
        static (int b, int t, float a) Grow(int st)
        {
            int i = 0; while (i < RwGrow.Length - 1 && RwGrow[i + 1].st <= st) i++;
            if (i == RwGrow.Length - 1) return ((int)RwGrow[i].baseLv, (int)RwGrow[i].tLv, RwGrow[i].atk);
            var a = RwGrow[i]; var b = RwGrow[i + 1]; float k = (st - a.st) / (float)(b.st - a.st);
            return (Mathf.RoundToInt(Mathf.Lerp(a.baseLv, b.baseLv, k)), Mathf.RoundToInt(Mathf.Lerp(a.tLv, b.tLv, k)), Mathf.Lerp(a.atk, b.atk, k));
        }

        /// <summary>고르기: counter = 추천/약점 터렛 먼저 · random = 아무거나 · avoid = 추천/약점 터렛을 일부러 안 고름(다른 건 잘 고름) · mixed = counter 처럼 + 다른 터렛도 3기까지 먼저 놓음 (2차 진단용, args pols=)</summary>
        static int RwPick(Battle b, string policy, System.Random r)
        {
            if (policy == "random") return r.Next(b.offer.Count);
            var st = b.stage; int owned = b.run.turrets.Count - 1, bi = 0; double best = double.MinValue;
            for (int i = 0; i < b.offer.Count; i++)
            {
                var c = b.offer[i]; var tr = Tables.TurretById[c.turret];
                bool key = tr.elem == st.weak || System.Array.IndexOf(st.counter, c.turret) >= 0;
                double s;
                if (c.kind == "new") s = key ? 95 : policy == "mixed" && owned < 3 ? 92 : owned < 2 ? 70 : owned < 3 ? 40 : 0;
                else
                {
                    s = c.kind == "break" ? 100 : c.kind == "combo" ? 86 : c.kind == "chain" ? 72 : 60;
                    var t = b.run.Get(c.turret); if (t != null) s += (t.tier * 4 + t.stars) * 1.5; if (key) s += 20;
                    foreach (var (k, _) in c.stats) if (k is "dmg" or "cd") s += 3;
                    if (c.kind == "combo" && c.stats.Exists(x => x.key == "burn") && System.Array.IndexOf(st.gimmicks, "regen_swarm") >= 0) s += 40;
                }
                if (policy == "avoid" && key) s -= 500;      // 12-01 4차: 물리 약점이면 대장 카피 카드도 피함
                if (policy == "avoidold" && key && c.turret != "guardian") s -= 500;      // 3차까지의 "안 고름" (대장 카피 카드는 고름) — 비교용
                s += r.NextDouble() * 0.01;
                if (s > best) { best = s; bi = i; }
            }
            return bi;
        }

        static string DeckText(Dictionary<string, int> d)
        {
            var l = new List<KeyValuePair<string, int>>(d); l.Sort((x, y) => y.Value.CompareTo(x.Value));
            return string.Join(" ", l.ConvertAll(x => x.Key + ":" + x.Value));
        }

        /// <summary>측정 때만 표 값을 바꿈 (set= 에): Stage.4.hp:0.9(배율) · Enemy.mecha_crab.hp:0.8 · Enemy.ufo.armor:0.1 · Enemy.ufo.speed · Enemy.ufo.atk (값) · Turret.bolt.cd:4 (값) · Card.r_dmg.dmg:65 (값)</summary>
        static bool RwOver(string k, double v)
        {
            var p = k.Split('.'); if (p.Length != 3) return false;
            if (p[0] == "Stage") { Tables.Stage(int.Parse(p[1])).hpMul *= (float)v; return true; }
            if (p[0] == "Turret" && p[2] == "cd") { Tables.TurretById[p[1]].cd = (float)v; return true; }
            if (p[0] == "Card") { var l = Tables.CardById[p[1]].stats; int at = l.FindIndex(x => x.key == p[2]); if (at < 0) throw new System.ArgumentException(k); l[at] = (p[2], v); return true; }
            if (p[0] != "Enemy") throw new System.ArgumentException(k);
            var e = Tables.Enemies[p[1]];
            switch (p[2]) { case "hp": e.hpMul = (float)v; break; case "armor": e.armor = (float)v; break; case "speed": e.speed = (float)v; break; case "atk": e.atkMul = (float)v; break; case "exp": e.exp = (int)v; break; default: throw new System.ArgumentException(k); }
            return true;
        }

        IEnumerator ReworkMeasure(BalArgs a)
        {
            foreach (var (k, v) in a.set) if (!RwOver(k, v)) Tables.SetC(k, v);
            var rows = new List<string>(); int N = a.probeN; Time.captureDeltaTime = 1 / 60f;     // 효과 · 커짐 움직임도 늘 같은 간격
            foreach (int st in a.probe)
                foreach (var pol in a.pols)
                {
                    var lvT = new double[31]; var lvN = new int[31]; var t20 = new List<string>(); bool god = Tables.Ci("Test_God", 0) == 1; int tm = Tables.Ci("Test_Mode", 0);      // 12-02: 레벨에 오른 시각 · set=Test_God:1(기지 안 죽음) · Test_Mode 1 = 엘리트 군단, 2 = 무한 (8분)
                    int win = 0; double hp = 0, bossT = 0, reach = 0, tEnd = 0, lvSum = 0, bossHp = 0, firstT = 0, gShare = 0; var loss = new List<string>(); var deck = new Dictionary<string, int>();
                    for (int n = 0; n < N; n++)
                    {
                        SaveData.ResetAll(); SaveData.Load(); SaveData.NowOffset = 0;
                        var g = Grow(st); S.best = st - 1; S.baseLv = g.b; for (int i = 0; i < S.tLv.Count; i++) S.tLv[i] = g.t;
                        Lobby.NoIntro = true;
                        int sd = a.seed == 3 ? new[] { 3000, 5000, 7000 }[n / 6 % 3] : a.seed, sn = a.seed == 3 ? n % 6 : n;      // seed=3 · probeN=18 = 공식 씨앗 3개를 한 번에
                        Game.StartStage(st, sd + st * 100 + sn, false, tm == 1 ? "survival" : tm == 2 ? "endless" : "stage"); yield return null; Popup.CloseAll(); Tutorial.CloseCur();
                        int blk = 0;
                        var b = B; b.atk += g.a; b.enabled = false; /* 실제 프레임 시간으로 저절로 진행되지 않게 — 아래 Tick 으로만 */ var r = new System.Random(sn * 7 + st);
                        bool refreshed = false; float ft = -1f; int seen = 1; bool cut = false;
                        while (b != null && b.st != Battle.St.End)
                        {
                            UnityEngine.Random.InitState((sd + st * 100 + sn) * 31 + blk++);      // 같은 씨앗이면 같은 결과 (화면 효과가 프레임마다 무작위를 쓰므로 묶음마다 다시 맞춤)
                            for (int i = 0; i < 600 && b.st != Battle.St.End; i++)
                            {
                                if (b.st == Battle.St.Pick)
                                {
                                    if (ft < 0) ft = b.time;      // 첫 레벨업 시각
                                    if ((pol == "counter" || pol == "mixed") && !refreshed && b.run.refreshFree > 0 && b.picks > 0 && b.run.turrets.Count < 4 && !b.offer.Exists(c => c.kind is "break" or "combo" || c.kind == "new" && Tables.TurretById[c.turret].elem == b.stage.weak)) { refreshed = true; b.Refresh(); continue; }
                                    b.Choose(RwPick(b, pol, r)); continue;
                                }
                                if (b.st == Battle.St.Pause) b.Pause(false);
                                if (b.CanBurn && b.enemies.Count > 3) b.UseBurn();
                                if (b.CanDome && (b.boss != null && !b.boss.dead && b.boss.hp < b.boss.maxHp * 0.55 || b.baseHp < b.baseMax * 0.3)) b.UseDome();
                                if (god) b.baseHp = b.baseMax;
                                b.Tick(Battle.StepSec);
                                while (seen < b.level && seen < 30) { seen++; lvT[seen] += b.time; lvN[seen]++; if (seen == 20) t20.Add(b.time.ToString("0")); }
                                if (tm == 2 && b.time > 480f) { cut = true; break; }
                                if (b.time > 480f && b.st == Battle.St.Play) { b.baseHp = 0; b.End(false); }
                            }
                            if (cut) break;
                            yield return null;
                        }
                        if (b.won) { win++; hp += b.baseHp / b.baseMax; bossT += b.time - Tables.Cf("Boss_Time", 210); }
                        else { loss.Add($"{b.time:0}"); if (b.time > 210 && b.boss != null) bossHp += b.boss.hp / b.boss.maxHp; }
                        if (b.time >= 210) reach++; tEnd += b.time; lvSum += b.level;
                        firstT += ft < 0 ? b.time : ft; double da = 0, dg = 0;
                        foreach (var t in b.run.turrets) { deck[t.row.id] = (deck.TryGetValue(t.row.id, out var dv) ? dv : 0) + 1; da += t.dmgDone; if (t.row.id == "guardian") dg += t.dmgDone; }
                        if (da > 0) gShare += dg / da;
                        Popup.CloseAll(); Fx.I?.Clear();
                    }
                    int late = loss.FindAll(x => int.Parse(x) > 210).Count;
                    var gi = CultureInfo.InvariantCulture;
                    rows.Add($"{{\"stage\":{st},\"policy\":\"{pol}\",\"n\":{N},\"win\":{win},\"hp\":{(win > 0 ? hp / win : 0).ToString("0.###", gi)},\"bossT\":{(win > 0 ? bossT / win : 0).ToString("0.#", gi)},\"reach\":{reach},\"lv\":{(lvSum / N).ToString("0.#", gi)},\"time\":{(tEnd / N).ToString("0", gi)},\"bossLeft\":{(late > 0 ? bossHp / late : 0).ToString("0.##", gi)},\"lvT\":[{string.Join(",", System.Linq.Enumerable.Select(new[] { 2, 5, 10, 15, 17, 18, 19, 20, 23 }, q => lvN[q] > 0 ? (lvT[q] / lvN[q]).ToString("0.#", gi) : "0"))}],\"n20\":{lvN[20]},\"t20\":\"{string.Join(",", t20)}\",\"first\":{(firstT / N).ToString("0.#", gi)},\"gshare\":{(gShare / N).ToString("0.##", gi)},\"deck\":\"{DeckText(deck)}\",\"loss\":\"{string.Join(",", loss)}\"}}");
                    Log($"스테이지 {st} [{pol}] 승 {win}/{N} · 남은 체력 {(win > 0 ? hp / win * 100 : 0):0}% · 보스 {(win > 0 ? bossT / win : 0):0}초 · 보스까지 {reach}/{N} · 레벨 {lvSum / N:0} · 진 시각 {string.Join(",", loss)}");
                    Directory.CreateDirectory("Logs/Bal");
                    File.WriteAllText($"Logs/Bal/rework_{a.label}.json", "[\n" + string.Join(",\n", rows) + "\n]");
                }
            Time.captureDeltaTime = 0;
            Tables.Load(true);
        }
    }
}
