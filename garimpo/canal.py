"""Decodificador Morse de um único canal, com estimativa automática de velocidade."""
from .morse import DECODIFICA

MAX_PENDENTES = 80


class Canal:
    """Um sinal CW numa frequência fixa.

    Cada quadro recebe o nível do sinal (dB) e o ruído local (dB). O canal
    decide ligado/desligado com histerese, mede a duração das marcas e dos
    espaços e aprende sozinho o tamanho do ponto e do traço.
    """

    def __init__(self, idx, freq_audio, ms_por_quadro, ao_caractere):
        self.idx = idx
        self.freq_audio = freq_audio
        self.ms = ms_por_quadro
        self.ao_caractere = ao_caractere
        self.sinal = None
        self.ruido = 0.0
        self.ligado = False
        self.cont = 0
        self.oposto = 0
        self.ponto = None  # duração média do ponto (quadros)
        self.traco = None  # duração média do traço (quadros)
        self.pendentes = []
        self.simbolo = ''
        self.char_pendente = False
        self.palavra_pendente = False
        self.texto = ''
        self.ultimo_forte = 0
        self.criado_em = 0
        self.ultimo_simbolo = ''
        self.anti_faisca = 2   # quadros seguidos para aceitar uma mudança
        self.fracao_limiar = 0.5   # onde fica o limiar entre ruído e pico (0..1)
        self.margem_forca = 8.0    # dB abaixo da mediana = elemento descartado (testado)
        self._forcas = []
        self._soma_x, self._n_x = 0.0, 0
        self.squelch = 9.0     # dB mínimos entre sinal e ruído para decodificar
        self.fixo = False      # velocidade fixa (não se adapta)
        self.espaco = None     # duração típica do espaço DENTRO da letra (quadros)

    # ------------------------------------------------------------------ níveis
    @property
    def snr(self):
        return 0.0 if self.sinal is None else self.sinal - self.ruido

    @property
    def wpm(self):
        if self.ponto is None:
            return 0
        u = (self.traco - self.ponto) / 2.0
        return int(round(1200.0 / max(u * self.ms, 1e-3)))

    @property
    def calibrado(self):
        return self.ponto is not None

    def amostra(self, x, ruido, nivel=None):
        """x: medida atual (dB); ruido: nível do ruído (dB); nivel: nível dos traços (dB),
        se quem chama já souber (estatística robusta). Sem ele, usa pico com decaimento."""
        self.ruido = ruido
        if nivel is not None:
            self.sinal = nivel
        else:
            if self.sinal is None:
                self.sinal = x
            # pico com decaimento lento (~3 dB/s): acompanha o nível do sinal
            self.sinal = max(x, self.sinal - 3.0 * self.ms / 1000.0)
        faixa = self.sinal - ruido
        if faixa < self.squelch:
            novo = False
        else:
            limiar = ruido + self.fracao_limiar * faixa
            hist = 0.1 * faixa
            novo = x > (limiar - hist if self.ligado else limiar + hist)

        if self.ligado:            # força média do elemento em curso
            self._soma_x += x
            self._n_x += 1
        if novo != self.ligado:
            self.oposto += 1
            if self.oposto >= self.anti_faisca:  # exige N quadros seguidos (rejeita "faíscas")
                fraco = False
                if self.ligado and self._n_x:
                    fraco = self._elemento_fraco(self._soma_x / self._n_x)
                self._soma_x, self._n_x = 0.0, 0
                if not fraco:
                    self._fim_estado(self.ligado, self.cont)
                self.ligado = novo
                self.cont = self.oposto
                self.oposto = 0
        else:
            self.cont += 1 + self.oposto
            self.oposto = 0
        if not self.ligado:
            self._verifica_espaco()

    # ----------------------------------------------------------- temporização
    def _limiares(self):
        u = (self.traco - self.ponto) / 2.0      # unidade sem o viés do filtro
        vies = self.ponto - u                    # quanto o filtro "alarga" a marca
        lim_char = max(1.5, 2 * u - vies)
        lim_palavra = max(lim_char + 1, 5 * u - vies)
        return lim_char, lim_palavra

    def _elemento_fraco(self, media):
        """Ruído que passou raspando no limiar é bem mais fraco que os elementos da estação."""
        hist = self._forcas
        fraco = len(hist) >= 5 and media < sorted(hist)[len(hist) // 2] - self.margem_forca
        if not fraco:
            hist.append(media)
            if len(hist) > 40:
                hist.pop(0)
        return fraco

    def fixa_wpm(self, wpm):
        """Velocidade fixa (wpm > 0) ou automática (None/0)."""
        if wpm:
            u = 1200.0 / wpm / self.ms
            self.ponto, self.traco = u, 3 * u
            self.fixo = True
            self.pendentes = []
        else:
            self.fixo = False

    def _fim_estado(self, marca, dur):
        if not self.calibrado:
            if self.pendentes or marca:
                self.pendentes.append((marca, dur))
                self.pendentes = self.pendentes[-MAX_PENDENTES:]
            self._tenta_calibrar()
            return
        if marca:
            self._marca(dur)
        else:
            self._mede_espaco(dur)

    def _tenta_calibrar(self):
        marcas = sorted(d for m, d in self.pendentes if m and d >= 3)
        if len(marcas) < 10:
            return
        marcas = marcas[1:-1]  # descarta extremos (portadora parcial, faíscas)
        melhor, corte = 1.0, None
        for i in range(1, len(marcas) - 2):  # cada grupo com pelo menos 2 marcas
            r = marcas[i + 1] / max(marcas[i], 1)
            if r > melhor:
                melhor, corte = r, i
        if melhor < 1.7 or corte is None:
            return
        curtas, longas = marcas[:corte + 1], marcas[corte + 1:]
        self.ponto = sum(curtas) / len(curtas)
        self.traco = sum(longas) / len(longas)
        self._ajusta_razao(True)
        pend, self.pendentes = self.pendentes, []
        for marca, dur in pend:          # reprocessa o que estava guardado
            if marca:
                self._marca(dur)
            else:
                self._espaco(dur)

    def _ajusta_razao(self, mudou_ponto):
        r = self.traco / self.ponto
        if r < 2.2:
            if mudou_ponto:
                self.traco = 2.2 * self.ponto
            else:
                self.ponto = self.traco / 2.2
        elif r > 4.5:
            if mudou_ponto:
                self.traco = 4.5 * self.ponto
            else:
                self.ponto = self.traco / 4.5

    def _marca(self, dur):
        if dur > 2.5 * self.traco:       # portadora longa / sintonia: descarta
            self.simbolo = ''
            return
        if dur < (self.ponto + self.traco) / 2:
            self.simbolo += '.'
            if not self.fixo:
                self.ponto = 0.85 * self.ponto + 0.15 * dur
                self._ajusta_razao(True)
        else:
            self.simbolo += '-'
            if not self.fixo:
                self.traco = 0.85 * self.traco + 0.15 * dur
                self._ajusta_razao(False)
        self.char_pendente = True

    def _mede_espaco(self, dur):
        """Espaço entre elementos da mesma letra. Com peso alto ele é bem menor que o ponto."""
        lim_char, _ = self._limiares()
        if dur < lim_char:
            self.espaco = dur if self.espaco is None else 0.85 * self.espaco + 0.15 * dur

    def _espaco(self, dur):
        self._mede_espaco(dur)
        lim_char, lim_palavra = self._limiares()
        if dur >= lim_char:
            self._emite_char()
        if dur >= lim_palavra:
            self._emite_espaco()

    def _verifica_espaco(self):
        if not self.calibrado:
            return
        lim_char, lim_palavra = self._limiares()
        if self.char_pendente and self.cont >= lim_char:
            self._emite_char()
        if self.palavra_pendente and self.cont >= lim_palavra:
            self._emite_espaco()

    def _emite_char(self):
        if not self.simbolo:
            self.char_pendente = False
            return
        c = DECODIFICA.get(self.simbolo, '*')
        self.ultimo_simbolo = self.simbolo
        self.simbolo = ''
        self.char_pendente = False
        self.palavra_pendente = True
        self._saida(c)

    def _emite_espaco(self):
        self.palavra_pendente = False
        self._saida(' ')

    def _saida(self, c):
        self.texto = (self.texto + c)[-300:]
        self.ao_caractere(self, c)

    def encerra(self):
        """Força a saída do último caractere (fim do arquivo ou canal removido)."""
        if self.calibrado:
            if self.char_pendente:
                self._emite_char()
            if self.palavra_pendente:
                self._emite_espaco()
