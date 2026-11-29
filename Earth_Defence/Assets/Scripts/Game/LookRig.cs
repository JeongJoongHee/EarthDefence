using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef
{
    /// <summary>
    /// 11-20 코스튬 · 탈것: 대장 카피 = 코스튬 몸 그림 + 탈것(뒤 층 · 앞 층)을 겹쳐 그림 → "코스튬 x 탈것" 이 최종 모습.
    /// 전투(TurretUnit) · 로비(LobbyWalker)는 SpriteRenderer 로, 장비 탭 · 외형 탭은 UI Image 로 (LookView).
    /// 그림 = tools/look_art.py (코스튬 피벗 = 발 · 탈것 피벗 = 자리 → 두 피벗을 같은 점에 두면 올라탄 모습)
    ///
    /// 11-29 탈것 이동 효과 (탈것_이동효과_기획서 — 안 B · 오픈 9종부터): 서 있을 때 = 숨쉬기 · 공회전 / 움직일 때 = 속도에 맞춰
    ///   다리 교차 · 갤럽 · 먼지 / 불꽃 점화 · 불꽃 튐 / 별가루 · 물보라 · 물방울 · 온천 김. 방식 = Look 표 Mount 시트 Move_Fx 칸 (비우면 예전 그대로).
    ///   층: Mount(루트, 늘 수평 — 시험 R10 이 봄) → Visual(기울기 · 출렁 · 숨쉬기) → 조각(돌리는 점 Hinge 아래) · 뒤 층 · 앞 층.
    ///   조각 = 다리 · 불꽃 · 지느러미 그림 (Art.MountParts — tools/look_art.py 가 몸에서 빼서 따로 내보냄, 같은 캔버스 · 같은 피벗).
    ///   갤럽 높이 · 둥실은 Step 이 돌려주는 높이로 몸까지 같이 움직임 (탈것만 뜨면 몸이 떨어져 보임).
    ///   효과(먼지 · 불꽃 …) = Fx.Mount (그리기 순서 3 = 탈것 · 대장 카피 뒤) · 전투에선 Mount_Fx_Battle(0.65)배만.
    /// </summary>
    public class MountRig : MonoBehaviour
    {
        public SpriteRenderer back, front;
        public Transform visual;
        public LookRow row;
        public float lift, bobY;
        float t;
        public bool Bob => row != null && row.bob && Tables.Cf("Mount_Bob", 1f) > 0;

        class Part { public Art.MountPart d; public Transform hinge, inner; public SpriteRenderer sr; public float phase; }
        readonly List<Part> parts = new();
        Part flame, fin;
        SpriteRenderer glow; Vector2 glowAt; Color glowCol; float glowSize;
        bool battle, left;
        float scale = 1f, ph, finPh, k, emitT, emitT2, lastS, dustAcc, flameS = 0.6f, dir = 1f, legMax;
        int crossN;
        float curDt;
        string fx;
        // 시험용
        public string MoveFx => fx;
        public float Speed01 => k;
        /// <summary>지금 다리 각도 중 가장 큰 것 (도)</summary>
        public float LegAngle => legMax;
        public float FlameScale => flame != null ? flame.hinge.localScale.x : 0f;
        public float FinAngle => fin != null ? Mathf.Abs(Mathf.DeltaAngle(fin.hinge.localEulerAngles.z, 0)) : 0f;
        public float Tilt => visual ? Mathf.DeltaAngle(0, visual.localEulerAngles.z) : 0f;
        public int PartCount => parts.Count;
        public int Emitted { get; private set; }
        public bool Left => left;
        public Transform PartHinge(string name) => parts.Find(p => p.d.name == name)?.hinge;
        public SpriteRenderer PartRenderer(string name) => parts.Find(p => p.d.name == name)?.sr;
        public SpriteRenderer Glow => glow;
        /// <summary>시험용: 효과 방출 세기 (Mount_Fx_Scale x 전투 배율)</summary>
        public float Density => Tables.Cf("Mount_Fx_Scale", 1f) * (battle ? Tables.Cf("Mount_Fx_Battle", 0.65f) : 1f);
        bool FxOn => !string.IsNullOrEmpty(fx) && Tables.Cf("Mount_Move_Fx", 1f) > 0;

        /// <summary>몸(owner) 아래에 탈것 층을 붙임. 없으면 null · lift = 발을 얼마나 올릴지 (월드 칸) · battle = 전투(효과 절제)</summary>
        public static MountRig Attach(Transform owner, string mountId, int bodyOrder, float scale = 1f, bool battle = false)
        {
            var row = Tables.Mount(mountId);
            var sp = Art.Mount(mountId);
            if (row == null || sp == null) return null;
            var go = new GameObject("Mount");
            go.transform.SetParent(owner, false);
            go.transform.localScale = Vector3.one * scale;
            var m = go.AddComponent<MountRig>();
            m.row = row; m.t = Random.value * 10f; m.scale = scale; m.battle = battle; m.fx = row.moveFx;
            m.visual = new GameObject("Visual").transform; m.visual.SetParent(go.transform, false);
            m.back = Layer(m.visual, "MountBack", sp, bodyOrder - 1);
            var fs = Art.MountFront(mountId);
            if (fs) m.front = Layer(m.visual, "MountFront", fs, bodyOrder + 1);
            // 조각: 돌리는 점(Hinge)에 두고 그 아래 그림을 -돌리는 점만큼 (그림 피벗 = 자리라 원래 자리에 겹침)
            foreach (var d in Art.MountParts(mountId))
            {
                if (!d.sprite) continue;
                var p = new Part { d = d };
                p.hinge = new GameObject("Hinge_" + d.name).transform; p.hinge.SetParent(m.visual, false);
                p.sr = Layer(p.hinge, "MountPart_" + d.name, d.sprite, d.front ? bodyOrder + 1 : bodyOrder - 2);
                p.inner = p.sr.transform;
                // 다리 짝: 대각선 두 다리가 같이 (뒤 몸 쪽 뒷다리 + 앞 몸 쪽 앞다리) — 무당벌레는 하나 건너 하나
                p.phase = d.name is "leg_b2" or "leg_f1" or "leg2" or "leg4" ? Mathf.PI : 0f;
                m.parts.Add(p);
                if (d.name == "fx") m.flame = p;
                if (d.name == "fin") m.fin = p;
            }
            m.MakeGlow(mountId, bodyOrder - 2);
            m.lift = row.lift * scale * Tables.Cf("Mount_Lift_Mul", 1f);
            m.Flip(false);
            return m;
        }

        void MakeGlow(string id, int order)
        {
            if (!FxOn) return;
            (string a, Color c, float r) g = fx switch
            {
                "jet" => ("nozzle", new Color(1f, 0.62f, 0.22f), 0.22f),
                "star" => ("core", new Color(1f, 0.85f, 0.3f), 0.75f),
                "broom" => ("lantern", new Color(1f, 0.82f, 0.36f), 0.3f),
                _ => (null, default, 0f),
            };
            var at = g.a != null ? Art.MountAnchor(id, g.a) : null;
            if (at == null) return;
            glow = Layer(visual, "MountGlow", Art.Fx("glow"), order);
            Art.Additive(glow);
            glowAt = at.Value; glowCol = g.c; glowSize = g.r / 0.32f;
            glow.transform.localScale = Vector3.one * glowSize;
        }

        static SpriteRenderer Layer(Transform p, string name, Sprite s, int order)
        {
            var g = new GameObject(name); g.transform.SetParent(p, false);
            var r = g.AddComponent<SpriteRenderer>(); r.sprite = s; r.sortingOrder = order;
            return r;
        }

        public void Flip(bool left)
        {
            this.left = left;
            if (back) back.flipX = left; if (front) front.flipX = left;
            float m = left ? -1 : 1;
            foreach (var p in parts)
            {
                p.sr.flipX = left;
                p.hinge.localPosition = new Vector3(p.d.pivot.x * m, p.d.pivot.y, 0);
                p.inner.localPosition = new Vector3(-p.d.pivot.x * m, -p.d.pivot.y, 0);
            }
            if (glow) glow.transform.localPosition = new Vector3(glowAt.x * m, glowAt.y, 0);
        }

        /// <summary>
        /// 몸이 기울어도 탈것은 수평 (몸만 젖힘) · 떠다니는 탈것은 위아래 둥실 · 11-29 velX = 지금 좌우 속도(월드 칸/초) → 이동 효과.
        /// 바뀐 높이(월드)를 돌려줌 (bobY = 둥실 + 갤럽 높이 합)
        /// </summary>
        public float Step(float dt, float velX = 0f, bool level = true)
        {
            keepLevel = level;
            if (level) transform.rotation = Quaternion.identity;
            t += dt;
            float y = Bob ? Mathf.Sin(t * 1.8f) * Tables.Cf("Mount_Bob_Amp", 0.06f) : 0f;
            if (FxOn) y += Animate(dt, velX);
            float d = y - bobY; bobY = y;
            return d;
        }

        bool keepLevel;
        /// <summary>11-29: 몸 기울기는 Step 뒤에 정해짐(TurretUnit.AimStep) → 프레임 끝에 다시 수평 (예전엔 움직이는 동안 한 프레임씩 몸을 따라 기울었음)</summary>
        void LateUpdate() { if (keepLevel) transform.rotation = Quaternion.identity; }

        // 탈것 로컬 점(오른쪽 바라봄 기준) → 월드
        Vector2 W(Vector2 local) => visual.TransformPoint(new Vector3(local.x * (left ? -1 : 1), local.y, 0));
        Vector2 Anchor(string n) => W(Art.MountAnchor(row.id, n) ?? Vector2.zero);
        /// <summary>뒤쪽 방향 (도) — 바라보는 쪽 반대 (전투에서 왼쪽을 보며 오른쪽으로 가도 불꽃 · 꼬리는 탈것 뒤)</summary>
        float RearDeg => left ? 0f : 180f;
        Vector2 RearV => left ? Vector2.right : Vector2.left;

        float Animate(float dt, float velX)
        {
            curDt = dt;
            float refV = battle ? Tables.Cf("Mount_Move_Ref_Battle", 3f) : Tables.Cf("Mount_Move_Ref_Lobby", 0.8f);
            float sp = Mathf.Abs(velX);
            float kt = sp < 0.03f ? 0f : Mathf.Clamp01(sp / Mathf.Max(0.01f, refV));
            k = Mathf.MoveTowards(k, kt, dt * 5f);
            if (sp > 0.03f) dir = velX > 0 ? 1f : -1f;
            bool backward = sp > 0.03f && (velX > 0) == left;          // 뒷걸음 · 역추진
            float km = k * (backward ? 0.75f : 1f);
            float dens = Density;
            float tiltMax = Tables.Cf("Mount_Tilt_Max", 6f);
            float tilt = 0f, rock = 0f, breathe = 0f, bounce = 0f;
            legMax = 0f;
            switch (fx)
            {
                case "quad":        // 숲속 유니콘: 4족 교차 스윙 ±14° · 갤럽 · 발굽 먼지
                    bounce = Legs(dt, km, Mathf.Lerp(10f, 14f, k), 14f, 0.055f, new Color(1f, 0.96f, 0.86f, 0.7f), 0.36f, dens);
                    tilt = 3.5f; breathe = Mathf.Sin(t * 2.4f) * 0.015f;
                    break;
                case "short_quad":  // 통통 웰시코기: 빠른 종종걸음 ±12° · 엉덩이 살랑 · 작은 먼지
                    bounce = Legs(dt, km, Mathf.Lerp(14f, 18f, k), 12f, 0.035f, new Color(1f, 0.95f, 0.85f, 0.65f), 0.28f, dens);
                    tilt = 3f; breathe = Mathf.Sin(t * 2.6f) * 0.015f;
                    rock = Mathf.Sin(ph) * 2.2f * km + Mathf.Sin(t * 3.2f) * 0.8f * (1f - k);
                    break;
                case "bug":         // 무당벌레: 아장아장 빠른 발 · 좌우 미세 틸트 · 작은 먼지
                    bounce = Legs(dt, km, Mathf.Lerp(16f, 20f, k), 18f, 0.02f, new Color(1f, 0.95f, 0.85f, 0.6f), 0.22f, dens * 0.5f);
                    tilt = 2f; breathe = Mathf.Sin(t * 2.2f) * 0.01f;
                    rock = Mathf.Sin(ph * 0.5f) * 1.5f * km;
                    break;
                case "jet":         // 은빛 서프보드: 공회전 잔불 ↔ 애프터버너 · 불꽃 튐
                    Jet(dt, km, backward, dens);
                    tilt = 6f;
                    break;
                case "star":        // 별똥별: 금빛 숨쉬기 · 이동 궤적 별가루
                    GlowPulse(0.32f + Mathf.Sin(t * 2.2f) * 0.1f + 0.2f * km, 1f + Mathf.Sin(t * 2.2f) * 0.05f + 0.15f * km);
                    if (km > 0.08f && Tick(ref emitT, Random.Range(0.05f, 0.08f), dens))
                    {
                        var p = Anchor("tail") + Random.insideUnitCircle * 0.12f * scale;
                        Spark(p, Random.value < 0.5f ? new Color(1f, 0.85f, 0.3f) : new Color(1f, 0.95f, 0.6f), RearDeg - 20f * (left ? -1 : 1), 30f, 2.2f + 2f * km, 0.8f);
                    }
                    if (km > 0.08f && Tick(ref emitT2, 0.12f, dens)) Dot("glow", Anchor("tail") + Random.insideUnitCircle * 0.2f * scale, 0.28f, 0.06f, 0.6f, new Color(1f, 0.9f, 0.45f, 0.8f), RearV * 0.4f + Vector2.down * 0.15f);
                    tilt = 5f;
                    break;
                case "broom":       // 마법 빗자루: 랜턴 숨쉬기 · 뒤 솔에서 별가루
                    GlowPulse(0.36f + Mathf.Sin(t * 1.9f) * 0.12f + 0.12f * km, 1f + Mathf.Sin(t * 1.9f) * 0.08f);
                    if (km > 0.08f && Tick(ref emitT, Random.Range(0.06f, 0.09f), dens))
                        Spark(Anchor("brush") + Random.insideUnitCircle * 0.1f * scale, Random.value < 0.5f ? new Color(1f, 0.85f, 0.3f) : new Color(1f, 0.97f, 0.7f), RearDeg, 34f, 1.8f + 1.8f * km, 0.75f);
                    tilt = 6f;
                    break;
                case "boat":        // 오리 보트: 물 위 살랑 → 이동 시 출렁 ±4° · 뒤 물보라
                    rock = Mathf.Sin(t * 1.6f) * 1.5f * (1f - k) + Mathf.Sin(t * 3f) * 4f * km;
                    if (km > 0.08f && Tick(ref emitT, 0.12f, dens))
                        Dot("puff", Anchor("wake") + new Vector2(0, Random.Range(-0.04f, 0.04f)) * scale, 0.22f, 0.55f, 0.5f, new Color(0.9f, 0.97f, 1f, 0.75f), RearV * 0.7f + Vector2.up * 0.15f, 2f);
                    if (km > 0.08f && Tick(ref emitT2, 0.35f, dens))
                        for (int s = -1; s <= 1; s += 2) Dot("puff", Anchor("ripple") + new Vector2(s * 0.5f, 0) * scale, 0.18f, 0.45f, 0.45f, new Color(0.82f, 0.95f, 1f, 0.6f), new Vector2(s * 0.5f, 0.05f), 2.5f);
                    tilt = 2f;
                    break;
                case "swim":        // 무지개 해마: 지느러미 팔랑 · 물방울
                    finPh += dt * Mathf.Lerp(5f, 13f, k);
                    if (fin != null) fin.hinge.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(finPh) * Mathf.Lerp(6f, 14f, k) * (left ? -1 : 1));
                    if (Tick(ref emitT, km > 0.08f ? 0.15f : 1.2f, dens))
                        Dot("glow", Anchor("bubble") + Random.insideUnitCircle * 0.15f * scale, 0.25f, 0.4f, 0.9f, new Color(0.7f, 0.92f, 1f, 0.75f), RearV * 0.3f * km + Vector2.up * 0.7f, 0.5f);
                    tilt = 4f;
                    break;
                case "steam":       // 온천 나무 욕조: 김 모락모락 · 이동 시 출렁 + 김 많이
                    rock = Mathf.Sin(t * 3.2f) * 3f * km + Mathf.Sin(t * 1.3f) * 0.6f;
                    if (Tick(ref emitT, km > 0.08f ? 0.18f : 0.7f, dens))
                    {
                        crossN++;
                        Dot("puff", Anchor(crossN % 2 == 0 ? "steam1" : "steam2") + Random.insideUnitCircle * 0.06f * scale, 0.22f, 0.7f, 1.2f, new Color(1f, 1f, 1f, 0.45f), Vector2.up * 0.45f + RearV * 0.35f * km, 0.6f);
                    }
                    tilt = 2.5f;
                    break;
            }
            float tz = Mathf.Clamp(-dir * tilt * km, -tiltMax, tiltMax) + rock;
            visual.localRotation = Quaternion.Euler(0, 0, tz);
            visual.localScale = new Vector3(1f, 1f + breathe * (1f - k), 1f);
            return bounce * scale;
        }

        /// <summary>다리 교차 (걸음 위상 ph) — 돌려주는 값 = 갤럽 높이(로컬). 다리가 땅을 디딜 때(sin 0 지남) 그 짝 발에서 먼지</summary>
        float Legs(float dt, float km, float freq, float amp, float hop, Color dust, float dustSize, float dens)
        {
            if (k > 0.04f) ph += freq * dt;
            else ph = Mathf.MoveTowards(ph, Mathf.Round(ph / Mathf.PI) * Mathf.PI, dt * 4f);   // 멈추면 다리 모음
            float m = left ? -1 : 1;
            foreach (var p in parts)
            {
                if (!p.d.name.StartsWith("leg")) continue;
                float a = amp * km * Mathf.Sin(ph + p.phase);
                p.hinge.localRotation = Quaternion.Euler(0, 0, a * m);
                legMax = Mathf.Max(legMax, Mathf.Abs(a));
            }
            float s = Mathf.Sin(ph);
            if (km > 0.15f && (s >= 0) != (lastS >= 0))
            {
                crossN++;
                dustAcc += dens;
                while (dustAcc >= 1f)
                {
                    dustAcc -= 1f;
                    foreach (var p in parts)
                        if (p.d.name.StartsWith("leg") && ((crossN % 2 == 0) == (p.phase == 0f)) && p.d.name != "leg2" && p.d.name != "leg3")
                        {
                            var tip = p.hinge.TransformPoint(new Vector3((p.d.tip.x - p.d.pivot.x) * m, p.d.tip.y - p.d.pivot.y, 0));
                            Dot("puff", tip, dustSize * 0.6f, dustSize * 1.4f, Random.Range(0.26f, 0.32f), dust, RearV * 0.5f + Vector2.up * 0.35f, 3f);
                        }
                }
            }
            lastS = s;
            return Mathf.Abs(s) * hop * km;
        }

        void Jet(float dt, float km, bool backward, float dens)
        {
            if (flame == null) return;
            float n = Mathf.PerlinNoise(t * 28f, 0.37f);
            float idleS = 0.52f + (n - 0.5f) * 0.32f;
            float want = k < 0.05f ? idleS : Mathf.Min(Mathf.Lerp(0.65f, 1.75f, k), backward ? 1f : 9f) + (n - 0.5f) * 0.12f;
            flameS = Mathf.Lerp(flameS, want, 1f - Mathf.Exp(-12f * dt));
            flame.hinge.localScale = new Vector3(flameS, 0.85f + n * 0.15f + 0.1f * km, 1f);
            GlowPulse(0.35f + Mathf.Sin(t * 9f) * 0.08f + 0.3f * km, 1f + 0.4f * km);
            if (km > 0.1f && Tick(ref emitT, Random.Range(0.04f, 0.07f), dens))
            {
                var p = (Vector2)flame.hinge.position + RearV * 0.3f * flameS * scale;
                Spark(p, Random.value < 0.6f ? new Color(1f, 0.67f, 0.23f) : new Color(1f, 0.88f, 0.4f), RearDeg, 44f, 3f * (0.6f + km), 0.8f);
                if (Random.value < 0.35f) Dot("glow", p, 0.25f, 0.06f, 0.25f, new Color(1f, 0.7f, 0.3f, 0.7f), RearV * 1.2f);
            }
        }

        void GlowPulse(float a, float s)
        {
            if (!glow) return;
            var c = glowCol; c.a = Mathf.Clamp01(a); glow.color = c;
            glow.transform.localScale = Vector3.one * glowSize * s;
        }

        /// <summary>간격마다 true (dens 가 낮으면 간격이 길어짐)</summary>
        bool Tick(ref float timer, float gap, float dens)
        {
            timer -= curDt;
            if (timer > 0) return false;
            timer = gap / Mathf.Max(0.05f, dens);
            return true;
        }

        void Spark(Vector2 p, Color c, float baseDeg, float spread, float speed, float size)
        {
            float a = baseDeg + Random.Range(-spread / 2, spread / 2);
            var d = new Vector2(Mathf.Cos(a * Mathf.Deg2Rad), Mathf.Sin(a * Mathf.Deg2Rad));
            float sc = size * scale * Random.Range(0.7f, 1.1f);
            Fx.Mount("spark", p, sc, sc * 0.25f, Random.Range(0.16f, 0.26f), c, d * speed * scale, a, 5f);
            Emitted++;
        }

        void Dot(string kind, Vector2 p, float s0, float s1, float life, Color c, Vector2 v, float drag = 0f)
        {
            Fx.Mount(kind, p, s0 * scale, s1 * scale, life, c, v * scale, Random.Range(0, 360f), drag);
            Emitted++;
        }
    }

    /// <summary>UI 에 코스튬 + 탈것을 겹쳐 그림 (장비 탭 · 외형 탭 미리 보기 · 목록 칸). 상자(box) 안에 맞춤 · maxScale = 그림 1px 당 UI 크기 상한
    /// 11-29: 조각 탈것(다리 · 불꽃 · 지느러미)도 겹쳐 그림 · anim = 공회전(불꽃 떨림 · 지느러미 팔랑 · 빛 숨쉬기 · 가끔 앞발 톡) — 미리 보기만, 목록 칸은 멈춘 그림</summary>
    public static class LookView
    {
        public static RectTransform Build(Transform parent, string costume, string mount, Vector2 box, float maxScale = 1f, string name = "Look", bool anim = false)
        {
            var root = UIKit.Rect(parent, name);
            root.sizeDelta = box;
            var body = Art.CostumeFloat(costume);
            var mb = Art.Mount(mount); var mf = Art.MountFront(mount);
            var parts = mb ? Art.MountParts(mount) : new List<Art.MountPart>();
            float ms = Tables.Mount(mount)?.scale ?? 1f;
            // 발(= 자리)을 원점으로 한 각 층의 사각형(그림 px) → 합친 범위
            // 그림 전체가 아니라 실제로 그려진 범위로 (모자 · 꼬리 자리로 비워 둔 여백 때문에 작게 보이지 않게)
            Rect R(Sprite s, float k) { if (s == null) return Rect.zero; var d = Art.DrawnRect(s); return new Rect((d.x - s.pivot.x) * k, (d.y - s.pivot.y) * k, d.width * k, d.height * k); }
            Rect u = R(body, 1);
            var all = new List<Sprite> { mb, mf };
            foreach (var p in parts) all.Add(p.sprite);
            foreach (var s in all) if (s) { var r = R(s, ms); u = Rect.MinMaxRect(Mathf.Min(u.xMin, r.xMin), Mathf.Min(u.yMin, r.yMin), Mathf.Max(u.xMax, r.xMax), Mathf.Max(u.yMax, r.yMax)); }
            if (u.width <= 0) return root;
            float sc = Mathf.Min(maxScale, box.x / u.width, box.y / u.height);
            Vector2 origin = -u.center * sc;
            RectTransform Add(Transform par, Sprite s, float k, string n, Vector2 at)
            {
                if (!s) return null;
                var im = UIKit.Img(par, s, n); im.raycastTarget = false;
                var rt = im.rectTransform;
                rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
                rt.pivot = new Vector2(s.pivot.x / s.rect.width, s.pivot.y / s.rect.height);
                rt.sizeDelta = s.rect.size * k * sc;
                rt.anchoredPosition = at;
                return rt;
            }
            float px = Art.PPU * ms * sc;      // 탈것 로컬 1칸 → UI
            var hinges = new List<(Art.MountPart, RectTransform)>();
            void AddPart(Art.MountPart p)
            {
                var h = UIKit.Rect(root, "Hinge_" + p.name);
                h.anchorMin = h.anchorMax = new Vector2(0.5f, 0.5f); h.sizeDelta = Vector2.zero;
                h.anchoredPosition = origin + p.pivot * px;
                Add(h, p.sprite, ms, "MountPart_" + p.name, -p.pivot * px);
                hinges.Add((p, h));
            }
            foreach (var p in parts) if (!p.front) AddPart(p);
            Add(root, mb, ms, "MountBack", origin); Add(root, body, 1, "Body", origin);
            foreach (var p in parts) if (p.front) AddPart(p);
            Add(root, mf, ms, "MountFront", origin);
            if (anim && mb && Tables.Cf("Mount_Move_Fx", 1f) > 0)
            {
                var row = Tables.Mount(mount);
                if (row != null && !string.IsNullOrEmpty(row.moveFx))
                {
                    var a = root.gameObject.AddComponent<LookAnim>();
                    a.Init(row, hinges, origin, px, root);
                }
            }
            return root;
        }
    }

    /// <summary>11-29 외형 미리 보기 공회전 (UI): 서프보드 불꽃 떨림 + 노즐 빛 · 해마 지느러미 팔랑 · 별똥별 · 빗자루 빛 숨쉬기 · 동물은 가끔 앞발 톡</summary>
    public class LookAnim : MonoBehaviour
    {
        LookRow row;
        readonly List<(Art.MountPart d, RectTransform h)> hinges = new();
        Image glow; Color glowCol; float glowSize, t, tapT = 1.5f, tap;
        public float FlameScale { get; private set; }
        public float FinAngle { get; private set; }
        public float GlowAlpha => glow ? glow.color.a : 0f;

        public void Init(LookRow row, List<(Art.MountPart, RectTransform)> hs, Vector2 origin, float px, RectTransform root)
        {
            this.row = row; hinges.AddRange(hs); t = Random.value * 5f;
            (string a, Color c, float r) g = row.moveFx switch
            {
                "jet" => ("nozzle", new Color(1f, 0.62f, 0.22f), 0.22f),
                "star" => ("core", new Color(1f, 0.85f, 0.3f), 0.7f),
                "broom" => ("lantern", new Color(1f, 0.82f, 0.36f), 0.3f),
                _ => (null, default, 0f),
            };
            var at = g.a != null ? Art.MountAnchor(row.id, g.a) : null;
            if (at != null)
            {
                glow = UIKit.Img(root, Art.Fx("glow"), "MountGlow"); glow.raycastTarget = false;
                glow.transform.SetSiblingIndex(0);                       // 맨 뒤 (탈것 · 몸 뒤에서 은은하게)
                var rt = glow.rectTransform; rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
                rt.anchoredPosition = origin + at.Value * px;
                glowSize = g.r * 2f * px; rt.sizeDelta = Vector2.one * glowSize;
                glowCol = g.c;
            }
        }

        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            t += dt;
            foreach (var (d, h) in hinges)
            {
                if (d.name == "fx")
                {
                    float n = Mathf.PerlinNoise(t * 28f, 0.37f);
                    FlameScale = 0.6f + (n - 0.5f) * 0.36f;
                    h.localScale = new Vector3(FlameScale, 0.85f + n * 0.15f, 1f);
                }
                else if (d.name == "fin") { FinAngle = Mathf.Sin(t * 5f) * 7f; h.localRotation = Quaternion.Euler(0, 0, FinAngle); }
                else if (d.name == "leg_f2" || d.name == "leg4") h.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(tap * Mathf.PI) * 12f);
            }
            // 동물: 2~4초마다 앞발 톡
            if (tap > 0) tap = Mathf.Max(0, tap - dt * 2.5f);
            else if ((tapT -= dt) <= 0) { tap = 1f; tapT = Random.Range(2f, 4f); }
            if (glow)
            {
                float w = row.moveFx == "jet" ? 9f : 2.2f;
                var c = glowCol; c.a = 0.35f + Mathf.Sin(t * w) * 0.12f; glow.color = c;
                glow.rectTransform.sizeDelta = Vector2.one * glowSize * (1f + Mathf.Sin(t * w) * 0.05f);
            }
        }
    }
}
