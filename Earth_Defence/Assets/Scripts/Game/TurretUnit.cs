using UnityEngine;

namespace EarthDef
{
    /// <summary>
    /// 전장의 터렛 1개 (가디언 포함). 쿨다운이 차면 종류(Kind)대로 쏨:
    /// gun 가디언 연사 · rail 관통 포탄 · laser 레이저 · field 가로 장판 · hive 벌 · missile 유도 미사일 · bolt 세로 낙뢰.
    /// 단계가 오르면 그림이 조금 커짐(1 → 1.1 → 1.2).
    /// </summary>
    public class TurretUnit : MonoBehaviour
    {
        public TurretInst t;
        SpriteRenderer sr;
        float cd, chargeT, chargeShotT, kick;
        public double charge;             // 가디언 충전 포인트
        public bool Charging => chargeT > 0;
        public float ChargeK => Charging ? chargeT / Tables.Cf("Charge_Time", 5f) : (float)(charge / Tables.C("Charge_Need", 120));
        public float targetX;
        int muzzle;
        public int shotsFired, fired, extraShots;
        bool IsGuardian => t.row.kind == "gun";
        float baseY, homeX, baseScale = 1f;
        /// <summary>시험용: 대장 카피가 지금 디딘 땅 높이와의 차 (곡면 따라가기 확인) · 마지막 휩쓸기 레이저 시작 · 끝 각</summary>
        public float FootGap => transform.position.y - baseY - (World.V ? World.FloorY(transform.position.x) - World.FloorY(homeX) : 0f);
        public float MoveSpeed => Mathf.Abs(moveVel);
        public static Vector2 LastSweep;

        public void Init(TurretInst inst, Vector2 pos)
        {
            t = inst; inst.unit = this;
            transform.position = pos; baseY = pos.y; targetX = homeX = pos.x;
            sr = gameObject.AddComponent<SpriteRenderer>();
            sr.sprite = IsGuardian ? Art.CostumeBody(Look) : Art.Turret(t.row.art);    // 11-20 코스튬
            sr.sortingOrder = IsGuardian ? 5 : 3;
            cd = IsGuardian ? 0.3f : 0.6f + t.slot * 0.35f;
            if (IsGuardian) { MakeGun(); MakeMount(); }
            else SpawnFx();
            // 11-16 밤 대기 효과 — 받침 그림 + 움직이는 조각 (터렛 6종 모두)
            if (!IsGuardian && TurretIdle.Has(t.row.art) && Tables.Cf("Idle_Fx", 1f) > 0)
            {
                sr.sprite = Art.Turret(TurretIdle.BaseSprite(t.row.art));
                idle = gameObject.AddComponent<TurretIdle>();
                idle.Setup(this, t.row.art);
                headDeg = World.HeadRest; idle.RestAim();
            }
            RefreshTier();
        }

        // ---------- 3차: 스킨 (색 돌리기) · 필살기 ----------
        public int ult;                    // 필살기 게이지 (쏠 때마다 +1)
        public int ults;                   // 필살기 쓴 횟수 (시험용)
        public float UltK => t.skin == null ? 0 : (float)ult / t.skin.ultCharge;

        /// <summary>터렛 색: 스킨 = 색 돌리기 · 돌파(2단계 이상) = 붉게 (2차 수정안 "돌파하면 붉은색" — 스킨보다 먼저)</summary>
        public bool Broken => t.tier >= 2 && !IsGuardian;
        public Color LookColor
        {
            get
            {
                var c = Elem.Color(t.row.elem);
                if (Broken) { Color.RGBToHSV(c, out _, out var s, out var v); return Color.HSVToRGB(Tables.Cf("Break_Hue", 0f), Mathf.Clamp01(Mathf.Max(0.45f, s) * Tables.Cf("Break_Sat", 1.25f)), v); }
                return t.skin != null ? Art.HueShift(c, t.skin.hue, t.skin.sat) : c;
            }
        }
        readonly System.Collections.Generic.Dictionary<SpriteRenderer, Color> addBase = new();
        bool looked;

        void ApplyLook()
        {
            if (IsGuardian || (t.skin == null && !Broken && !looked)) return;   // 한 번도 안 바꿨으면 그대로 (시험장에서 돌파 → 기본으로 돌아오면 원래 색으로)
            looked = true;
            var mat = Art.HueMat; var mpb = new MaterialPropertyBlock();
            float sat = Broken ? Tables.Cf("Break_Sat", 1.25f) * (t.tier >= 3 ? 1.2f : 1f) : t.skin != null ? t.skin.sat : 1f;
            foreach (var r in GetComponentsInChildren<SpriteRenderer>(true))
            {
                if (r.sharedMaterial == Art.AddMat)
                {
                    if (!addBase.ContainsKey(r)) addBase[r] = r.color;
                    var c0 = addBase[r];
                    if (Broken) { Color.RGBToHSV(c0, out _, out var s0, out var v0); var c1 = Color.HSVToRGB(Tables.Cf("Break_Hue", 0f), Mathf.Clamp01(s0 * sat), v0); c1.a = c0.a; r.color = c1; }
                    else r.color = t.skin != null ? Art.HueShift(c0, t.skin.hue, t.skin.sat) : c0;
                    continue;
                }
                if (!mat) continue;
                r.sharedMaterial = mat;
                r.GetPropertyBlock(mpb);
                mpb.SetFloat("_Hue", t.skin != null ? t.skin.hue / 360f : 0f); mpb.SetFloat("_Sat", sat);
                mpb.SetFloat("_SetHue", Broken ? Tables.Cf("Break_Hue", 0f) : -1f);
                r.SetPropertyBlock(mpb);
                if (r == sr || r.transform.parent == transform) r.color = Broken ? (t.tier >= 3 ? new Color(1f, 0.8f, 0.78f) : new Color(1f, 0.88f, 0.86f)) : Color.white;   // 회색 쇠 부분도 살짝 붉게
            }
            if (idle) idle.Tint(LookColor);
        }

        void UltStep(Enemy target)
        {
            if (t.skin == null || Tables.Ci("Ult_On", 1) != 1) return;
            if (++ult < t.skin.ultCharge) return;
            ult = 0; ults++;
            CastUlt(target);
        }

        /// <summary>필살기: 터렛마다 큰 공격 (Skin.xlsx Ult_Rate %ATK)</summary>
        void CastUlt(Enemy target)
        {
            var b = Battle.I; var k = t.skin; double rate = k.ultRate;
            var col = LookColor;
            Fx.Word(Head + Vector2.up * 0.6f, k.ultName, Color.Lerp(col, Color.white, 0.3f));
            Fx.Ring(Head, 2.2f, col); Fx.Glow(Head, 1.2f, new Color(col.r, col.g, col.b, 0.8f), 0.4f);
            Audio.Play(Audio.Sfx.Break);
            var tp = target != null && !target.dead ? target.Pos : World.FieldCenter;
            float ang = Mathf.Atan2(tp.y - Head.y, tp.x - Head.x) * Mathf.Rad2Deg;
            switch (k.ult)
            {
                case "rail": b.Add(new Beam(t, Head, ang, 0.8f, 0.1f, 0.9f, rate / 8)); break;
                case "laser": for (int i = -1; i <= 1; i++) b.Add(new Beam(t, Head, ang + i * 25f, 1.5f, 0.2f, 0.4f, rate, 40f)); break;
                case "drone":
                {
                    if (Tables.Ci("Drone_Slime", 1) == 1)
                    {   // 11-29: 큰 원형 점액 3개
                        float r0 = Tables.Cf("Drone_Slime_R", 1.5f) * t.Area * 1.6f;
                        var used = new System.Collections.Generic.List<Vector2>();
                        for (int i = 0; i < 3; i++)
                        {
                            var p = SlimeClamp(b.CrowdPoint(used, r0 * 1.3f) ?? World.FieldCenter + new Vector2((i - 1) * 2.6f, 0), r0);
                            used.Add(p); b.Add(new SlimePool(t, Head, p, r0, 4f, 0.4f, rate, false, 0.35f + i * 0.1f));
                        }
                        break;
                    }
                    if (World.FieldVert)
                    {   // 8차: 세로 띠 3개 (적 무리 x 와 양옆)
                        float hw = 0.9f * t.Area, x = Mathf.Clamp(b.CrowdX(), World.FieldX0 + hw + 2.4f, World.HalfW - hw - 2.4f);
                        for (int i = -1; i <= 1; i++) b.Add(new Field(t, x + i * 2.4f, hw, 4f, 0.4f, rate));
                        break;
                    }
                    float y = b.CrowdY();
                    for (int i = -1; i <= 1; i++) b.Add(new Field(t, Mathf.Clamp(y + i * 2.4f, World.FieldLo + 1.2f, 8f), 0.9f * t.Area, 4f, 0.4f, rate));
                    break;
                }
                case "hive": for (int i = 0; i < 15; i++) b.Add(new Bee(t, Head + new Vector2(Random.Range(-0.6f, 0.6f), Random.Range(0f, 0.4f)), 5, rate)); break;
                case "missile":
                    for (int i = 0; i < 12; i++)
                    {
                        var from = new Vector2(Random.Range(World.FieldX0 + 0.2f, World.HalfW - 0.5f), World.SpawnY - 0.2f);
                        var m = new Projectile(t, "missile", from, Vector2.down, t.row.speed, rate, 0, 1f) { target = b.RandomEnemy(), turn = 5f, life = 5f, hitR = 0.25f };
                        m.onHit = (p, e) => { Combat.Hit(t, e, rate); Combat.Explode(t, p.pos, 1.1f, rate * 0.6, Elem.Color("fire")); };
                        b.Add(m);
                    }
                    break;
                case "bolt": for (int i = 0; i < 7; i++) b.Add(new Strike(t, Mathf.Lerp(World.FieldX0 + 0.5f, World.HalfW - 0.4f, i / 6f), 0.7f, 1.2f, 0.3f, rate)); break;
                case "cannon":
                {
                    var d = (tp - Head).normalized;
                    var pr = new Projectile(t, "cannonball", Head, d, t.row.speed, rate, 0, 4f) { hitR = 0.8f, life = 3f };
                    pr.onHit = (p, e) =>
                    {
                        Combat.Explode(t, p.pos, 3f, rate, col);
                        foreach (var en in b.enemies) if (!en.dead && Vector2.Distance(en.Pos, p.pos) < 3.2f) en.Knock(Tables.Cf("Knock_Base", 0.6f) * 2.5f);
                    };
                    b.Add(pr);
                    break;
                }
                case "focus":
                {
                    var skip = new System.Collections.Generic.HashSet<Enemy>();
                    for (int i = 0; i < 3; i++) { var e = b.Nearest(Head, t.Range * 1.5f, skip); if (e == null) break; skip.Add(e); b.Add(new FocusBeam(t, e, 5f, t.row.radius * 1.5f)); }
                    break;
                }
                case "vortex": b.Add(new Vortex(t, World.FieldCenter, Vector2.up, 0, 3f, 2.4f, rate, 7f, true)); break;
                case "wheel":
                    for (int i = 0; i < 6; i++)
                    {
                        float a = 30f + i * 24f;
                        b.Add(new FireWheel(t, Head, new Vector2(Mathf.Cos(a * Mathf.Deg2Rad), Mathf.Sin(a * Mathf.Deg2Rad)) * t.row.speed, t.row.radius * t.Area, t.row.hits, t.Duration, t.row.rate));
                    }
                    break;
                case "tesla": for (int i = 0; i < 3; i++) b.Add(new TeslaBolt(t, i == 0 ? target : b.RandomEnemy(), Head, 0.3f + i * 0.15f, 12, t.row.rate, t.row.radius * t.Area)); break;
                // ---------- 11-22 새 타워 필살기 (타워_전체_정리 "제안 성능") ----------
                case "boomerang":
                {
                    var tg = target != null && !target.dead ? target : b.RandomEnemy();
                    if (tg == null) break;
                    var d = (tg.Pos - Head).normalized; float spd = t.row.speed * 1.1f;
                    b.Add(new Boomerang(t, Head, d, spd, t.Range * 1.2f, 1.1f, rate, 3.2f, 1.6f));
                    b.Add(new Boomerang(t, Head, d, spd, t.Range * 1.2f, 1.1f, rate, -3.2f, 1.6f));
                    break;
                }
                case "frost":
                {
                    var at = new Vector2(Mathf.Clamp(tp.x, World.FieldX0 + 2.6f, World.HalfW - 2.6f), Mathf.Clamp(b.CrowdY(), World.FieldLo + 2f, 7f));
                    Frost.Blast(t, at, rate, 2.6f, true);
                    foreach (var e in b.enemies)
                    {
                        if (e.dead || Vector2.Distance(e.Pos, at) > 2.6f + e.radius) continue;
                        if (e.row.IsBoss) e.AddSlow(0.6f, 2.5f, 0.6f); else Combat.Freeze(e, 2.5f);
                    }
                    break;
                }
                case "flame": for (int i = -1; i <= 1; i++) Flame(ang + i * 20f, rate, 1, t.row.radius * t.Area * 1.2f, t.Duration, 0.8f, 1f); break;
                case "saw": b.Add(new SawBlade(t, target != null && !target.dead ? target.Pos : World.FieldCenter, 1.8f, 4f, 0.2f, rate, false, 1.2f)); break;
                case "meteor":
                    for (int i = 0; i < 6; i++)
                    {
                        var e = i == 0 && target != null && !target.dead ? target : b.RandomEnemy();
                        var at = e != null ? e.Pos : World.FieldCenter + Random.insideUnitCircle * 2f;
                        b.Add(new MeteorFall(t, at, t.row.speed * (1 + i * 0.08f), 1.6f, rate, true, 1.1f));
                    }
                    break;
                case "prism": b.PrismOverload(t, rate); break;
            }
        }

        // ---------- 11-16 저녁: 생길 때 톡 커짐 · 빛 · 불꽃 (사용자 "터렛이 생성된 느낌이 필요") ----------
        // 터렛 아래 속성 색 빛 고리는 11-16 밤에 뺌 (사용자 "대기 효과를 넣었으니 하단 강조 효과는 제거")
        public TurretIdle idle;
        /// <summary>다음 발사까지 찬 정도 0~1 (대기 효과가 쏠 때가 가까울수록 세짐)</summary>
        public float Charge01 => 1f - Mathf.Clamp01(cd / Mathf.Max(0.05f, t.Cooldown));
        float popT = -1f;

        void SpawnFx()
        {
            popT = 0f;
            var c = Elem.Color(t.row.elem);
            Fx.Ring((Vector2)transform.position + Vector2.up * 0.5f, 1.1f, c);
            Fx.Glow((Vector2)transform.position + Vector2.up * 0.6f, 0.9f, new Color(c.r, c.g, c.b, 0.8f), 0.4f);
            Fx.Sparks((Vector2)transform.position + Vector2.up * 0.5f, Color.Lerp(c, Color.white, 0.4f), 12, 4.5f, 1.1f, 160f, 90f);
        }

        void Update()
        {
            if (popT < 0f) return;
            popT += Time.deltaTime;
            float k = Mathf.Clamp01(popT / 0.4f);
            float s = k < 1 ? 1 + 2.2f * Mathf.Pow(k - 1, 3) + 1.2f * Mathf.Pow(k - 1, 2) : 1;   // 뒤로 살짝 넘치며 커짐
            transform.localScale = Vector3.one * baseScale * Mathf.Max(0.05f, s);
            if (k >= 1) { popT = -1f; transform.localScale = Vector3.one * baseScale; }
        }

        // ---------- 11-16 오후: 가디언 = 카치건 형태 몸 + 따로 도는 레이저 소총 ----------
        // 총은 뒤 손(Art.GuardianHand)을 축으로 목표 쪽으로 돎 · 목표가 왼쪽이면 몸을 뒤집음 · 쏠 때는 총만 뒤로 밀림(몸은 그대로)
        // 이동은 부드럽게 가속·감속(SmoothDamp) + 가는 쪽으로 살짝 기울고 뒤뚱 (사용자 "방방 거림 · 무게감 없이 가벼움")
        Transform gunRoot, gunT;
        float gunAng = 50f, aimAng = 50f, recoil, moveVel, walkPh, aimT, moveLean, backLean;
        bool faceLeft;
        public bool FaceLeft => faceLeft;
        public float GunAngle => gunAng;

        // ---------- 11-20 코스튬 · 탈것: 탈것을 발밑에 깔고 그만큼 몸을 올림 ----------
        static string Look => SaveData.Cur?.costume ?? "basic";
        MountRig mount;
        public MountRig Mount => mount;
        void MakeMount()
        {
            mount = MountRig.Attach(transform, SaveData.Cur?.mount, 5, Tables.Cf("Mount_Battle_Scale", 1f), true);
            if (mount == null) return;
            transform.position += Vector3.up * mount.lift; baseY += mount.lift;
        }

        void MakeGun()
        {
            gunRoot = new GameObject("GunRoot").transform;
            gunRoot.SetParent(transform, false);
            gunT = new GameObject("Gun").transform;
            gunT.SetParent(gunRoot, false);
            var gs = gunT.gameObject.AddComponent<SpriteRenderer>();
            gs.sprite = Art.CostumeGun(Look); gs.sortingOrder = 7;   // 11-20: 탈것 앞 층(6) 위
            PoseGun();
        }

        Vector2 HandPos => transform.TransformPoint(new Vector3(Art.GuardianHand.x * (faceLeft ? -1 : 1), Art.GuardianHand.y, 0));

        void PoseGun()
        {
            if (!gunRoot) return;
            gunRoot.localPosition = new Vector3(Art.GuardianHand.x * (faceLeft ? -1 : 1), Art.GuardianHand.y, 0);
            gunRoot.localScale = new Vector3(faceLeft ? -1 : 1, 1, 1);
            float lean = transform.localEulerAngles.z;
            gunRoot.localRotation = Quaternion.Euler(0, 0, (faceLeft ? gunAng - 180f : gunAng) - lean);
            gunT.localPosition = new Vector3(-recoil, 0, 0);
        }

        void AimStep(float dt)
        {
            if ((aimT -= dt) <= 0)
            {
                aimT = 0.1f;
                var tg = Battle.I.Nearest(HandPos, t.Range);
                if (tg != null)
                {
                    var d = tg.Pos - HandPos;
                    aimAng = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg;
                    if (aimAng < -90f) aimAng += 360f;
                }
            }
            // 몸 방향: 겨눌 각이 90°를 넘으면 왼쪽 (흔들리지 않게 ±12° 여유)
            if (!faceLeft && aimAng > 102f) { faceLeft = true; sr.flipX = true; gunAng = 180f - gunAng; }
            else if (faceLeft && aimAng < 78f) { faceLeft = false; sr.flipX = false; gunAng = 180f - gunAng; }
            if (mount) { mount.Flip(faceLeft); float dy = mount.Step(dt, moveVel); if (dy != 0) { transform.position += Vector3.up * dy; baseY += dy; } }
            // 높이 겨눌수록 몸을 뒤로 젖힘(최대 14°) · 총은 몸에 대해 62°까지만 듦 → 수직으로 겨눠도 총이 얼굴(주둥이)을 안 가림
            float elevWant = faceLeft ? 180f - aimAng : aimAng;
            backLean = Mathf.MoveTowards(backLean, Mathf.Clamp((elevWant - 45f) * 0.4f, 0f, 14f), 60f * dt);
            float elev = Mathf.Clamp(elevWant, -15f, 62f + backLean);
            gunAng = Mathf.MoveTowardsAngle(gunAng, faceLeft ? 180f - elev : elev, 720f * dt);
            float lean = moveLean + (faceLeft ? -backLean : backLean);
            transform.localRotation = Quaternion.Euler(0, 0, Mathf.LerpAngle(transform.localEulerAngles.z, lean, Mathf.Min(1, 10f * dt)));
            recoil = Mathf.MoveTowards(recoil, 0, 0.5f * dt) * Mathf.Max(0, 1 - 12f * dt);
            PoseGun();
        }

        public void RefreshTier()
        {
            float s = (1 + 0.1f * (t.tier - 1)) * (IsGuardian ? World.BaseS : World.TurretS);   // 12-04 세로 전장 기지 배율 (대장 카피 = Base_Scale · 터렛 = Base_Turret_Scale)
            baseScale = s;
            transform.localScale = Vector3.one * s;
            ApplyLook();
            if (t.tier > 1 || t.skin != null) Fx.Ring((Vector2)transform.position + Vector2.up * 0.8f, 1.2f, LookColor);
        }

        public Vector2 Head => IsGuardian ? (Vector2)gunT.TransformPoint(Art.GunMuzzle)
                                   : idle != null && idle.HasHead ? idle.TipWorld
                                   : (Vector2)transform.position + Vector2.up * Art.TurretHead * transform.localScale.x;
        // ---------- 11-18 사령탑: 머리 45° (쉴 때) → 적 쪽 (사거리 안에 적이 있으면) ----------
        float headDeg = 90f, headWant = 90f, headT;
        public float HeadDeg => headDeg;
        /// <summary>머리가 보는 방향 (머리가 없는 터렛은 위)</summary>
        public Vector2 HeadDir => idle != null && idle.HasHead ? new Vector2(Mathf.Cos(headDeg * Mathf.Deg2Rad), Mathf.Sin(headDeg * Mathf.Deg2Rad)) : Vector2.up;
        float AngleTo(Vector2 p) { var d = p - (Vector2)transform.position - Vector2.up * 0.7f; return World.V ? Mathf.Clamp(Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, 5f, 175f) : Mathf.Clamp(Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, -35f, 115f); }
        void HeadStep(float dt)
        {
            if (idle == null || !idle.HasHead) return;
            if ((headT -= dt) <= 0)
            {
                headT = 0.1f;
                var tg = Battle.I.Nearest(transform.position, t.Range);
                headWant = tg != null ? AngleTo(tg.Pos) : World.HeadRest;
            }
            headDeg = Mathf.MoveTowardsAngle(headDeg, headWant, Tables.Cf("Head_Turn", 240f) * dt);
            idle.SetAim(headDeg);
        }

        public void Step(float dt)
        {
            if (!IsGuardian && kick > 0) { kick -= dt; transform.position = new Vector3(transform.position.x, baseY - 0.06f * kick / 0.1f, 0); }
            if (IsGuardian)
            {
                if (Tables.Ci("Guardian_Fixed", 1) != 1) Move(dt); else stillT += dt;   // 11-18: 대장 카피는 사령실 가운데 고정
                AimStep(dt);
                if (t.Has("stand_crit"))
                {   // 11-29 거점 사격 태세: 켜지는 순간 발밑에 금빛 고리
                    bool on = stillT >= Tables.Cf("Stand_Time", 2f);
                    if (on && !standOn) { Fx.Ring((Vector2)transform.position + Vector2.up * 0.2f, 0.9f, Art.Hex("#ffd45e")); StandOns++; }
                    standOn = on;
                }
            }
            else HeadStep(dt);
            if (t.row.kind == "hive" && t.Has("alarm")) AlarmStep(dt);
            if (t.row.kind == "laser" && (t.Has("mirror") || MirrorDrone.Live.Count > 0)) MirrorKeep();
            if (IsGuardian && Battle.I.lab != null && !Battle.I.lab.guardianFire) return;   // 시험장: 대장 카피 쏘기 끔
            PendStep(dt);       // 11-22 한 발 더 · 다시 치기
            if (IsGuardian) ChargeFxStep(dt);   // 12차 #11 충전 폭주 연출
            if (Charging) { ChargeStep(dt); return; }
            cd -= dt;
            if (cd > 0) return;
            var b = Battle.I;
            var target = b.Nearest(IsGuardian ? HandPos : Head, t.Range);
            if (target == null) { cd = 0.1f; return; }
            if (FocusMissile) { if (lockT != null && !lockT.dead && World.OnField(lockT.Pos)) target = lockT; else lockT = target; }   // 11-29 단일 집중 유도탄
            if (t.copperCharged) { t.copperCharged = false; t.copperUntil = b.time + Tables.Cf("Copper_Window", 1.5f); CopperFires++; Fx.Glow(Head, 0.45f, new Color(1f, 0.85f, 0.4f, 0.8f), 0.25f); }   // 11-29 구리선 전도
            cd = t.Cooldown * (IsGuardian ? b.BurnCdMul : 1f);      // 11-21 버닝 = 공격 속도 x Burn_Rate_Mul
            if (idle) { idle.OnFire(); if (idle.HasHead) { headDeg = headWant = AngleTo(target.Pos); idle.SetAim(headDeg); } }   // 쏠 때는 머리가 적을 봄
            Fire(target);
            fired++;
            for (int i = 0; i < t.Followup; i++) { Queue(Tables.Cf("Followup_Delay", 0.22f) * (i + 1), t.FollowMul); Followups++; }
            if (t.Has("recast_prob") && Combat.R < t.S("recast_prob")) { Queue(Tables.Cf("Recast_Delay", 0.45f), 1); Recasts++; }   // 벼락탑 번개 확장
            UltStep(target);
            kick = 0.1f;
            // 2차 칩 "N% 확률로 한 번 더 쏨" (대장 카피 빼고)
            double ex = b.lo != null ? System.Math.Min(Tables.C("Extra_Shot_Max", 0.5), b.lo.B("extra_shot") / 100.0) : 0;
            if (!IsGuardian && ex > 0 && Combat.R < ex && target != null && !target.dead) { Fire(target); extraShots++; }
            // 12-04 회로 "카피 탄환": 대장 카피가 N% 확률로 총알 한 발 더 (피해 그대로)
            double gs = b.lo != null ? b.lo.B("g_extra") / 100.0 : 0;
            if (IsGuardian && gs > 0 && Combat.R < gs && target != null && !target.dead) { Fire(target); extraShots++; }
        }

        void Move(float dt)
        {
            // 12-03 12차 #2: 범위 Guardian_X_Max 1.5 > 4.3 (바깥 터렛 칸까지) · 지구 곡면(FloorY)을 따라 발이 뜨지 않게
            // 12차 #3: 무게감 = 느린 최고 속도(Guardian_Move 5.8) · 긴 따라붙기(Guardian_Smooth 0.34) · 작은 뒤뚱 · 덜 기울기
            float max = Tables.Cf("Guardian_X_Max", 1.5f) * World.BaseS;   // 12-04: 기지가 줄면 움직이는 범위도
            var p = transform.position;
            p.x = Mathf.SmoothDamp(p.x, Mathf.Clamp(targetX, -max, max), ref moveVel, Tables.Cf("Guardian_Smooth", 0.22f), Tables.Cf("Guardian_Move", 14f), dt);
            float sp = Mathf.Abs(moveVel);
            if (sp < 0.15f) stillT += dt; else stillT = 0f;     // 11-29 거점 사격 태세
            if (sp > 0.25f) walkPh += sp * dt * 1.7f; else walkPh = Mathf.MoveTowards(walkPh, Mathf.Round(walkPh / Mathf.PI) * Mathf.PI, dt * 4f);
            float curve = World.V ? World.FloorY(p.x) - World.FloorY(homeX) : 0f;                 // 곡면 높이 차 (baseY 에는 탈것 높이 · 둥실이 들어 있음)
            p.y = baseY + curve + Mathf.Abs(Mathf.Sin(walkPh)) * Mathf.Min(0.035f, sp * 0.012f);  // 뒤뚱
            transform.position = p;
            moveLean = Mathf.Clamp(-moveVel * 1.1f, -5.5f, 5.5f);                                 // 가는 쪽으로 기움 (AimStep 에서 젖힘과 합쳐 돌림)
        }

        void Fire(Enemy target, double mul = 1)
        {
            var b = Battle.I;
            double R = t.row.rate * mul;                 // 11-22 한 발 더(0.8 · 관통포 0.5) = 피해 배율
            float sc = mul < 0.999 ? 0.8f : 1f;          // 한 발 더는 조금 작게
            Audio.Play(t.row.kind switch
            {
                "rail" => Audio.Sfx.Rail, "laser" => Audio.Sfx.Laser, "field" => Audio.Sfx.Field, "hive" => Audio.Sfx.Bee, "missile" => Audio.Sfx.Missile,
                "bolt" => Audio.Sfx.Bolt, "cannon" => Audio.Sfx.BigBoom, "focus" => Audio.Sfx.Focus, "vortex" => Audio.Sfx.Vortex, "wheel" => Audio.Sfx.Wheel,
                "tesla" => Audio.Sfx.Tesla, "boomerang" => Audio.Sfx.Wheel, "frost" => Audio.Sfx.Missile, "flame" => Audio.Sfx.Laser, "saw" => Audio.Sfx.Tesla,
                "meteor" => Audio.Sfx.BigBoom, "prism" => Audio.Sfx.Upgrade, _ => Audio.Sfx.Gun,
            }, mul < 0.999 ? 0.7f : 1f);
            switch (t.row.kind)
            {
                case "gun": Gun(target, 1, t.row.rate); break;
                case "rail":
                    for (int i = 0; i < t.Shots; i++)
                    {
                        var d = Rot((target.Pos - Head).normalized, (i - (t.Shots - 1) / 2f) * 6f);
                        var pr = new Projectile(t, "shell", Head, d, t.row.speed, R, t.Pierce, sc) { hitR = 0.22f };
                        if (i == 0) Fx.Muzzle(Head, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, Projectile.ShotColor("shell"), 0.9f * sc);
                        bool first = true, skewed = false; int nHit = 0;
                        pr.onHit = (p, e) =>
                        {
                            Combat.Hit(t, e, p.rate * (1 + t.S("pierce_ramp") / 100.0 * nHit));   // 11-29 관통 가속탄: 꿰뚫을 때마다 +20%
                            nHit++;
                            if (!skewed && t.Has("skewer") && nHit >= Tables.Ci("Skewer_Count", 4)) { skewed = true; Skewer(t.S("skewer")); }   // 11-29 꼬치구이
                            if (first && t.Has("split")) Split(p.pos, p.dir, (int)t.S("split"));
                            first = false;
                        };
                        b.Add(pr);
                    }
                    break;
                case "laser":
                {
                    float ang = Mathf.Atan2(target.Pos.y - Head.y, target.Pos.x - Head.x) * Mathf.Rad2Deg;
                    float w = t.row.radius * t.Area * (t.Has("lens") ? Tables.Cf("Lens_Width", 0.5f) : 1f);   // 11-29 수렴 렌즈
                    // 11-29 휘두르기 레이저: 왼쪽 칸 = 왼쪽에서 오른쪽으로 한 번 · 오른쪽 칸 = 반대 (사령탑 배치 = 목표 둘레 ±50도)
                    float sf = float.NaN, st = 0f, smin = float.NaN, smax = float.NaN;
                    if (t.Has("sweep"))
                    {
                        if (World.V)
                        {   // 12-03 12차 #4: 예전 고정 각(160 > 20도)은 바깥 칸에서 반쯤 화면 밖을 훑음 → 화면 왼쪽 끝 ~ 오른쪽 끝(여백 Sweep_Margin_X)을 겨누는 각을 칸마다 계산
                            float pad = Tables.Cf("Sweep_Margin_X", 0.55f);
                            float ty = Mathf.Min(World.SpawnY - 0.8f, Tables.Cf("Sweep_Target_Y", 6.5f));
                            var h = Head;
                            float aL = Mathf.Atan2(ty - h.y, -World.HalfW + pad - h.x) * Mathf.Rad2Deg;
                            float aR = Mathf.Atan2(ty - h.y, World.HalfW - pad - h.x) * Mathf.Rad2Deg;
                            if (Tables.Ci("Sweep_Fit_Screen", 1) != 1) { aL = Tables.Cf("Sweep_From", 135f); aR = Tables.Cf("Sweep_To", 45f); }
                            smin = Mathf.Min(aL, aR); smax = Mathf.Max(aL, aR);
                            sf = aL; st = aR;
                            if (transform.position.x > 0.05f) (sf, st) = (st, sf);
                            LastSweep = new Vector2(sf, st);
                        }
                        else { sf = ang + 50f; st = ang - 50f; }
                    }
                    double fin = Tables.C("Laser_Finish_Rate", 150) * t.S("laser_finish") * mul;          // 11-29 오버차지 피니시
                    b.Add(new Beam(t, Head, ang, t.Duration, t.row.tick, w, R) { sweepFrom = sf, sweepTo = st, sweepMin = smin, sweepMax = smax, finishRate = fin, canMirror = true });
                    int extra = (int)t.S("beam_split");
                    for (int i = 0; i < extra; i++)
                    {
                        float off = ((i % 2 == 0) ? 1 : -1) * 14f * (i / 2 + 1);
                        b.Add(new Beam(t, Head, ang + off, t.Duration, t.row.tick, w * 0.7f, R * Tables.C("Laser_Split_Mul", 0.5)) { sweepFrom = sf, sweepTo = st, sweepOff = off, sweepMin = smin, sweepMax = smax, finishRate = fin * 0.5, canMirror = true });
                    }
                    break;
                }
                case "field":
                {
                    if (Tables.Ci("Drone_Slime", 1) == 1) { DropSlime(R, mul); break; }   // 11-29 기본 개편: 원형 점액질
                    // 11-22 개편: 드론이 가로지르며 감속선 (기본 피해 Drone_Line_Base_Dmg · 장판 공격 카드 line_dmg) · 장판 증폭 = 확률로 1개 더
                    float half = t.row.radius * t.Area;
                    int n = 1 + (int)t.S("count_free");
                    if (t.Has("extra_line") && Combat.R < t.S("extra_line")) { n++; ExtraLines++; }
                    double rate = R * (Tables.C("Drone_Line_Base_Dmg", 1) + t.S("line_dmg") / 100.0);
                    if (World.FieldVert)
                    {   // 8차 "끈끈이 드랍은 세로로": 적 무리 x 에 세로 띠 (여러 개면 오른쪽 · 왼쪽으로 번갈아, 끝에 닿으면 반대쪽)
                        float x0 = World.FieldX0 + half + 0.2f, x1 = World.HalfW - half - 0.1f;
                        float x = Mathf.Clamp(b.CrowdX(), x0, x1);
                        for (int i = 0; i < n; i++)
                        {
                            float off = (i + 1) / 2 * 2.6f * (i % 2 == 1 ? 1 : -1);
                            float xi = x + off;
                            if (xi > x1 || xi < x0) xi = x - off;
                            b.Add(new Field(t, Mathf.Clamp(xi, x0, x1), half, t.Duration, t.Tick, rate, null, true));
                        }
                        break;
                    }
                    float y = Mathf.Clamp(b.CrowdY(), World.FieldLo + half + 0.3f, 7.5f);
                    for (int i = 0; i < n; i++)
                        b.Add(new Field(t, Mathf.Clamp(y + i * 2.6f, World.FieldLo + half + 0.3f, 8.5f), half, t.Duration, t.Tick, rate, null, true));
                    break;
                }
                case "hive":
                {
                    int hits = t.row.hits + (int)t.S("hits");
                    bool wasp = t.Has("wasp");   // 11-29 자폭 말벌: 7번 쏘는 대신 강한 한 방
                    double wr = R * (wasp ? Tables.C("Wasp_Mul", 8) : 1);
                    for (int i = 0; i < t.Shots; i++) b.Add(new Bee(t, Head + new Vector2(Random.Range(-0.4f, 0.4f), 0.1f * i), hits, wr, false, 1f, wasp));
                    // 11-29 작은 벌: 말벌이어도 기본 벌 기준 60% (Hive_Sub_Mul) x 작은 벌 강화
                    double sm = Tables.C("Hive_Sub_Mul", 0.6) * (1 + t.S("sub_dmg") / 100.0);
                    for (int i = 0; i < (int)t.S("sub_bee"); i++) b.Add(new Bee(t, Head + new Vector2(Random.Range(-0.4f, 0.4f), 0.2f), hits, R * sm, false, 0.7f));
                    break;
                }
                case "missile":
                    for (int i = 0; i < t.Shots; i++)
                    {
                        // 12-03 12차 #10: 단일 집중 유도탄은 첫 발이 바깥 칸에서 화면 밖으로 나가 사라지던 헛발 → 목표를 바로 겨눔 · 펼침 10도 · 빨리 꺾음
                        bool focus = FocusMissile && Tables.Ci("Focus_Missile_Aim", 1) == 1;
                        var d = focus ? Rot((target.Pos - Head).normalized, (i - (t.Shots - 1) / 2f) * 10f)
                                      : Rot(HeadDir, (i - (t.Shots - 1) / 2f) * 25f);   // 11-18: 머리(45°) 쪽으로 나감
                        bool arc = t.Has("arc");   // 11-29 고공 선회 가속: 바깥으로 크게 꺾여 나가 천천히 돌아옴
                        if (arc)
                        {   // 12차 #10: 집중 유도탄 + 바깥 칸이면 벽 쪽이 아니라 전장 안쪽으로만 꺾음 (Rot 은 반시계 — 왼쪽 칸은 -, 오른쪽 칸은 +)
                            float px = transform.position.x;
                            int side = focus && Mathf.Abs(px) > 1.8f ? (px < 0 ? -1 : 1) : ((fired + i) % 2 == 0 ? 1 : -1);
                            d = Rot(d, side * Tables.Cf("Missile_Arc_Deg", 75f));
                        }
                        float turn = focus ? (arc ? 2.4f : 8.5f) : (arc ? 1.2f : 4.5f);
                        var m = new Projectile(t, mul < 0.999 ? "mini_missile" : "missile", Head, d, t.row.speed, R, 0, 1f)
                            { target = target, turn = turn, turnUp = arc ? 3f : 0f, life = arc ? 7f : 5f, hitR = 0.25f, lockOnly = FocusMissile };
                        Fx.Sparks(Head, Projectile.ShotColor("missile"), 4, 2.5f, 0.9f, 80f, -90f + Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg - 90f);
                        double k = mul;
                        m.onHit = (p, e) => MissileHit(p.pos, e, k, 1 + t.S("arc") / 100.0 * Mathf.Clamp01(p.age / Tables.Cf("Missile_Arc_Time", 1.6f)));
                        b.Add(m);
                    }
                    break;
                case "cannon":
                    for (int i = 0; i < t.Shots; i++)
                    {
                        var d = Rot((target.Pos - Head).normalized, (i - (t.Shots - 1) / 2f) * 9f);
                        // 11-16 저녁 사용자 "발사체 크기 2배" · 11-29 철갑 적색 포탄 = 작고 빨갛고 빠름
                        bool ap = t.Has("ap_shell");
                        // 11-30 발사체 v2: 철갑 포탄은 전용 그림 cannonball_ap (그림이 이미 빨강 · 금색이라 덧칠 안 함)
                        var pr = new Projectile(t, ap ? "cannonball_ap" : "cannonball", Head, d, t.row.speed * (ap ? 1.3f : 1f), R, t.Pierce, (ap ? 1.15f : 2f) * sc) { hitR = ap ? 0.3f : 0.42f, life = 2.5f };
                        if (i == 0) Fx.Muzzle(Head, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, ap ? Art.Hex("#ff6a5a") : Projectile.ShotColor("cannonball"), 1.2f * sc);
                        bool first = true; double k = mul;
                        pr.onHit = (p, e) => { CannonHit(p.pos, p.dir, e, first, k); first = false; };
                        b.Add(pr);
                    }
                    break;
                case "focus":
                {
                    float w = t.row.radius * t.Area;
                    b.Add(new FocusBeam(t, target, t.Duration, w) { rateMul = mul });
                    int extra = (int)t.S("beams");
                    var skip = new System.Collections.Generic.HashSet<Enemy> { target };
                    for (int i = 0; i < extra; i++)
                    {
                        var e2 = b.Nearest(Head, t.Range, skip); if (e2 == null) break; skip.Add(e2);
                        b.Add(new FocusBeam(t, e2, t.Duration, w * 0.8f, target) { rateMul = mul });
                    }
                    break;
                }
                case "vortex":
                {
                    float spd = t.row.speed, pull = 3.6f * (1 + (float)t.S("pull_pow") / 100f);   // 11-16 저녁 "끌어들이는 효과를 조금 더 강하게" 2.4 → 3.6
                    for (int i = 0; i < t.Shots; i++)
                    {
                        var d = Rot((target.Pos - Head).normalized, (i - (t.Shots - 1) / 2f) * 18f + (mul < 0.999 ? 14f : 0f));
                        b.Add(new Vortex(t, Head + d * 0.3f, d, spd, t.Duration, t.row.radius * t.Area * sc, R, pull));
                    }
                    if (t.Has("mini_vortex") && mul >= 0.999 && Combat.R < t.S("mini_vortex"))
                    {   // 11-29 소형 소용돌이 2개
                        MiniVortexes++;
                        var d0 = (target.Pos - Head).normalized;
                        float mr = t.row.radius * t.Area * Tables.Cf("Mini_Vortex_R", 0.6f) * (1 + (float)t.S("mini_area") / 100f);
                        for (int s2 = -1; s2 <= 1; s2 += 2)
                        {
                            var dm = Rot(d0, s2 * 25f);
                            b.Add(new Vortex(t, Head + dm * 0.3f, dm, spd * 1.1f, t.Duration * 0.8f, mr, R * Tables.C("Mini_Vortex_Mul", 0.5), pull * 0.7f, false, true));
                        }
                    }
                    Fx.Glow(Head, 0.6f, new Color(0.8f, 0.7f, 1f, 0.7f), 0.2f);
                    break;
                }
                case "wheel":
                {
                    float spd = t.row.speed * (1 + (float)t.S("speed") / 100f);
                    int hits = Mathf.RoundToInt(t.row.hits * (1 + (float)t.S("hits_pct") / 100f) + (float)t.S("hits"));
                    for (int i = 0; i < t.Shots; i++)
                    {
                        var d = Rot((target.Pos - Head).normalized, (i - (t.Shots - 1) / 2f) * 30f + Random.Range(-12f, 12f) + (mul < 0.999 ? 25f : 0f));
                        b.Add(new FireWheel(t, Head, d * spd, t.row.radius * t.Area * sc, hits, t.Duration, R));
                    }
                    Fx.Sparks(Head, Art.Hex("#ffb35c"), 6, 3f, 1f, 120f, 90f);
                    break;
                }
                case "tesla":
                {
                    bool oc = t.Has("overcharge");
                    float charge = t.row.dur + (oc ? 0.5f : 0f);
                    float rad = t.row.radius * t.Area * (oc ? 1.4f : 1f);
                    int bs = (int)t.S("bounce_step");   // 11-29 전기 체인 확장: 1장 +2 · 2장 +3
                    int bounces = t.row.hits + (int)t.S("bounce") + (int)t.S("bounce_free") + (bs <= 0 ? 0 : bs + 1);
                    int n = 1 + (int)t.S("shots_free");
                    for (int i = 0; i < n; i++)
                    {
                        var tg = i == 0 ? target : (b.RandomEnemy() ?? target);
                        b.Add(new TeslaBolt(t, tg, Head, charge + i * 0.12f, bounces, R, rad));
                    }
                    if (t.Has("mini_bolt") && mul >= 0.999 && Combat.R < t.S("mini_bolt"))
                    {   // 11-29 보조 번개 방출 (60% 피해)
                        MiniBolts++;
                        var tg2 = b.RandomEnemyNear(target.Pos, 8f, target) ?? b.RandomEnemy() ?? target;
                        b.Add(new TeslaBolt(t, tg2, Head, charge * 0.6f + 0.1f, t.row.hits, R * Tables.C("Tesla_Mini_Mul", 0.6) * (1 + t.S("mini_dmg") / 100.0), rad * 0.7f));
                    }
                    break;
                }
                case "bolt":
                {
                    if (Tables.Ci("Bolt_Single", 1) == 1) { BoltSingle(target, R, sc); break; }   // 11-29 기본 개편: 단발 강타
                    float w = t.row.radius * 2 * t.Area * sc;
                    float x0 = target.Pos.x;
                    for (int i = 0; i < t.Shots; i++)
                    {
                        float x = i == 0 ? x0 : (b.RandomEnemy()?.Pos.x ?? x0 + (i % 2 == 0 ? 1 : -1) * 1.5f * i);
                        b.Add(new Strike(t, x, w, t.Duration, t.row.tick, R));
                    }
                    break;
                }
                // ---------- 11-22 새 타워 6종 ----------
                case "boomerang": ThrowBoomerang(target, mul); break;
                case "frost":
                {
                    var d = (target.Pos - Head).normalized;
                    var pr = new Projectile(t, "frost_ball", Head, d, t.row.speed, R, 0, sc) { hitR = 0.3f, life = 2.5f, target = target, turn = 2.5f };
                    Fx.Muzzle(Head, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, Art.Hex("#9fe8ff"), 1f * sc);
                    float rad = t.row.radius * t.Area * sc;
                    pr.onHit = (p, e) => Frost.Blast(t, p.pos, p.rate, rad);
                    b.Add(pr);
                    break;
                }
                case "flame":
                {
                    var d = (target.Pos - Head).normalized;
                    float ang = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg + (mul < 0.999 ? 10f : 0f);
                    Flame(ang, R, mul, t.row.radius * t.Area, t.Duration);
                    break;
                }
                case "saw":
                {
                    var d = (target.Pos - Head).normalized;
                    var pr = new Projectile(t, "saw", Head, d, t.row.speed, R, 0, 0.45f * sc) { hitR = 0.3f, life = 2f, target = target, turn = 4f };
                    double tr = Tables.C("Saw_Tick_Rate", 48) * (1 + t.S("tick_dmg") / 100.0) * mul;
                    float rad = t.row.radius * t.Area * sc;
                    pr.onHit = (p, e) => { Combat.Hit(t, e, p.rate); b.Add(new SawBlade(t, p.pos, rad, t.Duration, t.Tick, tr)); };
                    b.Add(pr);
                    break;
                }
                case "meteor": b.Add(new MeteorVolley(t, target, mul)); break;
                case "prism": b.PrismPulse(t); break;
            }
        }

        public static int ExtraLines, Recasts, Followups;   // 시험용
        // ---------- 11-22 "쏜 뒤 한 발 더" · 다시 치기 · 바로 다시 던지기 ----------
        readonly System.Collections.Generic.List<float> pendT = new();
        readonly System.Collections.Generic.List<double> pendMul = new();
        void Queue(float delay, double mul) { pendT.Add(delay); pendMul.Add(mul); }
        void PendStep(float dt)
        {
            for (int i = pendT.Count - 1; i >= 0; i--)
            {
                pendT[i] -= dt;
                if (pendT[i] > 0) continue;
                double m = pendMul[i]; pendT.RemoveAt(i); pendMul.RemoveAt(i);
                var tg = Battle.I.Nearest(Head, t.Range);
                if (FocusMissile && lockT != null && !lockT.dead) tg = lockT;
                if (tg != null) Fire(tg, m);
            }
        }

        // ---------- 11-29 강화 카드 6축 ----------
        float stillT, alarmCd, alarmScan; bool standOn; Enemy lockT;
        /// <summary>대장 카피가 멈춰 있던 시간 (거점 사격 태세)</summary>
        public float StillSec => stillT;
        /// <summary>대장 카피가 좌우로 움직이는 중 (이동 충전)</summary>
        public bool Moving => Mathf.Abs(moveVel) > 0.3f;
        bool FocusMissile => t.row.kind == "missile" && t.Has("focus_missile");
        public static int StandOns, Skewers, Alarms, Doubles, ExtraBolts, ArcParas, Dominoes, CloseHits, ApHits, MiniVortexes, MiniBolts, CopperFires, Shotguns, MeltCools;   // 시험용
        /// <summary>쿨타임 더하기 (집중 빔 과열)</summary>
        public void AddCd(float sec) { cd = Mathf.Max(cd, 0f) + sec; }

        /// <summary>관통포 꼬치구이 보너스: 장전 쿨타임 k 만큼 돌려받음 + 타워에 전용 효과</summary>
        void Skewer(double k)
        {
            Skewers++;
            cd = Mathf.Max(0f, cd - t.Cooldown * (float)k);
            var c = Art.Hex("#ffa860");
            Fx.Ring((Vector2)transform.position + Vector2.up * 0.7f, 1.4f, c);
            Fx.Glow((Vector2)transform.position + Vector2.up * 0.7f, 1.0f, new Color(c.r, c.g, c.b, 0.85f), 0.35f);
            Fx.Sparks((Vector2)transform.position + Vector2.up * 0.7f, Color.Lerp(c, Color.white, 0.4f), 10, 4.5f, 1f);
            Fx.Word(Head + Vector2.up * 0.5f, "꼬치구이!", Color.Lerp(c, Color.white, 0.3f));
            Audio.Play(Audio.Sfx.Upgrade, 0.6f);
        }

        /// <summary>벌집 긴급 개방: 적이 기지 가까이(Pos_Near_Y 아래) 오면 쿨타임 무시하고 붉은 벌 출격 (Hive_Alarm_Cd 마다)</summary>
        void AlarmStep(float dt)
        {
            if ((alarmCd -= dt) > 0) return;
            if ((alarmScan -= dt) > 0) return;
            alarmScan = 0.25f;
            bool danger = false; float nearY = Tables.Cf("Pos_Near_Y");
            foreach (var e in Battle.I.enemies) if (!e.dead && World.OnField(e.Pos) && e.VY < nearY) { danger = true; break; }
            if (!danger) return;
            alarmCd = Tables.Cf("Hive_Alarm_Cd", 120f); Alarms++;
            bool wasp = t.Has("wasp");
            double rate = t.row.rate * (wasp ? Tables.C("Wasp_Mul", 8) : 1);
            int n = Tables.Ci("Hive_Alarm_Bees", 5), hits = t.row.hits + (int)t.S("hits");
            for (int i = 0; i < n; i++) Battle.I.Add(new Bee(t, Head + new Vector2(Random.Range(-0.5f, 0.5f), 0.1f * i), hits, rate, false, 1f, wasp, true));
            Fx.Word(Head + Vector2.up * 0.6f, "비상 출격!", Art.Hex("#ff8a8a"));
            Fx.Ring(Head, 1.2f, Art.Hex("#ff8a8a"));
            Audio.Play(Audio.Sfx.Bee);
        }

        /// <summary>레이저 광자 거울: 카드 장수만큼 거울을 띄워 둠</summary>
        void MirrorKeep()
        {
            int want = (int)t.S("mirror"), have = 0;
            foreach (var m in MirrorDrone.Live) if (m.src == t && !m.dead) have++;
            for (int i = have; i < want; i++) Battle.I.Add(new MirrorDrone(t, i));
            if (have > want) for (int i = MirrorDrone.Live.Count - 1; i >= 0 && have > want; i--) if (MirrorDrone.Live[i].src == t) { MirrorDrone.Live[i].Kill(); have--; }   // 시험장에서 카드를 뺐을 때
        }
        /// <summary>군집 지휘: 남은 쿨다운 k 만큼 줄임</summary>
        public void CutCd(double k) { if (cd > 0) cd *= (float)(1 - k); }

        void ThrowBoomerang(Enemy target, double mul)
        {
            var b = Battle.I;
            var d = (target.Pos - Head).normalized;
            float spd = t.row.speed * (1 + (float)t.S("speed") / 100f), r = t.row.radius * t.Area;
            double rate = t.row.rate * mul;
            bool twin = t.Has("twin_arc");
            var bm = new Boomerang(t, Head, d, spd, t.Range, r, rate, twin ? 2.0f : 0f, mul < 0.999 ? 0.85f : 1f);
            if (t.Has("instant_recast"))
                bm.onHome = () => { if (Combat.R < t.S("instant_recast")) { var tg = Battle.I.Nearest(Head, t.Range); if (tg != null) { Recasts++; Fire(tg); } } };
            b.Add(bm);
            if (twin) b.Add(new Boomerang(t, Head, d, spd, t.Range, r * 0.9f, rate * Tables.C("Boomerang_Twin_Mul", 0.8), -2.0f, 0.85f));
        }

        /// <summary>용암 화염방사기: 일직선 불길 + 지나간 길에 화상 지대 (용암 웅덩이 = 피해 +60% · 둔화 · 열기 증폭 = 취약)</summary>
        void Flame(float ang, double rate, double mul, float width, float dur, float zoneR = 0, float zoneTimeAdd = 0)
        {
            var b = Battle.I;
            float len = Mathf.Min(22f, t.Range * (1 + (float)t.S("area") / 200f));
            b.Add(new Beam(t, Head, ang, dur, t.Tick > 0 ? t.Tick : 0.2f, width, rate, 0, false, len, true));
            Fx.Muzzle(Head, ang, Art.Hex("#ff8a3d"), 1.1f);
            bool lava = t.Has("lava_pool");
            double zr0 = Tables.C("Flame_Zone_Rate", 35) * (1 + t.S("burn_dmg") / 100.0) * (lava ? 1.6 : 1) * mul;
            float zt = dur + Tables.Cf("Flame_Zone_Time", 3f) * (1 + (float)t.S("burn_dur") / 100f) + zoneTimeAdd;
            float zr = zoneR > 0 ? zoneR : Mathf.Max(0.45f, width * 0.85f);
            var dir = new Vector2(Mathf.Cos(ang * Mathf.Deg2Rad), Mathf.Sin(ang * Mathf.Deg2Rad));
            var col = lava ? Art.Hex("#ff6a2a") : Art.Hex("#ff9440");
            for (float a = zr + 0.4f; a < len; a += zr * 2f)
            {
                var p = Head + dir * a;
                if (!World.OnField(p) || p.y < World.FieldLo) continue;
                b.Add(new Zone(t, p, zr, zt, 0.5f, zr0, col, lava ? 0.25f : 0f) { alpha = 0.32f, vuln = t.S("burn_vuln") / 100.0 });
            }
        }

        // ---------- 가디언 ----------
        void Gun(Enemy target, double mul, double rate, bool chargeShot = false)
        {
            var b = Battle.I;
            muzzle = 1 - muzzle;
            recoil = 0.07f; PoseGun();
            int shots = 1 + (int)t.S("shots") + (int)t.S("shots_free");
            bool sg = t.Has("shotgun") && !chargeShot;      // 11-29 근접 샷건: 부채꼴 산탄 10발
            if (sg) { shots += Tables.Ci("Shotgun_Pellets", 10) - 1; Shotguns++; }
            if (chargeShot) shots = Mathf.CeilToInt(shots * (1 + (float)t.S("charge_shots") / 100f)) + (int)t.S("charge_add");   // 11-29 충전탄 추가
            float gap = sg ? Tables.Cf("Shotgun_Spread", 70f) / Mathf.Max(1, shots - 1) : 5f;
            var from = Head;
            var dir = (target.Pos - from).normalized;
            if (chargeShot) Audio.Play(Audio.Sfx.Gun, 0.8f);
            Fx.Muzzle(from, Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg, Projectile.ShotColor(chargeShot ? "bullet_charge" : "bullet"), chargeShot ? 1.3f : 0.9f);
            for (int i = 0; i < shots; i++)
            {
                var d = Rot(dir, (i - (shots - 1) / 2f) * gap);
                var pr = new Projectile(t, chargeShot ? "bullet_charge" : "bullet", from, d, t.row.speed, rate * mul, t.Pierce + (chargeShot ? 3 : 0), 1f);
                if (sg) { pr.life = t.Range / Mathf.Max(1f, t.row.speed) * Tables.Cf("Shotgun_Life_Mul", 1f); pr.onEnd = p => { if (p.life <= 0) Fx.Puff(p.pos, 0.22f); }; }   // 가까이에서만 — 12차 #9: 1.15 > 1 (사거리 끝에서 사라짐 + 작은 연기)
                pr.onHit = (p, e) =>
                {
                    Combat.Hit(t, e, p.rate);
                    if (t.Has("charge") && !Charging) charge += Tables.C("Charge_Per_Hit", 1) * (1 + t.S("charge_speed") / 100.0 + (Moving ? t.S("charge_move") / 100.0 : 0));   // 11-29 이동 충전
                };
                b.Add(pr);
            }
            shotsFired++;
            if (t.Has("charge") && charge >= Tables.C("Charge_Need", 120)) { charge = 0; chargeT = Tables.Cf("Charge_Time", 5f); ChargeBurstStart(); }
        }

        // ---------- 12-03 12차 #11: 충전 사격 발동 = "초사이언처럼 기운이 팡팡팡" ----------
        // 발동 순간 금빛 고리 3번(0 · 0.14 · 0.28초, 점점 크게) + "충전 폭주!" + 살짝 흔들림 · 충전 중 5초 동안 몸 뒤 금빛 오라가 일렁이고 발밑에서 불티가 솟음
        int chargeBursts; float chargeBurstT, chargeSparkT; SpriteRenderer chargeAura;
        public static int ChargeBurstCount;   // 시험용: 터진 금빛 고리 수
        public bool AuraOn => chargeAura && chargeAura.enabled;
        static bool ChargeFxOn => Tables.Ci("Charge_Burst_Fx", 1) == 1;
        Vector2 BodyCenter => transform.TransformPoint(new Vector3(0, 0.8f, 0));
        void ChargeBurstStart()
        {
            if (!ChargeFxOn) return;
            chargeBursts = 3; chargeBurstT = 0f; chargeSparkT = 0f;
            Fx.Word(Head + Vector2.up * 0.9f, L.T("charge_burst"), Art.Hex("#ffe45c"));
            Fx.Shake(0.055f, 0.16f);
            Audio.Play(Audio.Sfx.Break, 0.85f);
            if (!chargeAura)
            {
                var g = new GameObject("ChargeAura"); g.transform.SetParent(transform, false); g.transform.localPosition = new Vector3(0, 0.8f, 0);
                chargeAura = g.AddComponent<SpriteRenderer>(); chargeAura.sprite = Art.Fx("glow"); chargeAura.sortingOrder = 4; Art.Additive(chargeAura);
            }
            chargeAura.enabled = true;
        }
        void ChargeFxStep(float dt)
        {
            if (chargeBursts > 0 && (chargeBurstT -= dt) <= 0)
            {
                int idx = 3 - chargeBursts; chargeBursts--; chargeBurstT = 0.14f; ChargeBurstCount++;
                float r = 1.05f + 0.5f * idx; var c = BodyCenter;
                Fx.Ring(c, r, Art.Hex("#ffe45c"));
                Fx.Glow(c, r * 0.75f, new Color(1f, 0.85f, 0.25f, 0.85f), 0.25f);
                Fx.Sparks(c, Art.Hex("#fff18a"), 14, 5.2f, 1.05f, 150f, 90f);
                if (idx > 0) Audio.Play(Audio.Sfx.Upgrade, 0.55f + idx * 0.1f);
            }
            if (!chargeAura || !chargeAura.enabled) return;
            if (!Charging) { chargeAura.enabled = false; return; }
            float tt = Time.time, k = Tables.Cf("Charge_Aura_Size", 2f);
            chargeAura.transform.localScale = new Vector3((1.25f + 0.16f * Mathf.Sin(tt * 28f)) * k, (1.65f + 0.22f * Mathf.Cos(tt * 33f)) * k, 1);
            var ac = Art.Hex("#ffd84a"); ac.a = 0.55f + 0.27f * (0.5f + 0.5f * Mathf.Sin(tt * 19f)); chargeAura.color = ac;
            if ((chargeSparkT -= dt) <= 0) { chargeSparkT = 0.16f; Fx.Sparks((Vector2)transform.position + Vector2.up * 0.1f, Art.Hex("#ffe97a"), 5, 4.0f, 0.8f, 65f, 90f); }
        }

        void ChargeStep(float dt)
        {
            chargeT -= dt; chargeShotT -= dt;
            if (chargeShotT > 0) return;
            chargeShotT = Tables.Cf("Charge_Interval", 0.1f);
            var target = Battle.I.Nearest(Head, t.Range);
            if (target != null) Gun(target, Tables.C("Charge_Mul", 5), t.row.rate, true);
        }

        // ---------- 관통포 · 미사일 갈래 ----------
        void Split(Vector2 at, Vector2 dir, int n)
        {
            double rate = t.row.rate * 0.4 * (1 + t.S("split_dmg") / 100.0);
            for (int i = 0; i < n; i++)
            {
                var d = Rot(dir, (i - (n - 1) / 2f) * 28f);
                var pr = new Projectile(t, "shell", at + d * 0.3f, d, t.row.speed * 0.8f, rate, (int)t.S("split_pierce"), 0.55f) { life = 1.2f };   // 11-29 분열 숙련 관통 +2
                pr.onHit = (p, e) => Combat.Hit(t, e, p.rate, false);
                Battle.I.Add(pr);
            }
        }

        void MissileHit(Vector2 at, Enemy e, double mul, double extra = 1)
        {
            if (FocusMissile)
            {   // 11-29 단일 집중 유도탄: 폭발 대신 직격 한 방 (3차: + 작은 충격파)
                Combat.Hit(t, e, (t.row.rate + t.row.rate2) * Tables.C("Missile_Focus_Mul", 1.8) * mul * extra);
                // 12-01 3차 보정: 직격 + 작은 충격파 (반지름 0.65배 · Rate2 의 65%)
                float fr = t.row.radius * t.Area * 0.65f * (float)(mul < 1 ? 0.6 : 1);
                Combat.Explode(t, at, fr, t.row.rate2 * 0.65 * mul * extra, Elem.Color("fire"));
                return;
            }
            Combat.Hit(t, e, t.row.rate * mul * extra);
            float r = t.row.radius * t.Area * (float)(mul < 1 ? 0.6 : 1);
            Combat.Explode(t, at, r, t.row.rate2 * mul * extra, Elem.Color("fire"));
            if (mul >= 1 && t.Has("split"))
            {
                int n = (int)t.S("split");
                for (int i = 0; i < n; i++)
                {
                    // 11-16: 맞은 자리에서 튀어나오던 것 → 미사일 터렛에서 발사해 맞은 자리 근처 적을 쫓음
                    var d = Rot(HeadDir, (i - (n - 1) / 2f) * 22f);
                    var m = new Projectile(t, "mini_missile", Head, d, t.row.speed * 0.9f, 0, 0, 1f) { turn = 6f, life = 4f, hitR = 0.18f, target = Battle.I.Nearest(at, 4f) };
                    double k = 0.4 * (1 + t.S("split_dmg") / 100.0);
                    m.onHit = (p, en) => MissileHit(p.pos, en, k);
                    Battle.I.Add(m);
                }
            }
            if (mul >= 1 && t.Has("fire_zone"))
                Battle.I.Add(new Zone(t, at, 1.0f * t.Area, 5f, 0.5f, 30, Elem.Color("fire")));
        }

        // ---------- 쾅쾅 대포 (2차) ----------
        /// <summary>포탄이 맞으면: 충격 피해 + 둥근 폭발(Rate2) + 폭발 안 적을 위로 밀어냄 · 첫 적중에 산탄 · 기뢰</summary>
        void CannonHit(Vector2 at, Vector2 dir, Enemy e, bool first, double mul = 1)
        {
            float close = 1f;   // 11-29 초근접 영거리 포격: 사거리 절반 안에서 가까울수록 최대 +close_bonus%
            if (t.Has("close_bonus"))
            {
                float dd = Vector2.Distance(transform.position, at), half = t.Range * 0.5f;
                close = 1f + (float)t.S("close_bonus") / 100f * Mathf.Clamp01(1f - dd / Mathf.Max(0.1f, half));
                if (close > 1.001f) CloseHits++;
            }
            if (t.Has("ap_shell"))
            {   // 11-29 철갑 적색 포탄: 폭발 · 밀어내기 없이 직격 3배
                Combat.Hit(t, e, t.row.rate * Tables.C("Cannon_AP_Mul", 3) * mul * close);
                Fx.Burst(at, 0.45f, Art.Hex("#ff6a5a")); ApHits++;
            }
            else
            {
                Combat.Hit(t, e, t.row.rate * mul * close);
                float r = t.row.radius * t.Area * (mul < 0.999 ? 0.8f : 1f);
                Combat.Explode(t, at, r, t.row.rate2 * mul * close, Art.Hex("#ffcf6b"));
                float kn = Tables.Cf("Knock_Base", 0.6f) * t.row.knock * (1 + (float)t.S("knock") / 100f) * close;
                knocked.Clear();
                foreach (var en in Battle.I.enemies) if (!en.dead && Vector2.Distance(en.Pos, at) <= r + en.radius) { en.Knock(kn); knocked.Add(en); }
                if (t.Has("bowling")) Bowl(kn, mul);
            }
            if (!first || mul < 0.999) return;
            int sc = (int)t.S("scatter");
            if (sc > 0)
            {
                double sr = Tables.C("Scatter_Rate", 60) * (1 + t.S("scatter_dmg") / 100.0);
                for (int i = 0; i < sc; i++)
                {
                    var d = Rot(dir, (i - (sc - 1) / 2f) * (60f / Mathf.Max(1, sc - 1)));
                    var pr = new Projectile(t, "shell", at + d * 0.3f, d, t.row.speed * 1.2f, sr, 3, 0.5f) { life = 0.7f, hitR = 0.16f };
                    pr.onHit = (p, en) => Combat.Hit(t, en, p.rate, false);
                    Battle.I.Add(pr);
                }
            }
            int mines = (int)t.S("mines");
            for (int i = 0; i < mines; i++)
            {
                float a = (i / (float)mines) * Mathf.PI * 2 + Random.Range(0f, 0.6f);
                Battle.I.Add(new Mine(t, at, new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * 2.2f, Tables.C("Mine_Rate", 120) * (1 + t.S("mine_dmg") / 100.0), t.Has("mine_knock")));
            }
        }

        // ---------- 11-29 볼링 포탄 · 원형 점액 · 단발 낙뢰 ----------
        static readonly System.Collections.Generic.List<Enemy> knocked = new(), bowlNext = new(), bowlWave = new();
        static readonly System.Collections.Generic.HashSet<Enemy> bowlSet = new();
        /// <summary>볼링 포탄: 밀려난 적이 뒤의 적과 부딪히면 그 적도 밀리고 피해 (Bowl_Depth 단계까지)</summary>
        void Bowl(float kn, double mul)
        {
            bowlSet.Clear(); bowlWave.Clear();
            foreach (var k in knocked) { bowlSet.Add(k); bowlWave.Add(k); }
            double br = Tables.C("Bowl_Rate", 60) * t.S("bowling") * mul;
            int depth = Tables.Ci("Bowl_Depth", 2);
            float push = kn;
            var list = Battle.I.enemies;
            for (int dpt = 0; dpt < depth && bowlWave.Count > 0; dpt++)
            {
                push *= 0.7f; bowlNext.Clear();
                foreach (var k in bowlWave)
                {
                    if (k.dead) continue;
                    for (int i = 0; i < list.Count; i++)
                    {
                        var o = list[i];
                        if (o.dead || bowlSet.Contains(o)) continue;
                        float rr = o.radius + k.radius + 0.35f;
                        if ((o.Pos - k.Pos).sqrMagnitude > rr * rr) continue;
                        bowlSet.Add(o); bowlNext.Add(o); Dominoes++;
                        o.Knock(push);
                        Combat.Hit(t, o, br, false, true);
                        Fx.Hit(o.Pos, 0.6f);
                    }
                }
                bowlWave.Clear(); bowlWave.AddRange(bowlNext);
            }
        }

        /// <summary>끈끈이 드론 원형 점액: 적이 가장 몰린 곳에 본 점액 + 보조 점액 (서로 겹치지 않게)</summary>
        void DropSlime(double R, double mul)
        {
            var b = Battle.I;
            float r0 = Tables.Cf("Drone_Slime_R", 1.5f) * t.Area;
            float rs = r0 * Tables.Cf("Drone_Sub_R_Mul", 0.75f) * (1 + (float)t.S("sub_area") / 100f);
            int nMain = 1 + (int)t.S("count_free"), nSub = (int)t.S("sub_slime");
            double rate = R * Tables.C("Drone_Slime_Base_Dmg", 1) + t.S("slime_dmg") * mul;
            var used = new System.Collections.Generic.List<Vector2>();
            float fly = Tables.Cf("Drone_Fly_Slime", 0.45f);
            for (int i = 0; i < nMain + nSub; i++)
            {
                bool sub = i >= nMain; float rr = sub ? rs : r0;
                var p = b.CrowdPoint(used, rr * 1.4f) ?? b.RandomEnemy()?.Pos ?? World.FieldCenter + Random.insideUnitCircle * 2f;
                p = SlimeClamp(p, rr);
                used.Add(p);
                b.Add(new SlimePool(t, Head, p, rr, t.Duration, t.Tick, rate, sub, fly + i * 0.08f));
            }
        }

        static Vector2 SlimeClamp(Vector2 p, float r)
        {
            float x0 = Mathf.Max(World.FieldX0, -World.HalfW) + r * 0.6f, x1 = World.HalfW - r * 0.6f;
            float y0 = World.FieldLo + r * 0.5f, y1 = World.FadeTop - 0.6f;
            return new Vector2(Mathf.Clamp(p.x, x0, Mathf.Max(x0, x1)), Mathf.Clamp(p.y, y0, Mathf.Max(y0, y1)));
        }

        /// <summary>벼락탑 단발 강타: 목표 줄에 쾅 + 이중 낙뢰 · 추가 낙뢰(다른 적 줄) · 쌍둥이 아크(두 줄 사이 마비)</summary>
        void BoltSingle(Enemy target, double R, float sc)
        {
            var b = Battle.I;
            float w = t.row.radius * 2 * t.Area * sc;
            var xs = new System.Collections.Generic.List<float> { target.Pos.x };
            for (int i = 1; i < t.Shots; i++) xs.Add(OtherX(xs, w));
            if (t.Has("double_bolt") && Combat.R < t.S("double_bolt")) { xs.Add(OtherX(xs, w)); Doubles++; }
            if (t.Has("extra_bolt") && Combat.R < t.S("extra_bolt")) { xs.Add(OtherX(xs, w)); ExtraBolts++; }
            double rate = R * Tables.C("Bolt_Strike_Mul", 5);
            float flash = Tables.Cf("Bolt_Flash", 0.3f);
            foreach (var x in xs) b.Add(new Strike(t, x, w, flash, 1f, rate) { single = true, chase = t.S("chase_bolt") });
            if (xs.Count >= 2 && t.Has("bolt_arc")) BoltArc(xs, (float)t.S("bolt_arc"));
        }

        float OtherX(System.Collections.Generic.List<float> xs, float w)
        {
            var b = Battle.I;
            for (int k = 0; k < 8; k++)
            {
                var e = b.RandomEnemy(); if (e == null) break;
                bool ok = true; foreach (var x in xs) if (Mathf.Abs(e.Pos.x - x) < w * 1.2f) { ok = false; break; }
                if (ok) return e.Pos.x;
            }
            float x2 = xs[0] + (xs.Count % 2 == 1 ? 1 : -1) * 1.6f * ((xs.Count + 1) / 2);
            if (Mathf.Abs(x2) > World.HalfW - 0.4f) x2 = xs[0] - (x2 - xs[0]);
            return Mathf.Clamp(x2, -World.HalfW + 0.4f, World.HalfW - 0.4f);
        }

        /// <summary>쌍둥이 아크 방전: 낙뢰 두 줄 사이 적을 마비 (보스는 마비 규칙대로 안 걸림) + 가로 번개</summary>
        void BoltArc(System.Collections.Generic.List<float> xs, float para)
        {
            var b = Battle.I;
            xs.Sort();
            float top = World.FadeTop - 0.4f, lo = World.FieldLo + 0.6f;
            for (int i = 0; i + 1 < xs.Count; i++)
            {
                float a = xs[i], c = xs[i + 1];
                if (c - a < 0.3f) continue;
                foreach (var e in b.enemies)
                {
                    if (e.dead || e.Pos.x <= a || e.Pos.x >= c || e.Pos.y > top) continue;
                    e.Paralyze(para); ArcParas++;
                }
                for (int k = 0; k < 3; k++) { float y = Mathf.Lerp(lo, top, (k + 0.5f) / 3f); b.Add(new Zap(new Vector2(a, y), new Vector2(c, y))); }
            }
        }

        static Vector2 Rot(Vector2 v, float deg)
        {
            float r = deg * Mathf.Deg2Rad, c = Mathf.Cos(r), s = Mathf.Sin(r);
            return new Vector2(v.x * c - v.y * s, v.x * s + v.y * c);
        }
    }
}
