"""Reconhecimento e validação de indicativos de chamada."""
import re

# prefixo opcional (ex.: PY2/ ou /P), depois prefixo + número + sufixo
PADRAO = re.compile(
    r'^(?:[A-Z0-9]{1,4}/)?'
    r'(?P<pref>[A-Z]{1,2}|[A-Z][0-9]|[0-9][A-Z])'
    r'(?P<num>[0-9]{1,2})'
    r'(?P<suf>[A-Z]{1,4})'
    r'(?:/[A-Z0-9]{1,4})?$'
)

# palavras de QSO que podem parecer indicativos ou que nunca são
NAO_INDICATIVOS = {'5NN', 'TU', 'CQ', 'DE', 'TEST', 'QRZ', 'RST', 'UR', 'K', 'BK', 'R', 'GL', 'NR'}

# Blocos ITU do Brasil: PP–PY e ZV–ZZ
_BR = re.compile(r'^(P[P-Y]|Z[V-Z])[0-9]')

# regiões brasileiras pelo número do indicativo (orientação geral)
REGIOES_BR = {
    '1': 'ES/RJ', '2': 'SP', '3': 'RS', '4': 'MG', '5': 'PR/SC',
    '6': 'BA/SE', '7': 'AL/PB/PE/RN/CE/PI', '8': 'Norte/MA', '9': 'Centro-Oeste/DF/TO', '0': 'Ilhas',
}


def base(indicativo):
    """Parte principal do indicativo (sem /P, /QRP, PY2/...)."""
    partes = indicativo.split('/')
    return max(partes, key=len)


def eh_indicativo(palavra):
    if palavra in NAO_INDICATIVOS or '*' in palavra:
        return False
    m = PADRAO.match(palavra)
    if not m:
        return False
    # rejeita sufixos absurdos (todos iguais, ex.: EEEE, TTT – típicos de ruído)
    suf = m.group('suf')
    if len(suf) >= 3 and len(set(suf)) == 1:
        return False
    return True


def eh_brasileiro(indicativo):
    return bool(_BR.match(base(indicativo)))


def regiao_br(indicativo):
    b = base(indicativo)
    m = re.search(r'[0-9]', b)
    return REGIOES_BR.get(m.group(0), '') if (m and eh_brasileiro(indicativo)) else ''
