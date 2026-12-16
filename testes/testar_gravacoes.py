#!/usr/bin/env python3
"""Roda o decodificador em todas as gravações reais guardadas em gravacoes_reais/.

Para cada gravação: acha a frequência do sinal mais forte e decodifica com
larguras de 200, 100 e 50 Hz. Use para comparar versões do decodificador.

Uso: python testes/testar_gravacoes.py [pasta]
"""
import glob
import os
import sys

import numpy as np
from scipy.io import wavfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from garimpo.simples import DecodificadorSimples  # noqa: E402


def freq_principal(x, fs):
    n = min(len(x), fs * 60)
    F = np.abs(np.fft.rfft(x[:n] * np.hanning(n)))
    f = np.fft.rfftfreq(n, 1 / fs)
    m = (f > 250) & (f < 1500)
    return float(f[m][np.argmax(F[m])])


def decodifica(x, fs, centro, largura, inclinacao):
    txt = []
    d = DecodificadorSimples(fs, txt.append)
    d.centro, d.largura, d.inclinacao, d.afc = centro, largura, inclinacao, True
    for i in range(0, len(x), fs // 20):
        d.processa(x[i:i + fs // 20])
    d.canal.encerra()
    return ''.join(txt).strip(), d


def main():
    pasta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'gravacoes_reais')
    for arq in sorted(glob.glob(os.path.join(pasta, '*.wav'))):
        fs, x = wavfile.read(arq)
        x = x.astype(np.float32) / (np.iinfo(x.dtype).max if x.dtype.kind == 'i' else 1)
        if x.ndim > 1:
            x = x.mean(axis=1)
        sat = np.mean(np.abs(x) > 0.97) * 100
        f0 = freq_principal(x, fs)
        print(f'== {os.path.basename(arq)}  {len(x) / fs:.0f} s  sinal em {f0:.0f} Hz  saturação {sat:.0f}%')
        for larg, inc in ((200, 'normal'), (100, 'normal'), (50, 'abrupta')):
            t, d = decodifica(x, fs, f0, larg, inc)
            print(f'   {larg:4d} Hz  {d.wpm:3d} WPM | {t}')


if __name__ == '__main__':
    main()
