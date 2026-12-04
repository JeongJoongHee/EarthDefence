# -*- coding: utf-8 -*-
"""12-04 스테이지 1~100 재산정 결과 문서 → `스테이지_밸런스_재산정_결과.html`

  PYTHONUTF8=1 python tools/report_stage_fit.py <전 라벨> <뒤 라벨[,…]> <쓴 배율 파일> "<해석 메모>"

전 = 지금 표로 잰 360일 (하루 10판 · 도전 메뉴 안 함) · 뒤 = 새 배율로 다시 잰 것
"""
import html, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage_fit_1204 as F

ROOT = F.ROOT
OUT = os.path.join(ROOT, '스테이지_밸런스_재산정_결과.html')
E = html.escape
NAME = {'sf1_1000': '1차 배율로 잼 (자동)', 'sf2_1000': '2차 배율로 잼 (자동)'}


def load(lb):
    p = os.path.join(F.BAL, f'bal_{lb}.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def day_of(d, s):
    return next((x['day'] for x in d['days'] if x['best'] >= s), None) if d else None


def best_on(d, day):
    return next((x['best'] for x in d['days'] if x['day'] == day), None) if d else None


def main():
    before, afters, mfile = sys.argv[1], sys.argv[2].split(','), sys.argv[3]
    notes = sys.argv[4] if len(sys.argv) > 4 else ''
    K = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0      # 사람 / 자동 플레이 (1~3 에서 잼)
    KM = [float(x) for x in open(sys.argv[6]).read().split(',')] if len(sys.argv) > 6 else None   # 마지막 측정에 쓴 배율
    b = load(before); aa = [load(x) for x in afters]
    old = [float(x) for x in open(os.path.join(F.BAL, f'stagemul_{before}.txt')).read().split(',')] if os.path.exists(os.path.join(F.BAL, f'stagemul_{before}.txt')) else None
    new = [float(x) for x in open(mfile).read().split(',') if x.strip()]
    c = F.cfg()
    if old is None:
        old = new[:]   # 전 배율 파일이 없으면 (표 = 전) — 호출 쪽에서 만듦
    CSS = open(os.path.join(ROOT, '회로_옵션_재산정.html'), encoding='utf-8').read().split('<style>')[1].split('</style>')[0]
    H = []; w = H.append
    w('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">')
    w('<title>스테이지 1~100 밸런스 재산정 결과</title><style>' + CSS + '.chart{background:#fffdf8;border:1px solid #e6d9c6;border-radius:12px;padding:8px;margin:10px 0}</style></head><body><main>')
    w('<h1>스테이지 1~100 밸런스 재산정 결과</h1>')
    w('<p class="note">요청 = "지금 1 · 2 · 3 스테이지를 최적의 밸런스로 보고 100 스테이지까지 재산정" + "하루 10번 · 무과금 · 30일 30 스테이지 · 100 스테이지 360일" + "도전 메뉴는 숨겨줘" · '
      '도구 <code>tools/stage_fit_1204.py</code> (계산 · 표 넣기) · 이 문서 <code>tools/report_stage_fit.py</code>. AAB 는 안 구움.</p>')
    w('<div class="tip blue"><b>해석 (먼저 확인해 주세요)</b><ul>' + notes + '</ul></div>')

    # 사람 예상: 마지막 측정(aa[-1])에서 스테이지 s 를 깬 순간의 힘 x (새 배율 / 그때 배율) 을, 힘 x K 로 처음 넘는 날
    la = aa[-1]
    need = {}
    for f in la['fights']:
        if f['win'] and not f.get('farm') and not f.get('elite') and f['stage'] not in need: need[f['stage']] = f['pw']
    pw = {x['day']: x['pw'] for x in la['days']}
    def human_day(s):
        if s not in need or KM is None: return None
        req = need[s] * new[s - 1] / KM[s - 1]
        return next((d for d in sorted(pw) if pw[d] * K >= req), None)
    # 한눈에 표
    w('<h2>1. 진행 속도 — 몇 일째 그 스테이지를 처음 깨나 (무과금 · 하루 10판)</h2><p class="note">자동 = 측정용 자동 플레이 · <b>사람 예상</b> = 넣은 3차 배율에서, 2차 측정의 "깬 순간 필요한 힘" 을 사람 힘(자동 x1.22, 1~3 에서 잼)으로 처음 넘는 날. 60 뒤는 자동 플레이가 못 가 본 곳이라 비움.</p>')
    w('<table><tr><th>스테이지</th><th class="num">목표 날짜</th><th class="num">전 (지금 표 · 자동)</th>' + ''.join(f'<th class="num">{E(NAME.get(x, x))}</th>' for x in afters) + f'<th class="num">사람 예상 (x{K:.2f})</th></tr>')
    for s in (1, 2, 3, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100):
        w(f'<tr><td>{s}</td><td class="num">{F.target_day(s):.1f}일</td><td class="num">{day_of(b, s) or "-"}</td>' +
          ''.join(f'<td class="num">{day_of(a, s) or "-"}</td>' for a in aa) + f'<td class="num">{human_day(s) or "-"}</td></tr>')
    w('</table>')
    w('<table><tr><th>날짜</th><th class="num">목표 스테이지</th><th class="num">전</th>' + ''.join(f'<th class="num">{E(NAME.get(x, x))}</th>' for x in afters) + '</tr>')
    def tgt_stage(day):
        return max(s for s in range(1, 101) if F.target_day(s) <= day + 1e-9) if day >= 1 else 1
    for day in (1, 3, 7, 14, 30, 60, 90, 120, 180, 240, 300, 360):
        w(f'<tr><td>{day}일</td><td class="num">{tgt_stage(day)}</td><td class="num">{best_on(b, day) or "-"}</td>' +
          ''.join(f'<td class="num">{best_on(a, day) or "-"}</td>' for a in aa) + '</tr>')
    w('</table>')

    # 배율 그래프 (SVG)
    W, Hh, P = 980, 300, 40
    ys = old + new; mx = max(ys) * 1.05
    def pt(i, v): return P + (W - 2 * P) * i / 99, Hh - P - (Hh - 2 * P) * v / mx
    def path(vals): return ' '.join(f'{"M" if i == 0 else "L"}{pt(i, v)[0]:.1f},{pt(i, v)[1]:.1f}' for i, v in enumerate(vals))
    w(f'<h2>2. Stage 표 Hp_Mul (= Atk_Mul) 전 · 뒤</h2><div class="chart"><svg viewBox="0 0 {W} {Hh}" width="100%">')
    for k in range(0, 101, 10):
        x = P + (W - 2 * P) * max(0, k - 1) / 99
        w(f'<line x1="{x:.0f}" y1="{P}" x2="{x:.0f}" y2="{Hh - P}" stroke="#eee"/><text x="{x:.0f}" y="{Hh - 18}" font-size="12" text-anchor="middle" fill="#8a7">{max(1, k)}</text>')
    w(f'<path d="{path(old)}" fill="none" stroke="#b9a88f" stroke-width="2" stroke-dasharray="5 4"/><path d="{path(new)}" fill="none" stroke="#c0622f" stroke-width="2.5"/>')
    w(f'<text x="{W - P}" y="{P - 10}" text-anchor="end" font-size="13" fill="#c0622f">뒤 (굵은 선)</text><text x="{W - P - 110}" y="{P - 10}" text-anchor="end" font-size="13" fill="#9a8a70">전 (점선)</text>')
    w(f'<text x="{P}" y="{P - 10}" font-size="12" fill="#8a7">최대 {mx:.1f}</text></svg></div>')
    w('<table><tr><th>스테이지</th><th class="num">전</th><th class="num">뒤</th><th class="num">적 실제 세기 뒤 (1 = 스테이지 1)</th></tr>')
    s1 = F.strength(1, new[0], c)
    for s in list(range(1, 11)) + list(range(15, 101, 5)):
        w(f'<tr><td>{s}</td><td class="num">{old[s - 1]:.4f}</td><td class="num"><b>{new[s - 1]:.4f}</b></td><td class="num">{F.strength(s, new[s - 1], c) / s1:,.1f}</td></tr>')
    w('</table><p class="note">적 실제 세기 = 배율 x Mon_HP_Growth^(n-1) x 10의 배수 x 20 부터 계단 (Config 그대로). 적 종류 · 기믹 · 보스는 안 바꿈. 100 칸 전부는 Stage.xlsx.</p>')

    w('<h2>3. 확인 · 결정</h2><div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div><ul class="todo">')
    DEC = [
        ('sf-skill', '확인', '1~3 기준 = "사람이 첫날 3 까지" 로 맞춘 해석', '자동 플레이는 사람보다 느려서 그 차이를 1~3 에서 재어 100 까지 같게 둠'),
        ('sf-play', '확인', '직접 플레이: 4~10 · 20 · 30 스테이지 체감', '어려우면 의견에 스테이지 번호'),
        ('sf-elite', '결정', '엘리트 난이도는 따로 안 맞춤 (보통 스테이지 n+10 의 적 그대로) — 추천', ''),
        ('sf-ch', '확인', '도전 메뉴 숨김 (Config Challenge_Tab_On 1 = 다시 보임)', ''),
    ]
    for did, tag, txt, why in DEC:
        w(f'<li data-id="{did}"><label><input type="checkbox"><span><span class="tag">{tag}</span>{E(txt)}' + (f'<span class="why">{E(why)}</span>' if why else '') + '</span></label></li>')
    w('</ul>')
    sc = open(os.path.join(ROOT, '회로_옵션_재산정.html'), encoding='utf-8').read()
    sc = sc[sc.rfind('<script>'):sc.rfind('</script>') + 9].replace('earthdef-chiprw-1204', 'earthdef-stagefit-1204')
    w(sc + '</main></body></html>')
    open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(H))
    print('->', OUT)


if __name__ == '__main__':
    main()
