using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 11-29 탈것 이동 효과 시험 (탈것_이동효과_기획서 — 오픈 9종): bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunMountFx --play
    /// ① 표 · 조각 그림 ② 9종 각각 서 있을 때 ↔ 움직일 때 (다리 각도 · 불꽃 길이 · 기울기 · 효과 수) · 뒤집기 · 뒷걸음 · 전투 65% · 끄기
    /// ③ 로비 걷기 · 전투 좌우 이동 (R10 약속: 탈것 루트 수평 · 몸과 같이 뒤집힘) ④ 장비 탭 · 외형 미리 보기 공회전 · 목록 칸은 멈춘 그림
    /// 화면 = Logs/PlayTest/mfx_*.png · 움직임 GIF 용 연속 장면 mfx_gif_<이름>_NN.png + mfx_pos.json (→ tools/mountfx_gif.py)
    /// </summary>
    [DefaultExecutionOrder(32000)]      // 11-29: LateUpdate 를 맨 마지막에 (화면에 그려지는 상태를 잼 — 다른 시험엔 영향 없음, 러너엔 Update 가 없음)
    public partial class PlayTestRunner
    {
        // 프레임 맨 끝(모든 LateUpdate 뒤)에서 탈것 루트 기울기 · 몸과 뒤집힘이 맞는지 기록
        MountRig probeRig; SpriteRenderer probeBody; float probeMaxZ; int probeFlipMiss, probeFrames;
        void LateUpdate()
        {
            if (!probeRig || !probeBody) return;
            probeFrames++;
            probeMaxZ = Mathf.Max(probeMaxZ, Mathf.Abs(Mathf.DeltaAngle(probeRig.transform.eulerAngles.z, 0)));
            if (probeRig.back.flipX != probeBody.flipX) probeFlipMiss++;
        }

        static readonly string[] OpenMounts = { "unicorn", "corgi", "ladybug", "surf", "star", "broom", "duckboat", "seahorse", "tub" };
        readonly StringBuilder mfxPos = new();

        /// <summary>떨어진 자리에서 탈것 하나만 만들어 Step 을 직접 돌림 (화면 · 시간과 무관하게 같은 결과)</summary>
        static (float legMax, float flameMax, float flameMin, float tiltMax, int emitted, float bobRange, float finMax) Drive(MountRig m, float sec, float vel)
        {
            float leg = 0, fmax = 0, fmin = 99, tilt = 0, fin = 0, lo = 99, hi = -99; int e0 = m.Emitted;
            for (float s = 0; s < sec; s += 0.02f)
            {
                m.Step(0.02f, vel);
                leg = Mathf.Max(leg, m.LegAngle); tilt = Mathf.Max(tilt, Mathf.Abs(m.Tilt)); fin = Mathf.Max(fin, m.FinAngle);
                if (s > 0.4f) { fmax = Mathf.Max(fmax, m.FlameScale); fmin = Mathf.Min(fmin, m.FlameScale); }
                lo = Mathf.Min(lo, m.bobY); hi = Mathf.Max(hi, m.bobY);
            }
            return (leg, fmax, fmin, tilt, m.Emitted - e0, hi - lo, fin);
        }

        IEnumerator GifShots(string name, Transform follow, int n = 16, float gap = 0.07f)
        {
            for (int i = 0; i < n; i++)
            {
                var sp = World.I.cam.WorldToScreenPoint(follow.position);
                Capture($"mfx_gif_{name}_{i:00}", true);
                mfxPos.Append($"\"{name}_{i:00}\":[{sp.x:0},{sp.y:0}],");
                yield return Wait(gap);
            }
        }

        IEnumerator MountFxSteps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            Lobby.NoIntro = true; Popup.CloseAll();
            yield return Wait(0.4f);
            foreach (var id in OpenMounts) if (!S.mounts.Contains(id)) S.mounts.Add(id);

            // ---------- ① 표 · 조각 그림 ----------
            {
                var bad = new List<string>();
                foreach (var m in Tables.Mounts)
                {
                    bool open = System.Array.IndexOf(OpenMounts, m.id) >= 0;
                    if (open != !string.IsNullOrEmpty(m.moveFx)) bad.Add($"{m.id}={m.moveFx}");
                }
                Check(bad.Count == 0, $"Look 표 Move_Fx: 오픈 9종만 채움 · 비축 7종 · 없음은 빈 칸 {string.Join(" ", bad)}");
                Check(Tables.Cf("Mount_Move_Fx", 0) == 1 && Tables.Cf("Mount_Fx_Battle", 0) == 0.65f && Tables.Cf("Mount_Tilt_Max", 0) == 6 && Tables.Cf("Mount_Fx_Scale", 0) == 1,
                      "Config: Mount_Move_Fx 1 · Mount_Fx_Battle 0.65 · Mount_Tilt_Max 6 · Mount_Fx_Scale 1");
                var want = new Dictionary<string, int> { ["unicorn"] = 4, ["corgi"] = 4, ["ladybug"] = 4, ["surf"] = 1, ["seahorse"] = 1, ["star"] = 0, ["tub"] = 0 };
                var miss = new List<string>();
                foreach (var kv in want)
                {
                    var ps = Art.MountParts(kv.Key);
                    int ok = ps.FindAll(p => p.sprite && p.sprite.name.EndsWith("mount/" + kv.Key + "_" + p.name)).Count;
                    if (ps.Count != kv.Value || ok != kv.Value) miss.Add($"{kv.Key}({ok}/{ps.Count}/{kv.Value})");
                }
                Check(miss.Count == 0, $"조각 그림: 유니콘 · 코기 · 무당벌레 다리 4 · 서프보드 불꽃 · 해마 지느러미 {string.Join(" ", miss)}");
                bool anc = Art.MountAnchor("surf", "nozzle") is Vector2 nz && nz.x < -0.9f && Art.MountAnchor("tub", "steam1") != null && Art.MountAnchor("broom", "lantern") is Vector2 ln && ln.x > 1.2f;
                Check(anc, "효과 나오는 곳 (노즐 · 김 · 랜턴) = 기획서 앵커와 같은 자리");
            }

            // ---------- ② 9종 하나씩: 서 있을 때 ↔ 움직일 때 ----------
            var holder = new GameObject("MfxTest").transform; holder.position = new Vector3(0, -30f, 0);
            float lobbyRef = Tables.Cf("Mount_Move_Ref_Lobby", 0.8f);
            foreach (var id in OpenMounts)
            {
                var o = new GameObject(id).transform; o.SetParent(holder, false);
                var m = MountRig.Attach(o, id, 5, 1f, false);
                if (!m) { Check(false, $"{id} 탈것 만들기"); continue; }
                var idle = Drive(m, 1.6f, 0f);
                var move = Drive(m, 1.6f, lobbyRef);
                bool animal = id is "unicorn" or "corgi" or "ladybug";
                string got = $"다리 {idle.legMax:0.0}° → {move.legMax:0.0}° · 기울기 {move.tiltMax:0.0}° · 효과 {idle.emitted} → {move.emitted}";
                if (animal) Check(idle.legMax < 0.5f && move.legMax > 5f && move.bobRange > 0.01f && move.emitted > 0 && move.tiltMax > 1f, $"{id}: 서 있으면 다리 그대로 · 걸으면 다리 교차 + 갤럽 + 발 먼지 ({got} · 갤럽 {move.bobRange:0.000})");
                else if (id == "surf") Check(idle.flameMax < 0.8f && move.flameMin > idle.flameMax * 1.2f && move.emitted > idle.emitted && idle.flameMax > idle.flameMin + 0.03f && move.tiltMax > 3f,
                                             $"surf: 공회전 잔불(떨림 {idle.flameMin:0.00}~{idle.flameMax:0.00}) → 점화 {move.flameMin:0.00}~{move.flameMax:0.00}배 · 불꽃 튐 {idle.emitted} → {move.emitted} · 기울기 {move.tiltMax:0.0}°");
                else if (id == "seahorse") Check(move.finMax > idle.finMax + 4f && idle.finMax > 2f && move.emitted > idle.emitted, $"seahorse: 지느러미 팔랑 {idle.finMax:0.0}° → {move.finMax:0.0}° · 물방울 {idle.emitted} → {move.emitted}");
                else Check(move.emitted > idle.emitted && move.tiltMax > 1.5f, $"{id}: 움직이면 효과 · 기울기 ({got})");
                if (Quaternion.Angle(m.transform.rotation, Quaternion.identity) > 0.01f) Check(false, $"{id}: 탈것 루트는 늘 수평 (기울기는 안쪽 Visual 만 — R10 약속)");
                Object.Destroy(o.gameObject);
            }
            {   // 뒤집기 · 뒷걸음 · 전투 65% · 끄기
                var o = new GameObject("flip").transform; o.SetParent(holder, false);
                var m = MountRig.Attach(o, "unicorn", 5, 1f, false);
                m.Flip(true);
                var h = m.PartHinge("leg_f2"); var pv = Art.MountParts("unicorn").Find(p => p.name == "leg_f2").pivot;
                Check(m.back.flipX && m.PartRenderer("leg_f2").flipX && Mathf.Abs(h.localPosition.x + pv.x) < 0.001f && m.PartRenderer("leg_f2").sortingOrder == 6 && m.PartRenderer("leg_b1").sortingOrder == 3,
                      "왼쪽 보면 조각도 뒤집힘 (앞다리 고관절 x 반대) · 몸 앞 다리 6 · 몸 뒤 다리 3");
                Object.Destroy(o.gameObject);

                o = new GameObject("rev").transform; o.SetParent(holder, false);
                var s1 = MountRig.Attach(o, "surf", 5, 1f, true);
                s1.Flip(true);  var rev = Drive(s1, 1.6f, 3f);    // 왼쪽을 보며 오른쪽으로 = 뒷걸음
                s1.Flip(false); var fwd = Drive(s1, 1.6f, 3f);
                Check(rev.flameMax < 1.12f && fwd.flameMax > 1.5f, $"전투에서 뒤로 가면 불꽃 최대 1배로 안정 ({rev.flameMax:0.00}) · 앞으로 가면 {fwd.flameMax:0.00}배");
                Object.Destroy(o.gameObject);

                o = new GameObject("dens").transform; o.SetParent(holder, false);
                var lb = MountRig.Attach(o, "surf", 5, 1f, false); var bt = MountRig.Attach(o, "surf", 5, 1f, true);
                int el = Drive(lb, 6f, lobbyRef).emitted, eb = Drive(bt, 6f, Tables.Cf("Mount_Move_Ref_Battle", 3f)).emitted;
                float ratio = eb / (float)Mathf.Max(1, el);
                Check(ratio > 0.5f && ratio < 0.8f, $"전투 효과 = 로비의 약 65% ({eb} / {el} = {ratio:0.00})");
                Object.Destroy(o.gameObject);

                o = new GameObject("off").transform; o.SetParent(holder, false);
                Tables.SetC("Mount_Move_Fx", 0);
                var off = MountRig.Attach(o, "unicorn", 5, 1f, false); var r = Drive(off, 1f, lobbyRef);
                Tables.SetC("Mount_Move_Fx", 1);
                Check(r.legMax == 0 && r.emitted == 0 && r.tiltMax == 0 && off.PartCount == 4, "Config Mount_Move_Fx 0 = 예전처럼 (다리 · 효과 · 기울기 없음, 조각은 제자리에 그려짐)");
                Object.Destroy(o.gameObject);
            }
            Object.Destroy(holder.gameObject);
            yield return Wait(0.1f);

            // ---------- ③ 로비 걷기 ----------
            Popup.CloseAll(); Game.ToLobby(); Game.Lobby.SetTab(0); yield return Wait(0.3f);
            foreach (var (c, mid) in new[] { ("wizard", "unicorn"), ("basic", "surf"), ("winter", "corgi"), ("onsen", "tub") })
            {
                if (!S.costumes.Contains(c) && c != "basic") S.costumes.Add(c);
                Store.WearLook(Tables.Costume(c), false); Store.WearLook(Tables.Mount(mid), true);
                LobbyWalker.Refresh(); yield return Wait(0.4f);
                var w = LobbyWalker.I;
                float x0 = w.X; w.Go(x0 > 0 ? x0 - 2.2f : x0 + 2.2f);
                float leg = 0, fl = 0; int e0 = w.Mount.Emitted;
                yield return Wait(0.6f);
                yield return GifShots("lobby_" + mid, w.transform, 14, 0.07f);
                for (int i = 0; i < 10; i++) { leg = Mathf.Max(leg, w.Mount.LegAngle); fl = Mathf.Max(fl, w.Mount.FlameScale); yield return Wait(0.05f); }
                int em = w.Mount.Emitted - e0;
                if (mid == "unicorn" || mid == "corgi") Check(leg > 5f && em > 0, $"로비: {mid} 걸으면 다리 교차 {leg:0.0}° · 먼지 {em}");
                else if (mid == "surf") Check(fl > 1.0f && em > 0, $"로비: 서프보드 이동 중 불꽃 {fl:0.00}배 · 불꽃 튐 {em}");
                else Check(em > 0, $"로비: {mid} 이동 중 효과 {em}");
                Capture($"mfx_lobby_{mid}");
                // 멈추면 다리 모음
                float wait = 0; while (w.Walking && wait < 6f) { wait += 0.1f; yield return Wait(0.1f); }
                yield return Wait(0.5f);
                if (mid == "unicorn") Check(!w.Walking && w.Mount.LegAngle < 1f, $"로비: 멈추면 다리 모음 ({w.Mount.LegAngle:0.0}°)");
            }

            // ---------- ③ 전투 좌우 이동 ----------
            foreach (var (c, mid) in new[] { ("basic", "surf"), ("wizard", "unicorn"), ("bee", "broom") })
            {
                Popup.CloseAll(); Game.ToLobby(); yield return Wait(0.2f);
                if (!S.costumes.Contains(c) && c != "basic") S.costumes.Add(c);
                Store.WearLook(Tables.Costume(c), false); Store.WearLook(Tables.Mount(mid), true);
                Game.StartStage(10, 7); yield return Wait(0.6f);
                var u = B.Guardian; var sr = u.GetComponent<SpriteRenderer>();
                Check(Tables.Ci("Guardian_Fixed", 1) == 0, "전투: 대장 카피 좌우 이동 켜짐 (Guardian_Fixed 0)");
                float fl = 0, leg = 0, tilt = 0; int e0 = u.Mount.Emitted;
                probeRig = u.Mount; probeBody = sr; probeMaxZ = 0; probeFlipMiss = probeFrames = 0;
                bool behind = false;
                // 움직이는 동안 잼 (끝까지 가서 멈추면 효과도 잦아듦) — 0.4초마다 반대쪽 끝으로
                for (float s = 0; s < 1.6f; s += 0.03f)
                {
                    if (s % 0.8f < 0.03f) u.targetX = 1.5f; else if (s % 0.8f > 0.4f && s % 0.8f < 0.43f) u.targetX = -1.5f;
                    fl = Mathf.Max(fl, u.Mount.FlameScale); leg = Mathf.Max(leg, u.Mount.LegAngle); tilt = Mathf.Max(tilt, Mathf.Abs(u.Mount.Tilt));
                    if (!behind) foreach (var r in Fx.I.GetComponentsInChildren<SpriteRenderer>()) if (r.sortingOrder == 3) { behind = true; break; }
                    yield return Wait(0.03f);
                }
                int em = u.Mount.Emitted - e0;
                u.targetX = u.transform.position.x > 0 ? -1.5f : 1.5f; yield return Wait(0.1f);
                Capture($"mfx_battle_{mid}");
                u.targetX = u.transform.position.x > 0 ? -1.5f : 1.5f; yield return Wait(0.05f);
                yield return GifShots("battle_" + mid, u.transform, 10, 0.05f);
                bool contract = probeFlipMiss == 0 && probeMaxZ < 0.5f && probeFrames > 20 && u.Mount.back.sprite.name.EndsWith("mount/" + mid);
                if (!contract || mid == "surf") Log($"  화면에 그려질 때(프레임 끝 {probeFrames}번): 뒤집힘 어긋남 {probeFlipMiss} · 루트 최대 {probeMaxZ:0.00}° · {u.Mount.back.sprite.name}");
                probeRig = null;
                if (mid == "surf") Check(fl > 1.2f && em > 0 && tilt > 2f && contract, $"전투: 좌우로 끌면 서프보드 점화 {fl:0.00}배 · 불꽃 튐 {em} · 기울기 {tilt:0.0}° · 루트 수평 · 몸과 같이 뒤집힘");
                else if (mid == "unicorn") Check(leg > 5f && em > 0 && contract, $"전투: 유니콘 다리 {leg:0.0}° · 발 먼지 {em} · 루트 수평 · 몸과 같이 뒤집힘");
                else Check(em > 0 && contract, $"전투: 빗자루 별가루 {em}");
                Check(behind, $"전투 {mid}: 탈것 효과는 그리기 순서 3 (탈것 4 · 몸 5 뒤)");
                u.targetX = 0; yield return Wait(0.5f);
            }
            Popup.CloseAll(); Game.ToLobby(); yield return Wait(0.3f);

            // ---------- ④ 장비 탭 · 외형 미리 보기 공회전 · 목록 칸 ----------
            Store.WearLook(Tables.Costume("basic"), false); Store.WearLook(Tables.Mount("surf"), true);
            Game.Lobby.SetTab(2); yield return Wait(0.3f);
            {
                var la = GameObject.Find("Guardian")?.GetComponent<LookAnim>();
                float a = la ? la.FlameScale : 0; yield return Wait(0.13f); float b = la ? la.FlameScale : 0;
                bool hinge = GameObject.Find("Guardian")?.transform.Find("Hinge_fx/MountPart_fx");
                Check(la && hinge && Mathf.Abs(a - b) > 0.001f && la.GlowAlpha > 0.1f, $"장비 탭: 서프보드 불꽃 떨림 ({a:0.00} → {b:0.00}) + 노즐 빛");
                Capture("mfx_gear_surf");
            }
            Store.WearLook(Tables.Mount("unicorn"), true);
            Looks.sub = 3; Looks.previewMount = "seahorse"; Game.Lobby.SetTab(6); yield return Wait(0.3f);
            {
                var pv = GameObject.Find("Preview")?.GetComponentInChildren<LookAnim>();
                float a = pv ? pv.FinAngle : 0; yield return Wait(0.2f); float b = pv ? pv.FinAngle : 0;
                Check(pv && Mathf.Abs(a - b) > 0.3f, $"외형 미리 보기: 해마 지느러미 팔랑 ({a:0.0}° → {b:0.0}°)");
                var tile = GameObject.Find("M_unicorn");
                int legs = 0; if (tile) foreach (Transform t in tile.GetComponentsInChildren<Transform>(true)) if (t.name.StartsWith("MountPart_leg")) legs++;
                Check(tile && legs == 4 && tile.GetComponentInChildren<LookAnim>() == null, $"외형 목록 칸: 유니콘 다리 4개가 빠지지 않고 겹쳐 그려짐 · 목록 칸은 멈춘 그림 ({legs})");
                Capture("mfx_looks_preview");
            }
            Looks.previewMount = null; Looks.sub = 0;
            Store.WearLook(Tables.Mount("none"), true);
            File.WriteAllText($"{OutDir}/mfx_pos.json", "{" + mfxPos.ToString().TrimEnd(',') + "}");
            running = false;
        }
    }
}
