using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef
{
    /// <summary>로비 미션 탭 (2차): 위 = 출석 7일 줄 + [오늘 출석 받기] / 아래 = 일일 미션 (진행 막대 · 보상 · [받기]). 매일 밤 12시(기기 시간)에 새로.</summary>
    public class MissionTab : MonoBehaviour
    {
        static SaveData S => SaveData.Cur;
        Lobby lobby;
        RectTransform root, list;
        readonly List<Image> attendTiles = new();
        Button attendB;

        public void Build(Lobby l)
        {
            lobby = l; root = (RectTransform)transform;
            var at = UIKit.Panel(root, "card", "Attend"); at.rectTransform.TL(20, 4, 1040, 430);
            var ic = UIKit.Img(at.transform, Art.Icon("calendar"), "Icon"); ic.rectTransform.TL(26, 18, 74, 74);
            UIKit.LabelS(at.transform, L.T("attend_title"), 42, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(112, 22, 600, 66);
            AttendRow(at.transform, 104, attendTiles);
            attendB = UIKit.Btn(at.transform, "btn_green", "", 36, () => { ClaimAttend(); }, "Claim"); ((RectTransform)attendB.transform).TL(300, 318, 440, 98);

            var mp = UIKit.Panel(root, "card_white", "Missions");
            mp.rectTransform.anchorMin = Vector2.zero; mp.rectTransform.anchorMax = Vector2.one;
            mp.rectTransform.offsetMin = new Vector2(20, 6); mp.rectTransform.offsetMax = new Vector2(-20, -448);
            var mi = UIKit.Img(mp.transform, Art.Icon("mission"), "Icon"); mi.rectTransform.TL(26, 18, 70, 70);
            UIKit.LabelS(mp.transform, L.T("mission_title"), 42, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(108, 20, 500, 66);
            UIKit.LabelS(mp.transform, L.T("mission_reset"), 28, Art.Soft, TextAnchor.MiddleRight, false).rectTransform.TL(560, 30, 440, 50);
            list = UIKit.Scroll(mp.transform, "Scroll"); list.parent.GetComponent<RectTransform>().Fill(8, 12, 8, 100);
        }

        /// <summary>출석 7칸 (로비 탭 · 들어올 때 창 같이 씀)</summary>
        static void AttendRow(Transform p, float y, List<Image> tiles)
        {
            tiles.Clear();
            int days = Meta.AttendDays, today = Meta.AttendIdx;
            float w = 136, gap = 10, x0 = (1040 - (days * w + (days - 1) * gap)) / 2;
            for (int i = 0; i < days && i < Tables.Attend.Count; i++)
            {
                var r = Tables.Attend[i];
                bool got = i < today || (i == today && !Meta.AttendReady);
                bool now = i == today && Meta.AttendReady;
                var t = UIKit.Panel(p, now ? "btn_orange" : got ? "btn_gray" : "slot", "Day" + i);
                t.rectTransform.TL(x0 + i * (w + gap), y, w, 196);
                UIKit.LabelS(t.transform, L.F("attend_day", r.day), 28, now ? Color.white : Art.Ink, TextAnchor.MiddleCenter, now).rectTransform.Place(0.5f, 1, new Vector2(0, -8), new Vector2(w, 34), new Vector2(0.5f, 1));
                var ic = UIKit.Img(t.transform, Art.Icon(Meta.RewardIcon(r.reward)), "Icon"); ic.raycastTarget = false;
                ic.rectTransform.Place(0.5f, 1, new Vector2(0, -44), new Vector2(76, 76), new Vector2(0.5f, 1));
                var amt = UIKit.LabelS(t.transform, Meta.RewardText(r.reward, r.value), r.reward is "chip" or "gear" ? 26 : 28, Color.white);   // 11차 #9: 20/26 > 26/28 (칸 넘치면 저절로 줄임)
                amt.rectTransform.Place(0.5f, 0, new Vector2(0, 16), new Vector2(w, 40), new Vector2(0.5f, 0));
                if (got) { var ck = UIKit.Img(t.transform, Art.Icon("check"), "Got"); ck.raycastTarget = false; ck.rectTransform.Place(0.5f, 0.5f, new Vector2(0, 10), new Vector2(80, 80)); }
                tiles.Add(t);
            }
        }

        void ClaimAttend()
        {
            var s = Meta.AttendClaim();
            if (s != null) Toast.Show(L.T("reward_get") + " " + s);
            lobby.Refresh();
            lobby.SetTab(lobby.tab);
        }

        /// <summary>로비에 들어왔는데 오늘 출석을 안 받았으면 (처음 켠 날 포함)</summary>
        public static void ShowAttend(Action next)
        {
            var p = Popup.Make(L.T("attend_title"), 1060, 640, next);
            var row = UIKit.Rect(p.win, "Row"); row.TL(10, 130, 1040, 210);
            AttendRow(row, 0, new List<Image>());
            p.Btn("btn_green", L.T("attend_claim"), 0, 70, 520, () =>
            {
                var s = Meta.AttendClaim();
                p.Close();
                if (s != null) Toast.Show(L.T("reward_get") + " " + s);
                Game.Lobby?.Refresh();
            }, 120);
        }

        public void Refresh()
        {
            if (list == null) return;
            UIKit.SetKind(attendB, Meta.AttendReady ? "btn_green" : "btn_gray");
            UIKit.LabelOf(attendB).text = Meta.AttendReady ? L.T("attend_claim") : L.T("attend_done");
            for (int c = list.childCount - 1; c >= 0; c--) Destroy(list.GetChild(c).gameObject);
            float y = 6;
            for (int i = 0; i < Tables.Missions.Count; i++)
            {
                var m = Tables.Missions[i]; int idx = i;
                int prog = Meta.MissionProg(i); bool got = Meta.MissionGot(i), ready = Meta.MissionReady(i);
                var r = UIKit.Panel(list, got ? "btn_gray" : "card", "M_" + m.id); r.rectTransform.TL(10, y, 980, 150);
                UIKit.LabelS(r.transform, m.name.Replace("{0}", Num.F(m.target)), 36, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(26, 14, 560, 50);
                var bar = UIKit.Bar(r.transform, Art.Green, "Prog"); bar.transform.parent.GetComponent<RectTransform>().TL(26, 76, 440, 40);
                UIKit.SetBar(bar, (float)prog / m.target);
                UIKit.LabelS(bar.transform.parent, $"{Num.F(prog)}/{Num.F(m.target)}", 28, Color.white).rectTransform.Fill(0, 2, 0, 0);
                var ic = UIKit.Img(r.transform, Art.Icon(Meta.RewardIcon(m.reward)), "Reward"); ic.rectTransform.TL(500, 28, 84, 84);
                UIKit.LabelS(r.transform, Meta.RewardText(m.reward, m.value), 28, Art.Brown, TextAnchor.MiddleLeft, false).rectTransform.TL(590, 40, 170, 60);
                var b = UIKit.Btn(r.transform, ready ? "btn_green" : "btn_gray", got ? L.T("claimed") : L.T("claim"), 32, () =>
                {
                    var s = Meta.MissionClaim(idx);
                    if (s != null) Toast.Show(L.T("reward_get") + " " + s);
                    lobby.Refresh();
                }, "Claim");
                ((RectTransform)b.transform).TL(770, 22, 190, 100);
                if (ready) UIKit.Dot(b.transform, -12, -10, 30);
                y += 162;
            }
            UIKit.SetScrollH(list, y + 10);
        }
    }

    /// <summary>
    /// 설정 (2차): 배경음 · 효과음 · 진동 · 피해 숫자 (6차 수정안: 프레임 · 도움말 다시 보기 제거) · 구글 계정 · 클라우드 [초안].
    /// </summary>
    /// <summary>8차 수정안 "종료 기능 추가": 게임 종료 확인 창 (설정 [게임 종료] · 로비 · 타이틀에서 폰 뒤로 가기)</summary>
    public static class Quit
    {
        public static bool Requested;    // 시험용 (에디터에선 Application.Quit 이 아무 일도 안 함)
        public static void Ask()
        {
            if (Popup.Open != null && Popup.Open.name.StartsWith("Popup_" + L.T("quit_title"))) return;
            var p = Popup.Make(L.T("quit_title"), 760, 460);
            p.Text(L.T("quit_ask"), 150, 40, Art.Ink, 80);
            p.Btn("btn_cream", L.T("cancel"), -170, 60, 300, p.Close);
            var ok = p.Btn("btn_red", L.T("quit_btn"), 170, 60, 300, Now); ok.name = "QuitOk";
        }
        public static void Now()
        {
            Requested = true;
            SaveData.Cur?.Save();
#if UNITY_EDITOR
            Debug.Log("[Quit] 게임 종료 (에디터에선 끄지 않음)");
#else
            Application.Quit();
#endif
        }
    }

    /// <summary>폰 뒤로 가기 (= Escape): 창이 있으면 닫기(닫기 단추가 있는 창만) · 전투 중이면 일시정지 · 로비는 다른 탭이면 전투 탭으로 · 그 밖엔 종료 확인</summary>
    public class BackKey : MonoBehaviour
    {
        public static void Press()
        {
            if (StoryView.Cur) { StoryView.Cur.Skip(); return; }      // 9차: 스토리 중 뒤로 가기 = 건너뛰기
            var op = Popup.Open;
            if (op != null) { if (op.CanClose) op.Close(); return; }
            if (Game.BattleUI != null) { if (Battle.I != null && Battle.I.st == Battle.St.Play) Game.BattleUI.ShowPause(); return; }
            if (Game.Lobby != null && Game.Lobby.tab != 0) { Game.Lobby.SetTab(0); return; }
            Quit.Ask();
        }
        void Update() { if (Input.GetKeyDown(KeyCode.Escape)) Press(); }
    }

    public static class Settings
    {
        static SaveData S => SaveData.Cur;
        public static void Open()
        {
            // 6차 수정안: "프레임 60" · "도움말 다시 보기" 제거 → 창 높이를 줄임 (프레임은 늘 60)
            bool acct = Store.AccountOn;   // 11-21 폰(구글 로그인 전) = 계정 · 클라우드 줄 숨김 (줄 높이 244 → 16, -228)
            var p = Popup.Make(L.T("settings"), 900, (Cheat.Enabled ? 1300 : 1180) - (acct ? 0 : 228), () => S.Save());      // 8차: [게임 종료] 한 줄 더 · 9차: 스토리 건너뛰기 한 줄
            float y = 140;
            Volume(p, ref y, L.T("set_bgm"), "music", () => S.bgm, v => S.bgm = v);
            Volume(p, ref y, L.T("set_sfx"), "sound", () => S.sfx, v => S.sfx = v);
            Toggle(p, ref y, L.T("set_vib"), () => S.vib, v => S.vib = v);
            Toggle(p, ref y, L.T("set_nums"), () => S.nums, v => S.nums = v);
            Toggle(p, ref y, L.T("set_story_skip"), () => S.storySkip, v => S.storySkip = v);   // 9차 "설정에서 스토리 스킵 기능 추가" (켬 = 스토리 안 보임)
            // 3차 [초안] 구글 계정 · 클라우드 저장 (실제 Play 게임즈 로그인 · 저장된 게임은 출시 단계)
            if (acct) {
            var ln = UIKit.Plain(p.win, new Color(0.23f, 0.16f, 0.11f, 0.2f), "Line"); ln.rectTransform.TL(60, y + 6, 780, 3);
            y += 24;
            UIKit.Label(p.win, L.T("account"), 36, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(150, y, 360, 88);
            Button acc = null;
            acc = UIKit.Btn(p.win, "btn_green", "", 30, () => { if (Store.Linked) Store.Unlink(); else Store.Link(); Show(); }, "Account");
            ((RectTransform)acc.transform).TL(560, y, 260, 88);
            void Show() { UIKit.SetKind(acc, Store.Linked ? "btn_purple" : "btn_green"); UIKit.LabelOf(acc).text = Store.Linked ? L.T("account_linked") : L.T("account_link"); }
            Show();
            y += 110;
            var sv = UIKit.Btn(p.win, "btn_orange", L.T("cloud_save"), 30, () => { Store.CloudSave(); Toast.Show(L.T("cloud_saved")); }, "CloudSave");
            ((RectTransform)sv.transform).TL(60, y, 380, 96);
            var ld = UIKit.Btn(p.win, "btn_cream", L.T("cloud_load"), 30, () => { p.Close(); CloudCompare(); }, "CloudLoad");
            ((RectTransform)ld.transform).TL(460, y, 380, 96);
            y += 110;
            p.Text(L.T("cloud_draft"), y, 28, Art.Soft);
            } else y += 16;
            // 8차 수정안 "종료 기능 추가": [게임 종료] → 확인 창 (폰 뒤로 가기로도 — BackKey)
            var qb = UIKit.Btn(p.win, "btn_red", L.T("quit_btn"), 32, () => { p.Close(); Quit.Ask(); }, "Quit");
            ((RectTransform)qb.transform).TL(60, y + 70, 780, 96);
            if (Cheat.Enabled)
            {   // 11-17 치트 (시험용 — 에디터 · 개발용 빌드 · Config Cheat_On 1 일 때만)
                var ch = UIKit.Btn(p.win, "btn_gray", L.T("cheat_btn"), 30, () => { p.Close(); Cheat.Open(); }, "Cheat");
                ((RectTransform)ch.transform).TL(60, y + 186, 780, 90);
            }
        }

        /// <summary>[초안] 클라우드 판과 이 기기 판 비교 → 고르기 (카치건 · 불도깨비의 충돌 비교 창과 같은 모양)</summary>
        public static void CloudCompare()
        {
            var c = Store.CloudPeek();
            if (c == null) { Toast.Show(L.T("cloud_none")); return; }
            var p = Popup.Make(L.T("cloud_cmp"), 920, 760);
            string Info(SaveData d) => $"{L.F("best", d.best)}\n{L.T("r_gold")} {Num.F(d.gold)}\n{L.T("dia")} {Num.Comma(d.dia)}\n{L.T("base")} Lv {d.baseLv}";
            var a = UIKit.Panel(p.win, "card", "Local"); a.rectTransform.TL(40, 130, 400, 400);
            UIKit.LabelS(a.transform, L.T("cloud_local"), 36, Art.Ink, TextAnchor.UpperCenter, false).rectTransform.Fill(10, 20, 10, 24);
            UIKit.Label(a.transform, Info(S), 28, Art.Brown, TextAnchor.MiddleCenter, false).rectTransform.Fill(10, 30, 10, 70);
            var b = UIKit.Panel(p.win, "card", "Cloud"); b.rectTransform.TL(480, 130, 400, 400);
            UIKit.LabelS(b.transform, L.T("cloud_remote"), 36, Art.Ink, TextAnchor.UpperCenter, false).rectTransform.Fill(10, 20, 10, 24);
            UIKit.Label(b.transform, Info(c), 28, Art.Brown, TextAnchor.MiddleCenter, false).rectTransform.Fill(10, 30, 10, 70);
            p.Btn("btn_cream", L.T("cloud_local"), -220, 50, 380, p.Close, 110);
            p.Btn("btn_green", L.T("cloud_remote"), 220, 50, 380, () => { p.Close(); Store.CloudLoad(); }, 110);
        }

        public static void Apply() { Application.targetFrameRate = 60; }   // 6차 수정안: 프레임 설정 제거 → 늘 60 (예전 세이브의 fps60 값은 안 씀)

        static void Volume(Popup p, ref float y, string name, string icon, Func<float> get, Action<float> set)
        {
            var ic = UIKit.Img(p.win, Art.Icon(icon), "Icon"); ic.rectTransform.TL(60, y + 6, 76, 76);
            UIKit.Label(p.win, name, 36, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(150, y, 260, 88);
            var val = UIKit.Label(p.win, "", 36, Art.Brown, TextAnchor.MiddleCenter, false); val.rectTransform.TL(560, y, 140, 88);
            void Show() => val.text = Mathf.RoundToInt(get() * 100) + "%";
            var m = UIKit.Btn(p.win, "btn_cream", "-", 48, () => { set(Mathf.Clamp01(Mathf.Round((get() - 0.1f) * 10) / 10)); Show(); }, "Minus");
            ((RectTransform)m.transform).TL(440, y, 110, 88);
            var pl = UIKit.Btn(p.win, "btn_cream", "+", 48, () => { set(Mathf.Clamp01(Mathf.Round((get() + 0.1f) * 10) / 10)); Show(); }, "Plus");
            ((RectTransform)pl.transform).TL(710, y, 110, 88);
            Show();
            y += 110;
        }

        static void Toggle(Popup p, ref float y, string name, Func<bool> get, Action<bool> set)
        {
            UIKit.Label(p.win, name, 36, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(150, y, 360, 88);
            Button b = null;
            b = UIKit.Btn(p.win, "btn_green", "", 36, () => { set(!get()); Show(); }, "Toggle");
            ((RectTransform)b.transform).TL(560, y, 260, 88);
            void Show() { UIKit.SetKind(b, get() ? "btn_green" : "btn_gray"); UIKit.LabelOf(b).text = get() ? L.T("on") : L.T("off"); }
            Show();
            y += 110;
        }
    }

    /// <summary>화면 가운데 위 잠깐 알림</summary>
    public class Toast : MonoBehaviour
    {
        float t;
        float life = 1.8f;
        /// <summary>시험용: 마지막으로 띄운 글</summary>
        public static string Last;
        public static void Show(string s, float life = 1.8f)
        {
            Last = s;
            if (UIRoot.I == null) return;
            foreach (var old in UIRoot.I.popups.GetComponentsInChildren<Toast>()) Destroy(old.gameObject);
            // 요청 사항_05 "토스트는 테두리 없이 글자만": 판 없이 흰 글자 + 진한 테두리
            var box = UIKit.Rect(UIRoot.I.popups, "Toast"); box.Place(0.5f, 0.74f, Vector2.zero, new Vector2(960, 110));
            var tx = UIKit.Label(box, s, 40, Color.white); tx.rectTransform.Fill(10, 10, 10, 0);
            tx.horizontalOverflow = HorizontalWrapMode.Wrap;
            box.gameObject.AddComponent<Toast>().life = life;
            // 4차 수정안 "토스트는 스테이지 칸과 순찰 보상 사이 빈 공간에서": 로비 전투 탭이고 창이 없으면 그 빈 곳 가운데
            if (Popup.Open == null && Game.Lobby != null && Game.Lobby.ToastSpot(out var wp)) box.transform.position = wp;
        }
        CanvasGroup cg;
        void Update()
        {
            t += Time.unscaledDeltaTime;
            transform.localScale = Vector3.one * (t < 0.12f ? 0.8f + t / 0.12f * 0.2f : 1f);
            // 6차 수정안 "토스트 메시지 사라질 때 fade out": 끝나기 Toast_Fade 초 전부터 흐려지며 살짝 위로
            float fade = Mathf.Max(0.01f, Tables.Cf("Toast_Fade", 0.4f));
            if (t > life - fade)
            {
                if (!cg) cg = gameObject.AddComponent<CanvasGroup>();
                float k = Mathf.Clamp01((t - (life - fade)) / fade);
                cg.alpha = 1 - k * k;
                transform.localPosition += new Vector3(0, Time.unscaledDeltaTime * 40f, 0);
            }
            if (t > life) Destroy(gameObject);
        }
        /// <summary>시험용: 지금 투명도</summary>
        public float Alpha => cg ? cg.alpha : 1f;
    }

    /// <summary>
    /// 도움말 (튜토리얼, 2차): 처음 한 번씩 말풍선 + 손가락. 눌러서 닫기 · 시간이 지나면 닫힘. Config Tutorial 0 = 끔.
    /// 전투 = 끌어서 이동 · 첫 카드 · 첫 별 4개 / 로비 = 터렛 강화 · 장비 · 엘리트.
    /// </summary>
    public class Tutorial : MonoBehaviour
    {
        public static Tutorial Cur;
        float t, life;
        RectTransform hand, target;
        bool sway;
        static SaveData S => SaveData.Cur;
        public static bool Want(string key) => Tables.Ci("Tutorial", 1) == 1 && S != null && !S.Tut(key);

        /// <summary>target 위(또는 아래)에 말풍선 · 손가락. target 없으면 화면 가운데. sway = 손가락이 좌우로 (끌기)</summary>
        public static Tutorial Show(string key, string text, RectTransform target = null, float life = 6f, bool sway = false, float y = 0.6f)
        {
            if (!Want(key)) return null;
            S.tut.Add(key); S.Save();
            if (Cur) Destroy(Cur.gameObject);
            var root = UIKit.Rect(UIRoot.I.popups, "Tutorial_" + key).Fill();
            var tu = Cur = root.gameObject.AddComponent<Tutorial>();
            tu.life = life; tu.target = target; tu.sway = sway;
            var hit = UIKit.Plain(root, new Color(0, 0, 0, 0), "Hit"); hit.rectTransform.Fill(); hit.raycastTarget = !sway;
            if (!sway) UIKit.Clickable(hit, tu.Close);
            var box = UIKit.Panel(root, "card", "Bubble");
            Vector2 at = new Vector2(0, (y - 0.5f) * 1920f);
            if (target) at = (Vector2)root.InverseTransformPoint(target.TransformPoint(target.rect.center)) + new Vector2(0, target.rect.height * 0.5f + 210);
            at.x = Mathf.Clamp(at.x, -540 + 440, 540 - 440);
            box.rectTransform.Place(0.5f, 0.5f, at, new Vector2(860, 170));
            var tx = UIKit.Label(box.transform, text, 34, Art.Ink, TextAnchor.MiddleCenter, false); tx.rectTransform.Fill(24, 16, 24, 8);
            tx.horizontalOverflow = HorizontalWrapMode.Wrap;
            var tap = UIKit.LabelS(box.transform, L.T("tap_close"), 26, Art.Soft, TextAnchor.LowerRight, false); tap.rectTransform.Fill(0, 4, 26, 0);
            tap.gameObject.SetActive(!sway);
            tu.hand = UIKit.Img(root, Art.Icon("hand"), "Hand").rectTransform; tu.hand.GetComponent<Image>().raycastTarget = false;
            tu.hand.sizeDelta = new Vector2(120, 120);
            tu.hand.anchoredPosition = target ? (Vector2)root.InverseTransformPoint(target.TransformPoint(target.rect.center)) + new Vector2(30, -40) : at + new Vector2(0, -190);
            box.gameObject.AddComponent<PopIn>();
            return tu;
        }

        Vector2 handBase;
        void Start() { handBase = hand.anchoredPosition; }
        void Update()
        {
            t += Time.unscaledDeltaTime;
            if (sway) hand.anchoredPosition = handBase + new Vector2(Mathf.Sin(t * 3f) * 200f, 0);
            else hand.anchoredPosition = handBase + new Vector2(0, Mathf.Abs(Mathf.Sin(t * 5f)) * 22f);
            if (t > life) Close();
        }
        public void Close() { if (Cur == this) Cur = null; Destroy(gameObject); }
        public static void CloseCur() { if (Cur) Cur.Close(); }
    }
}
