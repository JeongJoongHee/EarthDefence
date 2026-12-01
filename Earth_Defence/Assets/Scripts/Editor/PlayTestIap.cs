using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 12-01 인앱 상품 1단계 (인앱_상품_기획서.html) 시험: bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunIap --play
    /// 원화 15종 값 · 묶음 보상 · 1회/주 2회/월 1회 제한 · 30일 상품(매일 보상 딱 30번) · 방위 특권(순찰 · 스태미나) · 외형 가격 · 상점 화면 (Logs/PlayTest/iap_*.png)
    /// </summary>
    public partial class PlayTestRunner
    {
        IEnumerator IapSteps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            Lobby.NoIntro = true; Popup.CloseAll();
            yield return Wait(0.4f);
            ProductRow P(string pid) => Tables.Products.Find(p => p.productId == pid);
            int Buy(ProductRow p) { int got = -1; Iap.Buy(p, n => got = n); return got; }
            int Shards() { int n = 0; foreach (var v in S.shards) n += v; return n; }
            void NoToast() { foreach (var t in UnityEngine.Object.FindObjectsByType<Toast>(FindObjectsSortMode.None)) UnityEngine.Object.DestroyImmediate(t.gameObject); }
            void Days(double d) => SaveData.NowOffset += (long)(d * 86400);
            // 시험 시각 = 다음 달 중순 수요일 정오 (주 · 월 경계에 안 걸리게)
            {
                var now = DateTimeOffset.FromUnixTimeSeconds(SaveData.Now).ToLocalTime();
                var d = new DateTime(now.Year, now.Month, 10, 12, 0, 0).AddMonths(1); while (d.DayOfWeek != DayOfWeek.Wednesday) d = d.AddDays(1);
                SaveData.NowOffset = new DateTimeOffset(d).ToUnixTimeSeconds() - SaveData.Now;
                S.patrolFrom = SaveData.Clock; S.staminaAt = SaveData.Clock;
            }

            // ---------- 1) 표 ----------
            var want = new (string id, int krw, int dia, string lim)[]
            {
                ("earth_dia_80", 1500, 200, ""), ("earth_dia_420", 5900, 850, ""), ("earth_dia_900", 12000, 1800, ""), ("earth_dia_1900", 25000, 3900, ""), ("earth_dia_5000", 59000, 9500, ""), ("earth_dia_19000", 110000, 19000, ""),
                ("earth_pack_welcome", 1500, 300, "once1"), ("earth_pack_starter", 5900, 1000, "once1"), ("earth_noads", 7900, 500, ""), ("earth_pass_dia", 5900, 600, "days30"), ("earth_gold_boost", 9900, 0, "days30"),
                ("earth_week_shard", 5900, 800, "week2"), ("earth_week_box", 12000, 1500, "week2"), ("earth_week_parts", 5900, 900, "week2"), ("earth_dia_month", 25000, 6500, "month1"),
            };
            var bad = new List<string>(); var ids = new HashSet<string>();
            foreach (var (id, krw, dia, lim) in want)
            {
                var p = P(id);
                if (p == null || p.krw != krw || p.dia != dia || (string.IsNullOrEmpty(p.limit) ? "" : p.limit + p.limitN) != lim) bad.Add(id);
            }
            foreach (var p in Tables.Products) { if (!ids.Add(p.productId)) bad.Add("겹침 " + p.productId); if (Art.Icon(p.icon) == null) bad.Add("그림 " + p.icon); }
            Check(bad.Count == 0 && Tables.Products.Count == 15, $"원화 상품 {Tables.Products.Count}종: 가격 · 다이아 · 제한 = 기획서 {string.Join(", ", bad)}"); bad.Clear();
            Check(Tables.Products.FindAll(Iap.Permanent).Count == 1 && Iap.Permanent(P("earth_noads")), "영구 상품 = 광고 제거 하나 (나머지 소모)");
            int so = 0, fo = 0, co = 0, mo = 0;
            foreach (var k in Tables.Skins) if (Tables.TurretOpen(k.turret)) so += k.price;
            foreach (var f in Tables.OpenFrames) fo += f.price;
            foreach (var c in Tables.OpenLooks(false)) co += c.price;
            foreach (var m in Tables.OpenLooks(true)) mo += m.price;
            Check(so == 16200 && fo == 7500 && co == 14000 && mo == 20000 && Tables.Costume("rain").free == "attend" && Tables.Costume("rain").freeN == 7 && Tables.Mount("ladybug").free == "stage" && Tables.Mount("ladybug").freeN == 10, $"외형 가격(열린 것): 스킨 {so} · 돔 {fo} · 코스튬 {co} · 탈것 {mo} (합 57,700)");
            S.best = 20;

            // ---------- 2) 일반 다이아 ----------
            foreach (var p in Tables.Products)
            {
                if (p.kind != "dia") continue;
                double d0 = S.dia; int a = Buy(p), b = Buy(p);
                if (a != p.dia * 2 || b != p.dia || S.dia != d0 + a + b) bad.Add(p.id);
            }
            Check(bad.Count == 0, "일반 다이아 6종: 첫 구매 2배, 다음부터 그대로 " + string.Join(", ", bad)); bad.Clear();

            // ---------- 3) 1회 묶음 ----------
            {
                var w = P("earth_pack_welcome"); double d0 = S.dia; int g0 = S.gear.Count, s0 = Shards(), st0 = Meta.Stamina;
                int n = Buy(w); Popup.CloseAll();
                bool gun = S.gear.Count == g0 + 1 && S.gear[S.gear.Count - 1].part == "weapon" && S.gear[S.gear.Count - 1].grade == 4;
                Check(n == 300 && S.dia == d0 + 300 && gun && Shards() == s0 + 30 && Meta.Stamina == st0 + 60, $"웰컴 팩: 영웅 무기 {gun} · 다이아 +{S.dia - d0} · 조각 +{Shards() - s0} · 스태미나 +{Meta.Stamina - st0}");
                Check(Store.SoldOut(w) && Buy(w) == -1 && S.gear.Count == g0 + 1, "웰컴 팩: 두 번 못 삼");
                var t = P("earth_pack_starter"); d0 = S.dia; g0 = S.gear.Count; int c0 = S.chips.Count; double p0 = S.parts;
                // 실제 화면 흐름 = 상점 단추
                Game.ToLobby(); yield return Wait(0.2f); ShopTab.sub = 0; Game.Lobby.SetTab(5); yield return Wait(0.3f);
                GameObject.Find("P_p_starter/Buy").GetComponent<Button>().onClick.Invoke();
                int gotN = Store.LastGot.Count; yield return Wait(3.2f); Capture("iap_05_got_starter");
                Check(Popup.Open != null && Popup.Open.name.Contains(t.name), "단추로 산 뒤 받은 것 창 (제목 = 상품 이름)");
                Popup.CloseAll();
                Check(S.dia == d0 + 1000 && S.gear.Count == g0 + 11 && S.chips.Count == c0 + 5 && S.parts == p0 + 150 && gotN == 18, $"스타터: 장비 +{S.gear.Count - g0} · 회로 +{S.chips.Count - c0} · 부품 +{S.parts - p0} · 다이아 +{S.dia - d0} (칸 {gotN})");
                double d1 = S.dia; int again = Store.Grant(t);
                Check(again == 1000 && S.dia == d1 + 1000, "이미 낸 결제(다른 기기 등)는 횟수가 넘어도 줌");
            }

            // ---------- 4) 광고 제거 ----------
            {
                S.iapOnce.Remove("noads"); var na = P("earth_noads"); double d0 = S.dia;
                int n = Buy(na); Popup.CloseAll();
                Check(n == 1 && Store.NoAds && S.dia == d0 + 500 && Buy(na) == -1, $"광고 제거: 다이아 +{S.dia - d0} · 두 번 못 삼");
                S.iapOnce.Remove("noads"); d0 = S.dia;
                Check(Store.Grant(na, true) == 1 && Store.NoAds && S.dia == d0, "되살리기(다시 설치)는 광고 제거만, 다이아는 또 안 줌");
                S.iapOnce.Remove("noads");
            }

            // ---------- 5) 주간 · 월간 ----------
            {
                var w = P("earth_week_shard"); double d0 = S.dia, gold0 = S.gold; int s0 = Shards();
                Buy(w); Popup.CloseAll();
                Check(S.dia == d0 + 800 && Shards() == s0 + 80 && Math.Abs(S.gold - gold0 - Math.Floor(12 * S.PatrolGoldHour)) < 1, $"주간 조각 팩: 다이아 +{S.dia - d0} · 조각 +{Shards() - s0} · 골드 +{Num.F(S.gold - gold0)} (순찰 12시간)");
                int b2 = Buy(w); Popup.CloseAll(); int b3 = Buy(w);
                Check(b2 == 800 && b3 == -1 && Store.SoldOut(w) && Store.WeekCount(w) == 2, $"주 2회: 세 번째는 막힘 (이번 주 {Store.WeekCount(w)}/2)");
                Days(4); bool sun = Store.SoldOut(w);      // 수 + 4 = 일요일
                Days(1); bool mon = !Store.SoldOut(w);     // 월요일
                int b4 = Buy(w); Popup.CloseAll();
                Check(sun && mon && b4 == 800 && Store.WeekCount(w) == 1, $"일요일까지 막힘({sun}) · 월요일에 새로({mon})");
                Check(S.iapOnce.FindAll(k => k.StartsWith("week:" + w.id)).Count == 1, "지난 주 기록은 지워짐 (세이브가 안 쌓임)");
                // 해가 바뀌는 주: 2026-12-31(목) 과 2027-01-01(금) 은 같은 주
                long off = SaveData.NowOffset; var wb = P("earth_week_parts");
                SaveData.NowOffset = new DateTimeOffset(new DateTime(2026, 12, 31, 12, 0, 0)).ToUnixTimeSeconds() - SaveData.Now; Buy(wb); Popup.CloseAll();
                SaveData.NowOffset += 86400; int wc = Store.WeekCount(wb);
                SaveData.NowOffset += 3 * 86400; int wc2 = Store.WeekCount(wb);
                Check(wc == 1 && wc2 == 0, $"12-31 과 1-1 은 같은 주({wc}) · 1-4 월요일에 새로({wc2})");
                SaveData.NowOffset = off;
                var bx = P("earth_week_box"); int g0 = S.gear.Count, c0 = S.chips.Count; double p0 = S.parts; Buy(bx); Popup.CloseAll();
                Check(S.gear.Count == g0 + 11 && S.chips.Count == c0 + 5 && S.parts == p0 + 200, "주간 장비, 회로 팩: 장비 11 + 회로 5 + 부품 200");
                var m = P("earth_dia_month"); d0 = S.dia; g0 = S.gear.Count; c0 = S.chips.Count;
                int n = Buy(m); Popup.CloseAll();
                Check(n == 6500 && S.dia == d0 + 6500 && S.gear.Count == g0 + 11 && S.chips.Count == c0 + 11 && Buy(m) == -1, $"월간 폭탄: 다이아 +{S.dia - d0} · 장비 +{S.gear.Count - g0} · 회로 +{S.chips.Count - c0} · 같은 달 막힘");
                Days(35);
                Check(!Store.SoldOut(m), "다음 달에 다시");
            }

            // ---------- 6) 월간 다이아 패스: 600 + 120 x 30 = 4,200 ----------
            {
                var p = P("earth_pass_dia"); double d0 = S.dia;
                Check(!Store.PassOn(p) && Store.ClaimPasses() == null, "패스를 사기 전엔 매일 보상 없음");
                Buy(p); Popup.CloseAll();
                Check(S.dia == d0 + 720 && Store.PassDaysLeft(p) == 30, $"산 날: 600 + 120 (다이아 +{S.dia - d0}) · {Store.PassDaysLeft(p)}일 남음");
                Check(Store.ClaimPasses() == null, "같은 날 두 번 안 줌");
                SaveData.NowOffset -= 86400; string back = Store.ClaimPasses(); SaveData.NowOffset += 86400; string fwd = Store.ClaimPasses();
                Check(back == null && fwd == null, "기기 시계를 뒤로 돌렸다 와도 또 안 줌");
                int days = 1; for (int i = 0; i < 40; i++) { Days(1); if (Store.ClaimPasses() != null) days++; }
                Check(days == 30 && S.dia == d0 + 4200 && !Store.PassOn(p), $"매일 받기 {days}번, 합 다이아 {S.dia - d0} (기획서 4,200)");
                d0 = S.dia; Buy(p); Popup.CloseAll(); Buy(p); Popup.CloseAll();
                Check(Store.PassDaysLeft(p) == 60 && S.dia == d0 + 1320, $"이어 사기 = {Store.PassDaysLeft(p)}일 · 오늘 몫은 한 번만 (+{S.dia - d0})");
                days = 1; for (int i = 0; i < 70; i++) { Days(1); if (Store.ClaimPasses() != null) days++; }
                Check(days == 60 && S.dia == d0 + 1200 + 60 * 120, $"이어 산 뒤 매일 받기 {days}번");
            }

            // ---------- 7) 방위 특권 카드 ----------
            {
                var p = P("earth_gold_boost"); S.iapOnce.RemoveAll(k => k.StartsWith("goldboost:"));
                S.patrolFrom = SaveData.Clock; Days(2); double base12 = S.PatrolGold; int max0 = Meta.StaminaMax, h0 = S.PatrolMaxHours;
                S.patrolFrom = SaveData.Clock; double d0 = S.dia; int s0 = Shards();
                Buy(p); Popup.CloseAll();
                Check(S.dia == d0 + 80 && Shards() == s0 + 5 && Store.GoldBoostOn && Store.GoldBoostDaysLeft == 30, $"산 날: 다이아 +{S.dia - d0} · 조각 +{Shards() - s0} · {Store.GoldBoostDaysLeft}일");
                Days(2);
                Check(S.PatrolMaxHours == 24 && h0 == 12 && Math.Abs(S.PatrolGold - base12 * 4) < 2 && Math.Abs(S.PatrolSec - 24 * 3600) < 5, $"순찰: {h0}, {S.PatrolMaxHours}시간 · 골드 {Num.F(base12)}, {Num.F(S.PatrolGold)} (x2 · 2배 시간 = 4배)");
                Check(Meta.StaminaMax == max0 + 20, $"스태미나 최대 {max0}, {Meta.StaminaMax}");
                S.best = 99; Check(Meta.StaminaMax == 100, $"상한 80 위로도 +20 ({Meta.StaminaMax})"); S.best = 20;
                double hour = S.PatrolGoldHour; Check(Math.Abs(hour * 12 - base12) < 2, "골드 주머니 · 묶음 골드의 시간당 값은 두 배가 안 됨");
                double g0 = S.gold, claim = Math.Floor(S.PatrolGold); var (cg, _) = Meta.ClaimPatrol(1);
                Check(Math.Abs(cg - claim) < 3 && Math.Abs(S.gold - g0 - cg) < 1 && S.PatrolSec < 5, $"순찰 받기 = {Num.F(cg)}");
                // 끝나기 6시간 전부터 순찰, 끝난 뒤: 6시간은 2배 · 최대 12시간
                S.patrolFrom = Store.GoldBoostUntil - 6 * 3600; SaveData.NowOffset = Store.GoldBoostUntil + 2 * 86400 - SaveData.Now;
                Check(!Store.GoldBoostOn && Math.Abs(S.PatrolSec - 12 * 3600) < 5 && Math.Abs(S.PatrolGold - hour * 18) < 2 && Meta.StaminaMax == max0, $"끝난 뒤: 최대 12시간 · 끝나기 전 6시간만 2배 ({Num.F(S.PatrolGold)} = {Num.F(hour * 18)})");
                S.patrolFrom = Store.GoldBoostUntil - 20 * 3600;
                Check(Math.Abs(S.PatrolSec - 20 * 3600) < 5 && Math.Abs(S.PatrolGold - hour * 40) < 2, "카드가 켜져 있을 때 쌓인 20시간은 끝나도 그대로 (2배)");
                S.iapOnce.RemoveAll(k => k.StartsWith("goldboost:") || k.StartsWith("passday:")); d0 = S.dia; s0 = Shards();
                Buy(p); Popup.CloseAll(); int days = 1; for (int i = 0; i < 40; i++) { Days(1); if (Store.ClaimPasses() != null) days++; }
                Check(days == 30 && S.dia == d0 + 2400 && Shards() == s0 + 150, $"매일 {days}번, 다이아 {S.dia - d0} · 조각 {Shards() - s0} (기획서 2,400 + 150)");
            }

            // ---------- 8) 세이브 호환 ----------
            {
                var back = JsonUtility.FromJson<SaveData>(JsonUtility.ToJson(S));
                Check(back.iapOnce.Count == S.iapOnce.Count && back.iapOnce.Contains("once:p_welcome"), $"구매 기록은 기존 칸 iapOnce 에 ({S.iapOnce.Count}개) — 세이브 판 그대로");
                S.iapOnce.RemoveAll(k => k.StartsWith("goldboost:") || k.StartsWith("passday:")); S.iapOnce.Add("goldboost:" + (SaveData.Clock + 5 * 86400));
                double d0 = S.dia; string got = Store.ClaimPasses();
                Check(Store.GoldBoostOn && got != null && S.dia == d0 + 80, "옛 골드 부스터가 남은 세이브는 방위 특권으로 이어짐 (" + got + ")");
                S.iapOnce.RemoveAll(k => k.StartsWith("goldboost:") || k.StartsWith("passday:"));
            }

            // ---------- 9) 로비 자동 받기 (출석 + 패스 두 줄) ----------
            {
                Buy(P("earth_pass_dia")); Buy(P("earth_gold_boost")); Popup.CloseAll();
                Days(1); double d0 = S.dia; S.attendLast = -1;
                foreach (var t in Tables.Turrets) Meta.Seen("t:" + t.id);
                foreach (var k in new[] { "t_turret", "t_gear", "t_elite" }) if (!S.tut.Contains(k)) S.tut.Add(k);
                Lobby.lastTab = 0; Lobby.NoIntro = false; Game.ToLobby(); yield return Wait(0.6f);
                Text tx = null; foreach (var t in UnityEngine.Object.FindObjectsByType<Toast>(FindObjectsSortMode.None)) tx = t.GetComponentInChildren<Text>();
                Check(tx != null && tx.text.Contains("\n") && tx.text.Contains("다이아 +200, 조각 +5") && S.dia >= d0 + 200, $"로비에 오면 자동: {(tx ? tx.text.Replace("\n", " / ") : "토스트 없음")}");
                Capture("iap_06_lobby_toast");
                Lobby.NoIntro = true; Popup.CloseAll();
            }

            // ---------- 9b) 무료 외형 (12-01 의견): 노란 우비 = 출석 7번 · 무당벌레 = 스테이지 10 ----------
            {
                var rain = Tables.Costume("rain"); var bug = Tables.Mount("ladybug");
                S.costumes.Remove("rain"); S.mounts.Remove("ladybug"); S.costume = "basic"; S.mount = "none"; S.attendN = 3; S.best = 9; S.dia += 10000; double d0 = S.dia;
                Check(!Store.BuyLook(rain, false) && !Store.BuyLook(bug, true) && S.dia == d0 && Store.ClaimFreeLook(out _) == null, "무료 외형은 다이아로 못 삼 · 조건 전엔 안 줌");
                Popup.CloseAll(); Looks.sub = 2; Game.ToLobby(); Game.Lobby.SetTab(6); yield return Wait(0.4f); NoToast();
                var ft = GameObject.Find("C_rain/FreeText");
                Check(ft != null && ft.GetComponent<Text>().text.Contains("3/7") && GameObject.Find("C_rain/Buy") == null && GameObject.Find("C_duck/Buy") != null, "코스튬 목록: 노란 우비는 값 대신 조건 (" + (ft ? ft.GetComponent<Text>().text : "없음") + ")");
                Capture("iap_11_free_costume");
                S.attendN = 6; S.attendLast = -1; S.best = 10; foreach (var t in Tables.Turrets) Meta.Seen("t:" + t.id);
                Lobby.lastTab = 0; Lobby.NoIntro = false; Game.ToLobby(); yield return Wait(0.8f);      // 출석 7번째를 받으며 바로
                Check(S.attendN == 7 && S.HasCostume("rain") && S.costume == "basic" && GameObject.Find("FreeWear") != null, "출석 7번째: 노란 우비 창 (아직 안 입음)");
                Capture("iap_12_free_rain");
                GameObject.Find("FreeLater").GetComponent<Button>().onClick.Invoke(); yield return Wait(0.8f);
                Check(S.HasMount("ladybug") && S.costume == "basic" && GameObject.Find("FreeWear") != null, "닫으면 이어서 무당벌레 창 (스테이지 10)"); NoToast();
                Capture("iap_13_free_ladybug");
                GameObject.Find("FreeWear").GetComponent<Button>().onClick.Invoke(); yield return Wait(0.6f);
                Check(S.mount == "ladybug" && Store.ClaimFreeLook(out _) == null, "[착용] 누르면 바로 탐 · 두 번 안 줌");
                Lobby.NoIntro = true; Popup.CloseAll(); S.mount = "none"; S.best = 20;
            }

            // ---------- 10) 상점 화면 ----------
            {
                S.iapOnce.Clear(); Popup.CloseAll(); Game.ToLobby(); yield return Wait(0.2f);
                ShopTab.sub = 0; Game.Lobby.SetTab(5); yield return Wait(0.4f);
                foreach (var p in Tables.Products) if ((GameObject.Find("P_" + p.id + "/Buy") != null) != (p.group != "dia")) bad.Add(p.id);
                Check(bad.Count == 0, "상점 패키지 칸에 9종 " + string.Join(", ", bad)); bad.Clear();
                foreach (var p in Tables.Products) if (p.group != "dia" && p.HasRandom != (GameObject.Find("P_" + p.id + "/Rates") != null)) bad.Add(p.id);
                Check(bad.Count == 0, "무작위(상자 · 조각)가 든 상품마다 [확률] 단추 " + string.Join(", ", bad)); bad.Clear();
                var font = UnityEngine.Object.FindAnyObjectByType<Text>()?.font; var miss = new HashSet<char>();
                foreach (var p in Tables.Products)
                    if (p.group != "dia") foreach (var t in GameObject.Find("P_" + p.id).GetComponentsInChildren<Text>())
                    {
                        if (t.alignment == TextAnchor.MiddleLeft && t.text.Length > 3 && t.preferredWidth > t.rectTransform.rect.width + 1) bad.Add($"{p.id} [{t.text}] {t.preferredWidth:0}/{t.rectTransform.rect.width:0}");
                        foreach (char ch in t.text) if (ch > ' ' && font != null && !font.HasCharacter(ch)) miss.Add(ch);
                    }
                Check(bad.Count == 0 && miss.Count == 0, $"상품 글자: 칸 안 · 글꼴에 있음 {string.Join(" / ", bad)} {string.Join(" ", miss)}"); bad.Clear();
                var list = (RectTransform)GameObject.Find("P_p_welcome").transform.parent;
                NoToast(); Capture("iap_01_shop_top");
                list.anchoredPosition = new Vector2(0, 1100); yield return Wait(0.2f); Capture("iap_02_shop_mid");
                GameObject.Find("ShopSub3").GetComponent<Button>().onClick.Invoke(); yield return Wait(0.3f);
                foreach (var p in Tables.Products) if ((GameObject.Find("P_" + p.id + "/Buy") != null) != (p.group == "dia")) bad.Add(p.id);
                Check(bad.Count == 0 && GameObject.Find("ShopSub4") == null, "상점 다이아 칸에 일반 다이아 6종만 " + string.Join(", ", bad)); bad.Clear();
                Capture("iap_03_shop_dia");
                GameObject.Find("ShopSub2").GetComponent<Button>().onClick.Invoke(); yield return Wait(0.3f); Capture("iap_03b_shop_res");
                GameObject.Find("ShopSub0").GetComponent<Button>().onClick.Invoke(); yield return Wait(0.3f);
                foreach (var id in new[] { "earth_pack_welcome", "earth_noads", "earth_pass_dia", "earth_gold_boost", "earth_week_shard", "earth_week_box", "earth_week_box", "earth_dia_month" }) { Buy(P(id)); Popup.CloseAll(); }
                Game.Lobby.Refresh(); NoToast(); yield return Wait(0.3f);
                string L1(string id) => UIKit.LabelOf(GameObject.Find("P_" + id + "/Buy").GetComponent<Button>()).text;
                Check(L1("p_welcome") == "구매 완료" && L1("p_noads") == "구매 완료" && L1("p_week_box") == "이번 주 구매 완료" && L1("p_month") == "이번 달 구매 완료" && L1("p_pass_dia") == "5,900원", $"산 뒤 단추 글자: {L1("p_welcome")} · {L1("p_week_box")} · {L1("p_month")} · {L1("p_pass_dia")}");
                Capture("iap_04_shop_bought");
                list = (RectTransform)GameObject.Find("P_p_welcome").transform.parent;
                list.anchoredPosition = new Vector2(0, 1100); yield return Wait(0.2f); Capture("iap_04b_shop_bought_mid"); list.anchoredPosition = Vector2.zero;
                ShopTab.RateOpen(); yield return Wait(0.3f); Capture("iap_07_rates"); Popup.CloseAll();
                Iap.SimulateNoStore = true; Game.Lobby.Refresh(); double d0 = S.dia; yield return Wait(0.2f);
                foreach (var p in Tables.Products) Iap.Buy(p, n => { });
                Check(S.dia == d0, "결제 키 없는 폰: 15종 모두 지급 없음");
                Iap.SimulateNoStore = false;
                S.iapOnce.Clear(); Game.Lobby.Refresh(); NoToast(); yield return Wait(0.2f);
                GameObject.Find("P_p_pass_dia/Buy").GetComponent<Button>().onClick.Invoke(); yield return Wait(1.0f);
                Check(Popup.Open != null && Store.LastGot.Count == 2, "단추로 패스 사기: 받은 것 창 (바로 600 · 오늘 120)"); Capture("iap_08_got_pass");
                Popup.CloseAll();
            }
            Looks.sub = 2; Game.Lobby.SetTab(6); yield return Wait(0.4f); Capture("iap_09_costume");
            Looks.sub = 3; Game.Lobby.SetTab(6); yield return Wait(0.4f); Capture("iap_10_mount");
            running = false;
        }
    }
}
