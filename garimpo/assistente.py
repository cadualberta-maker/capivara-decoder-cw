"""Assistente de configuração (para quem abre o programa com dois cliques)."""
import configparser
import os
from pathlib import Path


def pasta_config():
    base = os.environ.get('APPDATA') or str(Path.home() / '.config')
    p = Path(base) / 'CapivaraCW'
    if not p.exists() and (Path(base) / 'GarimpoCW' / ARQ).exists():  # traz a config da versão antiga
        p.mkdir(parents=True, exist_ok=True)
        (p / ARQ).write_bytes((Path(base) / 'GarimpoCW' / ARQ).read_bytes())
    p.mkdir(parents=True, exist_ok=True)
    return p


ARQ = 'garimpo.ini'


def _pergunta(texto, padrao=''):
    r = input(f"{texto} [{padrao}]: " if padrao != '' else f"{texto}: ").strip()
    return r or str(padrao)


def _escolhe_placa(atual):
    import sounddevice as sd
    print('\nPlacas de som com entrada:')
    entradas = []
    for i, d in enumerate(sd.query_devices()):
        if d['max_input_channels'] > 0:
            api = sd.query_hostapis(d['hostapi'])['name']
            entradas.append(i)
            print(f"  {i:3d}  {d['name']}  ({api}, {d['max_input_channels']} canais)")
    if not entradas:
        print('  Nenhuma placa de entrada encontrada!')
    while True:
        r = _pergunta('Número da placa onde o rádio está ligado', atual)
        if r.isdigit() and int(r) in entradas:
            return r
        print('  Número inválido, escolha um da lista.')


def configura(cfg_atual=None):
    c = cfg_atual or {}
    print('\n=== Configuração do Garimpo CW ===')
    print('(Enter mantém o valor entre colchetes)\n')
    novo = {}
    novo['placa'] = _escolhe_placa(c.get('placa', ''))
    print('\nComo o rádio entrega o sinal?')
    print('  1 = Áudio do rádio em USB (o mais comum)')
    print('  2 = Áudio do rádio em LSB')
    print('  3 = I/Q estéreo de SDR (SoftRock, etc.)')
    modos = {'1': 'usb', '2': 'lsb', '3': 'iq'}
    inv = {v: k for k, v in modos.items()}
    m = _pergunta('Opção', inv.get(c.get('modo', 'usb'), '1'))
    novo['modo'] = modos.get(m, 'usb')
    novo['taxa'] = _pergunta('Taxa de amostragem da placa (Hz)', c.get('taxa', '48000'))
    novo['indicativo'] = _pergunta('Seu indicativo', c.get('indicativo', 'PY0GCW')).upper()
    novo['nome'] = _pergunta('Seu nome', c.get('nome', ''))
    novo['qth'] = _pergunta('Sua cidade/estado', c.get('qth', 'Brasil'))
    novo['grid'] = _pergunta('Seu locator (ex. GG66), opcional', c.get('grid', '')).upper()
    novo['telnet'] = _pergunta('Porta Telnet para o logger (0 = desligado)', c.get('telnet', '7300'))
    novo['texto'] = _pergunta('Mostrar o texto decodificado de cada canal? (s/n)', c.get('texto', 's')).lower()[:1]
    novo['dial'] = c.get('dial', '7020.0')
    salva(novo)
    print(f"\nConfiguração salva em {pasta_config() / ARQ}\n")
    return novo


def carrega():
    p = pasta_config() / ARQ
    if not p.exists():
        return None
    cp = configparser.ConfigParser()
    cp.read(p, encoding='utf-8')
    return dict(cp['garimpo']) if 'garimpo' in cp else None


def salva(c):
    cp = configparser.ConfigParser()
    cp['garimpo'] = c
    with open(pasta_config() / ARQ, 'w', encoding='utf-8') as f:
        cp.write(f)


def argumentos_do_assistente():
    """Pergunta o necessário e devolve a lista de argumentos para o programa."""
    c = carrega()
    if c is None:
        print('Primeira vez por aqui? Vamos configurar.')
        c = configura()
    else:
        print(f"Placa {c['placa']} | modo {c['modo'].upper()} | {c['indicativo']} | "
              f"Telnet {c['telnet'] if c['telnet'] != '0' else 'desligado'}")
        if input('Enter para começar, ou C + Enter para mudar a configuração: ').strip().lower() == 'c':
            c = configura(c)
    while True:
        d = _pergunta('Frequência do rádio em kHz (dial)', c.get('dial', '7020.0')).replace(',', '.')
        try:
            float(d)
            break
        except ValueError:
            print('  Digite só o número, ex. 7020.0')
    c['dial'] = d
    salva(c)

    args = ['--placa', c['placa'], '--taxa', c['taxa'], '--dial', d,
            '--indicativo', c['indicativo'], '--qth', c['qth']]
    if c['modo'] == 'iq':
        args.append('--iq')
    else:
        args += ['--lado', c['modo']]
    if c.get('nome'):
        args += ['--nome', c['nome']]
    if c.get('grid'):
        args += ['--grid', c['grid']]
    if c.get('telnet', '0') not in ('', '0'):
        args += ['--telnet', c['telnet']]
    if c.get('texto') == 's':
        args.append('--texto')
    return args
