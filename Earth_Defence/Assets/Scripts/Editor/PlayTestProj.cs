using System.Collections;
using System.IO;
using UnityEngine;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 11-30 발사체 v2 16종 촬영 · 시험: bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunProj --play
    /// 4장면 x 2장 (실시간) — 장면마다 발사체가 다 나오게 터렛 · 카드를 고름. 화면 = Logs/PlayTest/pv2_*.png
    /// ① 대장 카피 충전탄 · 관통포 · 미사일(+작은 미사일) · 철갑 포탄 · 벌(작은 벌 · 말벌)
    /// ② 원형 점액 · 광자 거울 · 소용돌이(+작은 소용돌이) · 불바퀴
    /// ③ 비축 4종 (부메랑 · 서리탄 · 톱날 · 유성) ④ 대포알 · 산탄(포탄) · 총알 · 블랙홀 색
    /// </summary>
    public partial class PlayTestRunner
    {
        IEnumerator ProjScene(int seed, string[] cards, string shot, System.Action extra = null)
        {
            Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
            Game.StartStage(12, seed); yield return null; Tutorial.CloseCur();
            foreach (var id in cards) Force(id);
            extra?.Invoke();
            for (int i = 0; i < 12; i++)
            {
                var e = B.Spawn(i % 3 == 0 ? "moth" : "beetle", new Vector2(-3.6f + (i % 6) * 1.45f, World.FieldLo + 3.2f + (i / 6) * 1.8f));
                e.hp = e.maxHp = e.maxHp * 400; e.hold = true;
            }
            for (int k = 0; k < 2; k++)
            {
                B.baseHp = B.baseMax;
                var g = B.Guardian; if (g != null && g.t.Has("charge")) g.charge = Tables.C("Charge_Need", 120);   // 충전탄이 나오게
                yield return Wait(k == 0 ? 2.2f : 1.4f);
                Capture(shot + (k == 0 ? "a" : "b"));
            }
        }

        IEnumerator ProjSteps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            var S = SaveData.Cur;
            Lobby.NoIntro = true; Popup.CloseAll();
            S.best = Mathf.Max(S.best, 30); S.stamina = 999;
            Battle.LastSpeed = 1f;
            double expKeep = Tables.C("Exp_Base", 8); Tables.SetC("Exp_Base", 1e9);

            // ---------- 그림 16종 (크기 · 피벗) ----------
            {
                var want = new (string n, int w, int h)[] { ("bullet", 120, 40), ("bullet_charge", 160, 64), ("shell", 232, 80), ("missile", 184, 64), ("mini_missile", 112, 40),
                    ("cannonball", 96, 96), ("bee", 64, 60), ("wheel", 200, 200), ("vortex", 360, 360), ("boomerang", 220, 220), ("frost_ball", 96, 96), ("saw", 380, 380),
                    ("meteor", 176, 96), ("cannonball_ap", 140, 60), ("slime_pool", 160, 160), ("mirror_drone", 120, 120) };
                var bad = new System.Collections.Generic.List<string>();
                foreach (var (n, w, h) in want) { var s = Art.Fx(n); if (!s || (int)s.rect.width != w || (int)s.rect.height != h) bad.Add(n); }
                Check(bad.Count == 0, $"발사체 그림 16종 (크기 명세대로) {string.Join(",", bad)}");
                var ap = Art.Shot("cannonball_ap");
                Check(ap && Mathf.Abs(ap.pivot.x / ap.rect.width - 0.75f) < 0.01f, "철갑 포탄 피벗 = 탄두 (105/140)");
            }

            yield return ProjScene(3001, new[] { "g_bB", "new_rail", "new_missile", "m_shot", "new_cannon", "c_bB", "new_hive", "h_count", "h_alarm" }, "pv2_1_");
            {   // 철갑 포탄: 전용 그림 · 빨간 덧칠 없음 (날아가는 포탄이 나올 때까지 진행)
                Attack ap = null;
                for (int i = 0; i < 600 && ap == null; i++) { B.baseHp = B.baseMax; B.Tick(Battle.StepSec); B.AnyAttack(a => { if (a is Projectile && !a.dead && SpriteOf(a) == "cannonball_ap") { ap = a; return true; } return false; }); }
                var c = ap != null ? SrOf(ap).color : Color.black;
                Check(ap != null && c.r > 0.95f && c.g > 0.95f && c.b > 0.95f, $"철갑 포탄 = cannonball_ap 그림 그대로 (색 {c})");
            }
            yield return ProjScene(3002, new[] { "new_drone", "d_sub", "new_laser", "l_mirror", "l_mirror", "new_vortex", "v_bA", "new_wheel" }, "pv2_2_", () => Boost("vortex", "v_bA", 5));
            {   // 그림이 실제로 쓰이는지 (장면 ②가 끝난 뒤 그대로)
                var sl = SlimePool.Live.Find(s => !s.dead);
                Check(sl != null && SpriteOf(sl) == "slime_pool", $"원형 점액 = slime_pool ({(sl != null ? SpriteOf(sl) : "없음")})");
                var md = MirrorDrone.Live.Find(m => !m.dead);
                Check(md != null && SpriteOf(md) == "mirror_drone", $"광자 거울 = mirror_drone ({(md != null ? SpriteOf(md) : "없음")})");
                Attack vx = null;
                for (int i = 0; i < 600 && vx == null; i++) { B.baseHp = B.baseMax; B.Tick(Battle.StepSec); B.AnyAttack(a => { if (a is Vortex && !a.dead) { vx = a; return true; } return false; }); }
                var vc = vx != null ? SrOf(vx).color : Color.black;
                Check(vx != null && vc.r > 0.95f && vc.g > 0.95f && vc.b > 0.95f, $"소용돌이 그림에 보라 덧칠 없음 (색 {vc})");
            }
            yield return ProjScene(3003, new[] { "new_boomerang", "new_frost_cannon", "new_plasma_saw", "new_meteor_mortar" }, "pv2_3_");
            yield return ProjScene(3004, new[] { "new_cannon", "c_bA", "new_rail", "new_vortex", "v_bB", "new_hive", "h_wasp" }, "pv2_4_");

            Tables.SetC("Exp_Base", expKeep);
            Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
            running = false;
        }

        static SpriteRenderer SrOf(Attack a) =>
            typeof(Attack).GetField("sr", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)?.GetValue(a) as SpriteRenderer;
        static string SpriteOf(Attack a) { var sr = SrOf(a); return sr && sr.sprite ? sr.sprite.name.Replace("Fx/", "") : "?"; }
    }
}
