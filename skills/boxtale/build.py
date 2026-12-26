#!/usr/bin/env python3
"""/boxtale v3: spec.json -> Stylized bevel/voxel 3D storytelling reel (1080x1920).

Supports both short 4.8s reels and multi-part long-form fantasy/drama/slice-of-life stories
with RoundedBoxGeometry stylized bevels, genre-aware floors (optional mirror_world),
handSocketL/R prop anchoring, 19 facial expressions, drama pose library, upgraded Dragon &
Phoenix rigs with aimConeBeam VFX, Cathedral/Village/Ruins world kits, safe-zone captions,
diegetic watermark plaque, and IG/TikTok social endcards.

    python3 build.py <spec.json> [--snap 0.7,2.0,3.2,4.3 | --draft]
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'kit'))
import anim  # noqa: E402

URBAN_MIRROR_PRESETS = {'cinema', 'street', 'tease', 'showcase'}
VALID_PRESETS = (
    'cinema', 'street', 'bedroom', 'station', 'kingdom', 'dragon', 'market',
    'showcase', 'tease', 'cathedral', 'village', 'ruins',
)
VALID_SKIES = (
    'day', 'overcast', 'dusk', 'night', 'storm', 'fire', 'sepia', 'interior', 'night_int', 'custom',
)

DEFAULTS = {
    'preset': 'cinema',
    'style_profile': 'stylized_bevel',  # 'stylized_bevel' (RoundedBoxGeometry studio polish) | 'strict_voxel'
    'sky': 'day',                       # day | overcast | dusk | night | storm | fire | sepia | interior | night_int | custom
    'duration': 4.8,                    # override freely for 30s-130s multi-beat storytelling episodes
    'lines': [
        ['IN THIS', 'CITY,'],
        ['THE SKY', 'OPENS UP!'],
        ['ONE WORD', 'ON GLASS.'],
        ['COVERED', 'AGAIN.'],
    ],
    'highlights': [1, 1, 0, 1],         # line index highlighted per beat (-1 for none)
    'caption_position': 'lower',        # 'lower' (bottom: 435px safe-zone default) | 'mid' | 'upper'
    'caption_style': 'gold',            # 'gold' | 'purple' | 'fire' | 'red'
    'badge': 'BOXTALE',
    'watermark': '',
    'diegetic_watermark': '',           # optional @handle rendered cleanly on an in-world plaque
    'endcard': None,                    # optional {"tag":"PART 2 BESOK","hook":"...","ig":"@handle","tiktok":"@handle","start":3.9}
    'accent': '#ffd54a',
    'mirror_world': None,               # None = auto by preset (True for urban mirror presets, False for fantasy/village/cathedral/ruins)
    'step_fps': 0,                      # 0 = smooth 30 fps
}


def check(spec):
    if not spec.get('template') and spec['preset'] not in VALID_PRESETS:
        sys.exit(f'spec: "preset" must be one of {", ".join(VALID_PRESETS)}')
    if not spec.get('template') and spec['sky'] not in VALID_SKIES:
        sys.exit(f'spec: "sky" must be one of {", ".join(VALID_SKIES)}')
    if spec['style_profile'] not in ('stylized_bevel', 'strict_voxel'):
        sys.exit('spec: "style_profile" must be "stylized_bevel" or "strict_voxel"')
    if spec['caption_position'] not in ('lower', 'mid', 'upper'):
        sys.exit('spec: "caption_position" must be "lower", "mid", or "upper"')
    valid_styles = ('gold', 'purple', 'fire', 'red')
    cs = spec['caption_style']
    if isinstance(cs, list):
        if not cs or not all(x in valid_styles for x in cs):
            sys.exit('spec: "caption_style" list items must be "gold", "purple", "fire", or "red"')
    elif cs not in valid_styles:
        sys.exit('spec: "caption_style" must be "gold", "purple", "fire", "red", or a list of those')
    if not isinstance(spec['lines'], list) or not 1 <= len(spec['lines']) <= 120:
        sys.exit('spec: "lines" takes 1 to 120 beat entries (each a string or list of 1-2 short lines)')
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', str(spec['accent'])):
        sys.exit('spec: "accent" must be a hex colour like #ffd54a')
    if not isinstance(spec['step_fps'], (int, float)) or not 0 <= spec['step_fps'] <= 30:
        sys.exit('spec: "step_fps" must be between 0 and 30')
    if not isinstance(spec['duration'], (int, float)) or spec['duration'] <= 0:
        sys.exit('spec: "duration" must be a positive number of seconds')
    # Genre-aware default for mirror_world when left as None
    if spec['mirror_world'] is None:
        spec['mirror_world'] = spec['preset'] in URBAN_MIRROR_PRESETS


if __name__ == '__main__':
    anim.build(HERE / 'template.html', DEFAULTS, duration=lambda s: float(s.get('duration', 4.8)), three=True, check=check)
