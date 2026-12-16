#!/usr/bin/env python3
"""Banco de testes do decodificador.

  1. Gravações reais: taxa de erro (CER) por transmissão contra o gabarito.
  2. QRP sintético: CER x SNR (SNR medido em 2500 Hz, como é costume no radioamadorismo).
  3. Só ruído (real e sintético): letras falsas — tem de ser zero.

Uso: python testes/banco.py [--rapido]
"""
import os
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, RAIZ)
from garimpo.simples import DecodificadorSimples  # noqa: E402
from garimpo.morse import envelope_cw  # noqa: E402

GRAV = os.path.join(RAIZ, 'gravacoes_reais')

# Gabarito: só os trechos com leitura confiável (as transmissões QRP vão à parte, em QRP_REAL)
GABARITO = [
    ('gravacao_20261121_152923.wav', 612, 43.6, 53.8, 'CQ TEST SA PR2KY'),
    ('gravacao_20261121_152923.wav', 612, 61.0, 72.2, 'CQ TEST SA PR2KY'),
    ('gravacao_20261121_152923.wav', 612, 80.1, 90.3, 'CQ TEST SA PR2KY'),
    ('gravacao_20261121_153611.wav', 582, 20.5, 30.8, 'CQ TEST SA PR2KY'),
    ('gravacao_20261121_153611.wav', 582, 39.0, 49.2, 'CQ TEST SA PR2KY'),
    ('gravacao_20261121_153238.wav', 601, 83.6, 89.2, 'TEST PR2MM'),
    ('gravacao_20261121_153238.wav', 601, 92.8, 98.5, 'TEST PR2MM'),
    ('gravacao_20261121_153238.wav', 601, 0.0, 31.3, 'PY2PLL 5NN 15 R TU 5NN 15'),
    ('gravacao_20261121_160800.wav', 582, 29.8, 38.4, 'PP5AX PP5AX'),
]
# Trechos fracos (QRP): sem gabarito seguro; medimos quanto texto plausível sai
QRP_REAL = [
    ('gravacao_20261121_160800.wav', 619, 15.4, 29.6),
    ('gravacao_20261121_160800.wav', 619, 40.6, 50.6),
    ('gravacao_20261121_160800.wav', 619, 54.8, 64.8),
    ('gravacao_20261121_153238.wav', 601, 59.0, 73.5),
    ('gravacao_20261121_153238.wav', 632, 100.8, 104.8),
]
# Trechos só com ruído (nenhuma estação)
OCIOSOS = [
    ('gravacao_20261121_152923.wav', 612, 0.0, 26.0),
    ('gravacao_20261121_152738.wav', 590, 28.0, 49.0),
    ('gravacao_20261121_160800.wav', 619, 66.0, 70.5),
]


def le_wav(nome):
    fs, x = wavfile.read(os.path.join(GRAV, nome))
    x = x.astype(np.float32) / 32768
    return fs, (x.mean(1) if x.ndim > 1 else x)


def levenshtein(a, b):
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (ca != cb))
    return d[-1]


def cer(saida, ref):
    """Taxa de erro de caracteres, ignorando espaços (o espaçamento varia muito no CW real)."""
    s, r = saida.replace(' ', ''), ref.replace(' ', '')
    # o trecho pode trazer letras a mais nas bordas: usa o melhor alinhamento por substring
    if len(s) > len(r):
        melhor = min(levenshtein(s[i:i + len(r) + k], r)
                     for i in range(len(s) - len(r) + 1) for k in (-1, 0, 1) if i + len(r) + k <= len(s))
        extra = max(0, len(s) - len(r) - 3)   # letras sobrando além de uma margem pequena contam metade
        return (melhor + 0.5 * extra) / len(r)
    return levenshtein(s, r) / len(r)


def decodifica(x, fs, centro, largura=100, inclinacao='normal', afc=True, squelch=0.0, ajuste=None):
    """Roda como no programa (blocos de 50 ms). Devolve [(tempo_s, caractere)]."""
    saida = []
    d = DecodificadorSimples(fs)
    d.ao_caractere = lambda c: saida.append((d.quadro_decodificador * 0.005, c))
    d.centro, d.largura, d.inclinacao, d.afc, d.squelch = centro, largura, inclinacao, afc, squelch
    if ajuste:
        ajuste(d)
    for i in range(0, len(x), fs // 20):
        d.processa(x[i:i + fs // 20])
    d.canal.encerra()
    return saida


def texto_entre(saida, a, b):
    return ' '.join(''.join(c for t, c in saida if a - 0.3 <= t <= b + 0.6).split())


# ------------------------------------------------------------------ testes
def teste_real(larguras=(100,), ajuste=None, mostrar=True):
    cache, cers = {}, []
    for arq, f, a, b, ref in GABARITO:
        fs, x = le_wav(arq)
        for larg in larguras:
            chave = (arq, f, larg)
            if chave not in cache:
                cache[chave] = decodifica(x, fs, f, larg, 'abrupta' if larg <= 50 else 'normal', ajuste=ajuste)
            t = texto_entre(cache[chave], a, b)
            c = cer(t, ref)
            cers.append(c)
            if mostrar:
                print(f'   {arq[9:24]} {a:5.1f}s B{larg:<4d} CER {c * 100:5.1f}% | {t}')
    return float(np.mean(cers))


def teste_qrp_real(largura=100, ajuste=None):
    cache = {}
    for arq, f, a, b in QRP_REAL:
        fs, x = le_wav(arq)
        if (arq, f) not in cache:
            cache[(arq, f)] = decodifica(x, fs, f, largura, ajuste=ajuste)
        print(f'   {arq[9:24]} {a:5.1f}-{b:5.1f}s {f}Hz | {texto_entre(cache[(arq, f)], a, b)}')


def teste_ruido(ajuste=None, larguras=(200, 100, 50)):
    total = 0
    fs = 48000
    rng = np.random.default_rng(11)
    g = sosfilt(butter(4, [330 / (fs / 2), 880 / (fs / 2)], 'band', output='sos'),
                rng.standard_normal(fs * 120)).astype(np.float32)
    fontes = [('sintético 120 s', fs, g * 0.1), ('sintético saturado 120 s', fs, np.clip(g * 20, -1, 1)),
              ('branco 60 s', fs, (0.05 * rng.standard_normal(fs * 60)).astype(np.float32))]
    for arq, f, a, b in OCIOSOS:
        fsr, x = le_wav(arq)
        fontes.append((f'{arq[9:24]} {a:.0f}-{b:.0f}s', fsr, x[int(a * fsr):int(b * fsr)]))
    linha = []
    for nome, fsr, x in fontes:
        n = 0
        for larg in larguras:
            n += len(''.join(c for _, c in decodifica(x, fsr, 612, larg, 'abrupta' if larg <= 50 else 'normal',
                                                      ajuste=ajuste)).replace(' ', ''))
        linha.append(f'{nome}: {n}')
        total += n
    print('   letras falsas — ' + ' | '.join(linha))
    return total


def gera_qrp(snr_db, wpm, fs=8000, seg=None, semente=0, msg='CQ TEST PY2ABC PY2ABC K'):
    """CW + ruído branco. SNR = potência do tom ÷ potência do ruído em 2500 Hz."""
    rng = np.random.default_rng(semente)
    e = envelope_cw(msg, wpm, fs, jitter=0.07, rng=rng)
    e = np.concatenate([np.zeros(fs), e, np.zeros(fs // 2)])
    n = len(e)
    t = np.arange(n) / fs
    f0 = 600 + 3 * np.sin(2 * np.pi * t / 20)
    tom = np.sqrt(2) * e * np.sin(2 * np.pi * np.cumsum(f0) / fs)      # potência 1 quando ligado
    ruido_2500 = 10 ** (-snr_db / 10)
    sigma = np.sqrt(ruido_2500 * (fs / 2) / 2500)
    x = 0.05 * (tom + sigma * rng.standard_normal(n))
    return x.astype(np.float32), fs, msg


def teste_qrp(snrs=(-12, -10, -8, -6, -4, -2, 0), wpms=(18, 25), larguras=(100, 50), ajuste=None, repet=2):
    res = {}
    for larg in larguras:
        linha = []
        for snr in snrs:
            cs = []
            for wpm in wpms:
                for r in range(repet):
                    x, fs, msg = gera_qrp(snr, wpm, semente=100 * r + wpm)
                    s = decodifica(x, fs, 600, larg, 'abrupta' if larg <= 50 else 'normal', ajuste=ajuste)
                    cs.append(min(1.0, cer(''.join(c for _, c in s), msg)))
            res[(larg, snr)] = float(np.mean(cs))
            linha.append(f'{snr:+d}dB:{res[(larg, snr)] * 100:3.0f}%')
        print(f'   B{larg:<4d} CER  ' + '  '.join(linha))
    return res


if __name__ == '__main__':
    print('== Gravações reais (gabarito)')
    m = teste_real((200, 100, 50))
    print(f'   CER médio: {m * 100:.1f}%')
    print('== QRP reais (sem gabarito)')
    teste_qrp_real()
    print('== QRP sintético (CER por SNR em 2500 Hz)')
    teste_qrp()
    print('== Só ruído')
    print(f'   total de letras falsas: {teste_ruido()}')
