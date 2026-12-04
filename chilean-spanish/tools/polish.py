import numpy as np, scipy.io.wavfile as wf, scipy.signal as sg, noisereduce as nr, glob, os
SR = 24000
def cut_tail(w, gap=0.9):
    fr = int(0.05 * SR); e = np.array([np.sqrt((w[i:i+fr] ** 2).mean()) for i in range(0, len(w) - fr, fr)]); thr = 0.04 * e.max()
    sil = e < thr; need = int(gap / 0.05); i = 0; spoke = 0
    while i < len(e):
        if not sil[i]: spoke += 1; i += 1; continue
        j = i
        while j < len(e) and sil[j]: j += 1
        if spoke >= 8 and (j - i) >= need and j < len(e): return w[: (i + 3) * fr]   # drop everything after the first long silence
        i = j
    return w
def polish(w):
    w = cut_tail(w)
    env = np.abs(w); idx = np.where(env > 0.02 * env.max())[0]; w = w[max(idx[0] - 1200, 0): idx[-1] + 2400]
    b, a = sg.butter(4, 10000 / (SR / 2)); w = sg.filtfilt(b, a, w)
    w = nr.reduce_noise(y=w, sr=SR, stationary=False, prop_decrease=0.5)
    n = int(0.02 * SR); w[:n] *= np.linspace(0, 1, n); n = int(0.1 * SR); w[-n:] *= np.linspace(1, 0, n)
    rms = np.sqrt((w ** 2).mean()) + 1e-9; return (np.tanh(w * (0.09 / rms) * 1.2) * 0.9).astype(np.float32)
os.makedirs("xs4", exist_ok=True)
for k in "abe":
    for j in (0, 1):
        raw = wf.read(f"xs3/{k}2-{j}.wav")[1].astype(np.float32) / 32768
        o = polish(raw.copy()); wf.write(f"xs4/{k}-{j}.wav", SR, (np.clip(o, -1, 1) * 32767).astype(np.int16))
        fr = int(0.1 * SR); e = [np.sqrt((o[i:i+fr] ** 2).mean()) for i in range(0, len(o) - fr, fr)]; mx = max(e)
        print(k, j, round(len(raw)/SR,1), "->", round(len(o)/SR,1), "s |" + "".join("#" if v > .25*mx else ("+" if v > .08*mx else ".") for v in e) + "|")
