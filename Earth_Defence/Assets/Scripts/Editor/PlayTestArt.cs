using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 11-30 아트 퀄업 v2 91장 전·뒤 촬영 · 시험: bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunArt --play
    /// 로비 · 탭 7 · 설정 · 타이틀 · 전투 하늘 5장(챕터 보스) · 여왕 · 돔 외형 7 · 공용 효과 · 카드 창 · 결과 창 · 스토리 — Logs/PlayTest/art_*.png
    /// 그림 교체 전에 같은 시험을 돌려 전 캡처를 따로 둠 (tools/report_art.py)
    /// </summary>
    public partial class PlayTestRunner
    {
        const string ArtIcons = "ad base bolt book brush calendar cards check chest coin crown diamond energy gear gem_off gem_on gem_red_off gem_red_on hand heart home info lock mission music parts patrol pause play plus retry shard shop skill_burn skill_frost skull sound star star_off star_on sword tab_turret trophy x";
        const string ArtFx = "burst:192x192 bolt:160x600 bolt2:160x600 hit:96x96 muzzle:96x96 puff:100x100 zone:160x160 field:120x80 ring:160x160 flame:64x96 pad:320x110 mine:128x128";
        const string ArtBoss = "planet:484 queen:242 frost_emperor:352 mecha_crab:352 ring_wyrm:352 jelly_king:352";
        const string ArtBg = "sky:1080x2400 sky_plain:1080x2400 sky_ch2:1080x2400 sky_ch3:1080x2400 sky_ch4:1080x2400 sky_ch5:1080x2400 earth_big:1080x760 ground_earth_v:1080x700 dome:1080x560";
        static readonly string[] ArtDomes = { "basic", "prism", "starsea", "frost", "thorn", "bloom", "gold" };

        static string SizeOf(Sprite s) => s ? $"{(int)s.rect.width}x{(int)s.rect.height}" : "없음";

        IEnumerator ArtSteps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            var S = SaveData.Cur;
            Lobby.NoIntro = true; yield return Wait(1.0f); Capture("art_10_title"); if (Title.I) Title.I.Enter(); yield return Wait(0.3f); Popup.CloseAll();
            S.best = 100; S.stamina = 60; S.gold = 2.4e6; S.dia = 12800; Battle.LastSpeed = 1f; S.nums = true;
            double expKeep = Tables.C("Exp_Base", 8); Tables.SetC("Exp_Base", 1e9);

            // ---------- ① 그림 91장 규격 ----------
            {
                var bad = new List<string>(); int n = 0;
                foreach (var id in ArtIcons.Split(' ')) { n++; if (SizeOf(Art.Icon(id)) != "224x224") bad.Add(id + " " + SizeOf(Art.Icon(id))); }
                Check(bad.Count == 0, $"아이콘 {n}장 224x224 {string.Join(", ", bad)}"); bad.Clear(); n = 0;
                foreach (var q in ArtFx.Split(' ')) { var p = q.Split(':'); n++; if (SizeOf(Art.Fx(p[0])) != p[1]) bad.Add(p[0]); }
                Check(bad.Count == 0, $"공용 효과 {n}장 크기 그대로 {string.Join(", ", bad)}"); bad.Clear(); n = 0;
                foreach (var q in ArtBoss.Split(' ')) { var p = q.Split(':'); var r = Tables.Enemies[p[0]]; n += 2; if (SizeOf(Art.Enemy(r)) != $"{p[1]}x{p[1]}" || SizeOf(Art.Enemy(r, true)) != $"{p[1]}x{p[1]}") bad.Add(p[0]); }
                Check(bad.Count == 0, $"보스 {n}장(흰 실루엣 포함) 크기 그대로 {string.Join(", ", bad)}"); bad.Clear(); n = 0;
                foreach (var q in ArtBg.Split(' ')) { var p = q.Split(':'); n++; if (SizeOf(Art.Get("Bg/" + p[0], 100f)) != p[1]) bad.Add(p[0]); }
                foreach (var d in ArtDomes) { n++; if (SizeOf(Art.Get("Bg/dome_" + d, 100f)) != "1080x560") bad.Add("dome_" + d); n++; if (SizeOf(Art.Icon("framed_" + d)) != "380x210") bad.Add("framed_" + d); }
                Check(bad.Count == 0, $"배경 · 돔 · 돔 썸네일 {n}장 크기 그대로 {string.Join(", ", bad)}");
            }

            // ---------- ② 로비 · 탭 ----------
            S.stage = 25; Lobby.enemiesOpen = true; Game.ToLobby(); yield return Wait(0.6f); Popup.CloseAll(); Game.Lobby.Refresh(); yield return Wait(0.3f); Capture("art_01_lobby");
            Lobby.enemiesOpen = false;
            string[] parts = { "weapon", "helmet", "suit", "shield", "core", "boots" };
            for (int i = 0; i < parts.Length; i++) { var g = Gear.NewGear(3 + i % 3, parts[i]); if (g != null) Gear.Equip(g); }
            string[] tn = { "", "turret", "gear", "mission", "challenge", "shop", "looks" };
            for (int t = 1; t <= 6; t++) { if (t == 6) Looks.sub = 1; Popup.CloseAll(); Game.Lobby.SetTab(t); yield return Wait(0.6f); Capture($"art_02_tab{t}_{tn[t]}"); }
            Popup.CloseAll(); Game.Lobby.SetTab(0); Settings.Open(); yield return Wait(0.5f); Capture("art_03_settings"); Popup.CloseAll();

            // ---------- ③ 하늘 5 · 챕터 보스 + 여왕 ----------
            var bosses = new (int st, string boss, string[] tur)[] { (5, "planet", new[] { "rail", "missile", "laser", "hive" }), (25, "frost_emperor", new[] { "missile", "bolt", "cannon", "wheel" }), (45, "mecha_crab", new[] { "bolt", "tesla", "focus", "rail" }),
                (65, "ring_wyrm", new[] { "cannon", "rail", "vortex", "drone" }), (85, "jelly_king", new[] { "laser", "bolt", "missile", "wheel" }), (2, "queen", new[] { "missile", "hive", "bolt", "drone" }) };
            for (int i = 0; i < bosses.Length; i++)
            {
                UnityEngine.Random.InitState(11 + i);
                yield return Fight(bosses[i].st, bosses[i].tur, new[] { "moth", "pebble", "spider", "jelly", "ufo" }, bosses[i].boss, 2.4f);
                B.baseHp = B.baseMax; Capture($"art_04_boss{i + 1}_{bosses[i].boss}");
            }

            // 보스만 또렷이 (터렛 없음 · 제자리)
            foreach (var bo in bosses)
            {
                Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
                Game.StartStage(bo.st, 7); yield return null; Tutorial.CloseCur(); B.Guardian.enabled = true;
                B.units.Clear(); var e = B.Spawn(bo.boss, new Vector2(0, 2.6f)); e.hold = true; yield return Wait(0.8f);
                Capture("art_11_only_" + bo.boss);
            }

            // ---------- ④ 돔 외형 7 ----------
            string f0 = S.frame;
            foreach (var d in ArtDomes)
            {
                if (S.FrameStar(d) <= 0) S.SetFrameStar(d, 1);
                Store.EquipFrame(d);
                Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
                Game.StartStage(1, 7); yield return null; Tutorial.CloseCur();
                for (int i = 0; i < 4; i++) B.LabPlace(i + 1, new[] { "rail", "laser", "missile", "bolt" }[i], "base");
                yield return Wait(0.7f); Capture("art_05_dome_" + d);
            }
            Store.EquipFrame(f0); S.frame = f0;

            // ---------- ⑤ 공용 효과 (낙뢰 · 폭발 · 장판 · 기뢰 · 연기) ----------
            Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
            Game.StartStage(12, 5); yield return null; Tutorial.CloseCur();
            B.LabPlace(1, "bolt", "A"); B.LabPlace(2, "missile", "A"); B.LabPlace(3, "cannon", "A"); B.LabPlace(4, "wheel", "A");
            for (int i = 0; i < 10; i++) { var e = B.Spawn(i % 2 == 0 ? "beetle" : "jelly", new Vector2(-4f + (i % 5) * 2f, 0.6f + (i / 5) * 2f)); e.hp = e.maxHp *= 1000; e.hold = true; }
            B.Tick(Battle.StepSec);
            for (int k = 0; k < 3; k++)
            {
                var t = B.run.Get("missile");
                B.Add(new Strike(B.run.Get("bolt"), -3f + k * 3f, 0.9f, 0.5f, 1f, 10) { single = true });
                B.Add(new Mine(t, new Vector2(-2f + k * 2f, 4.6f), Vector2.zero, 10, false));
                B.Add(new Zone(t, new Vector2(-3f + k * 3f, 6.6f), 1f, 4f, 0.5f, 1, Art.Hex(k == 0 ? "#ff9440" : k == 1 ? "#ffe27a" : "#9fe8ff")));
                Fx.Burst(new Vector2(-3f + k * 3f, 2.6f), 1.2f); Fx.Ring(new Vector2(-3f + k * 3f, 4.6f), 1f, Art.Sky); Fx.Puff(new Vector2(-1.5f + k * 1.5f, -1f), 0.9f); Fx.Hit(new Vector2(-2f + k * 2f, 3.4f), 1.2f);
                yield return Wait(0.09f); Capture($"art_06_fx{k + 1}");
                B.baseHp = B.baseMax; yield return Wait(0.8f);
            }

            // ---------- ⑥ 카드 창 · 결과 창 · 스토리 · 타이틀 ----------
            Tables.SetC("Exp_Base", expKeep);
            for (int i = 0; i < 60 && B.st != Battle.St.Pick; i++) { B.GainExp(1e12); B.Tick(Battle.StepSec); yield return null; }
            yield return Wait(0.5f); Tutorial.CloseCur(); yield return Wait(0.2f); Capture("art_07_cards");
            B.pendingLevel = B.pendingBoss = 0; B.st = Battle.St.Play; Popup.CloseAll(); B.time = 200; B.End(true); yield return Wait(0.9f); Capture("art_08_result");
            Popup.CloseAll(); Game.ToLobby(); yield return Wait(0.3f); Popup.CloseAll();
            var v = StoryView.Play("s40", 40, null); yield return Wait(0.2f);
            for (int i = 0; i < 40 && v && v.CurWho != "frost_emperor"; i++) { v.Next(); if (v && v.Typing) v.Next(); yield return null; }
            yield return Wait(1.2f); Capture("art_09_story");
            if (StoryView.Cur) Object.Destroy(StoryView.Cur.gameObject);
            running = false;
        }
    }
}
