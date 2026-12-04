using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef
{
    /// <summary>
    /// 로비 도전 탭 (3차): 무한 모드 · 엘리트 군단 — 하루 입장 횟수 · 최고 기록 · 스태미나를 쓰지 않음 · 난이도 = 깬 최고 스테이지.
    /// </summary>
    public class ChallengeTab : MonoBehaviour
    {
        static SaveData S => SaveData.Cur;
        Lobby lobby;
        readonly List<(string mode, Text tickets, Text best, Button go)> cards = new();

        public void Build(Lobby l)
        {
            lobby = l;
            var root = (RectTransform)transform;
            Card(root, "endless", 14, "Bg/sky");
            Card(root, "survival", 470, null);
        }

        void Card(RectTransform root, string mode, float y, string _)
        {
            var c = UIKit.Panel(root, "card", "Mode_" + mode); c.rectTransform.TL(30, y, 1020, 440);
            var ic = UIKit.Tile(c.transform, mode == "endless" ? "btn_sky" : "btn_purple", Color.white, Art.Icon(mode == "endless" ? "trophy" : "crown"), 0.62f, "Icon");
            ic.rectTransform.TL(30, 30, 170, 170);
            UIKit.Label(c.transform, L.T("ch_" + mode), 52, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(230, 30, 760, 70);
            var d = UIKit.LabelS(c.transform, L.T("ch_" + mode + "_desc"), 32, Art.Soft, TextAnchor.UpperLeft, false);
            d.horizontalOverflow = HorizontalWrapMode.Wrap; d.rectTransform.TL(230, 106, 760, 96);
            var best = UIKit.LabelS(c.transform, "", 34, Art.Brown, TextAnchor.MiddleLeft, false); best.rectTransform.TL(40, 226, 600, 50);
            var tk = UIKit.LabelS(c.transform, "", 34, Art.Ink, TextAnchor.MiddleLeft, false); tk.rectTransform.TL(40, 286, 600, 50);
            var go = UIKit.Btn(c.transform, "btn_green", L.T("ch_start"), 50, () => Game.StartMode(mode), "Go"); ((RectTransform)go.transform).TL(620, 250, 360, 150);
            cards.Add((mode, tk, best, go));
            Refresh();
        }

        public void Refresh()
        {
            foreach (var (mode, tk, best, go) in cards)
            {
                int left = Store.Tickets(mode);
                tk.text = L.F("ch_tickets", left, Store.TicketMax(mode)) + "   " + L.F("stage_n", Mathf.Max(1, S.best));
                best.text = mode == "endless" ? L.F("ch_best", Num.Clock(S.endlessBest)) : L.F("ch_best", S.survWins + "번 막아냄");
                UIKit.SetKind(go, left > 0 ? "btn_green" : "btn_gray");
            }
        }
    }

    /// <summary>
    /// 로비 상점 탭 (3차): 다이아 [결제 초안] · 상자(확률 보기) · 무료 · 광고 상자 [초안] · 스태미나 · 골드 · 터렛 스킨 · 기지 외형.
    /// </summary>
    public class ShopTab : MonoBehaviour
    {
        static SaveData S => SaveData.Cur;
        Lobby lobby;
        RectTransform list;
        public static float scrollY;

        public void Build(Lobby l)
        {
            lobby = l;
            var root = (RectTransform)transform;
            var panel = UIKit.Panel(root, "card_white", "Shop"); panel.rectTransform.Fill(20, 6, 20, 6);
            // 6차 수정안 "패널 추가 — 다이아 · 장비 · 재화 3분류": 위에 패널 단추 3개 (외형 탭과 같은 모양)
            subBtns.Clear();
            for (int i = 0; i < SubKeys.Length; i++)
            {
                int k = i;
                var b = UIKit.Btn(panel.transform, i == sub ? "btn_orange" : "btn_cream", L.T(SubKeys[i]), 34, () => { if (sub == k) return; sub = k; scrollY = 0; SetSub(); }, "ShopSub" + i);
                ((RectTransform)b.transform).TL(20 + i * 248, 20, 236, 96);
                subBtns.Add(b);
            }
            var area = UIKit.Rect(panel.transform, "Area"); area.Fill(8, 12, 8, 128);
            list = UIKit.Scroll(area, "Scroll"); list.parent.GetComponent<RectTransform>().Fill();
            Refresh();
        }

        /// <summary>12-01 의견 "패키지, 장비, 재화, 다이아 4개로": 0 = 패키지(추천 · 패스 · 주간 · 월간) · 1 = 장비(상자) · 2 = 재화(스태미나 · 골드 · 강화 재료 · 터렛 조각) · 3 = 일반 다이아</summary>
        public static int sub;
        public static readonly string[] SubKeys = { "shop_tab_pack", "shop_tab_gear", "shop_tab_res", "shop_tab_dia" };
        readonly List<Button> subBtns = new();
        public static int SubOf(ShopItemRow it) => it.kind is "free_box" or "ad_box" or "gear_box" or "chip_box" ? 1 : 2;
        void SetSub()
        {
            for (int i = 0; i < subBtns.Count; i++) UIKit.SetKind(subBtns[i], i == sub ? "btn_orange" : "btn_cream");
            list.anchoredPosition = Vector2.zero;
            Refresh();
        }

        Text Head(ref float y, string s)
        {
            var t = UIKit.LabelS(list, s, 44, Art.Ink, TextAnchor.MiddleLeft, false); t.rectTransform.TL(24, y, 900, 60);
            var ln = UIKit.Plain(list, new Color(0.23f, 0.16f, 0.11f, 0.2f), "Line"); ln.rectTransform.TL(20, y + 64, 980, 3);
            y += 80; return t;
        }

        public void Refresh()
        {
            if (list == null) return;
            float keep = list.anchoredPosition.y;
            for (int c = list.childCount - 1; c >= 0; c--) Destroy(list.GetChild(c).gameObject);
            float y = 14;
            if (sub == 0) y = PackPanel(y);
            else if (sub == 3) y = DiaPanel(y);
            else if (sub == 1)
            {   // ---- 상자 (장비 · 회로)
                Head(ref y, L.T("shop_box"));
                var rb = UIKit.Btn(list, "btn_orange", L.T("rates"), 28, RatePopup, "Rates"); ((RectTransform)rb.transform).TL(840, y - 78, 160, 64);
                var bn = UIKit.LabelS(list, BoxMaxNote, 28, Art.Purple, TextAnchor.MiddleLeft, false); bn.rectTransform.TL(28, y - 6, 960, 40);
                y += 40;
                foreach (var it in Tables.ShopItems) if (SubOf(it) == 1) y = ItemRow(it, y);
            }
            else
            {   // ---- 재화
                Head(ref y, L.T("shop_tab_res"));
                foreach (var it in Tables.ShopItems) if (SubOf(it) == 2) y = ItemRow(it, y);
            }
            UIKit.SetScrollH(list, y + 20);
            list.anchoredPosition = new Vector2(0, keep);
        }

        void IapNote(float y) => UIKit.LabelS(list, Iap.Note, 26, Art.Soft, TextAnchor.MiddleRight, false).rectTransform.TL(380, y - 72, 620, 40);
        /// <summary>12-01 패키지 칸: 추천 · 패스 → 주간 · 월간 패키지</summary>
        float PackPanel(float y)
        {
            Head(ref y, L.T("shop_pick")); IapNote(y);
            foreach (var p in Tables.Products) if (p.group == "pick") y = ProductCard(p, y);
            y += 16; Head(ref y, L.T("shop_pack"));
            foreach (var p in Tables.Products) if (p.group == "pack") y = ProductCard(p, y);
            return y;
        }
        /// <summary>일반 다이아 (3칸씩)</summary>
        float DiaPanel(float y)
        {
            Head(ref y, L.T("shop_dia")); IapNote(y);
            int idx = 0;
            foreach (var p in Tables.Products)
            {
                if (p.group != "dia") continue;
                int slot = idx++;
                float x = 20 + slot % 3 * 330, yy = y + slot / 3 * 300;
                var card = UIKit.Panel(list, "card", "P_" + p.id); card.rectTransform.TL(x, yy, 316, 286);
                var ic = UIKit.Img(card.transform, Art.Icon("diamond"), "Icon"); ic.raycastTarget = false; ic.rectTransform.TL(108, 18, 100, 100);
                UIKit.Label(card.transform, Num.Comma(p.dia), 44, Art.Sky).rectTransform.TL(0, 116, 316, 56);
                UIKit.LabelS(card.transform, p.name, 28, Art.Soft, TextAnchor.MiddleCenter, false).rectTransform.TL(0, 166, 316, 32);
                BuyBtn(card.transform, p, 28, 200, 260, 74, 32);
                if (Store.FirstDouble(p))
                {
                    var tag = UIKit.Panel(card.transform, "pill", "First"); tag.color = Art.Red; tag.rectTransform.TL(-8, -10, 170, 52);
                    UIKit.LabelS(tag.transform, L.T("first_double"), 28).rectTransform.Fill(0, 4, 0, 0);
                }
            }
            return y + Mathf.CeilToInt(idx / 3f) * 300 + 10;
        }

        /// <summary>원화 [구매] 단추 (이미 샀거나 제한까지 샀으면 회색 글자)</summary>
        void BuyBtn(Transform card, ProductRow p, float x, float y, float w, float h, int size)
        {
            bool own = Iap.Owned(p), sold = Store.SoldOut(p);
            string txt = own ? L.T("noads_done") : sold ? Store.SoldOutText(p) : Iap.PriceText(p);
            var b = UIKit.Btn(card, !own && !sold && Iap.CanSell(p) ? "btn_green" : "btn_gray", null, size, () =>
            {
                if (Iap.Owned(p) || Store.SoldOut(p)) return;
                Iap.Buy(p, n => { if (n > 0) Bought(p, n); Game.Lobby?.Refresh(); });
            }, "Buy");
            ((RectTransform)b.transform).TL(x, y, w, h);
            var t = UIKit.Label(b.transform, "", size); t.name = "Label"; t.rectTransform.Fill(12, 14, 12, 4);
            UIKit.Fit(t, txt, size);
        }

        /// <summary>산 뒤: 다이아만이면 토스트, 묶음 · 기간 상품은 받은 것을 아이콘 창으로</summary>
        static void Bought(ProductRow p, int n)
        {
            if (p.kind == "dia") Toast.Show($"{L.T("dia")} +{Num.Comma(n)}");
            else if (Store.LastGot.Count > 0) GotPopup(new List<GotItem>(Store.LastGot), p.name);
            else Toast.Show(L.F("iap_done", p.name));
        }

        /// <summary>넓은 상품 카드: 그림 · 이름 · 설명 · 받는 것 칸 · 제한/남은 날 딱지 · 원화 단추 · [확률]</summary>
        float ProductCard(ProductRow p, float y)
        {
            const float H = 240;
            var card = UIKit.Panel(list, "card", "P_" + p.id); card.rectTransform.TL(20, y, 980, H);
            card.color = Art.Hex("#fff0c4");
            var tile = UIKit.Tile(card.transform, "slot", Color.white, Art.Icon(string.IsNullOrEmpty(p.icon) ? "chest" : p.icon), 0.74f, "Tile"); tile.rectTransform.TL(26, 40, 160, 160);
            if (p.kind == "noads")
            {   // 요청 사항_05: 광고 그림 위에 빨간 금지 표시
                var no = UIKit.Img(tile.transform, Art.Fx("ring"), "No"); no.color = Art.Red; no.raycastTarget = false; no.rectTransform.Place(0.5f, 0.5f, new Vector2(0, 6), new Vector2(140, 140), new Vector2(0.5f, 0.5f));
                var sl = UIKit.Plain(tile.transform, Art.Red, "Slash"); sl.rectTransform.Place(0.5f, 0.5f, new Vector2(0, 6), new Vector2(116, 11), new Vector2(0.5f, 0.5f)); sl.rectTransform.localEulerAngles = new Vector3(0, 0, -45);
            }
            if (p.kind == "boost")
            {
                var x2 = UIKit.Panel(tile.transform, "pill", "X2"); x2.color = Art.Red; x2.rectTransform.TL(78, 112, 92, 48);
                UIKit.Label(x2.transform, "x" + Tables.C("Gold_Boost_Mul", 2).ToString("0.#"), 28).rectTransform.Fill(0, 4, 0, 0);
            }
            UIKit.LabelS(card.transform, p.name, 40, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(206, 12, 480, 54);
            float ry;
            if (p.kind == "boost")
            {
                Line(L.F("boost_desc", Tables.Ci("Gold_Boost_Days", 30), Tables.C("Gold_Boost_Mul", 2).ToString("0.#")), 62);
                Line(L.F("boost_desc2", Tables.Ci("Boost_Patrol_Hours", 24), Tables.Ci("Boost_Stamina", 20)), 94);
                ry = 132;
            }
            else { Line(p.desc, 64); ry = 112; }
            void Line(string s, float ly)
            {
                var t = UIKit.LabelS(card.transform, "", 28, Art.Soft, TextAnchor.MiddleLeft, false); t.rectTransform.TL(206, ly, 480, 34);
                UIKit.Fit(t, s, 28);
            }
            // 받는 것: [바로] … [매일] …
            float x = 206, cell = p.kind == "boost" ? 84 : 96;
            bool both = p.rewards.Count > 0 && p.daily.Count > 0;
            if (both) Tag(L.T("pass_now"));
            foreach (var r in p.rewards) Cell(r);
            if (p.daily.Count > 0) { if (both) x += 10; Tag(L.T("pass_daily")); foreach (var r in p.daily) Cell(r); }
            void Tag(string s)
            {
                UIKit.LabelS(card.transform, s, 28, Art.Brown, TextAnchor.MiddleLeft, false).rectTransform.TL(x, ry, 60, cell); x += 60;
            }
            void Cell(RewardPart r)
            {
                string icon = r.kind switch { "dia" => "diamond", "gear_box" => "g_suit_4", "chip_box" => "chip_4", "gear_grade" => "g_" + (r.arg ?? "weapon") + "_" + (int)r.v, "shards" => "shard", "parts" => "parts", "stamina" => "energy", "gold_h" => "coin", _ => "chest" };
                string amt = r.kind switch { "gear_grade" => Tables.Grade((int)r.v).name, "gear_box" or "chip_box" => "x" + (int)r.v, "gold_h" => L.F("rw_hours", (int)r.v), _ => Num.Comma(r.v) };
                var t = UIKit.Tile(card.transform, "slot", r.kind == "gear_grade" ? Color.Lerp(Color.white, Tables.Grade((int)r.v).color, 0.8f) : Color.white, Art.Icon(icon), 0.66f, "Rw_" + r.kind); t.rectTransform.TL(x, ry, cell, cell);
                t.raycastTarget = false;
                UIKit.LabelS(t.transform, amt, 28, Color.white, TextAnchor.LowerCenter).rectTransform.Fill(-10, 2, -10, 0);
                x += cell + 8;
            }
            // 제한 · 남은 날
            string lim = null; bool on = false;
            switch (p.limit)
            {
                case "once": lim = L.T("limit_once"); break;
                case "week": lim = L.F("limit_week", Store.WeekCount(p), p.limitN); break;
                case "month": lim = L.T("month_limit"); break;
                case "days": on = Store.PassOn(p); lim = on ? L.F("boost_left", Store.PassDaysLeft(p)) : L.F("pass_days", p.kind == "boost" ? Tables.Ci("Gold_Boost_Days", 30) : p.limitN); break;
            }
            if (lim != null)
            {
                var tag = UIKit.Panel(card.transform, "pill", "Limit"); tag.color = on ? Art.Hex("#a9d68c") : Art.Hex("#f0d9b0"); tag.rectTransform.TL(706, 16, 248, 46);
                UIKit.LabelS(tag.transform, lim, 28, Art.Ink, TextAnchor.MiddleCenter, false).rectTransform.Fill(0, 4, 0, 0);
            }
            BuyBtn(card.transform, p, 700, p.HasRandom ? 68 : 84, 260, 94, 36);
            if (p.HasRandom)
            {
                var rb = UIKit.Btn(card.transform, "btn_cream", L.T("rates"), 24, RatePopup, "Rates"); ((RectTransform)rb.transform).TL(770, 168, 120, 58);
            }
            return y + H + 14;
        }

        float ItemRow(ShopItemRow it, float y)
        {
            var r = UIKit.Panel(list, "card", "I_" + it.id); r.rectTransform.TL(20, y, 980, 140);
            string icon = it.kind switch { "stamina" => "energy", "gold" => "coin", "ad_box" => "ad", "chip_box" => "chip_4", "gear_box" => "g_suit_4", "parts_box" => "parts", "shard_box" => "shard", _ => "chest" };
            var ic = UIKit.Img(r.transform, Art.Icon(icon), "Icon"); ic.raycastTarget = false; ic.rectTransform.TL(24, 20, 100, 100);
            UIKit.LabelS(r.transform, it.name, 38, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(144, 14, 500, 56);
            string desc = it.desc + (it.perDay > 0 ? "   " + L.F("per_day", it.perDay - Store.Left(it), it.perDay) : "");
            UIKit.LabelS(r.transform, desc, 28, Art.Soft, TextAnchor.MiddleLeft, false).rectTransform.TL(144, 72, 560, 48);
            if (Store.PityN > 0 && it.kind is "gear_box" or "chip_box")
            {   // 6차: 천장 — 확정까지 남은 횟수 (장비 · 회로 상자 따로 셈, 10+1 은 같은 셈 · 11-22: 장비 전설 · 회로 영웅)
                var pt = UIKit.LabelS(r.transform, Store.PityText(it.kind), 26, Art.Purple, TextAnchor.MiddleLeft, false);
                pt.rectTransform.TL(390, 16, 320, 50); pt.name = "Pity";
            }
            bool can = Store.Left(it) > 0 && S.dia >= it.costDia;
            var b = UIKit.Btn(r.transform, can ? (it.kind == "ad_box" ? "btn_purple" : "btn_green") : "btn_gray", null, 30, () =>
            {
                if (Store.Left(it) <= 0) return;
                if (S.dia < it.costDia) { Toast.Show(L.T("no_dia")); return; }
                void Give() { var got = Store.Buy(it); if (got != null) GotPopup(got); lobby.Refresh(); }
                if (it.kind == "ad_box") Ads.Show(ok => { if (ok) Give(); }); else Give();
            }, "Buy");
            ((RectTransform)b.transform).TL(720, 24, 240, 92);
            if (it.costDia > 0)
            {
                var di = UIKit.Img(b.transform, Art.Icon("diamond"), "Dia"); di.raycastTarget = false; di.rectTransform.Place(0, 0.5f, new Vector2(18, 6), new Vector2(52, 52), new Vector2(0, 0.5f));
                UIKit.Label(b.transform, Num.Comma(it.costDia), 32).rectTransform.Fill(70, 14, 8, 4);
            }
            else UIKit.Label(b.transform, it.kind == "ad_box" ? (Ads.DraftNote || Store.NoAds ? L.T("refresh_draft").Replace("[초안] ", "") : L.T("ad_box_btn")) : L.T("claim"), it.kind == "ad_box" ? 22 : 32).rectTransform.Fill(8, 14, 8, 4);
            return y + 152;
        }

        /// <summary>받은 것을 아이콘으로 하나씩 (2차 수정안 "아이템 구매 시 아이콘 형태로 하나하나") — 상자 · 일괄 합성 같이 씀</summary>
        public static void GotPopup(List<GotItem> got, string title = null)
        {
            int cols = got.Count <= 3 ? got.Count : 4, rows = Mathf.CeilToInt(got.Count / (float)cols);
            float cell = 210, h = Mathf.Min(1700, 360 + rows * (cell + 46));
            var p = Popup.Make(title ?? L.T("reward_get"), Mathf.Max(640, cols * cell + 80), h);
            var area = UIKit.Rect(p.win, "Area"); area.Fill(20, 160, 20, 116);
            var c = UIKit.Scroll(area, "Scroll"); c.parent.GetComponent<RectTransform>().Fill();
            float x0 = (p.win.sizeDelta.x - 40 - cols * cell) / 2;
            for (int i = 0; i < got.Count; i++)
            {
                var g = got[i];
                float x = x0 + i % cols * cell, y = 30 + i / cols * (cell + 46);
                var t = UIKit.Tile(c, "slot", Color.Lerp(Color.white, g.bg, 0.8f), g.turret != null ? Art.TurretIcon(Tables.TurretById[g.turret]) : Art.Icon(g.icon), g.turret != null ? 0.8f : 0.6f, "Got" + i); t.rectTransform.TL(x + 10, y, cell - 20, cell - 20);
                if (g.turret != null) { var sd = UIKit.Img(t.transform, Art.Icon("shard"), "Shard"); sd.raycastTarget = false; sd.rectTransform.Place(1, 0, new Vector2(6, -6), new Vector2(70, 70), new Vector2(1, 0)); }
                var pi = t.gameObject.AddComponent<PopIn>(); pi.delay = 0.12f * i; pi.sound = true;
                if (g.grade >= 4)
                {   // 3차 수정안 "영웅 등급 이상은 획득창 테두리에 이펙트": 등급 색 빛 테두리가 숨쉬듯 · 전설 이상은 반짝이가 테두리를 돎
                    var gl = UIKit.Img(c, Art.UI("glow_frame"), "Glow"); gl.raycastTarget = false; gl.color = Tables.Grade(g.grade).color;
                    gl.rectTransform.TL(x + 10 - 26, y - 26, cell - 20 + 52, cell - 20 + 52);   // 빛 선이 칸 테두리에 겹치게 (칸 위에 그림)
                    var gp = gl.gameObject.AddComponent<GlowPulse>(); gp.delay = 0.12f * i; gp.sparkle = g.grade >= 5;
                }
                string gname = g.grade > 0 ? $"\n<color=#{ColorUtility.ToHtmlStringRGB(Color.Lerp(Tables.Grade(g.grade).color, Art.Ink, 0.35f))}>{Tables.Grade(g.grade).name}</color>" : "";
                var nm = UIKit.LabelS(c, g.name + gname, 26, Art.Ink, TextAnchor.UpperCenter, false); nm.rectTransform.TL(x, y + cell - 16, cell, 50);
                nm.horizontalOverflow = HorizontalWrapMode.Wrap;
                nm.gameObject.AddComponent<PopIn>().delay = 0.12f * i;
            }
            UIKit.SetScrollH(c, rows * (cell + 46) + 50);
            p.Btn("btn_green", L.T("ok"), 0, 30, 320, p.Close, 96);
        }

        /// <summary>상자 등급 확률 (확률형 아이템 표시 — Shop.xlsx Box_Rate 그대로)</summary>
        /// <summary>시험용</summary>
        public static void RateOpen() => RatePopup();
        /// <summary>"장비 상자는 전설까지, 회로 상자는 영웅까지 나와요 (그 위는 합성으로만)"</summary>
        public static string BoxMaxNote => L.F("box_max_note", Tables.Grade(Store.BoxMaxFor(true)).name, Tables.Grade(Store.BoxMaxFor(false)).name);
        /// <summary>상자 한 종류에서 그 등급이 나올 확률 % (상자 최대 위 등급은 빼고 나머지로 나눔 = Store.BoxGrade 와 같은 식)</summary>
        public static double BoxRate(int grade, bool gear)
        {
            int max = Store.BoxMaxFor(gear); if (grade > max) return 0;
            double sum = 0, mine = 0; foreach (var (g, r) in Tables.BoxRates) { if (g > max) continue; sum += r; if (g == grade) mine += r; }
            return sum > 0 ? mine / sum * 100 : 0;
        }
        static void RatePopup()
        {   // 11-22 오픈 스펙: 장비 상자(전설까지) · 회로 상자(영웅까지)의 최대 등급이 달라 확률도 상자마다 따로 보임
            int top = Mathf.Max(Store.BoxMaxFor(true), Store.BoxMaxFor(false));
            int shown = 0; foreach (var (g, r) in Tables.BoxRates) if (g <= top && r > 0) shown++;
            // 12-04 사용자 "상자 등급 확률을 표 형태로": 머리 줄(등급 · 장비 상자 · 회로 상자) + 칸 선 + 줄마다 바탕색 번갈아
            const float TX = 40, TW = 680, HH = 60, RH = 64, LW = 3;
            float[] colW = { 220, 230, 230 };
            var p = Popup.Make(L.T("rate_title"), 760, 120 + HH + shown * RH + 340);
            float y = 120, tableH = HH + shown * RH;
            var box = UIKit.Plain(p.win, Art.Cream, "RateTable"); box.rectTransform.TL(TX, y, TW, tableH);
            UIKit.Plain(box.transform, Art.Cream2, "Head").rectTransform.TL(0, 0, TW, HH);
            string[] heads = { L.T("rate_grade"), L.T("rate_gear"), L.T("rate_chip") };
            for (int k = 0, cx = 0; k < 3; cx += (int)colW[k], k++)
                UIKit.Label(box.transform, heads[k], 30, Art.Brown, TextAnchor.MiddleCenter, false).rectTransform.TL(cx, 0, colW[k], HH);
            int row = 0;
            foreach (var (g, r) in Tables.BoxRates)
            {
                if (g > top || r <= 0) continue;     // 6차: 상자 최대 위 등급은 상자에서 안 나옴 (합성으로만)
                float ry = HH + row * RH;
                if (row % 2 == 1) UIKit.Plain(box.transform, new Color(1f, 1f, 1f, 0.55f), "Stripe").rectTransform.TL(0, ry, TW, RH);
                var gr = Tables.Grade(g);
                var tag = UIKit.Panel(box.transform, "pill", "G"); tag.color = gr.color; tag.rectTransform.TL((colW[0] - 170) / 2, ry + 9, 170, RH - 18);
                UIKit.Label(tag.transform, gr.name, 28, Art.Ink, TextAnchor.MiddleCenter, false).rectTransform.Fill(0, 3, 0, 0);
                for (int k = 0; k < 2; k++)
                {
                    double v = BoxRate(g, k == 0);
                    var t = UIKit.Label(box.transform, v > 0 ? v.ToString("0.##") + "%" : "-", 32, v > 0 ? Art.Ink : Art.Soft, TextAnchor.MiddleCenter, false);
                    t.rectTransform.TL(colW[0] + k * colW[1], ry, colW[1 + k], RH); t.name = (k == 0 ? "RG" : "RC") + g;
                }
                row++;
            }
            // 칸 선: 바깥 테두리 · 머리 줄 아래 · 줄 사이(옅게) · 세로 2줄
            var ln = Art.Brown; ln.a = 0.85f;
            var thin = ln; thin.a = 0.35f;
            for (int i = 1; i < row; i++) UIKit.Plain(box.transform, thin, "LineRow").rectTransform.TL(0, HH + i * RH - 1, TW, 2);
            UIKit.Plain(box.transform, ln, "LineHead").rectTransform.TL(0, HH - 1, TW, LW);
            UIKit.Plain(box.transform, ln, "LineCol").rectTransform.TL(colW[0] - 1, 0, LW, tableH);
            UIKit.Plain(box.transform, ln, "LineCol").rectTransform.TL(colW[0] + colW[1] - 1, 0, LW, tableH);
            UIKit.Plain(box.transform, ln, "LineT").rectTransform.TL(0, 0, TW, LW);
            UIKit.Plain(box.transform, ln, "LineB").rectTransform.TL(0, tableH - LW, TW, LW);
            UIKit.Plain(box.transform, ln, "LineL").rectTransform.TL(0, 0, LW, tableH);
            UIKit.Plain(box.transform, ln, "LineR").rectTransform.TL(TW - LW, 0, LW, tableH);
            y += tableH + 14;
            p.Text(BoxMaxNote, y + 6, 28, Art.Purple, 40);
            if (Store.PityN > 0) p.Text(L.F("pity_note", Store.PityN, Tables.Grade(Store.PityTargetFor(true)).name, Tables.Grade(Store.PityTargetFor(false)).name), y + 50, 28, Art.Purple, 40);
            p.Text(L.T("shard_rate_note"), y + 94, 28, Art.Purple, 40);   // 12-01: 묶음 상품에 터렛 조각(무작위)이 들어감
            p.Btn("btn_green", L.T("ok"), 0, 40, 300, p.Close, 100);
        }

        // ---------- 외형 (3차 수정안: 상점 · 터렛 탭에서 빼고 따로 "외형" 메뉴 — 터렛 외형 · 기지 외형) ----------
        public static float SkinRow(Transform list, SkinRow k, float y, System.Action changed)
        {
            var t = Tables.TurretById[k.turret];
            var r = UIKit.Panel(list, "card", "S_" + k.id); r.rectTransform.TL(20, y, 960, 190);
            // 6차 수정안 "터렛 외형은 변경되는 이미지만 사용": 바뀐 그림 한 장만 (예전 = 원래 그림 + 바뀐 그림)
            var b2 = UIKit.Tile(r.transform, "slot", Color.white, Art.TurretSkinUI(t.art), 0.86f, "After"); b2.rectTransform.TL(20, 15, 160, 160);
            // 8차 수정안 "외형에서 추가 설명을 간소화 (짧고 간결하게)": 이름 · 필살기 이름 · 보유 효과 세 줄 (필살기 긴 설명은 뺌)
            UIKit.LabelS(r.transform, $"{k.name}  ({t.name})", 38, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(200, 20, 520, 50);
            UIKit.LabelS(r.transform, L.F("skin_ult", k.ultName), 30, Art.Purple, TextAnchor.MiddleLeft, false).rectTransform.TL(200, 76, 520, 44);
            UIKit.LabelS(r.transform, L.F("skin_bonus", t.name, k.dmg), 28, Art.Soft, TextAnchor.MiddleLeft, false).rectTransform.TL(200, 124, 520, 44);
            foreach (var x in r.GetComponentsInChildren<Text>()) x.horizontalOverflow = HorizontalWrapMode.Wrap;
            bool has = S.HasSkin(k.turret), on = S.SkinOn(k.turret);
            Button btn;
            if (!has)
            {
                btn = UIKit.Btn(r.transform, S.dia >= k.price ? "btn_green" : "btn_gray", null, 30, () =>
                {
                    if (!Store.BuySkin(k)) { Toast.Show(L.T("no_dia")); return; }
                    changed?.Invoke();
                }, "Buy");
                var di = UIKit.Img(btn.transform, Art.Icon("diamond"), "Dia"); di.raycastTarget = false; di.rectTransform.Place(0, 0.5f, new Vector2(18, 6), new Vector2(52, 52), new Vector2(0, 0.5f));
                UIKit.Label(btn.transform, Num.Comma(k.price), 32).rectTransform.Fill(70, 14, 8, 4);
            }
            else btn = UIKit.Btn(r.transform, on ? "btn_purple" : "btn_cream", on ? L.T("equipped") : L.T("equip"), 32, () => { Store.ToggleSkin(k.turret); changed?.Invoke(); }, "Toggle");
            ((RectTransform)btn.transform).TL(740, 50, 200, 92);
            return y + 202;
        }

        public static float FrameRow(Transform list, FrameRow f, float y, System.Action changed)
        {
            int star = S.FrameStar(f.id); bool on = S.frame == f.id;
            var r = UIKit.Panel(list, "card", "F_" + f.id); r.rectTransform.TL(20, y, 960, 170);
            // 6차 수정안 "기지 외형 이미지 수정": 색만 입힌 같은 집 아이콘 → 외형마다 다른 돔 그림 (tools/earth_export.py frames)
            var ic = UIKit.Tile(r.transform, "slot", Color.white, Art.FrameIcon(f), 0.9f, "Icon"); ic.rectTransform.TL(16, 16, 236, 138);   // 돔 그림은 가로로 길어서 칸도 가로로
            ic.transform.Find("Icon").GetComponent<Image>().preserveAspect = true;
            UIKit.LabelS(r.transform, f.name + (star > 0 && f.id != "basic" ? "  " + L.F("frame_star", star) : ""), 38, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(270, 14, 440, 50);
            // 8차: 설명은 짧게 한 줄 (Frame.xlsx Desc 를 줄임 — tools/fix8_tables.py)
            // 12-04 요청 사항_14 "액티브 효과를 조금 더 보기 좋게": 액티브 돔은 [액티브 2회] 딱지 + 이름 + 효과 (설명 앞 "액티브(2회):" 는 딱지로)
            string fd = f.Desc(Mathf.Max(1, star));
            if (f.effect != "none" && f.uses > 0) Looks.ActiveBlock(r.transform, 270, 66, 440, 98, L.F("frame_active_tag", f.uses), f.skillName, Looks.StripActive(fd), 28);
            else
            {
                var d = UIKit.LabelS(r.transform, fd, 30, Art.Soft, TextAnchor.UpperLeft, false);
                d.horizontalOverflow = HorizontalWrapMode.Wrap; d.rectTransform.TL(270, 76, 440, 80);
            }
            if (star <= 0)
            {
                var b = UIKit.Btn(r.transform, S.dia >= f.price ? "btn_green" : "btn_gray", null, 30, () => { if (!Store.BuyFrame(f)) { Toast.Show(L.T("no_dia")); return; } changed?.Invoke(); }, "Buy");
                ((RectTransform)b.transform).TL(720, 40, 220, 92);
                var di = UIKit.Img(b.transform, Art.Icon("diamond"), "Dia"); di.raycastTarget = false; di.rectTransform.Place(0, 0.5f, new Vector2(18, 6), new Vector2(52, 52), new Vector2(0, 0.5f));
                UIKit.Label(b.transform, Num.Comma(f.price), 32).rectTransform.Fill(70, 14, 8, 4);
            }
            else
            {
                var eb = UIKit.Btn(r.transform, on ? "btn_purple" : "btn_cream", on ? L.T("frame_using") : L.T("frame_change"), 30, () => { Store.EquipFrame(f.id); changed?.Invoke(); }, "Equip");
                ((RectTransform)eb.transform).TL(720, 14, 220, 72);
                if (f.id != "basic" && star < 5)
                {
                    var ub = UIKit.Btn(r.transform, Store.CanUpFrame(f.id) ? "btn_green" : "btn_gray", null, 24, () => { if (Store.UpFrame(f.id)) changed?.Invoke(); }, "Up");
                    ((RectTransform)ub.transform).TL(720, 90, 220, 66);
                    var co = UIKit.Img(ub.transform, Art.Icon("coin"), "Coin"); co.raycastTarget = false; co.rectTransform.Place(0, 0.5f, new Vector2(14, 5), new Vector2(42, 42), new Vector2(0, 0.5f));
                    UIKit.LabelS(ub.transform, Num.F(Store.FrameUpGold(f.id)), 28).rectTransform.Fill(58, 12, 6, 2);
                }
            }
            return y + 182;
        }
    }

    /// <summary>획득 테두리 빛: 나타난 뒤 숨쉬듯 밝아졌다 어두워지고 살짝 커졌다 작아짐 · sparkle = 반짝이 2개가 테두리를 돎</summary>
    public class GlowPulse : MonoBehaviour
    {
        public float delay; public bool sparkle;
        float t; Image im; RectTransform[] sp;
        void Start()
        {
            im = GetComponent<Image>();
            if (sparkle)
            {
                sp = new RectTransform[2];
                for (int i = 0; i < 2; i++) { var s = UIKit.Img(transform, Art.Icon("star"), "Sparkle"); s.raycastTarget = false; sp[i] = s.rectTransform; sp[i].sizeDelta = new Vector2(40, 40); sp[i].anchorMin = sp[i].anchorMax = new Vector2(0.5f, 0.5f); }
            }
            Update();
        }
        void Update()
        {
            t += Time.unscaledDeltaTime;
            float a = t < delay ? 0 : Mathf.Clamp01((t - delay) / 0.3f) * (0.8f + 0.2f * Mathf.Sin((t - delay) * 4f));
            var c = im.color; c.a = a; im.color = c;
            transform.localScale = Vector3.one * (1f + 0.03f * Mathf.Sin(t * 4f));
            if (sp == null) return;
            var r = ((RectTransform)transform).rect;
            for (int i = 0; i < sp.Length; i++)
            {
                float k = Mathf.Repeat(t * 0.35f + i * 0.5f, 1f) * 4f;   // 네모 둘레를 따라 돎
                float hx = r.width * 0.4f, hy = r.height * 0.4f;
                Vector2 pos = k < 1 ? new Vector2(Mathf.Lerp(-hx, hx, k), hy) : k < 2 ? new Vector2(hx, Mathf.Lerp(hy, -hy, k - 1)) : k < 3 ? new Vector2(Mathf.Lerp(hx, -hx, k - 2), -hy) : new Vector2(-hx, Mathf.Lerp(-hy, hy, k - 3));
                sp[i].anchoredPosition = pos; sp[i].localScale = Vector3.one * (0.6f + 0.4f * Mathf.Abs(Mathf.Sin(t * 6f + i))) * (t < delay ? 0 : 1);
                sp[i].localEulerAngles = new Vector3(0, 0, t * 90f);
            }
        }
    }

    /// <summary>외형 (3차 수정안 "스킨 창은 따로 — 기지와 터렛 묶음 · 외형") → 4차 수정안 "외형은 아래 탭(전투 · 터렛 · 장비 …)으로": 탭 화면
    /// 11-20: 코스튬 · 탈것 칸 추가 — 위에 "코스튬 x 탈것" 미리 보기 (목록 줄을 누르면 그 모습으로 미리 보기 · 착용은 단추)</summary>
    public static class Looks
    {
        public static int sub;    // 0 = 터렛 외형 · 1 = 기지 외형 · 2 = 코스튬 · 3 = 탈것
        static float scroll = 1f;
        public static string previewCostume, previewMount;    // 미리 보기 (null = 착용 중인 것)
        static SaveData S => SaveData.Cur;
        static readonly string[] SubKeys = { "looks_turret", "looks_base", "looks_costume", "looks_mount" };
        /// <summary>외형 탭 열기 (tab: 0 터렛 · 1 기지 · 2 코스튬 · 3 탈것 · -1 그대로)</summary>
        public static void Open(int tab = -1)
        {
            if (tab >= 0) { sub = tab; scroll = 1f; previewCostume = previewMount = null; }
            Popup.CloseAll();
            Game.Lobby?.SetTab(6);
        }
        public static void Build(RectTransform page)
        {
            var bg = UIKit.Panel(page, "card_white", "Looks"); bg.rectTransform.Fill(20, 6, 20, 6);
            ScrollRect sr = null;
            void Re() { scroll = sr ? sr.verticalNormalizedPosition : 1f; Game.Lobby?.Refresh(); Game.Lobby?.SetTab(6); }
            for (int i = 0; i < SubKeys.Length; i++)
            {
                int k = i;
                var b = UIKit.Btn(bg.transform, i == sub ? "btn_orange" : "btn_cream", L.T(SubKeys[i]), 30, () => { if (sub != k) { sub = k; scroll = 1f; previewCostume = previewMount = null; Game.Lobby?.SetTab(6); } }, "Sub" + i);
                ((RectTransform)b.transform).TL(20 + i * 248, 20, 236, 96);
            }
            float top = 130;
            if (sub >= 2) top = Preview(bg.transform, top);
            var area = UIKit.Rect(bg.transform, "Area"); area.Fill(10, 14, 10, top);
            var c = UIKit.Scroll(area, "Scroll"); c.parent.GetComponent<RectTransform>().Fill();
            float y = 6;
            if (sub == 0) foreach (var k in Tables.Skins) { if (Tables.TurretOpen(k.turret)) y = ShopTab.SkinRow(c, k, y, Re); }   // 11-23: 숨긴 터렛의 외형은 뺌
            // 11-22 오픈 스펙: 숨긴 것(Enabled 0)은 목록에서 뺌 — 이미 가진 것은 보임
            else if (sub == 1) foreach (var f in Tables.Frames) { if (Store.ShowFrame(f)) y = ShopTab.FrameRow(c, f, y, Re); }
            else
            {   // 12-02 11차 #8: 등급 순 (0 기본 > 1 일반 > ... > 5 전설, 같은 등급은 표 순서)
                var list = new System.Collections.Generic.List<LookRow>(sub == 3 ? Tables.Mounts : Tables.Costumes);
                var order = new System.Collections.Generic.Dictionary<LookRow, int>(); for (int i = 0; i < list.Count; i++) order[list[i]] = i;
                list.Sort((a, b) => a.grade != b.grade ? a.grade.CompareTo(b.grade) : order[a].CompareTo(order[b]));
                foreach (var r in list) if (Store.ShowLook(r, sub == 3)) y = LookRow(c, r, sub == 3, y, Re);
            }
            UIKit.SetScrollH(c, y + 10);
            sr = c.parent.GetComponent<ScrollRect>(); Canvas.ForceUpdateCanvases(); sr.verticalNormalizedPosition = scroll;
        }

        /// <summary>능력치 한 줄 ("공격력 +5  체력 +3" · 표가 비어 있으면 "능력치 없음")</summary>
        public static string StatLine(LookRow r)
        {
            if (r == null || !r.HasStat) return L.T("look_stat_none");
            var parts = new System.Collections.Generic.List<string>();
            if (!string.IsNullOrEmpty(r.stat1) && r.val1 != 0) parts.Add(Stat(r.stat1, r.val1));
            if (!string.IsNullOrEmpty(r.stat2) && r.val2 != 0) parts.Add(Stat(r.stat2, r.val2));
            return string.Join("   ", parts);
        }
        /// <summary>12-02 11차 #13 코스튬 액티브 한 줄: "액티브: 이름 (설명)"</summary>
        public static string ActiveLine(LookRow r) => r != null && r.HasSkill ? L.F("look_active_fmt", r.skillName, r.skillDesc) : "";
        /// <summary>12-04 요청 사항_14 액티브 표시 (외형 미리 보기 · 코스튬 줄 · 돔 줄 공용): 위 줄 = 주황 네모 딱지 + 이름 (주황) / 아래 = 효과 (줄바꿈 · 칸에 맞게 줄임).
        /// 이름이 비면 딱지 옆에 효과를 바로 씀. 칸 이름 = name (코스튬 줄은 "Active")</summary>
        public static RectTransform ActiveBlock(Transform p, float x, float y, float w, float h, string tag, string skill, string desc, int size = 28, string name = "Active")
        {
            var root = UIKit.Rect(p, name); root.TL(x, y, w, h);
            float rowH = size + 12;
            var tg = UIKit.Panel(root, "badge", "Tag"); tg.color = Art.Hex("#f0a24e"); tg.raycastTarget = false;
            var tt = UIKit.Label(tg.transform, tag, size - 4, Color.white, TextAnchor.MiddleCenter, false); tt.rectTransform.Fill(0, 2, 0, 0);
            float tw = Mathf.Max(100, tt.preferredWidth + 26); tg.rectTransform.TL(0, 0, tw, rowH);
            bool hasName = !string.IsNullOrEmpty(skill);
            var nm = UIKit.Label(root, "", size, Art.Hex("#c0612b"), TextAnchor.MiddleLeft, false); nm.name = "Name";
            nm.rectTransform.TL(tw + 12, 0, w - tw - 12, rowH); UIKit.Fit(nm, hasName ? skill : desc, size);
            if (!hasName) return root;
            var d = UIKit.Label(root, desc, size - 2, Art.Ink, TextAnchor.UpperLeft, false); d.name = "Desc";
            d.horizontalOverflow = HorizontalWrapMode.Wrap; d.verticalOverflow = VerticalWrapMode.Truncate; d.lineSpacing = 0.95f;
            d.resizeTextForBestFit = true; d.resizeTextMaxSize = Art.FontSize(size - 2); d.resizeTextMinSize = Mathf.RoundToInt(Art.FontSize(size - 2) * UIKit.MinFit);
            d.rectTransform.TL(4, rowH + 6, w - 4, h - rowH - 6);
            return root;
        }
        /// <summary>돔 설명 "액티브(2회): 5초간 …" 에서 앞의 "액티브(N회):" 를 뗌</summary>
        public static string StripActive(string s)
        {
            if (string.IsNullOrEmpty(s) || !s.StartsWith("액티브")) return s;
            int i = s.IndexOf(':'); return i >= 0 ? s.Substring(i + 1).Trim() : s;
        }

        /// <summary>등급 이름 (0 = 기본)</summary>
        public static string GradeName(int g) => g > 0 ? Tables.Grade(g).name : L.T("look_grade_0");

        /// <summary>% 로 더하는 키(공격력 % · 기지 공격력 % · 기지 체력 % · 보호막 %)는 장비 이름표에 없어서 따로</summary>
        static string Stat(string k, double v) => k is "atk_pct" or "base_atk" or "base_hp" or "shield_pct"
            ? L.T("st_" + k) + " +" + v.ToString("0.#") + "%" : Gear.StatName(k) + " " + Gear.StatVal(k, v);

        /// <summary>위 미리 보기: 코스튬 x 탈것 (둥실) + 이름 · 능력치</summary>
        static float Preview(Transform bg, float top)
        {
            string pc = previewCostume ?? S.costume, pm = previewMount ?? S.mount;
            bool trying = (previewCostume != null && previewCostume != S.costume) || (previewMount != null && previewMount != S.mount);
            var box = UIKit.Panel(bg, "card", "Preview"); box.rectTransform.TL(20, top, 980, 384);   // 12-04 요청 사항_14 "액티브 글씨 잘림": 액티브를 두 줄 칸으로 (330 > 384)
            var sky = UIKit.Img(box.transform, Art.UI("white"), "Sky"); sky.type = Image.Type.Sliced; sky.color = Art.Hex("#e4efff"); sky.raycastTarget = false; sky.rectTransform.TL(14, 14, 470, 350);
            var lv = LookView.Build(sky.transform, pc, pm, new Vector2(430, 300), 0.9f, "Look", true);
            lv.anchorMin = lv.anchorMax = new Vector2(0.5f, 0.5f); lv.anchoredPosition = Vector2.zero;
            lv.gameObject.AddComponent<Float2D>();
            var cr = Tables.Costume(pc); var mr = Tables.Mount(pm);
            // 12-02 11차 #4 #9 #13: 글자 크게 (24 > 28 · 22 > 28) + 코스튬 액티브 줄
            UIKit.Label(box.transform, L.T(trying ? "look_preview" : "look_now"), 32, trying ? Art.Purple : Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(504, 14, 460, 46);
            void Line(string s, int size, Color col, float y, float x = 504, string name = null)
            {
                var t = UIKit.Label(box.transform, "", size, col, TextAnchor.MiddleLeft, false); t.rectTransform.TL(x, y, 964 - x, size + 12);
                if (name != null) t.name = name;
                UIKit.Fit(t, s, size);
            }
            Line(L.T("looks_costume") + " : " + (cr?.name ?? "-") + (cr != null ? "  [" + GradeName(cr.grade) + "]" : ""), 30, Art.Ink, 60);
            Line(StatLine(cr), 28, Art.Soft, 100, 520);
            if (cr != null && cr.HasSkill) ActiveBlock(box.transform, 520, 140, 444, 92, L.T("look_active_tag"), cr.skillName, cr.skillDesc, 26);
            Line(L.T("looks_mount") + " : " + (mr?.name ?? "-") + (mr != null && mr.id != "none" ? "  [" + GradeName(mr.grade) + "]" : ""), 30, Art.Ink, 240);
            Line(mr != null && mr.id != "none" ? StatLine(mr) : "", 28, Art.Soft, 280, 520);
            if (trying)
            {
                var back = UIKit.Btn(box.transform, "btn_cream", L.T("look_back_now"), 28, () => { previewCostume = previewMount = null; Game.Lobby?.SetTab(6); }, "BackNow");
                ((RectTransform)back.transform).TL(504, 318, 280, 56);
            }
            else Line(L.T("look_tap_tip"), 28, Art.Soft, 328);
            return top + 398;
        }

        /// <summary>코스튬 · 탈것 한 줄: 그림 (탈것은 지금 코스튬을 태운 모습) · 이름 · 능력치 · 사기/착용 — 줄을 누르면 미리 보기</summary>
        static float LookRow(Transform list, LookRow r, bool mount, float y, System.Action changed)
        {
            bool has = Store.Owns(r, mount), on = Store.Wearing(r, mount);
            bool pv = mount ? (previewMount ?? S.mount) == r.id : (previewCostume ?? S.costume) == r.id;
            float rowH = mount ? 170 : 224;      // 12-02 11차 #8: 코스튬은 액티브 줄이 하나 더 (170 > 204) · 12-04 요청 사항_14 액티브 딱지 + 두 줄 (204 > 224)
            var gr = r.grade > 0 ? Tables.Grade(r.grade) : null;
            var card = UIKit.Panel(list, pv ? "card_white" : "card", (mount ? "M_" : "C_") + r.id); card.rectTransform.TL(20, y + 8, 960, rowH);
            if (gr != null)
            {   // 장비 등급 색과 같은 테두리 · 영웅 이상은 숨쉬는 빛 (전설은 반짝이)
                var bdr = UIKit.Img(card.transform, Art.UI("glow_frame"), "GradeBorder"); bdr.color = gr.color; bdr.raycastTarget = false; bdr.rectTransform.Fill(-16, -16, -16, -16);
                if (r.grade >= 4) { var gp = bdr.gameObject.AddComponent<GlowPulse>(); gp.sparkle = r.grade >= 5; }
            }
            var hit = card.gameObject.AddComponent<Button>(); hit.transition = Selectable.Transition.None;
            hit.onClick.AddListener(() => { if (mount) previewMount = r.id; else previewCostume = r.id; Game.Lobby?.SetTab(6); });
            var tile = UIKit.Tile(card.transform, "slot", gr != null ? Color.Lerp(Color.white, gr.color, 0.75f) : Color.white, null, 0.9f, "Icon"); tile.rectTransform.TL(16, 16, 236, rowH - 32);
            var icon = tile.transform.Find("Icon"); if (icon) icon.gameObject.SetActive(false);
            var lv = LookView.Build(tile.transform, mount ? S.costume : r.id, mount ? r.id : "none", new Vector2(216, 122), 0.6f, "Look");
            lv.anchorMin = lv.anchorMax = new Vector2(0.5f, 0.5f); lv.anchoredPosition = Vector2.zero;
            var nmT = UIKit.Label(card.transform, "", 38, Art.Ink, TextAnchor.MiddleLeft, false); nmT.rectTransform.TL(270, 12, 300, 54); UIKit.Fit(nmT, r.name, 38);
            // 이름 옆 등급 배지 (장비 등급 색)
            var gb = UIKit.Panel(card.transform, "pill", "Grade"); gb.color = gr != null ? gr.color : Art.Cream2; gb.raycastTarget = false;
            gb.rectTransform.TL(276 + Mathf.Min(300, nmT.preferredWidth), 18, 104, 44);
            UIKit.Label(gb.transform, GradeName(r.grade), 26, Art.Ink, TextAnchor.MiddleCenter, false).rectTransform.Fill(0, 3, 0, 0);
            string line = mount && r.id == "none" ? L.T("look_no_mount") : StatLine(r);
            var d = UIKit.Label(card.transform, "", 30, Art.Soft, TextAnchor.MiddleLeft, false); d.name = "Stat";
            d.rectTransform.TL(270, 72, 440, 44); UIKit.Fit(d, line, 30);
            if (!mount)
            {
                if (r.HasSkill) ActiveBlock(card.transform, 270, 116, 440, 96, L.T("look_active_tag"), r.skillName, r.skillDesc, 26);
                else UIKit.Rect(card.transform, "Active");      // 액티브 없는 기본 코스튬 (자리만)
            }
            Button btn;
            if (!has && r.free != "")
            {   // 12-01 무료 외형: 파는 대신 받는 조건
                btn = UIKit.Btn(card.transform, "btn_gray", L.T("free_tag"), 32, () => Toast.Show(Store.FreeText(r)), "Free");
                var ft = UIKit.Label(card.transform, "", 28, Art.Purple, TextAnchor.MiddleLeft, false); ft.rectTransform.TL(720, rowH - 44, 230, 40); ft.name = "FreeText"; UIKit.Fit(ft, Store.FreeText(r), 28);
            }
            else if (!has)
            {
                btn = UIKit.Btn(card.transform, S.dia >= r.price ? "btn_green" : "btn_gray", null, 30, () =>
                {
                    if (!Store.BuyLook(r, mount)) { Toast.Show(L.T("no_dia")); return; }
                    if (mount) previewMount = null; else previewCostume = null;
                    Toast.Show(L.F("look_got", r.name));
                    changed?.Invoke();
                }, "Buy");
                var di = UIKit.Img(btn.transform, Art.Icon("diamond"), "Dia"); di.raycastTarget = false; di.rectTransform.Place(0, 0.5f, new Vector2(18, 6), new Vector2(52, 52), new Vector2(0, 0.5f));
                UIKit.Label(btn.transform, Num.Comma(r.price), 32).rectTransform.Fill(70, 14, 8, 4);
            }
            else btn = UIKit.Btn(card.transform, on ? "btn_purple" : "btn_cream", on ? L.T("equipped") : L.T("equip"), 30, () =>
            {
                Store.WearLook(r, mount);
                if (mount) previewMount = null; else previewCostume = null;
                changed?.Invoke();
            }, "Equip");
            ((RectTransform)btn.transform).TL(720, (rowH - 92) * 0.5f - (!has && r.free != "" ? 16 : 0), 220, 92);
            return y + rowH + 28;
        }
    }
}
