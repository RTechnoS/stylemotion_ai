#!/usr/bin/env python3
"""Procedural SFX, ambient bed synthesizer, and ffmpeg audio mixer for stylemotion_ai.

Zero external Python packages required (standard library + ffmpeg on PATH).
Used automatically by kit/anim.py when a spec includes `sfx`, `ambient`, `audio`, or `voice`,
or when a template exports `window.__sfxEvents`.
"""
import math
import os
import random
import struct
import subprocess
import uuid
import wave
from pathlib import Path

SR = 44100


def _clamp(x, lo=-1.0, hi=1.0):
    return hi if x > hi else (lo if x < lo else x)


def _synth_sfx(kind, dur=None, seed=1):
    """Return a list of float samples in [-1, 1] at 44100 Hz for a procedural sound effect."""
    rng = random.Random(seed)
    if kind == 'pop':
        n = int(SR * (dur or 0.14))
        out = []
        ph = 0.0
        for i in range(n):
            u = i / n
            f = 260.0 + 620.0 * math.exp(-u * 9.0) + 180.0 * u
            ph += 2.0 * math.pi * f / SR
            env = math.sin(min(1.0, u * 12.0) * math.pi * 0.5) * math.exp(-u * 11.0)
            out.append(math.sin(ph) * env * 0.85)
        return out

    if kind == 'blip':
        n = int(SR * (dur or 0.045))
        out = []
        f = 580.0 + rng.uniform(-35.0, 55.0)
        for i in range(n):
            u = i / n
            env = (1.0 - u) ** 2
            s = math.sin(2.0 * math.pi * f * i / SR)
            # Soft retro square-ish harmonic color
            s = 0.75 * s + 0.25 * math.sin(6.0 * math.pi * f * i / SR)
            out.append(s * env * 0.42)
        return out

    if kind == 'chime':
        n = int(SR * (dur or 0.48))
        out = []
        for i in range(n):
            t = i / SR
            u = i / n
            f1 = 784.0 if t < 0.11 else 1046.5  # G5 -> C6 warm fifth/fourth jump
            env = math.exp(-t * 6.5) * min(1.0, t * 80.0)
            s = 0.65 * math.sin(2.0 * math.pi * f1 * t) + 0.35 * math.sin(4.0 * math.pi * f1 * t)
            out.append(s * env * 0.68)
        return out

    if kind == 'ding':
        n = int(SR * (dur or 0.38))
        out = []
        for i in range(n):
            t = i / SR
            env = math.exp(-t * 8.0) * min(1.0, t * 120.0)
            s = 0.7 * math.sin(2.0 * math.pi * 1174.7 * t) + 0.3 * math.sin(2.0 * math.pi * 2349.3 * t)
            out.append(s * env * 0.65)
        return out

    if kind == 'thud':
        n = int(SR * (dur or 0.28))
        out = []
        ph = 0.0
        lp = 0.0
        for i in range(n):
            u = i / n
            f = 42.0 + 130.0 * math.exp(-u * 14.0)
            ph += 2.0 * math.pi * f / SR
            env = math.exp(-u * 9.5)
            ns = rng.uniform(-1.0, 1.0)
            lp = lp * 0.85 + ns * 0.15
            out.append((0.82 * math.sin(ph) + 0.25 * lp * math.exp(-u * 18.0)) * env * 0.95)
        return out

    if kind == 'step':
        n = int(SR * (dur or 0.09))
        out = []
        lp = 0.0
        for i in range(n):
            u = i / n
            ns = rng.uniform(-1.0, 1.0)
            lp = lp * 0.78 + ns * 0.22
            env = math.exp(-u * 18.0)
            out.append((0.6 * lp + 0.4 * math.sin(2.0 * math.pi * 135.0 * i / SR)) * env * 0.52)
        return out

    if kind == 'iris':
        n = int(SR * (dur or 0.34))
        out = []
        ph = 0.0
        lp = 0.0
        for i in range(n):
            u = i / n
            f = 220.0 + 340.0 * math.sin(u * math.pi)
            ph += 2.0 * math.pi * f / SR
            ns = rng.uniform(-1.0, 1.0)
            lp = lp * 0.90 + ns * 0.10
            env = math.sin(u * math.pi) ** 1.3
            out.append((0.45 * math.sin(ph) + 0.55 * lp) * env * 0.50)
        return out

    if kind == 'splash':
        n = int(SR * (dur or 0.36))
        out = []
        lp = 0.0
        for i in range(n):
            u = i / n
            ns = rng.uniform(-1.0, 1.0)
            lp = lp * 0.65 + ns * 0.35
            env = min(1.0, u * 14.0) * math.exp(-u * 6.0)
            out.append(lp * env * 0.55)
        return out

    # Default: 'whoosh' (filtered sweep)
    n = int(SR * (dur or 0.32))
    out = []
    lp = 0.0
    prev = 0.0
    for i in range(n):
        u = i / n
        alpha = 0.06 + 0.28 * math.sin(u * math.pi)
        ns = rng.uniform(-1.0, 1.0)
        lp = lp + alpha * (ns - lp)
        hp = lp - prev * 0.72
        prev = lp
        env = math.sin(u * math.pi) ** 1.4
        out.append(hp * env * 0.78)
    return out


def _synth_ambient(kind, dur, vol=0.18):
    """Synthesize a gentle, non-fatiguing ambient background bed of length `dur` seconds."""
    n = max(1, int(SR * dur))
    if not kind or kind == 'none':
        return [0.0] * n
    rng = random.Random(42 + sum(ord(c) for c in kind))
    buf = [0.0] * n
    lp1 = 0.0
    lp2 = 0.0
    for i in range(n):
        t = i / SR
        ns = rng.uniform(-1.0, 1.0)
        if kind == 'rain':
            lp1 = lp1 * 0.80 + ns * 0.20
            lp2 = lp2 * 0.94 + lp1 * 0.06
            s = (lp1 - lp2 * 0.55) * 0.85
        elif kind == 'hearth':
            lp1 = lp1 * 0.96 + ns * 0.04
            crackle = rng.uniform(-0.7, 0.7) if rng.random() < 0.0007 else 0.0
            s = lp1 * 1.15 + crackle * 0.55
        elif kind == 'night':
            lp1 = lp1 * 0.97 + ns * 0.03
            # Subtle warm cricket pulse
            gate = max(0.0, math.sin(2.0 * math.pi * 1.6 * t)) ** 6
            chirp = math.sin(2.0 * math.pi * 3950.0 * t) * math.sin(2.0 * math.pi * 24.0 * t) * gate * 0.07
            s = lp1 * 0.55 + chirp
        elif kind == 'city':
            lp1 = lp1 * 0.975 + ns * 0.025
            s = lp1 * 1.1 + math.sin(2.0 * math.pi * 68.0 * t) * 0.04
        else:  # 'farm' gentle sunlit meadow breeze + occasional distant bird
            lp1 = lp1 * 0.96 + ns * 0.04
            breeze = lp1 * (0.45 + 0.25 * math.sin(2.0 * math.pi * 0.35 * t))
            s = breeze
        fade = min(1.0, t / 0.25) * min(1.0, max(0.0, (dur - t) / 0.25))
        buf[i] = s * vol * fade

    if kind == 'farm':
        # Add 2 delicate distant morning bird chirps
        for bt in (0.7, max(1.8, dur * 0.58)):
            if bt + 0.22 < dur:
                start = int(bt * SR)
                m = int(0.16 * SR)
                ph = 0.0
                for j in range(m):
                    u = j / m
                    f = 2250.0 + 700.0 * math.sin(u * math.pi * 2.0)
                    ph += 2.0 * math.pi * f / SR
                    env = math.sin(u * math.pi) ** 1.5
                    idx = start + j
                    if idx < n:
                        buf[idx] += math.sin(ph) * env * vol * 0.32
    return buf


def auto_sfx_from_spec(spec, dur):
    """Generate tasteful default beat SFX when a spec sets `"sfx": "auto"`."""
    events = []
    trans = spec.get('transition', '')
    if trans == 'iris':
        events.append({'t': 0.02, 'kind': 'iris', 'vol': 0.45})
        events.append({'t': max(0.4, dur - 0.38), 'kind': 'iris', 'vol': 0.45})
    else:
        events.append({'t': 0.02, 'kind': 'whoosh', 'vol': 0.35})

    if spec.get('bubble') and spec.get('bubble') != 'none':
        events.append({'t': 0.45, 'kind': 'pop', 'vol': 0.55})

    # Gentle typewriter blips for RPG dialogue specs (`lines`)
    lines = spec.get('lines')
    if isinstance(lines, list) and lines:
        seg = dur / len(lines)
        for idx, line in enumerate(lines):
            t0 = idx * seg + 0.12
            for k in range(min(8, max(3, len(str(line)) // 5))):
                events.append({'t': t0 + k * 0.075, 'kind': 'blip', 'vol': 0.26})
    elif isinstance(spec.get('captions'), list):
        for cap in spec['captions']:
            if isinstance(cap, dict) and 't' in cap:
                events.append({'t': float(cap['t']), 'kind': 'pop', 'vol': 0.38})
    return events


def write_mix_wav(wav_path, dur, sfx_events=None, ambient='none', ambient_vol=0.18):
    """Synthesize ambient bed + timestamped SFX events into a 44.1 kHz 16-bit WAV file."""
    n = max(1, int(SR * dur))
    buf = _synth_ambient(ambient, dur, vol=ambient_vol)
    for idx, ev in enumerate(sfx_events or []):
        t = float(ev.get('t', 0.0))
        kind = str(ev.get('kind', 'pop'))
        vol = float(ev.get('vol', 0.65))
        ev_dur = ev.get('dur')
        start = int(t * SR)
        if start >= n or start < -SR:
            continue
        samples = _synth_sfx(kind, dur=ev_dur, seed=100 + idx)
        for j, smp in enumerate(samples):
            pos = start + j
            if 0 <= pos < n:
                buf[pos] += smp * vol

    # Soft peak limiter so mixed events never clip harshly
    peak = max((abs(x) for x in buf), default=0.0)
    gain = 0.92 / peak if peak > 0.92 else 1.0
    pcm = bytearray(n * 2)
    for i, x in enumerate(buf):
        val = int(_clamp(x * gain) * 32767)
        struct.pack_into('<h', pcm, i * 2, val)

    wav_path = Path(wav_path)
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(wav_path), 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(pcm))
    return wav_path


def mux_audio(video_path, dur, work_dir, sfx_events=None, ambient='none', ambient_vol=0.18, voice_path=None, voice_vol=1.0):
    """Mux procedural SFX/ambient and/or external voice/music audio onto an existing MP4 in-place."""
    has_proc = bool(sfx_events) or (ambient and ambient != 'none')
    has_ext = bool(voice_path) and Path(voice_path).exists()
    if not has_proc and not has_ext:
        return False

    video_path = Path(video_path)
    tmp_out = video_path.with_name(f'{video_path.stem}._mux_{os.getpid()}_{uuid.uuid4().hex[:6]}.mp4')
    bed_wav = Path(work_dir) / f'_sfx_bed_{os.getpid()}_{uuid.uuid4().hex[:6]}.wav'

    if has_proc:
        # Duck ambient slightly if voiceover is active
        eff_amb = ambient_vol * 0.55 if has_ext else ambient_vol
        write_mix_wav(bed_wav, dur, sfx_events=sfx_events, ambient=ambient, ambient_vol=eff_amb)

    if has_proc and has_ext:
        filt = f'[1:a]volume=1.0[bed];[2:a]volume={voice_vol:.2f}[vo];[bed][vo]amix=inputs=2:duration=first:dropout_transition=0.2[aout]'
        cmd = [
            'ffmpeg', '-v', 'error', '-y',
            '-i', str(video_path), '-i', str(bed_wav), '-i', str(voice_path),
            '-filter_complex', filt,
            '-map', '0:v:0', '-map', '[aout]',
            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(tmp_out)
        ]
    elif has_ext:
        cmd = [
            'ffmpeg', '-v', 'error', '-y',
            '-i', str(video_path), '-i', str(voice_path),
            '-map', '0:v:0', '-map', '1:a:0',
            '-af', f'volume={voice_vol:.2f}',
            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(tmp_out)
        ]
    else:
        cmd = [
            'ffmpeg', '-v', 'error', '-y',
            '-i', str(video_path), '-i', str(bed_wav),
            '-map', '0:v:0', '-map', '1:a:0',
            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(tmp_out)
        ]

    try:
        subprocess.run(cmd, check=True)
        if not tmp_out.exists() or tmp_out.stat().st_size == 0:
            raise RuntimeError(f'ffmpeg audio mux produced missing or empty output: {tmp_out}')
        tmp_out.replace(video_path)
    except Exception:
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)
        raise
    return True
