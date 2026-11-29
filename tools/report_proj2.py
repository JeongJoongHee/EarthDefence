# -*- coding: utf-8 -*-
"""11-30 발사체 v2 16종 반영 결과 → 발사체_v2_반영_결과.html (키 earthdef-proj2-1130)
사용: PYTHONUTF8=1 python tools/report_proj2.py <바꾸기 전 캡처 폴더> "<시험 한 줄>"
 - 전 = 그림을 넣기 전에 같은 시험(PlayTest.RunProj)으로 찍은 pv2_*.png · 뒤 = Earth_Defence/Logs/PlayTest/pv2_*.png
 - 캡쳐본 모음/발사체_v2/ 에 전·뒤 + 싸움터 부분 2배 확대(crop_*) 를 만듦
 - 머리 · 스타일 · 체크 스크립트는 탈것_이동효과_결과.html 것을 씀"""
import os, sys, re, shutil, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '발사체_v2_반영_결과.html')
CAP = os.path.join(ROOT, '캡쳐본 모음', '발사체_v2')
AFTER = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'PlayTest')
BEFORE = sys.argv[1]
TESTS = sys.argv[2] if len(sys.argv) > 2 else ''
TEMPLATE = os.path.join(ROOT, '탈것_이동효과_결과.html')
KEY = 'earthdef-proj2-1130'
E = html.escape

SCENES = [('pv2_1_', '① 대장 카피 충전탄 · 관통포 포탄 · 미사일 + 작은 미사일 · 철갑 적색 포탄 · 벌 + 작은 벌 + 비상 출격 벌'),
          ('pv2_2_', '② 원형 점액 · 광자 거울 드론 · 소용돌이 + 작은 소용돌이 · 불바퀴'),
          ('pv2_3_', '③ 비축 4종 — 별빛 부메랑 · 서리탄 · 자기장 톱날 · 유성'),
          ('pv2_4_', '④ 대포알 · 산탄(포탄 그림) · 관통포 · 소용돌이(중력 폭발) · 자폭 말벌')]

os.makedirs(CAP, exist_ok=True)
blocks = []
for pre, title in SCENES:
    figs = []
    for k in ('a', 'b'):
        row = []
        for tag, src in (('before', BEFORE), ('after', AFTER)):
            s = os.path.join(src, pre + k + '.png')
            if not os.path.exists(s): continue
            name = f'{pre}{k}_{tag}.png'
            shutil.copy2(s, os.path.join(CAP, name))
            im = Image.open(s).convert('RGB')
            w, h = im.size
            crop = im.crop((0, int(h * 0.20), w, int(h * 0.90)))          # 싸움터 (위 줄 · 기지 빼고)
            crop.save(os.path.join(CAP, 'crop_' + name), optimize=True)
            row.append((tag, name))
        if len(row) == 2:
            figs.append('<div class="pair">' + ''.join(
                f'<figure><img src="캡쳐본 모음/발사체_v2/crop_{n}" alt="{t}"><figcaption>{"바꾸기 전" if t == "before" else "v2 반영 뒤"} ({k}) · <a href="캡쳐본 모음/발사체_v2/{n}">전체 화면</a></figcaption></figure>'
                for t, n in row) + '</div>')
    blocks.append(f'<h3>{E(title)}</h3>' + ''.join(figs))
shutil.copy2(os.path.join(ROOT, '요청 사항', '발사체_v2', '_verify_game_scale.png'), os.path.join(CAP, 'verify_game_scale.png'))

tpl = open(TEMPLATE, encoding='utf-8').read()
head = tpl[:tpl.index('<h1>')]
head = re.sub(r'<title>.*?</title>', '<title>발사체 v2 반영 결과</title>', head)
head = head.replace('</style>', """  .pair{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0 14px}
  .pair figure{margin:0;flex:1;min-width:300px;max-width:540px}
  .pair img{width:100%;border:4px solid #3b281c;border-radius:14px;display:block}
  .pair figcaption{font-size:14px;color:var(--soft);margin-top:4px}
</style>""")
script = tpl[tpl.index('<script>'):]
script = re.sub(r"var KEY='[^']*'", f"var KEY='{KEY}'", script)

body = f"""<h1>발사체 v2 16종 — 게임 반영 결과</h1>
<p class="note">2026-11-30 · 요청: "CLAUDE.md 상단 [Antigravity] 메모랑 요청 사항/발사체_v2/README_ClaudeCode_적용명세.md 보고 발사체 v2 16종 게임에 반영하고 시험 · 캡처까지" · 원본 = <code>요청 사항/발사체_v2/</code> (Antigravity, ★ v2 밸런스)</p>
<div class="bar"><span id="stat"></span><button id="copyNotes" type="button">의견 모아 복사</button></div>

<div class="tip blue"><b>먼저 알려 드릴 것</b><ul>
<li><b>명세 그대로 반영</b>: 교체 13종 (<code>Art/Fx/</code> 덮어쓰기 — 크기 · 피벗 모두 같음) + 새 3종 (<code>cannonball_ap · slime_pool · mirror_drone</code>) + 코드 4곳 (철갑 포탄 전용 그림 · 피벗 105/140 · 빨간 덧칠 뺌 / 원형 점액 전용 그림 · 덧칠 뺌 / 거울 드론 전용 그림 · 0.65배 · 빛 1.4 / 소용돌이 덧칠 뺌 · 블랙홀만 <code>#b89aff</code>).</li>
<li><b>명세가 "캡처 보고 판단"이라 한 것</b>: 원형 점액의 범위 고리(<code>ring</code>)는 지우지 않고 <b>옅게(0.25)</b> 남겼습니다 — 점액이 닿는 범위가 그림 가장자리보다 조금 넓어서, 범위를 보이게 하려고. 지우려면 의견에.</li>
<li><b>명세에 없던 것 1개 (제 판단)</b>: 광자 거울은 예전 흰 점을 45° 돌려 마름모로 보이게 했는데, 드론 그림을 45° 돌리면 비스듬해 보여서 <b>바로 선 채 ±12° 흔들리게</b> 바꿨습니다.</li>
<li>철갑 포탄 크기는 명세의 <b>1.15배</b> 그대로 (명세: 1.0~1.15 미세 조정 가능).</li>
<li>바꾸기 전 · 뒤를 <b>같은 시험(같은 씨앗 · 같은 장면)</b>으로 찍었습니다. 실시간 촬영이라 탄이 날아가는 순간은 조금씩 다릅니다.</li>
<li>새 그림은 Gemini(Antigravity) 몫이라 저는 넣고 연결만 했습니다. 크기 · 색 다듬기가 필요하면 그쪽에 넘겨 주세요.</li>
</ul></div>

<h2>전 · 뒤 (싸움터 부분 — 전체 화면은 링크)</h2>
{''.join(blocks)}

<h2>그림 대조 (Antigravity 시트)</h2>
<figure class="wide"><img src="캡쳐본 모음/발사체_v2/verify_game_scale.png" alt="그림 대조"><figcaption>왼쪽 = 예전 · 오른쪽 = v2 (게임 크기 1:1)</figcaption></figure>

<h2>바꾼 곳</h2>
<table>
<tr><th>무엇</th><th>어디</th></tr>
<tr><td>그림 16종</td><td><code>Earth_Defence/Assets/Resources/Art/Fx/</code> (예전 그림 = git 이전 판)</td></tr>
<tr><td>철갑 포탄 피벗</td><td><code>Core/Art.cs</code> ShotPivot <code>cannonball_ap</code> = 105/140</td></tr>
<tr><td>철갑 포탄 빛 · 꼬리</td><td><code>Game/Attacks.cs</code> ShotColor <code>#ff6a5a</code> · exhaust · 빛 자리 -0.24</td></tr>
<tr><td>철갑 포탄 그림 · 덧칠 뺌</td><td><code>Game/TurretUnit.cs</code> 대포 쏘기</td></tr>
<tr><td>원형 점액 · 광자 거울</td><td><code>Game/Attacks29.cs</code> SlimePool (흰색 · 투명도 0.85 · 고리 0.25) · MirrorDrone (0.65배 · 빛 1.4 · ±12°)</td></tr>
<tr><td>소용돌이 색</td><td><code>Game/Attacks2.cs</code> Vortex (흰색 · 블랙홀 <code>#b89aff</code>)</td></tr>
</table>

<h2>시험</h2>
<p>{E(TESTS)}</p>
<p class="note">새 시험 <code>PlayTest.RunProj</code> (Editor/PlayTestProj.cs) — 그림 16종 크기 · 철갑 포탄 피벗 · 철갑 포탄 / 점액 / 거울 / 소용돌이가 새 그림을 쓰고 덧칠이 없는지 + 4장면 촬영. 그림을 넣기 전에 먼저 돌려 새 검사가 <b>실패하는 것</b>(9개)을 확인한 뒤 반영했습니다.</p>

<h2>확인 칸</h2>
<ul class="todo">
<li data-id="p2-look"><label><input type="checkbox"><span><span class="tag">확인</span>전 · 뒤 화면 — 전체 느낌 (게임에서 직접 보면 더 정확)<span class="why">이상한 그림은 의견에 (그림 수정은 Gemini 몫 — 오면 바로 넣음)</span></span></label></li>
<li data-id="p2-ap"><label><input type="checkbox"><span><span class="tag">확인</span>철갑 적색 포탄 크기 1.15배 · 방향<span class="why">작으면 1.0~1.15 안에서 조정 (명세)</span></span></label></li>
<li data-id="p2-slime"><label><input type="checkbox"><span><span class="tag">판단</span>원형 점액 범위 고리를 옅게 남김 (추천: 이대로)<span class="why">지우려면 의견에 "고리 빼기"</span></span></label></li>
<li data-id="p2-mirror"><label><input type="checkbox"><span><span class="tag">요청 밖</span>광자 거울 드론을 바로 세워 ±12° 흔들림 (예전 45° 마름모)<span class="why">예전처럼 돌리려면 의견에</span></span></label></li>
<li data-id="p2-vortex"><label><input type="checkbox"><span><span class="tag">확인</span>소용돌이 · 블랙홀 색 (덧칠 뺌)<span class="why">더 진하게 원하면 의견에</span></span></label></li>
</ul>
"""
open(OUT, 'w', encoding='utf-8').write(head + body + script)
print('ok', OUT)
