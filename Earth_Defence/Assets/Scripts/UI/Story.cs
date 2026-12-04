using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef
{
    /// <summary>
    /// 9차 수정안 스토리 대화창 (요청 그림: 왼쪽 동그라미 캐릭터 이미지 + 오른쪽 대화창 + 다음으로 가는 버튼).
    ///  · 처음 시작(Title → 로비 전): "왜 대장 카피가 지구를 지켜야 하는지" = Story 표 prologue
    ///  · [전투 시작] → 스테이지 스토리 s&lt;N&gt; (위에 스테이지 카드: 번호 · 이름 · 약점 · 보스) → 끝나면 전투로
    ///  · 화면 · [다음] 누르면 다음 줄 (글자가 나오는 중이면 한 번에 다 보임) · 오른쪽 위 [건너뛰기] · 설정 "스토리 건너뛰기"면 안 뜸
    /// 대사는 Story.xlsx (tools/fix9_tables.py), 인물: capy 대장 카피 · rabbit 달토끼(방아 찧는 달) · queen 젤리 여왕 · planet 떠돌이 행성 · narr 해설(얼굴 없음).
    /// </summary>
    public class StoryView : MonoBehaviour
    {
        public static StoryView Cur;
        static SaveData S => SaveData.Cur;
        /// <summary>시험에서 끔 (기존 시험 흐름이 대화창에 막히지 않게)</summary>
        public static bool Off;
        /// <summary>12-03 12차 #6: 대화창 바닥 여백 (예전 150) — 얼굴 · 이름표는 이 값 기준으로 같이 내려감</summary>
        static float BoxY => Tables.Cf("Story_Box_Y", 56f);
        public RectTransform BoxRT => box;   // 시험용
        /// <summary>이 스토리를 보여 줄지: 켜져 있고 · 설정에서 건너뛰지 않았고 · 대사가 있고 · (처음 시작은 한 번만, 스테이지는 Story_Stage_Repeat 0 이면 처음 한 번만)</summary>
        public static bool Want(string id)
        {
            if (Off || S == null || S.storySkip || Tables.Ci("Story_On", 1) != 1) return false;
            var l = Tables.StoryOf(id);
            if (l == null || l.Count == 0) return false;
            bool once = id == "prologue" || id == "epilogue" || Tables.Ci("Story_Stage_Repeat", 0) == 0;     // 11-21 엔딩도 한 번만
            return !once || !S.seen.Contains("story:" + id);
        }
        public static string StageId(int stage) => "s" + stage;

        List<StoryRow> lines;
        int idx = -1; float shown, speed; string full = "";
        Action done; int stage;
        Text text, nameT, pageT, cutNo; Image face, ring, dim, cutImg; RectTransform box, nameTag, faceRT, cutBox; Button nextB, prevB;
        CanvasGroup cutCg; string curCut; float cutT = 1f;
        /// <summary>시험용: 지금 보이는 컷 (그림이 없으면 "")</summary>
        public string ShownCut => cutBox && cutBox.gameObject.activeSelf ? curCut : "";
        string who; float rabbitT;
        public int Index => idx;
        public int LineCount => lines.Count;
        public string CurText => full;
        public string CurWho => who;
        public bool Typing => shown < full.Length;

        /// <summary>대화 시작 — stage &gt; 0 이면 위에 스테이지 카드. 끝나면(마지막 [다음] · 건너뛰기) done</summary>
        public static StoryView Play(string id, int stage, Action done)
        {
            var l = Tables.StoryOf(id);
            if (l == null || l.Count == 0) { done?.Invoke(); return null; }
            if (S != null && !S.seen.Contains("story:" + id)) { S.seen.Add("story:" + id); S.Save(); }
            if (Cur) Destroy(Cur.gameObject);
            Tutorial.CloseCur();
            var root = UIKit.Rect(UIRoot.I.popups, "Story_" + id).Fill();
            var v = Cur = root.gameObject.AddComponent<StoryView>();
            v.lines = l; v.done = done; v.stage = stage;
            v.speed = Tables.Cf("Story_Type_Speed", 38f);
            v.Build(root);
            v.ShowLine(0, false);
            return v;
        }

        void Build(RectTransform root)
        {
            dim = UIKit.Plain(root, new Color(0.06f, 0.06f, 0.15f, 0.62f), "Dim"); dim.rectTransform.Fill(); dim.raycastTarget = true;
            UIKit.Clickable(dim, Next);
            if (stage > 0) StageCard(root);
            // 12-02 11차 #2 카툰 컷 액자 (위 가운데, 대화창과 안 겹침) — 그림이 없는 줄에선 숨김 (스테이지 카드 그대로)
            cutBox = UIKit.Panel(root, "card_white", "CutBox").rectTransform;
            cutBox.Place(0.5f, 1, new Vector2(0, -Tables.Cf("Story_Cut_Top", 172f)),   // 12-03 12차 #6: 148 > 172 (건너뛰기 아래 여유)
                 new Vector2(940, 840), new Vector2(0.5f, 1));
            cutCg = cutBox.gameObject.AddComponent<CanvasGroup>(); cutCg.blocksRaycasts = false;
            cutImg = UIKit.Img(cutBox, null, "Cut"); cutImg.preserveAspect = true; cutImg.raycastTarget = false; cutImg.rectTransform.Fill(16, 16, 16, 16);
            var cn = UIKit.Panel(cutBox, "pill", "CutNo"); cn.color = Art.Orange; cn.rectTransform.Place(1, 1, new Vector2(-14, -14), new Vector2(96, 54), new Vector2(1, 1));
            cutNo = UIKit.Label(cn.transform, "", 30, Color.white); cutNo.rectTransform.Fill(0, 3, 0, 0);
            cutBox.gameObject.SetActive(false);
            // 건너뛰기 (오른쪽 위)
            var sk = UIKit.Btn(root, "btn_cream", L.T("story_skip_btn"), 32, Skip, "Skip");
            ((RectTransform)sk.transform).Place(1, 1, new Vector2(-30, -40), new Vector2(230, 92), new Vector2(1, 1));
            // 대화창 (아래) — 요청 그림: 왼쪽 동그라미 얼굴 · 오른쪽 긴 대화창 · 다음 단추
            box = UIKit.Panel(root, "card_white", "Box").rectTransform;
            box.Place(0.5f, 0, new Vector2(0, BoxY), new Vector2(1010, 400), new Vector2(0.5f, 0));   // 11차 #11: 380 > 400 (아래 단추 줄) · 12차 #6: 바닥에서 150 > 56 ("대사가 너무 위")
            text = UIKit.Label(box, "", 40, Art.Ink, TextAnchor.UpperLeft, false); text.name = "Text";
            text.horizontalOverflow = HorizontalWrapMode.Wrap; text.lineSpacing = 1.1f;
            nameTag = UIKit.Panel(root, "pill", "NameTag").rectTransform; nameTag.GetComponent<Image>().color = Art.Orange;
            nameT = UIKit.Label(nameTag, "", 36, Color.white, TextAnchor.MiddleCenter); nameT.rectTransform.Fill(0, 4, 0, 0);
            ring = UIKit.Img(root, Art.UI("portrait"), "Portrait"); ring.raycastTarget = false;
            faceRT = ring.rectTransform; faceRT.Place(0, 0, new Vector2(34, BoxY + 210), new Vector2(290, 290), new Vector2(0, 0));
            face = UIKit.Img(ring.transform, null, "Face"); face.raycastTarget = false; face.preserveAspect = true;
            face.rectTransform.Fill(28, 28, 28, 28);
            // 11차 #11: 왼쪽 [이전] · 가운데 쪽수 · 오른쪽 [다음]
            nextB = UIKit.Btn(box, "btn_green", L.T("story_next"), 36, Next, "Next");
            ((RectTransform)nextB.transform).Place(1, 0, new Vector2(-26, 22), new Vector2(240, 92), new Vector2(1, 0));
            prevB = UIKit.Btn(box, "btn_cream", L.T("story_prev"), 34, Prev, "Prev");
            ((RectTransform)prevB.transform).Place(0, 0, new Vector2(28, 22), new Vector2(210, 92), new Vector2(0, 0));
            pageT = UIKit.Label(box, "", 28, Art.Brown, TextAnchor.MiddleCenter, false); pageT.name = "Page";
            pageT.rectTransform.Place(0.5f, 0, new Vector2(-10, 42), new Vector2(260, 44), new Vector2(0.5f, 0));
        }

        void StageCard(RectTransform root)
        {
            var st = Tables.Stage(stage);
            var card = UIKit.Panel(root, "card", "StageCard"); card.rectTransform.Place(0.5f, 1, new Vector2(0, -230), new Vector2(820, 330), new Vector2(0.5f, 1));
            card.gameObject.AddComponent<PopIn>();
            UIKit.Label(card.transform, L.F("story_stage_head", stage), 64, Art.Orange, TextAnchor.UpperCenter).rectTransform.TL(0, 28, 820, 84);
            UIKit.Label(card.transform, st.name, 44, Art.Ink, TextAnchor.UpperCenter, false).rectTransform.TL(0, 118, 820, 60);
            if (!string.IsNullOrEmpty(st.weak))
            {
                UIKit.Label(card.transform, L.T("battle_weak"), 34, Art.Brown, TextAnchor.MiddleRight, false).rectTransform.TL(140, 206, 220, 70);
                UIKit.ElemTag(card.transform, st.weak, 380, 206, 170, 70, 34);
            }
            if (st.gimmicks != null && st.gimmicks.Length > 0)      // 11-30 던전 기믹 이름
                UIKit.Label(card.transform, st.GimmickName, 30, Art.Hex("#b0432f"), TextAnchor.UpperCenter, false).rectTransform.TL(0, 168, 820, 40);
            if (!string.IsNullOrEmpty(st.boss) && Tables.Enemies.TryGetValue(st.boss, out var b))
            {
                var bi = UIKit.Img(card.transform, Art.Enemy(b), "Boss"); bi.preserveAspect = true; bi.raycastTarget = false;
                bi.rectTransform.TL(600, 176, 150, 130);
                var sk = UIKit.Img(card.transform, Art.Icon("skull"), "BossMark"); sk.raycastTarget = false; sk.rectTransform.TL(690, 166, 54, 54);
            }
        }

        public void Next()
        {
            if (idx >= 0 && Typing) { shown = full.Length; text.text = full; return; }
            if (idx + 1 >= lines.Count) { Finish(); return; }
            ShowLine(idx + 1, false);
        }

        /// <summary>12-02 11차 #11 [이전]: 앞 줄을 타자 없이 바로 (그 줄의 컷 · 얼굴도)</summary>
        public void Prev()
        {
            if (idx <= 0) return;
            Audio.Play(Audio.Sfx.UiClick, 0.6f);
            ShowLine(idx - 1, true);
        }

        /// <summary>한 줄 보여 주기 (Next · Prev 공용) — instant 면 글자를 한 번에</summary>
        public void ShowLine(int target, bool instant)
        {
            idx = Mathf.Clamp(target, 0, lines.Count - 1);
            if (!instant) Audio.Play(Audio.Sfx.UiClick, 0.6f);
            var r = lines[idx];
            string ow = who; who = r.who;
            full = r.text.Replace("\\n", "\n"); shown = speed > 0 && !instant ? 0 : full.Length;
            text.text = full.Substring(0, (int)shown);
            bool narr = who == "narr" || string.IsNullOrEmpty(who);
            ring.gameObject.SetActive(!narr);
            nameTag.gameObject.SetActive(!narr);
            // 얼굴이 있으면 글자는 얼굴 오른쪽부터 · 해설은 가운데 넓게
            // 12-04 요청 사항_14 "텍스트가 너무 상단에 있음 // 아래로 조금 내려서 잘 보이게": 이름표 아래 ~ 단추 줄 위 칸의 세로 가운데 (예전 = 위에 붙임)
            text.rectTransform.Fill(narr ? 60 : 300, 124, 50, narr ? 56 : 74);
            text.alignment = narr ? TextAnchor.MiddleCenter : TextAnchor.MiddleLeft;
            if (!narr)
            {
                nameT.text = L.T("who_" + who);
                nameTag.Place(0, 0, new Vector2(310, BoxY + 342), new Vector2(Mathf.Max(220, nameT.preferredWidth + 70), 82), new Vector2(0, 0));
                face.sprite = Face(who, false);
                face.color = Color.white;
                if (ow != who) { var pi = ring.gameObject.GetComponent<PopIn>(); if (pi) Destroy(pi); ring.gameObject.AddComponent<PopIn>(); }
            }
            bool last = idx == lines.Count - 1;
            UIKit.LabelOf(nextB).text = last ? (stage > 0 ? L.T("story_start") : L.T("ok")) : L.T("story_next");
            prevB.interactable = idx > 0; UIKit.SetKind(prevB.transform, idx > 0 ? "btn_cream" : "btn_gray");
            pageT.text = $"{idx + 1} / {lines.Count}";
            // 컷: 그림이 있으면 액자에 (다른 컷이면 아래에서 올라오며 나타남) · 없으면 숨김
            var sp = Art.StoryCut(r.cut);
            bool has = sp != null;
            cutBox.gameObject.SetActive(has);
            dim.color = new Color(0.06f, 0.06f, 0.15f, has ? 0.82f : 0.62f);
            if (has)
            {
                if (r.cut != curCut) { cutT = instant ? 1f : 0f; cutImg.sprite = sp; }
                int n = 1; string pc = null;
                for (int i = 0; i <= idx; i++) { var c = lines[i].cut; if (string.IsNullOrEmpty(c) || c == pc) continue; if (pc != null) n++; pc = c; }
                cutNo.text = n.ToString();
            }
            curCut = has ? r.cut : null;
            if (cutT >= 1f && cutCg) { cutCg.alpha = 1; cutBox.anchoredPosition = new Vector2(0, -148); }
        }

        static Sprite Face(string who, bool alt)
        {
            switch (who)
            {
                case "capy": return Art.GuardianUI;
                case "rabbit": return Art.Get("Bg/moon_rabbit_" + (alt ? 1 : 0), 100f);
                default: return Tables.Enemies.TryGetValue(who, out var e) ? Art.Enemy(e) : Art.GuardianUI;
            }
        }

        public void Skip() { Audio.Play(Audio.Sfx.UiClick, 0.6f); Finish(); }

        bool finished;
        void Finish()
        {
            if (finished) return;
            finished = true;
            if (Cur == this) Cur = null;
            Destroy(gameObject);
            done?.Invoke();
        }

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            if (cutT < 1f && cutBox)
            {   // 컷 넘김: 0.22초 동안 아래(-24)에서 올라오며 나타남
                cutT = Mathf.Min(1f, cutT + dt / 0.22f);
                float e = 1 - (1 - cutT) * (1 - cutT);
                cutCg.alpha = e; cutBox.anchoredPosition = new Vector2(0, -148 - 24 * (1 - e));
            }
            if (Typing) { shown = Mathf.Min(full.Length, shown + speed * dt); text.text = full.Substring(0, (int)shown); }
            // 달토끼는 말하는 동안 방아를 찧음 · 다른 인물은 말하는 동안 살짝 들썩
            if (who == "rabbit") { rabbitT += dt; face.sprite = Face("rabbit", Mathf.Repeat(rabbitT, 0.6f) > 0.38f); }
            if (face && faceRT) face.rectTransform.anchoredPosition = new Vector2(0, Typing ? Mathf.Abs(Mathf.Sin(Time.unscaledTime * 12f)) * 6f : 0);   // 동그라미 안에서 (Fill 기준)
        }

        void OnDestroy() { if (Cur == this) Cur = null; }
    }

    /// <summary>
    /// 9차 수정안 "로비 화면에서 대장 카피가 말풍선으로 간단하게 몇 마디씩 함": 몇 초마다(Lobby_Talk_Gap_*) Lobby_Talk 표에서 하나 골라 머리 위 말풍선.
    /// 대장 카피를 누르면 바로 한마디. 창 · 도움말 · 스토리가 떠 있으면 쉼. {stage} = 다음 스테이지.
    /// </summary>
    public class LobbyTalk : MonoBehaviour
    {
        public static LobbyTalk I;
        RectTransform bub; Text txt; float wait, life, t;
        public bool Showing => bub && bub.gameObject.activeSelf;
        public string Said { get; private set; }
        public int Count { get; private set; }

        public static void Attach(RectTransform parent)
        {
            if (Tables.Ci("Lobby_Talk_On", 1) != 1 || Tables.LobbyTalk.Count == 0) return;
            var go = UIKit.Rect(parent, "LobbyTalk"); go.Fill(); go.SetAsFirstSibling();     // 로비 단추 · 판 뒤 (단추를 가리지 않게)
            I = go.gameObject.AddComponent<LobbyTalk>();
            I.Build(go);
        }

        void Build(RectTransform root)
        {
            bub = UIKit.Img(root, Art.Get("UI/bubble", 100f, null, new Vector4(40, 44, 40, 40)), "Bubble").rectTransform;
            var im = bub.GetComponent<Image>(); im.type = Image.Type.Sliced; im.raycastTarget = false;
            bub.anchorMin = bub.anchorMax = new Vector2(0.5f, 0.5f); bub.pivot = new Vector2(0.5f, 0);
            txt = UIKit.Label(bub, "", 34, Art.Ink, TextAnchor.MiddleCenter, false); txt.rectTransform.Fill(26, 46, 26, 14);
            bub.gameObject.SetActive(false);
            wait = 2.5f;
            // 대장 카피 누르기 = 바로 한마디 (몸 둘레 투명 단추)
            var hit = UIKit.Plain(root, new Color(0, 0, 0, 0), "CapyHit"); hit.raycastTarget = true;
            hit.rectTransform.anchorMin = hit.rectTransform.anchorMax = new Vector2(0.5f, 0.5f); hit.rectTransform.sizeDelta = new Vector2(220, 260);
            hitRT = hit.rectTransform;
            UIKit.Clickable(hit, () => Say());
        }
        RectTransform hitRT;

        bool Busy => Popup.Open != null || Tutorial.Cur || StoryView.Cur;

        /// <summary>한마디 (text 없으면 표에서 무작위)</summary>
        public void Say(string text = null)
        {
            if (Tables.LobbyTalk.Count == 0) return;
            if (text == null)
            {
                int sum = 0; foreach (var r in Tables.LobbyTalk) sum += r.weight;
                int k = UnityEngine.Random.Range(0, Mathf.Max(1, sum)); var pick = Tables.LobbyTalk[0];
                foreach (var r in Tables.LobbyTalk) { k -= r.weight; if (k < 0) { pick = r; break; } }
                if (pick.text == Said && Tables.LobbyTalk.Count > 1) { Say(); return; }    // 같은 말 두 번 연속은 피함
                text = pick.text;
            }
            int next = SaveData.Cur != null ? Mathf.Min(Tables.Stages.Count, SaveData.Cur.best + 1) : 1;
            text = text.Replace("{stage}", next.ToString());
            Said = text; Count++;
            txt.text = text;
            float w = Mathf.Clamp(txt.preferredWidth + 70, 260, 760);
            bub.sizeDelta = new Vector2(w, 150);
            bub.gameObject.SetActive(true);
            var pi = bub.GetComponent<PopIn>(); if (pi) Destroy(pi);
            bub.gameObject.AddComponent<PopIn>();
            life = Tables.Cf("Lobby_Talk_Life", 3.4f);
            wait = UnityEngine.Random.Range(Tables.Cf("Lobby_Talk_Gap_Min", 6f), Tables.Cf("Lobby_Talk_Gap_Max", 12f));
        }

        void Update()
        {
            var w = LobbyWalker.I;
            if (!w || !World.I || UIRoot.I == null) { if (bub) bub.gameObject.SetActive(false); return; }
            float dt = Time.unscaledDeltaTime; t += dt;
            // 머리 위 (카피 그림 높이 약 1.5칸) — 화면 밖으로 안 나가게
            var head = ToLocal(new Vector2(w.X, w.transform.position.y + 1.55f));
            var rt = (RectTransform)transform;
            float half = rt.rect.width * 0.5f - bub.sizeDelta.x * 0.5f - 16;
            bub.anchoredPosition = new Vector2(Mathf.Clamp(head.x, -half, half), head.y + 6);
            hitRT.anchoredPosition = ToLocal(new Vector2(w.X, w.transform.position.y + 0.7f));
            if (Showing) { if ((life -= dt) <= 0 || Busy) bub.gameObject.SetActive(false); return; }
            if (Busy) return;
            if ((wait -= dt) <= 0) Say();
        }

        /// <summary>월드 → 이 판 안 좌표 (로비 탭 판은 위 · 아래 줄만큼 화면 판과 가운데가 다름)</summary>
        Vector2 ToLocal(Vector2 w) => transform.InverseTransformPoint(UIRoot.I.pages.TransformPoint(UIRoot.I.WorldToUI(w)));

        void OnDestroy() { if (I == this) I = null; }
    }
}
