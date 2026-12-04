using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef
{
    /// <summary>
    /// 로비 (2차): 위 줄 = 골드 · 스태미나 · 설정 / 아래 탭 4개 = 전투 · 터렛 · 장비 · 미션.
    /// 전투 탭 = 스테이지 고르기 · 보통/엘리트 · [전투 시작](스태미나) · 순찰 보상 · 다음에 열리는 터렛.
    /// 터렛 탭 = 기지 + 터렛 11종 강화 (스크롤 · 잠긴 터렛은 열리는 스테이지 표시).
    /// 장비 탭 = GearTab · 미션 탭 = MissionTab. 로비에 들어오면 출석 → 새 터렛 알림 → 도움말 순서로 한 번씩.
    /// </summary>
    public class Lobby : MonoBehaviour
    {
        static SaveData S => SaveData.Cur;
        public static readonly string[] Tabs = { "battle", "turret", "gear", "mission", "challenge", "shop", "looks" };   // 3차: 도전 · 상점 · 4차 수정안: 외형 (뒤에 붙여 탭 번호 유지)
        static readonly int[] TabOrder = { 0, 1, 2, 6, 3, 4, 5 };   // 아래 줄에 보이는 순서 (외형은 장비 다음)
        /// <summary>12-04 사용자 "도전 메뉴는 숨겨줘": 도전 탭은 Config Challenge_Tab_On 1 일 때만 (줄이 없으면 0 = 숨김)</summary>
        public static bool TabShown(int i) => i < 0 || i >= Tabs.Length ? false : Tabs[i] != "challenge" || Tables.Ci("Challenge_Tab_On", 0) == 1;
        public static int lastTab;
        /// <summary>자동 시험: 로비에 들어올 때 창(출석 · 알림 · 도움말)을 띄우지 않음</summary>
        public static bool NoIntro;
        public int tab;
        RectTransform root, content;
        Text goldT, stamT, stamNext, diaT;
        (Image bg, Text label, string id)[] tabBtns;
        Image missionDot, gearDot;
        // 전투 탭
        Text stageT, stageName, patrolT, costT;
        Image patrolDot;
        Button startB, prevB, nextB, patrolB, normalB, eliteB;
        // 터렛 탭
        Text baseLvT, baseDescT, baseCostT;
        Text cpBattle, cpTurret;      // 12차 #15 전투력 알약 (전투 탭 · 터렛 탭)
        Button baseB;
        readonly List<(string id, Text lv, Text shards, Image bar, Button btn, Text cost)> rows = new();
        public GearTab gearTab;
        public MissionTab missionTab;
        public ChallengeTab challengeTab;
        public ShopTab shopTab;

        public void Build()
        {
            root = (RectTransform)transform;
            // 위 줄
            var top = UIKit.Rect(root, "TopBar"); top.anchorMin = new Vector2(0, 1); top.anchorMax = new Vector2(1, 1); top.pivot = new Vector2(0.5f, 1);
            top.sizeDelta = new Vector2(0, 130); top.anchoredPosition = Vector2.zero;
            var gp = UIKit.Panel(top, "pill", "Gold"); gp.rectTransform.TL(20, 26, 270, 84);
            var gi = UIKit.Img(gp.transform, Art.Icon("coin"), "Coin"); gi.rectTransform.Place(0, 0.5f, new Vector2(8, 0), new Vector2(76, 76), new Vector2(0, 0.5f));
            goldT = UIKit.Label(gp.transform, "", 40, Art.Ink, TextAnchor.MiddleRight, false); goldT.rectTransform.Fill(92, 6, 26, 0);   // 6차 수정안 "재화 숫자는 우측에"
            var sp = UIKit.Panel(top, "pill", "Stamina"); sp.rectTransform.TL(300, 26, 290, 84);
            var si = UIKit.Img(sp.transform, Art.Icon("energy"), "Energy"); si.rectTransform.Place(0, 0.5f, new Vector2(8, 0), new Vector2(76, 76), new Vector2(0, 0.5f));
            stamT = UIKit.Label(sp.transform, "", 38, Art.Ink, TextAnchor.MiddleRight, false); stamT.rectTransform.Fill(92, 6, 26, 0);
            stamNext = UIKit.Label(top, "", 24, Art.Cream, TextAnchor.MiddleCenter, true); stamNext.rectTransform.TL(300, 106, 290, 30);
            UIKit.Clickable(sp, ShowStamina);
            // 3차: 다이아 (누르면 상점)
            var dp = UIKit.Panel(top, "pill", "Dia"); dp.rectTransform.TL(600, 26, 300, 84);
            var di = UIKit.Img(dp.transform, Art.Icon("diamond"), "Dia"); di.rectTransform.Place(0, 0.5f, new Vector2(10, 0), new Vector2(70, 70), new Vector2(0, 0.5f));
            diaT = UIKit.Label(dp.transform, "", 38, Art.Ink, TextAnchor.MiddleRight, false); diaT.rectTransform.Fill(90, 6, 26, 0);
            UIKit.Clickable(dp, () => { ShopTab.sub = 3; SetTab(5); });   // 6차: 다이아 칸을 누르면 상점의 다이아 패널
            var set = UIKit.Tile(top, "btn_orange", Color.white, Art.Icon("gear"), 0.6f, "Settings"); set.rectTransform.TL(954, 20, 100, 100);
            UIKit.Clickable(set, Settings.Open);

            // 아래 탭
            var nav = UIKit.Rect(root, "Nav"); nav.anchorMin = new Vector2(0, 0); nav.anchorMax = new Vector2(1, 0); nav.pivot = new Vector2(0.5f, 0);
            nav.sizeDelta = new Vector2(0, 176); nav.anchoredPosition = Vector2.zero;
            var navBg = UIKit.Panel(nav, "card", "NavBg"); navBg.rectTransform.Fill(10, 8, 10, 0);
            string[] icons = { "sword", "tab_turret", "g_helmet", "mission", "crown", "shop", "brush" };
            var order = new System.Collections.Generic.List<int>();
            foreach (int i in TabOrder) if (TabShown(i)) order.Add(i);     // 12-04 사용자 "도전 메뉴는 숨겨줘" → 탭 줄에서 뺌 (Config Challenge_Tab_On 1 = 다시 보임)
            float tw = (1080 - 52) / (float)order.Count;   // 요청 사항_05 "테두리 안으로 정렬": 바탕 판(10~1070) 안쪽 16px
            tabBtns = new (Image, Text, string)[Tabs.Length];
            for (int pos = 0; pos < order.Count; pos++)
            {
                int idx = order[pos];
                var b = UIKit.Img(nav, Art.UI("btn_cream"), "Tab_" + Tabs[idx]); b.rectTransform.TL(26 + pos * tw, 20, tw - 8, 136);
                UIKit.Clickable(b, () => SetTab(idx));
                var ic = UIKit.Img(b.transform, Art.Icon(icons[idx]), "Icon"); ic.raycastTarget = false; ic.rectTransform.Place(0.5f, 1, new Vector2(0, -8), new Vector2(70, 70), new Vector2(0.5f, 1));
                var lb = UIKit.Label(b.transform, L.T("tab_" + Tabs[idx]), 30); lb.rectTransform.Place(0.5f, 0, new Vector2(0, 20), new Vector2(tw, 42), new Vector2(0.5f, 0));   // 11차 #9: 28 > 30
                tabBtns[idx] = (b, lb, Tabs[idx]);
                if (Tabs[idx] == "mission") missionDot = UIKit.Dot(b.transform, -18, -14);
                if (Tabs[idx] == "gear") gearDot = UIKit.Dot(b.transform, -18, -14);
            }
            content = UIKit.Rect(root, "Content");
            content.anchorMin = Vector2.zero; content.anchorMax = Vector2.one; content.offsetMin = new Vector2(0, 184); content.offsetMax = new Vector2(0, -140);
            SetTab(TabShown(lastTab) ? Mathf.Clamp(lastTab, 0, Tabs.Length - 1) : 0);
            CombatPower.Sync();      // 12차 #15: 판에서 돌아오면 (새 터렛이 열려 바뀐 것 등) 토스트 없이 기준만
            Invoke(nameof(Intro), 0.05f);
        }

        // ---------- 탭 ----------
        public void SetTab(int i)
        {
            tab = lastTab = i;
            for (int c = content.childCount - 1; c >= 0; c--) Destroy(content.GetChild(c).gameObject);
            rows.Clear(); gearTab = null; missionTab = null; challengeTab = null; shopTab = null;
            stageT = null; baseLvT = null; cpBattle = null; cpTurret = null;
            for (int k = 0; k < tabBtns.Length; k++)
            {
                if (!tabBtns[k].bg) continue;     // 숨긴 탭 (도전)
                tabBtns[k].bg.sprite = Art.UI(k == i ? "btn_orange" : "btn_cream");
                tabBtns[k].bg.rectTransform.localScale = Vector3.one;   // 요청 사항_05: 고른 탭도 판 밖으로 안 나가게 (색으로만 구분)
            }
            var page = UIKit.Rect(content, "Page_" + Tabs[i]).Fill();
            switch (Tabs[i])
            {
                case "battle": BuildBattle(page); break;
                case "turret": BuildTurret(page); break;
                case "gear": gearTab = page.gameObject.AddComponent<GearTab>(); gearTab.Build(this); break;
                case "mission": missionTab = page.gameObject.AddComponent<MissionTab>(); missionTab.Build(this); break;
                case "challenge": challengeTab = page.gameObject.AddComponent<ChallengeTab>(); challengeTab.Build(this); break;
                case "shop": shopTab = page.gameObject.AddComponent<ShopTab>(); shopTab.Build(this); break;
                case "looks": Looks.Build(page); break;
            }
            World.I.ShowSlots(0, false);
            Refresh();
        }

        // ---------- 전투 탭 ----------
        // 11-16 저녁 사용자 의견: 제목 · "스테이지 N 을 깨면 열려요" 빼기 · 스테이지 정보를 풍부하게(이름 · 약점 강조) ·
        //   [전투 시작]은 아래 · 순찰 칸은 [전투 시작] 정도 폭 · 기지 쪽은 비워 대장 카피가 어슬렁거리게 (LobbyWalker)
        // 11-16 밤 2차 의견: 약점 → 그 밑에 보통 · 엘리트 → 그 밑에 "나오는 적"(접기 · 펼치기) · 순찰 · 전투 시작은 돔 바로 위
        RectTransform enemyBox, patrolRT, startRT;
        Image stageCard;
        /// <summary>12-02 11차 #3: 스테이지 칸은 늘 펼침 (접기 단추 없음) — 옛 시험 호환용으로만 남김 (접기는 아래 StageFold)</summary>
        public static bool enemiesOpen = true;
        /// <summary>(옛) 12-02 11차 스테이지 칸 접기 — 12-04 요청 사항_14 로 몬스터 정보가 팝업으로 옮겨져 이제 안 씀 (옛 시험 호환용으로만 남김)</summary>
        public static bool StageFold { get => PlayerPrefs.GetInt("stage_fold", 0) == 1; set => PlayerPrefs.SetInt("stage_fold", value ? 1 : 0); }
        RectTransform starRow; readonly Image[] stars = new Image[3];
        /// <summary>시험용: 로비에 보이는 별 수</summary>
        public int ShownStars { get { int n = 0; foreach (var i in stars) if (i && i.isActiveAndEnabled && i.color == Color.white) n++; return n; } }
        void RefreshStars()
        {
            if (!starRow) return;
            // 요청 사항_14: 별 3칸은 칸 가운데에 늘 (안 깬 스테이지 = 빈 별 3개)
            starRow.gameObject.SetActive(Meta.StarsOn);
            if (!Meta.StarsOn) return;
            int n = S.stage <= S.best ? S.StageStars(S.stage) : 0;
            for (int i = 0; i < 3; i++) stars[i].color = i < n ? Color.white : Art.Hex("#5a4d44");   // 빈 별 = 같은 별 그림을 어두운 갈색으로 (기획서 4.1)
        }
        float cardH = 452;
        void BuildBattle(RectTransform page)
        {
            LobbyTalk.Attach(page);      // 9차: 대장 카피 말풍선 (판 맨 뒤)
            // 12-04 요청 사항_14 시안: 스테이지 칸을 작게 — 위 = "스테이지 N 최고 N" · 스테이지 이름 / 안쪽 판 = ◀ 별 3칸 ▶ · [보통] [엘리트] · [스테이지 정보] [스토리]
            //   칸 아래 = 전투력. 기믹 설명 · 몬스터 · 약점은 [스테이지 정보] 팝업 (ShowStageInfo)
            var card = stageCard = UIKit.Panel(page, "card", "StageCard"); card.rectTransform.TL(60, 10, 960, cardH);
            stageT = UIKit.Label(card.transform, "", 30, Art.Brown, TextAnchor.MiddleCenter, false); stageT.rectTransform.TL(120, 12, 720, 38);
            stageName = UIKit.EmphLabel(card.transform, "", 52, Color.white); stageName.rectTransform.TL(120, 46, 720, 64);
            var inner = UIKit.Panel(card.transform, "card_white", "Inner"); inner.raycastTarget = false; inner.rectTransform.TL(30, 118, 900, 310);
            var ir = inner.transform;
            prevB = UIKit.Btn(ir, "btn_orange", null, 44, () => Move(-1), "Prev"); ((RectTransform)prevB.transform).TL(20, 16, 84, 84); Arrow(prevB, true);
            nextB = UIKit.Btn(ir, "btn_orange", null, 44, () => Move(1), "Next"); ((RectTransform)nextB.transform).TL(796, 16, 84, 84); Arrow(nextB, false);
            // 12-03 12차 #5: 이 스테이지 가장 좋은 별 3칸 — 엘리트가 왜 잠겼는지 한눈에 (요청 사항_14: 화살표 사이 가운데 · 크게)
            starRow = UIKit.Rect(ir, "Stars"); starRow.TL(450 - 132, 20, 264, 76);
            for (int i = 0; i < 3; i++) { var si = UIKit.Img(starRow, Art.Icon("star"), "Star" + i); si.raycastTarget = false; si.rectTransform.TL(i * 94, 0, 76, 76); stars[i] = si; }
            normalB = UIKit.Btn(ir, "btn_green", L.T("normal"), 34, () => SetElite(false), "Normal"); ((RectTransform)normalB.transform).TL(160, 116, 270, 72);
            eliteB = UIKit.Btn(ir, "btn_purple", L.T("elite_mode"), 34, () => SetElite(true), "Elite"); ((RectTransform)eliteB.transform).TL(470, 116, 270, 72);
            var crown = UIKit.Img(eliteB.transform, Art.Icon("crown"), "Crown"); crown.raycastTarget = false; crown.rectTransform.Place(0, 1, new Vector2(-12, 20), new Vector2(54, 54), new Vector2(0, 1));
            // [스테이지 정보] (누르면 몬스터 정보 팝업) + 오른쪽 [스토리] (11차 #11 스토리 다시 보기 — 스태미나 안 씀)
            var ib = UIKit.Btn(ir, "btn_sky", null, 34, ShowStageInfo, "StageInfo"); ((RectTransform)ib.transform).TL(160, 210, 420, 80);
            var ii = UIKit.Img(ib.transform, Art.Icon("info"), "Icon"); ii.raycastTarget = false; ii.rectTransform.Place(0, 0.5f, new Vector2(24, 5), new Vector2(54, 54), new Vector2(0, 0.5f));
            UIKit.Label(ib.transform, L.T("stage_info"), 36).rectTransform.Fill(80, 12, 16, 2);
            var sb = UIKit.Btn(ir, "btn_cream", null, 30, ReplayStory, "StoryReplay"); ((RectTransform)sb.transform).TL(600, 210, 140, 80);
            var bk = UIKit.Img(sb.transform, Art.Icon("book"), "Book"); bk.raycastTarget = false; bk.rectTransform.Place(0, 0.5f, new Vector2(10, 5), new Vector2(50, 50), new Vector2(0, 0.5f));
            UIKit.Label(sb.transform, L.T("story_replay"), 28, Art.Ink, TextAnchor.MiddleCenter, false).rectTransform.Fill(58, 12, 6, 2);
            // 칸 아래 전투력 (12차 #15 → 요청 사항_14 "전투력 : 0000" 자리)
            cpBattle = CombatPower.Badge(page, "CombatPower", 30); PlaceCp();

            // [전투 시작](위) + 순찰(아래, 4차 수정안 "순찰 보상을 전투 시작 버튼 아래로") — 돔 바로 위 (PlaceOverDome)
            // 6차 수정안 "순찰 보상 크기를 전투 시작 크기와 맞추고, 누르면 몇 분 순찰 · 얼마 얻었는지 안내 창 (받기 / 광고 2배)"
            patrolB = UIKit.Btn(page, "btn_orange", null, 40, PatrolPopup, "Patrol"); patrolRT = (RectTransform)patrolB.transform;
            patrolRT.Place(0.5f, 0, new Vector2(0, 380), new Vector2(600, 150), new Vector2(0.5f, 0));
            var pi = UIKit.Img(patrolB.transform, Art.Icon("patrol"), "Icon"); pi.raycastTarget = false; pi.rectTransform.Place(0, 0.5f, new Vector2(26, 6), new Vector2(104, 104), new Vector2(0, 0.5f));
            var pt = UIKit.Label(patrolB.transform, L.T("patrol"), 46); pt.rectTransform.Fill(140, 62, 20, 10);
            patrolT = UIKit.Label(patrolB.transform, "", 28, Art.Cream); patrolT.rectTransform.Fill(140, 16, 20, 80);   // 11차 #9: 24 > 28
            patrolDot = UIKit.Dot(patrolB.transform, -16, -14, 34);

            startB = UIKit.Btn(page, "btn_green", null, 60, StartBattle, "Start");
            startRT = (RectTransform)startB.transform; startRT.Place(0.5f, 0, new Vector2(0, 520), new Vector2(600, 150), new Vector2(0.5f, 0));
            var sl = UIKit.Label(startB.transform, L.T("start"), 58); sl.rectTransform.Fill(10, 14, 150, 4);
            var ce = UIKit.Img(startB.transform, Art.Icon("energy"), "Energy"); ce.raycastTarget = false; ce.rectTransform.Place(1, 0.5f, new Vector2(-84, 6), new Vector2(64, 64), new Vector2(1, 0.5f));
            costT = UIKit.Label(startB.transform, "", 40); costT.rectTransform.Place(1, 0.5f, new Vector2(-18, 6), new Vector2(70, 60), new Vector2(1, 0.5f));
            PlaceOverDome();
        }

        /// <summary>11차 #11 스토리 다시 보기: 이 스테이지 이야기 (스테이지 1 은 프롤로그부터) — 스태미나 안 씀 · 전투로 안 감</summary>
        public void ReplayStory()
        {
            string id = StoryView.StageId(S.stage);
            bool has = Tables.StoryOf(id) != null && Tables.StoryOf(id).Count > 0;
            if (S.stage == 1) { StoryView.Play("prologue", 0, () => { if (has) StoryView.Play(id, 0, null); }); return; }
            if (!has) { Toast.Show(L.T("story_none")); return; }
            StoryView.Play(id, 0, null);
        }

        // ---------- 12-04 요청 사항_14: [스테이지 정보] 팝업 = 기믹 설명 강조 상자 + 일반 몬스터 · 중간 보스 · 보스 · 약점 (모두 가운데) + [닫기] ----------
        // (예전 11차 #3 #4 의 로비 칸 안 내용을 그대로 팝업으로 옮김 — 이름(Dungeon/GimBox · EnemyBox/Enemies · BossBox · WeakBadge)도 그대로)
        RectTransform dungeon;
        public void ShowStageInfo()
        {
            var st = Tables.Stage(S.stage);
            var p = Popup.Make(L.F("stage_n", S.stage) + "  " + st.name, 1000, 1000);
            p.name = "StageInfoPopup";
            var body = UIKit.Rect(p.win, "StageInfoBody"); body.TL(20, 120, 960, 800);
            dungeon = UIKit.Rect(body, "Dungeon"); dungeon.TL(32, 0, 896, 100);
            enemyBox = UIKit.Rect(body, "EnemyBox"); enemyBox.TL(0, 100, 960, 480);
            float h = BuildStageInfo(st);
            p.win.sizeDelta = new Vector2(1000, 120 + h + 40 + 110 + 40);
            p.Btn("btn_green", L.T("close"), 0, 40, 320, p.Close, 100).name = "StageInfoClose";
        }

        /// <summary>팝업 안 내용 (높이를 돌려줌)</summary>
        float BuildStageInfo(StageRow st)
        {
            bool el = S.elite;
            // ① 기믹 : 설명 (보통 = 크림 주황 + 주황 테두리 · 엘리트 = 연보라 + 보라 테두리, 엘리트 전용 설명 + 아랫줄)
            int n = st.gimmicks?.Length ?? 0;
            float gh = 0;
            if (n > 0)
            {
                gh = 18 + n * 46 + (el ? 40 : 0) + 10;
                var box = UIKit.FrameBox(dungeon, "pill", el ? Art.Hex("#9b74dc") : Art.Hex("#f2ad55"), "GimBox", false, el ? Art.Hex("#efe3ff") : Art.Hex("#ffe6cc"));
                box.raycastTarget = false; box.rectTransform.TL(0, 0, 896, gh);
                for (int i = 0; i < n; i++)
                {
                    string g = st.gimmicks[i];
                    string ek = "gimd_elite_" + g;
                    string desc = el && Tables.Strings.ContainsKey(ek) ? L.T(ek) : st.GimmickText(i);
                    var row = UIKit.Rect(box.transform, "Gim_" + g); row.TL(18, 14 + i * 46, 860, 46);
                    var t = UIKit.EmphLabel(row, "", 30, el ? Art.Hex("#fff3c4") : Color.white); t.rectTransform.Fill();
                    UIKit.Fit(t, L.T("gim_" + g) + " : " + desc, 30);
                }
                if (el)
                {
                    var sub = UIKit.Label(box.transform, "", 28, Art.Purple, TextAnchor.MiddleCenter, false); sub.name = "EliteSub";
                    sub.rectTransform.TL(18, 14 + n * 46, 860, 40); UIKit.Fit(sub, L.T("elite_stage_sub"), 28);
                }
            }
            dungeon.sizeDelta = new Vector2(896, gh);
            float y = 0;
            enemyBox.anchoredPosition = new Vector2(0, -(gh + (gh > 0 ? 18 : 0)));
            // ② 일반 몬스터 (가운데 정렬 — 스테이지 약점이 있으면 칸 아래 약점 띠는 뺌: 아래 약점 배지에 크게)
            {
            var hd = UIKit.Label(enemyBox, L.T("enemy_normal_head"), 30, Art.Brown, TextAnchor.MiddleCenter, false); hd.rectTransform.TL(0, y, 960, 38); y += 42;
            var row2 = UIKit.Rect(enemyBox, "Enemies"); row2.TL(0, y, 960, 120);
            int ne = Mathf.Min(6, st.enemies.Length); float sz = 96f, gap = 18f;
            float x0 = (960f - (ne * sz + (ne - 1) * gap)) * 0.5f;
            bool pill = string.IsNullOrEmpty(st.weak);
            for (int i = 0; i < ne; i++) if (Tables.Enemies.TryGetValue(st.enemies[i], out var e2)) EnemyTile(row2, e2, x0 + i * (sz + gap), sz, pill);
            y += sz + (pill ? 30 : 10);
            // ③ 중간 보스 · ④ 보스 (각각 가운데 카드, 보스는 붉은 강조 테두리)
            if (Tables.Enemies.TryGetValue(st.elite, out var em)) { BossRow(enemyBox, "EliteBox", em, L.T("elite_head_short"), y, 520, 108, 88, 34, false); y += 118; }
            if (Tables.Enemies.TryGetValue(st.boss, out var bo)) { BossRow(enemyBox, "BossBox", bo, L.T("boss_head_short"), y, 560, 118, 98, 38, true); y += 132; }
            }
            // ⑤ 약점 · 저항 (가운데, 강조 테두리) — 추천 터렛은 화면에서 뺌 (Stage 표 Counter 는 첫 카드 보정에 그대로 씀)
            var badges = UIKit.Rect(enemyBox, "DungeonRow"); badges.TL(0, y, 960, 76);
            bool hw = !string.IsNullOrEmpty(st.weak), hr = !string.IsNullOrEmpty(st.resist) && Tables.C("Resist_Mul", 1) < 0.999;      // 12-03 상성 개편: 저항 1배면 배지 안 보임
            float ww = 360, rw = 320, gx = 24;
            float bx = (960 - ((hw ? ww : 0) + (hr ? rw : 0) + (hw && hr ? gx : 0))) * 0.5f;
            if (hw) { ElemBadge(badges, "WeakBadge", L.T("gim_weak"), st.weak, "x" + Tables.C("Weak_Mul", 2).ToString("0.#"), bx, ww, 32, Art.Gold); bx += ww + gx; }
            if (hr) ElemBadge(badges, "ResistBadge", L.T("gim_resist"), st.resist, "x" + Tables.C("Resist_Mul", 0.5).ToString("0.##"), bx, rw, 30, Art.Hex("#cfe3ff"));
            if (hw || hr) y += 84;
            enemyBox.sizeDelta = new Vector2(960, y);
            return gh + (gh > 0 ? 18 : 0) + y;
        }

        void BossRow(Transform p, string name, EnemyRow e, string head, float y, float w, float h, float icon, int fs, bool boss)
        {
            var box = boss ? UIKit.FrameBox(p, "card_white", Art.Red, name, false) : UIKit.Panel(p, "card_white", name);
            box.raycastTarget = false; box.rectTransform.TL((960 - w) * 0.5f, y, w, h);
            var tag = UIKit.Panel(box.transform, "pill", "Tag"); tag.color = boss ? Art.Red : Art.Purple; tag.raycastTarget = false;
            var tt = UIKit.Label(tag.transform, head, 28, Color.white); tt.rectTransform.Fill(0, 3, 0, 0);
            float tw = Mathf.Max(130, tt.preferredWidth + 36);
            var nm = UIKit.Label(box.transform, e.name, fs, Art.Ink, TextAnchor.MiddleLeft, false); nm.name = "Name";
            float nw = Mathf.Min(w - icon - tw - 70, nm.preferredWidth + 6);
            float total = icon + 14 + tw + 14 + nw, x = (w - total) * 0.5f;
            if (boss) { var sk = UIKit.Img(box.transform, Art.Icon("skull"), "Skull"); sk.raycastTarget = false; sk.rectTransform.TL(x - 8, 2, 44, 44); }
            var ic = UIKit.Img(box.transform, Art.Enemy(e), "Icon"); ic.preserveAspect = true; ic.raycastTarget = false; ic.rectTransform.TL(x, (h - icon) * 0.5f, icon, icon);
            tag.rectTransform.TL(x + icon + 14, (h - 50) * 0.5f, tw, 50);
            nm.rectTransform.TL(x + icon + 14 + tw + 14, 0, nw, h); UIKit.Fit(nm, e.name, fs);
        }

        /// <summary>약점/저항 배지: 이름 + 속성 색 태그 + 배율 (강조 테두리)</summary>
        static void ElemBadge(Transform p, string name, string head, string elem, string mul, float x, float w, int fs, Color mulCol)
        {
            var box = UIKit.FrameBox(p, "pill", Elem.Color(elem), name, false, Art.Cream);
            box.raycastTarget = false; box.rectTransform.TL(x, 2, w, 72);
            var h = UIKit.Label(box.transform, head, fs, Art.Brown, TextAnchor.MiddleCenter, false); h.rectTransform.TL(12, 0, 92, 72);
            UIKit.ElemTag(box.transform, elem, 108, 10, 120, 52, fs + 2);
            var m = UIKit.EmphLabel(box.transform, mul, fs, mulCol); m.rectTransform.TL(232, 0, w - 240, 72);
        }

        /// <summary>토스트 자리 (4차 수정안): 전투 탭이면 스테이지 칸 아래 끝과 [전투 시작] 위 끝 사이 가운데 (월드 좌표)</summary>
        public bool ToastSpot(out Vector3 pos)
        {
            pos = default;
            if (tab != 0 || !stageCard || !startRT) return false;
            var a = new Vector3[4]; var b = new Vector3[4];
            stageCard.rectTransform.GetWorldCorners(a); startRT.GetWorldCorners(b);
            pos = new Vector3((a[0].x + a[3].x) / 2, (a[0].y + b[1].y) / 2, a[0].z);
            return a[0].y > b[1].y;
        }

        /// <summary>순찰 아래 끝 = 돔 그림 꼭대기(월드 Dome_Top_Y) 바로 위 · [전투 시작]은 그 위 — 화면 길이와 상관없이 돔에 붙음</summary>
        void PlaceCp() { if (cpBattle) ((RectTransform)cpBattle.transform.parent).TL(360, 10 + cardH + 18, 360, 60); }

        void PlaceOverDome()
        {
            if (!startRT || UIRoot.I == null || World.I == null) return;
            var page = (RectTransform)startRT.parent;
            if (Tables.Ci("Lobby_Btn_Bottom", 1) == 1)
            {   // 8차 수정안 "로비에서 전투 시작과 순찰 보상도 하단에 배치": 아래 탭 바로 위 (순찰 아래 · [전투 시작] 그 위)
                float yb = Tables.Cf("Lobby_Btn_Gap", 24f);
                if (Mathf.Abs(patrolRT.anchoredPosition.y - yb) < 0.01f && Mathf.Abs(patrolRT.anchoredPosition.x) < 0.01f) return;
                patrolRT.anchoredPosition = new Vector2(0, yb);
                startRT.anchoredPosition = new Vector2(0, yb + 150 + 18);
                return;
            }
            // 11-18 사령탑: 돔이 없어져 사령탑 오른쪽 하늘 가운데(Lobby_Btn_X)에 — 높이는 예전 돔 꼭대기 그대로
            // 7차: 로비에서 사령탑을 빼고 큰 지구 → 가운데(Lobby_Btn_X 0) · 지구 위 대장 카피 머리 위(Dome_Top_Y)
            var sp = World.I.cam.WorldToScreenPoint(new Vector3(Tables.Cf("Lobby_Btn_X", 0f), Tables.Cf("Dome_Top_Y", -2f), 0));
            if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(page, sp, UIRoot.I.canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : UIRoot.I.canvas.worldCamera, out var lp)) return;
            float y = lp.y - page.rect.yMin + 8;               // 페이지 아래 끝에서 잰 높이
            // 7차: 화면이 짧은 폰(16:9)에서 [적 정보]를 펼치면 스테이지 칸과 겹칠 수 있음 → 스테이지 칸 아래 끝까지만 올라감 (그땐 대장 카피 앞으로 내려옴)
            if (stageCard)
            {
                var c = new Vector3[4]; stageCard.rectTransform.GetWorldCorners(c);
                var ucam = UIRoot.I.canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : UIRoot.I.canvas.worldCamera;
                if (RectTransformUtility.ScreenPointToLocalPointInRectangle(page, RectTransformUtility.WorldToScreenPoint(ucam, c[0]), ucam, out var cb))
                    y = Mathf.Min(y, cb.y - page.rect.yMin - 20 - 150 - 18 - 150);
            }
            y = Mathf.Max(y, 20);
            float x = Mathf.Clamp(lp.x - page.rect.center.x, -page.rect.width / 2 + 310, page.rect.width / 2 - 310);
            if (Mathf.Abs(patrolRT.anchoredPosition.y - y) < 0.01f && Mathf.Abs(patrolRT.anchoredPosition.x - x) < 0.01f) return;      // 11-17: 매 프레임 같은 자리를 다시 넣지 않음 (화면이 바뀐 때만)
            patrolRT.anchoredPosition = new Vector2(x, y);
            startRT.anchoredPosition = new Vector2(x, y + 150 + 18);
        }

        /// <summary>적 그림 칸 (+ 스테이지 약점이 없을 때만 아래에 그 적의 약점 띠)</summary>
        static void EnemyTile(Transform p, EnemyRow e, float x, float size, bool weakPill)
        {
            var t = UIKit.Img(p, Art.UI("slot"), "E_" + e.id); t.rectTransform.TL(x, 0, size, size); t.raycastTarget = false;
            var ic = UIKit.Img(t.transform, Art.Enemy(e), "Icon"); ic.preserveAspect = true; ic.raycastTarget = false; ic.rectTransform.Fill(8, 12, 8, 6);
            if (!weakPill) return;
            var w = UIKit.Panel(p, "pill", "Weak"); w.color = Elem.Color(e.weak);
            w.rectTransform.TL(x + size * 0.04f, size - 12, size * 0.92f, 38);
            UIKit.Label(w.transform, Elem.Name(e.weak), 26, Art.Ink, TextAnchor.MiddleCenter, false).rectTransform.Fill(0, 3, 0, 0);
        }

        static void Arrow(Button b, bool left)
        {
            var a = UIKit.Img(b.transform, Art.Icon("play"), "Arrow"); a.raycastTarget = false;
            a.rectTransform.Fill(26, 30, 26, 22); a.rectTransform.localScale = new Vector3(left ? -1 : 1, 1, 1);
        }

        int MaxStage => Mathf.Min(Tables.Stages.Count, S.elite ? S.best : S.best + 1);
        void Move(int d)
        {
            if (S.elite && Meta.StarsOn)
            {   // 12-03 12차 #5: 엘리트에서는 별 3개 스테이지만 오감
                int n = Meta.NextEliteStage(S.stage, d);
                if (n > 0) S.stage = n;
                Refresh();
                return;
            }
            S.stage = Mathf.Clamp(S.stage + d, 1, Mathf.Max(1, MaxStage));
            Refresh();
        }

        void SetElite(bool on)
        {
            // 12차 #5: 지금 고른 스테이지를 보통에서 체력 100% (별 3개) 로 깨야 엘리트 (예전 = 보통을 한 번이라도 깨면)
            if (on && !Meta.EliteOpen(Meta.StarsOn ? S.stage : 1)) { Toast.Show(L.T("elite_locked")); return; }
            S.elite = on;
            if (on) S.stage = Mathf.Clamp(S.stage, 1, Mathf.Max(1, S.best));
            S.Save();
            Refresh();
        }
        /// <summary>엘리트인데 지금 스테이지가 안 열렸으면 가까운 열린 스테이지로 (없으면 보통으로)</summary>
        void FixEliteStage()
        {
            if (!S.elite || !Meta.StarsOn || Meta.EliteOpen(S.stage)) return;
            int n = Meta.NextEliteStage(S.stage, -1); if (n < 0) n = Meta.NextEliteStage(S.stage, 1);
            if (n > 0) S.stage = n; else S.elite = false;
        }

        public void StartBattle() => Game.TryStart(S.stage, S.elite);

        /// <summary>6차 수정안: 순찰 안내 창 — 몇 분 순찰했고 무엇을 얼마 얻는지 · [받기] = 그대로 · [광고 보고 2배] = Patrol_Ad_Mul 배</summary>
        public void PatrolPopup()
        {
            if (!Meta.CanClaimPatrol)
            {
                Toast.Show(L.F("patrol_wait", Num.Dur(Tables.C("Patrol_Min_Sec", 60) - S.PatrolSec)));
                return;
            }
            double gold = System.Math.Floor(S.PatrolGold); int sh = S.PatrolShards, mul = Tables.Ci("Patrol_Ad_Mul", 2);
            var p = Popup.Make(L.T("patrol"), 860, 800);
            var ic = UIKit.Img(p.win, Art.Icon("patrol"), "PatrolIcon"); ic.raycastTarget = false; ic.rectTransform.Place(0.5f, 1, new Vector2(0, -116), new Vector2(120, 120), new Vector2(0.5f, 1));
            p.Text(L.F("patrol_popup", Num.Dur(S.PatrolSec)), 246, 40, Art.Ink, 60);
            p.Text(L.F("patrol_max", S.PatrolMaxHours), 306, 26, Art.Soft, 40);
            void Got(float x, string icon, string amt, string name)
            {
                var t = UIKit.Tile(p.win, "slot", Color.white, Art.Icon(icon), 0.66f, "Got_" + icon); t.rectTransform.Place(0.5f, 1, new Vector2(x, -362), new Vector2(170, 170), new Vector2(0.5f, 1));
                t.gameObject.AddComponent<PopIn>();
                var a = UIKit.Label(p.win, amt, 40); a.rectTransform.Place(0.5f, 1, new Vector2(x, -540), new Vector2(320, 56), new Vector2(0.5f, 1));
                UIKit.Label(p.win, name, 26, Art.Soft, TextAnchor.MiddleCenter, false).rectTransform.Place(0.5f, 1, new Vector2(x, -592), new Vector2(320, 36), new Vector2(0.5f, 1));
            }
            Got(-160, "coin", "+" + Num.Res(gold), L.T("r_gold"));
            Got(160, "shard", "+" + sh, L.T("r_shards"));
            p.Btn("btn_orange", L.T("claim"), -200, 40, 340, () => { p.Close(); Claim(1); }, 120).name = "PatrolClaim";
            var ad = p.Btn("btn_purple", "", 200, 40, 340, () => Ads.Show(ok => { if (!ok) return; p.Close(); Claim(mul); }), 120);
            ad.name = "ClaimAd";
            var adi = UIKit.Img(ad.transform, Art.Icon("ad"), "Ad"); adi.raycastTarget = false; adi.rectTransform.Place(0, 0.5f, new Vector2(18, 6), new Vector2(64, 64), new Vector2(0, 0.5f));
            var al = UIKit.LabelOf(ad); if (al) { al.text = L.T("patrol_ad"); al.fontSize = Art.FontSize(32); al.rectTransform.Fill(84, 14, 14, 4); }
        }

        void Claim(int mul)
        {
            var (g, sh) = Meta.ClaimPatrol(mul);
            if (g > 0) { Fx.Ring(Vector2.zero, 1, Art.Gold); Toast.Show(L.F("patrol_got", $"{L.T("r_gold")} +{Num.F(g)}, {L.T("r_shards")} +{sh}") + (mul > 1 ? $" (x{mul})" : "")); }
            Refresh();
        }

        // ---------- 터렛 탭 ----------
        void BuildTurret(RectTransform page)
        {
            // 12-04 요청 사항_14 "전투력을 상단으로 배치": 목록 판 위 가운데 (목록은 그만큼 아래로)
            cpTurret = CombatPower.Badge(page, "CombatPower", 30); ((RectTransform)cpTurret.transform.parent).TL(350, 8, 380, 62);
            var list = UIKit.Panel(page, "card_white", "List"); list.rectTransform.Fill(20, 6, 20, 80);
            var c = UIKit.Scroll(list.transform, "Scroll"); c.parent.GetComponent<RectTransform>().Fill(10, 16, 10, 10);
            float y = 14, h = 118;
            {
                var r = UIKit.Rect(c, "Base"); r.TL(10, y, 1000, h);
                var tile = UIKit.Tile(r, "slot", Color.white, Art.Icon("base"), 0.8f, "Icon"); tile.rectTransform.TL(0, 4, 108, 108);
                baseLvT = UIKit.Label(r, "", 34, Art.Ink, TextAnchor.MiddleLeft, false); baseLvT.rectTransform.TL(126, 8, 500, 50);
                baseDescT = UIKit.Label(r, "", 26, Art.Soft, TextAnchor.MiddleLeft, false); baseDescT.rectTransform.TL(126, 58, 560, 44);
                baseB = UIKit.Btn(r, "btn_green", null, 30, () => UpPopup(null), "Up"); ((RectTransform)baseB.transform).TL(730, 12, 250, 96);
                baseCostT = CostLabel(baseB.transform);
                Divider(c, y + h + 3);
                y += h + 8;
            }
            foreach (var t in Tables.Turrets)
            {
                if (!t.enabled) continue;   // 11-23 오픈 스펙: 찌릿 코일까지만 보임 (Turret 표 Enabled)
                var r = UIKit.Rect(c, "Row_" + t.id); r.TL(10, y, 1000, h);
                bool open = S.Unlocked(t);
                var tile = UIKit.Tile(r, "slot", open ? Color.white : new Color(0.75f, 0.72f, 0.68f), Art.TurretIcon(t), 0.86f, "Icon"); tile.rectTransform.TL(0, 4, 108, 108);
                var tt = t; UIKit.Clickable(tile, () => TurretInfo(tt));
                Divider(c, y + h + 3);
                if (!open) { var lk = UIKit.Img(tile.transform, Art.Icon("lock"), "Lock"); lk.raycastTarget = false; lk.rectTransform.Place(1, 0, new Vector2(4, -4), new Vector2(52, 52), new Vector2(1, 0)); }
                var name = UIKit.Label(r, "", 38, open ? Art.Ink : Art.Soft, TextAnchor.MiddleLeft, false); name.rectTransform.TL(126, 4, 300, 50); UIKit.Fit(name, t.name, 38);   // 11차 #9: 34 > 38
                UIKit.ElemTag(r, t.elem, 126 + Mathf.Min(300, name.preferredWidth + 14), 8, 116, 46, 28);   // 11차 #9: 22 > 28
                if (!open)
                {
                    var why = UIKit.Label(r, L.F("unlock_at", t.unlock), 30, Art.Brown, TextAnchor.MiddleLeft, false); why.rectTransform.TL(126, 60, 600, 44);
                    y += h + 8; continue;
                }
                var lv = UIKit.Label(r, "", 30, Art.Brown, TextAnchor.MiddleLeft, false); lv.rectTransform.TL(470, 4, 220, 50);
                var bar = UIKit.Bar(r, Art.Sky, "Shards"); bar.transform.parent.GetComponent<RectTransform>().TL(126, 62, 460, 34);
                var sh = UIKit.Label(bar.transform.parent, "", 26, Color.white); sh.rectTransform.Fill(0, 2, 0, 0);
                var btn = UIKit.Btn(r, "btn_green", null, 30, () => UpPopup(t), "Up"); ((RectTransform)btn.transform).TL(730, 12, 250, 96);
                rows.Add((t.id, lv, sh, bar, btn, CostLabel(btn.transform)));
                y += h + 8;
            }
            // 11-21 콘텐츠 확장 제안서 "타워는 일단 이미지만 추가": 곧 열리는 터렛 (그림 · 해금 예정 스테이지만, 누르면 설명 토스트 · Config Turret_Soon_Show)
            if (Tables.Ci("Turret_Soon_Show", 1) == 1 && Tables.TurretSoon.Count > 0)
            {
                var head = UIKit.Label(c, L.T("turret_soon_head"), 32, Art.Purple, TextAnchor.MiddleLeft, false); head.rectTransform.TL(20, y + 6, 600, 52);
                head.name = "SoonHead";
                y += 64;
                foreach (var t in Tables.TurretSoon)
                {
                    var r = UIKit.Rect(c, "Soon_" + t.id); r.TL(10, y, 1000, h);
                    var tile = UIKit.Tile(r, "slot", new Color(0.75f, 0.72f, 0.68f), Art.TurretUI(t.id), 0.86f, "Icon"); tile.rectTransform.TL(0, 4, 108, 108);
                    var tt = t; UIKit.Clickable(tile, () => Toast.Show(tt.desc, 2.6f));
                    var lk = UIKit.Img(tile.transform, Art.Icon("lock"), "Lock"); lk.raycastTarget = false; lk.rectTransform.Place(1, 0, new Vector2(4, -4), new Vector2(52, 52), new Vector2(1, 0));
                    var name = UIKit.Label(r, t.name, 34, Art.Soft, TextAnchor.MiddleLeft, false); name.rectTransform.TL(126, 4, 330, 50);
                    UIKit.ElemTag(r, t.elem, 126 + Mathf.Min(330, name.preferredWidth + 14), 8, 116, 46, 28);   // 11차 #9: 22 > 28
                    UIKit.Label(r, L.F("turret_soon_at", t.unlock), 28, Art.Brown, TextAnchor.MiddleLeft, false).rectTransform.TL(126, 60, 700, 44);
                    Divider(c, y + h + 3);
                    y += h + 8;
                }
            }
            UIKit.SetScrollH(c, y + 10);
        }

        /// <summary>강화 창 (2차 수정안 "터렛 강화할 때 어느 능력치가 올라가는지 알려주는 팝업"): 지금 → 다음 · 비용 · [강화] (창은 그대로 → 여러 번)</summary>
        public void UpPopup(TurretRow t)
        {
            var p = Popup.Make(t != null ? t.name : L.T("base"), 860, 680, Refresh);
            void Build()
            {
                for (int i = p.win.childCount - 1; i >= 0; i--) { var ch = p.win.GetChild(i); if (ch.name.StartsWith("U_")) Destroy(ch.gameObject); }
                var root = UIKit.Rect(p.win, "U_Root"); root.Fill();
                var tile = UIKit.Tile(root, "slot", Color.white, t != null ? Art.TurretIcon(t) : Art.Icon("base"), t != null ? 0.86f : 0.7f, "Pic"); tile.rectTransform.TL(36, 116, 170, 170);
                // 4차 수정안 "레벨별 능력 정보를 보여주는 아이콘": (i) → 레벨별 표
                var inf = UIKit.Btn(root, "btn_sky", null, 26, () => LvTable(t), "U_Info"); ((RectTransform)inf.transform).TL(30, 294, 182, 76);
                var ii = UIKit.Img(inf.transform, Art.Icon("info"), "Icon"); ii.raycastTarget = false; ii.rectTransform.Place(0, 0.5f, new Vector2(8, 5), new Vector2(50, 50), new Vector2(0, 0.5f));
                UIKit.Label(inf.transform, L.T("lv_table"), 26).rectTransform.Fill(56, 12, 4, 2);
                var rows = new List<(string name, string now, string next)>();
                bool max; string costTxt; bool can;
                if (t != null)
                {
                    int lv = S.TurretLv(t.id); var a = Tables.Lv(lv); var b2 = Tables.Lv(lv + 1);
                    max = Meta.TurretMax(t.id);
                    rows.Add(("Lv", lv.ToString(), max ? "-" : (lv + 1).ToString()));
                    rows.Add((L.T("up_dmg"), $"+{a.dmgBonus * 100:0}%", max ? "-" : $"+{b2.dmgBonus * 100:0}%"));
                    rows.Add((L.T("up_cd"), $"x{1 / a.cdMul:0.00}", max ? "-" : $"x{1 / b2.cdMul:0.00}"));
                    int nx = -1; for (int k = lv + 1; k <= Tables.MaxTurretLv; k++) if (Tables.Lv(k).cdMul < a.cdMul) { nx = k; break; }
                    var c = Meta.Cost(t.id);
                    costTxt = max ? L.T("max") : $"{L.F("shards", S.shards[S.TIdx(t.id)], c.shards)}   {L.T("r_gold")} {Num.F(c.gold)}";
                    can = Meta.CanUpgradeTurret(t.id);
                    if (nx > 0 && !max) UIKit.Label(root, L.F("up_next_cd", nx), 26, Art.Purple, TextAnchor.MiddleCenter, false).rectTransform.TL(0, 420, 860, 40);
                }
                else
                {
                    int lv = S.baseLv; max = S.BaseMax;
                    double hp = S.BaseHp, atk = S.Atk;
                    rows.Add(("Lv", lv.ToString(), max ? "-" : (lv + 1).ToString()));
                    rows.Add((L.T("up_hp"), Num.Comma(hp), max ? "-" : Num.Comma(hp + Tables.C("Base_HP_Per_Lv"))));
                    rows.Add((L.T("up_atk"), Num.F(atk), max ? "-" : Num.F(atk + Tables.C("Base_Atk_Per_Lv"))));
                    costTxt = max ? L.T("max") : $"{L.T("r_gold")} {Num.F(S.BaseCost)}";
                    can = Meta.CanUpgradeBase;
                }
                for (int i = 0; i < rows.Count; i++)
                {
                    float y = 124 + i * 72;
                    var bg = UIKit.Panel(root, "card_white", "U_Row"); bg.rectTransform.TL(226, y, 600, 64);
                    UIKit.Label(bg.transform, rows[i].name, 30, Art.Ink, TextAnchor.MiddleLeft, false).rectTransform.TL(18, 4, 200, 56);
                    UIKit.Label(bg.transform, rows[i].now, 34, Art.Ink, TextAnchor.MiddleRight, false).rectTransform.TL(200, 4, 170, 56);
                    UIKit.Label(bg.transform, ">", 34, Art.Soft, TextAnchor.MiddleCenter, false).rectTransform.TL(372, 4, 50, 56);
                    UIKit.Label(bg.transform, rows[i].next, 36, Art.Green2, TextAnchor.MiddleLeft, false).rectTransform.TL(424, 4, 170, 56);
                }
                UIKit.Label(root, costTxt, 30, Art.Brown, TextAnchor.MiddleCenter, false).rectTransform.TL(0, 372, 860, 50);
                var ub = UIKit.Btn(root, can ? "btn_green" : "btn_gray", max ? L.T("max") : L.T("enhance"), 44, () =>
                {
                    bool ok = t != null ? Meta.UpgradeTurret(t.id) : Meta.UpgradeBase();
                    if (ok) { Fx.Ring(Vector2.zero, 1, Art.Gold); Build(); Refresh(); }
                }, "U_Up");
                ((RectTransform)ub.transform).Place(0.5f, 0, new Vector2(0, 40), new Vector2(420, 116), new Vector2(0.5f, 0));
                ub.transform.SetParent(root, true);
            }
            Build();
        }

        /// <summary>레벨별 능력 표 (4차 수정안): 터렛 = 레벨 · 피해 · 공격 속도 / 기지 = 레벨 · 체력 · 공격력. 지금 레벨 줄은 주황 · 그 줄로 스크롤</summary>
        public static void LvTable(TurretRow t)
        {
            var p = Popup.Make((t != null ? t.name : L.T("base")) + " " + L.T("lv_table"), 860, 1400);
            string[] head = t != null ? new[] { "Lv", L.T("up_dmg"), L.T("up_cd") } : new[] { "Lv", L.T("up_hp"), L.T("up_atk") };
            var hd = UIKit.Panel(p.win, "btn_cream", "Head"); hd.rectTransform.TL(40, 112, 780, 64);
            for (int k = 0; k < 3; k++) UIKit.Label(hd.transform, head[k], 28, Art.Ink, TextAnchor.MiddleCenter, false).rectTransform.TL(k * 260, 2, 260, 54);
            var area = UIKit.Rect(p.win, "Area"); area.Fill(40, 30, 40, 190);
            var c = UIKit.Scroll(area, "Scroll"); c.parent.GetComponent<RectTransform>().Fill();
            int cur = t != null ? SaveData.Cur.TurretLv(t.id) : SaveData.Cur.baseLv;
            int max = t != null ? Tables.MaxTurretLv : Mathf.Min(Tables.Ci("Base_Max_Lv", 300), cur + 40);
            float y = 0, curY = 0;
            for (int lv = 1; lv <= max; lv++)
            {
                string a, b;
                if (t != null) { var r = Tables.Lv(lv); a = $"+{r.dmgBonus * 100:0}%"; b = $"x{1 / r.cdMul:0.00}"; }
                else { a = Num.Comma(Tables.C("Base_HP") + Tables.C("Base_HP_Per_Lv") * (lv - 1)); b = Num.F(Tables.C("Atk_Base") + Tables.C("Base_Atk_Per_Lv") * (lv - 1)); }
                bool now = lv == cur; if (now) curY = y;
                var row = UIKit.Plain(c, now ? Art.Hex("#ffd59a") : lv % 2 == 0 ? new Color(1, 1, 1, 0.55f) : new Color(1, 1, 1, 0), "L" + lv); row.rectTransform.TL(0, y, 780, 52);
                UIKit.Label(row.transform, now ? $"Lv {lv} ({L.T("lv_now")})" : $"Lv {lv}", 26, now ? Art.Ink : Art.Soft, TextAnchor.MiddleCenter, false).rectTransform.TL(0, 0, 260, 52);
                UIKit.Label(row.transform, a, 28, Art.Ink, TextAnchor.MiddleCenter, false).rectTransform.TL(260, 0, 260, 52);
                UIKit.Label(row.transform, b, 28, Art.Ink, TextAnchor.MiddleCenter, false).rectTransform.TL(520, 0, 260, 52);
                y += 52;
            }
            UIKit.SetScrollH(c, y);
            c.anchoredPosition = new Vector2(0, Mathf.Max(0, curY - 300));
        }

        static void Divider(Transform c, float y)
        {
            var d = UIKit.Plain(c, new Color(0.23f, 0.16f, 0.11f, 0.18f), "Divider"); d.rectTransform.TL(20, y, 980, 3);
        }

        /// <summary>터렛 설명 창 (11-16 저녁 "터렛 그림을 누르면 어떤 방식으로 공격하는지") —
        /// 요청 사항_05 "칸으로 나누기 · 설명을 그림 아래로": 위 = 그림 · 이름 · 속성 · Lv / 아래 = [능력] [설명] [돌파] 칸</summary>
        public static void TurretInfo(TurretRow t)
        {
            var lines = new List<string>();
            foreach (var c in Tables.Cards)
                if (c.turret == t.id && c.kind == "break") lines.Add($"{L.T("kind_break")} {c.line}: {c.name} - {c.desc}");
            var p = Popup.Make(t.name, 880, 300 + 132 + 182 + (lines.Count > 0 ? 172 : 0) + 150 + 60);   // 11차 #9: 글자가 커져 +60   // 칸 수에 맞춘 높이
            var tile = UIKit.Tile(p.win, "slot", Color.white, Art.TurretIcon(t), 0.86f, "Pic"); tile.rectTransform.TL(40, 112, 170, 170);
            var nm = UIKit.Label(p.win, t.name, 44, Art.Ink, TextAnchor.MiddleLeft, false); nm.rectTransform.TL(236, 120, 600, 60);
            UIKit.ElemTag(p.win, t.elem, 236, 192, 122, 50, 26);
            bool open = SaveData.Cur.Unlocked(t);
            var lv = UIKit.Label(p.win, open ? L.F("lv", SaveData.Cur.TurretLv(t.id)) : L.F("unlock_at", t.unlock), 28, open ? Art.Brown : Art.Red, TextAnchor.MiddleLeft, false);
            lv.rectTransform.TL(374, 192, 460, 50);
            float y = 300;
            Section(p.win, ref y, L.T("ti_stat"), t.kind == "field" ? L.F("tinfo_stat_field", Num.F(t.rate), t.cd) : t.kind == "prism" ? L.F("tinfo_stat_prism", Num.F(t.rate), t.cd) : L.F("tinfo_stat", Num.F(t.rate + t.rate2), t.cd, t.range), Art.Ink, 28, 70);
            Section(p.win, ref y, L.T("ti_desc"), string.IsNullOrEmpty(t.info) ? t.desc : t.info, Art.Ink, 32, 140);
            if (lines.Count > 0) Section(p.win, ref y, L.T("ti_break"), string.Join("\n", lines), Art.Hex("#6a4fa8"), 30, 130);
            p.Btn("btn_green", L.T("ok"), 0, 36, 320, p.Close, 96);
        }

        /// <summary>정보 칸: 왼쪽 위 작은 제목 띠 + 흰 칸 안의 글</summary>
        static void Section(RectTransform w, ref float y, string title, string body, Color col, int size, float h)
        {
            var box = UIKit.Panel(w, "card_white", "Sec_" + title); box.rectTransform.TL(36, y + 18, 808, h + 30);
            var tg = UIKit.Panel(w, "badge", "SecTag"); tg.color = Art.Hex("#ffd59a"); tg.rectTransform.TL(56, y, 150, 42);   // 12-04 요청 사항_14 "타원을 직사각형 모양으로" (pill > badge)
            UIKit.Label(tg.transform, title, 28, Art.Ink, TextAnchor.MiddleCenter, false).rectTransform.Fill(0, 3, 0, 0);
            var t = UIKit.Label(box.transform, body, size, col, TextAnchor.MiddleLeft, false); t.horizontalOverflow = HorizontalWrapMode.Wrap;
            t.resizeTextForBestFit = true; t.resizeTextMaxSize = size; t.resizeTextMinSize = Mathf.RoundToInt(size * UIKit.MinFit); t.verticalOverflow = VerticalWrapMode.Truncate;
            t.rectTransform.Fill(22, 8, 22, 22);
            y += h + 62;
        }

        Text CostLabel(Transform b)
        {
            var c = UIKit.Img(b, Art.Icon("coin"), "Coin"); c.rectTransform.Place(0, 0.5f, new Vector2(16, 6), new Vector2(54, 54), new Vector2(0, 0.5f));
            var t = UIKit.Label(b, "", 32); t.rectTransform.Fill(70, 14, 10, 4);
            return t;
        }

        // ---------- 갱신 ----------
        float tick;
        void Update()
        {
            tick -= Time.unscaledDeltaTime;
            if (tick <= 0) { tick = 1f; RefreshTop(); if (patrolT) RefreshPatrol(); }
            if (startRT) PlaceOverDome();
        }

        void RefreshTop()
        {
            // 6차 수정안: 금화 · 다이아는 100만부터 K (Num.Res) · 칸보다 길면 글자를 줄여 칸 안에 (UIKit.Fit)
            UIKit.Fit(goldT, Num.Res(S.gold), 40);
            UIKit.Fit(diaT, Num.Res(S.dia), 38);
            int st = Meta.Stamina;
            stamT.text = $"{st}/{Meta.StaminaMax}";
            long nx = Meta.StaminaNext;
            stamNext.text = nx > 0 ? L.F("stamina_next", $"{nx / 60}:{nx % 60:00}") : "";
            missionDot.enabled = Meta.MissionReadyCount > 0 || Meta.AttendReady;
            gearDot.enabled = GearTab.HasNews;
            if (costT) costT.text = Meta.StaminaCost(S.elite).ToString();
        }

        void RefreshPatrol()
        {
            patrolT.text = L.F("patrol_desc", Num.Dur(S.PatrolSec), S.PatrolMaxHours);
            bool can = Meta.CanClaimPatrol;
            UIKit.SetKind(patrolB, can ? "btn_orange" : "btn_gray");
            patrolDot.enabled = can;
        }

        public void Refresh()
        {
            RefreshTop();
            if (stageT)
            {
                if (S.elite && !Meta.AnyEliteOpen) S.elite = false;
                S.stage = Mathf.Clamp(S.stage, 1, Mathf.Max(1, MaxStage));
                FixEliteStage();
                var st = Tables.Stage(S.stage);
                stageT.text = L.F("stage_n", S.stage) + (S.elite ? "  " + L.T("elite_mode") : "") + "   " + (S.elite ? L.F("best", S.eliteBest) : L.F("best", S.best));
                stageT.color = S.elite ? Art.Purple : Art.Brown;
                UIKit.Fit(stageName, st.name, 52);
                bool canPrev = S.stage > 1, canNext = S.stage < MaxStage;
                if (S.elite && Meta.StarsOn) { canPrev = Meta.NextEliteStage(S.stage, -1) > 0; canNext = Meta.NextEliteStage(S.stage, 1) > 0; }
                RefreshStars();
                prevB.interactable = canPrev; UIKit.SetKind(prevB, canPrev ? "btn_orange" : "btn_gray");
                nextB.interactable = canNext; UIKit.SetKind(nextB, canNext ? "btn_orange" : "btn_gray");
                bool eo = Meta.EliteOpen(Meta.StarsOn ? S.stage : 1);
                UIKit.SetKind(normalB, S.elite ? "btn_cream" : "btn_green");
                UIKit.SetKind(eliteB, !eo ? "btn_gray" : S.elite ? "btn_purple" : "btn_cream");
                UIKit.SetKind(startB, S.elite ? "btn_purple" : "btn_green");
                costT.text = Meta.StaminaCost(S.elite).ToString();
                RefreshPatrol();
                CombatPower.SetBadge(cpBattle, S);
            }
            CombatPower.SetBadge(cpTurret, S);
            if (baseLvT)
            {
                baseLvT.text = $"{L.T("base")} Lv {S.baseLv}";
                baseDescT.text = L.F("base_hp", Num.Comma(S.BaseHp)) + ", " + L.F("base_atk", Num.F(S.Atk));
                baseCostT.text = S.BaseMax ? L.T("max") : Num.F(S.BaseCost);
                UIKit.SetKind(baseB, Meta.CanUpgradeBase ? "btn_green" : "btn_gray");
                foreach (var (id, lv, sh, bar, btn, cost) in rows)
                {
                    int i = S.TIdx(id);
                    lv.text = L.F("lv", S.tLv[i]);
                    var c = Meta.Cost(id);
                    bool max = Meta.TurretMax(id);
                    sh.text = max ? L.T("max") : L.F("shards", S.shards[i], c.shards);
                    UIKit.SetBar(bar, max ? 1 : c.shards <= 0 ? 1 : (float)S.shards[i] / c.shards);
                    cost.text = max ? L.T("max") : Num.F(c.gold);
                    UIKit.SetKind(btn, Meta.CanUpgradeTurret(id) ? "btn_green" : "btn_gray");
                }
            }
            if (gearTab) gearTab.Refresh();
            if (missionTab) missionTab.Refresh();
            if (challengeTab) challengeTab.Refresh();
            if (shopTab) shopTab.Refresh();
        }

        // ---------- 스태미나 창 ----------
        public static void ShowStamina() => ShowStamina(false);
        public static void ShowStamina(bool lack)
        {
            var p = Popup.Make(L.T("stamina"), 820, 640);
            var ic = UIKit.Img(p.win, Art.Icon("energy"), "Icon"); ic.rectTransform.Place(0.5f, 1, new Vector2(0, -126), new Vector2(130, 130), new Vector2(0.5f, 1));
            p.Text(lack ? L.T("stamina_lack") : $"{Meta.Stamina}/{Meta.StaminaMax}", 270, 44, lack ? Art.Red : Art.Ink, 60);
            long nx = Meta.StaminaNext;
            p.Text(nx > 0 ? L.F("stamina_next", $"{nx / 60}:{nx % 60:00}") : L.T("stamina_full"), 334, 30, Art.Soft);
            int left = Meta.StaminaAdLeft;
            var b = p.Btn(left > 0 ? "btn_orange" : "btn_gray", null, 0, 120, 560, () =>
            {
                if (Meta.StaminaAdLeft <= 0) return;
                Ads.Show(ok => { if (ok) { Meta.StaminaAd(); p.Close(); Toast.Show($"{L.T("r_stamina")} +{Tables.Ci("Stamina_Ad", 20)}"); Game.Lobby?.Refresh(); } });
            }, 120);
            var ad = UIKit.Img(b.transform, Art.Icon("ad"), "Ad"); ad.rectTransform.Place(0, 0.5f, new Vector2(26, 6), new Vector2(76, 76), new Vector2(0, 0.5f));
            UIKit.Label(b.transform, L.F("stamina_ad", Tables.Ci("Stamina_Ad", 20)), 40).rectTransform.Fill(100, 14, 10, 4);
            p.Text(L.F("stamina_ad_left", left, Tables.Ci("Stamina_Ad_Per_Day", 3)) + (Ads.DraftNote ? "  " + L.T("refresh_draft") : ""), 548, 26, Art.Soft);
        }

        // ---------- 들어올 때 한 번씩: 출석 → 새 터렛 → 도움말 ----------
        string attendMsg;
        void Intro()
        {
            if (NoIntro || Popup.Open != null || Game.Lobby != this || this == null) return;
            if (Meta.AttendReady && Tables.Attend.Count > 0)
            {
                if (Tables.Ci("Attend_Auto", 1) != 1) { MissionTab.ShowAttend(Intro); return; }
                var got = Meta.AttendClaim();   // 4차 수정안 "출석 보상 획득은 토스트 메시지로"
                if (got != null) attendMsg = L.F("attend_toast", (S.attendN - 1) % Meta.AttendDays + 1, got);
            }
            // 12-01 기간 상품(다이아 패스 · 방위 특권)의 오늘 몫 — 출석처럼 자동으로 받고 토스트 (출석과 겹치면 두 줄)
            var pass = Store.ClaimPasses();
            string msg = attendMsg; attendMsg = null;
            if (pass != null) { Audio.Play(Audio.Sfx.Coin); msg = (msg != null ? msg + "\n" : "") + L.F("pass_toast", pass); }
            if (msg != null) { Toast.Show(msg, pass != null ? 3.2f : 2.6f); Refresh(); }
            var nt = Meta.NewUnlock();
            if (nt != null) { Meta.Seen("t:" + nt.id); ShowUnlock(nt, Intro); return; }
            var fl = Store.ClaimFreeLook(out bool flm);     // 12-01 무료 외형
            if (fl != null) { ShowFreeLook(fl, flm, Intro); return; }
            Hints();
        }

        static void ShowUnlock(TurretRow t, System.Action next)
        {
            var p = Popup.Make(L.T("unlocked"), 820, 760, next);
            var tile = UIKit.Tile(p.win, "slot", Color.white, Art.TurretIcon(t), 0.86f, "Pic"); tile.rectTransform.Place(0.5f, 1, new Vector2(0, -130), new Vector2(280, 280), new Vector2(0.5f, 1));
            tile.gameObject.AddComponent<PopIn>();
            p.Text(t.name, 430, 52, Art.Ink, 70);
            p.Text($"{Elem.Name(t.elem)}, {t.desc.Replace(" · ", ", ")}", 500, 30, Art.Soft, 50);
            p.Btn("btn_green", L.T("ok"), 0, 50, 360, p.Close);
        }

        /// <summary>12-01 무료 외형을 받은 창: 그 모습 · 이름 · [착용] / [나중에]</summary>
        static void ShowFreeLook(LookRow r, bool mount, System.Action next)
        {
            Audio.Play(Audio.Sfx.Merge);
            var p = Popup.Make(L.T(mount ? "free_got_mount" : "free_got_costume"), 820, 800, next);
            var tile = UIKit.Tile(p.win, "slot", Color.white, null, 0.9f, "Pic"); tile.rectTransform.Place(0.5f, 1, new Vector2(0, -130), new Vector2(420, 320), new Vector2(0.5f, 1));
            var icon = tile.transform.Find("Icon"); if (icon) icon.gameObject.SetActive(false);
            var lv = LookView.Build(tile.transform, mount ? S.costume : r.id, mount ? r.id : "none", new Vector2(380, 280), 0.95f, "Look", true);
            lv.anchorMin = lv.anchorMax = new Vector2(0.5f, 0.5f); lv.anchoredPosition = Vector2.zero;
            tile.gameObject.AddComponent<PopIn>();
            p.Text(r.name, 466, 50, Art.Ink, 66);
            p.Text(L.F("free_why_" + r.free, r.freeN), 534, 30, Art.Soft, 46);
            p.Btn("btn_cream", L.T("later"), -190, 46, 340, p.Close, 110).name = "FreeLater";
            p.Btn("btn_green", L.T("equip"), 190, 46, 340, () => { Store.WearLook(r, mount); p.Close(); }, 110).name = "FreeWear";
        }

        /// <summary>로비 도움말 (튜토리얼): 하나만, 처음 한 번씩</summary>
        void Hints()
        {
            if (S.runs >= 1 && Tutorial.Want("t_turret")) { Tutorial.Show("t_turret", L.T("tut_turret"), TabPos(1)); return; }
            if (S.gear.Count > 0 && Tutorial.Want("t_gear")) { Tutorial.Show("t_gear", L.T("tut_gear"), TabPos(2)); return; }
            if (Meta.AnyEliteOpen && Tutorial.Want("t_elite") && eliteB) { Tutorial.Show("t_elite", L.T("tut_elite"), (RectTransform)eliteB.transform); return; }
        }

        RectTransform TabPos(int i) => tabBtns[i].bg.rectTransform;
    }
}
