"""Tabela Morse e gerador de sinais CW (usado nos testes)."""
import numpy as np

MORSE = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.',
    'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..',
    'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.',
    'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
    'Y': '-.--', 'Z': '--..',
    '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',
    '/': '-..-.', '?': '..--..', '.': '.-.-.-', ',': '--..--', '=': '-...-',
}
# Prosinais (sinais de procedimento) mais comuns
PROSINAIS = {'<AR>': '.-.-.', '<SK>': '...-.-', '<KN>': '-.--.', '<BK>': '-...-.-'}

DECODIFICA = {v: k for k, v in MORSE.items()}
DECODIFICA.update({v: k for k, v in PROSINAIS.items()})


def elementos(texto):
    """Converte texto em lista de (ligado, unidades)."""
    out = []
    palavras = texto.upper().split()
    for ip, palavra in enumerate(palavras):
        for ic, ch in enumerate(palavra):
            codigo = MORSE.get(ch)
            if codigo is None:
                continue
            for ie, s in enumerate(codigo):
                out.append((True, 1 if s == '.' else 3))
                if ie < len(codigo) - 1:
                    out.append((False, 1))
            if ic < len(palavra) - 1:
                out.append((False, 3))
        if ip < len(palavras) - 1:
            out.append((False, 7))
    return out


def envelope_cw(texto, wpm, fs, jitter=0.0, rng=None, subida_ms=5.0):
    """Envelope de manipulação (0..1) com bordas suavizadas."""
    rng = rng or np.random.default_rng()
    unidade = 1.2 / wpm  # segundos por ponto (padrão PARIS)
    partes = []
    for ligado, n in elementos(texto):
        dur = n * unidade * (1 + jitter * rng.standard_normal())
        k = max(1, int(round(dur * fs)))
        partes.append(np.full(k, 1.0 if ligado else 0.0))
    env = np.concatenate(partes) if partes else np.zeros(1)
    k = max(1, int(subida_ms / 1000 * fs))
    jan = np.hanning(2 * k + 1)
    return np.convolve(env, jan / jan.sum(), mode='same')
