"""Synthesize the success fanfare and the failure trombone used by the Streamlit app.

    python scripts/make_sfx.py

Both sounds are generated from sine harmonics here, so the repository holds no third-party audio.
"""
import wave
from pathlib import Path

import numpy as np

RATE = 22050
OUT = Path(__file__).resolve().parents[1] / "assets"


def brass(freqs, seconds, brightness, harmonics=10):
    """Additive brass-like tone; freqs and brightness are per-sample arrays."""
    phase = 2 * np.pi * np.cumsum(freqs) / RATE
    tone = np.zeros_like(freqs)
    for n in range(1, harmonics + 1):
        tone += np.sin(n * phase) * brightness ** (n - 1) / n
    return tone


def envelope(length, attack=0.03, release=0.08):
    env = np.ones(length)
    a, r = int(attack * RATE), int(release * RATE)
    env[:a] = np.linspace(0, 1, a)
    env[-r:] = np.linspace(1, 0, r)
    return env


def note(freq, seconds, *, glide=0.0, vibrato=0.0, wah=False, bright=0.75):
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    freqs = freq * (1 + glide * t / seconds) * (1 + vibrato * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.25, 0, 1))
    if wah:
        brightness = 0.35 + 0.45 * np.sin(np.pi * np.clip(t / seconds, 0, 1)) ** 0.6
    else:
        brightness = np.minimum(bright, 0.35 + t / 0.04 * (bright - 0.35))
    return brass(freqs, seconds, brightness) * envelope(n)


def silence(seconds):
    return np.zeros(int(seconds * RATE))


def fanfare():
    g4, c5, e5, g5 = 392.0, 523.25, 659.25, 783.99
    parts = [note(g4, .11), silence(.025), note(c5, .11), silence(.025), note(e5, .11), silence(.025),
             note(g5, .2), silence(.03), note(e5, .1), silence(.02), note(g5, .65, vibrato=.006, bright=.8)]
    return np.concatenate(parts)


def sad_trombone():
    d4, cs4, c4, b3 = 293.66, 277.18, 261.63, 246.94
    parts = [note(d4, .42, glide=-.02, wah=True), silence(.06), note(cs4, .42, glide=-.02, wah=True), silence(.06),
             note(c4, .42, glide=-.02, wah=True), silence(.06),
             note(b3, 1.3, glide=-.03, vibrato=.025, wah=True)]
    return np.concatenate(parts)


def write(name, samples, peak=0.45):
    samples = samples / np.max(np.abs(samples)) * peak
    OUT.mkdir(exist_ok=True)
    with wave.open(str(OUT / name), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(RATE)
        audio.writeframes((samples * 32767).astype("<i2").tobytes())
    print(f"wrote assets/{name} ({len(samples) / RATE:.2f} s)")


if __name__ == "__main__":
    write("sfx-success.wav", fanfare())
    write("sfx-failure.wav", sad_trombone())
