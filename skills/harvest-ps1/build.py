#!/usr/bin/env python3
"""/harvest-ps1: spec.json -> 1999 PS1-era isometric cozy farm & village diorama reel (1080x1920, 4.8 s).

Internal 360x640 PS1 render upscaled 3x nearest-neighbor with subtle vertex snapping,
4x4 Bayer 15-bit color dithering, crisp 16-64px procedural pixel textures, fixed 45-degree
oblique isometric camera, top-right parchment clock/calendar HUD, floating pixel emotion
bubbles, and classic RPG dialogue box.

    python3 build.py <spec.json> [--snap 0.8,2.0,3.2,4.3]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'kit'))
import anim  # noqa: E402

DEFAULTS = {
    'preset': 'farm',          # 'farm' | 'cabin' | 'town' | 'hut'
    'date': '16 Wed',
    'time': 'AM  9:10',
    'weather': 'sun',          # 'sun' | 'rain' | 'night'
    'speaker': 'Farmer',
    'lines': [
        'Another quiet morning on the farm...',
        'The crops are ready to harvest!',
    ],
    'bubble': 'heart',         # 'heart' | 'note' | 'bang' | 'none'
    'transition': 'iris',      # 'iris' | 'fade' | 'none' (1999 PS1 stepped iris/fade in & out)
    'step_fps': 10,            # 10 fps stepped PS1 animation feel (0 = smooth 30 fps)
}


def check(spec):
    if spec['preset'] not in ('farm', 'cabin', 'town', 'hut'):
        sys.exit('spec: "preset" must be "farm", "cabin", "town", or "hut"')
    if spec['weather'] not in ('sun', 'rain', 'night'):
        sys.exit('spec: "weather" must be "sun", "rain", or "night"')
    if spec['bubble'] not in ('heart', 'note', 'bang', 'none'):
        sys.exit('spec: "bubble" must be "heart", "note", "bang", or "none"')
    if spec['transition'] not in ('iris', 'fade', 'none'):
        sys.exit('spec: "transition" must be "iris", "fade", or "none"')
    if not isinstance(spec['lines'], list) or not 1 <= len(spec['lines']) <= 3:
        sys.exit('spec: "lines" takes 1 to 3 short RPG dialogue sentences')


if __name__ == '__main__':
    anim.build(HERE / 'template.html', DEFAULTS, duration=lambda s: 4.8, three=True, check=check)
