# -*- coding: utf-8 -*-
"""12-04 사용자 "전투 화면 하단 지구 이미지를 단순화 + 카피바라 · 돔 · 배경 0.8배"
→ Bg/ground_earth_v.png 를 새로: 위쪽(돔 뒤 빛 · 유자 온천 섬)은 예전 그림 그대로, 지구 부분만 단순하게 다시 그림
   (바다 한 색 그라데이션 + 큰 대륙 3개 + 진갈색 테두리, 작은 섬 · 구름 · 산 없음).
폭 1080 → 1350: 게임이 바닥을 Base_Scale(0.8) 배로 줄여도 화면 폭(1080)을 덮게. 지구 원 = 가운데 x · 윗면 y 492 · 반지름 4000px
(World.EGV_R 40 · Ground_Y 와 같은 기준 — 예전 그림과 같음).
원본 = git 의 예전 ground_earth_v.png (1080x700) 를 읽음 (--src 로 바꿀 수 있음) → 다시 돌려도 같은 결과.
사용: PYTHONUTF8=1 python tools/earth_simple_v.py [--src 예전그림.png] [--out 결과.png]
"""
import argparse, io, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = os.path.join(ROOT, 'Earth_Defence', 'Assets', 'Resources', 'Art', 'Bg', 'ground_earth_v.png')
W, H = 1350, 700
OW = 1080                      # 예전 폭
OX = (W - OW) // 2             # 예전 그림을 놓는 x
CX, TOP, R = W / 2, 492, 4000  # 지구 원
K = 2                          # 2배로 그려 줄임 (선 매끈)
INK = (59, 40, 28, 255)        # 진갈색 테두리 (예전 그림과 같은 색)
GLOW = (128, 214, 255)         # 지구 둘레 대기 빛 (예전 그림 색)
ISLAND = (540 + OX, 455, 334, 63)   # 온천 섬 타원 (가운데 x · y · 반폭 · 반높이) — 이 안은 예전 그림 그대로


def arc_y(x):
    dx = x - CX
    return TOP + R - math.sqrt(max(0.0, R * R - dx * dx))


def old_image(src):
    if src:
        return Image.open(src).convert('RGBA')
    raw = subprocess.run(['git', '-C', ROOT, 'show', 'caa3567:Earth_Defence/Assets/Resources/Art/Bg/ground_earth_v.png'],
                         capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(raw)).convert('RGBA')


def blob(cx, cy, rx, ry, seed, n=9):
    """둥글둥글한 대륙 모양 (점 n 개를 흔든 뒤 Chaikin 으로 매끈하게)"""
    rnd = np.random.default_rng(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 0.78 + 0.32 * rnd.random()
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    for _ in range(4):
        q = []
        for i in range(len(pts)):
            p0, p1 = pts[i], pts[(i + 1) % len(pts)]
            q += [(0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]), (0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1])]
        pts = q
    return [(x * K, y * K) for x, y in pts]


def earth_layer():
    big = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0))
    # 바다: 위 밝은 하늘색 → 아래 진한 파랑
    sea = np.zeros((H * K, W * K, 4), np.uint8)
    t = np.clip((np.arange(H * K)[:, None] / K - TOP) / (H - TOP), 0, 1)
    top, bot = np.array([120, 200, 245]), np.array([66, 140, 214])
    sea[..., :3] = (top * (1 - t[..., None]) + bot * t[..., None]).astype(np.uint8)
    yy, xx = np.mgrid[0:H * K, 0:W * K] / K
    inside = (xx - CX) ** 2 + (yy - (TOP + R)) ** 2 <= R * R
    sea[..., 3] = np.where(inside, 255, 0)
    big = Image.fromarray(sea, 'RGBA')
    d = ImageDraw.Draw(big)
    # 대륙 3개 (섬 아래 가운데는 비워 둠)
    lands = [blob(210, 640, 165, 80, 3), blob(1145, 630, 150, 72, 7), blob(690, 712, 150, 50, 11)]
    land = Image.new('RGBA', big.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(land)
    for pts in lands:
        dl.polygon(pts, fill=(165, 211, 111, 255), outline=None)
        dl.line(pts + [pts[0]], fill=INK, width=5 * K, joint='curve')
        # 안쪽 밝은 결 하나 (낙서풍 윤기)
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        hw = (max(xs) - min(xs)) * 0.22
        dl.line([(mx - hw, my - 10 * K), (mx + hw * 0.4, my - 16 * K)], fill=(205, 235, 160, 255), width=6 * K)
    la = np.array(land); la[..., 3] = np.where(inside, la[..., 3], 0)
    big = Image.alpha_composite(big, Image.fromarray(la, 'RGBA'))
    # 바다 위쪽 밝은 띠 (대기) + 진갈색 둘레 선
    d = ImageDraw.Draw(big)
    arc = [(x * K, arc_y(x) * K) for x in range(-2, W + 3, 3)]
    d.line([(x, y + 9 * K) for x, y in arc], fill=(210, 240, 255, 150), width=4 * K)
    d.line(arc, fill=INK, width=6 * K)
    return big.resize((W, H), Image.LANCZOS)


def glow_layer():
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    ay = np.array([arc_y(x) for x in range(W)])[None, :]
    dist = ay - yy                          # 원 윗면 위로 몇 px
    a = np.clip(1 - dist / 45.0, 0, 1) ** 2 * 95
    a = np.where(dist < 0, 0, a)
    g = np.zeros((H, W, 4), np.uint8); g[..., :3] = GLOW; g[..., 3] = a.astype(np.uint8)
    return Image.fromarray(g, 'RGBA')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--src'); ap.add_argument('--out', default=DST); a = ap.parse_args()
    old = old_image(a.src); assert old.size == (OW, 700), old.size
    # 예전 그림에서 남길 곳: 지구 위쪽(대기 빛 45px 는 빼고 새로) + 온천 섬 타원 안
    o = np.array(old)
    yy, xx = np.mgrid[0:700, 0:OW].astype(float)
    ay = np.array([arc_y(x + OX) for x in range(OW)])[None, :]
    ix, iy, irx, iry = ISLAND
    isl = ((xx + OX - ix) / irx) ** 2 + ((yy - iy) / iry) ** 2 <= 1
    keep = (yy < ay - 45) | isl
    o[..., 3] = np.where(keep, o[..., 3], 0)
    keep_img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); keep_img.paste(Image.fromarray(o, 'RGBA'), (OX, 0))
    out = Image.alpha_composite(earth_layer(), glow_layer())
    out = Image.alpha_composite(out, keep_img)
    out.save(a.out)
    print('saved', a.out, out.size)


if __name__ == '__main__':
    main()
