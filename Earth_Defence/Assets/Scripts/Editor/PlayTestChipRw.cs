using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 12-04 회로 · 장비 옵션 재산정 시험: bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunChipRw --play
    /// 같은 회로 부위당 1개 · 옛 세이브 겹침 정리 · 전체 공격력/체력 % · 장비 % 옵션(전설 최대 = 영웅 회로) · 새 회로 3종(대박 치명 · 체력 타격 · 카피 탄환)
    /// </summary>
    public partial class PlayTestRunner
    {
        IEnumerator ChipRwSteps()
        {
            yield return null;
            var S = SaveData.Cur;
            var font = Object.FindAnyObjectByType<Text>()?.font;
            Lobby.NoIntro = true;
            yield return Wait(0.4f);
            Popup.CloseAll();
            S.best = Mathf.Max(S.best, 30); S.stamina = 999; S.elite = false;
            foreach (var c in S.chips) c.at = -1;
            int core = Tables.PartIdx("core"), boots = Tables.PartIdx("boots");

            // ---------- 1) 같은 회로는 한 부위에 1개 ----------
            {
                var a = Gear.NewChip(4, "ch_crit"); var b = Gear.NewChip(5, "ch_crit");
                bool put = Gear.PutChip(a, core, 0);
                bool same = Gear.CanPut(b, core, 1), other = Gear.CanPut(b, boots, 0);
                bool swap = Gear.PutChip(b, core, 0);
                Check(put && !same && other && swap && a.at < 0 && b.at == core * Gear.Slots,
                      $"같은 회로 부위당 1개: 같은 부위 다른 칸 {(same ? "됨" : "안 됨")} · 다른 부위 {(other ? "됨" : "안 됨")} · 같은 칸 바꿔 끼우기 {(swap ? "됨" : "안 됨")}");
                // 옛 세이브처럼 억지로 겹쳐 끼움 → 전투 값은 하나만 · 불러올 때 정리
                a.at = core * Gear.Slots + 1;
                var lo = Loadout.Build(S);
                double crit = lo.TS("*", "crit");
                int dropped = Gear.DropSameInPart(S);
                Check(System.Math.Abs(crit - b.Val) < 0.01 && dropped == 1 && a.at < 0 && b.at >= 0,
                      $"겹친 옛 세이브: 전투엔 높은 등급 하나만 (치명 +{crit}% = 전설 {b.Val}) · 정리 {dropped}개 가방으로");
                foreach (var c in S.chips) c.at = -1;
            }

            // ---------- 2) 공격 · 체력 회로 = 전체 값 % ----------
            {
                var ca = Gear.NewChip(5, "ch_atk"); var ch = Gear.NewChip(5, "ch_hp");
                foreach (var c in new[] { ca, ch }) { var (pp, ss) = Gear.FreeSlotFor(c); Gear.PutChip(c, pp, ss); }
                var lo = Loadout.Build(S);
                double want = (S.Atk + lo.AtkTotal) * (1 + ca.Val / 100.0), wantH = (S.BaseHp + lo.hp) * (1 + ch.Val / 100.0);
                Check(ca.Row.stat == "atk_all" && ch.Row.stat == "hp_all" && System.Math.Abs(lo.AtkOf(S) - want) < 0.01 && System.Math.Abs(lo.HpOf(S) - wantH) < 0.01,
                      $"공격 회로 전설 +{ca.Val}% = (기지 + 장비) 공격력 x{1 + ca.Val / 100:0.00} = {lo.AtkOf(S):0} · 체력 +{ch.Val}% = {lo.HpOf(S):0}");
                foreach (var c in S.chips) c.at = -1;
            }

            // ---------- 3) 장비 % 옵션: 전설 최대 레벨 = 같은 옵션 영웅 회로 ----------
            {
                var map = new Dictionary<string, string> { ["crit_dmg"] = "ch_crit_dmg", ["crit"] = "ch_crit", ["cd"] = "ch_cd", ["reduce"] = "ch_reduce" };
                var bad = new List<string>(); var all = new List<string>();
                foreach (var gp in Tables.GearParts)
                {
                    var g = Gear.NewGear(5, gp.part); g.lv = g.LvMax;
                    foreach (var (st, v) in new[] { (gp.stat1, g.V1), (gp.stat2, g.V2) })
                    {
                        if (!map.TryGetValue(st, out var cid)) continue;
                        double chip = Tables.ChipById[cid].Val(4);
                        all.Add($"{gp.part} {st} {v:0.0}/{chip}");
                        if (System.Math.Abs(v / chip - 1) > 0.03) bad.Add(gp.part + " " + st);
                    }
                    S.gear.Remove(g);
                }
                Check(bad.Count == 0 && all.Count == 5, $"장비 % 옵션 전설 Lv 최대 = 영웅 회로 ({string.Join(" · ", all)})" + (bad.Count > 0 ? " 어긋남 " + string.Join(",", bad) : ""));
            }

            // ---------- 4) 새 회로 3종 ----------
            {
                var ids = new[] { "ch_crit10", "ch_hit_hp", "ch_g_shot" };
                var miss = new List<string>(); var badCh = new HashSet<char>();
                foreach (var id in ids)
                {
                    if (!Tables.ChipById.TryGetValue(id, out var r)) { miss.Add(id); continue; }
                    foreach (char chh in r.name + r.Desc(5)) if (chh > ' ' && font && !font.HasCharacter(chh)) badCh.Add(chh);
                }
                Check(miss.Count == 0 && badCh.Count == 0, $"새 회로 3종 표에 있음 · 글꼴에 있는 글자" + (miss.Count > 0 ? " 없음 " + string.Join(",", miss) : "") + (badCh.Count > 0 ? " 없는 글자 " + new string(new List<char>(badCh).ToArray()) : ""));

                Game.StartStage(3, 31); yield return null;
                var g = B.run.turrets[0];
                var e = B.Spawn("moth", new Vector2(0, 2)); e.Aim(new Vector2(World.ShieldX, 2));
                double d0 = double.MaxValue;
                for (int i = 0; i < 40; i++) { double d = Combat.Calc(g, e, 100, out bool cr); if (!cr) d0 = System.Math.Min(d0, d); }
                B.lo.board["crit10"] = 100;
                double d10 = Combat.Calc(g, e, 100, out bool c10);
                B.lo.board["crit10"] = 0;
                Check(c10 && System.Math.Abs(d10 / d0 - Tables.C("Crit10_Mul", 10)) < 0.05, $"대박 치명 (100% 로 시험) = 치명 배율 대신 x{d10 / d0:0.00}");
                B.lo.board["hit_hp"] = 100;
                double dh = double.MaxValue;
                for (int i = 0; i < 40; i++) { double d = Combat.Calc(g, e, 100, out bool cr); if (!cr) dh = System.Math.Min(dh, d); }
                B.lo.board["hit_hp"] = 0;
                Check(System.Math.Abs(dh / d0 - (1 + Tables.C("Hit_Hp_Cap", 0.15))) < 0.01, $"체력 타격: 상한 = 원래 피해 x{dh / d0:0.000} (Hit_Hp_Cap {Tables.C("Hit_Hp_Cap", 0.15)})");
                e.dead = true;

                // 카피 탄환: 대장 카피가 쏠 때마다 한 발 더 (100% 로 시험)
                B.lo.board["g_extra"] = 100;
                var u = g.unit; int f0 = u.fired, x0 = u.extraShots;
                for (int k = 0; k < 2; k++) B.Spawn("big", new Vector2(0.6f * k - 0.3f, 3.5f));   // 한 방에 안 죽는 적 (죽으면 두 번째 발이 안 나감)
                for (int i = 0; i < 400; i++) { B.baseHp = B.baseMax; B.Tick(Battle.StepSec); }
                int fired = u.fired - f0, extra = u.extraShots - x0;
                Check(fired > 3 && extra == fired, $"카피 탄환 100%: 대장 카피 {fired}번 쏠 때 한 발 더 {extra}번");
                B.lo.board["g_extra"] = 0;
                Game.ToLobby(); yield return null; Popup.CloseAll();
            }

            running = false;
        }
    }
}
