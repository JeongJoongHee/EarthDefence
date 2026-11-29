using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef
{
    /// <summary>
    /// 11-29 터렛 시험장 "강화 고르기" 창: 놓인 터렛(또는 이름표)을 누르면 그 터렛의 카드를 한 장씩 넣고 뺌.
    /// 일반 강화 = [-] [+] (0~최대) · 돌파 A/B · 연계(그 줄 돌파가 있어야) · 콤보(짝 터렛 없이도) — 바꾸면 바로 전장에 반영(Lab.Toggle).
    /// 아래 = 카드 없음 · 모두 최대 · 빼기. 창이 떠 있어도 전투는 계속 돎.
    /// </summary>
    public static class LabCards
    {
        public static Popup Cur;
        public static TurretInst CurT;
        static RectTransform content;
        static Text state;
        static LabUI ui;
        public static float WinH;   // 시험용

        public static void Open(LabUI owner, TurretInst t)
        {
            Popup.CloseAll();
            ui = owner; CurT = t;
            // 11-29: 창 높이를 화면에 맞춤 — 1080x1920 · 가로로 넓은 에디터 화면(높이 기준 1920)에선 1900 이 위아래로 잘렸음
            float H = Mathf.Clamp(UIRoot.I.popups.rect.height - 60f, 900f, 1900f);
            var p = Popup.Make(L.T("lab_up_title"), 1020, H, () => { Cur = null; CurT = null; }, true, 0.5f);
            WinH = H;
            Cur = p;
            var win = p.transform.Find("Window");
            var icon = UIKit.Tile(win, "slot", Color.white, Art.TurretUI(t.row.art), 0.86f, "Icon"); icon.rectTransform.TL(40, 110, 120, 120);
            UIKit.Label(win, t.row.name, 38, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(180, 112, 600, 56);
            state = UIKit.Label(win, "", 26, Art.Brown, TextAnchor.MiddleLeft, false); state.rectTransform.TL(180, 170, 780, 50);
            content = UIKit.Scroll(win, "Cards");
            ((RectTransform)content.parent).TL(30, 246, 960, H - 246 - 180);
            float bw = (960 - 2 * 16) / 3f;
            UIKit.Btn(win, "btn_cream", L.T("lab_up_none"), 30, () => { t.picks.Clear(); Lab.Retier(t); Changed(); }, "None").GetComponent<RectTransform>().TL(30, H - 164, bw, 110);
            UIKit.Btn(win, "btn_purple", L.T("lab_up_max"), 30, () => { Lab.ApplyPreset(t, "all"); if (t.unit) t.unit.RefreshTier(); Changed(); }, "Max").GetComponent<RectTransform>().TL(30 + bw + 16, H - 164, bw, 110);
            if (t.slot > 0)
            {
                int s = t.slot;
                UIKit.Btn(win, "btn_red", L.T("lab_remove"), 30, () => { p.Close(); owner.b.LabRemove(s); }, "Remove").GetComponent<RectTransform>().TL(30 + 2 * (bw + 16), H - 164, bw, 110);
            }
            Rebuild();
        }

        static void Changed() { ui?.ResetDps(CurT); Rebuild(); }

        static readonly List<CardRow> tmp = new();

        /// <summary>줄 다시 그리기 (스크롤 자리는 그대로)</summary>
        static void Rebuild()
        {
            var t = CurT; if (t == null || content == null) return;
            for (int i = content.childCount - 1; i >= 0; i--) Object.Destroy(content.GetChild(i).gameObject);
            int n = 0; foreach (var v in t.picks.Values) n += v;
            state.text = L.F("lab_up_state", t.tier, n);
            float y = 0;
            y = Section(y, L.T("lab_up_normal"));
            foreach (var c in Of(t, "normal", null)) y = Row(y, c, t);
            foreach (var line in new[] { "A", "B" })
            {
                y = Section(y + 10, L.F("lab_up_break", line));
                foreach (var c in Of(t, "break", line)) y = Row(y, c, t);
                foreach (var c in Of(t, "chain", line)) y = Row(y, c, t);
            }
            var combos = Of(t, "combo", null);
            if (combos.Count > 0)
            {
                y = Section(y + 10, L.T("lab_up_combo"));
                foreach (var c in combos) y = Row(y, c, t);
            }
            UIKit.SetScrollH(content, y + 20);
        }

        static List<CardRow> Of(TurretInst t, string kind, string line)
        {
            var l = new List<CardRow>();
            foreach (var c in Tables.Cards) if (c.turret == t.row.id && c.kind == kind && (line == null || c.line == line)) l.Add(c);
            return l;
        }

        static float Section(float y, string title)
        {
            UIKit.Label(content, title, 30, Art.Brown, TextAnchor.MiddleLeft, false).rectTransform.TL(10, y + 6, 900, 50);
            return y + 62;
        }

        static float Row(float y, CardRow c, TurretInst t)
        {
            int have = t.Picked(c.id);
            bool on = have > 0;
            bool locked = c.kind == "chain" && t.Picked(c.req) == 0;
            var bg = UIKit.Panel(content, on ? "card" : "card_white", "C_" + c.id); bg.rectTransform.TL(0, y, 960, 118);
            if (locked) bg.color = new Color(1, 1, 1, 0.55f);
            string nm = c.name + (c.kind == "chain" ? " " + L.T("lab_up_chain") : "");
            UIKit.Label(bg.transform, nm, 28, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(20, 8, 640, 44);
            string desc = c.desc;
            if (c.kind == "combo" && Tables.TurretById.TryGetValue(c.partner ?? "", out var pr)) desc += " " + L.F("lab_partner", pr.name);
            var d = UIKit.Label(bg.transform, desc, 21, Art.Soft, TextAnchor.UpperLeft, false);
            d.horizontalOverflow = HorizontalWrapMode.Wrap; d.verticalOverflow = VerticalWrapMode.Truncate; d.rectTransform.TL(20, 54, 640, 60);
            if (c.kind == "normal")
            {
                UIKit.Label(bg.transform, $"{have} / {c.max}", 30, on ? Art.Brown : Art.Soft, TextAnchor.MiddleCenter, false).rectTransform.TL(660, 20, 100, 78);
                UIKit.Btn(bg.transform, have > 0 ? "btn_cream" : "btn_gray", "-", 40, () => { Lab.Toggle(t, c, -1); Changed(); }, "Minus").GetComponent<RectTransform>().TL(764, 20, 86, 78);
                UIKit.Btn(bg.transform, have < c.max ? "btn_orange" : "btn_gray", "+", 40, () => { Lab.Toggle(t, c, 1); Changed(); }, "Plus").GetComponent<RectTransform>().TL(860, 20, 86, 78);
            }
            else
            {
                string kind = locked ? "btn_gray" : on ? "btn_green" : "btn_cream";
                string lab = locked ? L.T("lab_need_break") : on ? L.T("lab_picked") : L.T("lab_pick");
                UIKit.Btn(bg.transform, kind, lab, 28, () => { if (!locked) { Lab.Toggle(t, c); Changed(); } }, "Toggle").GetComponent<RectTransform>().TL(706, 20, 240, 78);
            }
            return y + 128;
        }

        /// <summary>시험용: 지금 창의 카드 한 장을 누른 것처럼 (일반 = +1)</summary>
        public static void Press(string cardId, int delta = 1)
        {
            if (CurT == null || !Tables.CardById.TryGetValue(cardId, out var c)) return;
            Lab.Toggle(CurT, c, delta); Changed();
        }
    }
}
