"""Período de teste (60 dias) e licença por indicativo.

A chave de licença é uma assinatura Ed25519 do texto "CAPIVARA1|<INDICATIVO>".
O programa só carrega a chave PÚBLICA; quem tem a chave privada (o autor) é o único
que consegue gerar chaves válidas. Ed25519 em Python puro (RFC 8032) para não
depender de bibliotecas extras.

A contagem do teste fica gravada em dois lugares (registro do Windows ou
~/.local/share no Linux, e a pasta de configuração), com um selo HMAC: apagar um
deles não zera o teste, editar a data invalida o selo, e voltar o relógio do
computador não devolve dias.
"""
import base64
import datetime as _dt
import hashlib
import hmac
import os
import re
import sys
from pathlib import Path

DIAS_TESTE = 60
PREFIXO = 'CAPIVARA1|'
# Chave pública do autor (32 bytes, hex). A privada NÃO fica no programa.
CHAVE_PUBLICA = '3a4c0fd6a96c236f86e8d25174171a86641750e144ee568c69184a4b5a4b2f8d'
_SELO = b'capivara-decoder-cw/teste/v1/9f3c51e2'

# ------------------------------------------------------------------ Ed25519 (RFC 8032)
_p = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493
_d = -121665 * pow(121666, _p - 2, _p) % _p
_I = pow(2, (_p - 1) // 4, _p)


def _inv(x):
    return pow(x, _p - 2, _p)


def _soma(P, Q):
    x1, y1, z1, t1 = P
    x2, y2, z2, t2 = Q
    a = (y1 - x1) * (y2 - x2) % _p
    b = (y1 + x1) * (y2 + x2) % _p
    c = t1 * 2 * _d * t2 % _p
    dd = z1 * 2 * z2 % _p
    e, f, g, h = b - a, dd - c, dd + c, b + a
    return (e * f % _p, g * h % _p, f * g % _p, e * h % _p)


def _mult(s, P):
    Q = (0, 1, 1, 0)
    while s > 0:
        if s & 1:
            Q = _soma(Q, P)
        P = _soma(P, P)
        s >>= 1
    return Q


def _igual(P, Q):
    x1, y1, z1, _ = P
    x2, y2, z2, _ = Q
    return (x1 * z2 - x2 * z1) % _p == 0 and (y1 * z2 - y2 * z1) % _p == 0


def _rec_x(y, sinal):
    if y >= _p:
        return None
    x2 = (y * y - 1) * _inv(_d * y * y + 1)
    if x2 == 0:
        return None if sinal else 0
    x = pow(x2, (_p + 3) // 8, _p)
    if (x * x - x2) % _p != 0:
        x = x * _I % _p
    if (x * x - x2) % _p != 0:
        return None
    if (x & 1) != sinal:
        x = _p - x
    return x


_gy = 4 * _inv(5) % _p
_G = (_rec_x(_gy, 0), _gy, 1, _rec_x(_gy, 0) * _gy % _p)


def _comprime(P):
    x, y, z, _ = P
    zi = _inv(z)
    x, y = x * zi % _p, y * zi % _p
    return int.to_bytes(y | ((x & 1) << 255), 32, 'little')


def _descomprime(s):
    if len(s) != 32:
        return None
    y = int.from_bytes(s, 'little')
    sinal = y >> 255
    y &= (1 << 255) - 1
    x = _rec_x(y, sinal)
    return None if x is None else (x, y, 1, x * y % _p)


def _h(m):
    return int.from_bytes(hashlib.sha512(m).digest(), 'little')


def _segredo(priv):
    h = hashlib.sha512(priv).digest()
    a = int.from_bytes(h[:32], 'little')
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def publica_de(priv):
    a, _ = _segredo(priv)
    return _comprime(_mult(a, _G))


def assina(priv, msg):
    a, prefixo = _segredo(priv)
    A = _comprime(_mult(a, _G))
    r = _h(prefixo + msg) % _L
    R = _comprime(_mult(r, _G))
    s = (r + _h(R + A + msg) * a) % _L
    return R + int.to_bytes(s, 32, 'little')


def verifica(pub, msg, assinatura):
    if len(pub) != 32 or len(assinatura) != 64:
        return False
    A = _descomprime(pub)
    R = _descomprime(assinatura[:32])
    if A is None or R is None:
        return False
    s = int.from_bytes(assinatura[32:], 'little')
    if s >= _L:
        return False
    k = _h(assinatura[:32] + pub + msg) % _L
    return _igual(_mult(s, _G), _soma(R, _mult(k, A)))


# ------------------------------------------------------------------ chaves
def normaliza_call(call):
    return re.sub(r'[^A-Z0-9/]', '', (call or '').upper())


def formata_chave(assinatura):
    t = base64.b32encode(assinatura).decode().rstrip('=')
    return '-'.join(t[i:i + 5] for i in range(0, len(t), 5))


def le_chave(texto):
    t = re.sub(r'[^A-Z2-7]', '', (texto or '').upper())
    try:
        return base64.b32decode(t + '=' * (-len(t) % 8))
    except Exception:
        return b''


def gera_chave(priv, call):
    return formata_chave(assina(priv, (PREFIXO + normaliza_call(call)).encode()))


def chave_valida(call, chave):
    call = normaliza_call(call)
    if not call or CHAVE_PUBLICA.startswith('__'):
        return False
    try:
        pub = bytes.fromhex(CHAVE_PUBLICA)
    except ValueError:
        return False
    return verifica(pub, (PREFIXO + call).encode(), le_chave(chave))


# ------------------------------------------------------------------ contagem do teste
def _hoje():
    return _dt.date.today().toordinal()


def _selo(inicio, visto):
    return hmac.new(_SELO, f'{inicio}:{visto}'.encode(), hashlib.sha256).hexdigest()[:20]


def _decodifica(txt):
    try:
        inicio, visto, selo = txt.strip().split(':')
        inicio, visto = int(inicio), int(visto)
    except Exception:
        return 'invalido'
    if not hmac.compare_digest(selo, _selo(inicio, visto)):
        return 'invalido'
    return inicio, visto


def _arq_config():
    base = os.environ.get('APPDATA') or str(Path.home() / '.config')
    return Path(base) / 'CapivaraCW' / '.estado'


def _arq_oculto():
    if os.name == 'nt':
        return None
    base = os.environ.get('XDG_DATA_HOME') or str(Path.home() / '.local' / 'share')
    return Path(base) / 'capivara-decoder-cw' / '.t'


_REG = r'Software\CapivaraCW'


def _le_locais():
    vals = []
    try:
        vals.append(_arq_config().read_text())
    except Exception:
        pass
    if os.name == 'nt':
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _REG) as k:
                vals.append(winreg.QueryValueEx(k, 'e')[0])
        except Exception:
            pass
    else:
        try:
            vals.append(_arq_oculto().read_text())
        except Exception:
            pass
    return vals


def _grava_locais(txt):
    try:
        _arq_config().parent.mkdir(parents=True, exist_ok=True)
        _arq_config().write_text(txt)
    except Exception:
        pass
    if os.name == 'nt':
        try:
            import winreg
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, _REG) as k:
                winreg.SetValueEx(k, 'e', 0, winreg.REG_SZ, txt)
        except Exception:
            pass
    else:
        try:
            _arq_oculto().parent.mkdir(parents=True, exist_ok=True)
            _arq_oculto().write_text(txt)
        except Exception:
            pass


def dias_restantes():
    """Dias de teste que faltam (0 = acabou). Atualiza a contagem gravada."""
    hoje = _hoje()
    lidos = [_decodifica(v) for v in _le_locais()]
    if any(x == 'invalido' for x in lidos):
        return 0                       # alguém mexeu na contagem
    if not lidos:
        inicio, visto = hoje, hoje     # primeira vez
    else:
        inicio = min(x[0] for x in lidos)
        visto = max(x[1] for x in lidos)
    agora = max(hoje, visto)           # relógio voltado para trás não devolve dias
    _grava_locais(f'{inicio}:{agora}:{_selo(inicio, agora)}')
    return max(0, DIAS_TESTE - (agora - inicio))


def estado(cfg):
    """('licenciado', call) | ('teste', dias) | ('expirado', 0)"""
    call, chave = cfg.get('licenca_call', ''), cfg.get('licenca_chave', '')
    if call and chave and chave_valida(call, chave):
        return 'licenciado', normaliza_call(call)
    d = dias_restantes()
    return ('teste', d) if d > 0 else ('expirado', 0)


if __name__ == '__main__' and len(sys.argv) > 2:
    print(chave_valida(sys.argv[1], sys.argv[2]))
