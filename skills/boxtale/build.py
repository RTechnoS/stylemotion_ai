#!/usr/bin/env python3
"""/boxtale: spec.json -> Sharp-edged boxy voxel-story 3D reel with reflective glass-grid mirror world (1080x1920, 4.8 s).

Stage 1 foundation covering style, blocky character grammar, mirror-twin reflections,
pixel-block textures, dense Indonesian & urban environments, and bold pixel captions.

    python3 build.py <spec.json> [--snap 0.7,2.0,3.2,4.3]
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'kit'))
import anim  # noqa: E402

DEFAULTS = {
    'preset': 'cinema',          # 'cinema' | 'street' | 'bedroom' | 'station' | 'kingdom' | 'dragon' | 'market' | 'showcase' | 'tease'
    'sky': 'day',                # DEFAULT 'day' (Minecraft bright blue + flat stepped white box clouds) | 'overcast' | 'dusk' | 'night'
    'lines': [
        ['IN THIS', 'CITY,'],
        ['THE SKY', 'OPENS UP!'],
        ['ONE WORD', 'ON GLASS.'],
        ['COVERED', 'AGAIN.'],
    ],
    'highlights': [1, 1, 0, 1],  # line index highlighted in yellow per beat (-1 for none)
    'badge': 'BOXTALE CINEMA',
    'watermark': '',
    'accent': '#ffd54a',
    'mirror_world': True,
    'step_fps': 0,               # 0 = smooth 30 fps (matching reference smooth camera & crisp hard cuts)
}


def check(spec):
    valid = ('cinema', 'street', 'bedroom', 'station', 'kingdom', 'dragon', 'market', 'showcase', 'tease')
    if spec['preset'] not in valid:
        sys.exit(f'spec: "preset" must be one of {", ".join(valid)}')
    if spec['sky'] not in ('day', 'overcast', 'dusk', 'night'):
        sys.exit('spec: "sky" must be "day", "overcast", "dusk", or "night"')
    if not isinstance(spec['lines'], list) or not 1 <= len(spec['lines']) <= 4:
        sys.exit('spec: "lines" takes 1 to 4 beat entries (each a string or list of 1-2 short lines)')
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', str(spec['accent'])):
        sys.exit('spec: "accent" must be a hex colour like #ffd54a')
    if not isinstance(spec['step_fps'], (int, float)) or not 0 <= spec['step_fps'] <= 30:
        sys.exit('spec: "step_fps" must be between 0 and 30')


if __name__ == '__main__':
    anim.build(HERE / 'template.html', DEFAULTS, duration=lambda s: 4.8, three=True, check=check)
