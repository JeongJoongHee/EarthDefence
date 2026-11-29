# -*- coding: utf-8 -*-
"""11-29 탈것 이동 효과 GIF: PlayTest.RunMountFx 가 찍은 연속 장면(Logs/PlayTest/mfx_gif_<이름>_NN.png) + 화면 좌표(mfx_pos.json)
→ 대장 카피 둘레만 잘라 GIF (출력 폴더 기본 = 캡쳐본 모음/탈것_이동효과/)
사용: PYTHONUTF8=1 python tools/mountfx_gif.py [출력 폴더]
"""
import os, sys, json, glob, re
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC = os.path.join(ROOT, 'Earth_Defence', 'Logs', 'PlayTest')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '캡쳐본 모음', '탈것_이동효과')
W, H = 620, 500        # 자르는 크기 (화면 px)


def main():
    os.makedirs(OUT, exist_ok=True)
    pos = json.load(open(os.path.join(SRC, 'mfx_pos.json'), encoding='utf-8'))
    names = sorted({re.sub(r'_\d\d$', '', k) for k in pos})
    for n in names:
        frames = sorted(glob.glob(os.path.join(SRC, f'mfx_gif_{n}_*.png')))
        if not frames: continue
        ims = []
        # 첫 장면 자리를 기준으로 고정해 자름 (탈것이 화면에서 움직이는 게 보이게) — 좌우로 많이 가면 가운데 평균
        xs = [pos[f'{n}_{i:02d}'][0] for i in range(len(frames)) if f'{n}_{i:02d}' in pos]
        ys = [pos[f'{n}_{i:02d}'][1] for i in range(len(frames)) if f'{n}_{i:02d}' in pos]
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        for f in frames:
            im = Image.open(f).convert('RGB')
            sh = im.size[1]
            box = (int(cx - W / 2), int(sh - cy - H * 0.7), int(cx + W / 2), int(sh - cy + H * 0.3))
            ims.append(im.crop(box).resize((W * 3 // 4, H * 3 // 4), Image.LANCZOS))
        p = os.path.join(OUT, f'{n}.gif')
        ims[0].save(p, save_all=True, append_images=ims[1:], duration=90, loop=0)
        ims[len(ims) // 2].save(os.path.join(OUT, f'{n}.png'))
        print(p, len(ims))


if __name__ == '__main__':
    main()
