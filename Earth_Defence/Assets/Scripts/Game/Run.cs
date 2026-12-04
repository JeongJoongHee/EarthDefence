using System;
using System.Collections.Generic;
using UnityEngine;

namespace EarthDef
{
    /// <summary>
    /// 한 판의 터렛 1개 상태: 단계(1~3) · 별(0~4) · 고른 카드 · 카드로 더해진 수치.
    /// 별 4개가 차면 돌파 카드가 열리고, 돌파를 고르면 다음 단계(별 0부터).
    /// </summary>
    public class TurretInst
    {
        public TurretRow row;
        public int slot;                  // 0 = 가디언, 1~4 = 땅 칸
        public int tier = 1, stars;
        public int metaLv = 1;            // 로비 터렛 레벨
        public readonly Dictionary<string, int> picks = new();
        readonly Dictionary<string, double> stat = new();
        public int shotsCards;            // "탄 +1(-15%)" 카드 수 (발당 감소)
        public TurretUnit unit;           // 화면 물체
        public double dmgDone;            // 준 피해 합 (터렛 시험장 초당 피해)
        /// <summary>3차 스킨: 가지고 있으면 후반 브래킷 피해 +% (기획서 6-3 Final DMG 자리)</summary>
        public double late;
        public SkinRow skin;              // 끼운 스킨 (색 · 필살기) — null = 없음
        /// <summary>2차: 장비 · 칩이 이 터렛에 더하는 값 (카드와 같은 키 — 판 내내 그대로)</summary>
        public Dictionary<string, double> chip;

        public double S(string k) => stat.TryGetValue(k, out var v) ? v : 0;
        public bool Has(string k) => S(k) > 0;
        public int Picked(string cardId) => picks.TryGetValue(cardId, out var n) ? n : 0;

        public void Recalc()
        {
            stat.Clear(); shotsCards = 0;
            if (chip != null) foreach (var kv in chip) if (kv.Key != "start_stars") stat[kv.Key] = S(kv.Key) + kv.Value;
            foreach (var kv in picks)
            {
                if (!Tables.CardById.TryGetValue(kv.Key, out var c)) continue;
                foreach (var (key, val) in c.stats)
                {
                    stat[key] = S(key) + val * kv.Value;
                    if (key == "shots" || key == "count") shotsCards += kv.Value;   // 11-22: 튕기기(bounce)는 발당 감소 대신 튕긴 번개 70% (Tesla_Bounce_Mul)
                }
            }
        }

        // ---------- 수치 (카드 · 터렛 레벨 반영) ----------
        public TurretLvRow Lv => Tables.Lv(metaLv);
        /// <summary>일반 브래킷: 카드 피해% (11-30: 터렛 레벨 피해는 MetaMul 로 따로 곱함 — Dmg_Bracket 0 이면 예전처럼 여기에 더함)</summary>
        public double Ordinary => (Tables.Ci("Dmg_Bracket", 1) == 1 ? 0 : Lv.dmgBonus) + S("dmg") / 100.0;
        /// <summary>11-30 곱연산 분리: 터렛 레벨 피해 배율</summary>
        public double MetaMul => Tables.Ci("Dmg_Bracket", 1) == 1 ? 1 + Lv.dmgBonus : 1;
        /// <summary>탄 +1 카드의 발당 감소 (곱)</summary>
        public double Penalty => Math.Pow(1 - Tables.C("Multi_Penalty"), shotsCards);
        /// <summary>쿨다운 = 표 x 터렛 레벨 / (1 + 공속%) - 회로 초 단축. 11-22: 대장 카피는 레벨 단축을 Guardian_Cd_Lv_Scale 배(0.3초 → 최대 0.15초)
        /// · 별빛 증폭탑 버프 중이면 공속 + (초신성 과부하 · 필살기)</summary>
        public float Cooldown
        {
            get
            {
                double lvMul = row.kind == "gun" ? 1 - (1 - Lv.cdMul) * Tables.C("Guardian_Cd_Lv_Scale", 1) : Lv.cdMul;
                double buff = Battle.I != null && row.kind != "prism" ? Battle.I.BuffCdPct + Battle.I.TeamCdPct : 0;   // 12-02 11차 코스튬 액티브 아군 공속
                double v = row.cd * lvMul / (1 + (S("cd") + buff) / 100.0) - S("cd_sec");
                if (Has("shotgun")) v *= Tables.C("Shotgun_Cd_Mul", 3);          // 11-29 근접 샷건 전환
                if (Has("ap_shell")) v *= Tables.C("Cannon_AP_Cd", 1.4);         // 11-29 철갑 적색 포탄
                v *= Tables.C("Turret_Cd_Mul", 1);                                // 12-04 사용자 요청: 모든 터렛 공속 0.5배 = 쿨다운 x2 (1 = 예전)
                return (float)Math.Max(row.cd * 0.25 * Tables.C("Turret_Cd_Mul", 1), v);
            }
        }
        /// <summary>11-22 "쏜 뒤 한 발 더" 카드 수 · 배율 (카드 Val2 가 있으면 그 평균 — 관통포 0.5)</summary>
        public int Followup => (int)S("followup");
        public double FollowMul => Followup > 0 && S("followup_mul") > 0 ? S("followup_mul") / Followup : Tables.C("Followup_Mul", 0.8);
        /// <summary>11-22 장갑 무시 (0~1): 카드 · 회로 armor_pen % + 자기장 톱날 기본</summary>
        public double ArmorPen => Math.Min(1, (S("armor_pen") + (row.kind == "saw" ? Tables.C("Saw_Armor_Pen", 30) : 0)) / 100.0);
        /// <summary>사거리 (표 0 = 화면 전체 — 장판)</summary>
        public float Range => (row.range > 0 ? row.range * Tables.Cf("Range_Scale", 1.3f) : 30f) * (1 + (float)S("range") / 100f) * (Has("shotgun") ? Tables.Cf("Shotgun_Range_Mul", 0.3333f) : 1f);
        public float Duration => row.dur * (1 + (float)S("dur") / 100f);
        public float Area => 1 + (float)S("area") / 100f;
        public float Tick => row.tick / (1 + (float)S("tick") / 100f);
        public int Shots => row.count + (int)S("shots") + (int)S("shots_free") + (row.kind == "hive" || row.kind == "field" ? (int)S("count") + (int)S("count_free") : 0);
        public int Pierce => row.pierce + (int)S("pierce");
        public double CritRate => Tables.C("Crit_Rate") + S("crit") / 100.0 + (Battle.I != null ? Battle.I.BuffCrit + Battle.I.TeamCrit : 0)
                                  + (Has("stand_crit") && unit != null && unit.StillSec >= Tables.Cf("Stand_Time", 2f) ? S("stand_crit") / 100.0 : 0);   // 11-29 거점 사격 태세
        /// <summary>11-29 구리선 전도: 충전됨(다음 공격 때 켜짐) · 켜진 동안(Battle.time 기준) 피해 x copperMul</summary>
        public bool copperCharged; public float copperUntil = -1f; public double copperMul = 1;
    }

    /// <summary>
    /// 한 판의 빌드: 터렛 칸 · 카드 뽑기 · 고르기. 전투가 끝나면 모두 사라짐 (기획서 3장).
    /// 11-15 결정: 카드 규칙 원작대로 — 강화 카드 보장 없음(Card_Upgrade_Guarantee 0), 새로고침은 광고 1번(Refresh_Ad).
    /// </summary>
    public class Run
    {
        public readonly List<TurretInst> turrets = new();
        public readonly List<CardRow> history = new();
        public System.Random rnd;
        public int refreshAd, refreshFree;
        public readonly Loadout lo;
        /// <summary>2차 칩 "첫 카드 N장 더" — 첫 레벨업에만</summary>
        public int firstExtra;

        public Run(int seed, Loadout loadout = null)
        {
            rnd = new System.Random(seed);
            lo = loadout ?? new Loadout();
            refreshAd = Tables.Ci("Refresh_Ad", 1);
            refreshFree = Tables.Ci("Refresh_Free", 0) + (int)Math.Round(lo.B("refresh"));
            firstExtra = (int)Math.Round(lo.B("choices"));
            Add(Tables.TurretById["guardian"]);
        }

        public int MaxSlots => Tables.Ci("Turret_Slots", 4);
        public int FreeSlots => MaxSlots - (turrets.Count - 1);
        /// <summary>11-18 사령탑: 빈 칸 번호(1~4). 고르지 않으면 대장 카피에 가까운 칸부터 (Slot_Order 2314 — 위 2 · 아래 2 중 사령실 바로 위아래 먼저)</summary>
        public List<int> FreeSlotList
        {
            get
            {
                var l = new List<int>();
                foreach (var s in SlotOrder) if (s >= 1 && s <= MaxSlots && !turrets.Exists(t => t.slot == s)) l.Add(s);
                return l;
            }
        }
        static int[] slotOrder; static int slotOrderSrc;
        /// <summary>Config Slot_Order = 칸 번호를 이어 쓴 숫자 (2314 = 2 · 3 · 1 · 4 순서)</summary>
        static int[] SlotOrder
        {
            get
            {
                int src = World.V ? Tables.Ci("Slot_Order_V", 1234) : Tables.Ci("Slot_Order", 2314);   // 9차 세로 = 예전처럼 안쪽부터
                if (slotOrder != null && src == slotOrderSrc) return slotOrder;
                slotOrderSrc = src;
                var l = new List<int>();
                foreach (var ch in src.ToString()) { int v = ch - '0'; if (v >= 1 && v <= 4 && !l.Contains(v)) l.Add(v); }
                for (int i = 1; i <= 4; i++) if (!l.Contains(i)) l.Add(i);
                return slotOrder = l.ToArray();
            }
        }
        public TurretInst Get(string id) { for (int i = 0; i < turrets.Count; i++) if (turrets[i].row.id == id) return turrets[i]; return null; }
        public bool Owns(string id) => Get(id) != null;

        /// <summary>터렛 시험장: 정한 칸에 놓기</summary>
        public TurretInst AddAt(TurretRow r, int slot) => Add(r, slot);

        TurretInst Add(TurretRow r, int slot = -1)
        {
            if (slot < 0) slot = turrets.Count == 0 ? 0 : (FreeSlotList.Count > 0 ? FreeSlotList[0] : turrets.Count);
            var t = new TurretInst { row = r, slot = slot, metaLv = SaveData.Cur != null ? SaveData.Cur.TurretLv(r.id) : 1 };
            // 장비 · 칩: 모든 터렛("*") + 이 터렛 전용
            var all = lo.For("*"); var mine = lo.For(r.id);
            if (all != null || mine != null)
            {
                t.chip = new Dictionary<string, double>();
                if (all != null) foreach (var kv in all) t.chip[kv.Key] = kv.Value;
                if (mine != null) foreach (var kv in mine) t.chip[kv.Key] = (t.chip.TryGetValue(kv.Key, out var o) ? o : 0) + kv.Value;
            }
            var sk = Tables.SkinOf(r.id);
            if (sk != null && SaveData.Cur != null && SaveData.Cur.HasSkin(r.id))
            {
                t.late = sk.dmg / 100.0;
                if (SaveData.Cur.SkinOn(r.id)) t.skin = sk;
            }
            t.Recalc();
            turrets.Add(t);
            return t;
        }

        int StarsPer => Tables.Ci("Stars_Per_Tier", 4);
        int TierMax => Tables.Ci("Tier_Max", 3);
        bool StarsFull(TurretInst t) => t.stars >= StarsPer;
        /// <summary>별이 다 찼는데 아직 돌파 전이면 (돌파를 골라야 별이 다시 쌓임)</summary>
        bool Blocked(TurretInst t) => StarsFull(t) && t.tier < TierMax;

        public bool Eligible(CardRow c)
        {
            var t = Get(c.turret);
            switch (c.kind)
            {
                case "new": return t == null && FreeSlots > 0 && (SaveData.Cur == null || SaveData.Cur.Unlocked(Tables.TurretById[c.turret]));
                case "normal": return t != null && !Blocked(t) && t.Picked(c.id) < c.max;
                case "break": return t != null && StarsFull(t) && t.tier < TierMax && t.Picked(c.id) == 0;
                case "chain": return t != null && !Blocked(t) && t.Picked(c.id) < c.max && t.Picked(c.req) > 0;
                case "combo": return t != null && Owns(c.partner) && t.Picked(c.id) == 0;
            }
            return false;
        }

        double Weight(CardRow c, bool bossBonus)
        {
            double w = c.weight;
            if (c.kind == "break") w *= Tables.C("Break_Weight_Mul", 4) * (1 + lo.B("break_rate") / 100.0);
            if (bossBonus && (c.kind == "break" || c.kind == "chain" || c.kind == "combo")) w *= 3;
            return w;
        }

        /// <summary>카드 n 장 뽑기 (같은 카드 없이 가중치대로). bossBonus = 보스 처치 카드 (돌파·연계·콤보가 잘 나옴)</summary>
        public List<CardRow> Roll(int n, bool bossBonus = false)
        {
            var pool = new List<CardRow>();
            foreach (var c in Tables.Cards) if (Eligible(c)) pool.Add(c);
            var got = new List<CardRow>();
            while (got.Count < n && pool.Count > 0)
            {
                double sum = 0; foreach (var c in pool) sum += Weight(c, bossBonus);
                double r = rnd.NextDouble() * sum;
                int pick = pool.Count - 1;
                for (int i = 0; i < pool.Count; i++) { r -= Weight(pool[i], bossBonus); if (r <= 0) { pick = i; break; } }
                got.Add(pool[pick]); pool.RemoveAt(pick);
            }
            // 강화 카드 보장 (Config 1 이면) — 3장이 모두 새 터렛이면 1장을 강화로 바꿈
            if (Tables.Ci("Card_Upgrade_Guarantee") == 1 && got.Count > 0 && got.TrueForAll(c => c.kind == "new"))
            {
                var up = pool.Find(c => c.kind != "new");
                if (up != null) got[got.Count - 1] = up;
            }
            return got;
        }

        /// <summary>11-30 방안 B: 카드 중 1장을 추천 카운터(Stage 표 Counter 순서) · 없으면 약점 속성 새 터렛으로 — 이미 있으면 그대로</summary>
        public bool EnsureCounter(List<CardRow> got, StageRow st)
        {
            if (got.Count == 0 || st == null) return false;
            bool Fits(CardRow c) => c.kind == "new" && Tables.TurretById.TryGetValue(c.turret, out var r) && (r.elem == st.weak || (st.counter != null && Array.IndexOf(st.counter, c.turret) >= 0));
            if (got.Exists(Fits)) return true;
            CardRow pick = null;
            if (st.counter != null) foreach (var id in st.counter) if (Tables.CardById.TryGetValue("new_" + id, out var c) && Eligible(c)) { pick = c; break; }
            if (pick == null) foreach (var c in Tables.Cards) if (Fits(c) && Eligible(c)) { pick = c; break; }
            if (pick == null) return false;
            got[rnd.Next(got.Count)] = pick;
            return true;
        }

        /// <summary>카드 고르기 → 터렛 추가 · 별 · 단계 · 수치</summary>
        public TurretInst Pick(CardRow c, int slot = 0)
        {
            history.Add(c);
            TurretInst t;
            if (c.kind == "new")
            {
                if (FreeSlots <= 0 || Owns(c.turret)) { Debug.LogWarning("빈 칸이 없거나 이미 있는 터렛: " + c.id); return null; }
                t = Add(Tables.TurretById[c.turret], slot > 0 && FreeSlotList.Contains(slot) ? slot : -1);   // 11-18: 고른 칸 (없으면 정해진 순서)
                // 칩 "놓으면 별 +N" — 돌파를 기다리는 별 최대에서 멈춤 (기획서 3장)
                t.stars = Mathf.Min(StarsPer, 1 + (int)Math.Round(lo.TS(c.turret, "start_stars")));
                return t;
            }
            t = Get(c.turret);
            if (t == null) { Debug.LogError("카드의 터렛이 없음: " + c.id); return null; }
            t.picks[c.id] = t.Picked(c.id) + 1;
            if (c.kind == "break") { t.tier = Mathf.Min(TierMax, t.tier + 1); t.stars = 0; }
            else if (!StarsFull(t)) t.stars++;
            t.Recalc();
            return t;
        }
    }
}
