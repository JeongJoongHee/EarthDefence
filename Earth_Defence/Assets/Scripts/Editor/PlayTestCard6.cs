using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 11-29 「터렛_강화카드_6축_선정안.html」 반영 시험: bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunCard6 --play
    /// ① 표 (오픈 12종 x 일반 6 · 돌파 2 · 연계 4, 문서의 최대 횟수, 지운 카드, 글꼴) ② 터렛마다 새 기믹이 실제로 일어남
    /// ③ 기본 개편 2종 (원형 점액 · 단발 낙뢰) — 화면 = Logs/PlayTest/c6_*.png
    /// </summary>
    public partial class PlayTestRunner
    {
        static readonly string[] Open12 = { "guardian", "rail", "laser", "drone", "hive", "missile", "bolt", "cannon", "focus", "vortex", "wheel", "tesla" };
        // 문서 "일반 강화 6종" 최대 횟수 (Max)
        const string NormalMax = "g_dmg:3 g_shotgun:1 g_dmg2:1 g_rate:3 g_stand:2 g_pierce:2 r_skewer:1 r_dmg:3 r_shot:2 r_up:1 r_accel:2 r_dmg2:1 " +
            "l_dur:3 l_dmg:3 l_finish:2 l_mirror:2 l_lens:1 l_cd:2 d_sub:2 d_acid:2 d_slow:3 d_cd:2 d_dur:2 d_vuln:1 h_wasp:1 h_alarm:1 h_dmg:3 h_count:2 h_mark:1 h_cd:2 " +
            "m_dmg:3 m_impact:1 m_area:3 m_shot:2 m_arc:1 m_cd:2 b_arc:1 b_double:1 b_exec:1 b_cd:2 b_dmg:3 b_copper:1 c_bowl:2 c_close:2 c_dmg:3 c_wide:1 c_dmg2:1 c_cd:2 " +
            "f_dmg:3 f_rope:1 f_dmg2:1 f_cd:2 f_melt:1 f_link:1 v_crush:1 v_area:2 v_tele:1 v_dur:2 v_dmg:3 v_cd:2 w_dmg:3 w_size:2 w_shot:1 w_accel:2 w_tire:1 w_cd:2 " +
            "t_bounce:2 t_dmg2:1 t_strip:1 t_dmg:3 t_cd:2 t_area:1";

        /// <summary>확률 카드를 시험에서 확실히 보려고 그 카드를 여러 장 고른 것처럼 (picks 만 늘림)</summary>
        static void Boost(string turret, string card, int n) { var t = B.run.Get(turret); t.picks[card] = n; t.Recalc(); }

        static Enemy Tank(string id, Vector2 p, double mul = 400, bool hold = true)
        {
            var e = B.Spawn(id, p); e.hp = e.maxHp = e.maxHp * mul; e.hold = hold; return e;
        }

        IEnumerator NewStage(int no, int seed)
        {
            Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
            Game.StartStage(no, seed); yield return null; Tutorial.CloseCur();
            B.lo.cond.Clear();
        }

        IEnumerator Card6Steps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            var S = SaveData.Cur;
            var font = Object.FindAnyObjectByType<Text>()?.font;
            Lobby.NoIntro = true; Popup.CloseAll();
            S.best = Mathf.Max(S.best, 30); S.stamina = 999;
            Battle.LastSpeed = 1f;
            double expKeep = Tables.C("Exp_Base", 8); Tables.SetC("Exp_Base", 1e9);   // 레벨업 카드 창이 안 뜨게

            // ---------- ① 표 ----------
            {
                var bad = new List<string>();
                foreach (var id in Open12)
                {
                    int nm = 0, br = 0, ch = 0;
                    foreach (var c in Tables.Cards)
                    {
                        if (c.turret != id) continue;
                        if (c.kind == "normal") nm++;
                        else if (c.kind == "break") { br++; if (c.line != "A" && c.line != "B") bad.Add(c.id + " 줄"); }
                        else if (c.kind == "chain")
                        {
                            ch++;
                            if (!Tables.CardById.TryGetValue(c.req ?? "", out var rq) || rq.kind != "break" || rq.turret != id || rq.line != c.line) bad.Add(c.id + " 선행");
                        }
                    }
                    if (nm != 6 || br != 2 || ch != 4) bad.Add($"{id}({nm}/{br}/{ch})");
                }
                Check(bad.Count == 0, $"오픈 12종 = 일반 6 · 돌파 2 · 연계 4 (총 144) {string.Join(" ", bad)}");
                var mx = new List<string>();
                foreach (var kv in NormalMax.Split(' '))
                {
                    var p = kv.Split(':');
                    if (!Tables.CardById.TryGetValue(p[0], out var c) || c.kind != "normal" || c.max != int.Parse(p[1])) mx.Add(p[0]);
                }
                Check(mx.Count == 0, $"일반 강화 최대 횟수가 문서와 같음 (72장) {string.Join(",", mx)}");
                var unk = new List<string>(); var badCh = new HashSet<char>();
                foreach (var c in Tables.Cards)
                {
                    if (System.Array.IndexOf(Open12, c.turret) < 0 || c.kind == "new") continue;
                    foreach (var (k, _) in c.stats) if (!KnownStats.Contains(k)) unk.Add(c.id + ":" + k);
                    foreach (char chr in c.name + c.desc) if (chr > ' ' && font != null && !font.HasCharacter(chr)) badCh.Add(chr);
                }
                Check(unk.Count == 0, $"새 카드 키는 모두 코드가 읽음 {string.Join(" ", unk)}");
                Check(badCh.Count == 0, $"새 카드 글자가 모두 글꼴에 있음 {string.Join("", badCh)}");
                var gone = new List<string>();
                foreach (var id in new[] { "g_shot", "g_shot2", "g_crit", "r_cd", "r_crit", "l_multi", "d_line", "d_dmg", "h_hits", "b_shot", "b_width", "c_shot", "c_knock", "f_tick", "v_pull", "w_fast", "t_wave" })
                    if (Tables.CardById.ContainsKey(id)) gone.Add(id);
                Check(gone.Count == 0, $"선정안에서 빠진 카드 지움 {string.Join(",", gone)}");
                Check(Tables.Ci("Drone_Slime") == 1 && Tables.Ci("Bolt_Single") == 1 && Tables.CardById["cb_d_b"].desc.Contains("점액"), "기본 개편 스위치: 원형 점액 · 단발 낙뢰 켜짐");
            }

            // ---------- ② 대장 카피 · 관통포 ----------
            yield return NewStage(12, 2901);
            {
                var g = B.run.turrets[0];
                float r0 = g.Range, c0 = g.Cooldown; double k0 = g.CritRate;
                Force("g_shotgun"); Force("g_stand"); Force("g_stand");
                Check(Mathf.Abs(g.Range / r0 - Tables.Cf("Shotgun_Range_Mul")) < 0.01f && Mathf.Abs(g.Cooldown / c0 - 3f) < 0.05f, $"근접 샷건: 사거리 x{g.Range / r0:0.00} · 쿨타임 x{g.Cooldown / c0:0.00}");
                TurretUnit.Shotguns = 0; TurretUnit.StandOns = 0;
                for (int i = 0; i < 5; i++) Tank("moth", new Vector2(-1f + i * 0.5f, World.FieldLo + 2.2f));
                FFK(4f);
                Check(TurretUnit.Shotguns > 0, $"샷건 산탄 10발 발사 ({TurretUnit.Shotguns}번)");
                Check(TurretUnit.StandOns > 0 && g.CritRate - k0 > 0.49, $"거점 사격 태세: 2초 멈추면 치명 +{(g.CritRate - k0) * 100:0}%");
                Force("g_bA"); Force("g_cA2");
                Check(g.S("explode") > 0.19 && g.S("explode_mul") > 1.4, $"폭발탄 확률 {g.S("explode") * 100:0}% · 총알 피해 x{g.S("explode_mul")}");
                Combat.Explodes = 0; Boost("guardian", "g_bA", 8); FFK(3f);
                Check(Combat.Explodes > 0, $"폭발탄 터짐 ({Combat.Explodes}번)");
                // 관통포: 한 줄로 선 적 6마리 → 꼬치구이
                Force("new_rail"); Force("r_up"); Force("r_skewer"); Force("r_accel");
                var rail = B.run.Get("rail");
                Check(rail.Pierce == 6, $"파워 관통 개량 관통 +3 (관통 {rail.Pierce})");
                foreach (var e in B.enemies) e.dead = true;
                FF(0.1f, 2);
                var rx = rail.unit.transform.position.x;
                for (int i = 0; i < 6; i++) Tank("beetle", new Vector2(rx, World.FieldLo + 2.4f + i * 0.75f));
                TurretUnit.Skewers = 0; FFK(8f);
                Check(TurretUnit.Skewers > 0, $"꼬치구이 보너스: 4마리 이상 꿰뚫어 쿨타임 반환 ({TurretUnit.Skewers}번)");
                yield return Wait(0.3f); Capture("c6_1_guardian_rail");
            }

            // ---------- ③ 레이저 · 드론 (원형 점액) ----------
            yield return NewStage(12, 2902);
            {
                Beam.Finishes = 0; Beam.Scatters = 0; SlimePool.Drops = 0; SlimePool.LastInside = 0; SlimePool.Pops = 0;
                Force("new_laser"); Force("l_finish"); Force("l_mirror"); Force("l_bB");
                Force("new_drone"); Force("d_sub"); Force("d_vuln"); Force("d_bA"); Force("d_cA1");
                for (int i = 0; i < 14; i++) Tank("beetle", new Vector2(-3.5f + (i % 7) * 1.1f, World.FieldLo + 2.5f + (i / 7) * 1.2f));
                FFK(14f);
                Check(MirrorDrone.Live.Count == 1, $"광자 거울 드론 {MirrorDrone.Live.Count}개");
                Check(Beam.Finishes > 0, $"오버차지 피니시: 꺼질 때 광선 폭발 ({Beam.Finishes}번)");
                Check(Beam.Scatters > 0, $"거울에 닿은 레이저 3갈래 산란 ({Beam.Scatters}번)");
                Check(SlimePool.Drops >= 2 && SlimePool.LastInside >= 2, $"원형 점액 + 보조 점액 ({SlimePool.Drops}개 · 안의 적 최대 {SlimePool.LastInside})");
                var pool = SlimePool.Live.Find(s => s.Landed && !s.Sub);
                Check(pool != null, "본 점액이 땅에 놓임");
                if (pool != null)
                {
                    var e = Tank("moth", pool.pos, 1e6); e.slow = 0; B.Tick(Battle.StepSec);
                    for (int i = 0; i < 60; i++) B.Tick(Battle.StepSec);
                    Check(Mathf.Abs(e.slow - Tables.Cf("Drone_Slime_Slow")) < 0.02f && e.vuln >= 0.29, $"점액 안: 둔화 {e.slow * 100:0}% (쌓이지 않음) · 부식 받는 피해 +{e.vuln * 100:0}%");
                    var weak = B.Spawn("moth", pool.pos); B.Tick(Battle.StepSec);
                    Combat.Raw(weak, 1e30, false, B.run.Get("drone"));
                    for (int i = 0; i < 3; i++) B.Tick(Battle.StepSec);
                    Check(SlimePool.Pops > 0, $"점액 사폭: 점액 안에서 죽으면 폭발 ({SlimePool.Pops}번)");
                    e.dead = true;
                }
                yield return Wait(0.6f); Capture("c6_2_laser_slime");
            }

            // ---------- ④ 벌집 (말벌 · 비상 출격 · 페로몬 · 추격 추가 피해) ----------
            yield return NewStage(12, 2903);
            {
                Bee.WaspBlasts = 0; TurretUnit.Alarms = 0; Bee.Pheromones = 0;
                Force("new_hive"); Force("h_wasp"); Force("h_alarm");
                Tank("beetle", new Vector2(0.5f, Tables.Cf("Pos_Near_Y") - 0.4f));
                for (int i = 0; i < 4; i++) Tank("beetle", new Vector2(-2f + i * 1.2f, World.FieldLo + 3f));
                FFK(10f);
                Check(TurretUnit.Alarms == 1, $"긴급 벌집 개방: 적이 가까이 오면 출격 · 2분 동안 다시 안 함 ({TurretUnit.Alarms}번)");
                Check(Bee.WaspBlasts > 0, $"자폭 말벌 한 방 폭발 ({Bee.WaspBlasts}번)");
            }
            yield return NewStage(12, 2904);
            {
                Force("new_hive"); Force("h_mark"); Force("h_count"); Force("h_bA");
                foreach (var e in B.enemies) e.dead = true;
                var boss = Tank("beetle", new Vector2(0, World.FieldLo + 3.5f), 1e6);
                FFK(14f);
                Check(Bee.Pheromones > 0 && boss.pheromone, $"집중 마킹 페로몬: 10번 맞은 적 표식 ({Bee.Pheromones}번)");
                Check(boss.vuln >= 0.24, $"추격 추가 피해: 벌에 맞은 적 받는 피해 +{boss.vuln * 100:0}%");
            }

            // ---------- ⑤ 미사일 (고공 선회 · 단일 집중 유도탄) ----------
            yield return NewStage(12, 2905);
            {
                Force("new_missile"); Force("m_arc"); Force("m_bB"); Force("m_cB2");
                var m = B.run.Get("missile");
                foreach (var e in B.enemies) e.dead = true;
                var tg = Tank("beetle", new Vector2(1.5f, World.FieldLo + 5f), 1e6);
                Projectile.LockLost = 0; double d0 = m.dmgDone;
                FFK(8f);
                Check(m.unit.fired > 0 && m.dmgDone > d0, $"고공 선회 미사일 맞힘 (쏨 {m.unit.fired} · 피해 {m.dmgDone - d0:0})");
                // 날아가는 중에 목표가 죽으면 남은 미사일 사라짐
                bool flying = false;
                for (int i = 0; i < 400 && !flying; i++) { B.Tick(Battle.StepSec); flying = B.AnyAttack(a => a is Projectile pj && pj.lockOnly && !pj.dead); }
                if (flying) { Combat.Raw(tg, 1e30, false, null); for (int i = 0; i < 4; i++) B.Tick(Battle.StepSec); }
                Check(flying && Projectile.LockLost > 0, $"단일 집중 유도탄: 목표가 죽으면 남은 미사일 사라짐 ({Projectile.LockLost}발)");
            }

            // ---------- ⑥ 벼락탑 (단발 강타 · 이중 · 아크 · 추격 · 구리선 · 처형) ----------
            yield return NewStage(12, 2906);
            {
                Strike.Singles = 0; Strike.SureParas = 0; Strike.Chases = 0; Strike.Coppers = 0; TurretUnit.Doubles = 0; TurretUnit.ArcParas = 0; TurretUnit.CopperFires = 0;
                Force("new_bolt"); Force("b_double"); Force("b_arc"); Force("b_copper"); Force("b_bB"); Force("b_cB1"); Force("b_cB2");
                Boost("bolt", "b_double", 5);
                var bolt = B.run.Get("bolt");
                for (int i = 0; i < 9; i++) Tank("moth", new Vector2(-4f + i * 1f, World.FieldLo + 3f));
                FFK(12f);
                Check(Strike.Singles > 0 && !B.AnyAttack(a => a is Strike sk && !sk.single && !sk.dead), $"단발 강타 낙뢰 ({Strike.Singles}번, 지속 낙뢰 없음)");
                Check(TurretUnit.Doubles > 0 && TurretUnit.ArcParas > 0, $"이중 낙뢰 ({TurretUnit.Doubles}번) · 쌍둥이 아크 마비 ({TurretUnit.ArcParas}마리)");
                Check(Strike.Chases > 0, $"추격 2차 낙뢰 ({Strike.Chases}번)");
                Check(Strike.Coppers > 0 && TurretUnit.CopperFires > 0, $"구리선 전도: 아군 충전 ({Strike.Coppers}) · 충전된 공격 ({TurretUnit.CopperFires})");
                Check(Strike.SureParas > 0, $"확정 마비 낙뢰: 맞은 적 1초 마비 ({Strike.SureParas}마리)");
                Force("b_exec");
                var e1 = B.Spawn("moth", new Vector2(0, 4)); e1.Aim(new Vector2(0, -5));
                double hi = double.MaxValue, lo = double.MaxValue;
                for (int i = 0; i < 40; i++) { double d = Combat.Calc(bolt, e1, 100, out bool c); if (!c) hi = System.Math.Min(hi, d); }
                e1.hp = e1.maxHp * 0.5;
                for (int i = 0; i < 40; i++) { double d = Combat.Calc(bolt, e1, 100, out bool c); if (!c) lo = System.Math.Min(lo, d); }
                e1.dead = true;
                Check(System.Math.Abs(hi / lo - 2) < 0.02, $"고전압 처형: 체력 80% 이상 x{hi / lo:0.00}");
                yield return Wait(0.25f); Capture("c6_3_bolt");
            }

            // ---------- ⑦ 대포 (볼링 · 영거리 · 철갑) ----------
            yield return NewStage(12, 2907);
            {
                TurretUnit.Dominoes = 0; TurretUnit.CloseHits = 0; TurretUnit.ApHits = 0;
                Force("new_cannon"); Force("c_bowl"); Force("c_bowl"); Force("c_close"); Force("c_close");
                var cn = B.run.Get("cannon"); var cx = cn.unit.transform.position.x;
                for (int i = 0; i < 12; i++) Tank("beetle", new Vector2(cx - 1.2f + (i % 4) * 0.8f, World.FieldLo + 2.0f + (i / 4) * 0.8f), 400, false);
                FFK(8f);
                Check(TurretUnit.Dominoes > 0, $"볼링 포탄: 밀려난 적이 부딪혀 연쇄 ({TurretUnit.Dominoes}마리)");
                Check(TurretUnit.CloseHits > 0, $"초근접 영거리 포격 ({TurretUnit.CloseHits}번)");
                float cdN = cn.Cooldown;
                Force("c_bB");
                float cdAp = cn.Cooldown;
                FFK(8f);
                Check(TurretUnit.ApHits > 0 && Mathf.Abs(cdAp / cdN - Tables.Cf("Cannon_AP_Cd")) < 0.02f, $"철갑 적색 포탄: 직격 ({TurretUnit.ApHits}번) · 쿨타임 x{cdAp / cdN:0.00}");
                yield return Wait(0.3f); Capture("c6_4_cannon");
            }

            // ---------- ⑧ 집중 빔 (밧줄 · 멜트다운 · 연결 빔 · 원형 공간) ----------
            yield return NewStage(12, 2908);
            {
                FocusBeam.Melts = 0; FocusBeam.AoeHits = 0; FocusBeam.Ropes = 0; TurretUnit.MeltCools = 0; FocusBeam.LastRefract = 0;
                Force("new_focus"); Force("f_rope"); Force("f_melt"); Force("f_link"); Force("f_bB");
                foreach (var e in B.enemies) e.dead = true;
                FF(0.1f, 2);
                var tg = Tank("beetle", new Vector2(0, World.FieldLo + 3f), 1e9, false);
                Tank("moth", new Vector2(0.6f, World.FieldLo + 3.3f), 1e9); Tank("moth", new Vector2(-0.6f, World.FieldLo + 2.8f), 1e9);
                var f = B.run.Get("focus");
                var fb = new FocusBeam(f, tg, f.Duration, 0.22f);
                for (int i = 0; i < 300; i++) { fb.Step(Battle.StepSec); B.Tick(Battle.StepSec); }
                Check(FocusBeam.Melts > 0, $"열폭주 멜트다운: 5초 붙으면 백열 ({FocusBeam.Melts}번)");
                Check(FocusBeam.Ropes > 0 && tg.slow >= 0.59f, $"빛의 밧줄: 둔화 {tg.slow * 100:0}% · 뒤로 밂");
                Check(FocusBeam.AoeHits > 0 && FocusBeam.LastRefract > 0, $"원형 빔 공간 ({FocusBeam.AoeHits}번) · 보조 연결 빔 ({FocusBeam.LastRefract}줄)");
                yield return Wait(0.2f); Capture("c6_5_focus");
                Combat.Raw(tg, 1e30, false, f); fb.Step(Battle.StepSec);
                Check(fb.dead && TurretUnit.MeltCools > 0, "백열로 처치하면 빔이 꺼지고 과열");
                fb.Kill();
            }

            // ---------- ⑨ 소용돌이 (압착 · 텔레포트 · 작은 소용돌이) ----------
            yield return NewStage(12, 2909);
            {
                Vortex.LastCrush = 0; Vortex.Teleports = 0; TurretUnit.MiniVortexes = 0;
                Force("new_vortex"); Force("v_crush"); Force("v_tele"); Force("v_bA");
                Boost("vortex", "v_tele", 4); Boost("vortex", "v_bA", 4);
                var vx = B.run.Get("vortex").unit.transform.position.x;
                for (int i = 0; i < 12; i++) Tank("moth", new Vector2(vx - 1.5f + (i % 4) * 1f, World.FieldLo + 2.5f + (i / 4) * 0.9f), 400, false);
                FFK(16f);
                Check(Vortex.LastCrush >= 2, $"밀집 압착 파쇄: 안의 적 최대 {Vortex.LastCrush}마리");
                Check(Vortex.Teleports > 0, $"중력 웰 텔레포트 ({Vortex.Teleports}마리)");
                Check(TurretUnit.MiniVortexes > 0, $"소형 소용돌이 2개 ({TurretUnit.MiniVortexes}번)");
            }

            // ---------- ⑩ 불바퀴 (반사 가속 · 타이어 · 방어 파쇄) · ⑪ 코일 (체인 · 장갑 분쇄 · 보조 번개 · 장갑 약화) ----------
            yield return NewStage(12, 2910);
            {
                FireWheel.Accels = 0; FireWheel.LastSpeedK = 0; FireWheel.Tires = 0; Enemy.ArmorStrips = 0; TurretUnit.MiniBolts = 0; TeslaBolt.LastJumps = 0;
                Force("new_wheel"); Force("w_accel"); Force("w_accel"); Force("w_tire"); Force("w_bB");
                Force("new_tesla"); Force("t_bounce"); Force("t_bounce"); Force("t_strip"); Force("t_bA"); Force("t_cB2");
                Boost("tesla", "t_bA", 5);
                Tank(B.stage.elite, new Vector2(0.5f, World.FieldLo + 4f), 50);
                for (int i = 0; i < 10; i++) Tank("beetle", new Vector2(-3.5f + (i % 5) * 1.6f, World.FieldLo + 2.2f + (i / 5) * 1.4f));
                FFK(16f);
                Check(FireWheel.Accels > 0 && FireWheel.LastSpeedK > 1.1f, $"반사 가속 휠: 튕길 때마다 빨라짐 (최대 x{FireWheel.LastSpeedK:0.00})");
                Check(FireWheel.Tires > 0, $"불꽃 타이어 마찰: 큰 적에서 헛바퀴 ({FireWheel.Tires}번)");
                Check(B.enemies.Exists(e => !e.dead && e.shred >= 0.19), "방어력 감소 (불바퀴 · 코일)");
                Check(TeslaBolt.LastJumps >= 4, $"전기 체인 확장 +2 · +1 (튐 최대 {TeslaBolt.LastJumps}번)");
                Check(Enemy.ArmorStrips > 0, $"자기장 보호막 분쇄: 장갑 해제 ({Enemy.ArmorStrips}마리)");
                Check(TurretUnit.MiniBolts > 0, $"보조 번개 방출 ({TurretUnit.MiniBolts}번)");
                yield return Wait(0.4f); Capture("c6_6_wheel_tesla");
            }

            // ---------- 화면: 카드 고르기 창 (새 카드 글자) ----------
            yield return NewStage(12, 2911);
            {
                Force("new_drone"); Force("new_bolt");
                B.offer = new List<CardRow> { Tables.CardById["d_acid"], Tables.CardById["b_arc"], Tables.CardById["g_shotgun"] };
                B.st = Battle.St.Pick; B.pendingLevel++; Game.BattleUI.ShowPick();
                yield return Wait(0.5f); Capture("c6_7_cards");
                Popup.CloseAll(); B.st = Battle.St.Play;
            }

            Tables.SetC("Exp_Base", expKeep);
            Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
            Battle.LastSpeed = 1f;
            running = false;
        }
    }
}
