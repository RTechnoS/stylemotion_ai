#!/usr/bin/env python3
"""/toon-ink: spec.json -> Toon-Ink Cel 3D animated short story reel (1080x1920, 4.8 s).

Unique signature identity: 3-band colored cel ramp, inverted-hull plum-black ink outlines,
12 fps stepped (on-twos) character motion, warm paper grain, and 4-layer living environments
across traditional kingdom, rural village, and modern/sci-fi presets.

    python3 build.py <spec.json> [--snap 0.7,2.0,3.2,4.3]
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'kit'))
import anim  # noqa: E402

DEFAULTS = {
    'preset': 'kingdom',       # 'kingdom' | 'village' | 'city'
    'lines': ['Above the clouds...', 'stands a hidden kingdom', 'full of old legends', 'Keep exploring'],
    'badge': 'TOON-INK STORY',
    'mood': 'golden',          # 'golden' | 'morning' | 'dusk'
    'hero_cloth': '#2a4d69',
    'partner_cloth': '#d45d5d',
    'accent': '#f2c14e',
    'title_color': '#fff8ec',
    'step_fps': 12,            # 12 fps stepped cel animation (0 = smooth 30 fps)
}


def check(spec):
    if spec['preset'] not in ('kingdom', 'village', 'city'):
        sys.exit('spec: "preset" must be "kingdom", "village", or "city"')
    if not isinstance(spec['lines'], list) or not 1 <= len(spec['lines']) <= 4:
        sys.exit('spec: "lines" takes 1 to 4 short captions (one per camera beat)')
    if spec['mood'] not in ('golden', 'morning', 'dusk'):
        sys.exit('spec: "mood" must be "golden", "morning", or "dusk"')
    for k in ('hero_cloth', 'partner_cloth', 'accent', 'title_color'):
        if not re.fullmatch(r'#[0-9a-fA-F]{6}', str(spec[k])):
            sys.exit(f'spec: "{k}" must be a hex colour like #d45d5d')
    if not isinstance(spec['step_fps'], (int, float)) or not 0 <= spec['step_fps'] <= 30:
        sys.exit('spec: "step_fps" must be a number between 0 and 30 (default 12)')
    if len(str(spec['badge'])) > 24:
        print('note: "badge" is over 24 characters; keep it short for clean top safe-area framing')
    for line in spec['lines']:
        if len(line) > 28:
            print(f'note: "{line}" is long; keep captions under ~24 characters so they fit cleanly inside the safe box')


if __name__ == '__main__':
    anim.build(HERE / 'template.html', DEFAULTS, duration=lambda s: 4.8, three=True, check=check)
