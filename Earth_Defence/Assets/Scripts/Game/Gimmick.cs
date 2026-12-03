using System.Collections.Generic;
using UnityEngine;

namespace EarthDef
{
    // =====================================================================================
    // 11-30 「밸런스_검증_및_리밸런싱_기획명세」 4장: 던전 기믹 8종 (Stage 표 Gimmick, 쉼표로 2개까지) + 적 고유 기믹 (Enemy 표 Trait)
    //   Stage 기믹은 보통 · 엘리트 난이도 스테이지에서만 (무한 · 엘리트 군단 · 터렛 시험장 빼고). 숫자는 모두 Config Gim_*
    // =====================================================================================

    public partial class Battle
    {
        readonly HashSet<string> gims = new();
        bool gimOn;
        /// <summary>이 판에 던전 기믹 id 가 켜져 있나</summary>
        public bool Gim(string id) => gimOn && lab == null && gims.Contains(id);
        void GimmickSetup()
        {
            gims.Clear();
            if (IsStage && stage?.gimmicks != null) foreach (var g in stage.gimmicks) gims.Add(g);
            gimOn = gims.Count > 0 && Tables.Ci("Gimmick_On", 1) == 1;
        }
        /// <summary>시험용: 기믹을 바꿔 끼움</summary>
        public void SetGimmicks(params string[] ids) { gims.Clear(); foreach (var g in ids) gims.Add(g); gimOn = gims.Count > 0; }

        /// <summary>상성 (12-03 개편: 약점 Weak_Mul 1.5 · 저항 · 비약점은 1배 — 표 값이 1이면 아래 단계는 그대로 1): 상성 3단계: 스테이지 약점이 있으면 그것만 약점 (8차 보정 — 없거나 시험장 · 무한은 적 고유 약점) → 저항(적 · 스테이지) → 스테이지 약점이 있으면 나머지 속성은 Non_Weak_Mul</summary>
        public static double Affinity(string elem, Enemy e)
        {
            var b = I; var st = b != null && b.stage != null && b.IsStage ? b.stage : null;
            bool hasWeak = st != null && b.lab == null && !string.IsNullOrEmpty(st.weak);
            if (hasWeak ? st.weak == elem : e.row.weak == elem) return Tables.C("Weak_Mul", 1.5);
            if (e.row.resist == elem || (st != null && b.lab == null && st.resist == elem)) return Tables.C("Resist_Mul", 1);      // 12-03 상성 개편: 저항 없음(1배)
            return hasWeak ? Tables.C("Non_Weak_Mul", 1) : 1;
        }

        /// <summary>터렛 기준 상성 — 대장 카피는 Guardian_Min_Aff(2차 보정) ~ Guardian_Max_Aff(3차 보정) 사이 (각각 0 = 끔)</summary>
        public static double Affinity(TurretInst t, Enemy e)
        {
            double k = Affinity(t.row.elem, e);
            if (e.pour) k = System.Math.Max(k, Tables.C("Meteor_Pour_Min_Aff", 0));      // 쏟아지는 덤 운석은 약점이 아니어도 잘 부서짐
            if (t.row.id != "guardian") return k;
            double lo = Tables.C("Guardian_Min_Aff", 0), hi = Tables.C("Guardian_Max_Aff", 0);      // 12-03 상성 개편: 대장 카피도 약점 1.5 · 나머지 1
            if (lo > 0) k = System.Math.Max(k, lo);
            if (hi > 0) k = System.Math.Min(k, hi);
            return k;
        }

        /// <summary>기믹 카운터 보너스: 재생 군체 = 화상 중 · 초고속 쇄도 = 크게 느려진 적 · 분열 증식 = 느려진 적(5차 보정)</summary>
        public double GimAmp(Enemy e)
        {
            if (!gimOn) return 1;
            double k = 1;
            if (e.Burning && Gim("regen_swarm")) k *= 1 + Tables.C("Gim_Regen_Burn", 20) / 100.0;
            if (e.slow >= Tables.Cf("Gim_Hyper_Slow", 0.3f) - 0.001f && Gim("hyper_rush")) k *= 1 + Tables.C("Gim_Hyper_Amp", 35) / 100.0;
            if (SplitSlowed(e)) k *= 1 + Tables.C("Gim_Split_Slow_Amp", 65) / 100.0;
            return k;
        }
        /// <summary>기믹 카운터 보너스(터렛 포함, 12-03 상성개편 2차): 유성 폭격 = 관통포/대포 파쇄 · 거대 괴수 = 엘리트·보스 대상 광선 집중</summary>
        public double GimAmp(TurretInst t, Enemy e)
        {
            double k = GimAmp(e);
            if (!gimOn || t == null) return k;
            if (Gim("meteor_rush") && (t.row.kind is "rail" or "cannon") &&      // 12-03 6차: 대장 카피(gun)는 뺌 (5차에 넣었다가 모든 고르기가 같이 올라 되돌림)
                Tables.C("Gim_Rush_Break_Amp", 0) > 0)
                k *= 1 + Tables.C("Gim_Rush_Break_Amp", 0) / 100.0;
            if (Gim("titan_boss") && (e.row.IsElite || e.row.IsBoss) && (t.row.kind is "focus" or "laser") && Tables.C("Gim_Titan_Beam_Amp", 0) > 0)
                k *= 1 + Tables.C("Gim_Titan_Beam_Amp", 0) / 100.0;
            return k;
        }
        /// <summary>분열 증식: 둔화 Gim_Split_Slow(6차 보정 30%) 이상 = 받는 피해 + · 추가 분열 억제 (Gim_Split_Slow_Amp 0 = 끔)</summary>
        bool SplitSlowed(Enemy e) => e.slow >= Tables.Cf("Gim_Split_Slow", 0.3f) - 0.001f && Gim("split_flood") && Tables.C("Gim_Split_Slow_Amp", 65) > 0;

        /// <summary>중간 보스가 나오는 시각들 (거대 괴수 강림 = 3번)</summary>
        public float[] EliteTimes => Gim("titan_boss")
            ? new[] { Tables.Cf("Gim_Titan_T1", 60f), Tables.Cf("Gim_Titan_T2", 120f), Tables.Cf("Gim_Titan_T3", 165f) }
            : new[] { Tables.Cf("Mid_Boss_Time", 120f) };
        float[] eliteTimes; int eliteN;

        int SwarmN
        {
            get
            {
                float k = 1f;
                if (Gim("meteor_rush")) k *= Tables.Cf("Gim_Rush_Swarm", 1.25f);
                if (Gim("hyper_rush")) k *= Tables.Cf("Gim_Hyper_Swarm", 1.4f);
                return Mathf.RoundToInt(Tables.Ci("Swarm_Size", 8) * k);
            }
        }

        // ---------- 12-01 사용자 요청: 운석은 절반 속도 · 갈수록 많아져 마지막엔 쏟아지는 느낌 (Meteor_*) ----------
        float pourAcc;
        /// <summary>지금 운석이 몇 배로 나오는지 (판 시작 1 → 보스 나올 때 Meteor_Pour_Mul, 뒤로 갈수록 가파르게)</summary>
        public float PourMul => 1 + (Mathf.Max(1f, Tables.Cf("Meteor_Pour_Mul", 1f)) - 1) * Mathf.Pow(Mathf.Clamp01(time / Tables.Cf("Boss_Time", 210)), Tables.Cf("Meteor_Pour_Pow", 2f));
        void PourStep(float rate, float dt)
        {
            float mul = PourMul; if (mul <= 1.001f) return;
            int all = stage.enemies.Length, fall = 0;
            foreach (var id in stage.enemies) if (Tables.Enemies[id].Falling) fall++;
            if (fall == 0) return;
            pourAcc += rate * fall / all * (mul - 1) * dt;
            while (pourAcc >= 1)
            {
                pourAcc -= 1;
                if (enemies.Count + addE.Count >= Tables.Ci("Meteor_Pour_Max", 130)) continue;
                int at = rnd.Next(fall); string pick = null;
                foreach (var id in stage.enemies) if (Tables.Enemies[id].Falling && at-- == 0) { pick = id; break; }
                Pour(pick, SpawnPoint());
            }
        }
        /// <summary>쏟아지는 운석: 본래 운석보다 약하고(체력 · 피해) 골드 · 경험치를 안 줌</summary>
        void Pour(string id, Vector2 p)
        {
            var e = Spawn(id, p); if (!e) return;
            e.pour = true; e.hp *= Tables.C("Meteor_Pour_HP", 1); e.maxHp *= Tables.C("Meteor_Pour_HP", 1); e.atk *= Tables.C("Meteor_Pour_Atk", 1);
        }

        /// <summary>분열 증식: 분열 수 + · 분열하지 않는 일반 적도 가끔 꼬마 젤리</summary>
        void SplitKill(Enemy e)
        {
            bool flood = Gim("split_flood"), sup = SplitSlowed(e);
            if (!string.IsNullOrEmpty(e.row.split))
            {
                int n = e.row.splitN + (flood && !sup ? Tables.Ci("Gim_Split_Add", 1) : 0);
                for (int i = 0; i < n; i++) { var c = Spawn(e.row.split, e.Pos + new Vector2((i - (n - 1) / 2f) * 0.6f, 0.1f), true); if (c && e.pour) c.pour = true; }
            }
            else if (flood && !sup && !e.row.IsBoss && !e.row.IsElite && e.row.hpMul > 0.4f && rnd.NextDouble() < Tables.C("Gim_Split_Chance", 0.25))
            {   // 꼬마(체력 배율 0.4 아래)에서는 다시 안 나옴 — 끝없이 이어지지 않게
                Spawn("jelly_mini", e.Pos + new Vector2(0, 0.1f), true); GimSplits++;
            }
        }
        public static int GimSplits;   // 시험용

        /// <summary>방안 B: 첫 레벨업(카드를 아직 안 고른 판) 카드에 추천 카운터/약점 터렛 1장 확정</summary>
        void FirstWeak()
        {
            if (picks > 0 || offerIsBoss || !IsStage || lab != null || Tables.Ci("First_Weak_Card", 0) != 1) return;
            run.EnsureCounter(offer, stage);
        }
    }

    public partial class Enemy
    {
        /// <summary>던전 · 고유 기믹 상태</summary>
        public double eShield, eShieldMax;
        float shieldT, shieldStop, blinkT, regenFx, dashT, dashGap, missT;
        bool hasShield, hasAura, canBlink, hasChill, chilled, hasDash, gimInit;
        /// <summary>쏟아지는 운석(덤)</summary>
        public bool pour;
        float regen, dodge, ranged;
        public bool Burning => burnT > 0;
        /// <summary>직선(비유도) 탄을 피할 확률</summary>
        public float Dodge => dodge;
        public bool ShieldStopped => shieldStop > 0;
        /// <summary>거대 괴수 강림: 엘리트 · 보스는 안 밀리고 안 끌림</summary>
        bool CcImmune => (row.IsElite || row.IsBoss) && Battle.I && Battle.I.Gim("titan_boss");
        public static int Blinks, Misses, ShieldsMade, ShieldsBroken, Chills, RangedShots;   // 시험용
        public static double Regens;

        void GimInit()
        {
            gimInit = true;
            var b = Battle.I; bool big = row.IsElite || row.IsBoss;
            regen = row.T("regen");
            if (b && b.Gim("regen_swarm")) regen = Mathf.Max(regen, big ? Tables.Cf("Gim_Regen_Big", 1.8f) : Tables.Cf("Gim_Regen", 3.5f));
            hasShield = row.Is("shield") || (b && b.Gim("shield_wall") && big);
            hasAura = row.Is("aura");
            bool phase = b && b.Gim("phase_blink") && row.Is("phase");
            canBlink = row.Is("blink") || phase;
            dodge = row.T("dodge"); if (phase) dodge = Mathf.Max(dodge, Tables.Cf("Gim_Dodge", 0.4f));
            hasChill = row.Is("chill"); ranged = row.T("ranged"); hasDash = row.Is("dash");
            shieldT = Tables.Cf("Gim_Shield_Gap", 8f);
            blinkT = Tables.Cf("Gim_Blink_Gap", 6f) * Random.Range(0.6f, 1f);
            dashGap = Tables.Cf("Dash_Gap", 8f);
        }

        /// <summary>기믹 속도 배율</summary>
        float GimSpeed
        {
            get
            {
                float k = dashT > 0 ? Tables.Cf("Dash_Speed", 2.5f) : 1f;
                if (row.Falling) k *= Tables.Cf("Meteor_Speed_Mul", 1f);      // 12-01 사용자 요청: 떨어지는 운석 x0.5 (중간 보스 · 보스는 그대로)
                var b = Battle.I; if (!b) return k;
                if (row.crash && b.Gim("meteor_rush")) k *= Tables.Cf("Gim_Rush_Speed", 1.25f);
                if (b.Gim("hyper_rush")) k *= Tables.Cf("Gim_Hyper_Speed", 1.55f);
                return k;
            }
        }
        /// <summary>운석이 부딪칠 때 피해 배율</summary>
        double CrashK => Tables.C("Crash_Mul", 3) * (row.Is("crash") ? row.T("crash", 1) : 1) * (Battle.I && Battle.I.Gim("meteor_rush") ? Tables.C("Gim_Rush_Crash", 1.25) : 1);
        float ArmorNow => Battle.I && Battle.I.Gim("heavy_armor") ? Mathf.Min(Tables.Cf("Gim_Armor_Max", 0.8f), row.armor + Tables.Cf("Gim_Armor_Add", 0.45f)) : row.armor;

        void GimStep(float dt)
        {
            if (!gimInit) GimInit();
            if (missT > 0) missT -= dt;
            if (shieldStop > 0) shieldStop -= dt;
            else if (hasShield && (shieldT -= dt) <= 0)
            {
                shieldT = Tables.Cf("Gim_Shield_Gap", 8f);
                GiveShield();
                if (hasAura && Battle.I)
                {
                    float r = Tables.Cf("Gim_Shield_Aura", 1.8f);
                    foreach (var e in Battle.I.enemies) if (!e.dead && e != this && !e.row.IsBoss && (e.Pos - Pos).sqrMagnitude <= r * r) e.GiveShield();
                    Fx.Ring(Pos, r, Art.Hex("#9fdcff"));
                }
            }
            if (regen > 0 && burnT <= 0 && hp < maxHp)
            {
                double h = System.Math.Min(maxHp - hp, maxHp * regen / 100.0 * dt);
                hp += h; Regens += h;
                if ((regenFx -= dt) <= 0) { regenFx = 0.7f; if (!row.IsBoss || hp < maxHp) Fx.Sparks(Pos + Vector2.up * radius * 0.4f, Art.Hex("#9be08a"), 2, 1.4f, 0.8f, 60f, 90f); }
            }
            if (canBlink && !atShield && !Paralyzed && !hold && (blinkT -= dt) <= 0)
            {
                blinkT = Tables.Cf("Gim_Blink_Gap", 6f);
                float d = Mathf.Min(Tables.Cf("Gim_Blink_Dist", 1.5f), Remain - 0.4f);
                if (d > 0.2f)
                {
                    Fx.Ring(Pos, Mathf.Max(0.45f, radius), Art.Hex("#d4b8ff"));
                    basePos += dir * d; pos = basePos + perp * sway; transform.position = pos; Blinks++;
                    Fx.Glow(Pos, 0.5f, new Color(0.8f, 0.72f, 1f, 0.7f), 0.2f);
                }
            }
            if (hasDash && !atShield)
            {
                if (dashT > 0) dashT -= dt;
                else if ((dashGap -= dt) <= 0) { dashGap = Tables.Cf("Dash_Gap", 8f); dashT = Tables.Cf("Dash_Time", 1.2f); Fx.Ring(Pos, size * 0.7f, Art.Hex("#ffb07a")); }
            }
            ShieldFx();
        }

        /// <summary>레이저 정찰선: 방어막 앞에서 멈춰 멀리서 쏨 → true 면 이번 칸은 안 움직임</summary>
        bool RangedStep(float dt)
        {
            if (ranged <= 0 || Remain > Tables.Cf("Ranged_Dist", 2.5f)) return false;
            hitT -= dt;
            if (hitT <= 0)
            {
                hitT = Tables.Cf("Enemy_Hit_Interval", 1f) / Mathf.Max(0.1f, ranged); RangedShots++;
                var to = new Vector2(World.V ? Pos.x : World.ShieldX, World.V ? World.ShieldY : Pos.y);
                Battle.I?.Add(new Zap(Pos, to));
                Battle.I?.HurtBase(atk, to, this);
                Wobble();
            }
            return true;
        }

        /// <summary>서리 진드기 · 빙하 골렘: 방어막에 닿을 때 가장 가까운 터렛 쿨 + (적 하나에 한 번)</summary>
        void ChillStep()
        {
            if (!hasChill || chilled || !Battle.I) return;
            chilled = true;
            TurretUnit best = null; float bd = 1e9f;
            foreach (var u in Battle.I.units) { if (u == null || u == Battle.I.Guardian) continue; float d = ((Vector2)u.transform.position - Pos).sqrMagnitude; if (d < bd) { bd = d; best = u; } }
            if (best == null) return;
            best.AddCd(Tables.Cf("Enemy_Chill_Sec", 1f)); Chills++;
            Fx.Ring(best.Head, 0.6f, Art.Hex("#9fe8ff"));
        }

        public void GiveShield()
        {
            if (dead || shieldStop > 0) return;
            eShield = eShieldMax = maxHp * Tables.C("Gim_Shield_Pct", 25) / 100.0; ShieldsMade++;
        }
        /// <summary>마비 · 빙결 · 번개 속성(2차 보정)에 맞음: 보호막 즉시 파괴 + Gim_Shield_Stop 초 동안 다시 안 생김 (보스도 — 마비는 안 걸려도 보호막은 깨짐)</summary>
        public void BreakShield()
        {
            if (eShield <= 0 && !hasShield) return;
            if (eShield > 0) { ShieldsBroken++; Fx.Ring(Pos, Mathf.Max(0.6f, radius * 1.4f), Art.Hex("#ffe27a")); Fx.Sparks(Pos, Art.Hex("#9fdcff"), 6, 4f, 0.9f); }
            eShield = 0; shieldStop = Tables.Cf("Gim_Shield_Stop", 5f); shieldT = Tables.Cf("Gim_Shield_Gap", 8f);
        }

        /// <summary>보호막이 먼저 받음 → 남은 피해</summary>
        double Absorb(double d)
        {
            if (eShield <= 0) return d;
            double s = System.Math.Min(eShield, d); eShield -= s;
            if (eShield <= 0) Fx.Sparks(Pos, Art.Hex("#9fdcff"), 5, 4f, 0.9f);
            return d - s;
        }

        /// <summary>직선 탄을 피했는지 (글자는 가끔만)</summary>
        public bool DodgeShot()
        {
            if (dodge <= 0 || Combat.R >= dodge) return false;
            Misses++;
            if (missT <= 0) { missT = 0.8f; Fx.Word(Pos + Vector2.up * radius, L.T("gim_miss"), Art.Hex("#d4b8ff")); }
            return true;
        }

        SpriteRenderer shieldSr;
        void ShieldFx()
        {
            if (eShield <= 0) { if (shieldSr && shieldSr.enabled) shieldSr.enabled = false; return; }
            if (!shieldSr)
            {
                var g = new GameObject("EShield"); g.transform.SetParent(transform, false);
                shieldSr = g.AddComponent<SpriteRenderer>(); shieldSr.sprite = Art.Fx("ring"); shieldSr.sortingOrder = sr.sortingOrder + 1;
                g.transform.localScale = Vector3.one / size * (radius * 1.25f / 0.4f);
            }
            shieldSr.enabled = true;
            float k = eShieldMax > 0 ? (float)(eShield / eShieldMax) : 0;
            shieldSr.color = new Color(0.6f, 0.88f, 1f, 0.35f + 0.5f * k);
        }
    }
}
