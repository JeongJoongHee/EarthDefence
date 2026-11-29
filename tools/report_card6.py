# -*- coding: utf-8 -*-
"""11-29 강화 카드 6축 반영 결과 보고서 → 강화카드_6축_반영_결과.html (키 earthdef-card6-1129)
사용: PYTHONUTF8=1 python tools/report_card6.py "<시험 결과 한 줄>"
 - 카드 표는 tools/card6_tables.py 의 CARDS · CONFIG 를 그대로 읽음 (표와 문서가 어긋나지 않게)
 - 캡처는 Earth_Defence/Logs/PlayTest/c6_*.png → 캡쳐본 모음/강화카드_6축/ 로 복사
 - 머리 · 스타일 · 체크 스크립트는 탈것_이동효과_결과.html 것을 씀"""
import os, sys, re, shutil, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card6_tables import CARDS, CONFIG, OPEN12

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '강화카드_6축_반영_결과.html')
CAP = os.path.join(ROOT, '캡쳐본 모음', '강화카드_6축')
SRC = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'PlayTest')
TEMPLATE = os.path.join(ROOT, '탈것_이동효과_결과.html')
KEY = 'earthdef-card6-1129'
TESTS = sys.argv[1] if len(sys.argv) > 1 else ''

NAMES = {'guardian': '대장 카피', 'rail': '관통포', 'laser': '레이저 포', 'drone': '끈끈이 드론', 'hive': '벌집', 'missile': '유도 미사일',
         'bolt': '벼락탑', 'cannon': '쾅쾅 대포', 'focus': '집중 빔', 'vortex': '소용돌이포', 'wheel': '불바퀴', 'tesla': '찌릿 코일'}
NEWIDS = {'g_shotgun', 'g_stand', 'r_skewer', 'r_accel', 'l_finish', 'l_mirror', 'l_lens', 'd_sub', 'd_acid', 'd_vuln', 'h_wasp', 'h_alarm', 'h_mark',
          'm_arc', 'b_arc', 'b_double', 'b_exec', 'b_copper', 'c_bowl', 'c_close', 'c_wide', 'f_rope', 'f_melt', 'f_link', 'v_crush', 'v_tele',
          'w_accel', 'w_tire', 't_strip', 'g_dmg2'}
NEWKEYS = {'shotgun', 'stand_crit', 'explode_mul', 'charge_move', 'charge_add', 'skewer', 'pierce_ramp', 'split_pierce', 'laser_finish', 'mirror', 'lens',
           'boss_dmg', 'sub_slime', 'slime_dmg', 'slime_slow', 'slime_vuln', 'slime_pop', 'sub_area', 'wasp', 'alarm', 'pheromone', 'sting', 'sting_time',
           'sub_dmg', 'arc', 'focus_missile', 'bolt_arc', 'double_bolt', 'hp_hi_dmg', 'copper', 'extra_bolt', 'chase_bolt', 'para_sure', 'bowling',
           'close_bonus', 'ap_shell', 'rope', 'meltdown', 'link_beam', 'beam_aoe', 'aoe_area', 'aoe_dmg', 'crush', 'teleport', 'mini_vortex', 'mini_area',
           'bounce_speed', 'tire', 'shred', 'shred_time', 'bounce_step', 'armor_strip', 'mini_bolt'}

E = html.escape


def cell(c, show_req=False):
    mx = f' <small>x{c["Max"]}</small>' if c['Kind'] == 'normal' else ''
    tag = '<span class="new">새 기믹</span>' if any(c.get('Stat%d' % i) in NEWKEYS for i in (1, 2, 3)) else ''
    return f'<b>{E(c["Name"])}</b>{mx}{tag}<br><span class="d">{E(c["Desc"])}</span> <code>{c["Id"]}</code>'


rows = []
for t in OPEN12:
    cs = [c for c in CARDS if c['Turret'] == t]
    nm = [c for c in cs if c['Kind'] == 'normal']
    def line(L):
        b = [c for c in cs if c['Kind'] == 'break' and c['Line'] == L][0]
        ch = [c for c in cs if c['Kind'] == 'chain' and c['Line'] == L]
        return '<div class="brk">돌파 ' + L + ' · ' + cell(b) + '</div>' + ''.join('<div class="chn">연계 · ' + cell(c) + '</div>' for c in ch)
    rows.append(f'<tr><th>{NAMES[t]}</th><td>' + ''.join('<div class="nm">' + cell(c) + '</div>' for c in nm) + f'</td><td>{line("A")}</td><td>{line("B")}</td></tr>')
CARD_TABLE = '<table class="cards"><tr><th>터렛</th><th>일반 강화 6종 (x = 최대 횟수)</th><th>돌파 A + 연계 2</th><th>돌파 B + 연계 2</th></tr>' + ''.join(rows) + '</table>'

cfg_rows = ''.join(f'<tr><td><code>{k}</code></td><td>{v}</td><td>{E(n.replace("11-29 ", ""))}</td></tr>' for k, v, n in CONFIG)

os.makedirs(CAP, exist_ok=True)
SHOTS = [('c6_1_guardian_rail', '대장 카피 샷건 · 관통포 꼬치구이 (빨리 감기 시험이라 글자가 겹쳐 남음)'),
         ('c6_2_laser_slime', '끈끈이 드론 원형 점액 (보라 원) + 보조 점액 · 레이저 포'),
         ('c6_3_bolt', '벼락탑 단발 강타 뒤 (한 번에 쾅 — 0.3초만 보임)'),
         ('c6_4_cannon', '쾅쾅 대포 볼링 포탄 · 철갑 적색 포탄'),
         ('c6_5_focus', '집중 빔: 원형 빔 공간 (빛 원) · 보조 연결 빔'),
         ('c6_6_wheel_tesla', '불바퀴 타이어 마찰 (중간 보스) · 찌릿 코일'),
         ('c6_7_cards', '카드 고르기 창 — 새 카드 글자')]
figs = []
for n, cap in SHOTS:
    s = os.path.join(SRC, n + '.png')
    if os.path.exists(s): shutil.copy2(s, os.path.join(CAP, n + '.png'))
    figs.append(f'<figure><img src="캡쳐본 모음/강화카드_6축/{n}.png" alt="{E(cap)}"><figcaption>{E(cap)}</figcaption></figure>')

tpl = open(TEMPLATE, encoding='utf-8').read()
head = tpl[:tpl.index('<h1>')]
head = re.sub(r'<title>.*?</title>', '<title>강화 카드 6축 반영 결과</title>', head)
head = head.replace('</style>', """  table.cards td{font-size:13px} table.cards th{white-space:normal;min-width:70px}
  .nm,.brk,.chn{padding:4px 0;border-bottom:1px dashed var(--line)} .brk{background:#fbe6e0;padding:4px 6px;border-radius:6px;margin-top:4px}
  .chn{padding-left:14px} .d{color:#5b4a3c} small{color:var(--soft)}
</style>""")
script = tpl[tpl.index('<script>'):]
script = re.sub(r"var KEY='[^']*'", f"var KEY='{KEY}'", script)

body = f"""<h1>터렛 강화 카드 6축 — 오픈 12종 반영 결과</h1>
<p class="note">2026-11-29 · 요청: "터렛 강화카드_6축_선정안을 확인해서 정식 오픈 사용 12종 터렛에 대한 일반 강화와 돌파, 연계 강화 내용을 적용해줘" · 원본 = <code>터렛_강화카드_6축_선정안.html</code> (Antigravity 확정안, 오픈 12종 144장)</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>

<div class="tip blue"><b>먼저 알려 드릴 것 (제 해석 · 문서에 숫자가 없던 것)</b><ul>
<li><b>끈끈이 드론 원형 점액은 예전 드론 피해를 그대로 둠</b> — 문서는 "점액 안 적 감속" + 산성 점액 카드로 "틱 피해"라 기본은 감속만인 것처럼 읽힙니다. 기본 피해를 없애면 드론 피해가 0 이 되어 처음 값은 예전대로 두었습니다. 문서대로(감속만) 하려면 Config <code>Drone_Slime_Base_Dmg</code> 0.</li>
<li><b>벼락탑 단발 강타 한 번 피해 = 예전 지속 낙뢰 2초 동안의 피해 합</b> (0.4초마다 5번 → 한 번에 5배, <code>Bolt_Strike_Mul</code> 5). 쿨타임은 그대로라 초당 피해는 같습니다.</li>
<li><b>기본 개편 2종은 Config 하나로 되돌릴 수 있음</b>: <code>Drone_Slime</code> 0 = 예전 감속선 · <code>Bolt_Single</code> 0 = 예전 지속 낙뢰.</li>
<li><b>대장 카피 폭발탄 "1.5배"</b> = 총알 피해의 1.5배 폭발로 읽었습니다 (범위 1.5배가 아니라).</li>
<li><b>휘두르기 레이저</b>: 화면 가운데보다 왼쪽 칸이면 160°(왼쪽 위)에서 20°(오른쪽 위)로 한 번, 오른쪽 칸이면 반대로.</li>
<li><b>광자 거울 드론</b>: 거울은 레이저 포와 그 목표 사이 중간쯤을 따라다녀요 (아무 데나 떠 있으면 거의 안 맞아서). 산란 3갈래는 120° 간격이라 한 갈래는 아래(기지 쪽)로 갑니다.</li>
<li><b>벌집 추격 추가 피해</b> = 벌에 맞은 적이 3초 동안 <b>모든 피해를 25% 더 받음</b> (문서 4장 권장 +25% → A-1 +50%). <b>작은 벌 강화</b> = +60% (권장).</li>
<li><b>"방어력 감소"(불바퀴 B · 코일 B-2)</b> = 받는 피해 증가로 만들었습니다. 장갑만 줄이면 장갑 없는 적(대부분)에게 효과가 없어서입니다. 취약과는 따로 곱해집니다.</li>
<li><b>자기장 보호막 분쇄</b>: 지금 적에게 "보호막"이 따로 없어 <b>장갑만 없앱니다</b> (그 적은 끝까지 장갑 0).</li>
<li><b>구리선 전도</b>의 "벼락에 노출된 아군 타워" = 낙뢰가 떨어진 자리에서 <b>가장 가까운 아군 타워 1기</b>(대장 카피 포함). 충전된 타워가 다음에 쏜 뒤 1.5초 동안 피해 1.2배.</li>
<li><b>단일 집중 유도탄</b>: 한 적만 쫓고 그 적이 먼저 죽으면 남은 미사일은 사라짐 · 폭발 대신 (직격 + 폭발 피해) x 1.3 한 방 — <b>1.3 은 제가 정한 숫자</b>.</li>
<li><b>초근접 영거리 포격</b> "최대 1.5배 · 강화 2회" = 1장 +25% · 2장 +50% (가까울수록, 사거리 절반 밖은 그대로). <b>원형 빔 공간 증폭 "+20%"</b> = 20% → 40%. <b>전기 체인 확장</b> = 1장 +2 · 2장 합계 +3.</li>
<li>B 줄 연계 숫자가 없던 것은 문서 4장 권장값: 미사일 집중 탄두 +50% · 철갑 사거리 +35% · 원형 공간 크기 +35% · 반사 가속 튕김마다 +12% (최대 2배).</li>
<li><b>콤보 카드(cb_*) 34장은 문서에 없어 그대로</b> 둠 — 드론 콤보 2장 글자만 "장판" → "점액".</li>
<li><b>비축 6종 72장은 "검토 대기"라 넣지 않았습니다</b> (지금 숨겨진 터렛).</li>
<li><b>새 그림은 만들지 않았습니다</b> — 점액 = 보라 원(기존 효과 그림) · 거울 = 빛 점 · 철갑 포탄 = 빨갛게 칠한 대포알. 전용 그림이 필요하면 Gemini 몫.</li>
<li><b>밸런스는 재지 않았습니다</b> — 문서에 없어 제가 정한 처음 값은 아래 "Gemini 검토용 값" 표. 카드가 바뀌어 예전 밸런스 측정과 달라집니다.</li>
</ul></div>

<h2>화면 (자동 시험 촬영)</h2>
<p class="note">빨리 감기 시험이라 효과 글자(꼬치구이! · 비상 출격! 등)가 실제보다 오래 남아 겹쳐 보입니다 — 실제 게임에선 떠올랐다 사라집니다.</p>
<div class="shots">{''.join(figs)}</div>

<h2>12종 카드 (표 = <code>Card.xlsx</code>, 도구 <code>tools/card6_tables.py</code>)</h2>
<p class="note">빨간 칸 = 돌파 (별 4개에서 하나 고르면 그 줄 연계 2장이 열림). <span class="new">새 기믹</span> = 이번에 코드를 새로 짠 효과.</p>
{CARD_TABLE}

<h2>지운 카드 (선정안에 없음)</h2>
<p><code>g_shot · g_shot2 · g_crit · r_cd · r_crit · r_pierce · l_multi · l_width · d_dmg · d_area · d_line · h_hits · h_count2 · b_shot · b_width · b_dur · c_shot · c_knock · c_area · c_range · f_dur · f_tick · f_extra · f_vuln · v_dmg2 · v_pull · v_shot · w_dmg2 · w_hits · w_speed · w_fast · t_wave</code> (32장) — 같은 뜻인 카드는 ID 를 그대로 두고 값만 바꿨습니다 (예: 관통포 <code>r_shot</code>, 레이저 <code>l_dur</code>).</p>

<h2>Gemini 검토용 값 (Config — 문서에 없어 제가 정한 처음 값 포함)</h2>
<table><tr><th>키</th><th>값</th><th>뜻</th></tr>{cfg_rows}</table>

<h2>시험</h2>
<p>{E(TESTS)}</p>
<p class="note">새 시험 <code>PlayTest.RunCard6</code> (Editor/PlayTestCard6.cs) — 표 대조(12종 x 6/2/4 · 문서의 최대 횟수 72장 · 지운 카드 · 글꼴 · 새 키) + 터렛마다 새 기믹이 실제로 일어나는지 + 캡처. 확률 카드는 시험에서만 고른 장수를 늘려 확실히 봅니다. 처음 돌렸을 때 실패한 1줄(확정 마비)은 시험 쪽 문제(1초 마비가 풀린 뒤에 봄)라 마비를 건 횟수로 세게 고쳤습니다. 기존 시험의 옛 카드 이름(치명 사격 · 감속선 · 굴절 빔 등)도 새 카드로 바꿨습니다.</p>

<h2>확인 칸</h2>
<ul class="todo">
<li data-id="c6-play"><label><input type="checkbox"><span><span class="tag">확인</span>직접 해 보고 느낌 — 카드 고르기 · 새 기믹 12종<span class="why">세기 · 빈도가 이상하면 의견에 (숫자 조정은 Gemini 와 정해 주시면 표에 반영)</span></span></label></li>
<li data-id="c6-drone"><label><input type="checkbox"><span><span class="tag">결정</span>끈끈이 드론 기본 피해 — 예전대로 둘까요? (추천: 지금처럼 유지)<span class="why">문서대로 감속만이면 Config Drone_Slime_Base_Dmg 0 · 그러면 산성 점액 카드 전엔 드론 피해 0</span></span></label></li>
<li data-id="c6-bolt"><label><input type="checkbox"><span><span class="tag">확인</span>벼락탑 단발 강타 손맛 (한 번 피해 = 예전 2초 합)<span class="why">더 크게 · 더 굵게 원하면 의견에</span></span></label></li>
<li data-id="c6-interp"><label><input type="checkbox"><span><span class="tag">해석</span>위 "먼저 알려 드릴 것" 해석들 (폭발탄 1.5배 · 거울 위치 · 방어력 감소 = 받는 피해 증가 · 구리선 = 가장 가까운 1기 · 보호막 = 장갑만)<span class="why">다르게 원하는 것만 의견에</span></span></label></li>
<li data-id="c6-art"><label><input type="checkbox"><span><span class="tag">아트</span>점액 · 거울 · 철갑 포탄 전용 그림 (지금은 기존 그림)<span class="why">필요하면 Gemini 에게 — 그림이 오면 연결만 합니다</span></span></label></li>
<li data-id="c6-balance"><label><input type="checkbox"><span><span class="tag">다음</span>밸런스 다시 재기 (카드가 바뀜) — Gemini 가 값을 정하면 제가 측정 실행<span class="why">측정 도구: bash tools/bal_run.sh (씨앗 2개 이상)</span></span></label></li>
<li data-id="c6-reserve"><label><input type="checkbox"><span><span class="tag">다음</span>비축 6종 72장 — 검토 끝나면 같은 도구로 넣기<span class="why">추천: 그 터렛을 업데이트로 열 때 같이</span></span></label></li>
</ul>
"""
open(OUT, 'w', encoding='utf-8').write(head + body + script)
print('ok', OUT)
