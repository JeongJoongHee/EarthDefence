# -*- coding: utf-8 -*-
"""스토리 대사 요청서: 지금 Story 표 · Stage 표를 대조해 `요청 사항/스토리_46편_Gemini_요청서.md` 를 만듦 (게임 표는 안 건드림)
사용: PYTHONUTF8=1 python tools/story46_request.py"""
import csv, os, re, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TB = os.path.join(ROOT, 'Earth_Defence/Assets/Resources/Tables/')
R = lambda n: list(csv.DictReader(open(TB + n + '.csv', encoding='utf-8-sig')))
ST = {int(r['Stage']): r for r in R('Stage')}; EN = {r['Id']: r for r in R('Enemy')}; TU = {r['Id']: r for r in R('Turret')}; STR = {r['Key']: r['KO'] for r in R('String')}
SO = collections.OrderedDict()
for r in R('Story'): SO.setdefault(r['Id'], []).append(r)
EL = dict(phys='물리', fire='불', bolt='번개', grav='중력', light='빛')
# 약점이 바뀐 46편: 옛 약점 (11-30 리밸런싱 보고서 rw-story) — 새 약점은 지금 Stage 표
OLD = {}
src = next(os.path.join(ROOT, d, '밸런스_리밸런싱_반영_결과.html') for d in ('', '완료 사항 모음_HTML') if os.path.exists(os.path.join(ROOT, d, '밸런스_리밸런싱_반영_결과.html')))      # 끝난 보고서는 폴더로 옮겨짐
src = open(src, encoding='utf-8').read()
for n, a, b in re.findall(r'(\d+)\((물리|불|번개|중력|빛)→(물리|불|번개|중력|빛)\)', src[src.index('rw-story'):src.index('rw-story') + 3000]): OLD[int(n)] = (a, b)
assert len(OLD) == 46, len(OLD)
for n, (a, b) in OLD.items(): assert EL[ST[n]['Weak']] == b, (n, b, ST[n]['Weak'])
NM = lambda ids: ', '.join(EN[i]['Name'] for i in ids.split(',') if i in EN)
TN = lambda ids: ', '.join(TU[i]['Name'] for i in ids.split(',') if i in TU)
OPEN = {k for k, v in TU.items() if v.get('Enabled') == '1'}
unl = lambda i: int(TU[i].get('Unlock') or 0)
TEXT = lambda n: ' '.join(x['Text'] for x in SO['s%d' % n])


def flags(n):
    """이 편 대사에 나오는데 지금 표와 어긋나는 것 (글자로 찾은 것이라 사람이 판단)"""
    s = ST[n]; t = TEXT(n); out = []
    here = set(s['Enemies'].split(',')) | {s['Swarm'], s['Elite'], s['Boss']} | {EN[s['Boss']].get('Summon') or ''} | {EN[s['Elite']].get('Summon') or ''}
    here |= {EN[i].get('Split') or '' for i in list(here) if i in EN}
    u = t
    for nm, k in sorted(((v['Name'], k) for k, v in EN.items()), key=lambda x: -len(x[0])):
        if nm in u:
            u = u.replace(nm, ' ')
            if k not in here and EN[k]['Rank'] != 'boss': out.append(f'적 "{nm}" 이(가) 이 스테이지에 안 나옴')
    for k, v in TU.items():
        if v['Name'] in t:
            if k not in OPEN: out.append(f'터렛 "{v["Name"]}" 은(는) 아직 안 여는 터렛')
            elif unl(k) >= n: out.append(f'터렛 "{v["Name"]}" 은(는) 스테이지 {unl(k)} 을(를) 깨야 열림')
            elif 0 < unl(k) < n - 1 and re.search('완성|열렸|열린|열려|신무기|새 무기', t): out.append(f'터렛 "{v["Name"]}" 은(는) 스테이지 {unl(k)} 을(를) 깨면 이미 열림 (새로 열리는 것처럼 말하는지 확인)')
    for nm, e in (('물리', 'phys'), ('번개', 'bolt'), ('중력', 'grav')):
        if nm in t and s['Weak'] != e: out.append(f'"{nm}" 이야기가 있음 (이 스테이지 약점은 {EL[s["Weak"]]})')
    for x in SO['s%d' % n]:
        if x['Who'] in EN and x['Who'] not in ('queen', s['Boss']): out.append(f'말하는 보스 "{EN[x["Who"]]["Name"]}" ≠ 이 스테이지 보스 "{EN[s["Boss"]]["Name"]}"')
    return list(dict.fromkeys(out))


def block(n):
    s = ST[n]; L = []
    head = f'약점 **{OLD[n][0]} → {OLD[n][1]}**' if n in OLD else f'약점 {EL[s["Weak"]]} (그대로)'
    L.append(f'### s{n} · {s["Name"]} — {head} · 저항 {EL[s["Resist"]]}')
    g = s['Gimmick'].split(',')
    L.append(f'- 기믹: {", ".join(STR["gim_" + x] for x in g)} ({" / ".join(STR["gimd_" + x] for x in g)})')
    L.append(f'- 적: {NM(s["Enemies"])} · 무리 {NM(s["Swarm"])} · 중간 보스 {NM(s["Elite"])} · 보스 **{NM(s["Boss"])}** · 추천 터렛: {TN(s["Counter"])}')
    f = flags(n)
    if f: L.append('- 어긋남(글자 검색): ' + ' · '.join(f))
    L += ['', '| Seq | Who | 지금 대사 |', '|---|---|---|'] + [f'| {x["Seq"]} | {x["Who"]} | {x["Text"]} |' for x in SO['s%d' % n]] + ['']
    return '\n'.join(L)


ex = {n: flags(n) for n in range(1, 101) if n not in OLD}; ex = {n: f for n, f in ex.items() if f}
mx = max(len(x['Text']) for v in SO.values() for x in v)
boss_at = collections.defaultdict(list)
for n in range(1, 21): boss_at[ST[n]['Boss']].append(n)
late = [k for k in TU if k in OPEN and unl(k) > 0]
closed = ', '.join(TU[k]['Name'] for k in TU if k not in OPEN) or '없음'
by = collections.defaultdict(list)
for k in late: by[unl(k)].append(TU[k]['Name'])
P = [f"""# 스토리 46편 대사 요청서 — Claude Code → Antigravity (Gemini Neon)

- **작성**: `[Claude]` 2026-12-01 · 사용자 "스토리 46편에 대한 대사는 gemini에서 요청" · 밸런스는 **11차로 확정**(`밸런스_11차_직접조정_결과.html`, 7/7). 사용자가 직접 플레이해 보고 나중에 고칠지 정합니다.
- **왜**: 11-30 리밸런싱에서 스테이지 약점 · 적 구성이 바뀌었는데 대사는 옛 약점 · 옛 적을 말합니다. 대사를 따라 하면 **틀린 터렛을 고르게 됩니다.**
- **8차부터 스테이지 약점만 먹습니다**: 스테이지 안에서는 적마다 가진 고유 약점이 안 먹습니다(로비 [적 정보]도 스테이지 약점만 보임). 대사에서 "이 적은 ○○에 약해"라고 하면 그 ○○는 **스테이지 약점이어야** 합니다.
- Claude 는 대사를 쓰거나 고치지 않았습니다. 이 문서는 지금 표에서 뽑은 자료입니다(`tools/story46_request.py`).

## 1. 해 주실 것

1. **약점이 바뀐 46편**(3절)의 대사를 새 약점 · 새 적 · 새 기믹 · 추천 터렛에 맞게 다시 써 주세요.
2. **그 밖에 어긋난 편**(4절, {len(ex)}편)은 글자 검색으로 찾은 것입니다. 고칠지 판단해 주시고, 고칠 편만 같이 넣어 주세요.
3. **정해 주실 것** 4가지:
   - **s10**: 대사에는 떠돌이 행성이 처음 나타나 말하는데 보스는 집게 요새 게입니다. 지금 떠돌이 행성은 **스테이지 1 부터 보스로** 나옵니다({' · '.join(map(str, boss_at['planet']))}). 대사를 바꾸는 것을 추천합니다(보스 배치를 바꾸면 밸런스를 다시 재야 함).
   - **s10 → s11 이야기 줄기**: s11 이 "떠돌이 행성까지 막아 내다니"로 이어집니다. s10 을 바꾸면 s11 도 같이 봐 주세요.
   - **뒤쪽 장 보스가 앞에서 먼저 나옴**: 집게 요새 게({' · '.join(map(str, boss_at['mecha_crab']))}) · 서리 수정왕({' · '.join(map(str, boss_at['frost_emperor']))}) · 토성 고리룡({' · '.join(map(str, boss_at['ring_wyrm']))}) · 대왕 젤리 황제({' · '.join(map(str, boss_at['jelly_king']))})은 이야기상 41 · 21 · 61 · 81 에서 처음 소개되는데 1~20 에도 보스로 나옵니다. 말없이 나오게 둘지, 짧게 예고할지.
   - **터렛이 열리는 때**: 지금은 {' · '.join(f'스테이지 {k} 을(를) 깨면 ' + ', '.join(v) + ' 이(가) 한꺼번에' for k, v in sorted(by.items()))} 열립니다. 대사는 하나씩 나중에 열리는 것으로 말합니다(예: s11 집중 빔, s15 소용돌이포).

## 2. 규칙 (지켜야 게임에 들어갑니다)

- **파일 두 개**
  - `요청 사항/스토리_46편_대사.csv` — UTF-8, 첫 줄 `Id,Seq,Who,Text`. **고친 편만** 넣되 그 편은 **모든 줄**을 넣습니다(한 편을 통째로 갈아 끼웁니다). 쉼표가 든 대사는 큰따옴표로 감쌉니다.
  - `요청 사항/스토리_46편_적용명세.md` — 정해 주실 것 4가지의 답 · 편마다 한 줄 요약 · 마지막 줄 `<!-- 작성 완료 -->`
- `Id` 는 `s4` 처럼. `Seq` 는 1 부터 차례로. 한 편 **최소 2줄**, 지금처럼 5~8줄 권장.
- `Who` 는 `capy`(대장 카피) · `rabbit`(달토끼) · `queen`(젤리 여왕) · `planet` · `frost_emperor` · `mecha_crab` · `ring_wyrm` · `jelly_king` · `narr`(해설) 만.
- 한 줄 **{mx}자 이내**(지금 가장 긴 줄이 {mx}자). 40자 안팎을 권합니다.
- **글꼴 주아에 없는 글자 금지**: `·` `×` `→` `—` `…` `◀` `▶` `∞` 등. 말줄임은 `...` 로. (자동 시험이 글꼴에 없는 글자를 잡습니다)
- 이름은 게임 이름 그대로: 터렛 {', '.join(TU[k]['Name'] for k in TU if k in OPEN)} / 속성 물리 · 불 · 번개 · 중력 · 빛. 아직 안 여는 터렛({closed})은 말하지 않습니다.
- 말투 · 성격 · 세계관은 지금 그대로(대장 카피 느긋 · 온천 사랑 / 달토끼 호들갑 / 젤리 여왕 도도하지만 속사정).
- 약점 이름은 **스테이지 약점**과 같아야 하고, 추천하는 터렛은 **그 스테이지를 하기 전에 이미 열려 있어야** 합니다({', '.join(f'{TU[k]["Name"]} = {unl(k)} 클리어 뒤' for k in late)} · 나머지는 처음부터).

## 3. 약점이 바뀐 46편
"""]
P += [block(n) for n in sorted(OLD)]
P.append(f'## 4. 약점은 그대로인데 어긋난 편 ({len(ex)}편 · 글자 검색이라 실제로는 괜찮을 수 있음)\n')
P += [block(n) for n in sorted(ex)]
P.append("""## 5. 들어오면 Claude 가 할 일

Story 표(`Earth_Defence/Table/Story.xlsx`)와 스토리 원본(`완료 사항 모음_HTML/스토리_개편안/`)에 같이 넣고, 글꼴 · 줄 수 · 화자 · 약점/터렛 이름 대조 검사를 더해 자동 시험한 뒤 화면 캡처로 대화창 넘침을 확인합니다.
""")
out = os.path.join(ROOT, '요청 사항', '스토리_46편_Gemini_요청서.md')
open(out, 'w', encoding='utf-8').write('\n'.join(P)); print(out, len('\n'.join(P)), '46편 +', len(ex), '편')
for n, f in ex.items(): print(n, f)
print('46 안에서 어긋남이 잡힌 편', sum(bool(flags(n)) for n in OLD)); [print(n, OLD[n], flags(n)) for n in sorted(OLD)[:8]]
print('닫힘', closed, '| 열림 때', dict(by), '| 보스', dict(boss_at))
