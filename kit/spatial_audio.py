#!/usr/bin/env python3
"""Stereo Spatial Cinema Audio engine for stylemotion_ai (44.1 kHz Stereo).

Features:
- Real stereo room acoustics (cathedral, wood_cabin, ruins, outdoor) via early reflections + stereo comb reverb
- Hybrid Slot-Override: automatically uses custom files in `audio_dir` (e.g. ElevenLabs SFX `<kind>.wav|.mp3|.ogg`)
  when present, seamlessly falling back to procedural DSP SFX from `kit/sfx.py`
- Voiceover sidechain ducking (smoothly lowers ambience & felt piano during narrator speech)
- `silence_windows`: [[t0, t1], ...] dramatic dead-silence drops for climax reveals/impacts
- `whisper_echo_windows`: [[t0, t1], ...] ethereal stereo echo applied selectively to whispered VO lines
- `felt_piano_windows`: [[t0, t1], ...] ultra-delicate sparse warm felt piano chords for emotional beats

Zero external Python dependencies (standard library + ffmpeg on PATH).
"""
import math
import os
import random
import struct
import subprocess
import uuid
import wave
from pathlib import Path

import sfx as base_sfx

SR = 44100


def _clamp(x, lo=-1.0, hi=1.0):
    return hi if x > hi else (lo if x < lo else x)


def _load_external_stereo(path):
    """Decode any audio file (.wav/.mp3/.m4a/.ogg) to 44.1 kHz stereo float lists (L, R) via ffmpeg."""
    r = subprocess.run(
        ['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'],
        capture_output=True, check=True
    )
    raw = r.stdout
    count = len(raw) // 4
    L = [0.0] * count
    R = [0.0] * count
    inv = 1.0 / 32768.0
    for i in range(count):
        lv, rv = struct.unpack_from('<hh', raw, i * 4)
        L[i] = lv * inv
        R[i] = rv * inv
    return L, R


def _find_override_file(audio_dir, kind):
    if not audio_dir:
        return None
    d = Path(audio_dir)
    if not d.exists():
        return None
    for ext in ('.wav', '.mp3', '.ogg', '.m4a', '.flac'):
        cand = d / f'{kind}{ext}'
        if cand.exists():
            return cand
    return None


def _synth_felt_piano(dur, windows, vol=0.14):
    """Ultra-delicate warm felt-piano chords ONLY inside specified emotional windows."""
    n = max(1, int(SR * dur))
    L = [0.0] * n
    R = [0.0] * n
    if not windows:
        return L, R
    # Warm minor/add9 emotional chord voicings (Hz)
    chords = [
        (220.0, 261.63, 329.63, 493.88),  # Am9
        (174.61, 220.0, 261.63, 392.0),   # Fmaj9
        (196.0, 246.94, 293.66, 440.0),   # G6
        (164.81, 246.94, 293.66, 392.0),  # Em7
    ]
    for wi, win in enumerate(windows):
        if not isinstance(win, (list, tuple)) or len(win) < 2:
            continue
        t0, t1 = float(win[0]), float(win[1])
        if t1 <= t0:
            continue
        # Trigger soft arpeggiated felt chords every ~2.6s across the emotional window
        step_t = t0
        ci = wi
        while step_t < t1 - 0.35:
            notes = chords[ci % len(chords)]
            for ni, freq in enumerate(notes):
                nt0 = step_t + ni * 0.08
                start = int(nt0 * SR)
                note_dur = min(2.8, max(0.5, t1 - nt0 + 0.4))
                m = int(note_dur * SR)
                pan = -0.35 + (ni / max(1, len(notes) - 1)) * 0.70
                gL = math.cos((pan + 1.0) * math.pi * 0.25)
                gR = math.sin((pan + 1.0) * math.pi * 0.25)
                for j in range(m):
                    pos = start + j
                    if pos >= n:
                        break
                    t = j / SR
                    # Muted felt-hammer tone: dominant fundamental + very gentle 2nd harmonic
                    env = min(1.0, t / 0.035) * math.exp(-t * 1.45)
                    if pos / SR > t1:
                        env *= max(0.0, 1.0 - ((pos / SR) - t1) / 0.4)
                    s = (0.86 * math.sin(2.0 * math.pi * freq * t) +
                         0.14 * math.sin(4.0 * math.pi * freq * t) * math.exp(-t * 3.0)) * env * vol * 0.35
                    L[pos] += s * gL
                    R[pos] += s * gR
            step_t += 2.6
            ci += 1
    return L, R


def _reverb_filter_chain(preset='cathedral'):
    """Fast native C-speed ffmpeg stereo room acoustics filter chain (scales effortlessly to 130s+ episodes)."""
    chains = {
        'cathedral':  'aecho=0.82:0.78:48|112|224|380:0.42|0.32|0.22|0.14,highshelf=f=5500:g=-3',
        'ruins':      'aecho=0.84:0.72:36|94|196:0.36|0.25|0.15,highshelf=f=4800:g=-4',
        'wood_cabin': 'aecho=0.88:0.65:18|42:0.24|0.14,highshelf=f=4200:g=-3',
        'outdoor':    'aecho=0.92:0.60:28|68:0.16|0.08',
    }
    return chains.get(preset or 'none')


def _apply_stereo_reverb(L, R, preset='cathedral'):
    """Pure-Python stereo room reverb helper (used by unit tests); mux_spatial_audio uses ffmpeg C-speed chain."""
    presets = {
        'cathedral': (0.34, [(0.029, 0.38), (0.061, 0.30), (0.113, 0.24)], 0.50),
        'ruins':     (0.26, [(0.023, 0.34), (0.053, 0.26)], 0.40),
        'wood_cabin': (0.16, [(0.011, 0.28), (0.023, 0.20)], 0.22),
        'outdoor':   (0.08, [(0.019, 0.16)], 0.12),
    }
    if not preset or preset == 'none' or preset not in presets:
        return L, R
    wet, taps, fb = presets[preset]
    n = len(L)
    wL, wR = [0.0] * n, [0.0] * n
    for ti, (dt, gain) in enumerate(taps):
        dL = int(dt * SR)
        dR = int((dt * 1.07 + 0.004 * (ti + 1)) * SR)
        for i in range(dL, n):
            wL[i] += (L[i - dL] * 0.7 + R[i - dL] * 0.3) * gain
        for i in range(dR, n):
            wR[i] += (R[i - dR] * 0.7 + L[i - dR] * 0.3) * gain
    dry = 1.0 - wet * 0.35
    return [L[i] * dry + wL[i] * wet for i in range(n)], [R[i] * dry + wR[i] * wet for i in range(n)]


def _compute_vo_duck_curve(voL, voR, n, duck_db=-7.5):
    """Compute smooth 20ms-block sidechain ducking multiplier curve from voiceover loudness."""
    min_gain = 10.0 ** (duck_db / 20.0)
    block = int(SR * 0.02)
    env = 0.0
    gains = [1.0] * n
    m = min(n, len(voL))
    for b0 in range(0, m, block):
        b1 = min(m, b0 + block)
        acc = 0.0
        for i in range(b0, b1):
            v = 0.5 * (abs(voL[i]) + abs(voR[i]))
            acc += v * v
        rms = math.sqrt(acc / max(1, b1 - b0))
        active = 1.0 if rms > 0.025 else 0.0
        # Fast attack, smooth release
        coeff = 0.55 if active > env else 0.14
        env += (active - env) * coeff
        g = 1.0 - env * (1.0 - min_gain)
        for i in range(b0, b1):
            gains[i] = g
    return gains


def _apply_whisper_echo(voL, voR, windows):
    """Apply delicate ethereal stereo echo ONLY on specified whispered dialogue windows."""
    if not windows:
        return voL, voR
    n = len(voL)
    outL = list(voL)
    outR = list(voR)
    d1, d2 = int(0.19 * SR), int(0.31 * SR)
    for win in windows:
        if not isinstance(win, (list, tuple)) or len(win) < 2:
            continue
        i0 = max(0, int(float(win[0]) * SR))
        i1 = min(n, int(float(win[1]) * SR))
        for i in range(i0, i1):
            if i + d1 < n:
                outL[i + d1] += voL[i] * 0.28
                outR[i + d1] += voR[i] * 0.18
            if i + d2 < n:
                outL[i + d2] += voL[i] * 0.12
                outR[i + d2] += voR[i] * 0.24
    return outL, outR


def _apply_silence_drops(L, R, windows):
    """Apply dramatic Dead Silence Drops (fast 40ms fade-out/in) across climax silence windows."""
    if not windows:
        return
    n = len(L)
    ramp = int(SR * 0.04)
    for win in windows:
        if not isinstance(win, (list, tuple)) or len(win) < 2:
            continue
        i0 = max(0, int(float(win[0]) * SR))
        i1 = min(n, int(float(win[1]) * SR))
        for i in range(max(0, i0 - ramp), min(n, i1 + ramp)):
            if i < i0:
                k = (i0 - i) / max(1, ramp)
            elif i > i1:
                k = (i - i1) / max(1, ramp)
            else:
                k = 0.0
            L[i] *= k
            R[i] *= k


def mux_spatial_audio(
    video_path, dur, work_dir,
    sfx_events=None, ambient='none', ambient_vol=0.18,
    voice_path=None, voice_vol=1.0,
    reverb='cathedral', audio_dir=None,
    silence_windows=None, whisper_echo_windows=None, felt_piano_windows=None,
):
    """Build full 44.1 kHz Stereo Spatial Cinema Audio mix and mux cleanly onto `video_path`."""
    has_proc = bool(sfx_events) or (ambient and ambient != 'none') or bool(felt_piano_windows)
    has_ext = bool(voice_path) and Path(voice_path).exists()
    if not has_proc and not has_ext:
        return False

    n = max(1, int(SR * dur))
    # 1. Stereo decorrelated ambience bed
    amb_mono = base_sfx._synth_ambient(ambient, dur, vol=ambient_vol)
    ambL = list(amb_mono)
    shift = int(SR * 0.017)
    ambR = amb_mono[shift:] + amb_mono[:shift] if len(amb_mono) > shift else list(amb_mono)

    # 2. Delicate felt piano in emotional beats
    pL, pR = _synth_felt_piano(dur, felt_piano_windows, vol=0.16)

    # 3. Hybrid SFX events (checks audio_dir override first, then procedural DSP fallback + stereo panning!)
    sfxL = [0.0] * n
    sfxR = [0.0] * n
    ext_cache = {}
    for idx, ev in enumerate(sfx_events or []):
        t = float(ev.get('t', 0.0))
        kind = str(ev.get('kind', 'pop'))
        vol = float(ev.get('vol', 0.65))
        pan = _clamp(float(ev.get('pan', 0.0)), -1.0, 1.0)
        start = int(t * SR)
        if start >= n or start < -SR:
            continue
        gL = math.cos((pan + 1.0) * math.pi * 0.25)
        gR = math.sin((pan + 1.0) * math.pi * 0.25)
        ov = _find_override_file(audio_dir, kind)
        if ov:
            key = str(ov)
            if key not in ext_cache:
                ext_cache[key] = _load_external_stereo(ov)
            eL, eR = ext_cache[key]
            for j in range(len(eL)):
                pos = start + j
                if 0 <= pos < n:
                    sfxL[pos] += eL[j] * vol * gL
                    sfxR[pos] += eR[j] * vol * gR
        else:
            mono = base_sfx._synth_sfx(kind, dur=ev.get('dur'), seed=200 + idx)
            for j, smp in enumerate(mono):
                pos = start + j
                if 0 <= pos < n:
                    sfxL[pos] += smp * vol * gL
                    sfxR[pos] += smp * vol * gR

    # 4. Write dry bed -> apply native C-speed ffmpeg stereo room reverb (100x faster for 90-130s videos!)
    bedL = [ambL[i] + pL[i] + sfxL[i] for i in range(n)]
    bedR = [ambR[i] + pR[i] + sfxR[i] for i in range(n)]
    uid = f'{os.getpid()}_{uuid.uuid4().hex[:6]}'
    rev_chain = _reverb_filter_chain(reverb)
    if rev_chain:
        dry_wav = Path(work_dir) / f'_spatial_dry_{uid}.wav'
        wet_wav = Path(work_dir) / f'_spatial_wet_{uid}.wav'
        dry_wav.parent.mkdir(parents=True, exist_ok=True)
        dpcm = bytearray(n * 4)
        for i in range(n):
            struct.pack_into('<hh', dpcm, i * 4, int(_clamp(bedL[i]) * 32767), int(_clamp(bedR[i]) * 32767))
        with wave.open(str(dry_wav), 'wb') as wf:
            wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(bytes(dpcm))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(dry_wav), '-af', rev_chain, '-t', f'{dur:.3f}', str(wet_wav)], check=True)
        bedL, bedR = _load_external_stereo(wet_wav)
        if len(bedL) < n:
            bedL.extend([0.0] * (n - len(bedL))); bedR.extend([0.0] * (n - len(bedR)))
        else:
            bedL, bedR = bedL[:n], bedR[:n]
        dry_wav.unlink(missing_ok=True); wet_wav.unlink(missing_ok=True)

    # 5. Load external VO + apply whisper echo + sidechain-duck bed beneath VO
    voL = [0.0] * n
    voR = [0.0] * n
    if has_ext:
        rawL, rawR = _load_external_stereo(voice_path)
        m = min(n, len(rawL))
        for i in range(m):
            voL[i] = rawL[i] * voice_vol
            voR[i] = rawR[i] * voice_vol
        voL, voR = _apply_whisper_echo(voL, voR, whisper_echo_windows)
        duck = _compute_vo_duck_curve(voL, voR, n, duck_db=-8.0)
        for i in range(n):
            bedL[i] *= duck[i]
            bedR[i] *= duck[i]

    # 6. Apply Dead Silence Drops across climax silence windows (ducks bed completely!)
    _apply_silence_drops(bedL, bedR, silence_windows)

    # 7. Final stereo sum + soft peak limiter -> 16-bit Stereo WAV
    outL = [bedL[i] + voL[i] for i in range(n)]
    outR = [bedR[i] + voR[i] for i in range(n)]
    peak = max(max((abs(x) for x in outL), default=0.0), max((abs(x) for x in outR), default=0.0))
    gain = 0.92 / peak if peak > 0.92 else 1.0

    pcm = bytearray(n * 4)
    for i in range(n):
        struct.pack_into('<hh', pcm, i * 4, int(_clamp(outL[i] * gain) * 32767), int(_clamp(outR[i] * gain) * 32767))

    wav_path = Path(work_dir) / f'_spatial_mix_{uid}.wav'
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(wav_path), 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(pcm))

    video_path = Path(video_path)
    tmp_out = video_path.with_name(f'{video_path.stem}._spmux_{uid}.mp4')
    cmd = [
        'ffmpeg', '-v', 'error', '-y',
        '-i', str(video_path), '-i', str(wav_path),
        '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(tmp_out),
    ]
    try:
        subprocess.run(cmd, check=True)
        if not tmp_out.exists() or tmp_out.stat().st_size == 0:
            raise RuntimeError(f'ffmpeg spatial audio mux produced empty output: {tmp_out}')
        tmp_out.replace(video_path)
    except Exception:
        if tmp_out.exists():
            tmp_out.unlink(missing_ok=True)
        raise
    return True
