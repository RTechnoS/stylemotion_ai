#!/usr/bin/env python3
"""Shared helpers for stylemotion_ai skills. Standard library only (plus ffmpeg and Node on PATH).

A builder fills a skill's template.html with its spec and renders it with HyperFrames:
    anim.build(template, defaults, duration=lambda spec: 4.0, three=False)

CLI flags supported by every skill's build.py:
    build.py <spec.json>                      # full 1080x1920 @ 30 fps MP4 + safe-area contact sheet
    build.py <spec.json> --snap 0.8,2.0,3.2   # fast PNG snapshots at key timestamps
    build.py <spec.json> --draft              # fast 15 fps draft MP4 (<name>.draft.mp4) for motion QA
    build.py <spec.json> --no-check           # skip fast Playwright pre-flight JS/blank-frame check

Utility commands:
    python3 kit/anim.py sheet <video.mp4> <out.jpg> [n]     # contact sheet with Instagram safe area
    python3 kit/anim.py still <video.mp4> <t> <out.jpg>     # single frame
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))
import sfx as sfx_mod  # noqa: E402
import spatial_audio as spatial_mod  # noqa: E402

HYPERFRAMES_VER = '0.8.34'
HYPERFRAMES = f'hyperframes@{HYPERFRAMES_VER}'
W, H, FPS = 1080, 1920, 30
DRAFT_FPS = 12
SAFE_TOP, SAFE_BOTTOM, SAFE_SIDE = 220, 1500, 100      # Instagram covers the top ~220 px and bottom ~420 px

RESERVED_SPEC_KEYS = {
    'out', 'hold', 'template', 'shared_modules',
    'sfx', 'ambient', 'ambient_vol', 'audio', 'voice', 'voice_vol', 'sync_audio',
    'audio_engine', 'reverb', 'audio_dir', 'silence_windows', 'whisper_echo_windows', 'felt_piano_windows',
}

THREE_ADDONS = [
    'environments/RoomEnvironment.js',
    'geometries/RoundedBoxGeometry.js',
    'utils/BufferGeometryUtils.js',
    'postprocessing/EffectComposer.js',
    'postprocessing/RenderPass.js',
    'postprocessing/UnrealBloomPass.js',
    'postprocessing/ShaderPass.js',
    'postprocessing/OutputPass.js',
    'postprocessing/Pass.js',
    'postprocessing/MaskPass.js',
    'shaders/CopyShader.js',
    'shaders/LuminosityHighPassShader.js',
    'shaders/OutputShader.js',
    'shaders/FXAAShader.js',
]


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def media_duration(media):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(media)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


duration = media_duration


def link(src, dst):
    src, dst = Path(src), Path(dst)
    if not src.exists():
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        try:
            if os.path.samefile(src, dst):
                return
        except OSError:
            pass
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy(src, dst)


def check_setup(three):
    missing = []
    if not (KIT / 'vendor' / 'gsap.min.js').exists():
        missing.append('GSAP')
    if three and not (KIT / 'node_modules' / 'three' / 'build' / 'three.module.js').exists():
        missing.append('three.js')
    if missing:
        sys.exit(f'{" and ".join(missing)} not found: run  bash "{KIT}/setup.sh"  once, then build again')


def load_spec(path, defaults):
    spec = json.loads(Path(path).read_text(encoding='utf-8'))
    for k, v in defaults.items():
        spec.setdefault(k, v)
    unknown = sorted(set(spec) - set(defaults) - RESERVED_SPEC_KEYS)
    if unknown:
        print(f'note: ignoring unknown spec fields: {", ".join(unknown)}')
    return spec


def prepare(template, spec, dur, work, three=False, spec_dir=None):
    """Writes the render folder incrementally: index.html with spec filled in, fonts, GSAP, post.js, shared_modules & three.js."""
    work.mkdir(parents=True, exist_ok=True)
    snap_dir = work / 'snapshots'
    if snap_dir.exists():
        shutil.rmtree(snap_dir)
    tpl_sfx = work / '_template_sfx.json'
    if tpl_sfx.exists():
        tpl_sfx.unlink()

    html = Path(template).read_text(encoding='utf-8')
    data = json.dumps(spec, ensure_ascii=False).replace('</', '<\\/')
    (work / 'index.html').write_text(
        html.replace('__SPEC__', data).replace('__DURATION__', f'{dur:.3f}'),
        encoding='utf-8'
    )
    for f in (KIT / 'fonts').glob('*.woff2'):
        link(f, work / 'fonts' / f.name)
    link(KIT / 'vendor' / 'gsap.min.js', work / 'vendor' / 'gsap.min.js')
    link(KIT / 'grade.js', work / 'vendor' / 'grade.js')
    link(KIT / 'post.js', work / 'vendor' / 'post.js')
    # Link multi-part shared modules (Character & World Bible JS files) into work/shared/
    shared_list = spec.get('shared_modules') or []
    if isinstance(shared_list, list) and shared_list:
        base_dir = Path(spec_dir) if spec_dir else Path(template).parent
        for mod in shared_list:
            mp = Path(mod)
            if not mp.is_absolute():
                mp = (base_dir / mp).resolve()
            if not mp.exists():
                sys.exit(f'spec: shared_modules file not found: {mod} (resolved: {mp})')
            link(mp, work / 'shared' / mp.name)
    if three:
        t = KIT / 'node_modules' / 'three'
        link(t / 'build' / 'three.module.js', work / 'vendor' / 'three' / 'three.module.js')
        for rel in THREE_ADDONS:
            link(t / 'examples' / 'jsm' / rel, work / 'vendor' / 'three' / 'addons' / rel)


def _hyperframes_cmd():
    """Prefer direct local or cached hyperframes binary to skip npx resolution overhead."""
    exe = 'hyperframes.cmd' if os.name == 'nt' else 'hyperframes'
    local_bin = KIT / 'node_modules' / '.bin' / exe
    if local_bin.exists():
        return [str(local_bin)]
    on_path = shutil.which(exe)
    if on_path:
        return [on_path]
    # Check npx cache directly for exact matching version
    npx_cache = Path.home() / '.npm' / '_npx'
    if npx_cache.exists():
        for pkg in npx_cache.glob('*/node_modules/hyperframes/package.json'):
            try:
                if json.loads(pkg.read_text(encoding='utf-8')).get('version') == HYPERFRAMES_VER:
                    cand = pkg.parents[1] / '.bin' / exe
                    if cand.exists():
                        return [str(cand)]
            except OSError:
                pass
    npx = shutil.which('npx') or 'npx'
    return [npx, '--yes', HYPERFRAMES]


def hyperframes(*args):
    cmd = [*_hyperframes_cmd(), *map(str, args)]
    return subprocess.run(cmd, capture_output=True, text=True, errors='replace')


def preflight(work, dur):
    """Fast ~1-2s Playwright guard: catches JS/runtime errors, blank canvases, and harvests template SFX."""
    script = KIT / 'preflight.mjs'
    pw_dir = KIT / 'node_modules' / 'playwright'
    if not script.exists() or not pw_dir.exists():
        return []
    node = shutil.which('node')
    if not node:
        return []
    sfx_out = work / '_template_sfx.json'
    env = os.environ.copy()
    nm = str((KIT / 'node_modules').resolve())
    env['NODE_PATH'] = f'{nm}{os.pathsep}{env["NODE_PATH"]}' if env.get('NODE_PATH') else nm
    r = subprocess.run([node, str(script), str(work), f'{dur:.3f}', str(sfx_out)],
                       capture_output=True, text=True, errors='replace', env=env)
    if r.stderr.strip():
        for line in r.stderr.strip().splitlines():
            if 'warning:' in line.lower():
                print(line)
    if r.returncode != 0:
        sys.exit(f'preflight check failed:\n{r.stdout}\n{r.stderr}')
    if sfx_out.exists():
        try:
            return json.loads(sfx_out.read_text(encoding='utf-8'))
        except Exception:
            return []
    return []


def render(work, out, draft=False):
    out = Path(out)
    if out.exists():
        out.unlink()
    fps = DRAFT_FPS if draft else FPS
    qual = 'draft' if draft else 'high'
    tag = f' (draft {fps}fps)' if draft else ''
    print(f'rendering {out.name}{tag} ...', flush=True)
    r = hyperframes('render', work, '-o', out, '--fps', fps, '-q', qual)
    if not out.exists():
        sys.exit(f'render failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}')
    print('\n'.join(l.strip() for l in r.stdout.splitlines() if 'rendered in' in l))


def snapshots(work, times, out_dir):
    """Quick PNG frames at the given times, without a full render."""
    r = hyperframes('snapshot', work, '--at', ','.join(f'{t:g}' for t in times))
    shots = sorted((work / 'snapshots').glob('frame-*.png'))
    if not shots:
        sys.exit(f'snapshot failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}')
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in shots:
        shutil.copy(f, out_dir / f.name)
    print(f'wrote {len(shots)} snapshots to {out_dir}')


def sheet(video, out, n=6):
    """Contact sheet of a finished video; the red frame is the part Instagram leaves uncovered."""
    tw, th = 270, 480
    k = tw / W
    draw = (f'drawbox=x={SAFE_SIDE * k:.0f}:y={SAFE_TOP * k:.0f}:w={(W - 2 * SAFE_SIDE) * k:.0f}:'
            f'h={(SAFE_BOTTOM - SAFE_TOP) * k:.0f}:color=red@0.8:t=2')
    rate = n / media_duration(video)
    run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', f'fps={rate:.5f},scale={tw}:{th},{draw},tile={n}x1',
         '-frames:v', '1', out])


def still(video, t, out):
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', out])


def _resolve_audio_path(spec, spec_dir):
    raw = spec.get('voice') or spec.get('audio')
    if not raw:
        return None
    p = Path(raw)
    if not p.is_absolute():
        p = (spec_dir / p).resolve()
    return p if p.exists() else None


def build(template, defaults, duration=lambda spec: 4.0, three=False, check=None):
    """Unified builder CLI:
        build.py <spec.json> [--snap 1.5,3.2 | --draft] [--no-check]
    """
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help'):
        sys.exit(f'usage: {Path(sys.argv[0]).name} <spec.json> [--snap 1.5,3.2 | --draft] [--no-check]')
    spec_path = Path(args[0]).resolve()
    snap = None
    if '--snap' in args:
        snap = [float(x) for x in args[args.index('--snap') + 1].split(',')]
    draft = '--draft' in args
    no_check = '--no-check' in args

    check_setup(three)
    spec = load_spec(spec_path, defaults)
    if check:
        check(spec)

    # Resolve optional voiceover/audio & auto-sync duration + word timings
    voice_path = _resolve_audio_path(spec, spec_path.parent)
    dur = float(duration(spec)) + float(spec.get('hold', 0))
    if voice_path:
        words_file = voice_path.with_suffix('.words.json')
        if words_file.exists():
            try:
                spec['__words'] = json.loads(words_file.read_text(encoding='utf-8'))
            except Exception:
                pass
        if spec.get('sync_audio'):
            dur = max(dur, media_duration(voice_path) + float(spec.get('hold', 0.25)))

    out = Path(spec['out']) if spec.get('out') else spec_path.with_suffix('.mp4')
    if not out.is_absolute():
        out = spec_path.parent / out
    if draft:
        out = out.with_name(out.stem + '.draft.mp4')
    if spec.get('template'):                      # a customised copy of the skill's template, next to the spec
        template = (spec_path.parent / spec['template']).resolve()
    work = spec_path.parent / '.work' / out.stem

    prepare(template, spec, dur, work, three, spec_dir=spec_path.parent)
    tpl_sfx = [] if no_check else preflight(work, dur)

    if snap:
        snapshots(work, snap, out.with_suffix('.snaps'))
        return

    render(work, out, draft=draft)

    # Merge optional audio track: template SFX + spec SFX + ambient bed + external voice/music
    spec_sfx = spec.get('sfx')
    sfx_events = list(tpl_sfx)
    if spec_sfx == 'auto':
        sfx_events.extend(sfx_mod.auto_sfx_from_spec(spec, dur))
    elif isinstance(spec_sfx, list):
        sfx_events.extend(spec_sfx)
    ambient = str(spec.get('ambient', 'none') or 'none')
    ambient_vol = float(spec.get('ambient_vol', 0.18))
    voice_vol = float(spec.get('voice_vol', 1.0))

    use_spatial = (
        spec.get('audio_engine') == 'spatial'
        or any(spec.get(k) for k in ('reverb', 'audio_dir', 'silence_windows', 'whisper_echo_windows', 'felt_piano_windows'))
    )
    if use_spatial:
        audio_dir = spec.get('audio_dir')
        if audio_dir:
            ad = Path(audio_dir)
            if not ad.is_absolute():
                ad = (spec_path.parent / ad).resolve()
            audio_dir = str(ad)
        reverb = str(spec.get('reverb', 'cathedral') or 'none')
        if spatial_mod.mux_spatial_audio(
            out, dur, work,
            sfx_events=sfx_events, ambient=ambient, ambient_vol=ambient_vol,
            voice_path=voice_path, voice_vol=voice_vol,
            reverb=reverb, audio_dir=audio_dir,
            silence_windows=spec.get('silence_windows'),
            whisper_echo_windows=spec.get('whisper_echo_windows'),
            felt_piano_windows=spec.get('felt_piano_windows'),
        ):
            print(f'audio (spatial stereo): mixed ({len(sfx_events)} sfx, ambient={ambient}, reverb={reverb}'
                  + (f', voice={voice_path.name}' if voice_path else '') + ')')
    elif sfx_mod.mux_audio(out, dur, work, sfx_events=sfx_events, ambient=ambient,
                           ambient_vol=ambient_vol, voice_path=voice_path, voice_vol=voice_vol):
        print(f'audio: mixed ({len(sfx_events)} sfx, ambient={ambient}'
              + (f', voice={voice_path.name}' if voice_path else '') + ')')

    if draft:
        print(f'done (draft): {out}')
        return
    sh = out.with_suffix('.sheet.jpg')
    sheet(out, sh)
    print(f'done: {out}\nsheet: {sh}')


def main():
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == 'sheet':
        sheet(a[1], a[2], int(a[3]) if len(a) > 3 else 6)
        print('wrote', a[2])
    elif len(a) == 4 and a[0] == 'still':
        still(a[1], float(a[2]), a[3])
        print('wrote', a[3])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
