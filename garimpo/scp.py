"""Validação de indicativos com o banco Super Check Partial (MASTER.SCP / MASTER.DTA).

O banco é a lista de indicativos que aparecem nos logs de contest. Com ele, o
Capivara separa indicativo "de verdade" de lixo decodificado (ex.: PR2KX vs PR2KY).

Níveis (como na aba "Calls" do CW Skimmer):
  minima     – qualquer coisa com formato de indicativo
  normal     – está no banco, OU foi decodificado 2 vezes
  agressiva  – está no banco, OU foi decodificado 3 vezes e não é "quase igual"
               (1 letra de diferença) a um indicativo do banco
  paranoica  – só o que está no banco
"""
import os
import re

from . import indicativos as ind

NIVEIS = ('minima', 'normal', 'agressiva', 'paranoica')
NOMES_NIVEIS = {'minima': 'Mínima', 'normal': 'Normal', 'agressiva': 'Agressiva', 'paranoica': 'Paranoica'}

_CALL_BIN = re.compile(rb'[A-Z0-9/]{3,12}')


def carrega(caminho):
    """Lê MASTER.SCP (texto, um indicativo por linha) ou MASTER.DTA (binário)."""
    with open(caminho, 'rb') as f:
        dados = f.read()
    calls = set()
    if caminho.lower().endswith(('.scp', '.txt')) or dados[:200].count(b'\n') > 3:
        for linha in dados.decode('latin-1', 'ignore').splitlines():
            linha = linha.strip().upper()
            if not linha or linha.startswith('#'):
                continue
            c = linha.split()[0]
            if ind.eh_indicativo(c) or ind.eh_indicativo(ind.base(c)):
                calls.add(c)
    else:
        # .DTA: os indicativos ficam guardados como texto ASCII entre bytes de controle
        for m in _CALL_BIN.finditer(dados):
            c = m.group(0).decode('ascii')
            if any(ch.isdigit() for ch in c) and any(ch.isalpha() for ch in c) and \
                    (ind.eh_indicativo(c) or ind.eh_indicativo(ind.base(c))):
                calls.add(c)
    return calls


def procura_automatica():
    """Procura o banco que o N1MM (ou o próprio Capivara) já tem no computador."""
    casa = os.path.expanduser('~')
    pastas = [
        os.path.join(casa, 'Documents', 'N1MM Logger+', 'SupportFiles'),
        os.path.join(casa, 'Documentos', 'N1MM Logger+', 'SupportFiles'),
        os.path.join(casa, 'OneDrive', 'Documents', 'N1MM Logger+', 'SupportFiles'),
        os.path.join(casa, 'OneDrive', 'Documentos', 'N1MM Logger+', 'SupportFiles'),
        os.path.join(os.environ.get('APPDATA', casa), 'CapivaraCW'),
        os.path.join(casa, '.config', 'CapivaraCW'),
    ]
    for p in pastas:
        if not os.path.isdir(p):
            continue
        for nome in os.listdir(p):
            if nome.upper() in ('MASTER.SCP', 'MASTER.DTA', 'MASTERDX.SCP'):
                return os.path.join(p, nome)
    return None


def _dif_uma(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


class Validador:
    def __init__(self):
        self.calls = set()
        self.arquivo = ''
        self.nivel = 'normal'
        self.vistos = {}            # indicativo -> quantas vezes foi decodificado
        self._por_tamanho = {}
        self._cache_parecidos = {}  # a busca no banco é cara: guarda o resultado
        self.versao = 0             # muda quando algo que afeta as cores muda

    # --------------------------------------------------------------- banco
    def carrega(self, caminho):
        calls = carrega(caminho)
        if len(calls) < 50:
            raise ValueError(f'O arquivo parece vazio ou não é um banco SCP ({len(calls)} indicativos).')
        self.calls = calls
        self.arquivo = caminho
        self._por_tamanho = {}
        self._cache_parecidos = {}
        self.versao += 1
        for c in calls:
            self._por_tamanho.setdefault(len(c), []).append(c)
        self._monta_indice()     # índice de busca rápida (menos de 1 s, uma vez)
        return len(calls)

    def _monta_indice(self):
        """Para cada indicativo, as versões com uma letra apagada. Dois indicativos a uma letra
        de distância (troca, falta ou sobra) sempre têm uma dessas versões em comum."""
        ind_ = {}
        for c in self.calls:
            for i in range(len(c)):
                ind_.setdefault((i, c[:i] + c[i + 1:]), []).append(c)
            ind_.setdefault((-1, c), []).append(c)
        self._indice = ind_

    @property
    def tem_banco(self):
        return bool(self.calls)

    def no_banco(self, call):
        return call in self.calls or ind.base(call) in self.calls

    def parecidos(self, call):
        """Indicativos do banco a 1 letra de distância (possível erro de decodificação)."""
        r = self._cache_parecidos.get(call)
        if r is None:
            if getattr(self, '_indice', None) is None:
                self._monta_indice()
            cand = set()
            for i in range(len(call)):
                apagado = call[:i] + call[i + 1:]
                cand.update(self._indice.get((i, apagado), ()))   # troca na posição i
                cand.update(self._indice.get((-1, apagado), ()))  # sobra uma letra em call
            for j in range(len(call) + 1):
                cand.update(self._indice.get((j, call), ()))      # falta uma letra em call
            r = sorted(c for c in cand if _dif_uma(c, call))
            if len(self._cache_parecidos) > 20000:
                self._cache_parecidos.clear()
            self._cache_parecidos[call] = r
        return r

    def define_nivel(self, nivel):
        if nivel != self.nivel:
            self.nivel = nivel
            self.versao += 1

    # --------------------------------------------------------------- avaliação
    def registra(self, call):
        n = self.vistos.get(call, 0) + 1
        self.vistos[call] = n
        if n <= 3:              # 2ª e 3ª vez podem mudar a cor (Normal / Agressiva)
            self.versao += 1
        if len(self.vistos) > 50000:   # sessão muito longa: esquece os vistos uma vez só
            self.vistos = {k: v for k, v in self.vistos.items() if v > 1}

    def avalia(self, call):
        """'confirmado' (no banco), 'provavel' (passou pela repetição) ou 'rejeitado'."""
        if not ind.eh_indicativo(call):
            return 'rejeitado'
        if self.tem_banco and self.no_banco(call):
            return 'confirmado'
        n = self.vistos.get(call, 0)
        nv = self.nivel
        if nv == 'minima':
            return 'provavel'
        if nv == 'normal':
            return 'provavel' if n >= 2 else 'rejeitado'
        if nv == 'agressiva':
            if n < 3:
                return 'rejeitado'
            if self.tem_banco and self.parecidos(call):
                return 'rejeitado'
            return 'provavel'
        return 'rejeitado'      # paranoica: só o banco

    def sugestao(self, call):
        """Se o indicativo não está no banco e existe exatamente um parecido, sugere ele."""
        if not self.tem_banco or self.no_banco(call):
            return None
        p = self.parecidos(call)
        return p[0] if len(p) == 1 else None
