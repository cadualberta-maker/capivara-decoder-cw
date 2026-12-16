"""Leitor "de laboratório" (offline, não-causal) para montar o gabarito das gravações.

Filtro de fase zero bem estreito na frequência exata, limiar de Otsu no envelope,
limpeza de faíscas e agrupamento das durações (pontos/traços/espaços) por k-means.
"""
import os
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from garimpo.morse import DECODIFICA  # noqa: E402

PASSO = 0.005


def freq_exata(x, fs, f0, raio=40):
    n = len(x)
    F = np.abs(np.fft.rfft(x * np.hanning(n)))
    f = np.fft.rfftfreq(n, 1 / fs)
    m = (f > f0 - raio) & (f < f0 + raio)
    return float(f[m][np.argmax(F[m])])


def envelope(x, fs, f0, largura=40):
    n = np.arange(len(x))
    z = x * np.exp(-2j * np.pi * f0 * n / fs)
    sos = butter(4, (largura / 2) / (fs / 2), output='sos')
    y = sosfiltfilt(sos, z.real) + 1j * sosfiltfilt(sos, z.imag)
    p = np.abs(y) ** 2
    k = int(fs * PASSO)
    m = len(p) // k
    return 10 * np.log10(p[:m * k].reshape(m, k).mean(1) + 1e-20)


def otsu(v):
    h, b = np.histogram(v, 120)
    c = (b[:-1] + b[1:]) / 2
    w = np.cumsum(h)
    mu = np.cumsum(h * c)
    tot = mu[-1]
    melhor, lim = -1, c[len(c) // 2]
    for i in range(1, len(c) - 1):
        w0, w1 = w[i], w[-1] - w[i]
        if w0 == 0 or w1 == 0:
            continue
        m0, m1 = mu[i] / w0, (tot - mu[i]) / w1
        s = w0 * w1 * (m0 - m1) ** 2
        if s > melhor:
            melhor, lim = s, c[i]
    return lim


def corridas(on, minimo=3):
    rs = []
    cur, n = bool(on[0]), 0
    for o in on:
        if bool(o) == cur:
            n += 1
        else:
            rs.append([cur, n])
            cur, n = bool(o), 1
    rs.append([cur, n])
    # funde faíscas curtas
    out = []
    for st, n in rs:
        if out and n < minimo:
            out[-1][1] += n
        elif out and out[-1][0] == st:
            out[-1][1] += n
        else:
            out.append([st, n])
    return out


def kmeans1d(v, k=2, it=30):
    v = np.asarray(v, float)
    c = np.percentile(v, np.linspace(10, 90, k))
    for _ in range(it):
        g = np.abs(v[:, None] - c[None]).argmin(1)
        c = np.array([v[g == j].mean() if np.any(g == j) else c[j] for j in range(k)])
    return np.sort(c)


def envelope_relativo(x, fs, f0, largura=50):
    """Mesma medida do decodificador: sinal no filtro ÷ ruído ao redor (dB), a cada 5 ms."""
    from garimpo.simples import DecodificadorSimples
    vs = []
    d = DecodificadorSimples(fs)
    d.centro, d.largura, d.inclinacao, d.squelch = f0, largura, 'abrupta', -99
    orig = d._quadro

    def q(v):
        vs.append(v)
        orig(v)
    d._quadro = q
    for i in range(0, len(x), fs // 20):
        d.processa(x[i:i + fs // 20])
    return np.array(vs)


def le(x, fs, f0, largura=40, relativo=True):
    f0 = freq_exata(x, fs, f0)
    v = envelope_relativo(x, fs, f0, largura) if relativo else envelope(x, fs, f0, largura)
    # suavização leve (10 ms) e limiar de Otsu, nunca abaixo de 6 dB acima do ruído
    v = np.convolve(v, np.ones(2) / 2, mode='same')
    lim = max(otsu(v), 6.0) if relativo else otsu(v)
    rs = corridas(v > lim)
    marcas = [n for st, n in rs if st]
    if len(marcas) < 4:
        return '', f0, 0, lim
    cp, ct = kmeans1d(marcas, 2)
    u = (ct - cp) / 2 if ct > 1.8 * cp else cp
    vies = cp - u
    txt, sim = '', ''
    for st, n in rs:
        if st:
            sim += '.' if abs(n - cp) < abs(n - ct) else '-'
        elif n >= 2 * u - vies:
            if sim:
                txt += DECODIFICA.get(sim, '*')
                sim = ''
            if n >= 5 * u - vies:
                txt += ' '
    if sim:
        txt += DECODIFICA.get(sim, '*')
    return ' '.join(txt.split()), f0, 1200 / (u * PASSO * 1000), lim


TRECHOS = {
    'gravacao_20261121_152738.wav': [(1.3, 6.6, 600), (11.5, 16.2, 590), (20.3, 26.5, 590)],
    'gravacao_20261121_152923.wav': [(26.6, 35.6, 612), (43.6, 53.8, 612), (61.0, 72.2, 612), (80.1, 90.3, 612)],
    'gravacao_20261121_153238.wav': [(0.0, 31.3, 600), (36.6, 44.0, 600), (50.1, 57.9, 600), (59.0, 73.5, 600),
                                     (74.8, 80.5, 600), (83.6, 89.2, 600), (92.8, 98.5, 600), (100.8, 104.8, 632)],
    'gravacao_20261121_153611.wav': [(4.3, 6.2, 605), (6.4, 12.3, 582), (20.5, 30.8, 582), (39.0, 49.2, 582)],
    'gravacao_20261121_160800.wav': [(4.3, 8.8, 620), (15.4, 29.6, 620), (29.8, 38.4, 582), (40.6, 50.6, 620),
                                     (50.8, 54.6, 620), (54.8, 64.8, 620)],
}
