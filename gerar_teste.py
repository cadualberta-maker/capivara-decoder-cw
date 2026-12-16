"""Gera um WAV de teste com várias estações CW simultâneas e ruído.

Uso: python gerar_teste.py teste.wav [--segundos 60] [--ruido 0.3]
"""
import argparse

import numpy as np
from scipy.io import wavfile

from garimpo.morse import envelope_cw

ESTACOES = [
    # (freq áudio Hz, WPM, amplitude, mensagem)
    (600, 25, 1.00, 'CQ CQ DE PY2ABC PY2ABC K'),
    (870, 18, 0.60, 'CQ TEST PP5XYZ PP5XYZ TEST'),
    (1180, 32, 0.50, 'CQ CQ DE ZW8AA ZW8AA K'),
    (1650, 22, 0.25, 'CQ DX DE K1ABC K1ABC K'),
    (2270, 28, 0.40, 'TEST DL1ABC DL1ABC TEST'),
    (2700, 14, 0.30, 'CQ CQ CQ DE PY7ZZ PY7ZZ PY7ZZ PSE K'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('saida')
    ap.add_argument('--segundos', type=float, default=60)
    ap.add_argument('--ruido', type=float, default=0.3)
    ap.add_argument('--fs', type=int, default=12000)
    ap.add_argument('--semente', type=int, default=1)
    a = ap.parse_args()

    rng = np.random.default_rng(a.semente)
    n = int(a.segundos * a.fs)
    t = np.arange(n) / a.fs
    sinal = np.zeros(n)
    for f, wpm, amp, msg in ESTACOES:
        env = np.zeros(n)
        pos = int(rng.uniform(0, 3) * a.fs)
        while pos < n:
            e = envelope_cw(msg, wpm, a.fs, jitter=0.06, rng=rng)
            k = min(len(e), n - pos)
            env[pos:pos + k] = e[:k]
            pos += len(e) + int(rng.uniform(1.5, 4.0) * a.fs)
        drift = f + 3 * np.sin(2 * np.pi * t / 40)  # leve deriva de frequência
        fase = 2 * np.pi * np.cumsum(drift) / a.fs
        sinal += amp * env * np.sin(fase + rng.uniform(0, 6.28))
    sinal += a.ruido * rng.standard_normal(n)
    sinal /= np.max(np.abs(sinal)) * 1.05
    wavfile.write(a.saida, a.fs, (sinal * 32767).astype(np.int16))
    print(f'Gerado {a.saida}: {a.segundos:.0f} s, {len(ESTACOES)} estações')


if __name__ == '__main__':
    main()
