# -*- coding: utf-8 -*-
"""12-04 사용자 "지금 1 · 2 · 3 스테이지를 최적의 밸런스로 보고, 이걸 기준으로 100 스테이지까지 스테이지 밸런스를 재산정"
목표 (사용자): 무과금 · 하루 10판 → 30일 = 스테이지 30 · 360일 = 스테이지 100 · 도전 메뉴(무한 · 엘리트 군단)는 숨김 = 측정에서도 안 함

방법 (tools/bal_fit.py 와 같은 생각):
  - 측정(PlayTest.RunBal, 360일 · 하루 10판)에서  P(d) = d 일째 힘,  need(s) = 스테이지 s 를 처음 깬 순간의 힘
  - unit(s) = need(s) / 그때 쓴 배율(s)   (배율 1 일 때 필요한 힘)
  - 새 배율(s) = k x P(목표 날짜(s)) / unit(s)  — k 는 스테이지 1 · 2 · 3 이 지금 배율 그대로 남게 (= 1~3 의 "필요한 힘 / 가진 힘" 비율을 100 까지 똑같이)
  - 목표 날짜 D(s) = 30 x ((s-3)/27)^a  (s > 3) · a 는 D(100) = 360 이 되게 · 1~3 = 지금 값 그대로
  - 같은 기믹(스테이지 끝자리 테마)이 유난히 어렵거나 쉬운 것은 테마 보정 (0.6 ~ 1.6)
  - 적 실제 세기(배율 x 성장 x 계단)는 뒤로 갈수록 안 내려가게
  - Atk_Mul = Hp_Mul (12-04 사용자 결정 "공격력도 체력과 같은 곡선")

사용:
  PYTHONUTF8=1 python tools/stage_fit_1204.py fit <라벨=쓴 배율 파일(- = 지금 표)[,…]> <기준 배율 파일 또는 -> <출력 배율 파일>
  PYTHONUTF8=1 python tools/stage_fit_1204.py apply <배율 파일>      # Stage.xlsx · Stage.csv 의 Hp_Mul · Atk_Mul 만 바꿈 (다른 칸 · 사용자 값 그대로)
"""
import csv, io, json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAL = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'Bal')
XLSX = os.path.join(ROOT, 'Earth_Defence', 'Table', 'Stage.xlsx')
CSV = os.path.join(ROOT, 'Earth_Defence', 'Assets', 'Resources', 'Tables', 'Stage.csv')
N = 100
KEEP = (1, 2, 3)                     # 사용자 "최적" = 그대로
D30, S30, D100 = 30.0, 30, 360.0     # 30일 = 30 · 360일 = 100
A = math.log(D100 / D30) / math.log((N - 3) / (S30 - 3))


def target_day(s):
    return 1.0 if s <= 3 else max(1.0, D30 * ((s - 3) / (S30 - 3)) ** A)   # 첫날(1일) 안에 깨는 4~7 은 모두 1일


def gmean(xs): return math.exp(sum(math.log(max(1e-12, x)) for x in xs) / len(xs))


def linfit(xs, ys):
    n = len(xs); sx, sy = sum(xs), sum(ys)
    den = n * sum(x * x for x in xs) - sx * sx
    k = (n * sum(x * y for x, y in zip(xs, ys)) - sx * sy) / den if abs(den) > 1e-9 else 0
    return k, (sy - k * sx) / n


def now_mul():
    rows = list(csv.DictReader(open(CSV, encoding='utf-8-sig')))
    return [float(r['Hp_Mul']) for r in rows if r['Stage'].strip()][:N]


def cfg():
    rows = list(csv.reader(open(os.path.join(os.path.dirname(CSV), 'Config.csv'), encoding='utf-8-sig')))
    return {r[0]: r[1] for r in rows[1:] if len(r) > 1}


def strength(s, mul, c):
    """적 실제 세기 (배율 x Mon_HP_Growth^(s-1) x 10의 배수 x 계단) — 같은 적 기준"""
    g = float(c.get('Mon_HP_Growth', 1)); ten = float(c.get('Ten_Stage_HP_Mul', 1)) if s % 10 == 0 else 1
    fr = int(float(c.get('Chapter_Step_From', 0) or 0)); steps = (s - fr) // 10 + 1 if fr > 0 and s >= fr else 0
    return mul * g ** (s - 1) * ten * float(c.get('Chapter_Step_HP', 1)) ** steps


def fit(labels, prev, out):
    """labels = 라벨=그때 쓴 배율 파일 (- = 지금 표) 를 쉼표로. 필요한 힘은 모든 측정에서 · 날짜별 힘은 마지막 측정에서만 (표가 바뀌면 벌이도 바뀜).
    prev = 이번에 기준으로 볼 배율 (출력 표의 전 값) — 보통 마지막 라벨의 배율 파일"""
    def rd(f): return now_mul() if f == '-' else [float(x) for x in open(f).read().split(',') if x.strip()]
    pairs = [(x.split('=')[0], rd(x.split('=')[1] if '=' in x else '-')) for x in labels]
    mul_old = rd(prev)
    runs = [json.load(open(os.path.join(BAL, f'bal_{lb}.json'), encoding='utf8')) for lb, _ in pairs]
    labels = [lb for lb, _ in pairs]
    c = cfg()

    def p_of(d):
        m = {x['day']: max(1.0, x['pw']) for x in d['days']}; lastd = max(m)
        xs = [x for x in m if x > lastd - 60]; k, _ = linfit(xs, [math.log(m[x]) for x in xs]) if len(xs) > 2 else (0, 0)
        return lambda day: m[min(lastd, max(1, int(day)))] if day <= lastd else m[lastd] * math.exp(max(k, 0.0005) * (day - lastd))
    pfs = [p_of(d) for d, (_, mu) in zip(runs, pairs) if mu == mul_old] or [p_of(runs[-1])]   # 날짜별 힘 = 기준 배율로 잰 측정들 (씨앗 평균)

    def Pd(day):
        lo = max(1, math.floor(day)); t = max(0.0, day - lo)
        return math.exp(sum((1 - t) * math.log(pf(lo)) + t * math.log(pf(lo + 1)) for pf in pfs) / len(pfs))

    units = {}
    for d, (_, mu) in zip(runs, pairs):
        need = {}
        for f in d['fights']:
            if f['win'] and not f.get('farm') and not f.get('elite') and f['stage'] not in need: need[f['stage']] = f['pw']
        for s, v in need.items(): units.setdefault(s, []).append(v / mu[s - 1])
    unit = {s: gmean(v) for s, v in units.items()}
    cl = sorted(unit)

    def trend(s):      # 앞뒤 7 스테이지 log 직선 (자료가 없는 뒤쪽은 마지막 15 개로 늘림)
        xs = [x for x in cl if abs(x - s) <= 7 and x >= 4]
        if len(xs) < 4: xs = [x for x in cl if x >= 4][-15:] if s > 4 else [x for x in cl if x >= 4][:8]
        k, b = linfit(xs, [math.log(unit[x]) for x in xs])
        return math.exp(k * s + b)
    tr = {s: trend(s) for s in range(1, N + 1)}
    # 테마 보정 (같은 끝자리 = 같은 기믹 차례 · 11 부터 · 0.6 ~ 1.6)
    tf = {}
    for t in range(10):
        xs = [unit[s] / tr[s] for s in cl if s >= 4 and (s - 1) % 10 == t]
        tf[t] = min(1.6, max(0.6, gmean(xs))) if len(xs) >= 2 else 1.0
    g = gmean(list(tf.values())); tf = {t: v / g for t, v in tf.items()}
    raw = {s: Pd(target_day(s)) / (tr[s] * tf[(s - 1) % 10]) for s in range(1, N + 1)}
    # k: 1 · 2 · 3 의 실제 필요한 힘(unit 그대로) 기준 — 지금 배율이 그대로 나오게
    p1 = gmean([max(1.0, next(x['pw'] for x in d['days'] if x['day'] == 1)) for d in runs])   # 1일째 힘은 1~3 배율이 같아 모든 측정 평균
    k = gmean([mul_old[s - 1] * unit.get(s, tr[s]) / p1 for s in KEEP])
    mul = [mul_old[s - 1] if s in KEEP else k * raw[s] for s in range(1, N + 1)]
    # 실제 세기가 안 내려가게
    for i in range(3, N):
        lo = strength(i, mul[i - 1], c) / strength(i + 1, 1, c)
        mul[i] = max(mul[i], lo)
    mul = [round(m, 4) for m in mul]
    open(out, 'w').write(','.join(str(m) for m in mul))
    print('측정', labels, f'a={A:.3f} k={k:.3f}', '· 테마 보정', ' '.join(f'{t + 1}:{v:.2f}' for t, v in tf.items()))
    for s in (1, 2, 3, 4, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100):
        dd = [next((x['day'] for x in d['days'] if x['best'] >= s), None) for d in runs]
        print(f'  {s:3}: 목표 {target_day(s):5.1f}일 · 이번 {"/".join(str(x) if x else "-" for x in dd):>9}일 · 배율 {mul_old[s - 1]:8.4f} -> {mul[s - 1]:8.4f}')


def apply(path):
    import openpyxl
    mul = [float(x) for x in open(path).read().split(',') if x.strip()]
    wb = openpyxl.load_workbook(XLSX); ws = wb.active if 'Stage' not in wb.sheetnames else wb['Stage']
    head = [c.value for c in ws[1]]; ch, ca = head.index('Hp_Mul') + 1, head.index('Atk_Mul') + 1
    n = 0
    for r in range(2, ws.max_row + 1):
        v = ws.cell(r, 1).value
        if v is None: continue
        s = int(v)
        if 1 <= s <= len(mul):
            ws.cell(r, ch).value = mul[s - 1]; ws.cell(r, ca).value = mul[s - 1]; n += 1
    wb.save(XLSX)
    # csv 도 같은 칸만 (표 변환기는 Unity 가 다음에 열릴 때 xlsx 에서 다시 만듦 — 같은 값)
    raw = open(CSV, encoding='utf-8-sig', newline='').read()
    rows = list(csv.reader(io.StringIO(raw)))
    hi, ai = rows[0].index('Hp_Mul'), rows[0].index('Atk_Mul')
    for r in rows[1:]:
        if r and r[0].strip().isdigit() and 1 <= int(r[0]) <= len(mul):
            m = mul[int(r[0]) - 1]; t = format(m, '.15g')
            r[hi] = t; r[ai] = t
    o = io.StringIO(); w = csv.writer(o, lineterminator='\n'); w.writerows(rows)
    open(CSV, 'w', encoding='utf-8-sig', newline='').write(o.getvalue())
    print('Stage Hp_Mul · Atk_Mul', n, '줄')


if __name__ == '__main__':
    if sys.argv[1] == 'fit': fit(sys.argv[2].split(','), sys.argv[3], sys.argv[4])
    elif sys.argv[1] == 'apply': apply(sys.argv[2])
