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
                var ep = Tables.StoryOf("epilogue"); if (ep != null) foreach (var r in ep) if (!string.IsNullOrEmpty(r.cut)) epi++;
                var cuts = new HashSet<string>(); foreach (var r in Tables.StoryOf("prologue")) if (!string.IsNullOrEmpty(r.cut)) cuts.Add(r.cut);
                Check(pro == Tables.StoryOf("prologue").Count && cuts.Count == 8, $"스토리 Cut 칸: 처음 {pro}줄 (컷 {cuts.Count}장) · 엔딩 {epi}줄");
                {   // 12-03 Antigravity 남은 5컷 (pro_07 · pro_08 · epi_01 · epi_03 · epi_04) → 12컷 모두 그림
                    var all = new HashSet<string>(cuts); if (ep != null) foreach (var r in ep) if (!string.IsNullOrEmpty(r.cut)) all.Add(r.cut);
                    var miss = new List<string>(); int okSize = 0;
                    foreach (var c in all) { var sp = Art.StoryCut(c); if (sp == null) miss.Add(c); else if ((int)sp.rect.width == 920 && (int)sp.rect.height == 820) okSize++; }
                    Check(all.Count == 12 && miss.Count == 0 && okSize == 12, $"스토리 컷 그림 {all.Count - miss.Count} / {all.Count}장 (920x820 {okSize}장)" + (miss.Count > 0 ? " 없음: " + string.Join(" ", miss) : ""));
                }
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

            // ---------- 3b) 11차 결과 의견 (v11-play): 보스 · 중간 보스 큰 체력바 · 타격감 · 화면 흔들림 ----------
            {
                var b = Battle.I; var ui = Object.FindAnyObjectByType<BattleUI>();
                foreach (var e in b.enemies) e.dead = true;
                yield return Wait(0.6f);
                var tr = b.run.Get("guardian");
                // 터렛이 계속 쏘면 "맞은 뒤 제 모양으로" 를 못 봄 → 이 시험 동안만 터렛을 뺌 (끝에 되돌림, 날아가던 탄은 처음 0.5초 안에 다 닿음)
                var keepUnits = new List<TurretUnit>(b.units); b.units.Clear();
                var st3 = Tables.Stage(3);
                var el = b.Spawn(st3.elite, new Vector2(-1.2f, 3.2f)); el.hold = true;
                yield return Wait(0.5f);
                var nameT = GameObject.Find("BossBar/BossName")?.GetComponent<Text>();
                var wbar = el.transform.Find("BarBg")?.GetComponent<SpriteRenderer>();
                Check(ui != null && ui.BossOf == el && ui.BossAlpha > 0.9f && b.BossBarOf == el && nameT != null && nameT.text == el.row.name && wbar != null && !wbar.enabled,
                      $"중간 보스가 나오면 위에 큰 체력바 (이름 {nameT?.text} · 보임 {ui?.BossAlpha:0.0}) · 머리 위 작은 줄은 숨김");
                Combat.Raw(el, el.maxHp * 0.3, false, tr); yield return null; yield return null;
                float k1 = ui.BossK, t1 = ui.BossTrailK; Vector2 off1 = el.VisualOffset; float p1 = el.PunchNow; float sx = el.transform.localScale.x, sy = el.transform.localScale.y;
                Check(Mathf.Abs(k1 - 0.7f) < 0.02f && t1 > k1 + 0.2f, $"맞으면 체력바 70% · 깎인 만큼 흰 줄이 잠깐 남음 (빨강 {k1:0.00} · 흰 줄 {t1:0.00})");
                Check(p1 > 0 && off1.magnitude > 0.001f && Mathf.Abs(sx - sy) > 0.001f && el.Pos == (Vector2)el.Pos, $"타격감: 맞으면 찌그러짐 (가로 {sx:0.00} · 세로 {sy:0.00}) · 그림만 뒤로 {off1.magnitude:0.000}칸");
                Capture("v11_11_elite_bar");
                yield return Wait(1.0f);
                Check(Mathf.Abs(ui.BossTrailK - ui.BossK) < 0.02f && el.PunchNow == 0 && el.VisualOffset.magnitude < 0.0001f && Mathf.Abs(el.transform.localScale.x - el.transform.localScale.y) < 0.0001f,
                      $"흰 줄이 따라옴 ({ui.BossTrailK:0.00}) · 적 그림은 제 모양 · 제자리");
                {   // 보고서용: 일반 적이 치명타를 맞은 직후 6장 (1/30초 간격 · 이어 붙이면 찌그러짐 > 튀어 오름 > 제 모양)
                    for (int fx = 0; fx < 2; fx++) {      // 0 = 예전 (Hit_Fx_On 0) · 1 = 이번
                    Tables.SetC("Hit_Fx_On", fx);
                    var hz = b.Spawn(st3.enemies[0], new Vector2(1.7f, 0.8f)); hz.hold = true; yield return Wait(0.4f);
                    var sp = World.I.cam.WorldToScreenPoint(hz.Pos);
                    Log($"hitpos {sp.x:0} {sp.y:0} {Screen.width} {Screen.height}");
                    Time.captureDeltaTime = 1f / 30f; yield return null;
                    Combat.Raw(hz, 1, true, tr);
                    for (int f = 0; f < 6; f++) { yield return null; Capture((fx == 0 ? "v11_14_hitold_" : "v11_14_hit_") + f); }
                    Time.captureDeltaTime = 0; hz.dead = true; yield return Wait(0.3f);
                    }
                    Tables.SetC("Hit_Fx_On", 1);
                }
                var bo = b.Spawn(st3.boss, new Vector2(1.2f, 3.6f)); bo.hold = true;
                yield return Wait(0.5f);
                var tagT = GameObject.Find("BossBar/Tag")?.GetComponentInChildren<Text>();
                Check(ui.BossOf == bo && tagT != null && tagT.text == L.T("boss_head_short") && wbar.enabled, $"보스가 나오면 보스가 먼저 ({tagT?.text}) · 중간 보스는 머리 위 줄이 다시 보임");
                Capture("v11_12_boss_bar");
                int s0 = Fx.Shakes; var cam0 = World.I.cam.transform.position;
                Combat.Raw(bo, bo.maxHp * 0.05, true, tr); float shk = Fx.ShakeNow; yield return null;
                Check(Fx.Shakes == s0 + 1 && shk > 0 && World.I.cam.transform.position == cam0, $"치명타가 보스에 맞으면 화면 흔들림 (세기 {shk:0.000}) · 판정 계산 때 카메라는 제자리");
                var pe = b.Spawn("pebble", new Vector2(0, 2f)); pe.hold = true; yield return null;
                Tables.SetC("Hit_Fx_On", 0); Combat.Raw(pe, 1, false, tr); yield return null; float poff = pe.PunchNow; Tables.SetC("Hit_Fx_On", 1);
                Combat.Raw(pe, 1, false, tr); yield return null;
                Check(poff == 0 && pe.PunchNow > 0, "Hit_Fx_On 0 = 예전 (찌그러짐 없음) · 1 = 타격감");
                pe.dead = true;
                int s1 = Fx.Shakes;
                Combat.Raw(bo, bo.hp + 1, false, tr); yield return Wait(0.3f);
                Check(Fx.Shakes > s1 && ui.BossOf == el, $"보스를 잡으면 크게 흔들림 · 체력바는 남은 중간 보스로");
                Combat.Raw(el, el.hp + 1, false, tr); yield return Wait(1.0f);
                Check(ui.BossAlpha == 0 && !GameObject.Find("BossBar"), "보스 · 중간 보스가 다 사라지면 체력바도 사라짐");
                b.units.AddRange(keepUnits);
            }

            // ---------- 4) 로비: 스테이지 칸 · 스토리 다시 보기 ----------
            {
                Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
                S.stage = 1; S.elite = false; Game.Lobby.SetTab(0); yield return Wait(0.4f);
                var rb = GameObject.Find("StoryReplay")?.GetComponent<Button>();
                Check(rb != null, "스테이지 칸 오른쪽 위 [스토리 다시 보기]");
                Capture("v11_04_stage_card");
                {   // 11차 결과 의견 (v11-stage): 접기 / 펼치기
                    var fb = GameObject.Find("StageFold")?.GetComponent<Button>();
                    var cardRT = GameObject.Find("StageCard").GetComponent<RectTransform>(); float h0 = cardRT.sizeDelta.y;
                    Check(fb != null && !Lobby.StageFold && fb.GetComponentInChildren<Text>().text == L.T("stage_fold"), "스테이지 칸 아래 [접기] 단추 (처음 = 펼침)");
                    fb.onClick.Invoke(); yield return Wait(0.3f);
                    float h1 = cardRT.sizeDelta.y;
                    Check(Lobby.StageFold && h1 < h0 - 250 && GameObject.Find("StageCard/EnemyBox/Enemies") == null && GameObject.Find("BossBox") == null && GameObject.Find("WeakBadge") != null
                          && GameObject.Find("StageCard/Dungeon/GimBox") != null && fb.GetComponentInChildren<Text>().text == L.T("stage_unfold"),
                          $"접으면 몬스터 · 보스 줄을 숨김 (칸 {h0:0} > {h1:0}) · 기믹 · 약점은 남음 · 단추 글 [{L.T("stage_unfold")}]");
                    Capture("v11_04b_stage_folded");
                    fb.onClick.Invoke(); yield return Wait(0.3f);
                    Check(!Lobby.StageFold && Mathf.Abs(cardRT.sizeDelta.y - h0) < 0.5f && GameObject.Find("StageCard/EnemyBox/Enemies") != null, "다시 누르면 펼침 (처음 높이)");
                }
                {   // 11차 결과 의견 (v11-font): 카피 장비 능력창은 이전으로
                    Game.Lobby.SetTab(2); yield return Wait(0.3f);
                    var tx = GameObject.Find("Stat0")?.GetComponentsInChildren<Text>();
                    Check(tx != null && tx.Length == 2 && tx[0].fontSize == Art.FontSize(26) && tx[1].fontSize == Art.FontSize(32) && tx[1].color == Art.Ink && tx[1].GetComponent<SoftOutline>() == null,
                          $"장비 능력치 칸 = 11차 전 모습 (이름 {tx?[0].fontSize} · 값 {tx?[1].fontSize} 갈색 · 테두리 없음)");
                    Capture("v11_13_gear_stats");
                    Game.Lobby.SetTab(0); yield return Wait(0.3f);
                }
                bool off = StoryView.Off; StoryView.Off = false;
                rb.onClick.Invoke(); yield return Wait(0.4f);
                var v = StoryView.Cur; string first = v ? v.CurText : "";
                Check(v != null && first == Tables.StoryOf("prologue")[0].text.Replace("\\n", "\n"), "스테이지 1 다시 보기 = 처음 시작 스토리부터");
                yield return Wait(2.5f); Capture("v11_05_story_replay");
                var shownPro = new HashSet<string>();
                if (StoryView.Cur && !string.IsNullOrEmpty(StoryView.Cur.ShownCut)) shownPro.Add(StoryView.Cur.ShownCut);
                for (int i = 0; i < 80 && StoryView.Cur != null; i++)
                {
                    StoryView.Cur.Next(); yield return null;
                    var sc = StoryView.Cur ? StoryView.Cur.ShownCut : "";
                    if (!string.IsNullOrEmpty(sc) && shownPro.Add(sc) && (sc == "pro_07_dome_awaken" || sc == "pro_08_captain_ready")) { yield return Wait(1.2f); Capture("v11_05_" + sc.Substring(0, 6)); }
                }
                Check(shownPro.Count == 8, $"처음 시작 스토리 액자 컷 {shownPro.Count} / 8장 (새 pro_07 · pro_08 포함 {shownPro.Contains("pro_07_dome_awaken") && shownPro.Contains("pro_08_captain_ready")})");
                yield return Wait(0.3f);
                Check(StoryView.Cur == null && Game.Lobby != null && Battle.I == null, "다시 보기가 끝나면 로비 그대로 (전투 안 함)");
                {   // 12-03 엔딩 4컷 (epi_01 · epi_03 · epi_04 새로)
                    StoryView.Play("epilogue", 0, null); yield return Wait(0.3f);
                    var shownEpi = new HashSet<string>();
                    var c0 = StoryView.Cur ? StoryView.Cur.ShownCut : "";
                    if (!string.IsNullOrEmpty(c0) && shownEpi.Add(c0)) { yield return Wait(1.2f); Capture("v11_14_" + c0.Substring(0, 6)); }
                    for (int i = 0; i < 80 && StoryView.Cur != null; i++)
                    {
                        StoryView.Cur.Next(); yield return null;
                        var sc = StoryView.Cur ? StoryView.Cur.ShownCut : "";
                        if (!string.IsNullOrEmpty(sc) && shownEpi.Add(sc)) { yield return Wait(1.2f); Capture("v11_14_" + sc.Substring(0, 6)); }
                    }
                    yield return Wait(0.3f);
                    Check(shownEpi.Count == 4 && StoryView.Cur == null, $"엔딩 스토리 액자 컷 {shownEpi.Count} / 4장 ({string.Join(" ", shownEpi)})");
                }
                StoryView.Off = off;
                S.stage = 8; S.SetStars(8, 3); S.elite = true; Game.Lobby.Refresh(); yield return Wait(0.3f); Capture("v11_06_stage_elite");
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
