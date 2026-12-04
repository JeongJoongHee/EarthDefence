using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 12-03 12차 수정안 (요청 사항/12차_수정안_기획서.md 7.2절 11가지) 시험: bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunRev12 --play
    /// 보스바 남음 · 대장 카피 이동 · 휩쓸기 각도 · 별 등급 · 대화창 · 스킬 단추 모서리 · 돔 피격 · 산탄 · 집중 유도탄 · 충전 연출 · 전투력 — 화면 = Logs/PlayTest/v12_*.png
    /// </summary>
    public partial class PlayTestRunner
    {
        /// <summary>캔버스 왼쪽 아래 기준 px (참조 해상도 단위) — 0 = 왼쪽 아래 모서리 · 2 = 오른쪽 위</summary>
        static Rect CanvasRect(RectTransform r)
        {
            var cv = (RectTransform)UIRoot.I.canvas.transform;
            var c = new Vector3[4]; r.GetWorldCorners(c);
            Vector2 a = cv.InverseTransformPoint(c[0]), b = cv.InverseTransformPoint(c[2]);
            var off = cv.rect.size / 2;
            return Rect.MinMaxRect(a.x + off.x, a.y + off.y, b.x + off.x, b.y + off.y);
        }

        /// <summary>보통 스테이지를 남은 체력 frac 으로 이김 (보스를 잡아 끝냄)</summary>
        IEnumerator WinStageAt(int stage, float frac)
        {
            Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
            Game.StartStage(stage, 1200 + stage); yield return null; Tutorial.CloseCur();
            FF(1f, 2);
            B.baseHp = B.baseMax * frac;        // 보스를 잡는 순간 판이 끝나므로 먼저
            Combat.Raw(B.Spawn(Tables.Stage(stage).boss, new Vector2(0, 4)), 1e30, false, B.run.turrets[0]);
            B.boss = null;
            if (B.st != Battle.St.End) { B.baseHp = B.baseMax * frac; B.Tick(Battle.StepSec); }
        }

        IEnumerator Rev12Steps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            var S = SaveData.Cur;
            var font = Object.FindAnyObjectByType<Text>()?.font;
            Lobby.NoIntro = true;
            yield return Wait(0.4f);
            Popup.CloseAll();
            S.best = Mathf.Max(S.best, 30); S.stamina = 999;
            Battle.LastSpeed = 1f;

            // ---------- 0) 표 · 글자 ----------
            {
                var bad = new HashSet<char>();
                foreach (var k in new[] { "elite_locked", "clear_star_3", "clear_star_need", "charge_burst", "cp_label", "cp_up" })
                    foreach (char ch in L.T(k)) if (ch > ' ' && font && !font.HasCharacter(ch)) bad.Add(ch);
                var m = Tables.TurretById["missile"]; var bo = Tables.TurretById["bolt"];
                Check(bad.Count == 0 && L.T("cp_up").Contains("{1}") && L.T("elite_locked").Contains("100%"),
                      $"12차 새 글자 6개 글꼴에 있음 · 엘리트 잠김 글 \"{L.T("elite_locked")}\"" + (bad.Count > 0 ? " 없는 글자 " + new string(new List<char>(bad).ToArray()) : ""));
                Check(Mathf.Abs((float)m.rate - 15) < 0.01f && Mathf.Abs((float)m.rate2 - 15) < 0.01f && Mathf.Abs(m.radius - 1.35f) < 0.001f && Mathf.Abs(m.speed - 15f) < 0.001f && Mathf.Abs((float)bo.rate - 50) < 0.01f,
                      $"#13 미사일 {m.rate}/{m.rate2} · 반경 {m.radius} · 속도 {m.speed} · 벼락탑 {bo.rate}");
                Check(Tables.C("Mon_HP_Base") == 80 && Tables.C("Mon_Atk_Base") == 48 && System.Math.Abs(Tables.C("Run_HP_Ramp") - 2.6) < 1e-6 && Mathf.Abs((float)Tables.C("Missile_Focus_Mul") - 1.65f) < 0.001f,
                      $"#14 + 밸런스 2차 적 체력 {Tables.C("Mon_HP_Base")} · 공격 {Tables.C("Mon_Atk_Base")} · 판 진행 x{Tables.C("Run_HP_Ramp")} · 집중 유도탄 x{Tables.C("Missile_Focus_Mul")}");
                string shotD = Tables.CardById["g_shotgun"].desc, focD = Tables.CardById["m_bB"].desc;   // 밸런스 2차 3.3: 카드 글 = 실제 값
                Check(shotD.Contains(Tables.C("Shotgun_Range_Mul").ToString("0.##") + "배") && shotD.Contains(Tables.Ci("Shotgun_Pellets") + "발") && focD.Contains(Tables.C("Missile_Focus_Mul").ToString("0.##") + "배"),
                      $"카드 글 = 표 값: \"{shotD}\" / \"{focD}\"");
            }

            // ---------- 1) #6 대화창 ----------
            {
                bool off = StoryView.Off; StoryView.Off = false;
                StoryView.Play("prologue", 0, null); yield return Wait(0.5f);
                var v = StoryView.Cur;
                float by = v && v.BoxRT ? v.BoxRT.anchoredPosition.y : 999f;
                Capture("v12_06_story");
                Check(v != null && by < 100f, $"#6 스토리 대화창 아래로 (y {by:0})");
                for (int i = 0; i < 80 && StoryView.Cur != null; i++) { StoryView.Cur.Next(); yield return null; }
                StoryView.Off = off;
            }

            // ---------- 2) #5 별 등급 · 엘리트 열림 ----------
            {
                S.stageStars.Clear();
                yield return WinStageAt(4, 0.4f);
                int s4 = S.StageStars(4), c4 = B.ClearStars;
                yield return Wait(1.2f);
                bool starsUi = GameObject.Find("ClearStars") != null && GameObject.Find("StarNote") != null;
                string note = GameObject.Find("StarNote")?.GetComponent<Text>()?.text ?? "";
                Capture("v12_05a_result_1star");
                yield return WinStageAt(5, 0.75f);
                int s5 = S.StageStars(5);
                yield return WinStageAt(6, 1f);
                int s6 = S.StageStars(6);
                yield return Wait(1.2f);
                Capture("v12_05b_result_3star");
                Check(c4 == 1 && s4 == 1 && s5 == 2 && s6 == 3 && !Meta.EliteOpen(4) && !Meta.EliteOpen(5) && Meta.EliteOpen(6),
                      $"#5 체력 40% = 별 {s4} · 75% = 별 {s5} · 100% = 별 {s6} · 엘리트 열림 4 {Meta.EliteOpen(4)} · 5 {Meta.EliteOpen(5)} · 6 {Meta.EliteOpen(6)}");
                Check(starsUi && note.Contains("40"), $"결과 창 별 3칸 + 안내 \"{note}\"");
                yield return WinStageAt(6, 0.3f);
                Check(S.StageStars(6) == 3, $"나중에 낮은 별로 깨도 가장 좋은 기록 그대로 ({S.StageStars(6)})");
                // 옛 세이브 옮기기: 엘리트로 깬 곳까지 별 3 · 나머지 깬 곳 별 1
                var old = JsonUtility.FromJson<SaveData>(JsonUtility.ToJson(S));
                old.stageStars = new List<int>(); old.best = 10; old.eliteBest = 4;
                typeof(SaveData).GetMethod("Fix", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).Invoke(old, null);
                Check(old.stageStars.Count == 10 && old.StageStars(4) == 3 && old.StageStars(5) == 1 && old.StageStars(10) == 1,
                      $"옛 세이브: 엘리트 4까지 별 3 · 5~10 별 1 ({string.Join("", old.stageStars)})");
                // 로비: 별 · 엘리트 단추
                Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
                Game.Lobby.SetTab(0); S.elite = false; S.stage = 5; Game.Lobby.Refresh(); yield return Wait(0.3f);
                int shown5 = Game.Lobby.ShownStars;
                GameObject.Find("Elite")?.GetComponent<Button>()?.onClick.Invoke(); yield return Wait(0.2f);
                bool lockedToast = !S.elite && Toast.Last == L.T("elite_locked");
                Capture("v12_05c_lobby_locked");
                S.stage = 6; Game.Lobby.Refresh(); yield return Wait(0.2f);
                int shown6 = Game.Lobby.ShownStars;
                GameObject.Find("Elite")?.GetComponent<Button>()?.onClick.Invoke(); yield return Wait(0.3f);
                bool eliteOn = S.elite && S.stage == 6;
                Capture("v12_05d_lobby_elite");
                GameObject.Find("Prev")?.GetComponent<Button>()?.onClick.Invoke(); yield return Wait(0.1f);
                int afterPrev = S.stage;
                Check(shown5 == 2 && shown6 == 3 && lockedToast && eliteOn && afterPrev == 6,
                      $"로비: 스테이지 5 별 {shown5} (엘리트 잠김 안내) · 6 별 {shown6} (엘리트 됨) · 엘리트에서 [이전] 은 별 3 스테이지만 ({afterPrev})");
                S.elite = false; Game.Lobby.Refresh();
                Tables.SetC("Clear_Stars_On", 0);
                bool oldRule = Meta.EliteOpen(5) && Meta.EliteOpen(4);
                Tables.SetC("Clear_Stars_On", 1);
                Check(oldRule, "Clear_Stars_On 0 = 예전 (보통을 깨면 엘리트)");
            }

            // ---------- 3) #15 전투력 ----------
            {
                Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
                Game.Lobby.SetTab(0); yield return Wait(0.3f);
                long cp0 = CombatPower.Calc(S);
                var badge = GameObject.Find("CombatPower")?.GetComponentInChildren<Text>();
                bool badgeOk = badge != null && badge.text == CombatPower.Label(cp0);
                Capture("v12_15a_lobby_cp");
                S.gold = System.Math.Max(S.gold, 1e15);
                int t0 = CombatPower.Toasts;
                Meta.UpgradeBase(); yield return Wait(0.1f);
                long cp1 = CombatPower.Calc(S);
                string toast = PowerToast.LastText;
                Capture("v12_15b_cp_toast");
                string tid = null; foreach (var tr in Tables.Turrets) if (S.Unlocked(tr) && !Meta.TurretMax(tr.id)) { tid = tr.id; break; }
                if (tid != null) S.shards[S.TIdx(tid)] += 100000;
                bool up2 = tid != null && Meta.UpgradeTurret(tid);
                long cp2 = CombatPower.Calc(S);
                Check(cp0 > 0 && cp1 > cp0 && (!up2 || cp2 > cp1) && badgeOk, $"#15 전투력 {cp0:#,0} → 기지 강화 {cp1:#,0} → 터렛 강화 {cp2:#,0} · 로비 알약 \"{badge?.text}\"");
                Check(CombatPower.Toasts > t0 && toast != null && toast.StartsWith("전투력 +"), $"오르면 토스트 \"{toast}\"");
                Game.Lobby.SetTab(2); yield return Wait(0.4f);
                string gtx = GameObject.Find("CombatPower")?.GetComponentInChildren<Text>()?.text;   // 탭을 바꾸면 지워지므로 글만 남김
                Capture("v12_15c_gear_cp");
                Game.Lobby.SetTab(1); yield return Wait(0.4f);
                var tb = GameObject.Find("CombatPower")?.GetComponentInChildren<Text>();
                string ttx = tb?.text; int tsz = tb ? tb.fontSize : 0;
                Capture("v12_15d_turret_cp");
                Game.Lobby.Refresh(); Game.Lobby.Refresh(); yield return null;
                int tsz2 = tb ? tb.fontSize : -1;
                Check(gtx == CombatPower.Label(cp2) && ttx == CombatPower.Label(cp2) && tsz == tsz2, $"장비 탭 \"{gtx}\" · 터렛 탭 \"{ttx}\" · 새로고침해도 글자 크기 그대로 ({tsz} · {tsz2})");
                Game.Lobby.SetTab(0); yield return Wait(0.2f);
                // 내려갈 땐 토스트 없음
                int t1 = CombatPower.Toasts; S.baseLv = Mathf.Max(1, S.baseLv - 1); S.Save();
                Check(CombatPower.Toasts == t1, "전투력이 내려가면 토스트 없음 (기준만 바뀜)");
            }

            // ---------- 4) 전투: #7 스킬 단추 · #8 돔 피격 · #1 보스바 ----------
            yield return NewStage(8, 1208);
            {
                var ui = Object.FindAnyObjectByType<BattleUI>();
                yield return Wait(0.4f);
                var burn = GameObject.Find("SkillBurn")?.GetComponent<RectTransform>();
                var dome = GameObject.Find("SkillDome")?.GetComponent<RectTransform>();
                var hp = GameObject.Find("BaseHp")?.GetComponent<RectTransform>();
                float cw = ((RectTransform)UIRoot.I.canvas.transform).rect.width;
                Rect rb = burn ? CanvasRect(burn) : default, rd = dome ? CanvasRect(dome) : default, rh = hp ? CanvasRect(hp) : default;
                if (BattleUI.SkillStack)   // 12-04 추가 요청_01: 둘 다 오른쪽 아래 세로 (위 = 카피 · 아래 = 돔)
                {
                    Check(burn && rb.xMax > cw - 250 && rb.yMin < 700 && (!dome || (rd.xMax > cw - 250 && rd.yMax <= rb.yMin + 1 && rd.yMin < 400)),
                          $"추가 요청_01: 카피 단추 오른쪽 (x {rb.xMax:0} / {cw:0} · y {rb.yMin:0}) · 돔 단추 그 아래 " + (dome ? $"(y {rd.yMin:0} ~ {rd.yMax:0})" : "(기본 돔 = 없음)"));
                }
                else
                {
                    Check(burn && rb.xMin < 250 && rb.yMin < 250, $"#7 버닝 단추 왼쪽 아래 (x {rb.xMin:0} · y {rb.yMin:0})");
                    Check(!dome || (rd.xMax > cw - 250 && rd.yMin < 250), dome ? $"#7 돔 단추 오른쪽 아래 (x {rd.xMax:0} / {cw:0} · y {rd.yMin:0})" : "#7 돔 단추 (기본 돔 = 단추 없음)");
                }
                Check(hp && !rb.Overlaps(rh) && (!dome || !rd.Overlaps(rh)), $"#7 스킬 단추가 기지 체력판과 안 겹침");
                Capture("v12_07_skill_corners");

                // #8 돔 피격
                foreach (var e in B.enemies) e.dead = true;
                B.shield = 0; B.invulnT = 0; B.immune = 0; B.baseHp = B.baseMax;
                int d0 = World.DomeHits, n0 = Battle.HurtNums;
                B.HurtBase(B.baseMax * 0.2, World.GuardianPos + Vector2.up * 1.2f);
                yield return null; yield return null;
                bool flash = World.I.DomeFlashing; float k = ui.HpK, tk = ui.HpTrailK;
                Capture("v12_08_dome_hit");
                Check(World.DomeHits > d0 && flash && Battle.HurtNums > n0, $"#8 돔 붉게 번쩍 · 피해 숫자 ({Battle.HurtNums - n0})");
                Check(tk > k + 0.1f, $"#8 체력바 따라오는 연한 줄 (빨강 {k:0.00} · 연한 줄 {tk:0.00})");
                yield return Wait(1.0f);
                Check(Mathf.Abs(ui.HpTrailK - ui.HpK) < 0.02f && !World.I.DomeFlashing, $"#8 연한 줄이 따라옴 ({ui.HpTrailK:0.00}) · 번쩍 끝");
                B.baseHp = B.baseMax;

                // #1 중간 보스를 잡아 없어진 뒤 큰 체력바가 남지 않음
                var keepUnits = new List<TurretUnit>(B.units); B.units.Clear();
                var el = B.Spawn(Tables.Stage(8).elite, new Vector2(0.5f, 3.4f)); el.hold = true;
                yield return Wait(0.6f);
                bool shown = ui.BossBarActive && ui.BossAlpha > 0.9f;
                Combat.Raw(el, el.hp + 1, false, B.run.turrets[0]);
                yield return Wait(1.2f);
                Check(shown && !ui.BossBarActive && ui.BossAlpha == 0, $"#1 중간 보스를 잡으면 큰 체력바 사라짐 (전 {shown} · 뒤 보임 {ui.BossBarActive} · 투명도 {ui.BossAlpha:0.00})");
                Capture("v12_01_bossbar_gone");
                B.units.AddRange(keepUnits);
            }

            // ---------- 5) #2 #3 대장 카피 이동 ----------
            yield return NewStage(3, 1203);
            {
                foreach (var e in B.enemies) e.dead = true;
                var g = B.Guardian; float x0 = g.transform.position.x;
                g.targetX = 5f;
                float vmax = 0f;
                for (int i = 0; i < Mathf.RoundToInt(0.3f / Battle.StepSec); i++) { B.Tick(Battle.StepSec); vmax = Mathf.Max(vmax, g.MoveSpeed); }
                float x03 = g.transform.position.x;
                for (int i = 0; i < Mathf.RoundToInt(4f / Battle.StepSec); i++) { B.Tick(Battle.StepSec); vmax = Mathf.Max(vmax, g.MoveSpeed); }
                float xr = g.transform.position.x, gapR = g.FootGap;
                yield return Wait(0.3f); Capture("v12_02_guardian_right");
                g.targetX = -5f;
                for (int i = 0; i < Mathf.RoundToInt(6f / Battle.StepSec); i++) B.Tick(Battle.StepSec);
                float xl = g.transform.position.x, gapL = g.FootGap;
                yield return Wait(0.3f); Capture("v12_02b_guardian_left");
                Check(Mathf.Abs(xr - 4.3f) < 0.05f && Mathf.Abs(xl + 4.3f) < 0.05f, $"#2 대장 카피 좌우 끝 {xl:0.00} ~ {xr:0.00} (±{Tables.Cf("Guardian_X_Max"):0.0})");
                Check(Mathf.Abs(gapR) < 0.06f && Mathf.Abs(gapL) < 0.06f, $"#2 지구 곡면을 따라 내려감 (발 뜸 {gapR:0.000} · {gapL:0.000})");
                Check(vmax <= Tables.Cf("Guardian_Move") + 0.05f, $"#3 묵직하게: 최고 속도 {vmax:0.00}칸/초 (상한 {Tables.Cf("Guardian_Move")}) · 0.3초에 {x03 - x0:0.00}칸");
                g.targetX = 0; for (int i = 0; i < Mathf.RoundToInt(4f / Battle.StepSec); i++) B.Tick(Battle.StepSec);

                // #9 산탄총
                var gt = B.run.turrets[0];
                float r0 = gt.Range;
                Force("g_shotgun");
                Check(Mathf.Abs(gt.Range / r0 - 0.25f) < 0.01f && Tables.Ci("Shotgun_Pellets") == 11, $"#9 산탄총 사거리 x{gt.Range / r0:0.00} ({gt.Range:0.00}칸) · 산탄 {Tables.Ci("Shotgun_Pellets")}발");
            }

            // ---------- 6) #11 충전 사격 연출 ----------
            yield return NewStage(3, 1213);
            {
                Force("g_bB");
                var g = B.Guardian;
                for (int i = 0; i < 6; i++) Tank("moth", new Vector2(-2f + i * 0.8f, World.FieldLo + 3f));
                int c0 = TurretUnit.ChargeBurstCount;
                g.charge = Tables.C("Charge_Need", 120) - 0.5;
                bool aura = false, charging = false;
                for (int i = 0; i < Mathf.RoundToInt(3f / Battle.StepSec) && !aura; i++) { B.baseHp = B.baseMax; B.Tick(Battle.StepSec); charging |= g.Charging; aura |= g.AuraOn; }
                yield return Wait(0.5f);
                aura |= g.AuraOn;
                Capture("v12_11_charge_aura");
                Check(charging && TurretUnit.ChargeBurstCount - c0 >= 3 && aura, $"#11 충전 사격: 금빛 고리 {TurretUnit.ChargeBurstCount - c0}번 · 기운 {aura}");
            }

            // ---------- 7) #4 휩쓸기 · #10 집중 유도탄 (바깥 칸) ----------
            yield return NewStage(12, 1204);
            {
                Force("new_laser"); Force("l_bB");
                var la = B.run.Get("laser");
                la.unit.transform.position = World.SlotPos(4);     // 오른쪽 바깥 칸 (x 4.3)
                for (int i = 0; i < 6; i++) Tank("moth", new Vector2(-3f + i * 1.2f, World.FieldLo + 3f));
                TurretUnit.LastSweep = new Vector2(float.NaN, float.NaN);
                FFK(8f);
                var sw = TurretUnit.LastSweep;
                var h = la.unit.Head;
                float ty = Mathf.Min(World.SpawnY - 0.8f, Tables.Cf("Sweep_Target_Y", 6.5f));
                float XAt(float deg) { float r = deg * Mathf.Deg2Rad; return h.x + Mathf.Cos(r) / Mathf.Max(0.0001f, Mathf.Sin(r)) * (ty - h.y); }
                bool inside = !float.IsNaN(sw.x) && Mathf.Abs(XAt(sw.x)) <= World.HalfW + 0.3f && Mathf.Abs(XAt(sw.y)) <= World.HalfW + 0.3f && XAt(sw.x) > XAt(sw.y);
                Capture("v12_04_sweep_outer");
                Check(inside, $"#4 오른쪽 바깥 칸 휩쓸기 {sw.x:0}° → {sw.y:0}° = 화면 x {(float.IsNaN(sw.x) ? 0 : XAt(sw.x)):0.0} → {(float.IsNaN(sw.x) ? 0 : XAt(sw.y)):0.0} (±{World.HalfW})");
            }
            yield return NewStage(12, 1210);
            {
                Force("new_missile"); Force("m_bB");
                var m = B.run.Get("missile");
                m.unit.transform.position = World.SlotPos(3);      // 왼쪽 바깥 칸 (x -4.3)
                foreach (var e in B.enemies) e.dead = true;
                var tg = Tank("beetle", new Vector2(1.8f, World.FieldLo + 5.5f), 1e6);
                Projectile.OffScreen = 0; double d0 = m.dmgDone; int f0 = m.unit.fired;
                FFK(10f);
                Capture("v12_10_focus_missile");
                Check(m.unit.fired > f0 && m.dmgDone > d0 && Projectile.OffScreen == 0, $"#10 왼쪽 바깥 칸 집중 유도탄 맞힘 (쏨 {m.unit.fired - f0} · 피해 {m.dmgDone - d0:0}) · 화면 밖 사라짐 {Projectile.OffScreen}발");
            }

            Popup.CloseAll(); Game.ToLobby(); yield return null;
            running = false;
        }
    }
}
