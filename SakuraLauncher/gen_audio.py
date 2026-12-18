"""Генерация звуков и музыки для лаунчера (всё оригинальное, без авторских прав). Нужен numpy."""
import wave, random
import numpy as np
SR = 22050
def save(name, x, peak=0.85):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(f"assets/{name}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def t_(d): return np.arange(int(SR * d)) / SR
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def pluck(f, d, amp=1.0, dec=3.0):
    t = t_(d); e = np.exp(-t * dec) * np.minimum(1, t / 0.004)
    return amp * e * (np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 5) + .2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 9))
def pad(f, d, amp=.1):
    t = t_(d); e = np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 1.5)
    trem = 1 + .15 * np.sin(2 * np.pi * .35 * t)
    return amp * e * trem * (np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * f * 1.004 * t) * .6 + .25 * np.sin(4 * np.pi * f * t))

# --- эффекты
t = t_(.09); click = (np.sin(2 * np.pi * 950 * t) * np.exp(-t * 55) * .7 + np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 80) * .35)
save("click", click)
t = t_(.04); save("hover", np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 110) * .5)
ok = np.zeros(int(SR * .9))
for i, m in enumerate((81, 84, 88)):
    p = pluck(mtof(m), .6, .8, 5); s = int(i * .09 * SR); ok[s:s + len(p)] += p[:len(ok) - s]
save("success", ok)

# --- музыка: 2 трека
def make_music(name, seed, bpm, root, scale, prog, bars, mel_p, note_len, echoes, pad_amp):
    random.seed(seed); beat = 60 / bpm; L = int(SR * beat * 4 * bars); tail = int(SR * 3)
    buf = np.zeros(L + tail)
    def put(x, at):
        s_ = int(at * SR); e_ = min(len(buf), s_ + len(x))
        if s_ < len(buf): buf[s_:e_] += x[:e_ - s_]
    for b in range(bars):
        for m in prog[b % len(prog)]: put(pad(mtof(m), beat * 4 + 1.2, pad_amp), b * beat * 4)
    notes = [root + 12 * o + s_ for o in range(0, 3) for s_ in scale]; idx = len(notes) // 2
    for b in range(bars * 8):
        if random.random() < mel_p:
            idx = max(0, min(len(notes) - 1, idx + random.choice([-2, -1, -1, 0, 1, 1, 2])))
            put(pluck(mtof(notes[idx]), note_len, .5 if b % 2 == 0 else .38, 2.4), b * beat / 2)
        if random.random() < .1: put(pluck(mtof(notes[min(len(notes) - 1, idx + 5)] + 12), 1.5, .13, 4), b * beat / 2 + .25)
    for d, g in echoes:
        k = int(d * SR); buf[k:] += buf[:-k] * g
    buf[:tail] += buf[L:L + tail]; m = buf[:L].copy()
    fade = int(SR * .05); m[:fade] *= np.linspace(0, 1, fade); m[-fade:] *= np.linspace(1, 0, fade)
    save(name, m, .7)

make_music("music1", 11, 72, 57, [0, 2, 3, 7, 8], [(45, 52, 57), (45, 52, 57), (41, 48, 53), (41, 48, 53), (48, 55, 60), (48, 55, 60), (40, 47, 52), (45, 52, 57)], 16, .68, 2.0, ((.375, .38), (.75, .2), (1.125, .1)), .11)
make_music("music2", 23, 58, 50, [0, 3, 5, 7, 10], [(38, 45, 50), (34, 41, 46), (41, 48, 53), (36, 43, 48)], 12, .5, 2.8, ((.52, .42), (1.03, .25), (1.55, .14)), .13)
print("audio ok")
