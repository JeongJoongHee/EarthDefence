using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 12-02 11차 수정안 (요청 사항/11차_수정안_기획서.md) 시험: bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunRev11 --play
    /// 온천 김 · 타이틀 1.3배 · 끈끈이 반투명 · 스토리 다시 보기 · 외형 5등급 · 테두리 · 액티브 줄 · 작은 글자 · 광고 제거 설명 — 화면 = Logs/PlayTest/v11_*.png
    /// </summary>
    public partial class PlayTestRunner
    {
        IEnumerator Rev11Steps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            var S = SaveData.Cur;
            var font = Object.FindAnyObjectByType<Text>()?.font;
            Lobby.NoIntro = true;
            yield return Wait(0.4f);
            Popup.CloseAll();
            S.best = Mathf.Max(S.best, 30); S.stamina = 999; S.dia = System.Math.Max(S.dia, 100000);

            // ---------- 1) 표 ----------
            {
                var bad = new HashSet<char>();
                foreach (var l in Tables.Story.Values) foreach (var r in l) foreach (char ch in r.text) if (ch > ' ' && font && !font.HasCharacter(ch)) bad.Add(ch);
                foreach (var k in new[] { "story_prev", "enemy_normal_head", "elite_head_short", "boss_head_short", "elite_stage_sub", "speed_need_noads", "dome_full_hp", "look_active_fmt", "story_replay", "story_none", "skill_none" })
                    foreach (char ch in L.T(k)) if (ch > ' ' && font && !font.HasCharacter(ch)) bad.Add(ch);
                var noads = Tables.Products.Find(p => p.id == "p_noads");
                Check(bad.Count == 0 && noads != null && noads.desc.Contains("배속"), $"새 글자 모두 글꼴에 있음 · 광고 제거 설명 \"{noads?.desc}\"" + (bad.Count > 0 ? " 없는 글자 " + new string(new List<char>(bad).ToArray()) : ""));
                int pro = 0, epi = 0; foreach (var r in Tables.StoryOf("prologue")) if (!string.IsNullOrEmpty(r.cut)) pro++;
                var ep = Tables.StoryOf("ending"); if (ep != null) foreach (var r in ep) if (!string.IsNullOrEmpty(r.cut)) epi++;
                var cuts = new HashSet<string>(); foreach (var r in Tables.StoryOf("prologue")) if (!string.IsNullOrEmpty(r.cut)) cuts.Add(r.cut);
                Check(pro == Tables.StoryOf("prologue").Count && cuts.Count == 8, $"스토리 Cut 칸: 처음 {pro}줄 (컷 {cuts.Count}장) · 엔딩 {epi}줄");
                int[] gn = new int[6]; foreach (var r in Tables.Costumes) if (r.enabled) gn[Mathf.Clamp(r.grade, 0, 5)]++;
                int[] mn = new int[6]; foreach (var r in Tables.Mounts) if (r.enabled) mn[Mathf.Clamp(r.grade, 0, 5)]++;
                bool skills = true; foreach (var r in Tables.Costumes) if (!r.HasSkill || r.skillDur <= 0 || r.skillCd <= 0) skills = false;
                Check(skills && Tables.Costume("onsen").grade == 5 && Tables.Mount("tub").grade == 5 && Tables.Costume("rain").grade == 1 && Tables.Mount("ladybug").grade == 1,
                      $"오픈 등급 코스튬 {string.Join("/", gn)} · 탈것 {string.Join("/", mn)} · 코스튬 {Tables.Costumes.Count}종 모두 액티브 · 전설 = 온천 유자 · 온천 나무 욕조");
                bool frames = true; foreach (var f in Tables.Frames) if (f.id != "basic" && (f.uses != 2 || string.IsNullOrEmpty(f.skillName))) frames = false;
                Check(frames && Tables.Frame("basic").effect == "none", "돔: 기본 = 액티브 없음 · 나머지 한 판 2번");
            }

            // ---------- 2) 타이틀 1.3배 · 온천 김 ----------
            {
                Game.ToTitle(); yield return Wait(1.2f);
                var w = LobbyWalker.I;
                float ts = w ? w.transform.localScale.x : 0f;
                int steamT = World.I.SteamLive;
                Capture("v11_01_title");
                bool so = StoryView.Off; StoryView.Off = true; Title.I.Enter(); yield return Wait(0.3f); StoryView.Off = so;
                Popup.CloseAll(); yield return Wait(1f);
                float ls = LobbyWalker.I ? LobbyWalker.I.transform.localScale.x : 0f;
                Check(Mathf.Abs(ts - Tables.Cf("Title_Walker_Scale", 1.3f)) < 0.01f && Mathf.Abs(ls - 1f) < 0.01f, $"대장 카피 타이틀 {ts:0.00}배 · 로비 {ls:0.00}배");
                int steamL = World.I.SteamLive;
                Check(Tables.Ci("Earth_Steam_On", 1) == 1 && steamT > 0 && steamL > 0, $"온천 김: 타이틀 {steamT} · 로비 {steamL}개");
                Capture("v11_02_lobby");
                Game.StartStage(3, 5); yield return Wait(1.2f); Tutorial.CloseCur();
                int steamB = World.I.SteamLive;
                Check(steamB > 0, $"전투 바닥에도 온천 김 {steamB}개");
                Tables.SetC("Earth_Steam_On", 0); yield return Wait(2.5f);
                int off = World.I.SteamLive; Tables.SetC("Earth_Steam_On", 1);
                Check(off == 0, "Earth_Steam_On 0 = 김 끔");
            }

            // ---------- 3) 끈끈이 반투명 (유성을 안 가림) ----------
            {
                var b = Battle.I;
                foreach (var e in b.enemies) e.dead = true;
                yield return null;
                var tr = b.run.Get("guardian");
                var pool = new Attacks29Probe(tr, new Vector2(0, 2.5f));
                b.Add(pool.p); yield return Wait(0.9f);
                var srs = pool.Renderers();
                float body = srs.Count > 0 ? srs[0].color.a : -1, rim = srs.Count > 1 ? srs[1].color.a : -1;
                int order = srs.Count > 0 ? srs[0].sortingOrder : -1;
                var e1 = b.Spawn("pebble", new Vector2(0, 2.5f)); e1.hold = true; yield return null;
                int eo = e1.GetComponentInChildren<SpriteRenderer>().sortingOrder;
                Check(Mathf.Abs(body - Tables.Cf("Slime_Alpha", 0.32f)) < 0.03f && Mathf.Abs(rim - Tables.Cf("Slime_Rim_Alpha", 0.48f)) < 0.03f && order == 3 && order < eo,
                      $"끈끈이: 본체 투명도 {body:0.00} · 테두리 {rim:0.00} · 순서 {order} < 운석 {eo}");
                Capture("v11_03_slime");
            }

            // ---------- 4) 로비: 스테이지 칸 · 스토리 다시 보기 ----------
            {
                Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
                S.stage = 1; S.elite = false; Game.Lobby.SetTab(0); yield return Wait(0.4f);
                var rb = GameObject.Find("StoryReplay")?.GetComponent<Button>();
                Check(rb != null, "스테이지 칸 오른쪽 위 [스토리 다시 보기]");
                Capture("v11_04_stage_card");
                bool off = StoryView.Off; StoryView.Off = false;
                rb.onClick.Invoke(); yield return Wait(0.4f);
                var v = StoryView.Cur; string first = v ? v.CurText : "";
                Check(v != null && first == Tables.StoryOf("prologue")[0].text.Replace("\\n", "\n"), "스테이지 1 다시 보기 = 처음 시작 스토리부터");
                yield return Wait(2.5f); Capture("v11_05_story_replay");
                for (int i = 0; i < 80 && StoryView.Cur != null; i++) { StoryView.Cur.Next(); yield return null; }
                yield return Wait(0.3f);
                Check(StoryView.Cur == null && Game.Lobby != null && Battle.I == null, "다시 보기가 끝나면 로비 그대로 (전투 안 함)");
                StoryView.Off = off;
                S.stage = 8; S.elite = true; Game.Lobby.Refresh(); yield return Wait(0.3f); Capture("v11_06_stage_elite");
                S.elite = false; Game.Lobby.Refresh(); yield return Wait(0.3f); Capture("v11_06b_stage_normal");
                S.stage = 84; Game.Lobby.Refresh(); yield return Wait(0.3f); Capture("v11_06c_stage_84");
            }

            // ---------- 5) 외형 탭: 등급 순 · 테두리 · 액티브 줄 ----------
            {
                foreach (int sub in new[] { 2, 3 })
                {
                    bool mount = sub == 3;
                    Looks.sub = sub; Game.Lobby.SetTab(6); yield return Wait(0.4f);
                    var rows = new List<RectTransform>();
                    foreach (var rt in Object.FindObjectsByType<RectTransform>(FindObjectsSortMode.None)) if (rt.name.StartsWith(mount ? "M_" : "C_") && rt.parent && rt.GetComponent<Image>()) rows.Add(rt);
                    rows.Sort((x, y) => y.anchoredPosition.y.CompareTo(x.anchoredPosition.y));
                    int last = -1; bool sorted = true, border = true, active = true; var order = new List<string>();
                    foreach (var rt in rows)
                    {
                        string id = rt.name.Substring(2); var r = mount ? Tables.Mount(id) : Tables.Costume(id);
                        order.Add(r.grade.ToString());
                        if (r.grade < last) sorted = false; last = r.grade;
                        var bd = rt.Find("GradeBorder")?.GetComponent<Image>();
                        var gc = Tables.Grade(Mathf.Max(1, r.grade)).color; if (r.grade > 0 && (bd == null || Mathf.Abs(bd.color.r - gc.r) + Mathf.Abs(bd.color.g - gc.g) + Mathf.Abs(bd.color.b - gc.b) > 0.02f)) border = false;   // 빛 숨쉬기는 투명도만
                        if (!mount && rt.Find("Active") == null) active = false;
                    }
                    var open = Tables.OpenLooks(mount);
                    Check(rows.Count == open.Count && sorted && border && active, $"{(mount ? "탈것" : "코스튬")} {rows.Count}줄 등급 순 ({string.Join("", order)}) · 장비 등급 색 테두리" + (mount ? "" : " · 액티브 줄"));
                    Capture(mount ? "v11_08_looks_mount" : "v11_07_looks_costume");
                    if (!mount)
                    {
                        var sc = Object.FindAnyObjectByType<ScrollRect>(); if (sc) { sc.verticalNormalizedPosition = 0f; yield return Wait(0.2f); Capture("v11_07b_looks_costume_end"); }
                        Looks.previewCostume = "onsen"; Game.Lobby.SetTab(6); yield return Wait(0.4f);
                        bool line = false; foreach (var t in Object.FindObjectsByType<Text>(FindObjectsSortMode.None)) if (t.text.Contains(Tables.Costume("onsen").skillName)) line = true;
                        Check(line && GameObject.Find("BackNow") != null, "미리 보기: 액티브 이름 · [지금 모습으로]");
                        Capture("v11_09_preview_onsen");
                        Looks.previewCostume = null;
                    }
                }
            }

            // ---------- 6) 작은 글자 (명세 #9: 26 아래 없음) ----------
            {
                var small = new List<string>();
                // 칸에 맞춰 줄일 땐 28 x 0.75 = 21 까지
                void Scan(string where)
                {
                    foreach (var t in Object.FindObjectsByType<Text>(FindObjectsSortMode.None))
                        if (t.isActiveAndEnabled && !string.IsNullOrEmpty(t.text) && t.fontSize < Mathf.FloorToInt(28 * UIKit.MinFit) && !t.resizeTextForBestFit && t.GetComponent<AutoShrink>() == null) small.Add($"{where}:{t.name}({t.fontSize}) \"{(t.text.Length > 8 ? t.text.Substring(0, 8) : t.text)}\"");
                }
                for (int tab = 0; tab < 7; tab++) { if (tab == 6) Looks.sub = 0; Game.Lobby.SetTab(tab); yield return Wait(0.3f); Scan("탭" + tab); }
                Game.StartStage(3, 5); yield return Wait(0.6f); Tutorial.CloseCur(); Scan("전투");
                Capture("v11_10_battle");
                Check(small.Count == 0, $"글자 {Mathf.FloorToInt(28 * UIKit.MinFit)} 아래 {small.Count}곳 (작은 글자 20~24 > 26~28, 칸에 맞춰 줄이는 글자는 28 x {UIKit.MinFit} 까지) " + string.Join(" ", small.GetRange(0, Mathf.Min(12, small.Count))));
            }
            Popup.CloseAll(); Game.ToLobby(); yield return null;
            running = false;
        }

        /// <summary>시험용 끈끈이 웅덩이 (SlimePool 을 그대로 만들고 그림만 꺼내 봄)</summary>
        class Attacks29Probe
        {
            public readonly SlimePool p;
            public Attacks29Probe(TurretInst tr, Vector2 at) { p = new SlimePool(tr, at + Vector2.up * 0.5f, at, 0.9f, 6f, 0.5f, 0, false, 0.05f); }
            public List<SpriteRenderer> Renderers()
            {
                var l = new List<SpriteRenderer>();
                foreach (var sr in Object.FindObjectsByType<SpriteRenderer>(FindObjectsSortMode.None)) if (sr.name == "slime") { l.Add(sr); var rim = sr.transform.Find("rim"); if (rim) l.Add(rim.GetComponent<SpriteRenderer>()); break; }
                return l;
            }
        }
    }
}
