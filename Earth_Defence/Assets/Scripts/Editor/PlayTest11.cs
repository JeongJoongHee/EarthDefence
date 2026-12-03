using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 11-21 전투 요청 3개 시험: bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunR11 --play
    /// ① 대장 카피 좌우 이동 ② 특수 능력 단추 ③ 속도 — 12-02 11차: ② = 코스튬 액티브 + 돔 액티브(2회) · ③ = 광고 제거만 x1 > x1.5 > x2 — 화면 = Logs/PlayTest/r11_*.png
    /// </summary>
    public partial class PlayTestRunner
    {
        IEnumerator R11Steps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            var S = SaveData.Cur;
            var font = Object.FindAnyObjectByType<Text>()?.font;
            Lobby.NoIntro = true; Popup.CloseAll();
            S.best = Mathf.Max(S.best, 30); S.stamina = 999;
            Battle.LastSpeed = 1f;
            Game.StartStage(12, 7); yield return Wait(0.4f);
            var b = Battle.I; var ui = Object.FindAnyObjectByType<BattleUI>();
            Tutorial.CloseCur();

            // ---------- ③ 속도 (12-02 11차 #16: 광고 제거를 산 사람만 · x1 > x1.5 > x2 > x1) ----------
            {
                bool hadNoAds = S.iapOnce.Contains("noads");
                S.iapOnce.Remove("noads");
                Battle.LastSpeed = 2f;
                Popup.CloseAll(); Game.StartStage(12, 7); yield return Wait(0.3f); Tutorial.CloseCur();
                var btn = GameObject.Find("Speed")?.GetComponent<Button>();
                bool lockOn = GameObject.Find("Speed/Lock")?.GetComponent<Image>()?.enabled == true;
                Check(btn != null && Battle.I.speed == 1f && Battle.I.SpeedLocked && lockOn, "광고 제거가 없으면 지난 속도(x2)가 있어도 x1 로 시작 · 자물쇠");
                btn.onClick.Invoke(); yield return null;
                Check(Battle.I.speed == 1f && Mathf.Abs(Time.timeScale - 1f) < 0.01f && Toast.Last == L.T("speed_need_noads"), $"잠금: 눌러도 x1 · 안내 \"{Toast.Last}\"");
                S.iapOnce.Add("noads");
                Popup.CloseAll(); Game.StartStage(12, 7); yield return Wait(0.3f); Tutorial.CloseCur();
                b = Battle.I; btn = GameObject.Find("Speed").GetComponent<Button>();
                var seq = new System.Text.StringBuilder(); bool ok = b.speed == 1f && !b.SpeedLocked && GameObject.Find("Speed/Lock")?.GetComponent<Image>()?.enabled == false;
                float[] want = { 1.5f, 2f, 1f };
                foreach (var w in want)
                {
                    btn.onClick.Invoke(); yield return null;
                    string lbl = btn.GetComponentInChildren<Text>().text; seq.Append(lbl).Append(' ');
                    if (Mathf.Abs(b.speed - w) > 0.01f || Mathf.Abs(Time.timeScale - w) > 0.01f) ok = false;
                }
                Check(ok && seq.ToString().Trim() == "x1.5 x2 x1", $"광고 제거: 속도 단추 {seq.ToString().Trim()} (누를 때마다 · 게임 시간도 같이 · x0.5 없음)");
                btn.onClick.Invoke(); btn.onClick.Invoke(); yield return null;     // x2
                Popup.CloseAll(); Game.StartStage(12, 7); yield return Wait(0.2f);
                Check(Battle.I.speed == 2f && GameObject.Find("Speed").GetComponentInChildren<Text>().text == "x2", "광고 제거: 고른 속도는 다음 전투에도 (앱을 끌 때까지)");
                Battle.LastSpeed = 1f;
                if (!hadNoAds) S.iapOnce.Remove("noads");
                Popup.CloseAll(); Game.StartStage(12, 7); yield return Wait(0.3f);      // x1 로 다시 시작 (단추 글자도)
                b = Battle.I; ui = Object.FindAnyObjectByType<BattleUI>(); Tutorial.CloseCur();
            }

            // ---------- ① 좌우 이동 ----------
            {
                var g = b.Guardian; float x0 = g.transform.position.x;
                var ev = new PointerEventData(EventSystem.current) { position = World.I.cam.WorldToScreenPoint(new Vector3(5.3f, 0f, 0f)) };
                ui.OnPointerDown(ev); yield return Wait(1.6f);   // 12차 #3: 5.8칸/초라 끝(±4.3)까지 1초 남짓
                float xr = g.transform.position.x;
                ev.position = World.I.cam.WorldToScreenPoint(new Vector3(-0.8f, 0f, 0f)); ui.OnDrag(ev); yield return Wait(1.6f);
                float xm = g.transform.position.x;
                float max = Tables.Cf("Guardian_X_Max", 1.5f);
                Check(Tables.Ci("Guardian_Fixed", 1) == 0 && Mathf.Abs(x0) < 0.05f && Mathf.Abs(xr - max) < 0.08f && Mathf.Abs(xm + 0.8f) < 0.08f,
                      $"화면을 끌면 대장 카피가 좌우로 (가운데 {x0:0.00} → 오른쪽 끝 {xr:0.00} · 범위 ±{max} → {xm:0.00})");
                var gsr = g.GetComponentInChildren<SpriteRenderer>(); var tsr = b.units.Count > 1 ? b.units[1].GetComponentInChildren<SpriteRenderer>() : null;
                if (max + 0.6f < World.SlotXV[1] - 0.6f) Check(true, $"움직이는 범위(±{max})가 옆 터렛 칸(±{World.SlotXV[1]})과 안 겹침");
                else Check(gsr != null && (tsr == null || gsr.sortingOrder > tsr.sortingOrder), $"12차 #2: 범위 ±{max} 는 바깥 칸까지 — 대장 카피가 터렛 앞으로 지나감 (순서 {gsr?.sortingOrder} > {tsr?.sortingOrder})");
                ev.position = World.I.cam.WorldToScreenPoint(new Vector3(1.2f, 0f, 0f)); ui.OnDrag(ev); yield return Wait(0.6f);
                Capture("r11_1_move");
            }

            // ---------- ② 특수 능력 (12-02 11차 #13 #14) ----------
            {
                string costume0 = S.costume, frame0 = S.frame; var frames0 = new System.Collections.Generic.List<string>(S.frames);
                // 기본 코스튬 + 기본 돔: 왼쪽 단추(버닝)만
                S.costume = "basic"; S.frame = "basic";
                Popup.CloseAll(); Game.StartStage(12, 7); yield return Wait(0.3f); Tutorial.CloseCur();
                b = Battle.I;
                var bb = GameObject.Find("SkillBurn"); var bd = GameObject.Find("SkillDome");
                Check(bb && !bd && !b.CanBurn && !b.HasDome && b.skillCdG > 5f, $"기본 돔: 오른쪽 단추 없음 · 왼쪽 = 코스튬 액티브 ({b.costume?.skillName}) · 시작 {Tables.Ci("Skill_First_Wait", 10)}초는 기다림");
                b.skillCdG = 0; yield return null;
                var gt = b.run.Get("guardian");
                float cd0 = gt.Cooldown * b.BurnCdMul;
                bb.transform.Find("Face").GetComponent<Button>().onClick.Invoke(); yield return null;
                float cd1 = gt.Cooldown * b.BurnCdMul;
                var cr = b.costume;
                Check(b.Burning && b.burnUsed == 1 && Mathf.Abs(cd1 - cd0 / (1f + (float)cr.skillVal1 / 100f)) < 1e-4f && System.Math.Abs(b.BurnDmgMul - (1 + cr.skillVal2 / 100)) < 1e-9
                      && Mathf.Abs(b.skillCdG - cr.skillCd) < 0.2f && Mathf.Abs(b.burnT - cr.skillDur) < 0.2f,
                      $"버닝(우주 대원): {cr.skillDur}초 공격 간격 {cd0:0.000} > {cd1:0.000}초 · 피해 x{b.BurnDmgMul} · 쿨타임 {b.skillCdG:0}초");
                bb.transform.Find("Face").GetComponent<Button>().onClick.Invoke(); yield return null;
                Check(b.burnUsed == 1, "쿨타임 중엔 다시 안 됨");
                yield return Wait(cr.skillDur + 0.3f);
                Check(!b.Burning && Mathf.Abs(b.BurnCdMul - 1f) < 1e-6f, "액티브 시간이 끝나면 원래대로");

                // 다른 코스튬 액티브: 기사(보호막 + 아군 공속) · 해적(화염 피해 + 아군 피해) · 상어(치명) · 온천 유자(회복 + 피해 + 공속)
                foreach (var cid in new[] { "knight", "pirate", "shark", "onsen" })
                {
                    S.costume = cid;
                    Popup.CloseAll(); Game.StartStage(12, 7); yield return Wait(0.3f); Tutorial.CloseCur();
                    b = Battle.I; var c = b.costume;
                    foreach (var e in b.enemies) e.dead = true;
                    yield return null;
                    var foe = b.Spawn("moth", new Vector2(0.5f, 3f)); foe.hold = true; yield return Wait(0.2f);
                    double fh0 = foe.hp, sh0 = b.shield; b.baseHp = b.baseMax * 0.5; double hp0 = b.baseHp;
                    b.skillCdG = 0; bool used = b.UseBurn(); yield return null;
                    bool ok = used && b.teamT > 0 && Mathf.Abs(b.skillCdG - c.skillCd) < 0.2f;
                    string what = "";
                    switch (c.skillKind)
                    {
                        case "shield_haste": ok &= b.shield - sh0 > b.baseMax * c.skillVal1 / 100 * 0.99 && System.Math.Abs(b.TeamCdPct - c.skillVal2) < 1e-6; what = $"보호막 +{(b.shield - sh0) / b.baseMax * 100:0}% · 공속 +{b.TeamCdPct}%"; break;
                        case "meteor_burn": ok &= foe.hp < fh0 && System.Math.Abs(b.TeamDmgMul - (1 + c.skillVal2 / 100)) < 1e-6; what = $"적 -{(fh0 - foe.hp) / foe.maxHp * 100:0}% · 피해 x{b.TeamDmgMul:0.00}"; break;
                        case "team_crit": ok &= System.Math.Abs(b.TeamCrit - c.skillVal1 / 100) < 1e-6 && System.Math.Abs(b.TeamCritDmg - c.skillVal2 / 100) < 1e-6; what = $"치명 +{b.TeamCrit * 100:0}%p · 치명 피해 +{b.TeamCritDmg * 100:0}%"; break;
                        case "yuzu_blessing": ok &= b.baseHp - hp0 > b.baseMax * c.skillVal1 / 100 * 0.99 && System.Math.Abs(b.TeamCdPct - Tables.C("Skill_Yuzu_Haste", 25)) < 1e-6 && System.Math.Abs(b.TeamDmgMul - (1 + c.skillVal2 / 100)) < 1e-6; what = $"회복 +{(b.baseHp - hp0) / b.baseMax * 100:0}% · 피해 x{b.TeamDmgMul:0.00} · 공속 +{b.TeamCdPct}%"; break;
                    }
                    var face = GameObject.Find("SkillBurn/Name")?.GetComponent<Text>();
                    Check(ok && face != null && face.text == c.skillName, $"{c.name} 액티브 \"{c.skillName}\" ({c.skillKind}): {what}");
                    if (cid == "onsen") { yield return Wait(0.3f); Capture("r11_4_costume_active"); }
                    yield return Wait(c.skillDur + 0.3f);
                    Check(b.teamT <= 0 && System.Math.Abs(b.TeamDmgMul - 1) < 1e-9 && b.TeamCdPct == 0 && b.TeamCrit == 0, $"{c.name}: {c.skillDur}초 뒤 아군 버프 끝");
                }

                // 돔 액티브 4종 (한 판 2번)
                S.costume = "basic";
                foreach (var fid in new[] { "frost", "prism", "thorn", "bloom" })
                {
                    if (S.FrameStar(fid) <= 0) S.SetFrameStar(fid, 1);
                    S.frame = fid;
                    Popup.CloseAll(); Game.StartStage(12, 7); yield return Wait(0.3f); Tutorial.CloseCur();
                    b = Battle.I; var f = b.frame;
                    bd = GameObject.Find("SkillDome");
                    var nameT = GameObject.Find("SkillDome/Name")?.GetComponent<Text>(); var usesT = GameObject.Find("SkillDome/Uses")?.GetComponentInChildren<Text>();
                    foreach (var e in b.enemies) e.dead = true;
                    yield return null;
                    var es = new System.Collections.Generic.List<Enemy>();
                    string[] ids = { "fire", "moth", "planet" };
                    for (int i = 0; i < ids.Length; i++) { var e = b.Spawn(ids[i], new Vector2(-2.5f + i * 2.5f, ids[i] == "planet" ? 4.5f : 2.5f)); e.hold = true; es.Add(e); }
                    yield return Wait(0.2f);
                    Check(bd && nameT && nameT.text == f.skillName && usesT && usesT.text == $"{f.uses}/{f.uses}" && !b.CanDome, $"{f.name}: 오른쪽 단추 \"{nameT?.text}\" · 남은 횟수 {usesT?.text}");
                    string what = "";
                    for (int k = 1; k <= 2; k++)
                    {
                        b.skillCdD = 0; if (fid == "bloom") b.baseHp = b.baseMax * 0.4;
                        double h0 = b.baseHp;
                        bool used = b.UseDome(); yield return null;
                        bool eff = fid switch
                        {
                            "frost" => es.TrueForAll(e => e.dead || e.Paralyzed),
                            "prism" => b.domeAtkT > 0 && System.Math.Abs(b.TeamDmgMul - (1 + b.frameVal / 100)) < 1e-6,
                            "thorn" => b.Invulnerable && Mathf.Abs(b.invulnT - (float)b.frameVal) < 0.1f,
                            _ => b.baseHp - h0 > b.baseMax * b.frameVal / 100 * 0.99,
                        };
                        what = fid switch { "frost" => $"빙결 {b.frameVal}초", "prism" => $"공격력 x{b.TeamDmgMul:0.00} {f.dur}초", "thorn" => $"무적 {b.invulnT:0.0}초", _ => $"회복 +{(b.baseHp - h0) / b.baseMax * 100:0}%" };
                        Check(used && eff && b.domeUsed == k && (k < 2 ? Mathf.Abs(b.skillCdD - (float)f.cd) < 0.2f : b.DomeSpent), $"{f.name} {k}번째: {what} · 남은 {b.DomeLeft}/{f.uses}");
                        if (fid == "thorn" && k == 1)
                        {   // 무적 동안 맞아도 기지 체력 그대로
                            double hb = b.baseHp; b.HurtBase(100, new Vector2(0, 0), null); yield return null;
                            Check(b.baseHp == hb, "가시 무적: 맞아도 기지 체력 그대로");
                        }
                        if (k == 1 && fid == "frost") { yield return Wait(0.35f); Capture("r11_2_skills"); }
                        yield return Wait(fid == "frost" ? (float)b.frameVal + 0.3f : 0.2f);
                    }
                    b.skillCdD = 0; yield return null;
                    Check(!b.CanDome && !b.UseDome() && b.domeUsed == 2 && usesT.text == $"0/{f.uses}", $"{f.name}: 2번 쓴 뒤엔 더 안 됨 (0/{f.uses})");
                }
                // 꽃 돔: 체력이 가득이면 횟수를 안 씀
                {
                    S.frame = "bloom"; Popup.CloseAll(); Game.StartStage(12, 7); yield return Wait(0.3f); Tutorial.CloseCur();
                    b = Battle.I; b.baseHp = b.baseMax; b.skillCdD = 0;
                    bool used = b.UseDome(); yield return null;
                    Check(!used && b.domeUsed == 0 && Toast.Last == L.T("dome_full_hp"), "생명의 꽃: 체력이 가득이면 안 씀 (횟수 그대로)");
                }
                // 예전 자동 효과는 없음: 기본 돔으로 40초 동안 frameFired 0
                {
                    S.frame = "frost"; Popup.CloseAll(); Game.StartStage(12, 7); yield return Wait(0.3f); Tutorial.CloseCur();
                    b = Battle.I; for (int i = 0; i < 30 * 60 && b.st == Battle.St.Play; i++) { b.Tick(Battle.StepSec); b.baseHp = b.baseMax; }
                    Check(b.frameFired == 0 && b.domeUsed == 0, "돔 효과는 단추로만 (자동으로 안 남)");
                }
                Capture("r11_3_cooldown");
                S.costume = costume0; S.frame = frame0; S.frames = frames0;
            }
            {
                var bad = new System.Collections.Generic.HashSet<char>();
                var keys = new System.Collections.Generic.List<string> { "speed_need_noads", "dome_full_hp", "look_active_fmt" };
                foreach (var k in keys) foreach (char ch in L.T(k)) if (ch > ' ' && font != null && !font.HasCharacter(ch)) bad.Add(ch);
                foreach (var c in Tables.Costumes) foreach (char ch in c.skillName + c.skillDesc) if (ch > ' ' && font != null && !font.HasCharacter(ch)) bad.Add(ch);
                foreach (var f in Tables.Frames) foreach (char ch in f.skillName + f.desc) if (ch > ' ' && font != null && !font.HasCharacter(ch)) bad.Add(ch);
                Check(bad.Count == 0 && Art.Icon("lock") && Art.Icon("skill_burn"), "단추 글자 · 아이콘 (글꼴에 있음)" + (bad.Count > 0 ? " 없는 글자 " + new string(new System.Collections.Generic.List<char>(bad).ToArray()) : ""));
            }
            Battle.LastSpeed = 1f;
            running = false;
        }
    }
}
