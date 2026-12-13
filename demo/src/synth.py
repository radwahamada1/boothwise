"""Original soundtrack and sound effects for the Boothwise demo, made from scratch (no samples).
Usage: py -3.12 synth.py cues.json out.wav"""
import json, sys, wave
import numpy as np

SR = 44100
CUES = json.load(open(sys.argv[1], encoding="utf-8"))
META = {c["k"]: c["t"] for c in CUES if c["k"].startswith("_")}
DUR, END = META.get("_dur", 36.0), META.get("_end", 31.6)
N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)


def tt(d): return np.arange(int(SR * d)) / SR
def env(d, a=.005, k=8.0):
    t = tt(d); return np.minimum(1, t / a) * np.exp(-k * t)
def note(f): return 440 * 2 ** ((f - 69) / 12)
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def put(sig, t0, g=1.0, pan=0.0):
    i = int(t0 * SR); n = min(len(sig), N - i)
    if n <= 0 or i < 0: return
    L[i:i + n] += sig[:n] * g * (1 - max(0, pan)); R[i:i + n] += sig[:n] * g * (1 + min(0, pan))
def bell(f, d=.8, k=5):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-3 * t) + .2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-6 * t)) * env(d, .002, k)
def sweep(f0, f1, d, shape=np.sin):
    t = tt(d); ph = 2 * np.pi * np.cumsum(np.geomspace(f0, f1, len(t))) / SR; return shape(ph)
def mx(*xs):
    out = np.zeros(max(len(x) for x in xs))
    for x in xs: out[:len(x)] += x
    return out
noise = lambda d: rng.standard_normal(int(SR * d))

# ---------- drums and instruments ----------
def kick(g=1): return sweep(130, 42, .35) * env(.35, .001, 9) * g
def snare(): return band(noise(.22), 900, 7000) * env(.22, .001, 18) * .5 + np.sin(2 * np.pi * 190 * tt(.22)) * env(.22, .001, 25) * .4
def hat(): return band(noise(.05), 7000, 16000) * env(.05, .001, 70)
def pluck(f, d=.45, k=7):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .25 * np.sin(6 * np.pi * f * t)) * env(d, .003, k)
def pad(fs, d):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * dt * t + h) / (h + 1) for f in fs for h in range(3) for dt in (1, 1.004))
    a = np.minimum(1, t / .4) * np.minimum(1, (d - t) / .5); return x * a / len(fs)

# ---------- music ----------
BEAT = .5
CH = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]   # Am F C G
# intro: drone and quiet clock until the zoom
put(pad([note(45), note(52)], 4.4) * .5, 0, .5)
for i in range(9): put(hat(), i * .5, .12, .3)
# main groove 4.4 - END
t0 = 4.4
for bar in range(60):
    b = t0 + bar * 2
    if b >= END: break
    root, chord = CH[bar % 4]
    put(pad([note(n) for n in chord], 2.05), b, .22)
    for s in range(4):
        tb = b + s * BEAT
        if tb >= END: continue
        put(kick(), tb, .55)
        if s in (1, 3) and bar > 0: put(snare(), tb, .32)
        put(hat(), tb + .25, .18, .35)
    for e in range(8):
        te = b + e * .25
        if te < END: put(pluck(note(root - 12), .3, 9), te, .28 if e % 2 == 0 else .18)
    if b >= 8.8:  # arpeggio enters with the company scan
        for q in range(16):
            tq = b + q * .125
            if tq < END: put(pluck(note(chord[q % 3] + 12 + (12 if q % 8 > 5 else 0)), .2, 18), tq, .07, -.4 if q % 2 else .4)
# ending: lift to C major and let it ring
put(pad([note(n) for n in (48, 55, 60, 64, 67)], DUR - END - .45) * 1.4, END + .45, .4)
for f in (60, 64, 67, 72): put(bell(note(f + 12), 3, 1.6), END + .45, .1)

# ---------- sound effects ----------
def sfx(k):
    if k == "boom": return (sweep(110, 32, 1.3) * env(1.3, .001, 3) + band(noise(1.3), 40, 900) * env(1.3, .001, 9) * .6) * 1.1
    if k == "boom2": return sfx("boom") * .7
    if k == "riser":
        d = 1.1; t = tt(d); return (band(noise(d), 1500, 9000) * (t / d) ** 2 * .5 + sweep(220, 1400, d) * (t / d) ** 2 * .25)
    if k == "whoosh":
        d = .5; t = tt(d); x = band(noise(d), 400, 5000); return x * np.sin(np.pi * t / d) ** 2 * .6
    if k == "click": return np.sin(2 * np.pi * 3200 * tt(.03)) * env(.03, .0005, 160) * .6 + np.pad(band(noise(.01), 2000, 9000), (0, int(SR * .03) - int(SR * .01))) * .3
    if k == "key": return band(noise(.025), 2500, 9000) * env(.025, .0005, 200) * .35
    if k == "pop": return sweep(520, 980, .09) * env(.09, .002, 30) * .6
    if k == "send": return sweep(500, 1700, .18) * env(.18, .002, 12) * .5
    if k == "tick": return np.sin(2 * np.pi * 2100 * tt(.02)) * env(.02, .0005, 220) * .35
    if k == "zip": d = .28; t = tt(d); return band(noise(d), 1200, 6000) * np.sin(np.pi * t / d) * .35 + sweep(600, 1400, d) * env(d, .01, 6) * .15
    if k == "chime": return np.concatenate([bell(note(88), .12, 10), bell(note(93), .7, 5)]) * .45
    if k == "blip": return bell(note(84), .45, 7) * .4
    if k == "low": return sweep(300, 190, .3, lambda p: np.sign(np.sin(p)) * .4) * env(.3, .003, 9) * .45
    if k == "thud": return mx(sweep(160, 55, .4) * env(.4, .001, 10), band(noise(.08), 200, 3000) * env(.08, .001, 40) * .5) * .9
    if k == "ding": return bell(note(93), 1.4, 3) * .4
    if k == "ok": return np.concatenate([bell(note(79), .09, 14), bell(note(86), .45, 7)]) * .35
    if k == "check": return np.concatenate([bell(note(84), .1, 12), bell(note(88), .6, 6)]) * .45
    if k == "sparkle":
        out = np.zeros(int(SR * .9))
        for j, f in enumerate((96, 100, 103, 108, 105)):
            b = bell(note(f), .5, 8) * .18; i = int(j * .06 * SR); out[i:i + len(b)] += b[:len(out) - i]
        return out
    if k == "finale": return mx(sfx("boom") * .8, sweep(300, 900, .6) * env(.6, .01, 4) * .2)
    raise KeyError(k)

PAN = {"key": .2, "click": .1, "tick": -.2, "pop": .15}
for c in CUES:
    if c["k"].startswith("_"): continue
    put(sfx(c["k"]), c["t"], 1.0, PAN.get(c["k"], 0) * (1 if int(c["t"] * 10) % 2 else -1))

# ---------- master ----------
fade = np.ones(N); fl = int(SR * 1.2); fade[-fl:] = np.linspace(1, 0, fl)
st = np.stack([L, R], 1) * fade[:, None]
st = np.tanh(st * 1.3) / np.tanh(1.3)
st = st / np.abs(st).max() * .89
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[2], round(len(st) / SR, 2), "s")
