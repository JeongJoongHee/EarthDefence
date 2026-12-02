using UnityEngine;

namespace EarthDef
{
    /// <summary>
    /// 전투 특수 능력 단추 2개 (11-21 → 12-02 11차 수정안 #6 #13 #14 로 바뀜, 명세 = 요청 사항/11차_수정안_기획서.md 5절).
    ///  · 왼쪽 = 착용 코스튬의 액티브 (Look 표 Costume Skill_* 칸) — 쿨타임 Skill_Cd · 지속 Skill_Dur
    ///      overdrive    : 대장 카피 공속 +Val1% · 피해 +Val2%            (기본 우주 대원 = "버닝")
    ///      shield_haste : 기지 보호막 최대 체력 Val1% + 아군 모두 공속 +Val2%
    ///      burst_vuln   : 화면의 적 밀쳐내기(보스 제외) + ATK x Val1% 피해 + 받는 피해 +Val2%
    ///      meteor_burn  : 화면의 적 ATK x Val1% 피해 + 화상 + 아군 모두 피해 +Val2%
    ///      team_crit    : 아군 모두 치명 확률 +Val1%p · 치명 피해 +Val2%
    ///      yuzu_blessing: 기지 체력 Val1% 회복(0 이면 보호막 Skill_Yuzu_Shield%) + 아군 모두 피해 +Val2% · 공속 +Skill_Yuzu_Haste%
    ///  · 오른쪽 = 착용 기지 돔의 액티브 (Frame 표, 한 판 Uses 번 · 쓴 뒤 Cooldown 초 기다림) — 기본 돔(effect none)이면 단추 없음
    ///      freeze_all(얼음) 적 모두 Val 초 빙결 · atk_buff(무지개) Duration 초 공격력 +Val% · invuln(가시) Val 초 무적 · heal_pct(꽃) 체력 Val% 회복
    ///  · 전투 시작 Skill_First_Wait 초 뒤부터 · Config Skill_On 0 = 단추 숨김
    /// 예전 자동 효과(별똥별 비 · 얼림 · 회복 · 반격 · 부활 · 골드)는 없어짐 (Battle.FrameStep).
    /// </summary>
    public partial class Battle
    {
        public float burnT, skillCdG, skillCdD;
        public int burnUsed, domeUsed;
        float burnFx, teamFx;
        /// <summary>착용 코스튬 (액티브 표)</summary>
        public LookRow costume;
        public string actKind = ""; public double actV1, actV2;
        /// <summary>코스튬 액티브의 아군 전체 버프 (남은 초 · 피해 + · 공속 +% · 치명 + · 치명 피해 +)</summary>
        public float teamT; public double teamDmg, teamCd, teamCrit, teamCritDmg;
        /// <summary>무지개 돔: 남은 초 · 공격력 + (1 = +100%)</summary>
        public float domeAtkT; public double domeAtkBonus;
        public int domeFired;   // 시험용

        public static bool SkillOn => Tables.Ci("Skill_On", 1) == 1;
        public bool HasCostumeSkill => costume != null && costume.HasSkill && (costume.id != "basic" || Tables.Ci("Basic_Costume_Skill", 1) == 1);
        public bool HasDome => frame != null && frame.effect != "none" && frame.uses > 0;
        public float BurnCdMax => costume != null && costume.skillCd > 0 ? costume.skillCd : Tables.Cf("Burn_Cd", 45f);
        public float DomeCdMax => frame != null && frame.cd > 0 ? (float)frame.cd : 20f;
        /// <summary>코스튬 액티브가 켜져 있는 동안 (이름은 예전 "버닝" 그대로)</summary>
        public bool Burning => burnT > 0;
        public bool CanBurn => SkillOn && st == St.Play && skillCdG <= 0 && Guardian != null && lab == null && HasCostumeSkill;
        public bool CanDome => SkillOn && st == St.Play && skillCdD <= 0 && lab == null && HasDome && !DomeSpent;
        /// <summary>돔 액티브를 이 판에 다 씀</summary>
        public bool DomeSpent => HasDome && domeUsed >= frame.uses;
        public int DomeLeft => HasDome ? Mathf.Max(0, frame.uses - domeUsed) : 0;
        bool Overdrive => burnT > 0 && actKind == "overdrive";
        /// <summary>대장 카피 공격 간격에 곱함 (TurretUnit) — overdrive</summary>
        public float BurnCdMul => Overdrive ? 1f / (1f + (float)actV1 / 100f) : 1f;
        /// <summary>대장 카피 피해에 곱함 (Combat.Calc) — overdrive</summary>
        public double BurnDmgMul => Overdrive ? 1 + actV2 / 100.0 : 1;
        /// <summary>아군 모두 공속 % (Run.Cooldown)</summary>
        public double TeamCdPct => teamT > 0 ? teamCd : 0;
        public double TeamCrit => teamT > 0 ? teamCrit : 0;
        public double TeamCritDmg => teamT > 0 ? teamCritDmg : 0;
        /// <summary>아군 모두 피해에 곱함 (Combat.Calc): 코스튬 팀 피해 x 무지개 돔 공격력</summary>
        public double TeamDmgMul => (teamT > 0 ? 1 + teamDmg : 1) * (domeAtkT > 0 ? 1 + domeAtkBonus : 1);
        public bool Invulnerable => invulnT > 0;

        void SkillStart()
        {
            costume = SaveData.Cur != null ? Tables.Costume(SaveData.Cur.costume) : null;
            burnT = teamT = domeAtkT = 0; burnUsed = domeUsed = domeFired = 0; actKind = "";
            teamDmg = teamCd = teamCrit = teamCritDmg = domeAtkBonus = 0;
            skillCdG = skillCdD = Tables.Cf("Skill_First_Wait", 10f);
        }

        void Team(float dur, double dmg = 0, double cdPct = 0, double crit = 0, double critDmg = 0)
        {
            teamT = dur; teamDmg = dmg; teamCd = cdPct; teamCrit = crit; teamCritDmg = critDmg;
            foreach (var u in units) if (u) Fx.Ring((Vector2)u.transform.position + Vector2.up * 0.6f, 1.2f, Art.Hex("#ffd36e"));
        }

        void AddShield(double pct)
        {
            shield += baseMax * pct / 100.0; shieldMax = System.Math.Max(shieldMax, shield);
            Fx.Ring(World.BaseCenter, 4.5f, Art.Sky);
        }

        /// <summary>왼쪽 단추: 착용 코스튬의 액티브</summary>
        public bool UseBurn()
        {
            if (!CanBurn) return false;
            var c = costume;
            actKind = c.skillKind; actV1 = c.skillVal1; actV2 = c.skillVal2;
            float dur = Mathf.Max(0.1f, c.skillDur);
            burnT = dur; skillCdG = BurnCdMax; burnUsed++;
            var g = run.turrets[0];
            switch (actKind)
            {
                case "shield_haste": AddShield(actV1); Team(dur, cdPct: actV2); break;
                case "team_crit": Team(dur, crit: actV1 / 100.0, critDmg: actV2 / 100.0); break;
                case "yuzu_blessing":
                    if (actV1 > 0) { Heal(actV1 / 100.0); Fx.Glow(World.BaseCenter, 2.4f, new Color(1f, 0.85f, 0.35f, 0.6f), 0.5f); }
                    else AddShield(Tables.C("Skill_Yuzu_Shield", 12));
                    Team(dur, dmg: actV2 / 100.0, cdPct: Tables.C("Skill_Yuzu_Haste", 25));
                    Fx.Ring(World.BaseCenter, 6f, Art.Hex("#ffd34d")); Fx.Ring(World.BaseCenter, 3.5f, Art.Hex("#fff3c4"));
                    break;
                case "burst_vuln":
                case "meteor_burn":
                {
                    bool burst = actKind == "burst_vuln";
                    for (int i = enemies.Count - 1; i >= 0; i--)
                    {
                        if (i >= enemies.Count) continue;
                        var e = enemies[i];
                        if (e.dead || !World.OnField(e.Pos)) continue;
                        if (burst) { if (!e.row.IsBoss) e.Knock(Tables.Cf("Skill_Knock", 1f)); e.Vulnerable(actV2 / 100.0, dur); }
                        else e.Burn(Combat.Atk * Tables.C("Fire_Base_Burn_Rate", 12) / 100.0, Tables.Cf("Burn_Time", 3f), g);
                        Fx.Glow(e.Pos, 0.7f, burst ? new Color(0.75f, 0.9f, 1f, 0.8f) : new Color(1f, 0.55f, 0.2f, 0.85f), 0.3f);
                        Combat.Raw(e, Combat.Atk * actV1 / 100.0 * (1 + e.vuln), false, g, true);
                    }
                    if (!burst) Team(dur, dmg: actV2 / 100.0);
                    Fx.Ring(World.FieldCenter, 6f, burst ? Art.Hex("#bfe3ff") : Art.Hex("#ffb347"));
                    Flush();
                    break;
                }
            }
            var p = (Vector2)Guardian.transform.position + Vector2.up * 0.9f;
            Fx.Ring(p, 1.4f, Art.Hex("#ffb347"));
            Fx.Sparks(p, Art.Hex("#ffb347"), 14, 6f, 1.2f);
            Audio.Play(Audio.Sfx.Upgrade);
            Changed?.Invoke();
            return true;
        }

        /// <summary>오른쪽 단추: 착용 돔의 액티브 (한 판 frame.uses 번)</summary>
        public bool UseDome()
        {
            if (!CanDome) return false;
            if (frame.effect == "heal_pct" && baseHp >= baseMax - 0.5) { Toast.Show(L.T("dome_full_hp"), 1.2f); return false; }   // 꽃 돔: 체력이 가득이면 횟수를 안 씀
            domeUsed++; domeFired++; frameFired++;
            skillCdD = DomeSpent ? 0f : DomeCdMax;
            Color col = frame.glow;
            switch (frame.effect)
            {
                case "freeze_all":
                case "gold_act":
                {
                    float freeze = (float)frameVal;
                    foreach (var e in enemies)
                    {
                        if (e.dead || !World.OnField(e.Pos)) continue;
                        if (e.row.IsBoss && Tables.Ci("Dome_Freeze_Boss", 1) != 1) { float sl = Tables.Cf("Dome_Boss_Slow", 0.5f); e.AddSlow(sl, freeze, sl); }
                        else e.Paralyze(freeze, true);
                        Fx.Ring(e.Pos, 0.6f, Art.Hex("#9fe8ff"));
                    }
                    col = Art.Hex("#9fe8ff");
                    Audio.Play(Audio.Sfx.Zap);
                    break;
                }
                case "atk_buff":
                    domeAtkT = frame.dur > 0 ? frame.dur : 5f; domeAtkBonus = frameVal / 100.0;
                    foreach (var u in units) if (u) Fx.Ring((Vector2)u.transform.position + Vector2.up * 0.6f, 1.4f, Art.Hex("#d9b8ff"));
                    Audio.Play(Audio.Sfx.Upgrade);
                    break;
                case "invuln":
                    invulnT = (float)frameVal;
                    Audio.Play(Audio.Sfx.Break, 0.8f);
                    break;
                case "heal_pct":
                    Heal(frameVal / 100.0);
                    Fx.Glow(World.BaseCenter, 2.2f, new Color(1f, 0.7f, 0.8f, 0.6f), 0.5f);
                    Audio.Play(Audio.Sfx.Upgrade);
                    break;
                case "starfall_act":
                {
                    var g = run.turrets[0];
                    for (int i = enemies.Count - 1; i >= 0; i--)
                        if (i < enemies.Count && !enemies[i].dead && World.OnField(enemies[i].Pos)) Combat.Hit(g, enemies[i], frameVal, false, true);
                    Audio.Play(Audio.Sfx.Break, 0.8f);
                    break;
                }
            }
            Fx.Ring(World.BaseCenter, 6f, col);
            Fx.Ring(World.BaseCenter, 3.5f, Color.white);
            Flush();
            Changed?.Invoke();
            return true;
        }

        void SkillStep(float dt)
        {
            BuffStep(dt);       // 11-22 별빛 증폭탑 버프 시간
            if (skillCdG > 0) skillCdG -= dt;
            if (skillCdD > 0) skillCdD -= dt;
            if (domeAtkT > 0) domeAtkT -= dt;
            if (teamT > 0)
            {
                teamT -= dt;
                if ((teamFx -= dt) <= 0)
                {
                    teamFx = 0.5f;
                    var c = new Color(1f, 0.85f, 0.4f, 0.4f);
                    foreach (var u in units) if (u) Fx.Glow((Vector2)u.transform.position + Vector2.up * 0.6f, 0.8f, c, 0.25f);
                }
            }
            if (invulnT > 0 && (burnFx -= dt) <= 0 && actKind != "overdrive")
            {   // 가시 돔 무적: 기지 둘레 초록 고리
                burnFx = 0.35f;
                Fx.Ring(World.BaseCenter, 4.2f, Art.Hex("#b8e08f"));
            }
            if (burnT <= 0) return;
            burnT -= dt;
            if (actKind != "overdrive") return;
            if ((burnFx -= dt) <= 0 && Guardian)
            {
                burnFx = 0.12f;
                var p = (Vector2)Guardian.transform.position + Vector2.up * 0.8f;
                Fx.Glow(p, 1.1f, new Color(1f, 0.55f, 0.2f, 0.45f), 0.18f);
                Fx.Sparks(p, Art.Hex("#ffb347"), 2, 3f, 0.9f, 70f, 90f);
            }
        }
    }
}
