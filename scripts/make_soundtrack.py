"""Generate the site's original 80s-style synth loop: assets/soundtrack.wav.

Everything is synthesized here from sine, saw and square waves, so the music
is original and has no copyright or licensing issues. Rebuild with:
    python scripts/make_soundtrack.py

Music: 96 BPM, A harmonic minor, 8 bars (Am - F - Dm - E, 2 bars each),
a filtered saw arpeggio in 16th notes, a pulsing octave bass, a soft pad
and a quiet hi-hat. The loop has no tail, so it repeats without a jump.
"""
import wave
from pathlib import Path

import numpy as np

SR = 22_050
BPM = 96
SIXTEENTH = 60 / BPM / 4
BARS = 8
OUT = Path(__file__).resolve().parent.parent / "assets" / "soundtrack.wav"
rng = np.random.default_rng(85)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def saw(f, t):
    return 2 * ((t * f) % 1.0) - 1


def square(f, t):
    return np.sign(np.sin(2 * np.pi * f * t))


def lowpass(x, cutoff):
    """One-pole low-pass filter; `cutoff` may be an array (filter sweep)."""
    a = 1 - np.exp(-2 * np.pi * np.broadcast_to(cutoff, x.shape) / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


# chord roots (MIDI) and chord tones as semitones above the root
CHORDS = [(57, [0, 3, 7]), (53, [0, 4, 7]), (50, [0, 3, 7]), (52, [0, 4, 7, 10])]  # Am F Dm E7
ARP = [0, 1, 2, 3, 2, 1, 0, 2, 1, 3, 2, 0, 1, 2, 3, 1]  # index into chord tones (+octave wrap)

n_total = int(round(BARS * 16 * SIXTEENTH * SR))
mix = np.zeros(n_total)
step_len = int(round(SIXTEENTH * SR))

for bar in range(BARS):
    root, tones = CHORDS[bar // 2]
    for s in range(16):
        start = (bar * 16 + s) * step_len
        # --- arpeggio: filtered saw with a fast decay
        idx = ARP[s]
        semis = tones[idx % len(tones)] + 12 * (idx // len(tones)) + 12
        t = np.arange(step_len) / SR
        env = np.exp(-t * 9)
        note = saw(hz(root + semis), t) * env
        mix[start:start + step_len] += 0.20 * lowpass(note, 900 + 2600 * env)
        # --- bass: octave pulse on every 8th note
        if s % 2 == 0:
            bl = step_len * 2
            tb = np.arange(bl) / SR
            octave = 0 if s % 4 == 0 else 12
            b = square(hz(root - 24 + octave), tb) * np.exp(-tb * 6)
            seg = slice(start, min(start + bl, n_total))
            mix[seg] += 0.16 * lowpass(b, 500)[: seg.stop - seg.start]
        # --- hi-hat: short noise burst on off-beat 8ths
        if s % 4 == 2:
            hl = int(0.03 * SR)
            h = rng.standard_normal(hl) * np.exp(-np.arange(hl) / SR * 120)
            h = h - lowpass(h, 6000)  # keep only the bright part
            mix[start:start + hl] += 0.05 * h

# --- pad: two detuned saws per chord tone, slow swell, 2 bars per chord
chord_len = 32 * step_len
for c, (root, tones) in enumerate(CHORDS):
    t = np.arange(chord_len) / SR
    swell = np.minimum(t / 1.2, 1) * np.minimum((t[-1] - t) / 0.4 + 0.02, 1)
    pad = sum(saw(hz(root + x) * d, t) for x in tones[:3] for d in (0.997, 1.003))
    mix[c * chord_len:(c + 1) * chord_len] += 0.045 * lowpass(pad * swell, 700)

mix = mix / np.max(np.abs(mix)) * 0.55  # leave headroom; the site's default volume is the browser's
pcm = (mix * 32767).astype("<i2")
OUT.parent.mkdir(exist_ok=True)
with wave.open(str(OUT), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"wrote {OUT} ({len(pcm) / SR:.1f} s, {OUT.stat().st_size:,} bytes)")
