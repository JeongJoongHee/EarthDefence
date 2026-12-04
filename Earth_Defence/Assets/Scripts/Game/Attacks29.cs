using System.Collections.Generic;
using UnityEngine;

namespace EarthDef
{
    // =====================================================================================
    // 11-29 「터렛_강화카드_6축_선정안」 반영: 끈끈이 드론 원형 점액질 (기본 개편) · 레이저 광자 거울 드론
    // =====================================================================================

    /// <summary>끈끈이 드론 원형 점액 (Config Drone_Slime 1): 드론이 날아가 적이 몰린 곳에 둥근 점액을 떨어뜨림.
    /// 점액 안 적은 느려짐(쌓이지 않음 — 강력 감속 카드만큼) · 틱 피해(기본 + 산성 점액) · 부식(취약) · 진동(마비) · 사폭(안에서 죽으면 폭발)</summary>
    public class SlimePool : Attack
    {
        public static readonly List<SlimePool> Live = new();
        public static int Pops, LastInside, Drops;   // 시험용
        public Vector2 pos;
        public float r;
        readonly Vector2 from;
        readonly float dur, tick, fly;
        readonly double rate;
        readonly bool sub;
        float t, tickT, bubT;
        Transform droneT;
        SpriteRenderer rim;
        readonly List<Vector2> pops = new();
        static readonly List<Vector2> popTmp = new();
        public bool Landed => t >= fly;
        public bool Sub => sub;
        static Color Goo => Art.Hex("#b89ae8");

        public SlimePool(TurretInst tr, Vector2 from, Vector2 at, float radius, float duration, float tickSec, double rate, bool sub = false, float flyTime = -1f)
        {
            src = tr; this.from = from; pos = at; r = radius; dur = duration; tick = tickSec; this.rate = rate; this.sub = sub;
            fly = flyTime >= 0 ? flyTime : Tables.Cf("Drone_Fly_Slime", 0.45f);
            MakeSprite("slime", Art.Fx("slime_pool"), at, 3);   // 12-02 11차 #15: 바닥층 3 (대장 카피 5 · 적 10~12 아래)   // 11-30 발사체 v2 전용 그림 (보라 젤리 채색 → 덧칠 없이 흰색) · 보통 그리기
            sr.color = new Color(1, 1, 1, 0);
            go.transform.localScale = Vector3.zero;
            var g = new GameObject("rim"); g.transform.SetParent(go.transform, false);
            rim = g.AddComponent<SpriteRenderer>(); rim.sprite = Art.Fx("ring"); rim.sortingOrder = 4;
            var rc = Art.Hex("#8a6cc8"); rc.a = 0; rim.color = rc;
            if (fly > 0)
            {
                var d = new GameObject("drone_drop"); if (Battle.I) d.transform.SetParent(Battle.I.transform, false);
                var ds = d.AddComponent<SpriteRenderer>(); ds.sprite = Art.Get("Turret/drone_body", Art.PPU); ds.sortingOrder = 33;
                d.transform.localScale = Vector3.one * (sub ? 0.55f : 0.7f); d.transform.position = from; droneT = d.transform;
            }
            Live.Add(this); Drops++;
        }

        public bool Contains(Vector2 p, float pad = 0) => Landed && (p - pos).sqrMagnitude <= (r + pad) * (r + pad);

        public override void Kill()
        {
            Live.Remove(this);
            if (droneT) Object.Destroy(droneT.gameObject);
            base.Kill();
        }

        /// <summary>Battle.OnKill 이 부름: 사폭 카드가 있는 점액 안에서 죽은 적 → 다음 칸에 폭발 (한꺼번에 이어 터지지 않게 한 칸씩)</summary>
        public static void OnKill(Enemy e)
        {
            for (int i = 0; i < Live.Count; i++)
            {
                var s = Live[i];
                if (s.dead || !s.src.Has("slime_pop") || !s.Contains(e.Pos, e.radius * 0.5f)) continue;
                s.pops.Add(e.Pos); return;
            }
        }

        public override void Step(float dt)
        {
            if (dead) return;
            t += dt;
            if (t < fly)
            {   // 드론이 둥실 날아감
                float k = t / fly;
                if (droneT) droneT.position = Vector2.Lerp(from, pos, k) + Vector2.up * Mathf.Sin(k * Mathf.PI) * 0.8f;
                return;
            }
            if (droneT)
            {
                Object.Destroy(droneT.gameObject); droneT = null;
                Fx.Puff(pos, sub ? 0.6f : 0.8f); Fx.Ring(pos, r, Goo);
                Audio.Play(Audio.Sfx.Field, sub ? 0.5f : 0.8f);
            }
            float lt = t - fly;
            float grow = Mathf.Clamp01(lt / 0.2f), a = Mathf.Clamp01(Mathf.Min(lt / 0.2f, (dur - lt) / 0.4f));
            float wob = 1f + 0.03f * Mathf.Sin(lt * 5f);
            go.transform.localScale = new Vector3(r / 0.4f * grow * wob, r / 0.4f * grow / wob, 1);
            // 12-02 11차 #15 "끈끈이 범위를 반투명으로, 유성을 가리지 않게": 본체 0.85 > Slime_Alpha 0.32 · 범위 고리 0.25 > Slime_Rim_Alpha 0.48 (경계는 또렷하게)
            var c = sr.color; c.a = Tables.Cf("Slime_Alpha", 0.32f) * a; sr.color = c;
            var rc = rim.color; rc.a = Tables.Cf("Slime_Rim_Alpha", 0.48f) * a; rim.color = rc;
            rim.transform.localScale = Vector3.one * (0.4f / 0.4f) * 2.0f;
            if ((bubT -= dt) <= 0)
            {   // 보글보글
                bubT = 0.35f;      // 11차 #15: 0.12 > 0.35 · 크기 0.7 > 0.45 (적 위를 덮는 보글보글 줄임)
                var bp = pos + Random.insideUnitCircle * r * 0.8f;
                Fx.Sparks(bp, Color.Lerp(Goo, Color.white, 0.4f), 1, 0.8f, 0.45f, 30f, 90f);
            }
            if (pops.Count > 0)
            {
                popTmp.Clear(); popTmp.AddRange(pops); pops.Clear();
                foreach (var p in popTmp) { Pops++; Combat.Explode(src, p, Tables.Cf("Slime_Pop_R", 1f), Tables.C("Slime_Pop_Rate", 80), Goo); }
            }
            tickT -= dt;
            if (tickT <= 0)
            {
                tickT += tick;
                float amt = Mathf.Min(Tables.Cf("Drone_Slime_Slow_Cap", 0.85f), Tables.Cf("Drone_Slime_Slow", 0.35f) + (float)src.S("slime_slow") / 100f);
                double vul = src.S("slime_vuln") / 100.0, para = src.S("paralyze");
                int inside = 0;
                var list = Battle.I.enemies;
                for (int i = 0; i < list.Count; i++)
                {
                    var e = list[i];
                    if (e.dead || (e.Pos - pos).sqrMagnitude > (r + e.radius * 0.5f) * (r + e.radius * 0.5f)) continue;
                    inside++;
                    e.HoldSlow(amt, tick + 0.3f);
                    if (vul > 0) e.Vulnerable(vul, tick + 0.3f);
                    if (para > 0 && Combat.R < para) e.Paralyze(Tables.Cf("Para_Time", 1f));
                    if (rate > 0) Combat.Hit(src, e, rate, true, Tables.Ci("Slime_Dmg_Num", 1) == 1);   // 12-04 사용자 요청: 점액 안 피해 숫자 (같은 적은 0.3초 안 숫자를 합침, 0 = 예전처럼 안 뜸)
                }
                LastInside = Mathf.Max(LastInside, inside);
            }
            if (lt >= dur) Kill();
        }
    }

    /// <summary>레이저 포 광자 거울 드론 (카드 1장마다 1개): 레이저 포와 그 목표 사이 중간쯤에 떠 있다가, 광선이 지나가면 3갈래로 산란 (Beam.MirrorStep)</summary>
    public class MirrorDrone : Attack
    {
        public static readonly List<MirrorDrone> Live = new();
        public Vector2 pos;
        readonly int idx;
        float t, retT;
        Vector2 goal;
        readonly SpriteRenderer glow;

        public MirrorDrone(TurretInst tr, int index)
        {
            src = tr; idx = index;
            var head = tr.unit ? tr.unit.Head : Vector2.zero;
            pos = goal = head + new Vector2((idx % 2 == 0 ? -1 : 1) * 1.2f, 3f);
            MakeSprite("mirror", Art.Fx("mirror_drone"), pos, 32);   // 11-30 발사체 v2 전용 그림 (덧칠 없이)
            sr.color = Color.white;
            go.transform.localScale = Vector3.one * 0.65f;
            var g = new GameObject("glow"); g.transform.SetParent(go.transform, false);
            glow = g.AddComponent<SpriteRenderer>(); glow.sprite = Art.Fx("glow"); glow.sortingOrder = 31; Art.Additive(glow);
            glow.color = new Color(0.6f, 0.9f, 1f, 0.55f); g.transform.localScale = Vector3.one * 1.4f;
            Fx.Ring(pos, 0.6f, Elem.Color("light"));
            Live.Add(this);
        }

        public void Flash() { Fx.Glow(pos, 0.6f, new Color(0.75f, 0.95f, 1f, 0.9f), 0.2f); Fx.Sparks(pos, Color.white, 4, 4f, 0.8f); }

        public override void Kill() { Live.Remove(this); base.Kill(); }

        public override void Step(float dt)
        {
            if (dead) return;
            t += dt;
            if (src.unit == null) { Kill(); return; }
            if ((retT -= dt) <= 0)
            {
                retT = 0.4f;
                var head = src.unit.Head;
                var tg = Battle.I.Nearest(head, src.Range);
                float f = idx % 2 == 0 ? 0.42f : 0.62f;
                goal = tg != null ? Vector2.Lerp(head, tg.Pos, f) : head + new Vector2((idx % 2 == 0 ? -1 : 1) * 1.2f, 3f + idx * 0.6f);
            }
            pos = Vector2.MoveTowards(pos, goal, 4.5f * dt);
            go.transform.position = pos + new Vector2(0, Mathf.Sin(t * 3f + idx) * 0.08f);
            go.transform.rotation = Quaternion.Euler(0, 0, Mathf.Sin(t * 2f) * 12f);   // 11-30 드론 그림이 바로 서 보이게 (예전 점 = 45° 마름모)
            var c = glow.color; c.a = 0.45f + 0.15f * Mathf.Sin(t * 6f); glow.color = c;
        }
    }

    public partial class Battle
    {
        /// <summary>시험용: 전장의 공격 물체 중 조건에 맞는 것이 있나 (방금 더한 것 포함)</summary>
        public bool AnyAttack(System.Predicate<Attack> f) => attacks.Exists(f) || addA.Exists(f);

        /// <summary>11-29 원형 점액 놓을 곳: 둘레 1.6칸 안에 적이 가장 많은 적의 자리 (avoid 둘레 avoidR 안은 빼고) · 적이 없으면 null</summary>
        public Vector2? CrowdPoint(List<Vector2> avoid = null, float avoidR = 0)
        {
            Enemy best = null; float bs = -1f;
            const float R2 = 1.6f * 1.6f;
            for (int i = 0; i < enemies.Count; i++)
            {
                var e = enemies[i];
                if (e.dead || !World.OnField(e.Pos)) continue;
                if (avoid != null) { bool near = false; foreach (var a in avoid) if ((a - e.Pos).sqrMagnitude < avoidR * avoidR) { near = true; break; } if (near) continue; }
                float sc = 0;
                for (int j = 0; j < enemies.Count; j++)
                {
                    var o = enemies[j];
                    if (o.dead || (o.Pos - e.Pos).sqrMagnitude > R2) continue;
                    sc += o.row.IsBoss || o.row.IsElite ? 3 : 1;
                }
                sc -= e.Pos.y * 0.01f;   // 같으면 기지에 가까운 쪽
                if (sc > bs) { bs = sc; best = e; }
            }
            return best != null ? best.Pos : (Vector2?)null;
        }
    }
}
