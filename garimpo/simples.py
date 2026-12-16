"""Decodificador de um único sinal CW, com filtros ajustáveis.

Caminho do sinal:
  áudio -> redutor de ruído (corta estalos) -> mixer na frequência central
        -> passa-baixa Butterworth (largura e inclinação ajustáveis)
        -> envelope a cada 5 ms -> decodificador Morse adaptativo
"""
from collections import deque

import numpy as np
from scipy.signal import butter, sosfilt

from .canal import Canal
from .espectro import Espectro

INCLINACOES = {'suave': 2, 'normal': 4, 'abrupta': 8}
PASSO_MS = 5.0


class DecodificadorSimples:
    def __init__(self, fs, ao_caractere=None):
        self.fs = fs
        self.ao_caractere = ao_caractere or (lambda c: None)
        # filtros (podem ser mudados a qualquer momento)
        self.centro = 700.0          # Hz
        self.largura = 200.0         # Hz
        self.inclinacao = 'normal'
        self.redutor = False         # redutor de ruído impulsivo
        self.afc = False             # filtro segue o sinal
        self.squelch = 0.0           # dB acima da flutuação normal do ruído
        self.wpm_fixo = 0            # 0 = automático
        # estado interno
        self.fase = 0.0
        self.passo = int(round(fs * PASSO_MS / 1000))
        self.resto = np.zeros(0, np.float32)
        self.hist = np.full(300, np.nan, np.float32)   # 1,5 s de "sinal ÷ ruído vizinho" (dB)
        self.ih = 0
        self.ruido = -100.0
        self.nivel = -100.0
        self.rms = 1e-3
        self._sos = None
        self._zi = None
        self._chave_filtro = None
        self._sos_ref = None
        self._zi_ref = None
        self.resto_ref = np.zeros(0, np.float32)
        self._largura_efetiva = 200.0
        self._ref_hz = self.REF_HZ
        self._dens = None
        self._janela_media = deque()
        self.nivel_marca = None
        self.canal = Canal(0, self.centro, PASSO_MS, self._caractere)
        # espectro de exibição: resolução de 10 Hz, 40 linhas/s
        self.espectro = Espectro(fs, janela_ms=100.0, passo_ms=25.0)
        self.media_esp = None
        self._esp_longo = deque(maxlen=80)    # 2 s de espectro (linhas de 25 ms)
        self.linha_snr = 0.0                  # "risca" do CW no espectro médio (dB)
        self.quadro = 0
        # para a fita de pontos e traços
        self.marcas = deque(maxlen=400)   # (quadro_inicio, quadro_fim)
        self.letras = deque(maxlen=200)   # (quadro_ini, quadro_fim, letra, código)
        self._ini_marca = None
        self._ult_emissao = -1
        self.aberto = False        # squelch aberto?
        self.pico_dbfs = -120.0
        self.pico_janela = -120.0   # maior pico desde a última leitura (a janela zera)
        self.saturacao = 0.0       # fração de amostras no limite da placa
        self._atraso = deque(maxlen=int(400 / PASSO_MS))   # 0,4 s
        self._modo_forte = False

    # ----------------------------------------------------------- utilidades
    @property
    def quadro_decodificador(self):
        return self.quadro - self._atraso.maxlen + 1

    @property
    def ligado(self):
        return self.canal.ligado

    @property
    def snr(self):
        return max(0.0, self.nivel - self.ruido)

    @property
    def wpm(self):
        return self.canal.wpm

    def reinicia_estado(self):
        """Zera a memória dos filtros (usado se algo inválido entrar no áudio)."""
        self._chave_filtro = None
        self._dens = None
        self._janela_media.clear()
        self.resto = np.zeros(0, np.float32)
        self.resto_ref = np.zeros(0, np.float32)
        self.espectro.buf = self.espectro.buf[:0]
        self.fase = 0.0

    def reinicia_decodificador(self):
        self.canal = Canal(0, self.centro, PASSO_MS, self._caractere)
        self._aplica_parametros_canal()

    def _caractere(self, canal, c):
        if c != ' ':
            cod = canal.ultimo_simbolo
            k = len(cod)
            # durante a calibração várias letras saem de uma vez: só a última tem posição certa
            if k and self.quadro != self._ult_emissao and len(self.marcas) >= k:
                ms = list(self.marcas)[-k:]
                self.letras.append((ms[0][0], ms[-1][1], c, cod))
            self._ult_emissao = self.quadro
        self.ao_caractere(c)

    def squelch_efetivo(self):
        """Filtro estreito = ruído flutua mais; compensa para o squelch valer igual."""
        # quanto o ruído sozinho "parece sinal" (p99,9 + 1 dB), medido em ruído de banda larga,
        # banda estreita (filtro de CW), branco e saturado, por inclinação, largura e média
        w = self._tam_media()
        lb = np.log10(max(self.largura, 30))
        tab = self._CAL_TAB.get(self.inclinacao, self._CAL_TAB['normal'])
        por_w = [np.interp(lb, np.log10(self._CAL_B), col) for col in np.array(tab).T]
        base = np.interp(w, self._CAL_W, por_w)
        return float(base + self.squelch)

    _CAL_B = [50, 100, 150, 200, 300, 500, 1000]
    _CAL_W = [1, 2, 3, 4, 6, 8, 12]
    _CAL_TAB = {"suave": [[14.6, 13.4, 12.3, 11.2, 10.3, 9.7, 9.4], [12.4, 10.8, 9.6, 8.8, 8.0, 7.5, 7.5], [11.3, 9.5, 8.6, 7.8, 7.0, 6.6, 6.5], [10.7, 8.8, 7.6, 7.0, 6.4, 6.0, 5.7], [9.2, 7.4, 6.6, 6.0, 5.6, 5.0, 4.8], [8.3, 6.3, 5.5, 4.9, 4.8, 4.5, 4.1], [7.9, 5.8, 5.1, 4.6, 3.7, 3.2, 2.6]], "normal": [[15.9, 15.0, 13.8, 12.9, 11.7, 11.0, 11.0], [13.9, 12.1, 10.7, 9.8, 8.9, 8.5, 8.1], [12.5, 10.1, 9.5, 8.9, 8.5, 7.7, 6.9], [11.2, 9.4, 8.3, 7.7, 7.1, 6.5, 6.0], [10.2, 7.8, 6.8, 6.3, 5.7, 5.4, 4.8], [9.2, 6.7, 5.9, 5.8, 5.2, 4.9, 4.5], [7.9, 5.6, 4.9, 4.3, 3.6, 3.2, 2.9]], "abrupta": [[17.2, 16.6, 15.2, 14.7, 13.4, 12.7, 12.7], [14.3, 12.5, 11.2, 10.5, 9.5, 8.9, 8.4], [13.2, 10.9, 9.9, 9.7, 9.0, 8.2, 7.5], [11.9, 9.7, 8.3, 7.9, 7.3, 6.7, 6.0], [10.5, 8.0, 7.1, 6.4, 6.0, 5.6, 4.9], [8.6, 6.6, 5.8, 5.5, 5.4, 5.1, 4.3], [8.3, 5.5, 4.7, 4.4, 3.4, 3.3, 2.9]]}

    def _aplica_parametros_canal(self):
        # trava interna do decodificador: o squelch de fora já decide se há sinal
        self.canal.squelch = min(self.squelch_efetivo(), self.TRAVA_INTERNA)
        self.canal.fracao_limiar = self.FRACAO_LIMIAR
        if self.wpm_fixo:
            if not (self.canal.fixo and self.canal.wpm == self.wpm_fixo):
                self.canal.fixa_wpm(self.wpm_fixo)
        elif self.canal.fixo:
            self.canal.fixa_wpm(None)
            self.canal.ponto = self.canal.traco = None  # volta a aprender

    REF_HZ = 400.0   # meia-largura da faixa de referência (ruído ao redor)

    # ajustes do afinamento (podem ser trocados nos testes)
    FRACAO_MEDIA = 0.4      # média sobre esta fração de um ponto
    MEDIA_PADRAO = 3        # quadros (15 ms) enquanto não sabe a velocidade
    NIVEL_ROBUSTO = False   # limiar pelas estatísticas (testado: piorou; fica desligado)
    FRACAO_LIMIAR = 0.5     # altura do limiar entre ruído e pico
    PCT_NIVEL = 85          # percentil que representa o nível dos traços
    FRACAO_FAISCA = 0.25    # anti-faísca: fração de um ponto
    PISO_FORA = 0.1         # piso da referência (limita o teto do sinal ÷ ruído)
    # sinal forte (risca do CW bem acima do ruído): não precisa de média contra o ruído, e a
    # média "fecha" os espaços curtos de quem manda com peso alto (marcas longas, espaços
    # curtos) ou rápido. Liga com a risca >= LINHA_FORTE dB e desliga 4 dB abaixo.
    LINHA_FORTE = 20.0

    def _unidade(self):
        c = self.canal
        if c.calibrado:
            return max(1.0, (c.traco - c.ponto) / 2)
        return None

    def _forte(self):
        if self.LINHA_FORTE is None:
            return False
        if self._modo_forte:
            if self.linha_snr < self.LINHA_FORTE - 4:
                self._modo_forte = False
        elif self.linha_snr >= self.LINHA_FORTE:
            self._modo_forte = True
        return self._modo_forte

    def _tam_media(self):
        u = self._unidade()
        esp = self.canal.espaco
        if u is None or self.FRACAO_MEDIA <= 0:
            # sinal forte ainda sem velocidade: sem média, para não fechar espaços curtos
            return 1 if self._modo_forte else max(1, self.MEDIA_PADRAO)
        if self._modo_forte:
            return 1      # sinal forte: o ruído não atrapalha, e a média só borraria os espaços
        w = int(min(12, max(1, round(self.FRACAO_MEDIA * u))))
        if esp is not None:
            # a média não pode ser maior que metade do espaço entre elementos (peso alto)
            w = min(w, max(1, int(round(self.FRACAO_ESPACO * esp))))
        return w

    FRACAO_ESPACO = 0.5

    def _filtro(self):
        ordem = INCLINACOES.get(self.inclinacao, 4)
        chave = (ordem, round(self.largura))
        if chave != self._chave_filtro:
            corte = min(0.45, (self.largura / 2) / (self.fs / 2))
            self._sos = butter(ordem, corte, output='sos')
            self._zi = np.zeros((self._sos.shape[0], 2), complex)
            self._chave_filtro = chave
            # largura de ruído equivalente do passa-baixa (Butterworth)
            self._largura_efetiva = self.largura * (np.pi / (2 * ordem)) / np.sin(np.pi / (2 * ordem))
            self._ref_hz = max(self.REF_HZ, 1.5 * self.largura)
            self._sos_ref = butter(4, min(0.45, self._ref_hz / (self.fs / 2)), output='sos')
            self._zi_ref = np.zeros((self._sos_ref.shape[0], 2), complex)
        return self._sos

    # ----------------------------------------------------------- processamento
    def processa(self, x):
        """Processa um bloco de áudio. Devolve linhas do espectro (dB) para a cascata."""
        x = np.asarray(x, np.float32)
        if len(x) and not np.isfinite(x).all():
            # amostra inválida (driver com problema): um NaN contaminaria os filtros para sempre
            x = np.nan_to_num(x, nan=0.0, posinf=1.0, neginf=-1.0)
        if len(x):
            # nível de entrada e saturação (o maior inimigo da decodificação)
            pico = float(np.max(np.abs(x)))
            sat = float(np.mean(np.abs(x) > 0.97))
            self.pico_dbfs = 20 * np.log10(pico + 1e-9)
            self.pico_janela = max(self.pico_janela, self.pico_dbfs)
            self.saturacao = 0.9 * self.saturacao + 0.1 * sat
        linhas = self.espectro.processa(x)
        self._afc(linhas)
        self._aplica_parametros_canal()

        if self.redutor and len(x):
            r = float(np.sqrt(np.mean(x * x)) + 1e-9)
            self.rms = 0.98 * self.rms + 0.02 * min(r, 3 * self.rms + 1e-6) if self.rms > 0 else r
            lim = 4.0 * self.rms
            x = np.clip(x, -lim, lim)

        n = np.arange(len(x))
        w = 2 * np.pi * self.centro / self.fs
        z = x * np.exp(-1j * (self.fase + w * n))
        self.fase = (self.fase + w * len(x)) % (2 * np.pi)
        sos = self._filtro()
        y, self._zi = sosfilt(sos, z, zi=self._zi)
        p = (y.real ** 2 + y.imag ** 2).astype(np.float32)
        # referência: o ruído ao redor do filtro (mesmo instante). Assim o AGC do rádio e a
        # saturação da placa afetam sinal e referência igualmente e se cancelam.
        yr, self._zi_ref = sosfilt(self._sos_ref, z, zi=self._zi_ref)
        if not (np.isfinite(self._zi).all() and np.isfinite(self._zi_ref).all()):
            self.reinicia_estado()       # filtro instável: recomeça limpo no próximo bloco
            return linhas
        pr = (yr.real ** 2 + yr.imag ** 2).astype(np.float32)

        p = np.concatenate([self.resto, p])
        pr = np.concatenate([self.resto_ref, pr])
        nq = len(p) // self.passo
        self.resto = p[nq * self.passo:]
        self.resto_ref = pr[nq * self.passo:]
        if nq:
            pn = p[:nq * self.passo].reshape(nq, self.passo).mean(axis=1)
            pref = pr[:nq * self.passo].reshape(nq, self.passo).mean(axis=1)
            b = self._largura_efetiva
            fora = np.maximum(pref - pn, self.PISO_FORA * pref)  # ruído fora do filtro
            dens = fora / max(2 * self._ref_hz - b, 1.0)       # por Hz
            for a, d in zip(pn, dens):
                # a referência muda devagar (AGC ~ dezenas de ms): suaviza ~25 ms
                self._dens = d if self._dens is None else 0.8 * self._dens + 0.2 * d
                if not np.isfinite(self._dens):
                    self._dens = None
                    continue
                r = a / (self._dens * b + 1e-20)
                # integra ~40% de um ponto (como o ouvido): o ruído "pisca" bem menos
                self._janela_media.append(r)
                n = self._tam_media()
                while len(self._janela_media) > n:
                    self._janela_media.popleft()
                v = 10 * np.log10(sum(self._janela_media) / len(self._janela_media) + 1e-6)
                self._quadro(float(min(max(v, -20.0), 40.0)))
        return linhas

    def _quadro(self, v):
        self.quadro += 1
        self.hist[self.ih] = v
        self.ih = (self.ih + 1) % len(self.hist)
        if self.quadro % 10 == 0:
            h = self.hist[~np.isnan(self.hist)]
            self.linha_snr = self._mede_linha()
            self._forte()
            if h.size >= 40:
                self.ruido = float(np.percentile(h, 20))
                self.nivel = float(np.percentile(h, 97))
                self.nivel_marca = float(np.percentile(h, self.PCT_NIVEL))
                u = self._unidade()
                af = 2
                if u is not None and self.FRACAO_FAISCA > 0:
                    af = int(min(6, max(2, round(self.FRACAO_FAISCA * u))))
                esp = self.canal.espaco
                if esp is not None:
                    # espaço curto (peso alto): aceita a mudança mais cedo, senão o espaço some
                    af = min(af, max(1 if self._modo_forte else 2, int(round(0.4 * esp))))
                elif self._modo_forte:
                    af = 1
                self.canal.anti_faisca = af
        # o decodificador trabalha ATRASADO: o squelch "vê" o sinal chegando antes,
        # e já está aberto quando a primeira letra passa pelo decodificador
        self._atraso.append(v)
        if self.quadro > 60:   # espera 0,3 s para conhecer o ruído
            lim = self.squelch_efetivo()
            lim_l = self.LIMIAR_LINHA + self.squelch
            forte = self.snr >= lim
            # a risca só vale para filtros estreitos (com filtro largo a comparação cai fora da
            # banda do rádio e engana)
            risca = self.largura <= 250 and self.linha_snr >= lim_l
            if self.aberto and self.snr < lim - 2 and not (self.largura <= 250 and self.linha_snr >= lim_l - 1.5):
                self.aberto = False
            elif not self.aberto and (forte or risca):
                self.aberto = True
        if len(self._atraso) < self._atraso.maxlen:
            return
        va = self._atraso[0]
        qa = self.quadro - self._atraso.maxlen + 1     # quadro que o decodificador está vendo
        if self.quadro > 60:
            antes = self.canal.ligado
            nivel = None
            if self.NIVEL_ROBUSTO and self.nivel_marca is not None:
                nivel = max(self.nivel_marca, self.ruido + self.squelch_efetivo() * 0.6)
            self.canal.amostra(va if self.aberto else self.ruido, self.ruido, nivel)
            if self.canal.ligado != antes:
                # o canal confirma a mudança 2 quadros depois
                if self.canal.ligado:
                    self._ini_marca = qa - 2
                elif self._ini_marca is not None:
                    self.marcas.append((self._ini_marca, qa - 2))
                    self._ini_marca = None

    def _mede_linha(self):
        """SNR da risca do CW no espectro médio de 2 s: pico perto do centro ÷ mediana ao redor."""
        if len(self._esp_longo) < 20:
            return 0.0
        m = np.sum(self._esp_longo, axis=0)
        f = self.espectro.freqs
        meia = max(self.largura / 2, 15.0)
        dentro = np.abs(f - self.centro) <= meia
        fora = (np.abs(f - self.centro) > meia + 30) & (np.abs(f - self.centro) <= meia + 230)
        if not dentro.any() or fora.sum() < 8:
            return 0.0
        return float(10 * np.log10(m[dentro].max() / (np.median(m[fora]) + 1e-20)))

    LIMIAR_LINHA = 6.0     # dB (calibrado em ruído; ver testes)
    TRAVA_INTERNA = 6.0    # dB: teto da trava interna do decodificador (testado: 6 é o melhor)

    def _afc(self, linhas):
        if not len(linhas):
            return
        pot = 10 ** (linhas / 10)
        for l in pot:
            self._esp_longo.append(l)
        m = pot.mean(axis=0)
        self.media_esp = m if self.media_esp is None else 0.8 * self.media_esp + 0.2 * m
        if not self.afc:
            return
        f = self.espectro.freqs
        raio = max(self.largura, 80.0)
        sel = np.where((f > self.centro - raio) & (f < self.centro + raio))[0]
        if sel.size < 3:
            return
        trecho = 10 * np.log10(self.media_esp[sel] + 1e-14)
        k = int(np.argmax(trecho))
        if trecho[k] - np.median(trecho) > 6:
            # interpolação parabólica para achar o pico entre bins
            if 0 < k < len(sel) - 1:
                a, b, c = trecho[k - 1], trecho[k], trecho[k + 1]
                d = 0.5 * (a - c) / (a - 2 * b + c + 1e-9)
            else:
                d = 0.0
            fpk = f[sel[k]] + d * (f[1] - f[0])
            self.centro += 0.3 * (fpk - self.centro)
