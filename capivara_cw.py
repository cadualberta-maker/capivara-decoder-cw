#!/usr/bin/env python3
"""Capivara Decoder CW — interface gráfica. Uso: capivara_cw.py [arquivo.wav]"""
import os
import sys
import traceback


def _mostra_erro(msg):
    """Grava o erro em %APPDATA%\\CapivaraCW\\erro.log (~/.config/CapivaraCW no Linux/Mac) e mostra uma caixa de mensagem."""
    pasta = os.path.join(os.environ.get('APPDATA') or os.path.join(os.path.expanduser('~'), '.config'), 'CapivaraCW')
    os.makedirs(pasta, exist_ok=True)
    log = os.path.join(pasta, 'erro.log')
    with open(log, 'w', encoding='utf-8') as f:
        f.write(msg)
    try:
        from garimpo.i18n import _
    except Exception:
        def _(t):
            return t
    texto = _('O Capivara Decoder CW encontrou um erro e precisa fechar.\n\nDetalhes salvos em:\n{}\n\n{}').format(
        log, msg[-1200:])
    if os.name == 'nt':
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, texto, _('Capivara Decoder CW — erro'), 0x10)
    else:
        print(texto, file=sys.stderr)


# Pacotes Linux (AppImage/.deb) levam o PortAudio junto: aponta o sounddevice para ele
_pa = os.environ.get('CAPIVARA_PORTAUDIO')
if _pa and os.path.exists(_pa):
    import ctypes.util as _cu
    _orig_find = _cu.find_library
    _cu.find_library = lambda nome: _pa if nome == 'portaudio' else _orig_find(nome)


if __name__ == '__main__':
    try:
        from garimpo.gui import main
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        _mostra_erro(traceback.format_exc())
        sys.exit(1)
