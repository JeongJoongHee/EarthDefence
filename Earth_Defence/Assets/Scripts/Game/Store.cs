using System;
using System.Collections.Generic;
using UnityEngine;

namespace EarthDef
{
    /// <summary>
    /// 3차 규칙: 다이아 · 상점(상자 · 스태미나 · 골드 · 무료/광고 상자) · 기지 외형 · 터렛 스킨 · 결제 [초안] · 구글 계정/클라우드 [초안] · 도전 입장.
    /// [초안] = 외부 연동(결제 · 광고 · 구글 로그인)을 붙이기 전 가짜 흐름 — 에디터는 바로 성공, 폰은 결제를 꺼 둠 (출시 단계에서 실제 연동).
    /// </summary>
    public static class Store
    {
        static SaveData S => SaveData.Cur;

        // ---------- 다이아 ----------
        public static bool Pay(int dia) { if (S.dia < dia) return false; S.dia -= dia; S.Save(); return true; }

        // ---------- 상점 ----------
        public static int Left(ShopItemRow it) => it.perDay <= 0 ? 99 : it.perDay - S.Daily("shop:" + it.id);
        public static bool CanBuy(ShopItemRow it) => Left(it) > 0 && S.dia >= it.costDia;

        /// <summary>상점 물건 사기 → 받은 것 글자 목록 (못 사면 null)</summary>
        public static List<GotItem> Buy(ShopItemRow it, System.Random rnd = null)
        {
            if (!CanBuy(it)) return null;
            if (it.kind == "ad_box" && !Ads.Draft) { }   // 광고는 부른 쪽에서 (Ads.Show) 성공한 뒤에 Buy
            S.dia -= it.costDia;
            if (it.perDay > 0) S.DailyAdd("shop:" + it.id);
            rnd ??= new System.Random(Environment.TickCount);
            var got = new List<GotItem>();
            int n = Mathf.Max(1, (int)it.value);
            SaveData.BeginBatch();      // 10+1 상자: 가방이 넘쳐 분해될 때마다 저장하던 것을 한 번으로
            try { Give(it, n, rnd, got); } finally { SaveData.EndBatch(); }
            Audio.Play(Audio.Sfx.Merge);
            S.Save();
            return got;
        }

        static void Give(ShopItemRow it, int n, System.Random rnd, List<GotItem> got)
        {
            switch (it.kind)
            {
                case "gear_box": case "chip_box": GiveOne(it.kind, n, null, rnd, got); break;
                case "free_box":
                case "ad_box":
                    for (int i = 0; i < n; i++)
                    {
                        int g = Gear.DropGrade(Mathf.Max(1, S.best), false, rnd);   // 6차: 무료 · 광고 상자도 상자 최대까지 (11-22: 장비 · 회로 따로)
                        if (rnd.NextDouble() < 0.5) { var x = Gear.NewGear(Mathf.Min(BoxMaxFor(true), g), null, rnd); got.Add(GotItem.Of(x)); }
                        else { var c = Gear.NewChip(Mathf.Min(BoxMaxFor(false), g), null, rnd); got.Add(GotItem.Of(c)); }
                    }
                    break;
                case "stamina": GiveOne("stamina", it.value, null, rnd, got); break;
                // 요청 사항_05: 강화 재료(부품) 상자 · 터렛 조각 상자 (다이아 · 하루 10번)
                case "parts_box": GiveOne("parts", it.value, null, rnd, got); break;
                case "shard_box": GiveOne("shards", it.value, null, rnd, got); break;
                case "gold": GiveOne("gold_h", it.value, null, rnd, got); break;
            }
        }

        /// <summary>보상 한 칸 주기 (상점 물건 · 원화 상품 묶음이 같이 씀). kind = gear_box · chip_box · gear_grade(arg 부위) · dia · stamina · parts · shards · gold_h(순찰 몇 시간치)</summary>
        static void GiveOne(string kind, double v, string arg, System.Random rnd, List<GotItem> got)
        {
            int n = Mathf.Max(1, (int)v);
            switch (kind)
            {
                case "gear_box": for (int i = 0; i < n; i++) { var g = Gear.NewGear(PityGrade(ref S.pityGear, rnd, true), null, rnd); got.Add(GotItem.Of(g)); } break;
                case "chip_box": for (int i = 0; i < n; i++) { var c = Gear.NewChip(PityGrade(ref S.chipPity, rnd, false), null, rnd); got.Add(GotItem.Of(c)); } break;
                case "gear_grade": { var g = Gear.NewGear(n, arg, rnd); got.Add(GotItem.Of(g)); break; }
                case "dia": S.dia += v; got.Add(GotItem.Res("diamond", $"{L.T("dia")} +{Num.Comma(v)}")); break;
                case "stamina": Meta.AddStamina((int)v); got.Add(GotItem.Res("energy", $"{L.T("r_stamina")} +{v:0}")); break;
                case "parts": S.parts += v; got.Add(GotItem.Res("parts", $"{L.T("r_parts")} +{v:0}")); break;
                case "shards":
                {
                    var open = Tables.Turrets.FindAll(t => S.Unlocked(t));
                    var cnt = new Dictionary<string, int>();
                    for (int i = 0; i < (int)v; i++) { var t = open[rnd.Next(open.Count)]; S.shards[S.TIdx(t.id)]++; cnt[t.id] = cnt.TryGetValue(t.id, out var k) ? k + 1 : 1; }
                    foreach (var kv in cnt) got.Add(new GotItem { name = $"{Tables.TurretById[kv.Key].name} {L.T("r_shards")} +{kv.Value}", icon = "shard", turret = kv.Key });
                    break;
                }
                case "gold_h":
                {
                    double g = Math.Floor(v * S.PatrolGoldHour);     // 밸런스 2차: 순찰과 같은 식 (예전엔 스테이지 곱 성장이 빠져 후반에 아주 작았음)
                    S.gold += g; got.Add(GotItem.Res("coin", $"{L.T("r_gold")} +{Num.F(g)}")); break;
                }
                default: Debug.LogError("모르는 보상: " + kind); break;
            }
        }

        /// <summary>상자 등급 (Shop.xlsx Box_Rate 확률 그대로 — 화면 [확률] 과 같음)</summary>
        public static int BoxGrade(System.Random rnd, bool gear = true)
        {
            int max = BoxMaxFor(gear);
            double sum = 0; foreach (var (g, r) in Tables.BoxRates) if (g <= max) sum += r;
            double x = rnd.NextDouble() * sum;
            foreach (var (g, r) in Tables.BoxRates) { if (g > max) continue; x -= r; if (x < 0) return g; }
            return 1;
        }

        // 6차 수정안 "상자 뽑기는 전설까지 (신화부터는 합성으로만) · 55뽑이면 전설 100% (천장) — 못 뽑으면 쌓이고 전설을 뽑으면 처음부터"
        /// <summary>장비 상자에서 나오는 가장 높은 등급 (Config Box_Grade_Max 5 = 전설)</summary>
        public static int BoxMax => BoxMaxFor(true);
        /// <summary>11-22 오픈 스펙: 상자 · 전투 드롭 · 보상 최대 등급 — 장비 Box_Grade_Max 5(전설) · 회로 Chip_Box_Grade_Max 4(영웅), 그 위 한 등급은 합성으로만. 보이는 상한(Gear/Chip_Grade_Top)을 넘지 않음</summary>
        public static int BoxMaxFor(bool gear) => gear
            ? Mathf.Clamp(Tables.Ci("Box_Grade_Max", 5), 1, Tables.GearTop)
            : Mathf.Clamp(Tables.Ci("Chip_Box_Grade_Max", Tables.Ci("Box_Grade_Max", 5)), 1, Tables.ChipTop);
        /// <summary>천장 등급 = 전설(5) — 상한이 더 낮으면 상한 (11-22: 회로 상자는 영웅)</summary>
        public static int PityTarget => PityTargetFor(true);
        public static int PityTargetFor(bool gear) => Mathf.Min(5, BoxMaxFor(gear));
        public static int PityN => Tables.Ci("Box_Pity", 55);
        /// <summary>상자 줄에 보이는 "OO 확정까지 N번"</summary>
        public static string PityText(string kind) => L.F("pity_left", PityLeft(kind), Tables.Grade(PityTargetFor(kind != "chip_box")).name);
        /// <summary>이 상자 종류로 전설 확정까지 남은 횟수 (이번 회 포함: 1 = 다음 번이 확정)</summary>
        public static int PityLeft(string kind) => Mathf.Max(1, PityN - (kind == "chip_box" ? S.chipPity : S.pityGear));
        /// <summary>한 번 뽑기: 횟수를 하나 쌓고, 천장에 닿으면 전설 · 전설 이상이 나오면 셈을 처음부터 (10+1 은 11번으로 셈)</summary>
        public static int PityGrade(ref int cnt, System.Random rnd, bool gear = true)
        {
            int g = BoxGrade(rnd, gear), top = PityTargetFor(gear);
            cnt++;
            if (PityN > 0 && cnt >= PityN && g < top) g = top;
            if (g >= top) cnt = 0;
            return g;
        }

        // 월 1회 상품 (6차: 다이아 폭탄 패키지) — 세이브 칸을 새로 만들지 않고 iapOnce 에 "month:상품:연월"
        static DateTime LocalNow => DateTimeOffset.FromUnixTimeSeconds(SaveData.Clock).ToLocalTime().DateTime;
        static string MonthKey(ProductRow p) => "month:" + p.id + ":" + LocalNow.ToString("yyyyMM");
        public static bool MonthDone(ProductRow p) => p.limit == "month" && S.iapOnce.Contains(MonthKey(p));

        // 12-01 구매 제한 — 새 세이브 칸 없이 iapOnce 에: once:<id> · week:<id>:<연도주>:<횟수> (주 = 월요일부터) · month:<id>:<연월>
        static string OnceKey(ProductRow p) => "once:" + p.id;
        static string WeekPre(ProductRow p) => "week:" + p.id + ":";
        static string WeekNow { get { var d = LocalNow; return System.Globalization.ISOWeek.GetYear(d).ToString("0000") + System.Globalization.ISOWeek.GetWeekOfYear(d).ToString("00") + ":"; } }
        static string FindKey(string pre) { if (S != null) foreach (var k in S.iapOnce) if (k.StartsWith(pre, StringComparison.Ordinal)) return k; return null; }
        /// <summary>이번 주에 산 횟수</summary>
        public static int WeekCount(ProductRow p)
        {
            string pre = WeekPre(p) + WeekNow, k = FindKey(pre);
            return k != null && int.TryParse(k.Substring(pre.Length), out var n) ? n : 0;
        }
        /// <summary>제한까지 다 샀는지 (광고 제거는 Iap.Owned)</summary>
        public static bool SoldOut(ProductRow p) => p != null && p.limit switch
        {
            "once" => S.iapOnce.Contains(OnceKey(p)),
            "week" => WeekCount(p) >= p.limitN,
            "month" => MonthDone(p),
            _ => false,
        };
        public static string SoldOutText(ProductRow p) => L.T(p.limit switch { "once" => "limit_once_done", "week" => "limit_week_done", _ => "month_done" });
        /// <summary>샀다고 적기 — 결제가 이미 끝났으면(돈을 냈으면) 횟수가 넘어도 주고 적음</summary>
        static void CountLimit(ProductRow p)
        {
            switch (p.limit)
            {
                case "once": if (!S.iapOnce.Contains(OnceKey(p))) S.iapOnce.Add(OnceKey(p)); break;
                case "month": if (!S.iapOnce.Contains(MonthKey(p))) S.iapOnce.Add(MonthKey(p)); break;
                case "week":
                {
                    int n = WeekCount(p) + 1; string pre = WeekPre(p);
                    S.iapOnce.RemoveAll(k => k.StartsWith(pre, StringComparison.Ordinal));   // 지난 주 기록은 지움
                    S.iapOnce.Add(pre + WeekNow + n); break;
                }
            }
        }

        // ---------- 12-01 기간 상품 (월간 다이아 패스 · 방위 특권 카드): pass:<id>:<끝나는 시각> · passday:<id>:<마지막으로 받은 날> ----------
        static string PassPre(ProductRow p) => p.kind == "boost" ? BoostKey : "pass:" + p.id + ":";
        public static long PassUntil(ProductRow p) { string pre = PassPre(p), k = FindKey(pre); return k != null && long.TryParse(k.Substring(pre.Length), out var t) ? t : 0; }
        public static bool PassOn(ProductRow p) => SaveData.Clock < PassUntil(p);
        public static int PassDaysLeft(ProductRow p) => (int)Math.Ceiling(Math.Max(0, PassUntil(p) - SaveData.Clock) / 86400.0);
        /// <summary>남은 기간이 있으면 이어 붙임</summary>
        static void ExtendPass(ProductRow p, int days)
        {
            long until = Math.Max(SaveData.Clock, PassUntil(p)) + (long)days * 86400; string pre = PassPre(p);
            S.iapOnce.RemoveAll(k => k.StartsWith(pre, StringComparison.Ordinal)); S.iapOnce.Add(pre + until);
        }
        static int PassLastDay(ProductRow p) { string pre = "passday:" + p.id + ":", k = FindKey(pre); return k != null && int.TryParse(k.Substring(pre.Length), out var d) ? d : -1; }
        /// <summary>오늘 몫이 남았는지. 산 날부터 30번째 날까지 딱 30번 (끝나는 시각이 든 날은 안 줌) · 기기 시계를 뒤로 돌려 또 받지 못하게 앞으로 간 날만</summary>
        public static bool PassDue(ProductRow p) => p.daily.Count > 0 && SaveData.Today < SaveData.DayOf(PassUntil(p)) && SaveData.Today > PassLastDay(p);
        /// <summary>매일 보상 받기 (로비에 올 때 자동 · 산 순간엔 only 로 그 상품만) → 받은 것 글자 ("다이아 +200, 조각 +5"), 없으면 null</summary>
        public static string ClaimPasses(ProductRow only = null, List<GotItem> got = null, System.Random rnd = null)
        {
            rnd ??= new System.Random(Environment.TickCount); got ??= new List<GotItem>();
            var sum = new List<(string kind, double v)>();
            SaveData.BeginBatch();
            try
            {
                foreach (var p in Tables.Products)
                {
                    if (only != null && p != only) continue;
                    if (!PassDue(p)) continue;
                    string pre = "passday:" + p.id + ":";
                    S.iapOnce.RemoveAll(k => k.StartsWith(pre, StringComparison.Ordinal)); S.iapOnce.Add(pre + SaveData.Today);
                    foreach (var r in p.daily)
                    {
                        GiveOne(r.kind, r.v, r.arg, rnd, got);
                        int i = sum.FindIndex(x => x.kind == r.kind); if (i < 0) sum.Add((r.kind, r.v)); else sum[i] = (r.kind, sum[i].v + r.v);
                    }
                    S.Save();
                }
            }
            finally { SaveData.EndBatch(); }
            if (sum.Count == 0) return null;
            var txt = new List<string>(); foreach (var (k, v) in sum) txt.Add($"{RewardName(k)} +{Num.Comma(v)}");
            return string.Join(", ", txt);
        }
        static string RewardName(string kind) => kind == "dia" ? L.T("dia") : L.T("r_" + kind);
        /// <summary>방금 원화 상품으로 받은 것 (획득 창)</summary>
        public static readonly List<GotItem> LastGot = new();

        // ---------- 결제 [초안] ----------
        /// <summary>에디터 가짜 결제가 되는지 (폰은 Iap.CanSell — 라이선스 키 · 상품이 갖춰져야 켜짐)</summary>
        public static bool IapReady => Application.isEditor;
        public static bool FirstDouble(ProductRow p) => p.firstDouble && !S.iapOnce.Contains("first2x:" + p.id);
        /// <summary>광고 제거 (요청 사항_05) — 세이브 판 번호를 안 올리려고 iapOnce 목록에 "noads" 로 기록</summary>
        public static bool NoAds => S != null && S.iapOnce.Contains("noads");
        // 골드 부스터 (밸런스 3차): 산 날부터 Gold_Boost_Days 일 동안 판 골드 x Gold_Boost_Mul. 세이브 칸을 새로 만들지 않고 iapOnce 에 "goldboost:끝나는 시각"
        const string BoostKey = "goldboost:";
        public static long GoldBoostUntil
        {
            get { if (S == null) return 0; foreach (var k in S.iapOnce) if (k.StartsWith(BoostKey) && long.TryParse(k.Substring(BoostKey.Length), out var t)) return t; return 0; }
        }
        public static bool GoldBoostOn => SaveData.Clock < GoldBoostUntil;
        public static int GoldBoostDaysLeft => (int)Math.Ceiling(Math.Max(0, GoldBoostUntil - SaveData.Clock) / 86400.0);

        /// <summary>에디터 가짜 결제 (예전 시험이 부름) — 실제 결제는 Iap.Buy → Grant</summary>
        public static int Purchase(ProductRow p) => IapReady ? Grant(p) : 0;

        /// <summary>11-21 결제한 상품 주기 (Iap 가 서명 확인 뒤 부름 · 에디터 가짜 결제도). 받은 다이아 수 (광고 제거 · 기간 상품은 1, 이미 가진 광고 제거면 0)
        /// 12-01: 받은 것 하나하나는 LastGot · 묶음 보상 Rewards · 구매 제한 Limit · 기간 상품은 오늘 몫까지 바로 줌</summary>
        public static int Grant(ProductRow p, bool restore = false)
        {
            LastGot.Clear();
            var rnd = new System.Random(Environment.TickCount);
            int n;
            SaveData.BeginBatch();
            try
            {
                switch (p.kind)
                {
                    case "noads":
                        if (NoAds) return 0;
                        S.iapOnce.Add("noads"); n = 1;
                        LastGot.Add(GotItem.Res("ad", p.name));
                        if (!restore) GiveAll(p, rnd);   // 다시 설치해 되살릴 땐 다이아를 또 주지 않음
                        break;
                    case "boost":
                    case "pass":
                        ExtendPass(p, p.kind == "boost" ? Tables.Ci("Gold_Boost_Days", 30) : p.limitN); n = 1;
                        GiveAll(p, rnd);
                        ClaimPasses(p, LastGot, rnd);
                        break;
                    case "dia":
                        n = p.dia * (FirstDouble(p) ? 2 : 1);
                        if (FirstDouble(p)) S.iapOnce.Add("first2x:" + p.id);
                        S.dia += n; LastGot.Add(GotItem.Res("diamond", $"{L.T("dia")} +{Num.Comma(n)}"));
                        break;
                    default:    // pack · monthly
                        n = Mathf.Max(1, p.dia);
                        CountLimit(p);
                        GiveAll(p, rnd);
                        break;
                }
                S.Save();
            }
            finally { SaveData.EndBatch(); }
            Audio.Play(Audio.Sfx.Coin);
            return n;
        }
        static void GiveAll(ProductRow p, System.Random rnd) { foreach (var r in p.rewards) GiveOne(r.kind, r.v, r.arg, rnd, LastGot); }

        // ---------- 기지 외형 ----------
        public static FrameRow Frame => Tables.Frame(S.frame);
        public static int FrameStar => S.FrameStar(S.frame);
        public static bool BuyFrame(FrameRow f)
        {
            if (S.FrameStar(f.id) > 0 || !Pay(f.price)) return false;
            S.SetFrameStar(f.id, 1); S.Save(); Audio.Play(Audio.Sfx.Upgrade); return true;
        }
        public static double FrameUpGold(string id) => Tables.C("Frame_Up_Gold", 20000) * Math.Pow(3, Mathf.Max(0, S.FrameStar(id) - 1));
        public static bool CanUpFrame(string id) => id != "basic" && S.FrameStar(id) is > 0 and < 5 && S.gold >= FrameUpGold(id);
        public static bool UpFrame(string id)
        {
            if (!CanUpFrame(id)) return false;
            S.gold -= FrameUpGold(id); S.SetFrameStar(id, S.FrameStar(id) + 1); S.Save(); Audio.Play(Audio.Sfx.Upgrade); return true;
        }
        public static void EquipFrame(string id) { if (S.FrameStar(id) <= 0) return; S.frame = id; S.Save(); World.I?.SetFrame(Tables.Frame(id)); }

        // ---------- 11-20 코스튬 · 탈것 (산 것은 바로 착용) ----------
        public static bool Owns(LookRow r, bool mount) => mount ? S.HasMount(r.id) : S.HasCostume(r.id);
        /// <summary>11-22 오픈 스펙: 외형 목록에 보일지 — 숨긴 것(Enabled 0)은 안 보임, 단 이미 가진 것은 보임(산 것을 잃지 않게)</summary>
        public static bool ShowLook(LookRow r, bool mount) => r.enabled || Owns(r, mount) || Wearing(r, mount);
        public static bool ShowFrame(FrameRow f) => f.enabled || S.FrameStar(f.id) > 0 || S.frame == f.id;
        public static bool Wearing(LookRow r, bool mount) => (mount ? S.mount : S.costume) == r.id;
        public static bool BuyLook(LookRow r, bool mount)
        {
            if (Owns(r, mount) || r.free != "" || !Pay(r.price)) return false;
            (mount ? S.mounts : S.costumes).Add(r.id);
            WearLook(r, mount);
            Audio.Play(Audio.Sfx.Merge); return true;
        }
        // ---------- 12-01 무료 외형 (노란 우비 = 출석 7번 · 무당벌레 = 스테이지 10) ----------
        static int FreeNow(LookRow r) => r.free == "attend" ? S.attendN : r.free == "stage" ? S.best : 0;
        /// <summary>"출석 7번에 받아요 (3/7)"</summary>
        public static string FreeText(LookRow r) => L.F("free_" + r.free, r.freeN, Mathf.Min(FreeNow(r), r.freeN));
        /// <summary>조건을 채운 무료 외형 하나를 주고 돌려줌 (로비에 올 때 · 없으면 null). 착용은 사용자가</summary>
        public static LookRow ClaimFreeLook(out bool mount)
        {
            mount = false;
            for (int k = 0; k < 2; k++)
                foreach (var r in k == 1 ? Tables.Mounts : Tables.Costumes)
                {
                    if (r.free == "" || !r.enabled || r.freeN <= 0 || Owns(r, k == 1) || FreeNow(r) < r.freeN) continue;
                    mount = k == 1;
                    (mount ? S.mounts : S.costumes).Add(r.id); S.Save();
                    return r;
                }
            return null;
        }
        public static void WearLook(LookRow r, bool mount)
        {
            if (!Owns(r, mount)) return;
            if (mount) S.mount = r.id; else S.costume = r.id;
            S.Save();
            LobbyWalker.Refresh();
        }

        // ---------- 터렛 스킨 ----------
        public static bool BuySkin(SkinRow k)
        {
            if (S.HasSkin(k.turret) || !Pay(k.price)) return false;
            S.skins.Add(k.turret); if (!S.skinOn.Contains(k.turret)) S.skinOn.Add(k.turret);
            S.Save(); Audio.Play(Audio.Sfx.Merge); return true;
        }
        public static void ToggleSkin(string turret)
        {
            if (!S.HasSkin(turret)) return;
            if (!S.skinOn.Remove(turret)) S.skinOn.Add(turret);
            S.Save();
        }

        // ---------- 도전 입장 ----------
        public static int Tickets(string mode) => (mode == "endless" ? Tables.Ci("Endless_Tickets", 3) : Tables.Ci("Survival_Tickets", 2)) - S.Daily("mode:" + mode);
        public static int TicketMax(string mode) => mode == "endless" ? Tables.Ci("Endless_Tickets", 3) : Tables.Ci("Survival_Tickets", 2);

        // ---------- 구글 계정 · 클라우드 [초안] ----------
        const string CloudKey = "EarthDef.Cloud.Draft";
        /// <summary>11-21 비공개 테스트 1번 빌드: 실제 구글 로그인(Play 게임즈) 전이라 가짜 연동 · 클라우드는 에디터에서만.
        /// 폰 = 타이틀 [게임 시작] → 바로 입장(이 폰에 저장) · 설정의 계정 · 클라우드 줄 숨김. SimulateDevice = 시험에서 폰처럼</summary>
        public static bool SimulateDevice;
        public static bool AccountOn => Application.isEditor && !SimulateDevice;
        public static bool Linked => !string.IsNullOrEmpty(S.account);
        public static void Link() { S.account = "draft-user"; S.Save(); }
        public static void Unlink() { S.account = ""; S.Save(); }
        public static bool HasCloud => PlayerPrefs.HasKey(CloudKey);
        public static void CloudSave() { S.Save(); PlayerPrefs.SetString(CloudKey, JsonUtility.ToJson(S)); PlayerPrefs.Save(); }
        public static SaveData CloudPeek()
        {
            if (!HasCloud) return null;
            try { return JsonUtility.FromJson<SaveData>(PlayerPrefs.GetString(CloudKey)); } catch { return null; }
        }
        /// <summary>클라우드 판으로 바꿈 → 게임을 로비부터 다시</summary>
        public static bool CloudLoad()
        {
            var c = CloudPeek(); if (c == null) return false;
            PlayerPrefs.SetString(SaveData.Key, PlayerPrefs.GetString(CloudKey)); PlayerPrefs.Save();
            SaveData.Load();
            Game.ToLobby();
            return true;
        }
    }
}
