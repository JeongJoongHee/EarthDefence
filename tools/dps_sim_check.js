// 엔진 확인: 변경 전 값(tools/dps_sim_before.json 의 문서 값)을 넣으면
// 원 문서(타워_기대DPS_및_가치_분석.html)의 computeAll 과 같은 숫자가 나오는지 모든 조건 조합으로 비교.
//   node tools/dps_sim_check.js [원 문서 경로]
const fs = require("fs"), path = require("path"), vm = require("vm");
const root = path.join(__dirname, "..");
const docPath = process.argv[2] || path.join(root, "타워_기대DPS_및_가치_분석.html");
const html = fs.readFileSync(docPath, "utf8");
let src = html.split("<script>")[1].split("// ==================== EVENT LISTENERS")[0];
src = src.replace(/function render\(\)[\s\S]*$/, "");
src += "\n;globalThis.__compute = computeAll; globalThis.__state = state; globalThis.__up = UPCOMING_TOWERS; globalThis.__lv = META_LV;";
const ctx = { Math, console };
vm.createContext(ctx);
vm.runInContext(src, ctx);

const { computeSide, CALC, CFG_DEFAULT } = require("./dps_sim_engine.js");
const { TOWER_META } = require("./dps_sim_meta.js");
const before = JSON.parse(fs.readFileSync(path.join(__dirname, "dps_sim_before.json"), "utf8"));

const keys = ["cd", "baseSingle", "baseBoss", "baseSwarm", "aBoss", "aSwarm", "bBoss", "bSwarm", "partyAdd", "total", "rank"];
let n = 0, bad = 0;
for (const metaLv of [1, 15, 30, 45]) for (const crowd of [0.6, 1, 1.5]) for (const aff of [1, 1.5])
for (const preset of ["bal", "boss", "wave", "party"]) {
  Object.assign(ctx.__state, { cdMul: before.config.Turret_Cd_Mul, metaLv, crowd, aff, preset });
  const ref = ctx.__compute();
  const mine = computeSide(TOWER_META, before.turret, before.config, { metaLv, crowd, aff, preset });
  for (const r of ref) {
    const m = mine.byId[r.id];
    for (const k of keys) {
      n++;
      const d = Math.abs(r[k] - m[k]) / Math.max(1e-9, Math.abs(r[k]));
      if (d > 2e-4) { bad++; if (bad < 25) console.log("다름", metaLv, crowd, aff, preset, r.id, k, r[k], m[k]); }
    }
  }
  const lv = ctx.__lv[metaLv];
  for (const u of ctx.__up) {
    const r = u.calc(before.config.Turret_Cd_Mul, lv, crowd, aff), m = mine.byId[u.id];
    for (const k of ["cd", "s", "b", "sw", "contrib"]) {
      if (r[k] === undefined) continue;
      n++;
      const d = Math.abs(r[k] - m[k]) / Math.max(1e-9, Math.abs(r[k]));
      if (d > 2e-4) { bad++; if (bad < 25) console.log("다름", metaLv, crowd, aff, u.id, k, r[k], m[k]); }
    }
  }
}
console.log(`비교 ${n}개 · 다름 ${bad}개`);
process.exit(bad ? 1 : 0);
