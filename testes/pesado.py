"""Teste de CW "pesado": manipulação com peso alto (marcas compridas, espaços curtos), rápido,
sinal forte, filtro de CW estreito do rádio e AGC/limitador, como no contest real (gravação 20261212)."""
import sys, os
import numpy as np
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from garimpo.morse import DECODIFICA
CODIFICA = {v: k for k, v in DECODIFICA.items() if len(v) == 1}
TEXTO = 'CQ TEST PY2CER PY2CER TEST 5NN 15 TU PY2CER TEST QRZ'


def gera(wpm=34, peso=0.6, snr_db=20, fs=8000, f0=600, texto=TEXTO, semente=0, radio=True, agc=True):
    rng = np.random.default_rng(semente)
    u = 1.2 / wpm
    seq = [(False, 1.0)]
    for i, pal in enumerate(texto.split(' ')):
        for j, ch in enumerate(pal):
            for k, e in enumerate(CODIFICA[ch]):
                seq.append((True, u * (1 if e == '.' else 3)))
                if k < len(CODIFICA[ch]) - 1:
                    seq.append((False, u))
            if j < len(pal) - 1:
                seq.append((False, 3 * u))
        seq.append((False, 7 * u))
    seq.append((False, 1.0))
    # peso: marcas ficam peso*u mais longas e os espaços peso*u mais curtos
    seq = [(m, d + peso * u if m else max(d - peso * u, 0.004)) for m, d in seq]
    tecla = np.concatenate([np.full(int(d * fs), 1.0 if m else 0.0) for m, d in seq])
    rampa = int(0.004 * fs)
    tecla = np.convolve(tecla, np.ones(rampa) / rampa, mode='same')
    t = np.arange(len(tecla)) / fs
    s = tecla * np.sin(2 * np.pi * f0 * t)
    ruido = rng.normal(0, 1, len(t))
    if radio:       # filtro de CW do rádio (500 Hz) aplicado ao ruído e ao sinal
        sos = butter(6, [f0 - 250, f0 + 250], 'bandpass', fs=fs, output='sos')
        ruido = sosfilt(sos, ruido)
        s = sosfilt(sos, s)
    ruido *= np.sqrt(np.mean(s[tecla > 0.5] ** 2) / np.mean(ruido ** 2)) / (10 ** (snr_db / 20))
    x = s + ruido
    if agc:         # AGC rápido / limitador: achata o topo em 0,4
        x = 0.4 * np.tanh(x / np.percentile(np.abs(x), 99) * 2.5)
    return x.astype(np.float32), fs


def cer(saida, ref):
    import difflib
    a, b = ' '.join(saida.split()), ref
    sm = difflib.SequenceMatcher(None, a, b)
    iguais = sum(m.size for m in sm.get_matching_blocks())
    return 1 - iguais / max(len(b), 1)


def decodifica(x, fs, largura=100, centro=600):
    from garimpo.simples import DecodificadorSimples
    out = []
    d = DecodificadorSimples(fs, out.append)
    d.centro, d.largura = centro, largura
    for k in range(0, len(x), fs // 50):
        d.processa(x[k:k + fs // 50])
    d.processa(np.zeros(fs, np.float32))
    d.canal.encerra()
    return ''.join(out)


def bateria(mostrar=True, larguras=(100, 200)):
    res = {}
    for wpm in (25, 34, 40):
        for peso in (0.0, 0.3, 0.6):
            for larg in larguras:
                cs = []
                for sem in range(2):
                    x, fs = gera(wpm, peso, semente=sem)
                    # o texto é repetido 2x: mede só a 2ª (a 1ª é para aprender a velocidade)
                    x2, _ = gera(wpm, peso, semente=sem + 10)
                    s = decodifica(np.concatenate([x, x2]), fs, larg)
                    cs.append(cer(s[len(s) // 2 - 5:], TEXTO))
                res[(wpm, peso, larg)] = float(np.mean(cs))
                if mostrar:
                    print(f'{wpm} WPM peso {peso:.1f} filtro {larg}: erro {np.mean(cs) * 100:5.1f}%  | {s[-70:]!r}')
    return res


if __name__ == '__main__':
    r = bateria()
    print('média', np.mean(list(r.values())) * 100)
