using System;
using UnityEngine;
using UnityEngine.UI;

namespace EarthDef
{
    /// <summary>
    /// 12-03 12차 #15 "카피 대장의 스펙을 전투력으로 환산 · 오르면 토스트로 얼마나 올랐는지".
    /// 공식 = 요청 사항/12차_수정안_기획서.md 4.2절 그대로 (Antigravity) — 공격 지수 + 생존 지수 + 장착 회로 점수.
    /// 세이브가 저장될 때(로비 · 전투 밖) 다시 계산해 지난 값보다 오르면 PowerToast — 강화 · 장착 · 외형 등 어디서 올라도 한 곳에서 잡음.
    /// Config Combat_Power_On 0 = 숫자 · 토스트 모두 숨김.
    /// </summary>
    public static class CombatPower
    {
        public static bool On => Tables.Ci("Combat_Power_On", 1) == 1;
        static long lastCp = -1;
        /// <summary>시험용: 마지막으로 잰 값 · 토스트를 띄운 수</summary>
        public static long Last => lastCp;
        public static int Toasts;

        public static long Calc(SaveData s)
        {
            if (s == null) return 0;
            var lo = Loadout.Build(s);
            // 1. 공격 지수
            double effAtk = lo.AtkOf(s);
            double critRate = Math.Min(1.0, Tables.C("Crit_Rate", 0.05) + lo.TS("*", "crit") / 100.0);
            double critDmg = Tables.C("Crit_Dmg", 1.5) + lo.critDmg / 100.0;
            double critMul = 1.0 + critRate * Math.Max(0.0, critDmg - 1.0);
            double cdMul = 1.0 + Math.Max(0.0, lo.TS("*", "cd")) / 100.0;
            double tSum = 0; int tCnt = 0;
            foreach (var tr in Tables.Turrets)
                if (s.Unlocked(tr)) { tSum += Tables.Lv(s.TurretLv(tr.id)).dmgBonus; tCnt++; }
            double turretMul = 1.0 + (tCnt > 0 ? tSum / tCnt : 0.0);
            double skinMul = 1.0 + (s.skins != null ? s.skins.Count : 0) * 0.03;
            double atkScore = effAtk * critMul * cdMul * turretMul * skinMul * 10.0;
            // 2. 생존 지수
            double effHp = lo.HpOf(s), effShield = lo.ShieldOf(s);
            double reduceInv = 1.0 / Math.Max(0.25, lo.ReduceMul);
            int fStars = 0;
            if (s.frames != null)
                foreach (var f in s.frames) { var sp = f.Split(':'); if (sp.Length == 2 && int.TryParse(sp[1], out int st)) fStars += st; }
            double frameMul = 1.0 + fStars * 0.03;
            double defScore = (effHp + effShield * 1.2) * reduceInv * frameMul * 0.15;
            // 3. 장착 회로
            double chipScore = 0;
            foreach (var c in s.chips) if (c.at >= 0 && c.Row != null) chipScore += c.q * 45.0;
            return (long)Math.Round(atkScore + defScore + chipScore);
        }

        /// <summary>기준만 새로 잼 (토스트 없음) — 세이브를 읽은 직후 · 로비에 들어올 때</summary>
        public static void Sync() { if (SaveData.Cur != null) lastCp = Calc(SaveData.Cur); }

        /// <summary>저장 뒤 (SaveData.Save): 전투 밖이면 다시 재서 오른 만큼 토스트 · 내려가면 기준만 바꿈</summary>
        public static void CheckNotify()
        {
            var s = SaveData.Cur;
            if (s == null || !On || Battle.I != null) return;
            long now = Calc(s);
            if (lastCp >= 0 && now > lastCp) { Toasts++; PowerToast.Show(now - lastCp, now); }
            lastCp = now;
        }

        public static string Label(long v) => L.F("cp_label", Num.Comma(v));

        /// <summary>금빛 테두리 어두운 알약 + 검 + "전투력 N" (로비 전투 탭 · 터렛 탭 · 장비 탭) — 돌려준 글자의 부모가 알약 (자리는 부르는 쪽이 정함)</summary>
        public static Text Badge(Transform parent, string name, int size)
        {
            var box = UIKit.FrameBox(parent, "pill_dark", Art.Hex("#ffd85e"), name, false, Art.Hex("#ffd85e")); box.raycastTarget = false;
            var fr = box.transform.Find("Frame"); if (fr) fr.name = "CpFrame";   // 화면 "Frame" (외형 단추) 찾기와 헷갈리지 않게
            var ic = UIKit.Img(box.rectTransform, Art.Icon("sword"), "Sword"); ic.raycastTarget = false; ic.preserveAspect = true;
            ic.rectTransform.anchorMin = new Vector2(0, 0); ic.rectTransform.anchorMax = new Vector2(0, 1); ic.rectTransform.pivot = new Vector2(0, 0.5f);
            ic.rectTransform.offsetMin = new Vector2(14, 6); ic.rectTransform.offsetMax = new Vector2(14 + size * 1.3f, -6);
            var t = UIKit.EmphLabel(box.rectTransform, "", size, Art.Gold); t.name = "Power"; t.rectTransform.Fill(20 + size * 1.3f, 2, 14, 0);
            badgeSize[t] = size;
            return t;
        }
        /// <summary>알약 글자 새로 (숨김 설정이면 알약째 숨김)</summary>
        public static void SetBadge(Text t, SaveData s)
        {
            if (!t) return;
            t.transform.parent.gameObject.SetActive(On);
            if (On) UIKit.Fit(t, Label(Calc(s)), badgeSize.TryGetValue(t, out int z) ? z : 30);   // 처음 크기로 (줄어든 크기를 다시 기준으로 쓰면 새로고침마다 작아짐)
        }
        static readonly System.Collections.Generic.Dictionary<Text, int> badgeSize = new();
    }

    /// <summary>전투력 상승 토스트: 화면 위쪽 따로 된 자리 (보통 토스트를 지우지 않음) — 금빛 테두리 알약 + 검 + "전투력 +125 (1,600)" · 빨리 여러 번 오르면 더해서 다시 시작</summary>
    public class PowerToast : MonoBehaviour
    {
        public static PowerToast Cur;
        public static string LastText;   // 시험용
        long sum, total; float t; Text tx; CanvasGroup cg; RectTransform rt; Vector2 pos0;
        const float Pop = 0.18f, Hold = 1.5f, Fade = 0.4f;

        public static void Show(long delta, long total)
        {
            if (UIRoot.I == null) { LastText = L.F("cp_up", Num.Comma(delta), Num.Comma(total)); return; }
            if (Cur) { Cur.sum += delta; Cur.total = total; Cur.t = Pop; Cur.Refresh(); Audio.Play(Audio.Sfx.Upgrade, 0.45f); return; }
            var box = UIKit.FrameBox(UIRoot.I.popups, "pill_dark", Art.Hex("#ffd85e"), "PowerToast", false, Art.Hex("#ffd85e"));
            box.raycastTarget = false;
            var r = box.rectTransform; r.Place(0.5f, 0.82f, Vector2.zero, new Vector2(680, 86));
            var ic = UIKit.Img(r, Art.Icon("sword"), "Sword"); ic.raycastTarget = false; ic.preserveAspect = true; ic.rectTransform.Place(0, 0.5f, new Vector2(26, 0), new Vector2(66, 66), new Vector2(0, 0.5f));
            var pt = box.gameObject.AddComponent<PowerToast>();
            pt.rt = r; pt.pos0 = r.anchoredPosition; pt.sum = delta; pt.total = total;
            pt.tx = UIKit.EmphLabel(r, "", 40, Art.Hex("#ffe27a")); pt.tx.name = "Text"; pt.tx.rectTransform.Fill(96, 4, 20, 0);
            pt.cg = box.gameObject.AddComponent<CanvasGroup>(); pt.cg.blocksRaycasts = false;
            pt.Refresh();
            Cur = pt;
            Audio.Play(Audio.Sfx.Upgrade, 0.45f);
        }

        void Refresh() { LastText = L.F("cp_up", Num.Comma(sum), Num.Comma(total)); UIKit.Fit(tx, LastText, 40); }

        void Update()
        {
            if (Battle.I != null) { Destroy(gameObject); return; }      // 전투로 들어가면 바로 지움 (화면 위 줄 · 체력바를 가리지 않게)
            t += Time.unscaledDeltaTime;
            float k = Mathf.Clamp01(t / Pop);
            transform.localScale = Vector3.one * (0.8f + 0.2f * (1 - (1 - k) * (1 - k)) + Mathf.Sin(k * Mathf.PI) * 0.05f);
            float f = Mathf.Clamp01((t - Pop - Hold) / Fade);
            cg.alpha = 1 - f * f;
            rt.anchoredPosition = pos0 + new Vector2(0, f * 40f);
            if (t >= Pop + Hold + Fade) Destroy(gameObject);
        }
        void OnDestroy() { if (Cur == this) Cur = null; }
    }
}
