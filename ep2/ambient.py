import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""dark winter ambient bed: low drone chord + wind noise + sub hits at given times. writes amb.wav (48k stereo)."""
import numpy as np, wave, sys, json
from scipy.signal import butter, sosfilt
sr = 48000; dur = float(sys.argv[1]); hits = json.loads(sys.argv[2]) if len(sys.argv) > 2 else []
n = int(sr * dur); t = np.arange(n) / sr
rng = np.random.default_rng(3)
def lp(x, f): return sosfilt(butter(2, f, 'lp', fs=sr, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'bp', fs=sr, output='sos'), x)
# drone: A1 + E2 + A2 + C3 (minor), slow detune & swell
out = np.zeros((n, 2))
for f, g in ((55, .5), (82.4, .35), (110, .25), (130.8, .12), (164.8, .06)):
    for ch, d in ((0, -0.15), (1, 0.15)):
        ph = 2 * np.pi * (f + d) * t + 0.3 * np.sin(2 * np.pi * 0.05 * t + f)
        out[:, ch] += g * (np.sin(ph) + 0.3 * np.sin(2 * ph))
swell = 0.75 + 0.25 * np.sin(2 * np.pi * t / 11.0)
out *= swell[:, None]
out = np.stack([lp(out[:, 0], 600), lp(out[:, 1], 600)], 1) * 0.35
# wind: band-passed noise with slow gusts
for ch in range(2):
    w = rng.standard_normal(n)
    gust = 0.5 + 0.5 * np.sin(2 * np.pi * (0.07 + ch * .013) * t + ch) ** 2
    out[:, ch] += bp(w, 300, 1400) * gust * 0.05 + lp(w, 200) * 0.06
# sub hits / whooshes at dramatic moments
for h in hits:
    i0 = int(h * sr)
    L = int(sr * 2.2)
    if i0 >= n: continue
    L = min(L, n - i0)
    tt = np.arange(L) / sr
    boom = np.sin(2 * np.pi * (48 - 18 * tt) * tt) * np.exp(-tt * 2.2) * 0.9
    wh = bp(rng.standard_normal(L), 400, 3000) * np.exp(-((tt - 0.25) / 0.18) ** 2) * 0.25
    out[i0:i0 + L, 0] += boom + wh; out[i0:i0 + L, 1] += boom + wh
# fade in/out
fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 2.0))
out *= fade[:, None]
out /= np.abs(out).max() + 1e-9
out *= 0.5
with wave.open('amb.wav', 'w') as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(sr)
    f.writeframes((out * 32767).astype(np.int16).tobytes())
