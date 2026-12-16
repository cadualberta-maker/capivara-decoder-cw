"""Localiza transmissões CW numa gravação: início, fim, frequência e força."""
import numpy as np
from scipy.signal import stft


def segmentos(x, fs, fmin=400, fmax=900, lim_db=9.0, gap=1.2, min_dur=1.0):
    f, t, Z = stft(x, fs, nperseg=int(fs * 0.1), noverlap=int(fs * 0.1) - int(fs * 0.05))
    m = (f >= fmin) & (f <= fmax)
    P = 10 * np.log10(np.abs(Z[m]) ** 2 + 1e-20)
    base = np.median(P, axis=0)
    k = np.argmax(P, axis=0)
    pico = P[k, np.arange(P.shape[1])] - base
    fpk = f[m][k]
    ativo = pico > lim_db
    segs, ini, ult = [], None, None
    for i, a in enumerate(ativo):
        if a:
            if ini is None:
                ini = i
            ult = i
        elif ini is not None and t[i] - t[ult] > gap:
            segs.append((ini, ult))
            ini = None
    if ini is not None:
        segs.append((ini, ult))
    out = []
    for a, b in segs:
        if t[b] - t[a] < min_dur:
            continue
        sel = ativo[a:b + 1]
        fr = np.median(fpk[a:b + 1][sel])
        forca = np.percentile(pico[a:b + 1][sel], 75)
        out.append(dict(ini=float(t[a]) - 0.3, fim=float(t[b]) + 0.3, freq=float(fr), forca_db=float(forca)))
    return out
