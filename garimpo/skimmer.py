"""Núcleo do Garimpo CW: encontra todos os sinais da banda, decodifica e gera spots."""
import time
from dataclasses import dataclass, field

import numpy as np
from scipy.ndimage import median_filter

from .canal import Canal
from .espectro import Espectro
from . import indicativos as ind


@dataclass
class Spot:
    indicativo: str
    freq_khz: float
    snr: int
    wpm: int
    cq: bool
    hora: float
    br: bool = False
    regiao: str = ''

    def linha_cluster(self, spotter):
        """Formato padrão de DX Cluster, lido por loggers (N1MM, DXLog, etc.)."""
        hhmm = time.strftime('%H%M', time.gmtime(self.hora))
        comentario = f"CW {self.snr:3d} dB {self.wpm:2d} WPM {'CQ' if self.cq else ''}".rstrip()
        orig = f"{spotter}-#:"
        return f"DX de {orig:<10}{self.freq_khz:>9.1f}  {self.indicativo:<13}{comentario:<31}{hhmm}Z"


def _diferenca_um(a, b):
    """True se a e b diferem por uma substituição, inserção ou remoção."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


@dataclass
class _Visto:
    contagem: int = 0
    com_de: bool = False


@dataclass
class Config:
    dial_khz: float = 0.0           # frequência do rádio
    lado: str = 'usb'               # usb: RF = dial + áudio ; lsb: RF = dial - áudio
    iq: bool = False
    banda_audio: tuple = (250.0, 3200.0)
    limiar_db: float = 13.0        # SNR mínimo para abrir um canal
    repetir_spot_s: float = 600.0   # não repete o mesmo spot antes disso
    remover_apos_s: float = 20.0    # canal sem sinal é fechado após isso
    max_canais: int = 300


class Skimmer:
    def __init__(self, fs, config=None, ao_spot=None, ao_caractere=None):
        self.cfg = config or Config()
        self.esp = Espectro(fs, iq=self.cfg.iq)
        self.ao_spot = ao_spot or (lambda s: None)
        self.ao_caractere_ext = ao_caractere
        f = self.esp.freqs
        if self.cfg.iq:
            self.bins = np.arange(len(f))
        else:
            lo, hi = self.cfg.banda_audio
            self.bins = np.where((f >= lo) & (f <= hi))[0]
        nb = len(f)
        self.suave = np.full(nb, -200.0, np.float32)
        self.pico = np.full(nb, -200.0, np.float32)
        self.ruido = None
        self.canais = {}
        self.vistos = {}          # (idx_canal, indicativo) -> _Visto
        self.ultimo_spot = {}     # (indicativo, kHz arredondado) -> hora
        self.spots = []
        self.quadro = 0
        self.t0 = time.time()
        self.relogio = None       # para arquivo: hora "simulada"
        self.historico = []       # para a cascata (opcional)
        self.guardar_historico = False
        self.ao_quadros = None    # callback para a interface (cascata)

    # -------------------------------------------------------------- utilidades
    def freq_rf_khz(self, idx):
        fa = float(self.esp.freqs[idx])
        if self.cfg.iq or self.cfg.lado == 'usb':
            return self.cfg.dial_khz + fa / 1000.0
        return self.cfg.dial_khz - fa / 1000.0

    def agora(self):
        if self.relogio is not None:
            return self.relogio + self.quadro * self.esp.ms_por_quadro / 1000.0
        return time.time()

    # ------------------------------------------------------------ processamento
    def processa(self, amostras):
        quadros = self.esp.processa(amostras)
        if self.ao_quadros is not None and len(quadros):
            self.ao_quadros(quadros)
        if self.guardar_historico and len(quadros):
            self.historico.append(quadros[:, self.bins].copy())
        for q in quadros:
            self._quadro(q)

    def _quadro(self, q):
        self.quadro += 1
        dec = 3.0 * self.esp.ms_por_quadro / 1000.0
        self.suave = 0.6 * q + 0.4 * self.suave
        self.pico = np.maximum(self.suave, self.pico - dec)
        # ruído local: mediana na frequência (ignora os sinais), suavizada no tempo
        r = median_filter(self.suave, size=61, mode='nearest')
        self.ruido = r if self.ruido is None else 0.98 * self.ruido + 0.02 * r

        if self.quadro % 10 == 0:
            self._detecta_canais()

        s = self.suave
        for idx, c in list(self.canais.items()):
            x = max(s[idx - 1], s[idx], s[idx + 1]) if 0 < idx < len(s) - 1 else s[idx]
            c.amostra(float(x), float(self.ruido[idx]))

    def _detecta_canais(self):
        if self.quadro < 40:
            return
        b = self.bins
        snr = self.pico[b] - self.ruido[b]
        p = self.pico[b]
        locmax = np.ones(len(b), bool)
        for k in (1, 2):
            locmax[k:] &= p[k:] >= p[:-k]
            locmax[:-k] &= p[:-k] > p[k:]
        fortes = b[(snr > self.cfg.limiar_db) & locmax]
        ativos = set(b[snr > self.cfg.limiar_db - 3])

        # recentraliza canais no pico mais próximo (deriva / início do sinal)
        for idx in list(self.canais):
            lo, hi = max(idx - 2, int(b[0])), min(idx + 3, int(b[-1]) + 1)
            j = lo + int(np.argmax(self.pico[lo:hi]))
            if j != idx and j not in self.canais:
                c = self.canais.pop(idx)
                c.idx = j
                c.freq_audio = float(self.esp.freqs[j])
                self.canais[j] = c
        # funde canais colados (o mais fraco sai)
        for idx in sorted(self.canais, key=lambda k: self.pico[k]):
            if any(j != idx and abs(j - idx) <= 2 for j in self.canais):
                del self.canais[idx]

        for idx in sorted(fortes, key=lambda k: -self.pico[k]):
            if idx in self.canais:
                continue
            if any(abs(j - idx) <= 2 for j in self.canais):
                continue
            # evita "fantasmas" (bandas laterais de manipulação) de um sinal mais forte
            if any(abs(j - idx) <= 5 and self.pico[j] - self.pico[idx] > 6 for j in self.canais):
                continue
            if len(self.canais) >= self.cfg.max_canais:
                break
            c = Canal(int(idx), float(self.esp.freqs[idx]), self.esp.ms_por_quadro, self._ao_caractere)
            c.criado_em = c.ultimo_forte = self.quadro
            self.canais[int(idx)] = c

        lim = self.cfg.remover_apos_s * 1000 / self.esp.ms_por_quadro
        for idx, c in list(self.canais.items()):
            if idx in ativos:
                c.ultimo_forte = self.quadro
            elif self.quadro - c.ultimo_forte > lim:
                c.encerra()
                del self.canais[idx]

    def encerra(self):
        for c in self.canais.values():
            c.encerra()

    # --------------------------------------------------------------- indicativos
    def _ao_caractere(self, canal, c):
        if self.ao_caractere_ext:
            self.ao_caractere_ext(canal, c)
        if c != ' ':
            return
        palavras = canal.texto.split()
        if not palavras:
            return
        palavra = palavras[-1]
        if not ind.eh_indicativo(palavra):
            return
        anterior = palavras[-2] if len(palavras) > 1 else ''
        chave = (canal.idx, palavra)
        v = self.vistos.setdefault(chave, _Visto())
        v.contagem += 1
        v.com_de = v.com_de or anterior == 'DE'
        if v.contagem < 2 and not (v.com_de and canal.snr > 15):
            return
        # indicativo "quebrado": difere em 1 letra de outro mais visto no mesmo canal
        for (ci, outro), vo in self.vistos.items():
            if ci == canal.idx and outro != palavra and vo.contagem > v.contagem \
                    and _diferenca_um(outro, palavra):
                return
        contexto = ' '.join(palavras[-12:])
        cq = any(w in contexto.split() for w in ('CQ', 'TEST'))
        self._spot(canal, palavra, cq)

    def _spot(self, canal, indicativo, cq):
        f = self.freq_rf_khz(canal.idx)
        agora = self.agora()
        for (call, fk), t in self.ultimo_spot.items():
            if call == indicativo and abs(fk - f) < 0.5 and agora - t < self.cfg.repetir_spot_s:
                return
        self.ultimo_spot[(indicativo, f)] = agora
        s = Spot(indicativo, round(f, 4), int(round(canal.snr)), canal.wpm, cq, agora,
                 ind.eh_brasileiro(indicativo), ind.regiao_br(indicativo))
        self.spots.append(s)
        self.ao_spot(s)
