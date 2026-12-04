using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef.EditorTools
{
    /// <summary>
    /// 12-04 요청 사항_14 (사용자 pptx 4장) 시험: bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunR14 --play
    /// 스테이지 칸 · 정보 팝업 · 전투력 알약 · 능력 띠 · 외형 액티브 · 돔 액티브 · 탈것 능력치 · 기지 체력바 · 결과 창 · 대화창 글 · 광고 새로고침 — 화면 = Logs/PlayTest/r14_*.png
    /// </summary>
    public partial class PlayTestRunner
    {
        static bool Inside(Rect outer, Rect inner, float pad = 1f) =>
            inner.xMin >= outer.xMin - pad && inner.xMax <= outer.xMax + pad && inner.yMin >= outer.yMin - pad && inner.yMax <= outer.yMax + pad;

        /// <summary>글이 칸 안에 다 보이는지 (잘림 없음)</summary>
        static bool AllShown(Text t)
        {
            if (!t || string.IsNullOrEmpty(t.text)) return true;
            Canvas.ForceUpdateCanvases();
            var size = t.rectTransform.rect.size;
            var set = t.GetGenerationSettings(size);
            if (t.resizeTextForBestFit) { set.resizeTextForBestFit = false; set.fontSize = Mathf.Max(1, t.cachedTextGenerator.fontSizeUsedForBestFit); }
            set.verticalOverflow = VerticalWrapMode.Overflow;
            float h = new TextGenerator().GetPreferredHeight(t.text, set) / t.pixelsPerUnit;
            return h <= size.y + 2f;
        }

        IEnumerator R14Steps()
        {
            yield return null;
            Directory.CreateDirectory(OutDir);
            SetupCapture();
            var S = SaveData.Cur;
            var font = Object.FindAnyObjectByType<Text>()?.font;
            Lobby.NoIntro = true;
            yield return Wait(0.4f);
            Popup.CloseAll();
            S.best = Mathf.Max(S.best, 30); S.stamina = 999; S.elite = false;
            Battle.LastSpeed = 1f;

            // ---------- 0) 글자 ----------
            {
                var bad = new HashSet<char>();
                foreach (var k in new[] { "stage_info", "look_active_tag", "frame_active_tag", "refresh_ad", "res_stage", "res_kills", "res_lv", "res_time", "res_mode", "res_reward" })
                    foreach (char ch in L.T(k)) if (ch > ' ' && font && !font.HasCharacter(ch)) bad.Add(ch);
                Check(bad.Count == 0 && L.T("stage_info") == "스테이지 정보" && !L.T("refresh_ad").Contains("무료"),
                      $"요청 사항_14 새 글자 10개 글꼴에 있음 · 새로고침 안내 \"{L.T("refresh_ad")}\"" + (bad.Count > 0 ? " 없는 글자 " + new string(new List<char>(bad).ToArray()) : ""));
            }

            // ---------- 1) 스테이지 칸 · [스테이지 정보] 팝업 ----------
            {
                Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
                S.stage = 1; Game.Lobby.SetTab(0); yield return Wait(0.4f);
                var card = GameObject.Find("StageCard")?.GetComponent<RectTransform>();
                var inner = card ? card.Find("Inner") : null;
                bool parts = inner && inner.Find("Prev") && inner.Find("Next") && inner.Find("Stars")?.childCount == 3 && inner.Find("Normal") && inner.Find("Elite") && inner.Find("StageInfo") && inner.Find("StoryReplay");
                var cp = GameObject.Find("CombatPower")?.GetComponent<RectTransform>();
                bool cpBelow = card && cp && CanvasRect(cp).yMax <= CanvasRect(card).yMin + 1;
                Check(card && card.sizeDelta.y <= 500 && parts && card.Find("EnemyBox") == null && card.Find("Dungeon") == null,
                      $"#1 스테이지 칸 {card?.sizeDelta.y:0} (500 이하) · 안쪽 판 = ◀ 별 3칸 ▶ · [보통][엘리트] · [스테이지 정보][스토리] · 몬스터 줄은 칸 밖");
                Check(cpBelow, "#1 전투력은 칸 아래");
                Capture("r14_01_stage_card");
                inner.Find("StageInfo").GetComponent<Button>().onClick.Invoke(); yield return Wait(0.4f);
                var body = GameObject.Find("StageInfoBody")?.GetComponent<RectTransform>();
                var win = body ? body.parent as RectTransform : null;
                bool has = body && body.Find("EnemyBox/Enemies") && GameObject.Find("BossBox") && GameObject.Find("WeakBadge") && GameObject.Find("StageInfoClose");
                bool fits = win && body && Inside(CanvasRect(win), CanvasRect(body.Find("EnemyBox") as RectTransform), 2f);
                Check(has && fits, "#1 [스테이지 정보] 팝업 = 일반 몬스터 · 보스 · 약점 x1.5 · [닫기] (창 안에 들어감)");
                Capture("r14_02_stage_info");
                GameObject.Find("StageInfoClose").GetComponent<Button>().onClick.Invoke(); yield return Wait(0.4f);
                Check(GameObject.Find("StageInfoBody") == null, "#1 [닫기] 누르면 닫힘");
                S.stage = 11; Game.Lobby.Refresh(); yield return Wait(0.2f); Game.Lobby.ShowStageInfo(); yield return Wait(0.4f);
                body = GameObject.Find("StageInfoBody")?.GetComponent<RectTransform>(); win = body ? body.parent as RectTransform : null;
                var cv = (RectTransform)UIRoot.I.canvas.transform;
                bool onScreen = win && Inside(new Rect(0, 0, cv.rect.width, cv.rect.height), CanvasRect(win), 2f);
                Check(body && GameObject.Find("GimBox") && GameObject.Find("EliteBox") && onScreen, "#1 기믹 · 중간 보스 있는 스테이지 11 도 팝업이 화면 안");
                Capture("r14_03_stage_info_11");
                Popup.CloseAll(); S.stage = 1; Game.Lobby.Refresh();
            }

            // ---------- 2) 전투력 알약: 심플 · 터렛 탭은 위 ----------
            {
                Game.Lobby.SetTab(1); yield return Wait(0.4f);
                var cp = GameObject.Find("CombatPower")?.GetComponent<RectTransform>();
                var list = cp ? cp.parent.Find("List") as RectTransform : null;
                bool plain = cp && cp.Find("CpFrame") == null && cp.Find("Frame") == null && cp.GetComponent<Image>().color == Color.white;
                var pw = cp ? cp.Find("Power")?.GetComponent<Text>() : null;
                bool noEmph = pw && pw.GetComponents<Shadow>().Length == 0;
                Check(cp && list && CanvasRect(cp).yMin >= CanvasRect(list).yMax - 1 && Mathf.Abs(CanvasRect(cp).center.x - CanvasRect(list).center.x) < 10,
                      "#2 터렛 탭 전투력 = 목록 판 위 가운데");
                Check(plain && noEmph && pw.text == CombatPower.Label(CombatPower.Calc(S)), $"#2 알약 = 빛 테두리 · 금빛 물들임 · 굵은 테두리 글자 없음 \"{pw?.text}\"");
                Capture("r14_04_turret_cp");
                // 3) 터렛 정보 창 "능력" 띠 = 직사각형
                Lobby.TurretInfo(Tables.TurretById["rail"]); yield return Wait(0.4f);
                var tags = new List<Image>(); foreach (var im in Object.FindObjectsByType<Image>(FindObjectsSortMode.None)) if (im.name == "SecTag") tags.Add(im);
                bool rect = tags.Count > 0 && tags.TrueForAll(i => i.sprite && i.sprite.name.Contains("badge"));
                Check(rect, $"#3 터렛 정보 능력 · 설명 띠 {tags.Count}개 = 직사각형 (badge)");
                Capture("r14_05_turret_info");
                Popup.CloseAll();
                Game.Lobby.SetTab(2); yield return Wait(0.4f); Capture("r14_06_gear_cp");
            }

            // ---------- 4) 5) 외형: 액티브 표시 ----------
            {
                LookRow best = null; foreach (var r in Tables.Costumes) if (r.HasSkill && (best == null || r.skillDesc.Length > best.skillDesc.Length)) best = r;
                foreach (var r in Tables.Costumes) if (!S.costumes.Contains(r.id)) S.costumes.Add(r.id);
                S.costume = best.id; S.Save();
                yield return Wait(2.4f);      // 전투력 토스트가 사라진 뒤 찍음
                Looks.sub = 2; Game.Lobby.SetTab(6); yield return Wait(0.5f);
                var pv = GameObject.Find("Preview")?.GetComponent<RectTransform>();
                var act = pv ? pv.Find("Active") as RectTransform : null;
                var desc = act ? act.Find("Desc")?.GetComponent<Text>() : null;
                Check(act && Inside(CanvasRect(pv), CanvasRect(act)) && AllShown(desc) && act.Find("Tag"),
                      $"#4 외형 미리 보기 액티브 = 딱지 + 이름 + 효과 · 판 안 · 안 잘림 (가장 긴 \"{best.name}\" {best.skillDesc.Length}자)");
                Capture("r14_07_looks_preview");
                int rows = 0, cut = 0; var cutIds = new List<string>();
                foreach (var t in Object.FindObjectsByType<Text>(FindObjectsSortMode.None))
                    if (t.name == "Desc" && t.transform.parent.name == "Active" && t.transform.parent.parent.name.StartsWith("C_")) { rows++; if (!AllShown(t)) { cut++; cutIds.Add(t.transform.parent.parent.name); } }
                Check(rows > 0 && cut == 0, $"#4 코스튬 줄 액티브 {rows}줄 모두 안 잘림 {string.Join(" ", cutIds)}");
                var sc = Object.FindAnyObjectByType<ScrollRect>(); if (sc) { sc.verticalNormalizedPosition = 0.6f; yield return Wait(0.2f); }
                Capture("r14_08_looks_costume_rows");
                Looks.sub = 1; Game.Lobby.SetTab(6); yield return Wait(0.5f);
                int domes = 0, ok = 0;
                foreach (var f in Tables.Frames)
                {
                    var row = GameObject.Find("F_" + f.id); if (!row || f.effect == "none" || f.uses <= 0) continue;
                    domes++;
                    var a = row.transform.Find("Active"); var tg = a ? a.Find("Tag")?.GetComponentInChildren<Text>() : null;
                    var d = a ? a.Find("Desc")?.GetComponent<Text>() : null;
                    if (tg && tg.text == L.F("frame_active_tag", f.uses) && d && !d.text.StartsWith("액티브") && AllShown(d)) ok++;
                }
                Check(domes > 0 && ok == domes, $"#5 돔 액티브 {ok}/{domes} = [액티브 2회] 딱지 + 이름 + 효과 (앞 \"액티브(2회):\" 뺌)");
                Capture("r14_09_looks_domes");
            }

            // ---------- 6) 탈것: 시작 보호막 · 방어력 > 공격 ----------
            {
                var defM = new List<string>(); int atk = 0;
                foreach (var r in Tables.Mounts)
                {
                    if (r.stat1 is "shield_pct" or "reduce" || r.stat2 is "shield_pct" or "reduce") defM.Add(r.id);
                    if (r.stat1 is "base_atk" or "crit" or "cd" or "crit_dmg" || r.stat2 is "base_atk" or "crit" or "cd" or "crit_dmg") atk++;
                }
                Check(defM.Count == 0 && atk == 16, $"#6 탈것 16종 모두 공격 능력치 · 시작 보호막 · 방어력 없음 {string.Join(" ", defM)}");
                foreach (var r in Tables.Mounts) if (!S.mounts.Contains(r.id)) S.mounts.Add(r.id);
                Looks.sub = 3; Game.Lobby.SetTab(6); yield return Wait(0.5f);
                Capture("r14_10_looks_mounts");
                S.costume = "basic"; S.mount = "none"; S.Save();
            }

            // ---------- 7) 기지 체력바 · 10) 광고 새로고침 ----------
            {
                Popup.CloseAll(); Game.ToLobby(); yield return null; Popup.CloseAll();
                Game.StartStage(3, 1403); yield return null; Tutorial.CloseCur();
                FF(2f, 2); yield return Wait(0.3f);
                var hp = GameObject.Find("BaseHp")?.GetComponent<RectTransform>();
                var ht = GameObject.Find("HpText")?.GetComponent<Text>();
                var fill = hp ? hp.Find("HpBar/Fill")?.GetComponent<Image>() : null;
                Check(hp && ht && hp.Find("Heart") && ht.transform.parent.name == "HpBar" && ht.text == Num.Comma(B.baseHp) && fill && fill.color == Art.Green,
                      $"#7 체력바 = 큰 하트 + 줄 위 숫자 \"{ht?.text}\" · 초록");
                Capture("r14_11_hp_full");
                B.baseHp = B.baseMax * 0.4; yield return Wait(0.3f);
                Color mid = fill ? fill.color : Color.clear;
                B.baseHp = B.baseMax * 0.2; yield return Wait(0.3f);
                Color low = fill ? fill.color : Color.clear;
                float s0 = hp.Find("Heart").localScale.x; yield return Wait(0.11f); float s1 = hp.Find("Heart").localScale.x;
                Check(mid == Art.Hex("#f2c14e") && low == Art.Hex("#ec5b4f") && (s0 > 1.001f || s1 > 1.001f), $"#7 남은 체력 40% = 노랑 · 20% = 빨강 · 하트 두근 ({s0:0.000} · {s1:0.000})");
                Capture("r14_12_hp_low");
                B.baseHp = B.baseMax;
                // 새로고침: 무료 없음 · 광고 2번
                float eb = Tables.Cf("Exp_Base", 16); Tables.SetC("Exp_Base", 8); B.GainExp(50); B.Tick(Battle.StepSec); yield return Wait(0.4f); Tables.SetC("Exp_Base", eb);
                Image adI = null; foreach (var im in Object.FindObjectsByType<Image>(FindObjectsSortMode.None)) if (im.name == "Ad" && im.transform.parent.GetComponent<Button>()) adI = im;
                Check(B.st == Battle.St.Pick && B.run.refreshFree == 0 && B.run.refreshAd == 2 && adI && adI.enabled,
                      $"#10 카드 창 새로고침 = 무료 없음 ({B.run.refreshFree}) · 광고 {B.run.refreshAd}번 · 광고 그림");
                Capture("r14_13_refresh_ad");
                int ad0 = B.run.refreshAd; B.Refresh(); yield return Wait(0.2f);
                Check(B.run.refreshAd == ad0 - 1 && B.run.refreshFree == 0, "#10 새로고침하면 광고 횟수가 줄어듦");
            }

            // ---------- 8) 결과 창 ----------
            {
                B.End(true); yield return Wait(0.6f);
                var info = GameObject.Find("ResultInfo")?.GetComponent<RectTransform>();
                var box = GameObject.Find("RewardBox")?.GetComponent<RectTransform>();
                var amt = GameObject.Find("Amt_coin")?.GetComponent<Text>();
                var win = info ? info.parent as RectTransform : null;
                bool cells = info && info.childCount == 3;
                bool inWin = win && box && Inside(CanvasRect(win), CanvasRect(box), 2f) && Inside(CanvasRect(win), CanvasRect(info), 2f);
                bool noOverlap = info && box && CanvasRect(info).yMin > CanvasRect(box).yMax;
                Check(cells && box && box.Find("RewardHead") && amt && amt.text.StartsWith("+") && inWin && noOverlap,
                      $"#8 결과 창 = 정보 칸 3개 (스테이지 · 처치 · 레벨) + [획득 보상] 줄 (골드 \"{amt?.text}\") · 창 안 · 안 겹침");
                Capture("r14_14_result_win");
                Popup.CloseAll(); Game.ToLobby(); yield return Wait(0.2f); Popup.CloseAll();
                Game.StartStage(10, 1410); yield return null; Tutorial.CloseCur();
                B.End(false); yield return Wait(0.6f);
                Check(GameObject.Find("ResultInfo") && GameObject.Find("RewardBox"), "#8 실패 창도 같은 모양");
                Capture("r14_15_result_lose");
                Popup.CloseAll(); Game.ToLobby(); yield return Wait(0.2f); Popup.CloseAll();
            }

            // ---------- 9) 대화창 글 ----------
            {
                var v = StoryView.Play("prologue", 0, null); yield return Wait(0.3f);
                var ls = Tables.StoryOf("prologue");
                Text tx = null;
                for (int i = 0; v && i < ls.Count; i++)
                {
                    v.ShowLine(i, true); yield return null;
                    tx = v.BoxRT ? v.BoxRT.Find("Text")?.GetComponent<Text>() : null;
                    if (tx && tx.alignment != TextAnchor.MiddleCenter) break;      // 해설 줄은 건너뜀
                }
                yield return Wait(0.3f);
                bool mid = tx && tx.alignment == TextAnchor.MiddleLeft;
                var tr = tx ? tx.rectTransform : null; var bx = tr ? tr.parent as RectTransform : null;
                float topGap = bx && tr ? CanvasRect(bx).yMax - CanvasRect(tr).yMax : 0;
                Check(mid && topGap >= 70, $"#9 대사 글 = 이름표 아래 ~ 단추 줄 위 칸의 세로 가운데 (칸 위 여백 {topGap:0} · 예전 56 + 위에 붙임)");
                Capture("r14_16_story");
                if (StoryView.Cur) Object.Destroy(StoryView.Cur.gameObject);
            }

            Popup.CloseAll(); Game.ToLobby(); yield return null;
            running = false;
        }
    }
}
