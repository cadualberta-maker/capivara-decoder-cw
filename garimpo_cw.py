#!/usr/bin/env python3
"""Garimpo CW — decodificador CW panorâmico multicanal.

Exemplos:
  python garimpo_cw.py --listar-placas
  python garimpo_cw.py --placa 1 --dial 7020.0 --indicativo PY2XXX --telnet 7300
  python garimpo_cw.py --arquivo gravacao.wav --dial 14020.0 --cascata cascata.png
  python garimpo_cw.py --placa 3 --iq --dial 7030.0      (SDR com saída I/Q estéreo)
"""
import argparse
import os
import queue
import sys
import time

import numpy as np

from garimpo import __version__
from garimpo.skimmer import Skimmer, Config

VERDE, AZUL, CINZA, FIM = '\033[92m', '\033[96m', '\033[90m', '\033[0m'


def argumentos(argv=None):
    ap = argparse.ArgumentParser(description='Garimpo CW — skimmer CW em português')
    fonte = ap.add_mutually_exclusive_group()
    fonte.add_argument('--arquivo', help='arquivo WAV (áudio mono ou I/Q estéreo)')
    fonte.add_argument('--placa', help='número ou nome da placa de som de entrada')
    fonte.add_argument('--listar-placas', action='store_true', help='lista as placas de som e sai')
    ap.add_argument('--taxa', type=int, default=12000, help='taxa de amostragem da placa (Hz)')
    ap.add_argument('--iq', action='store_true', help='entrada I/Q (SDR): canais esquerdo=I, direito=Q')
    ap.add_argument('--trocar-iq', action='store_true', help='inverte I e Q (espectro espelhado)')
    ap.add_argument('--dial', type=float, default=0.0, help='frequência do rádio em kHz')
    ap.add_argument('--lado', choices=['usb', 'lsb'], default='usb', help='banda lateral do receptor')
    ap.add_argument('--banda', default='250-3200', help='faixa de áudio analisada, ex. 300-2800')
    ap.add_argument('--limiar', type=float, default=13.0, help='SNR mínimo (dB) para abrir canal')
    ap.add_argument('--indicativo', default='PY0GCW', help='seu indicativo (aparece nos spots)')
    ap.add_argument('--nome', default='', help='seu nome (saudação do Telnet)')
    ap.add_argument('--qth', default='Brasil', help='sua localidade')
    ap.add_argument('--grid', default='', help='seu locator, ex. GG66')
    ap.add_argument('--telnet', type=int, help='porta do servidor Telnet (ex. 7300)')
    ap.add_argument('--senha-telnet', help='senha opcional para o Telnet')
    ap.add_argument('--cascata', help='(arquivo) salva imagem PNG da cascata com os indicativos')
    ap.add_argument('--texto', action='store_true', help='mostra o texto decodificado de cada canal')
    return ap.parse_args(argv)


def lista_placas():
    import sounddevice as sd
    print(sd.query_devices())


def imprime_canais(sk):
    print(f"{CINZA}{'-' * 100}")
    for idx, c in sorted(sk.canais.items()):
        if c.calibrado and c.texto.strip():
            print(f"{sk.freq_rf_khz(idx):9.2f} {c.snr:4.0f}dB {c.wpm:3d}WPM | {c.texto[-75:]}")
    print(f"{'-' * 100}{FIM}")


def prepara_console():
    """No Windows: liga as cores ANSI e o UTF-8 no console."""
    if os.name == 'nt':
        os.system('')  # habilita sequências de cor no console
        try:
            os.system('title Garimpo CW')
        except Exception:
            pass
    for f in (sys.stdout, sys.stderr):
        try:
            f.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass


def main():
    prepara_console()
    argv = sys.argv[1:]
    assistente = not argv
    if assistente:
        from garimpo.assistente import argumentos_do_assistente
        try:
            argv = argumentos_do_assistente()
        except (KeyboardInterrupt, EOFError):
            return
    a = argumentos(argv)
    if a.listar_placas:
        lista_placas()
        return
    if not a.arquivo and a.placa is None:
        print('Informe --arquivo ou --placa (veja --help).')
        sys.exit(1)

    lo, hi = (float(v) for v in a.banda.split('-'))
    cfg = Config(dial_khz=a.dial, lado=a.lado, iq=a.iq, banda_audio=(lo, hi), limiar_db=a.limiar)

    telnet = None
    if a.telnet:
        from garimpo.telnet import ServidorTelnet
        telnet = ServidorTelnet(a.telnet, a.indicativo, a.nome, a.qth, a.grid, a.senha_telnet)
        telnet.inicia()
        print(f"Servidor Telnet ouvindo na porta {a.telnet}")

    def ao_spot(s):
        linha = s.linha_cluster(a.indicativo)
        extra = f"  [BR {s.regiao}]" if s.br else ''
        print(f"{VERDE if s.br else AZUL}{linha}{extra}{FIM}", flush=True)
        if telnet:
            telnet.envia(linha)

    print(f"Garimpo CW {__version__} — garimpando indicativos no CW. Ctrl+C para sair.")

    if a.arquivo:
        from scipy.io import wavfile
        fs, x = wavfile.read(a.arquivo)
        if x.dtype.kind == 'i':
            x = x.astype(np.float32) / np.iinfo(x.dtype).max
        else:
            x = x.astype(np.float32)
        if a.iq:
            if x.ndim != 2 or x.shape[1] < 2:
                print('Modo I/Q precisa de WAV estéreo.')
                sys.exit(1)
            x = x[:, 1] + 1j * x[:, 0] if a.trocar_iq else x[:, 0] + 1j * x[:, 1]
        elif x.ndim == 2:
            x = x.mean(axis=1)
        sk = Skimmer(fs, cfg, ao_spot)
        sk.relogio = time.time()
        sk.guardar_historico = bool(a.cascata)
        bloco = fs // 2
        for i in range(0, len(x), bloco):
            sk.processa(x[i:i + bloco])
        sk.encerra()
        if a.texto:
            imprime_canais(sk)
        print(f"Fim do arquivo: {len(sk.spots)} indicativos, {len(x) / fs:.0f} s de áudio.")
        if a.cascata:
            from garimpo.cascata import salva_png
            salva_png(sk, a.cascata)
            print(f"Cascata salva em {a.cascata}")
        return

    # ---- placa de som ao vivo
    import sounddevice as sd
    dispositivo = int(a.placa) if str(a.placa).isdigit() else a.placa
    canais = 2 if a.iq else 1
    fila = queue.Queue()

    def callback(dados, frames, tempo, status):
        if status:
            print(f"{CINZA}[áudio] {status}{FIM}", file=sys.stderr)
        fila.put(dados.copy())

    sk = Skimmer(a.taxa, cfg, ao_spot)
    ultimo = time.time()
    try:
        with sd.InputStream(device=dispositivo, channels=canais, samplerate=a.taxa,
                            dtype='float32', blocksize=a.taxa // 10, callback=callback):
            print(f"Ouvindo a placa {dispositivo} a {a.taxa} Hz...")
            while True:
                d = fila.get()
                if a.iq:
                    x = d[:, 1] + 1j * d[:, 0] if a.trocar_iq else d[:, 0] + 1j * d[:, 1]
                else:
                    x = d[:, 0]
                sk.processa(x)
                if a.texto and time.time() - ultimo > 5:
                    imprime_canais(sk)
                    ultimo = time.time()
    except KeyboardInterrupt:
        sk.encerra()
        print(f"\n73! {len(sk.spots)} indicativos garimpados nesta sessão.")
    except Exception as e:  # placa ocupada, taxa não suportada, etc.
        print(f"\nErro ao abrir a placa de som: {e}")
        print("Dica: tente outra taxa (ex. 44100 ou 48000) ou outra placa na configuração.")
    if assistente:
        input('\nEnter para fechar...')


if __name__ == '__main__':
    main()
