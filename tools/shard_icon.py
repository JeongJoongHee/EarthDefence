# -*- coding: utf-8 -*-
"""12-01 터렛 조각 아이콘 (사용자 "색상 및 이미지 변경" — 다이아와 둘 다 파란 보석이라 작은 칸에서 헷갈림)
 파란 보석 → 초록 퍼즐 조각 + 터렛 무늬. 다른 v2 아이콘과 같은 224px · 굵은 진갈색 선 · 은은한 명암 · 반짝이. 이름 그대로 Icon/shard.png 교체
사용 (PowerShell): $env:PYTHONUTF8='1'; python tools/shard_icon.py <출력.png>
주의: earth_export.py icon 을 다시 돌리면 옛 파란 조각으로 덮임"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from doodle_kit import render
from PIL import Image

INK = '#3b281c'
PIECE = ('M52 72 H84 C92 72 92 65 87 60 A24 24 0 1 1 121 60 C116 65 116 72 124 72 H156 Q166 72 166 82 V114 '
         'C166 122 173 122 178 117 A24 24 0 1 1 178 151 C173 146 166 146 166 154 V186 Q166 196 156 196 H52 Q42 196 42 186 V154 '
         'C42 146 49 146 54 151 A21 21 0 1 0 54 117 C49 122 42 122 42 114 V82 Q42 72 52 72 Z')
SVG = f'''<defs>
<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c3e8ad"/><stop offset=".5" stop-color="#93cd86"/><stop offset="1" stop-color="#5fa36a"/></linearGradient>
<linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#ecd9b4"/></linearGradient>
<radialGradient id="gl"><stop offset="0" stop-color="#a9dc98" stop-opacity=".55"/><stop offset=".7" stop-color="#a9dc98" stop-opacity=".28"/><stop offset="1" stop-color="#a9dc98" stop-opacity="0"/></radialGradient>
<clipPath id="c"><path d="{PIECE}"/></clipPath></defs>
<circle cx="108" cy="114" r="106" fill="url(#gl)"/>
<g transform="translate(-17 5)">
<path d="{PIECE}" transform="translate(0 5)" fill="{INK}" opacity=".22"/>
<path d="{PIECE}" fill="url(#g)"/>
<g clip-path="url(#c)"><path d="M42 186 H220 V210 H42 Z" fill="#4a8a58" opacity=".55"/>
<path d="M50 80 H156" stroke="#fff" stroke-width="9" stroke-linecap="round" opacity=".5" fill="none"/><path d="M92 34 A17 17 0 0 1 112 27" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".65" fill="none"/></g>
<path d="{PIECE}" fill="none" stroke="{INK}" stroke-width="9.5" stroke-linejoin="round"/>
<g stroke="{INK}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round" fill="url(#m)">
<path d="M110 140 L133 88 L154 97 L133 148 Z"/><path d="M90 161 A28 28 0 0 1 146 161 Z"/><path d="M84 161 H152 Q156 161 156 165 V174 Q156 179 152 179 H84 Q80 179 80 174 V165 Q80 161 84 161 Z"/></g>
<circle cx="118" cy="149" r="7" fill="#e8735f" stroke="{INK}" stroke-width="4.5"/>
</g>
<path d="M176 34 C179 45 182 48 193 51 C182 54 179 57 176 68 C173 57 170 54 159 51 C170 48 173 45 176 34 Z" fill="#fffef4" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'''

if __name__ == '__main__':
    out = sys.argv[1]
    Image.fromarray(render(SVG, 224, 224, wob=0)).save(out)
    print('ok', out)
