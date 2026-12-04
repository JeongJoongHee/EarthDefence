"""타워 DPS 비포 · 애프터 시뮬레이터 HTML 만들기.

  PYTHONUTF8=1 python tools/dps_sim_build.py              # 지금 표(xlsx) = 변경 후, tools/dps_sim_before.json = 변경 전
  PYTHONUTF8=1 python tools/dps_sim_build.py --set-before # 지금 표 값을 새 '변경 전' 기준으로 저장한 뒤 만듦

- 변경 후 = Earth_Defence/Table/Turret.xlsx (Turret 시트) + Config.xlsx 를 바로 읽음 (Unity 표 변환 없이도 됨)
- 변경 전 = tools/dps_sim_before.json — 처음 판은 `타워_기대DPS_및_가치_분석.html` 이 계산에 쓴 값
- 계산 = tools/dps_sim_engine.js · 타워 설명 = tools/dps_sim_meta.js · 화면 = tools/dps_sim_template.html
- 결과 = 프로젝트 맨 위 `타워_DPS_비포애프터_시뮬레이터.html`
"""
import json
import os
import sys
from datetime import datetime

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
TABLE = os.path.join(ROOT, "Earth_Defence", "Table")
BEFORE = os.path.join(TOOLS, "dps_sim_before.json")
OUT = os.path.join(ROOT, "타워_DPS_비포애프터_시뮬레이터.html")

COLS = {"Rate": "rate", "Rate2": "rate2", "Tick": "tick", "Cooldown": "cd", "Range": "range",
        "Count": "count", "Hits": "hits", "Duration": "dur", "Radius": "rad", "Pierce": "pierce",
        "Speed": "speed", "Knock": "knock", "Unlock": "unlock", "Enabled": "enabled"}
CFG_KEYS = ["Turret_Cd_Mul", "Crit_Rate", "Crit_Dmg", "Fire_Base_Burn_Rate", "Fire_Base_Burn_Sec",
            "Tesla_Overload", "Bolt_Strike_Mul", "Explode_Rate", "Focus_Hold_Max",
            "Charge_Need", "Charge_Time", "Charge_Interval"]

# 분석 문서(12-04 20:41)가 계산에 쓴 값 중 지금 표와 다른 것 — 처음 '변경 전' 기준을 만들 때만 씀
DOC_DIFF = {
    "hive": {"rate": 35, "cd": 6, "hits": 8},
    "cannon": {"rate": 75, "rate2": 65, "range": 9.5},
    "focus": {"rate": 10},
    "tesla": {"rate": 80, "cd": 2.0},
}
DOC_CFG = {"Charge_Interval": 0.1}


def num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return int(f) if f == int(f) else f


def read_tables():
    wb = openpyxl.load_workbook(os.path.join(TABLE, "Turret.xlsx"), data_only=True, read_only=True)
    rows = list(wb["Turret"].iter_rows(values_only=True))
    head = [str(h).strip() if h is not None else "" for h in rows[0]]
    turret = {}
    for r in rows[1:]:
        if not r or not r[0]:
            continue
        rec = dict(zip(head, r))
        tid = str(rec["Id"]).strip()
        d = {"name": str(rec.get("Name") or "")}
        for col, key in COLS.items():
            if col in rec:
                n = num(rec[col])
                if n is not None:
                    d[key] = n
        turret[tid] = d
    wb = openpyxl.load_workbook(os.path.join(TABLE, "Config.xlsx"), data_only=True, read_only=True)
    cfg = {}
    for r in wb["Config"].iter_rows(values_only=True):
        if r and r[0] in CFG_KEYS:
            cfg[r[0]] = num(r[1])
    return {"turret": turret, "config": cfg}


def main():
    now = read_tables()
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    if "--set-before" in sys.argv:
        before = {"label": f"표 값 {stamp} (--set-before)", **now}
        json.dump(before, open(BEFORE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    elif not os.path.exists(BEFORE):
        b = json.loads(json.dumps(now))
        for tid, ov in DOC_DIFF.items():
            b["turret"][tid].update(ov)
        b["config"].update(DOC_CFG)
        before = {"label": "분석 문서 값 (타워_기대DPS_및_가치_분석.html, 12-04 20:41)", **b}
        json.dump(before, open(BEFORE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    else:
        before = json.load(open(BEFORE, encoding="utf-8"))

    data = {"before": before, "after": {"label": f"지금 표 (Turret.xlsx · Config.xlsx, {stamp} 읽음)", **now},
            "built": stamp}
    read = lambda n: open(os.path.join(TOOLS, n), encoding="utf-8").read()
    html = read("dps_sim_template.html")
    html = html.replace("/*__ENGINE__*/", read("dps_sim_engine.js"))
    html = html.replace("/*__META__*/", read("dps_sim_meta.js"))
    html = html.replace("/*__DATA__*/", "const SIM_DATA = " + json.dumps(data, ensure_ascii=False) + ";")
    open(OUT, "w", encoding="utf-8", newline="\n").write(html)

    # 바뀐 칸 요약
    ch = []
    for tid, a in now["turret"].items():
        b = before["turret"].get(tid, {})
        for k, v in a.items():
            if k != "name" and b.get(k) != v:
                ch.append(f"{tid}.{k} {b.get(k)} -> {v}")
    for k, v in now["config"].items():
        if before["config"].get(k) != v:
            ch.append(f"Config.{k} {before['config'].get(k)} -> {v}")
    print("변경 전 기준:", before["label"])
    print("바뀐 칸", len(ch), "개:", "; ".join(ch) if ch else "없음")
    print("->", OUT)


if __name__ == "__main__":
    main()
