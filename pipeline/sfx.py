"""Génère les effets sonores de la chaîne (souffles de transition, signature de l'ident).

Tout est synthétisé ici (aucun fichier tiers, donc aucun droit à gérer).
Sortie : remotion/public/sfx/*.wav (48 kHz, 24 bits, stéréo).
Usage : python3 pipeline/sfx.py
"""

import wave
from pathlib import Path

import numpy as np

RATE = 48000
OUT = Path(__file__).resolve().parent.parent / "remotion" / "public" / "sfx"
rng = np.random.default_rng(7)


def bandpass_sweep(x, f_start, f_peak, f_end, q=1.2):
    """Filtre passe-bande à variable d'état dont la fréquence balaie start -> peak -> end."""
    n = len(x)
    t = np.linspace(0, 1, n)
    f = np.where(t < 0.6, f_start + (f_peak - f_start) * (t / 0.6) ** 1.5, f_peak + (f_end - f_peak) * ((t - 0.6) / 0.4))
    g = 2 * np.sin(np.pi * f / RATE)
    low = band = 0.0
    y = np.empty(n)
    for i in range(n):
        high = x[i] - low - band / q
        band += g[i] * high
        low += g[i] * band
        y[i] = band
    return y


def envelope(n, attack=0.6, curve=2.0):
    t = np.linspace(0, 1, n)
    up = (t / attack) ** curve
    down = ((1 - t) / (1 - attack)) ** 1.4
    return np.where(t < attack, up, down)


def pan(mono, start=-0.6, end=0.6):
    p = np.linspace(start, end, len(mono))
    left = mono * np.cos((p + 1) * np.pi / 4)
    right = mono * np.sin((p + 1) * np.pi / 4)
    return np.stack([left, right], axis=1)


def reverb(stereo, seconds=1.2, mix=0.25):
    """Réverbération simple : convolution avec un bruit à décroissance exponentielle (stéréo décorrélée)."""
    n = int(seconds * RATE)
    decay = np.exp(-np.linspace(0, 7, n))
    out = np.zeros((len(stereo) + n - 1, 2))
    for ch in range(2):
        ir = rng.standard_normal(n) * decay
        ir /= np.sqrt((ir**2).sum())
        out[:, ch] = np.convolve(stereo[:, ch], ir)
    dry = np.zeros_like(out)
    dry[: len(stereo)] = stereo
    return dry * (1 - mix) + out * mix


def normalize(x, peak_db=-3.0):
    return x / np.max(np.abs(x)) * 10 ** (peak_db / 20)


def save(name, stereo):
    OUT.mkdir(parents=True, exist_ok=True)
    data = (np.clip(stereo, -1, 1) * (2**23 - 1)).astype("<i4")
    raw = b"".join(int(v).to_bytes(4, "little", signed=True)[:3] for v in data.reshape(-1))
    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(RATE)
        w.writeframes(raw)
    print(name, f"{len(stereo) / RATE:.2f} s")


def whoosh(seconds, f0, f1, f2, q):
    n = int(seconds * RATE)
    noise = rng.standard_normal(n)
    y = bandpass_sweep(noise, f0, f1, f2, q) * envelope(n)
    return pan(normalize(y), -0.5, 0.5)


def sine(freq, seconds, decay):
    t = np.arange(int(seconds * RATE)) / RATE
    return np.sin(2 * np.pi * freq * t) * np.exp(-t * decay)


def main():
    save("whoosh.wav", normalize(reverb(whoosh(0.85, 500, 2600, 900, 1.6), 0.8, 0.2), -6))

    deep = whoosh(1.5, 160, 1100, 300, 1.1)
    boom = sine(48, 1.5, 3.5) + 0.5 * sine(96, 1.5, 6)
    boom = np.concatenate([np.zeros(int(0.85 * RATE)), boom])[: len(deep)]
    deep = deep + 0.6 * np.stack([boom, boom], axis=1)
    save("whoosh-deep.wav", normalize(reverb(deep, 1.6, 0.3), -4))

    # Ident : montée scintillante (accord qui s'éclaircit) puis impact grave au moment du point du logo.
    n = int(3.0 * RATE)
    t = np.arange(n) / RATE
    rise = np.clip(t / 1.25, 0, 1) ** 2.5 * (t < 1.25)
    chord = sum(np.sin(2 * np.pi * f * t * (1 + 0.02 * t)) for f in (523.25, 659.25, 783.99, 1046.5)) / 4
    shimmer = chord * rise * 0.35 + bandpass_sweep(rng.standard_normal(n), 2000, 7000, 7000, 3) * rise * 0.4
    hit_t = np.clip(t - 1.25, 0, None)
    hit = (t >= 1.25) * (np.sin(2 * np.pi * 52 * hit_t) * np.exp(-hit_t * 2.8) + 0.25 * rng.standard_normal(n) * np.exp(-hit_t * 18))
    tail = (t >= 1.25) * chord * np.exp(-hit_t * 1.6) * 0.3
    ident = pan(normalize(shimmer + hit + tail), -0.2, 0.2)
    save("ident.wav", normalize(reverb(ident, 2.0, 0.35), -3))



def cartoon():
    """Bruitages du format dessin animé (prototype du 22/12/2026), synthétisés ici aussi."""
    def mono(x, p=0.0):
        return pan(normalize(x), p, p)

    def lowpass(x, a):
        y = np.empty_like(x)
        acc = 0.0
        for i, v in enumerate(x):
            acc += a * (v - acc)
            y[i] = acc
        return y

    # pop : bulle qui apparaît (sinus qui monte vite, très court)
    t = np.arange(int(0.12 * RATE)) / RATE
    pop = np.sin(2 * np.pi * (300 + 2600 * t / 0.12) * t) * np.exp(-t * 38)
    save("pop.wav", normalize(reverb(mono(pop), 0.3, 0.12), -8))
    # tick : petit clic sec de compteur
    t = np.arange(int(0.05 * RATE)) / RATE
    tick = (np.sin(2 * np.pi * 2400 * t) + 0.5 * rng.standard_normal(len(t))) * np.exp(-t * 160)
    save("tick.wav", normalize(mono(tick), -10))
    # click : interrupteur / poinçon de billet
    t = np.arange(int(0.08 * RATE)) / RATE
    click = (np.sin(2 * np.pi * 900 * t) * 0.6 + rng.standard_normal(len(t))) * np.exp(-t * 90)
    save("click.wav", normalize(reverb(mono(click), 0.25, 0.1), -9))
    # cash : clochette de caisse (deux partiels inharmoniques) + pièces
    t = np.arange(int(1.1 * RATE)) / RATE
    bell = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((2093, 1, 3.2), (2637, 0.6, 4), (5400, 0.3, 9)))
    coins = np.zeros(len(t))
    for k in range(7):
        st = int((0.18 + 0.05 * k + 0.02 * rng.random()) * RATE)
        n = int(0.06 * RATE)
        tt = np.arange(n) / RATE
        coins[st:st + n] += np.sin(2 * np.pi * (3500 + 1500 * rng.random()) * tt) * np.exp(-tt * 70) * 0.4
    save("cash.wav", normalize(reverb(mono(bell + coins, 0.1), 0.6, 0.18), -7))
    # rip : papier déchiré (bruit filtré, grain irrégulier)
    n = int(0.45 * RATE)
    grain = (rng.random(n) < 0.08) * rng.standard_normal(n) * 3 + rng.standard_normal(n) * 0.4
    rip = bandpass_sweep(grain, 1800, 3200, 2200, 1.5) * envelope(n, 0.15, 1.2)
    save("rip.wav", normalize(pan(normalize(rip), -0.4, 0.4), -8))
    # crowd : brouhaha de hall de cinéma (bruit rose grave, très doux), 3 s
    n = int(3.0 * RATE)
    murmur = lowpass(rng.standard_normal(n), 0.03) * (1 + 0.3 * np.sin(np.arange(n) / RATE * 2 * np.pi * 0.7))
    fade = np.minimum(1, np.minimum(np.arange(n) / (0.6 * RATE), (n - np.arange(n)) / (0.8 * RATE)))
    save("crowd.wav", normalize(pan(normalize(murmur * fade), -0.6, 0.6), -14))


if __name__ == "__main__":
    import sys
    cartoon() if "cartoon" in sys.argv else main()
