using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 11-21 콘텐츠 확장 (제안서 그림 → 게임): bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunExpand --play
    /// 새 적 16 (그림 · 표 · 스테이지 배치 · 소환) · 챕터 하늘 · 하늘 행성 · 터렛 탭 "곧 열리는 터렛" — 화면 = Logs/PlayTest/ex_*.png
    /// </summary>
    public partial class PlayTestRunner
    {
        static readonly string[] ExNormal = { "shooter_ufo", "shield_bot", "heal_jelly", "frost_mite", "bomb_rock", "mirror_cube", "blink_bug", "lava_slime" };
        static readonly string[] ExElite = { "cryo_golem", "carrier_pod", "prism_core", "magma_titan" };
        static readonly string[] ExBoss = { "frost_emperor", "mecha_crab", "ring_wyrm", "jelly_king" };

        IEnumerator ExpandSteps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            var S = SaveData.Cur;
            var font = Object.FindAnyObjectByType<Text>()?.font;

            // ---------- 1) 표 · 그림 ----------
            var all = new List<string>(); all.AddRange(ExNormal); all.AddRange(ExElite); all.AddRange(ExBoss);
            {
                var miss = new List<string>(); var bad = new HashSet<char>();
                foreach (var id in all)
                {
                    if (!Tables.Enemies.TryGetValue(id, out var r)) { miss.Add(id + "(표)"); continue; }
                    if (!Art.Enemy(r) || !Art.Enemy(r, true)) miss.Add(id + "(그림)");
                    foreach (char ch in r.name) if (ch > ' ' && font != null && !font.HasCharacter(ch)) bad.Add(ch);
                }
                Check(miss.Count == 0, $"새 적 {all.Count}종 표 · 그림 · 맞을 때 흰 그림{(miss.Count > 0 ? " — 없음: " + string.Join(", ", miss) : "")}");
                Check(bad.Count == 0, $"새 적 이름이 글꼴(주아)에 있음{(bad.Count > 0 ? " — 없음: " + string.Join(" ", bad) : "")}");
                bool rank = true;
                foreach (var id in ExElite) if (!Tables.Enemies[id].IsElite) rank = false;
                foreach (var id in ExBoss) if (!Tables.Enemies[id].IsBoss) rank = false;
                Check(rank, "엘리트 4 · 보스 4 등급");
            }

            // ---------- 2) 스테이지 배치 ----------
            {
                string[] chBoss = { null, null, "frost_emperor", "mecha_crab", "ring_wyrm", "jelly_king" };
                bool bossOk = true; var seen = new HashSet<string>(); var seenEl = new HashSet<string>();
                for (int s = 1; s <= 100; s++)
                {
                    var st = Tables.Stage(s); int ch = World.ChapterOf(s);
                    if (s > 10 && ch == 1 && st.boss != "planet" && st.boss != "queen") bossOk = false;      // 11-30 명세 4.2: 1~10 은 새 보스 · 새 적도 나옴
                    if (ch >= 2 && st.boss != chBoss[ch]) bossOk = false;
                    foreach (var e in st.enemies) { seen.Add(e); if (!Tables.Enemies.ContainsKey(e)) bossOk = false; }
                    seenEl.Add(st.elite);
                }
                Check(bossOk, "스테이지 11~20 = 예전 보스 · 21~40 서리 수정왕 · 41~60 집게 요새 게 · 61~80 토성 고리룡 · 81~100 대왕 젤리 황제");
                bool allNormal = true; foreach (var id in ExNormal) if (!seen.Contains(id)) allNormal = false;
                bool allElite = true; foreach (var id in ExElite) if (!seenEl.Contains(id)) allElite = false;
                Check(allNormal && allElite, "새 일반 8종 · 엘리트 4종이 모두 어느 스테이지엔가 나옴");
            }

            // ---------- 3) 챕터 하늘 · 행성 + 전투에서 소환 ----------
            Lobby.NoIntro = true; Popup.CloseAll();
            S.best = Mathf.Max(S.best, 100); S.stamina = 999;
            int[] stages = { 5, 25, 45, 65, 85 };
            string[][] show = {
                new[] { "pebble", "fire" },
                new[] { "shooter_ufo", "shield_bot", "heal_jelly", "frost_mite", "frost_emperor" },
                new[] { "bomb_rock", "mirror_cube", "lava_slime", "carrier_pod", "mecha_crab" },
                new[] { "blink_bug", "cryo_golem", "magma_titan", "ring_wyrm" },
                new[] { "prism_core", "heal_jelly", "lava_slime", "jelly_king" },
            };
            for (int i = 0; i < stages.Length; i++)
            {
                int s = stages[i];
                Popup.CloseAll(); Game.StartStage(s, 7); yield return Wait(0.5f);
                var w = World.I;
                int ch = World.ChapterOf(s);
                var skyName = GameObject.Find("Sky")?.GetComponent<SpriteRenderer>()?.sprite?.name ?? "";
                var moonName = GameObject.Find("Moon")?.GetComponent<SpriteRenderer>()?.sprite?.name ?? "";
                bool rabbit = GameObject.Find("MoonRabbit")?.GetComponent<SpriteRenderer>()?.enabled ?? false;
                bool skyOk = ch == 1 ? skyName.EndsWith("Bg/sky") : skyName.EndsWith("sky_ch" + ch);
                bool moonOk = ch <= 2 ? moonName.EndsWith("Bg/moon") && rabbit : moonName.EndsWith("planet_ch" + ch) && !rabbit;
                Check(w.Chapter == ch && skyOk && moonOk, $"스테이지 {s} = 챕터 {ch}: 하늘 {skyName} · 하늘 그림 {moonName} · 달토끼 {(rabbit ? "있음" : "없음")}");
                var bt = Battle.I;
                int k = 0; bool spawned = true;
                foreach (var id in show[i])
                {
                    var r = Tables.Enemies[id];
                    var pos = new Vector2(-3.2f + (k % 4) * 2.2f, r.IsBoss ? 5.2f : r.IsElite ? 3.2f : 7.2f - (k / 4) * 1.6f);
                    var e = bt.Spawn(id, pos); k++;
                    if (e == null || e.dead) spawned = false;
                }
                yield return Wait(1.2f);
                Check(spawned, $"스테이지 {s}: {string.Join(" · ", show[i])} 전투에 나옴 (오류 없음)");
                Capture($"ex_{i + 1}_ch{ch}_stage{s}");
            }
            // 예전 하늘 스위치 (Chapter_Bg 0)
            Tables.SetC("Chapter_Bg", 0);
            Popup.CloseAll(); Game.StartStage(65, 7); yield return Wait(0.3f);
            Check(World.I.Chapter == 1 && (GameObject.Find("Sky")?.GetComponent<SpriteRenderer>()?.sprite?.name ?? "").EndsWith("Bg/sky"), "Config Chapter_Bg 0 = 예전 하늘 하나로 되돌림");
            Tables.SetC("Chapter_Bg", 1);
            // 로비로 가면 로비 하늘 (챕터와 무관)
            Popup.CloseAll(); Game.ToLobby(); yield return Wait(0.3f);
            Check((GameObject.Find("Sky")?.GetComponent<SpriteRenderer>()?.sprite?.name ?? "").EndsWith("sky_plain"), "로비 = 심플 하늘 그대로");

            // ---------- 4) 터렛 탭: 곧 열리는 터렛 ----------
            Popup.CloseAll(); Game.Lobby.SetTab(1); yield return Wait(0.4f);
            int soon = 0; bool pics = true;
            foreach (var t in Tables.TurretSoon) { var g = GameObject.Find("Soon_" + t.id); if (g) soon++; if (!Art.TurretUI(t.id)) pics = false; }
            Check(Tables.TurretSoon.Count == 0 && Tables.Turrets.Count == 18 && !GameObject.Find("SoonHead"), $"11-22: 곧 열리는 터렛 6종이 진짜 터렛이 됨 (전투 터렛 {Tables.Turrets.Count} · 곧 열리는 칸 {Tables.TurretSoon.Count})");
            var sr = Object.FindAnyObjectByType<ScrollRect>();
            if (sr) { Canvas.ForceUpdateCanvases(); sr.verticalNormalizedPosition = 0f; }
            yield return Wait(0.3f);
            Capture("ex_6_turret_soon");

            // ---------- 5) 11-21 스토리 개편안 (102편 · 새 보스 4종이 말함 · 엔딩) ----------
            {
                bool allStory = Tables.StoryOf("prologue") != null && Tables.StoryOf("epilogue") != null;
                for (int s = 1; s <= 100; s++) if (Tables.StoryOf("s" + s) == null) allStory = false;
                Check(allStory && Tables.LobbyTalk.Count >= 30, $"스토리: 처음 · 스테이지 1~100 · 엔딩 모두 있음 · 로비 말풍선 {Tables.LobbyTalk.Count}개");
                bool names = true; var bad = new HashSet<char>();
                foreach (var w in ExBoss) { var n = L.T("who_" + w); if (string.IsNullOrEmpty(n) || n == "who_" + w) names = false; }
                foreach (var k in new[] { "prologue", "epilogue", "s21", "s41", "s61", "s81", "s100" })
                    foreach (var r in Tables.StoryOf(k)) foreach (char ch in r.text) if (ch > ' ' && font != null && !font.HasCharacter(ch)) bad.Add(ch);
                Check(names && bad.Count == 0, $"새 보스 4종 이름표 · 대사 글자가 글꼴에 있음{(bad.Count > 0 ? " — 없음: " + string.Join(" ", bad) : "")}");
                // 새 보스가 말하는 장면 (챕터 첫 스테이지 중 보스 대사가 있는 편)
                string sid = null, bossWho = null;
                foreach (var k in new[] { "s21", "s30", "s40", "s41", "s60" })
                {
                    var l = Tables.StoryOf(k); if (l == null) continue;
                    var hit = l.Find(r => System.Array.IndexOf(ExBoss, r.who) >= 0);
                    if (hit != null) { sid = k; bossWho = hit.who; break; }
                }
                Popup.CloseAll(); Game.ToLobby(); yield return Wait(0.2f);
                bool spoke = false;
                if (sid != null)
                {
                    var v = StoryView.Play(sid, int.Parse(sid.Substring(1)), null); yield return Wait(0.2f);
                    for (int i = 0; i < 40 && v && v.CurWho != bossWho; i++) { v.Next(); if (v && v.Typing) v.Next(); yield return null; }
                    spoke = v && v.CurWho == bossWho;
                    yield return Wait(0.6f);
                    Capture("ex_7_story_boss");
                    if (StoryView.Cur) Object.Destroy(StoryView.Cur.gameObject);
                }
                Check(spoke, $"새 보스가 스토리에서 말함 ({sid} · {bossWho})");
                // 12-01 대사 개정 67편: 모든 대사가 대화창 안에 들어가는지 (글자 높이를 실제 칸에서 잼) · 바뀐 편 화면
                {
                    var v = StoryView.Play("s4", 4, null); yield return Wait(0.3f);
                    Text tx = null; foreach (var t in v.GetComponentsInChildren<Text>()) if (t.name == "Text") tx = t;
                    var over = new List<string>(); int lines = 0; float most = 0; string mostId = "";
                    foreach (var kv in Tables.Story) foreach (var r in kv.Value)
                    {
                        lines++; tx.text = r.text; float h = tx.preferredHeight / tx.rectTransform.rect.height;
                        if (h > most) { most = h; mostId = kv.Key; }
                        if (h > 1f) over.Add(kv.Key + ":" + r.text.Length);
                    }
                    Check(over.Count == 0 && tx.rectTransform.rect.height > 60, $"대사 {lines}줄 모두 대화창 안 (가장 큰 것 {mostId} {most * 100:0}%) {string.Join(" ", over)}");
                    if (StoryView.Cur) Object.Destroy(StoryView.Cur.gameObject); yield return Wait(0.1f);
                    bool bossOk = true;      // 스테이지 대사에서 말하는 보스 = 그 스테이지 보스 (여왕은 이야기 인물)
                    for (int s = 1; s <= 100; s++) foreach (var r in Tables.StoryOf("s" + s)) if (Tables.Enemies.TryGetValue(r.who, out var be) && r.who != "queen" && r.who != Tables.Stage(s).boss) { bossOk = false; Log("보스 다름 s" + s + " " + r.who); }
                    Check(bossOk, "말하는 보스 = 그 스테이지 보스 (젤리 여왕은 빼고)");
                    foreach (var id in new[] { "s4", "s5", "s6", "s10", "s11", "s84", "s99" })
                    {
                        var l = Tables.StoryOf(id); int at = 0; for (int i = 0; i < l.Count; i++) if (l[i].text.Length > l[at].text.Length) at = i;
                        if (id == "s10") at = l.FindIndex(r => r.who == "mecha_crab");
                        v = StoryView.Play(id, int.Parse(id.Substring(1)), null); yield return Wait(0.2f);
                        for (int i = 0; i < at; i++) { if (v.Typing) v.Next(); v.Next(); yield return null; }
                        if (v.Typing) v.Next(); yield return Wait(0.5f); Capture("ex_9_story_" + id);
                        if (StoryView.Cur) Object.Destroy(StoryView.Cur.gameObject); yield return Wait(0.1f);
                    }
                }
                // 엔딩: 마지막 스테이지를 깨고 로비로 오면 한 번
                StoryView.Off = false;      // 시험은 평소 스토리를 끔 (PlayTest.cs) — 엔딩 검사만 켬
                S.best = 100; S.storySkip = false; S.seen.Remove("story:epilogue");
                Popup.CloseAll(); Game.ToLobby(); yield return Wait(0.5f);
                bool ep = StoryView.Cur && StoryView.Cur.name == "Story_epilogue";
                Capture("ex_8_epilogue");
                if (StoryView.Cur) Object.Destroy(StoryView.Cur.gameObject);
                Popup.CloseAll(); Game.ToLobby(); yield return Wait(0.3f);
                Check(ep && !StoryView.Cur, "스테이지 100 을 깨고 로비 = 엔딩 대화 (다음엔 안 나옴)");
                if (StoryView.Cur) Object.Destroy(StoryView.Cur.gameObject);
                StoryView.Off = true;
            }
            running = false;
        }
    }
}
