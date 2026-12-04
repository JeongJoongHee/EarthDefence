// 타워 기대 DPS 계산 엔진 — `타워_기대DPS_및_가치_분석.html`(Antigravity, 12-04) 의 calc 공식을
// 표 값(Rate · Rate2 · Cooldown · Tick · Hits · Count · Duration · Radius · Pierce)과 Config 값으로 바꿔 쓴 것.
// 변경 전 값을 넣으면 원 문서와 같은 숫자가 나온다 (tools/dps_sim_check.js 로 확인).
// 카드 배율(7장 빌드) · 유틸 점수 · 약점/카운터 수 같은 문서 상수는 그대로 둔다.
// 이 파일은 tools/dps_sim_build.py 가 HTML 안에 그대로 넣는다 (node 에서도 require 가능).

const META_LV = {
  1:  { dmg: 1.00, cd: 1.00, gCd: 1.00 },
  15: { dmg: 1.84, cd: 0.94, gCd: 1 - (1 - 0.94) * 1.25 },
  30: { dmg: 2.74, cd: 0.82, gCd: 1 - (1 - 0.82) * 1.25 },
  45: { dmg: 3.64, cd: 0.76, gCd: 1 - (1 - 0.76) * 1.25 },
};

const WEIGHT_PRESETS = {
  bal:   { boss: 20, swarm: 20, grow: 20, util: 25, stage: 15 },
  boss:  { boss: 35, swarm: 10, grow: 25, util: 15, stage: 15 },
  wave:  { boss: 10, swarm: 35, grow: 20, util: 20, stage: 15 },
  party: { boss: 15, swarm: 15, grow: 15, util: 40, stage: 15 },
};

// 계산에 쓰는 Config 키 (없으면 이 값)
const CFG_DEFAULT = {
  Turret_Cd_Mul: 2, Crit_Rate: 0.05, Crit_Dmg: 1.5,
  Fire_Base_Burn_Rate: 3, Fire_Base_Burn_Sec: 2.5,
  Tesla_Overload: 1, Bolt_Strike_Mul: 1, Explode_Rate: 20,
  Focus_Hold_Max: 7, Charge_Need: 130, Charge_Time: 3, Charge_Interval: 0.1,
};

function crit0(c) { return 1 + c.Crit_Rate * (c.Crit_Dmg - 1); }
function eff(p, c, lv) { return p.cd * c.Turret_Cd_Mul * lv.cd; }

// 집중 빔 램프 합 (35틱 · 0.2초 = 기준 1)
function focusRamp(n, tick) {
  let s = 0;
  for (let i = 0; i < n; i++) s += 1 + Math.min(1.2, 0.15 * i * tick);
  return s;
}
const FOCUS_REF = focusRamp(35, 0.2);

// 각 함수: (p = 터렛 표 값, c = Config, lv = 메타 레벨, crowd = 밀집도, aff = 상성) → DPS 들
const CALC = {
  tesla(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c), ov = c.Tesla_Overload, cd7 = cd / 1.2;
    const perBlast = Math.max(1, 1 + crowd * (p.rad / 0.9));
    const chain = 1 + p.hits * 0.7, chain7 = 1 + (p.hits + 2) * 0.7;
    return {
      cd,
      baseSingle: p.rate / cd * m,
      baseBoss:   p.rate * (1 + ov) / cd * m,
      baseSwarm:  p.rate * chain * perBlast / cd * m,
      aBoss:  p.rate * (1 + ov) * 1.588125 * 2.5 / cd7 * m,
      aSwarm: (p.rate * chain7 * perBlast + 0.7 * p.rate * chain * Math.max(1, perBlast * 0.75) * 0.84) * 2.5 / cd7 * m,
      bBoss:  p.rate * (1 + ov) * 1.40 * 2.5 / cd7 * m,
      bSwarm: p.rate * chain7 * perBlast * 1.40 * 2.5 / cd7 * m,
    };
  },
  hive(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c), cd7 = cd / 1.2;
    const base = p.rate * p.count * p.hits / cd * m;
    const norm7 = p.rate * p.count * (p.hits + 4) * 2.0 / cd7 * m;
    return { cd, baseSingle: base, baseBoss: base, baseSwarm: base,
      aBoss: norm7 * 1.50, aSwarm: norm7 * 1.40, bBoss: norm7 * 1.64, bSwarm: norm7 * 1.64 };
  },
  vortex(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c);
    const k = (p.dur / p.tick) / 14;
    const tg = Math.max(1.5, 5.0 * crowd * (p.rad / 1.05));
    return {
      cd,
      baseSingle: p.rate * 10 * k / cd * m,
      baseBoss:   p.rate * 6 * k / cd * m,
      baseSwarm:  p.rate * 10 * k * tg / cd * m,
      aBoss:  p.rate * 7 * k * 2.0 * 1.45 / cd * m,
      aSwarm: p.rate * 18 * k * tg * 2.0 * 1.896 / cd * m,
      bBoss:  (p.rate * 7 * k + 180) * 2.0 / cd * m,
      bSwarm: (p.rate * 18 * k * tg + 180 * Math.max(2, tg * 1.2)) * 2.0 / cd * m,
    };
  },
  guardian(p, c, lv, crowd, aff) {
    const cd = p.cd * c.Turret_Cd_Mul * lv.gCd, m = lv.dmg * aff * crit0(c);
    const base = p.rate / cd * m;
    const norm7 = base * 2.5 * 1.2;
    const nsps = 1.0 / (cd / 1.2);
    const chargeTime = c.Charge_Need / (nsps * 1.5);
    const cycle = chargeTime + c.Charge_Time;
    const normalEquiv = nsps * chargeTime;
    const chargeEquiv = (c.Charge_Time / c.Charge_Interval) * 2.0 * 3.2;
    const pierceTg = Math.min(4.0, Math.max(1.5, 3.5 * crowd));
    return {
      cd, baseSingle: base, baseBoss: base, baseSwarm: base,
      aBoss:  norm7 * 1.45,
      aSwarm: norm7 * (1 + 0.2 * 2.25 * Math.max(1.5, 3.5 * crowd)),
      bBoss:  norm7 * (normalEquiv + chargeEquiv) / (nsps * cycle),
      bSwarm: norm7 * (normalEquiv + chargeEquiv * pierceTg) / (nsps * cycle),
    };
  },
  wheel(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c), cd7 = cd / 1.2;
    const bR = c.Fire_Base_Burn_Rate, bS = c.Fire_Base_Burn_Sec;
    const k = (p.dur / p.tick) / 55;
    const hitsM = Math.min(p.hits, Math.round(35 * k * Math.pow(crowd, 0.7)));
    const hS = Math.min(p.hits, 10 * k), hB = Math.min(p.hits, 12 * k);
    const burnS = bR * 6.0 * (bS / 2.5) / cd, burnB = bR * 8.0 * (bS / 2.5) / cd;
    const burnM = bR * bS * Math.min(14, 10 * crowd) / cd;
    return {
      cd,
      baseSingle: p.rate * hS / cd * m + burnS,
      baseBoss:   p.rate * hB / cd * m + burnB,
      baseSwarm:  p.rate * hitsM / cd * m + burnM,
      aBoss:  p.rate * hB * 1.8 * 2.0 * 1.25 / cd7 * m + bR,
      aSwarm: p.rate * hitsM * 1.8 * 2.0 * 1.45 / cd7 * m + bR * 4,
      bBoss:  p.rate * hB * 1.8 * 2.3 * 1.55 / cd7 * m + bR,
      bSwarm: p.rate * hitsM * 1.8 * 2.3 * 1.55 / cd7 * m + bR * 4,
    };
  },
  laser(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c), cd7 = cd / 1.2;
    const T = p.dur / p.tick;
    const tg = Math.max(1.5, 3.0 * crowd);
    const baseSingle = p.rate * T / cd * m;
    const norm7 = 2.0 * 1.3 * 1.2;
    return {
      cd, baseSingle, baseBoss: baseSingle, baseSwarm: baseSingle * tg,
      aBoss:  baseSingle * norm7 * 1.25,
      aSwarm: baseSingle * tg * norm7 * 2.0,
      bBoss:  p.rate * 6.0 * (T / 10) * 2.75 * 1.25 / cd7 * m,
      bSwarm: p.rate * 32.0 * crowd * (T / 10) * 2.75 * 1.25 / cd7 * m,
    };
  },
  bolt(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c);
    const tg = Math.max(1.2, 2.5 * crowd * (p.rad / 0.68));
    const base = p.rate * c.Bolt_Strike_Mul / cd * m;
    return {
      cd, baseSingle: base, baseBoss: base, baseSwarm: base * tg,
      aBoss:  base * 2.0 * 1.4,
      aSwarm: base * tg * 2.0 * 1.4 * 1.70,
      bBoss:  base * 3.0 * 1.4 * 1.80,
      bSwarm: base * tg * 3.0 * 1.4 * 1.80,
    };
  },
  cannon(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c), cd7 = cd / 1.2;
    const tg = Math.max(1.5, 5.0 * crowd * (p.rad / 1.45));
    const pellet = 36 * (p.rate / 75);
    const critB = 1 + (c.Crit_Rate + 0.30) * (c.Crit_Dmg + 0.5 - 1);
    const mB = lv.dmg * aff * critB;
    const apTg = Math.min(3.0, Math.max(1.5, 3.0 * crowd));
    const ap = p.rate * 3.4;
    return {
      cd,
      baseSingle: (p.rate + p.rate2) / cd * m,
      baseBoss:   (p.rate + p.rate2) / cd * m,
      baseSwarm:  (p.rate + p.rate2 * tg) / cd * m,
      aBoss:  (p.rate + p.rate2 + pellet) * 3.0 / cd7 * m,
      aSwarm: ((p.rate + p.rate2 * tg) + 3 * Math.min(3.5, 2.5 * crowd) * pellet) * 3.0 / cd7 * m,
      bBoss:  ap * 3.0 / (cd7 * 1.1) * mB,
      bSwarm: ap * apTg * 3.0 / (cd7 * 1.1) * mB,
    };
  },
  focus(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c), cd7 = cd / 1.2;
    const ratio = focusRamp(Math.round(c.Focus_Hold_Max / p.tick), p.tick) / FOCUS_REF;
    const baseSingle = p.rate * 39.23 / cd * m;
    const baseBoss = p.rate * 52.937 * ratio / cd * m;
    const aBoss = p.rate * 162.684 * ratio * 3.0 / cd7 * m;
    const aoeTg = Math.max(1.5, 4.5 * crowd);
    return {
      cd, baseSingle, baseBoss, baseSwarm: baseSingle,
      aBoss, aSwarm: aBoss,
      bBoss:  baseBoss * 3.0 * 1.2,
      bSwarm: baseSingle * 3.0 * 1.2 * (1 + aoeTg * 0.55),
    };
  },
  missile(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c);
    const bR = c.Fire_Base_Burn_Rate, bS = c.Fire_Base_Burn_Sec;
    const tg = Math.max(1.5, 4.5 * crowd * (p.rad / 1.35));
    const burnS = Math.min(bR, bR * bS / cd);
    const subTg = Math.max(1.2, 3.0 * crowd);
    const fTg = Math.max(1.2, 2.5 * crowd);
    const baseSingle = (p.rate + p.rate2) / cd * m + burnS;
    return {
      cd, baseSingle, baseBoss: baseSingle,
      baseSwarm: (p.rate + p.rate2 * tg) / cd * m + burnS * tg,
      aBoss:  (p.rate + p.rate2) * 4.2 * 2.5 / cd * m + bR,
      aSwarm: ((p.rate + p.rate2 * tg) + 4 * 0.8 * (p.rate + p.rate2 * subTg)) * 2.5 / cd * m + bR * tg,
      bBoss:  (p.rate + p.rate2) * 1.975 * 3.4 * 3.3 / cd * m + bR,
      bSwarm: (p.rate * 3.3 + p.rate2 * 0.65 * fTg) * 3.4 * 3.3 / cd * m + bR * fTg,
    };
  },
  rail(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c);
    const tg = Math.min(p.pierce + 1, Math.max(1.5, 3.5 * crowd));
    const ex = 2 * c.Explode_Rate;
    return {
      cd,
      baseSingle: p.rate / cd * m, baseBoss: p.rate / cd * m,
      baseSwarm:  p.rate * tg / cd * m,
      aBoss:  p.rate * 2.3 * 3.4 / cd * m,
      aSwarm: (p.rate * 1.5 * tg + tg * 2 * ex * Math.min(3.5, 2.0 * crowd)) * 3.4 / cd * m,
      bBoss:  p.rate * 1.5 * 3.4 / cd * m,
      bSwarm: (p.rate * 1.5 * tg + 2 * 3 * Math.min(2.0, 1.5 * crowd) * p.rate * 0.52) * 3.4 / cd * m,
    };
  },
  drone(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c), cd7 = cd / 1.2;
    const T = p.dur / p.tick;
    const tg = Math.max(1.5, 4.5 * crowd * (p.rad / 0.9));
    const r7 = p.rate + 4;
    return {
      cd,
      baseSingle: p.rate * T * 4 / 7 / cd * m,
      baseBoss:   p.rate * T / cd * m,
      baseSwarm:  p.rate * T * 5 / 7 * tg / cd * m,
      aBoss:  r7 * T * 9 / 7 * 1.86 / cd7 * m,
      aSwarm: (r7 * T * 6.5 / 7 * tg * 1.86 + 25 * 1.86 * 3 * Math.max(1, 2 * crowd)) / cd7 * m,
      bBoss:  r7 * T * 9 / 7 / cd7 * m,
      bSwarm: r7 * T * 6.5 / 7 * tg * 2.2 / cd7 * m,
    };
  },

  // ---- 미출시 6종 (s = 단일 · b = 보스 · sw = 물량) ----
  boomerang(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c);
    const s = p.rate * 2 / cd * m;
    return { cd, s, b: s, sw: s * Math.max(1.5, 3.5 * crowd) };
  },
  frost_cannon(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c);
    const s = p.rate / cd * m;
    return { cd, s, b: s, sw: s * Math.max(1.5, 4.5 * crowd * (p.rad / 1.35)) };
  },
  flamethrower(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c);
    const T = p.dur / p.tick;
    const burn = c.Fire_Base_Burn_Rate * (p.dur + c.Fire_Base_Burn_Sec) / cd;
    const s = (p.rate * T + 50) / cd * m + burn;
    const b = (p.rate * T + 90) / cd * m + burn;
    return { cd, s, b, sw: s * Math.max(1.5, 3.5 * crowd) };
  },
  plasma_saw(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c);
    const T = p.dur / p.tick, per = p.rate / 3;
    const tg = Math.max(1.5, 3.5 * crowd);
    return { cd,
      s:  (p.rate + per * T * 2 / 3) / cd * m,
      b:  (p.rate + per * T) / cd * m,
      sw: (p.rate + per * T * 2 / 3 * tg) / cd * m };
  },
  meteor_mortar(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv), m = lv.dmg * aff * crit0(c);
    const burn = c.Fire_Base_Burn_Rate * (0.7 + c.Fire_Base_Burn_Sec) / cd;
    const s = p.rate * p.count / cd * m + burn;
    return { cd, s, b: s, sw: s * Math.max(1.5, 4.0 * crowd * (p.rad / 1.2)) };
  },
  prism_beacon(p, c, lv, crowd, aff) {
    const cd = eff(p, c, lv);
    const uptime = Math.min(1, p.dur / cd);
    const buffPct = (p.rate / 100) * (1 + (lv.dmg - 1) * 0.4);
    const partyBase = 200 * (2 / c.Turret_Cd_Mul) * lv.dmg * aff;
    return { cd, s: 0, b: 0, sw: 0, uptime, buffPct, contrib: partyBase * buffPct * uptime };
  },
};

// 한쪽(전 또는 후) 전체 계산. meta = 타워 설명 목록, tbl = {id: 표 값}, cfg = Config
function computeSide(meta, tbl, cfg, st) {
  const lv = META_LV[st.metaLv];
  const W = WEIGHT_PRESETS[st.preset];
  const c = Object.assign({}, CFG_DEFAULT, cfg);
  const open = meta.filter(t => !t.upcoming);
  const items = open.map(t => {
    const r = CALC[t.id](tbl[t.id], c, lv, st.crowd, st.aff);
    const bestBoss7 = Math.max(r.aBoss, r.bBoss);
    const bestSwarm7 = Math.max(r.aSwarm, r.bSwarm);
    const utilScore = t.util.amp + t.util.cc + t.util.spec + t.util.rel;
    let stageScore = (t.weakCnt / 24) * 6 + (t.counterCnt / 37) * 9;
    if (t.freeSlot) stageScore = Math.min(15, (t.weakCnt / 24) * 6 + 7.5);
    const partyAdd = t.partyAdd * (2 / c.Turret_Cd_Mul) * (lv.dmg / lv.cd) * st.aff;
    return Object.assign({ id: t.id }, r, { bestBoss7, bestSwarm7, utilScore, stageScore, partyAdd });
  });
  const mx = k => Math.max(...items.map(x => x[k]));
  const maxBoss = mx("baseBoss"), maxSwarm = mx("baseSwarm"), maxB7 = mx("bestBoss7"), maxM7 = mx("bestSwarm7");
  const growRaws = items.map(x => 0.5 * (x.bestBoss7 / maxB7) + 0.5 * (x.bestSwarm7 / maxM7));
  const maxGrow = Math.max(...growRaws);
  items.forEach((x, i) => {
    x.sBoss = W.boss * (x.baseBoss / maxBoss);
    x.sSwarm = W.swarm * (x.baseSwarm / maxSwarm);
    x.sGrow = W.grow * (growRaws[i] / maxGrow);
    x.sUtil = W.util * (x.utilScore / 25);
    x.sStage = W.stage * (x.stageScore / 15);
    x.total = x.sBoss + x.sSwarm + x.sGrow + x.sUtil + x.sStage;
    x.combatAxis = (x.sBoss + x.sSwarm + x.sGrow) / (W.boss + W.swarm + W.grow) * 60;
    x.supportAxis = (x.sUtil + x.sStage) / (W.util + W.stage) * 40;
    x.tier = x.total >= 72 ? "S" : x.total >= 58 ? "A" : x.total >= 46 ? "B" : "C";
  });
  [...items].sort((a, b) => b.total - a.total).forEach((x, i) => { x.rank = i + 1; });
  const up = meta.filter(t => t.upcoming).map(t =>
    Object.assign({ id: t.id }, CALC[t.id](tbl[t.id], c, lv, st.crowd, st.aff)));
  const byId = {};
  items.concat(up).forEach(x => { byId[x.id] = x; });
  return { items, up, byId };
}

if (typeof module !== "undefined") module.exports = { META_LV, WEIGHT_PRESETS, CFG_DEFAULT, CALC, computeSide };
