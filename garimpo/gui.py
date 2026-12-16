"""Capivara Decoder CW — decodificador de um sinal, com filtros (PySide6, tema escuro)."""
import os
import queue
import traceback
import re
import sys
import time

import numpy as np
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF, Signal
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPen, QIcon, QFontMetricsF, QGuiApplication
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QGridLayout, QLabel, QToolBar,
    QComboBox, QPushButton, QSlider, QSpinBox, QDoubleSpinBox, QFileDialog, QDialog, QFormLayout,
    QDialogButtonBox, QMessageBox, QStatusBar, QFrame, QSizePolicy, QCheckBox, QLineEdit)

from . import __version__
from . import assistente
from . import indicativos as ind
from .simples import DecodificadorSimples, INCLINACOES
from .scp import Validador, NIVEIS, NOMES_NIVEIS, procura_automatica
from .i18n import _, IDIOMAS, idioma_do_sistema
from . import i18n
from . import licenca

VALIDADOR = Validador()


def registra_erro(msg):
    """Anota em erro.log (mesma pasta das configurações) sem incomodar o operador."""
    try:
        pasta = os.path.join(os.environ.get('APPDATA') or os.path.join(os.path.expanduser('~'), '.config'),
                             'CapivaraCW')
        os.makedirs(pasta, exist_ok=True)
        cam = os.path.join(pasta, 'erro.log')
        if os.path.exists(cam) and os.path.getsize(cam) > 1_000_000:
            os.replace(cam, cam + '.old')
        with open(cam, 'a', encoding='utf-8') as f:
            f.write(time.strftime('%Y-%m-%d %H:%M:%S  ') + msg.rstrip() + '\n')
    except Exception:
        pass


def estado_call(w):
    """None se não é indicativo; senão 'confirmado' / 'provavel' / 'rejeitado'."""
    if not ind.eh_indicativo(w):
        return None
    return VALIDADOR.avalia(w)

COR = {
    'fundo': '#0d1117', 'painel': '#151b24', 'borda': '#232c3a', 'texto': '#d7dde8',
    'fraco': '#7d8799', 'acento': '#2ee6a6', 'ambar': '#ffbf3c', 'call': '#ff7a6b',
    'rst': '#ff9ad5', 'chave': '#6cb6ff',
}

QSS = f"""
* {{ font-family: 'Segoe UI', 'Inter', 'DejaVu Sans', sans-serif; font-size: 10pt; }}
QMainWindow, QWidget {{ background: {COR['fundo']}; color: {COR['texto']}; }}
QToolBar {{ background: {COR['painel']}; border: none; border-bottom: 1px solid {COR['borda']};
           spacing: 8px; padding: 6px 10px; }}
QLabel {{ background: transparent; }}
QLabel#titulo {{ font-weight: 700; font-size: 12pt; }}
QLabel#rotulo {{ color: {COR['fraco']}; font-size: 8pt; font-weight: 600; letter-spacing: 1px; }}
QLabel#grande {{ font-family: 'Consolas', 'DejaVu Sans Mono', monospace; font-size: 22pt; font-weight: 700; }}
QFrame#cartao {{ background: {COR['painel']}; border: 1px solid {COR['borda']}; border-radius: 10px; }}
QFrame#cartao QWidget {{ background: transparent; }}
QPushButton {{ background: #1e2733; border: 1px solid {COR['borda']}; border-radius: 8px;
              padding: 6px 14px; color: {COR['texto']}; }}
QPushButton:hover {{ background: #263142; }}
QPushButton:checked {{ background: #12392f; border: 1px solid {COR['acento']}; color: {COR['acento']}; }}
QPushButton#iniciar {{ background: {COR['acento']}; color: #04140d; font-weight: 600; border: none; }}
QPushButton#iniciar[rodando="true"] {{ background: #ff5d5d; color: white; }}
QComboBox, QSpinBox, QDoubleSpinBox {{ background: #1a222d; border: 1px solid {COR['borda']};
              border-radius: 6px; padding: 4px 8px; color: {COR['texto']}; min-height: 22px; }}
QSpinBox#centro {{ font-family: 'Consolas', 'DejaVu Sans Mono', monospace; font-size: 14pt;
              font-weight: 700; color: {COR['acento']}; min-width: 90px; }}
QComboBox QAbstractItemView {{ background: #1a222d; color: {COR['texto']}; border: 1px solid {COR['borda']};
              selection-background-color: #24425a; selection-color: white; outline: 0; padding: 2px; }}
QComboBox QAbstractItemView::item {{ min-height: 24px; padding: 2px 8px; }}
QToolTip {{ background: #1a222d; color: {COR['texto']}; border: 1px solid {COR['borda']}; padding: 4px; }}
QMessageBox {{ background: {COR['painel']}; }}
QMessageBox QLabel {{ color: {COR['texto']}; }}
QSlider::groove:horizontal {{ height: 4px; background: {COR['borda']}; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: {COR['acento']}; width: 14px; margin: -6px 0; border-radius: 7px; }}
QStatusBar {{ background: {COR['painel']}; color: {COR['fraco']}; border-top: 1px solid {COR['borda']}; }}
QStatusBar QLabel {{ color: {COR['fraco']}; padding: 0 10px; }}
QDialog {{ background: {COR['painel']}; }}
QCheckBox {{ background: transparent; spacing: 8px; }}
QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid #4a5870; border-radius: 4px; background: #1a222d; }}
QCheckBox::indicator:checked {{ background: {COR['acento']}; border: 1px solid {COR['acento']}; }}
QRadioButton {{ background: transparent; spacing: 6px; }}
QRadioButton::indicator {{ width: 14px; height: 14px; border: 1px solid #4a5870; border-radius: 8px; background: #1a222d; }}
QRadioButton::indicator:checked {{ background: {COR['acento']}; border: 3px solid #1a222d; outline: 1px solid {COR['acento']}; }}
"""


def _lut():
    pontos = [(0.0, (6, 12, 24)), (0.35, (8, 52, 74)), (0.6, (18, 140, 140)),
              (0.8, (80, 230, 190)), (1.0, (250, 255, 240))]
    lut = np.zeros(256, np.uint32)
    for i in range(256):
        t = i / 255
        for (t0, c0), (t1, c1) in zip(pontos, pontos[1:]):
            if t0 <= t <= t1:
                k = (t - t0) / (t1 - t0)
                r, g, b = (int(c0[j] + k * (c1[j] - c0[j])) for j in range(3))
                lut[i] = 0xFF000000 | (r << 16) | (g << 8) | b
                break
    return lut


LUT = _lut()
FMAX = 3000.0   # Hz exibidos


# ---------------------------------------------------- espectro + cascata
class Painel(QWidget):
    """Espectro (em cima) e cascata (embaixo), frequência na horizontal.
    A vista fica centrada no filtro (o sinal aparece no meio da tela).
    Clique = sintoniza; roda = ajuste fino."""
    sintonizar = Signal(float)
    ajustar = Signal(float)

    ALT_ESPECTRO = 80
    ALT_ESCALA = 22

    def __init__(self):
        super().__init__()
        self.setMinimumHeight(120)
        self.setCursor(Qt.PointingHandCursor)
        self.linhas = 200
        self.buf = None
        self.pos = 0
        self.freqs = None
        self.ultimo = None
        self.centro, self.largura = 700.0, 200.0
        self.contraste, self.brilho = 30.0, 0.0
        self.span = 1000.0

    def configura(self, freqs):
        self.sel = np.where(freqs <= FMAX)[0]
        self.freqs = freqs[self.sel]
        self.buf = np.full((self.linhas, len(self.sel)), -200.0, np.float32)
        self.pos = 0

    def adiciona(self, linhas_db):
        if self.buf is None:
            return
        for l in linhas_db:
            self.pos = (self.pos - 1) % self.linhas
            self.buf[self.pos] = l[self.sel]
            self.ultimo = l[self.sel]

    def faixa(self):
        """Faixa de frequências visível, centrada no filtro."""
        span = min(self.span, FMAX)
        a = self.centro - span / 2
        a = min(max(a, 0.0), FMAX - span)
        return a, a + span

    def _x(self, f):
        a, b = self.faixa()
        return (f - a) / (b - a) * self.width()

    def paintEvent(self, ev):
        p = QPainter(self)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(6, 12, 24))
        topo = self.ALT_ESPECTRO
        alt_casc = h - topo - self.ALT_ESCALA
        a, b = self.faixa()
        p.fillRect(QRectF(0, 0, w, topo), QColor(COR['painel']))
        if self.buf is not None:
            k = np.where((self.freqs >= a) & (self.freqs <= b))[0]
            dados = np.concatenate([self.buf[self.pos:], self.buf[:self.pos]])[:, k]
            v = dados[dados > -150]
            if v.size:
                piso = float(np.percentile(v, 30))
                topo_db = float(np.percentile(v, 99.7))
            else:
                piso, topo_db = -60.0, -30.0
            lo = piso - 2 + self.brilho
            faixa_db = max(self.contraste, topo_db - lo + 2)   # nunca estoura em branco
            norm = np.clip((dados - lo) / faixa_db * 255, 0, 255).astype(np.uint8)
            img = np.ascontiguousarray(LUT[norm])
            qimg = QImage(img.data, img.shape[1], img.shape[0], 4 * img.shape[1], QImage.Format_RGB32)
            p.setRenderHint(QPainter.SmoothPixmapTransform, True)
            x0 = self._x(self.freqs[k[0]]) if k.size else 0
            x1 = self._x(self.freqs[k[-1]]) if k.size else w
            df = (self.freqs[1] - self.freqs[0]) / (b - a) * w
            p.drawImage(QRectF(x0 - df / 2, topo, x1 - x0 + df, alt_casc), qimg)
            self._ref = img
            if self.ultimo is not None and k.size:
                y = np.clip((self.ultimo[k] - lo) / faixa_db, 0, 1)
                xs = [self._x(f) for f in self.freqs[k]]
                pts = [QPointF(float(xx), float(topo - 4 - yy * (topo - 10))) for xx, yy in zip(xs, y)]
                p.setRenderHint(QPainter.Antialiasing)
                p.setPen(QPen(QColor(COR['acento']), 1.4))
                p.drawPolyline(pts)
                p.setRenderHint(QPainter.Antialiasing, False)
        else:
            p.setPen(QColor(COR['fraco']))
            p.drawText(QRectF(0, topo, w, alt_casc), Qt.AlignCenter, _('Clique em Iniciar para ouvir a placa de som'))

        # faixa do filtro
        x0 = self._x(self.centro - self.largura / 2)
        x1 = self._x(self.centro + self.largura / 2)
        cor = QColor(COR['ambar'])
        cor.setAlpha(28)
        p.fillRect(QRectF(x0, 0, max(x1 - x0, 2), topo), cor)
        cor.setAlpha(170)
        p.setPen(QPen(cor, 1))
        p.drawLine(QPointF(x0, 0), QPointF(x0, h - self.ALT_ESCALA))
        p.drawLine(QPointF(x1, 0), QPointF(x1, h - self.ALT_ESCALA))
        p.setPen(QPen(QColor(COR['ambar']), 1, Qt.DashLine))
        xc = self._x(self.centro)
        p.drawLine(QPointF(xc, 0), QPointF(xc, topo))

        # escala em Hz
        ye = h - self.ALT_ESCALA
        p.fillRect(QRectF(0, ye, w, self.ALT_ESCALA), QColor(COR['painel']))
        p.setFont(QFont('DejaVu Sans Mono', 8))
        span = b - a
        menor, maior = (10, 50) if span < 501 else ((50, 100) if span < 1001 else (100, 500))
        f = int(np.ceil(a / menor) * menor)
        while f <= b:
            x = self._x(f)
            gr = f % maior == 0
            p.setPen(QColor(COR['fraco'] if gr else COR['borda']))
            p.drawLine(QPointF(x, ye), QPointF(x, ye + (7 if gr else 4)))
            if gr and 20 < x < w - 20:
                p.setPen(QColor(COR['texto']))
                p.drawText(QRectF(x - 30, ye + 6, 60, 14), Qt.AlignCenter, f'{f}')
            f += menor
        p.setPen(QColor(COR['borda']))
        p.drawLine(0, topo, w, topo)
        if getattr(self, 'aviso', ''):
            f = QFont('DejaVu Sans', 11, QFont.Bold)
            p.setFont(f)
            r = QRectF(w / 2 - 260, topo + 12, 520, 30)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(217, 59, 59, 230))
            p.drawRoundedRect(r, 8, 8)
            p.setPen(QColor('white'))
            p.drawText(r, Qt.AlignCenter, '⚠  ' + self.aviso)

    def mousePressEvent(self, ev):
        a, b = self.faixa()
        self.sintonizar.emit(a + ev.position().x() / max(self.width(), 1) * (b - a))

    def wheelEvent(self, ev):
        passo = 50.0 if ev.modifiers() & Qt.ShiftModifier else 10.0
        self.ajustar.emit(passo if ev.angleDelta().y() > 0 else -passo)


# ---------------------------------------------------- fita de pontos e traços
class Fita(QWidget):
    """Mostra cada ponto e traço como chegou, com a letra e o código embaixo."""

    SEGUNDOS = 5.0

    def __init__(self):
        super().__init__()
        self.setMinimumHeight(96)
        self.dec = None

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(COR['painel']))
        y_barra = 34
        alt_barra = 16
        p.setPen(QPen(QColor(COR['borda']), 1))
        p.drawLine(QPointF(0, y_barra + alt_barra / 2), QPointF(w, y_barra + alt_barra / 2))
        d = self.dec
        if d is None:
            p.setPen(QColor(COR['fraco']))
            p.drawText(self.rect(), Qt.AlignCenter, _('Os pontos e traços aparecem aqui'))
            return
        ms = PASSO_FITA
        jan = self.SEGUNDOS * 1000 / ms          # quadros na janela
        agora = d.quadro_decodificador
        px = (w - 16) / jan

        def x(q):
            return w - 8 - (agora - q) * px

        cor = QColor(COR['acento'])
        p.setPen(Qt.NoPen)
        p.setBrush(cor)
        marcas = list(d.marcas)
        if d._ini_marca is not None:
            marcas.append((d._ini_marca, agora))
        for ini, fim in marcas:
            if agora - fim > jan:
                continue
            x0, x1 = max(x(ini), 0), x(fim)
            p.drawRoundedRect(QRectF(x0, y_barra, max(x1 - x0, 3), alt_barra), alt_barra / 2, alt_barra / 2)

        f_letra = QFont('DejaVu Sans Mono', 15, QFont.Bold)
        f_cod = QFont('DejaVu Sans Mono', 10)
        for ini, fim, c, cod in d.letras:
            if agora - fim > jan:
                continue
            xc = (x(ini) + x(fim)) / 2
            if xc < 10:
                continue
            p.setFont(f_letra)
            p.setPen(QColor(COR['call'] if c.isdigit() else COR['texto']))
            p.drawText(QRectF(xc - 40, y_barra + alt_barra + 6, 80, 26), Qt.AlignCenter, c)
            # código desenhado: ponto = bolinha, traço = barrinha
            larg = sum(6 if e == '.' else 16 for e in cod) + 5 * (len(cod) - 1)
            xx = xc - larg / 2
            yy = y_barra + alt_barra + 42
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(COR['ambar']))
            for e in cod:
                if e == '.':
                    p.drawEllipse(QPointF(xx + 3, yy), 3, 3)
                    xx += 6 + 5
                else:
                    p.drawRoundedRect(QRectF(xx, yy - 3, 16, 6), 3, 3)
                    xx += 16 + 5
        p.setPen(QColor(COR['fraco']))
        p.setFont(QFont('DejaVu Sans', 8, QFont.Bold))
        p.drawText(QRectF(10, 6, 300, 16), Qt.AlignLeft, _('PONTOS E TRAÇOS'))


PASSO_FITA = 5.0


# ---------------------------------------------------- linha decodificada
PALAVRAS = {'CQ', 'DE', 'TEST', 'TU', 'K', 'BK', 'QRZ', 'QRL', 'PSE', 'R', '73', 'GL', 'UR', 'DX', 'RST'}
RST = re.compile(r'^[1-5][1-9N][1-9N]$')


class LinhaTexto(QWidget):
    """Uma única linha de texto que corre da direita para a esquerda.
    Clique num indicativo = envia ao N1MM."""
    indicativo_clicado = Signal(str)

    def __init__(self):
        super().__init__()
        self._calls = []          # (x0, x1, indicativo) da última pintura
        self.setMouseTracking(True)
        self.texto = ''
        self.fonte = QFont('Consolas')
        self.fonte.setStyleHint(QFont.Monospace)
        self.fonte.setPointSize(24)
        self.fonte.setBold(True)
        self.setMinimumHeight(56)

    def adiciona(self, c):
        self.texto = (self.texto + c)[-400:]
        self.update()

    def limpa(self):
        self.texto = ''
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.TextAntialiasing)
        p.setFont(self.fonte)
        fm = QFontMetricsF(self.fonte)
        cw = fm.horizontalAdvance('M')
        n = max(1, int((self.width() - 24) / cw))
        vis = self.texto[-n:]
        x = self.width() - 12 - len(vis) * cw
        y = (self.height() + fm.ascent() - fm.descent()) / 2
        # colore palavra a palavra
        i = 0
        self._calls = []
        palavras = re.split(r'( )', vis)
        for w in palavras:
            if not w:
                continue
            est = estado_call(w) if w != ' ' else None
            if w == ' ':
                cor = COR['texto']
            elif est in ('confirmado', 'provavel'):
                cor = COR['call']
            elif est == 'rejeitado':
                cor = '#8a93a3'      # parece indicativo, mas não passou na validação
            elif RST.match(w):
                cor = COR['rst']
            elif w in PALAVRAS:
                cor = COR['chave']
            elif '*' in w:
                cor = '#5c6677'
            else:
                cor = COR['texto']
            p.setPen(QColor(cor))
            p.drawText(QPointF(x + i * cw, y), w)
            if est in ('confirmado', 'provavel'):
                x0 = x + i * cw
                self._calls.append((x0, x0 + len(w) * cw, w))
                # sublinhado cheio = confirmado no banco SCP; pontilhado = só pela repetição
                p.setPen(QPen(QColor(COR['call']), 2 if est == 'confirmado' else 1.5,
                              Qt.SolidLine if est == 'confirmado' else Qt.DotLine))
                p.drawLine(QPointF(x0, y + 5), QPointF(x0 + len(w) * cw, y + 5))
            i += len(w)
        # cursor piscante
        if int(time.time() * 2) % 2:
            p.fillRect(QRectF(self.width() - 10, y - fm.ascent() * 0.8, 3, fm.ascent()), QColor(COR['acento']))


# ---------------------------------------------------- layout que quebra linha
from PySide6.QtWidgets import QLayout, QTextBrowser, QSplitter
from PySide6.QtCore import QRect, QSize, QPoint


class FluxoLayout(QLayout):
    """Coloca os cartões lado a lado e quebra linha quando a janela fica estreita."""

    def __init__(self, parent=None, espaco=10):
        super().__init__(parent)
        self._itens = []
        self._esp = espaco

    def addItem(self, item):
        self._itens.append(item)

    def count(self):
        return len(self._itens)

    def itemAt(self, i):
        return self._itens[i] if 0 <= i < len(self._itens) else None

    def takeAt(self, i):
        return self._itens.pop(i) if 0 <= i < len(self._itens) else None

    def expandingDirections(self):
        return Qt.Orientations(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return self._arruma(QRect(0, 0, w, 0), True)

    def setGeometry(self, r):
        super().setGeometry(r)
        self._arruma(r, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        s = QSize()
        for it in self._itens:
            s = s.expandedTo(it.minimumSize())
        m = self.contentsMargins()
        return s + QSize(m.left() + m.right(), m.top() + m.bottom())

    def _arruma(self, r, so_medir):
        x, y, alt_linha = r.x(), r.y(), 0
        for it in self._itens:
            if it.widget() is not None and not it.widget().isVisible() and not so_medir:
                continue
            h = it.sizeHint()
            if x + h.width() > r.right() + 1 and alt_linha > 0:
                x = r.x()
                y += alt_linha + self._esp
                alt_linha = 0
            if not so_medir:
                it.setGeometry(QRect(QPoint(x, y), h))
            x += h.width() + self._esp
            alt_linha = max(alt_linha, h.height())
        return y + alt_linha - r.y()


class CaixaFluxo(QWidget):
    """Widget cuja altura acompanha a quebra de linha dos cartões."""

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self._ajusta()

    def showEvent(self, ev):
        super().showEvent(ev)
        self._ajusta()

    def _ajusta(self):
        lay = self.layout()
        if lay is not None:
            h = lay.heightForWidth(max(self.width(), 200))
            if h > 0 and h != self.maximumHeight():
                self.setFixedHeight(h)
            # o divisor às vezes reserva espaço demais: devolve o excesso aos vizinhos
            sp = self.parent()
            if isinstance(sp, QSplitter):
                tam = sp.sizes()
                i = sp.indexOf(self)
                sobra = tam[i] - h
                if sobra > 2:
                    tam[i] = h
                    alvo = next((k for k in (0, len(tam) - 1) if k != i and sp.widget(k).isVisible()), None)
                    if alvo is not None:
                        tam[alvo] += sobra
                    QTimer.singleShot(0, lambda t=tam: sp.setSizes(t))


# ---------------------------------------------------- histórico de texto
class Historico(QTextBrowser):
    """Texto decodificado que fica: uma linha por "rodada", com hora.
    Indicativos são links: clique = envia ao N1MM."""
    indicativo_clicado = Signal(str)

    PAUSA_NOVA_LINHA = 2.5   # segundos sem caractere = nova linha

    def __init__(self):
        super().__init__()
        self.setOpenLinks(False)
        self.setOpenExternalLinks(False)
        self.anchorClicked.connect(lambda url: self.indicativo_clicado.emit(url.toString().split(':', 1)[-1]))
        self.linhas = []       # [hora, texto]
        self.ultimo = 0.0
        self.sujo = False
        self._html_linha = {}  # (hora, texto, versão do validador) -> html já pronto
        self._t_desenho = 0.0
        self.setMinimumHeight(60)
        self.setPlaceholderText(_('O texto decodificado fica guardado aqui. Clique num indicativo para mandar ao N1MM.'))

    def adiciona(self, c):
        agora = time.time()
        nova = (not self.linhas
                or (agora - self.ultimo > self.PAUSA_NOVA_LINHA and self.linhas[-1][1].strip())
                or (c == ' ' and len(self.linhas[-1][1]) > 100))
        if nova:
            self.linhas.append([time.strftime('%H:%M:%S'), ''])
            self.linhas = self.linhas[-400:]
            self.ultimo = agora
            if c == ' ':          # linha nova não começa com espaço
                self.sujo = True
                return
        self.linhas[-1][1] += c
        self.ultimo = agora
        self.sujo = True

    def limpa(self):
        self.linhas = []
        self.sujo = True

    def texto_puro(self):
        return '\n'.join(f'{h}  {t.strip()}' for h, t in self.linhas if t.strip())

    INTERVALO = 0.25   # redesenha no máximo 4 vezes por segundo

    def redesenha(self, forcar=False):
        if not self.sujo:
            return
        agora = time.perf_counter()
        if not forcar and agora - self._t_desenho < self.INTERVALO:
            return
        self._t_desenho = agora
        self.sujo = False
        barra = self.verticalScrollBar()
        no_fim = barra.value() >= barra.maximum() - 4
        v = VALIDADOR.versao
        cache = {}
        partes = []
        for hora, txt in self.linhas:
            if not txt.strip():
                continue
            chave = (hora, txt, v)
            html = self._html_linha.get(chave)
            if html is None:
                html = self._linha_html(hora, txt)
            cache[chave] = html
            partes.append(html)
        self._html_linha = cache      # só o que ainda está na tela (não cresce)
        self.setHtml(f'<div style="font-family:Consolas,\'DejaVu Sans Mono\',monospace; font-size:13pt; '
                     f'color:{COR["texto"]}">{"".join(partes)}</div>')
        if no_fim:
            barra.setValue(barra.maximum())

    def _linha_html(self, hora, txt):
        ws = []
        for w in txt.split(' '):
            if not w:
                continue
            e = w.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            est = estado_call(w)
            if est == 'confirmado':
                ws.append(f'<a href="call:{w}" style="color:{COR["call"]}; text-decoration:underline;"><b>{e}</b></a>'
                          f'<span style="color:{COR["acento"]}; font-size:9pt">✓</span>')
            elif est == 'provavel':
                ws.append(f'<a href="call:{w}" style="color:{COR["call"]}; text-decoration:none;"><b>{e}</b></a>')
            elif est == 'rejeitado':
                sug = VALIDADOR.sugestao(w)
                extra = f'<span style="color:{COR["fraco"]}; font-size:9pt">({sug}?)</span>' if sug else ''
                ws.append(f'<span style="color:#8a93a3">{e}</span>{extra}')
            elif RST.match(w):
                ws.append(f'<span style="color:{COR["rst"]}">{e}</span>')
            elif w in PALAVRAS:
                ws.append(f'<span style="color:{COR["chave"]}">{e}</span>')
            elif '*' in w:
                ws.append(f'<span style="color:#5c6677">{e}</span>')
            else:
                ws.append(e)
        return (f'<div style="margin:2px 0"><span style="color:{COR["fraco"]}; font-size:9pt">{hora}</span>'
                f'&nbsp;&nbsp;{" ".join(ws)}</div>')


def _linha_mouse(self, ev):
    x = ev.position().x()
    for x0, x1, c in self._calls:
        if x0 <= x <= x1:
            return c
    return None


LinhaTexto._call_em = _linha_mouse
LinhaTexto.mousePressEvent = lambda self, ev: (self.indicativo_clicado.emit(c) if (c := self._call_em(ev)) else None)
LinhaTexto.mouseMoveEvent = lambda self, ev: self.setCursor(
    Qt.PointingHandCursor if self._call_em(ev) else Qt.ArrowCursor)


# ---------------------------------------------------- LED de manipulação
class Led(QWidget):
    def __init__(self):
        super().__init__()
        self.aceso = False
        self.setFixedSize(30, 30)

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        c = QColor(COR['acento'] if self.aceso else '#22303a')
        if self.aceso:
            g = QColor(c)
            g.setAlpha(70)
            p.setPen(Qt.NoPen)
            p.setBrush(g)
            p.drawEllipse(QPointF(15, 15), 14, 14)
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawEllipse(QPointF(15, 15), 9, 9)


class Barra(QWidget):
    """Barra horizontal de nível (SNR)."""

    def __init__(self, maximo=40):
        super().__init__()
        self.valor, self.maximo, self.marca = 0.0, maximo, None
        self.setFixedHeight(10)
        self.setMinimumWidth(120)

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor('#22303a'))
        p.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), 5, 5)
        k = min(1.0, max(0.0, self.valor / self.maximo))
        p.setBrush(QColor(COR['acento'] if self.marca is None or self.valor >= self.marca else COR['ambar']))
        p.drawRoundedRect(QRectF(0, 0, self.width() * k, self.height()), 5, 5)
        if self.marca is not None:
            xm = self.width() * min(1, self.marca / self.maximo)
            p.setPen(QPen(QColor('white'), 2))
            p.drawLine(QPointF(xm, -1), QPointF(xm, self.height() + 1))


class MedidorNivel(QWidget):
    """Barra de nível de entrada em dBFS: verde = bom, âmbar = fraco, vermelho = saturando."""

    def __init__(self):
        super().__init__()
        self.pico = -120.0
        self.setFixedHeight(10)
        self.setMinimumWidth(110)

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor('#22303a'))
        p.drawRoundedRect(QRectF(0, 0, w, h), 5, 5)
        k = min(1.0, max(0.0, (self.pico + 60) / 60))
        cor = '#ff5d5d' if self.pico > -3 else (COR['acento'] if self.pico > -30 else COR['ambar'])
        p.setBrush(QColor(cor))
        p.drawRoundedRect(QRectF(0, 0, w * k, h), 5, 5)
        # faixa ideal (-20 a -6 dBFS)
        p.setPen(QPen(QColor(255, 255, 255, 140), 1))
        for db in (-20, -6):
            x = w * (db + 60) / 60
            p.drawLine(QPointF(x, -1), QPointF(x, h + 1))


def _cartao(titulo, *widgets, horizontal=True):
    f = QFrame()
    f.setObjectName('cartao')
    v = QVBoxLayout(f)
    v.setContentsMargins(12, 8, 12, 10)
    v.setSpacing(6)
    r = QLabel(titulo.upper())
    r.setObjectName('rotulo')
    v.addWidget(r)
    linha = QHBoxLayout() if horizontal else QVBoxLayout()
    linha.setSpacing(6)
    for w in widgets:
        linha.addWidget(w)
    v.addLayout(linha)
    return f


def _pasta_documentos():
    """Pasta Documentos do usuário (no Linux pode se chamar 'Documentos')."""
    if sys.platform.startswith('linux'):
        try:
            import subprocess
            r = subprocess.run(['xdg-user-dir', 'DOCUMENTS'], capture_output=True, text=True, timeout=3)
            if r.returncode == 0 and r.stdout.strip() and os.path.isdir(r.stdout.strip()):
                return r.stdout.strip()
        except Exception:
            pass
    return os.path.join(os.path.expanduser('~'), 'Documents')


# ---------------------------------------------------- configurações
class DialogoLicenca(QDialog):
    """Pede indicativo + chave. 'expirado' = o teste acabou (Cancelar fecha o programa)."""

    def __init__(self, cfg, situacao, dias=0, pai=None):
        super().__init__(pai)
        self.cfg = cfg
        self.setWindowTitle(_('Licença do Capivara Decoder CW'))
        self.setMinimumWidth(520)
        v = QVBoxLayout(self)
        if situacao == 'expirado':
            t = _('O período de teste de {} dias terminou.').format(licenca.DIAS_TESTE)
        else:
            t = _('Período de teste: faltam {} dia(s).').format(dias)
        topo = QLabel(f'<b style="font-size:15px">{t}</b>')
        v.addWidget(topo)
        info = QLabel(_('Para continuar usando, digite o seu indicativo e a chave de licença que você recebeu.\n'
                        'A chave vale para o seu indicativo, em qualquer computador.'))
        info.setWordWrap(True)
        v.addWidget(info)
        f = QFormLayout()
        self.ed_call = QLineEdit(cfg.get('licenca_call', '') or cfg.get('indicativo', ''))
        self.ed_call.setPlaceholderText('PY2XXX')
        self.ed_chave = QLineEdit(cfg.get('licenca_chave', ''))
        self.ed_chave.setPlaceholderText('XXXXX-XXXXX-XXXXX-…')
        f.addRow(_('Indicativo'), self.ed_call)
        f.addRow(_('Chave de licença'), self.ed_chave)
        v.addLayout(f)
        self.msg = QLabel('')
        self.msg.setStyleSheet(f"color: {COR['call']};")
        v.addWidget(self.msg)
        bb = QHBoxLayout()
        bb.addStretch(1)
        ok = QPushButton(_('Ativar'))
        ok.setObjectName('primario')
        ok.clicked.connect(self._ativa)
        cancela = QPushButton(_('Sair do programa') if situacao == 'expirado' else _('Continuar o teste'))
        cancela.clicked.connect(self.reject)
        bb.addWidget(cancela)
        bb.addWidget(ok)
        v.addLayout(bb)

    def _ativa(self):
        call, chave = self.ed_call.text(), self.ed_chave.text()
        if licenca.chave_valida(call, chave):
            self.cfg['licenca_call'] = licenca.normaliza_call(call)
            self.cfg['licenca_chave'] = chave.strip().upper()
            assistente.salva(self.cfg)
            QMessageBox.information(self, _('Licença'), _('Licença ativada para {}. Obrigado e 73!').format(
                licenca.normaliza_call(call)))
            self.accept()
        else:
            self.msg.setText(_('Chave inválida para este indicativo. Confira as letras e tente de novo.'))


class DialogoConfig(QDialog):
    def __init__(self, cfg, parent=None):
        super().__init__(parent)
        self.setWindowTitle(_('Configurações'))
        self.setMinimumWidth(460)
        f = QFormLayout(self)
        self.idioma = QComboBox()
        for cod, nome in IDIOMAS.items():
            self.idioma.addItem(nome, cod)
        k = self.idioma.findData(cfg.get('idioma') or i18n.atual())
        self.idioma.setCurrentIndex(max(0, k))
        f.addRow('Idioma / Language', self.idioma)
        self.placa = QComboBox()
        try:
            import sounddevice as sd
            for i, d in enumerate(sd.query_devices()):
                if d['max_input_channels'] > 0:
                    api = sd.query_hostapis(d['hostapi'])['name']
                    self.placa.addItem(f"{i}: {d['name']} ({api})", str(i))
        except Exception as e:
            self.placa.addItem(_('(placas indisponíveis: {})').format(e), '')
        k = self.placa.findData(cfg.get('placa', ''))
        if k >= 0:
            self.placa.setCurrentIndex(k)
        self.taxa = QComboBox()
        for t in ('8000', '11025', '12000', '22050', '44100', '48000'):
            self.taxa.addItem(t)
        self.taxa.setCurrentText(cfg.get('taxa', '48000'))
        f.addRow(_('Placa de som (entrada)'), self.placa)
        f.addRow(_('Taxa de amostragem (Hz)'), self.taxa)

        tit = QLabel(_('INTEGRAÇÃO COM O N1MM LOGGER+'))
        tit.setObjectName('rotulo')
        tit.setContentsMargins(0, 14, 0, 2)
        f.addRow(tit)
        self.ck_digitar = QCheckBox(_('Clique no indicativo digita na janela de entrada do N1MM'))
        self.ck_digitar.setChecked(cfg.get('n1mm_digitar', '1') == '1')
        self.ck_limpar = QCheckBox(_('Limpar os campos antes (Alt+W), cursor no Call'))
        self.ck_limpar.setChecked(cfg.get('n1mm_limpar', '1') == '1')
        self.ck_spot = QCheckBox(_('Também enviar spot por Telnet (bandmap do N1MM)'))
        self.ck_spot.setChecked(cfg.get('n1mm_spot', '0') == '1')
        self.telnet = QSpinBox()
        self.telnet.setRange(1024, 65535)
        self.telnet.setValue(int(cfg.get('telnet', '7300') or 7300))
        self.call = QLineEdit(cfg.get('indicativo', ''))
        self.call.setPlaceholderText(_('ex.: PY2XXX'))
        self.ck_udp = QCheckBox(_('Pegar a frequência do rádio pelo N1MM (UDP RadioInfo)'))
        self.ck_udp.setChecked(cfg.get('n1mm_udp', '0') == '1')
        self.udp = QSpinBox()
        self.udp.setRange(1024, 65535)
        self.udp.setValue(int(cfg.get('udp_porta', '12060') or 12060))
        f.addRow(self.ck_digitar)
        f.addRow(self.ck_limpar)
        f.addRow(self.ck_spot)
        f.addRow(_('Porta Telnet do Capivara'), self.telnet)
        f.addRow(_('Seu indicativo (nos spots)'), self.call)
        f.addRow(self.ck_udp)
        f.addRow(_('Porta UDP do RadioInfo'), self.udp)
        dica = QLabel(_('No N1MM: Window › Telnet › Clusters › Edit list: "Capivara  localhost:7300".\n'
                        'Config › Configure Ports › Broadcast Data: marque "Radio" em 127.0.0.1:12060.'))
        dica.setStyleSheet(f"color:{COR['fraco']}; font-size:8pt;")
        f.addRow(dica)

        tit2 = QLabel(_('VALIDAÇÃO DE INDICATIVOS (SUPER CHECK PARTIAL)'))
        tit2.setObjectName('rotulo')
        tit2.setContentsMargins(0, 14, 0, 2)
        f.addRow(tit2)
        from PySide6.QtWidgets import QRadioButton, QButtonGroup
        self.grupo_val = QButtonGroup(self)
        linha_val = QHBoxLayout()
        for i, nv in enumerate(NIVEIS):
            rb = QRadioButton(_(NOMES_NIVEIS[nv]))
            rb.setChecked(cfg.get('validacao', 'normal') == nv)
            self.grupo_val.addButton(rb, i)
            linha_val.addWidget(rb)
        cx = QWidget()
        cx.setLayout(linha_val)
        f.addRow(_('Nível'), cx)
        self.scp = QLineEdit(cfg.get('scp_arquivo', ''))
        self.scp.setPlaceholderText(_('MASTER.SCP ou MASTER.DTA'))
        bt_scp = QPushButton('📁')
        bt_scp.setFixedWidth(40)
        bt_scp.setToolTip(_('Escolher o arquivo do banco'))
        bt_scp.clicked.connect(self._escolhe_scp)
        bt_auto = QPushButton(_('Procurar no N1MM'))
        bt_auto.clicked.connect(self._procura_scp)
        lscp = QHBoxLayout()
        lscp.addWidget(self.scp, 1)
        lscp.addWidget(bt_scp)
        lscp.addWidget(bt_auto)
        cx2 = QWidget()
        cx2.setLayout(lscp)
        f.addRow(_('Arquivo do banco'), cx2)
        n = len(VALIDADOR.calls)
        self.lb_scp = QLabel(_('{} indicativos carregados').format(f'{n:,}'.replace(',', '.')) if n
                             else _('nenhum banco carregado'))
        self.lb_scp.setStyleSheet(f"color:{COR['fraco']}; font-size:8pt;")
        f.addRow(self.lb_scp)
        dica2 = QLabel(_('Mínima: qualquer formato de indicativo · Normal: no banco ou decodificado 2×\n'
                         'Agressiva: no banco ou 3× (e não "quase igual" a um do banco) · Paranoica: só o banco.\n'
                         'O N1MM baixa o banco em Tools › Download latest check partial file.'))
        dica2.setStyleSheet(f"color:{COR['fraco']}; font-size:8pt;")
        f.addRow(dica2)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText(_('Salvar'))
        bb.button(QDialogButtonBox.Cancel).setText(_('Cancelar'))
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def _escolhe_scp(self):
        cam = QFileDialog.getOpenFileName(self, _('Banco Super Check Partial'), '',
                                          _('Super Check Partial (*.scp *.dta *.SCP *.DTA);;Todos (*.*)'))[0]
        if cam:
            self.scp.setText(cam)
            self.lb_scp.setText(_('será carregado ao salvar'))

    def _procura_scp(self):
        cam = procura_automatica()
        if cam:
            self.scp.setText(cam)
            self.lb_scp.setText(_('encontrado: {}').format(cam))
        else:
            self.lb_scp.setText(_('não achei o banco do N1MM (Documentos › N1MM Logger+ › SupportFiles)'))

    def valores(self, base):
        c = dict(base)
        c['validacao'] = NIVEIS[max(0, self.grupo_val.checkedId())]
        c['scp_arquivo'] = self.scp.text().strip()
        c['idioma'] = self.idioma.currentData() or ''
        c.update(placa=self.placa.currentData() or '', taxa=self.taxa.currentText(),
                 n1mm_digitar='1' if self.ck_digitar.isChecked() else '0',
                 n1mm_limpar='1' if self.ck_limpar.isChecked() else '0',
                 n1mm_spot='1' if self.ck_spot.isChecked() else '0',
                 telnet=str(self.telnet.value()), indicativo=self.call.text().strip().upper(),
                 n1mm_udp='1' if self.ck_udp.isChecked() else '0', udp_porta=str(self.udp.value()))
        return c


# ---------------------------------------------------- janela principal
PADRAO = {'placa': '', 'taxa': '48000', 'zoom': '1000', 'auto_nivel': '1', 'centro': '700', 'largura': '200', 'inclinacao': 'normal',
          'redutor': '0', 'afc': '0', 'sq': '0', 'wpm': '0',
          'n1mm_digitar': '1', 'n1mm_limpar': '1', 'n1mm_spot': '0', 'telnet': '7300', 'indicativo': '',
          'n1mm_udp': '0', 'udp_porta': '12060', 'topo': '0', 'compacto': '0', 'geometria': '', 'divisao': '',
          'validacao': 'normal', 'scp_arquivo': '', 'idioma': '',
          'licenca_call': '', 'licenca_chave': ''}
LARGURAS = [50, 100, 150, 200, 300, 500, 1000]


class Janela(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(1200, 760)
        self.cfg = dict(PADRAO)
        salvo = assistente.carrega() or {}
        self.cfg.update({k: v for k, v in salvo.items() if k in PADRAO})
        self._atualiza_titulo()
        self.dec = None
        self.fila = queue.Queue()
        self.stream = None
        self.arquivo = None
        self.velocidade = 1
        self.rodando = False
        self.carga = 0.0
        self._t_bloco = 0.0        # hora do último bloco que chegou da placa (vigia do áudio)
        self._reaberturas = 0
        self._t_aviso_atraso = 0.0
        self.telnet = None
        self.radio = None
        from .volume_entrada import VolumeEntrada, AutoNivel
        self.vol = VolumeEntrada()
        self.auto = AutoNivel()
        self._t_auto = 0.0
        self._monta()
        self._palavra = ''
        self._restaura_janela()
        self._inicia_integracao()
        self._carrega_scp()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tique)
        self.timer.start(30)

    # ------------------------------------------------------------- montagem
    def _monta(self):
        tb = QToolBar()
        tb.setMovable(False)
        self.addToolBar(tb)
        img = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capivara.png')
        if os.path.exists(img):
            from PySide6.QtGui import QPixmap
            ic = QLabel()
            ic.setPixmap(QPixmap(img).scaled(34, 34, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            tb.addWidget(ic)
        logo = QLabel('CAPIVARA DECODER CW')
        logo.setObjectName('titulo')
        self._acao_logo = tb.addWidget(logo)
        tb.addSeparator()
        self.bt_iniciar = QPushButton(_('▶  Iniciar'))
        self.bt_iniciar.setObjectName('iniciar')
        self.bt_iniciar.clicked.connect(self.alterna)
        tb.addWidget(self.bt_iniciar)
        bt_arq = QPushButton(_('WAV…'))
        bt_arq.setToolTip(_('Abrir uma gravação WAV'))
        bt_arq.clicked.connect(lambda: self.abre_arquivo())
        self._acoes_arquivo = [tb.addWidget(bt_arq)]
        self.vel = QComboBox()
        self.vel.addItems(['1×', '2×', '4×'])
        self.vel.setToolTip(_('Velocidade de reprodução do arquivo WAV'))
        self.vel.currentIndexChanged.connect(lambda i: setattr(self, 'velocidade', 2 ** i))
        self._acoes_arquivo.append(tb.addWidget(self.vel))
        tb.addSeparator()
        self._acoes_zoom = [tb.addWidget(QLabel(_('Zoom')))]
        self.cb_zoom = QComboBox()
        for z in (300, 500, 1000, 2000, 3000):
            self.cb_zoom.addItem(f'{z} Hz', z)
        self.cb_zoom.setCurrentIndex(max(0, self.cb_zoom.findData(int(self.cfg.get('zoom', '1000')))))
        self.cb_zoom.setToolTip(_('Largura da cascata, sempre centrada no sinal'))
        self.cb_zoom.currentIndexChanged.connect(self._zoom)
        self._acoes_zoom.append(tb.addWidget(self.cb_zoom))
        self.bt_grava = QPushButton(_('● Gravar'))
        self.bt_grava.setCheckable(True)
        self.bt_grava.setToolTip(_('Grava o áudio que está entrando num arquivo WAV (Documentos\\CapivaraCW)'))
        self.bt_grava.toggled.connect(self._grava)
        tb.addWidget(self.bt_grava)
        bt_cfg = QPushButton(_('⚙  Configurações'))
        bt_cfg.clicked.connect(self.configuracoes)
        tb.addWidget(bt_cfg)
        self.bt_licenca = QPushButton(_('🔑  Ativar'))
        self.bt_licenca.setToolTip(_('Digitar a chave de licença'))
        self.bt_licenca.clicked.connect(self.ativar_licenca)
        tb.addWidget(self.bt_licenca)
        self.bt_licenca.setVisible(licenca.estado(self.cfg)[0] != 'licenciado')
        esp = QWidget()
        esp.setStyleSheet('background: transparent;')
        esp.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        tb.addWidget(esp)
        lb_b = QLabel('☀')
        lb_b.setToolTip(_('Brilho da cascata'))
        self._acoes_cascata = [tb.addWidget(lb_b)]
        self.sl_brilho = QSlider(Qt.Horizontal)
        self.sl_brilho.setRange(-20, 20)
        self.sl_brilho.setFixedWidth(60)
        self.sl_brilho.setToolTip(_('Brilho da cascata'))
        self._acoes_cascata.append(tb.addWidget(self.sl_brilho))
        lb_c = QLabel('◐')
        lb_c.setToolTip(_('Contraste da cascata'))
        self._acoes_cascata.append(tb.addWidget(lb_c))
        self.sl_contr = QSlider(Qt.Horizontal)
        self.sl_contr.setRange(10, 60)
        self.sl_contr.setValue(30)
        self.sl_contr.setFixedWidth(60)
        self.sl_contr.setToolTip(_('Contraste da cascata'))
        self._acoes_cascata.append(tb.addWidget(self.sl_contr))
        self.bt_compacto = QPushButton(_('Compacto'))
        self.bt_compacto.setCheckable(True)
        self.bt_compacto.setToolTip(_('Esconde a cascata e a fita: fica só controles e texto (bom ao lado do N1MM)'))
        self.bt_compacto.toggled.connect(self._compacto)
        tb.addWidget(self.bt_compacto)
        self.bt_topo = QPushButton(_('📌 No topo'))
        self.bt_topo.setCheckable(True)
        self.bt_topo.setToolTip(_('Mantém o Capivara por cima das janelas do N1MM'))
        self.bt_topo.toggled.connect(self._topo)
        tb.addWidget(self.bt_topo)

        self.divisor = QSplitter(Qt.Vertical)
        self.divisor.setChildrenCollapsible(False)
        self.divisor.setHandleWidth(8)

        # espectro + cascata
        self.painel = Painel()
        self.painel.sintonizar.connect(self._sintoniza)
        self.painel.ajustar.connect(lambda d: self._sintoniza(self.sp_centro.value() + d))
        moldura = QFrame()
        moldura.setObjectName('cartao')
        lm = QVBoxLayout(moldura)
        lm.setContentsMargins(1, 1, 1, 1)
        lm.addWidget(self.painel)
        self.moldura_cascata = moldura
        self.divisor.addWidget(moldura)

        self.fita = Fita()
        moldura2 = QFrame()
        moldura2.setObjectName('cartao')
        lf = QVBoxLayout(moldura2)
        lf.setContentsMargins(1, 1, 1, 1)
        lf.addWidget(self.fita)
        self.moldura_fita = moldura2
        self.divisor.addWidget(moldura2)

        # --- filtros
        self.sp_centro = QSpinBox()
        self.sp_centro.setObjectName('centro')
        self.sp_centro.setRange(100, int(FMAX))
        self.sp_centro.setSingleStep(10)
        self.sp_centro.setSuffix(' Hz')
        self.sp_centro.setValue(int(float(self.cfg['centro'])))
        self.sp_centro.valueChanged.connect(self._filtros_mudaram)

        self.cb_largura = QComboBox()
        for l in LARGURAS:
            self.cb_largura.addItem(f'{l} Hz', l)
        self.cb_largura.setCurrentIndex(max(0, self.cb_largura.findData(int(float(self.cfg['largura'])))))
        self.cb_largura.currentIndexChanged.connect(self._filtros_mudaram)

        self.cb_incl = QComboBox()
        for t in INCLINACOES:
            self.cb_incl.addItem(_(t.capitalize()), t)
        self.cb_incl.setCurrentIndex(max(0, self.cb_incl.findData(self.cfg['inclinacao'])))
        self.cb_incl.setToolTip(_('Suave: menos "eco" no sinal. Abrupta: corta melhor sinais vizinhos.'))
        self.cb_incl.currentIndexChanged.connect(self._filtros_mudaram)

        self.bt_afc = QPushButton(_('AFC'))
        self.bt_afc.setCheckable(True)
        self.bt_afc.setChecked(self.cfg['afc'] == '1')
        self.bt_afc.setToolTip(_('O filtro acompanha o sinal automaticamente se ele derivar'))
        self.bt_afc.toggled.connect(self._filtros_mudaram)

        self.bt_nb = QPushButton(_('Redutor de ruído'))
        self.bt_nb.setCheckable(True)
        self.bt_nb.setChecked(self.cfg['redutor'] == '1')
        self.bt_nb.setToolTip(_('Corta estalos e ruído impulsivo antes do filtro'))
        self.bt_nb.toggled.connect(self._filtros_mudaram)

        self.sl_sq = QSlider(Qt.Horizontal)
        self.sl_sq.setRange(0, 15)
        self.sl_sq.setValue(int(float(self.cfg['sq'])))
        self.sl_sq.setMinimumWidth(110)
        self.lb_sq = QLabel()
        self.lb_sq.setMinimumWidth(42)
        self.sl_sq.valueChanged.connect(self._filtros_mudaram)

        self.sp_wpm = QSpinBox()
        self.sp_wpm.setRange(0, 60)
        self.sp_wpm.setSpecialValueText(_('Auto'))
        self.sp_wpm.setSuffix(' WPM')
        self.sp_wpm.setValue(int(self.cfg['wpm']))
        self.sp_wpm.setToolTip(_('Auto: aprende a velocidade sozinho. Ou fixe um valor.'))
        self.sp_wpm.valueChanged.connect(self._filtros_mudaram)

        caixa_filtros = CaixaFluxo()
        filtros = FluxoLayout(caixa_filtros, 10)
        # --- entrada (volume de gravação da placa)
        self.sl_vol = QSlider(Qt.Horizontal)
        self.sl_vol.setRange(0, 100)
        self.sl_vol.setMinimumWidth(110)
        self.sl_vol.setEnabled(False)
        self.sl_vol.setToolTip(_('Volume de gravação da placa (o mesmo das Configurações de Som do Windows)'))
        self.sl_vol.valueChanged.connect(self._volume_manual)
        self.lb_vol = QLabel('–')
        self.lb_vol.setMinimumWidth(44)
        self.bt_auto = QPushButton(_('Auto'))
        self.bt_auto.setCheckable(True)
        self.bt_auto.setChecked(self.cfg.get('auto_nivel', '1') == '1')
        self.bt_auto.setToolTip(_('Ajusta o volume sozinho: abaixa quando satura, sobe quando está fraco'))
        self.bt_auto.toggled.connect(lambda v: self.cfg.__setitem__('auto_nivel', '1' if v else '0'))
        self.medidor = MedidorNivel()
        self.lb_dbfs = QLabel('– dBFS')
        self.lb_dbfs.setMinimumWidth(70)
        cx_ent = QWidget()
        ge = QGridLayout(cx_ent)
        ge.setContentsMargins(0, 0, 0, 0)
        ge.setHorizontalSpacing(6)
        ge.setVerticalSpacing(6)
        ge.addWidget(self.sl_vol, 0, 0)
        ge.addWidget(self.lb_vol, 0, 1)
        ge.addWidget(self.bt_auto, 0, 2)
        ge.addWidget(self.medidor, 1, 0)
        ge.addWidget(self.lb_dbfs, 1, 1, 1, 2)
        filtros.addWidget(_cartao(_('Entrada (volume da placa)'), cx_ent))

        filtros.addWidget(_cartao(_('Frequência central'), self.sp_centro))
        filtros.addWidget(_cartao(_('Largura'), self.cb_largura))
        filtros.addWidget(_cartao(_('Inclinação'), self.cb_incl))
        filtros.addWidget(_cartao(_('Ajustes'), self.bt_afc, self.bt_nb))
        filtros.addWidget(_cartao(_('Squelch'), self.sl_sq, self.lb_sq))
        filtros.addWidget(_cartao(_('Velocidade'), self.sp_wpm))

        # medidores
        self.led = Led()
        self.lb_wpm = QLabel('–')
        self.lb_wpm.setObjectName('grande')
        self.lb_snr = QLabel('– dB')
        self.lb_snr.setObjectName('grande')
        self.barra = Barra(40)
        caixa_snr = QWidget()
        cs = QVBoxLayout(caixa_snr)
        cs.setContentsMargins(0, 0, 0, 0)
        cs.addWidget(self.lb_snr)
        cs.addWidget(self.barra)
        filtros.addWidget(_cartao(_('Sinal'), self.led))
        filtros.addWidget(_cartao(_('WPM'), self.lb_wpm))
        filtros.addWidget(_cartao(_('SNR'), caixa_snr))
        caixa_filtros.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.divisor.addWidget(caixa_filtros)

        # linha decodificada
        self.linha = LinhaTexto()
        self.linha.indicativo_clicado.connect(self.envia_indicativo)
        self.historico = Historico()
        self.historico.indicativo_clicado.connect(self.envia_indicativo)
        bt_limpa = QPushButton(_('Limpar'))
        bt_limpa.clicked.connect(lambda: (self.linha.limpa(), self.historico.limpa()))
        bt_copia = QPushButton(_('Copiar'))
        bt_copia.setToolTip(_('Copia todo o histórico'))
        bt_copia.clicked.connect(lambda: QGuiApplication.clipboard().setText(self.historico.texto_puro()))
        caixa = QFrame()
        caixa.setObjectName('cartao')
        vc = QVBoxLayout(caixa)
        vc.setContentsMargins(6, 6, 10, 6)
        vc.setSpacing(4)
        hc = QHBoxLayout()
        hc.addWidget(self.linha, 1)
        bts = QVBoxLayout()
        bts.addWidget(bt_limpa)
        bts.addWidget(bt_copia)
        hc.addLayout(bts)
        vc.addLayout(hc)
        vc.addWidget(self.historico, 1)
        self.divisor.addWidget(caixa)
        self.divisor.setStretchFactor(0, 3)
        self.divisor.setStretchFactor(3, 2)

        central = QWidget()
        vl = QVBoxLayout(central)
        vl.setContentsMargins(12, 10, 12, 6)
        vl.addWidget(self.divisor)
        self.setCentralWidget(central)
        sb = QStatusBar()
        self.setStatusBar(sb)
        self.st_fonte = QLabel(_('Parado'))
        self.st_filtro = QLabel()
        self.st_carga = QLabel(_('CPU: –'))
        self.st_n1mm = QLabel('')
        self.st_scp = QLabel(_('SCP: –'))
        self.st_scp.setToolTip(_('Validação de indicativos (Configurações)'))
        self.st_entrada = QLabel(_('Entrada: –'))
        self.st_entrada.setToolTip(_('Nível do áudio que chega na placa. Ideal: picos entre -20 e -6 dBFS.'))
        for w in (self.st_fonte, self.st_entrada, self.st_filtro, self.st_scp, self.st_carga, self.st_n1mm):
            sb.addWidget(w)
        self._filtros_mudaram()

    # ------------------------------------------------------------- filtros
    def _sintoniza(self, f):
        self.sp_centro.setValue(int(round(f / 5) * 5))

    def _filtros_mudaram(self, *_args):
        c = self.cfg
        c['centro'] = str(self.sp_centro.value())
        c['largura'] = str(self.cb_largura.currentData())
        c['inclinacao'] = self.cb_incl.currentData()
        c['afc'] = '1' if self.bt_afc.isChecked() else '0'
        c['redutor'] = '1' if self.bt_nb.isChecked() else '0'
        c['sq'] = str(self.sl_sq.value())
        c['wpm'] = str(self.sp_wpm.value())
        self.lb_sq.setText(f"+{self.sl_sq.value()} dB")
        self.painel.centro = float(c['centro'])
        self.painel.largura = float(c['largura'])
        if self.dec:
            self._aplica(self.dec)
        self.st_filtro.setText(_('Filtro: {} Hz ± {} Hz, {}').format(
            c['centro'], int(c['largura']) // 2, _(c['inclinacao'].capitalize()).lower()))
        self.painel.update()

    def _aplica(self, d):
        c = self.cfg
        if abs(d.centro - float(c['centro'])) > 2:
            d.centro = float(c['centro'])
        d.largura = float(c['largura'])
        d.inclinacao = c['inclinacao']
        d.afc = c['afc'] == '1'
        d.redutor = c['redutor'] == '1'
        d.squelch = float(c['sq'])
        d.wpm_fixo = int(c['wpm'])

    def _caractere(self, c):
        if c == ' ':
            if self._palavra and ind.eh_indicativo(self._palavra):
                VALIDADOR.registra(self._palavra)
                self.historico.sujo = True
            self._palavra = ''
        else:
            self._palavra += c
        self.linha.adiciona(c)
        self.historico.adiciona(c)

    def _carrega_scp(self, avisar=False):
        VALIDADOR.define_nivel(self.cfg.get('validacao', 'normal'))
        cam = self.cfg.get('scp_arquivo', '')
        if not cam:
            cam = procura_automatica() or ''
            if cam:
                self.cfg['scp_arquivo'] = cam
        if cam and cam != VALIDADOR.arquivo:
            try:
                n = VALIDADOR.carrega(cam)
                self.st_scp.setText(_('SCP: {} indicativos').format(f'{n:,}'.replace(',', '.')))
                self.st_scp.setToolTip(cam)
            except Exception as e:
                self.st_scp.setText(_('SCP: erro ao ler'))
                if avisar:
                    QMessageBox.warning(self, _('Super Check Partial'), _('Não consegui ler o banco:\n{}\n\n{}').format(cam, e))
        elif not cam:
            self.st_scp.setText(_('SCP: sem banco'))
        self.st_scp.setText(self.st_scp.text().split(' · ')[0] + f' · {_(NOMES_NIVEIS[VALIDADOR.nivel])}')
        self.historico.sujo = True

    def _novo_decodificador(self, fs):
        self.dec = DecodificadorSimples(fs, self._caractere)
        self._aplica(self.dec)
        self.painel.configura(self.dec.espectro.freqs)
        self.fita.dec = self.dec
        self._zoom()

    # ------------------------------------------------------------- N1MM
    def _inicia_integracao(self):
        c = self.cfg
        if c.get('n1mm_spot') == '1' and self.telnet is None:
            try:
                from .telnet import ServidorTelnet
                self.telnet = ServidorTelnet(int(c.get('telnet', 7300)), c.get('indicativo') or 'CAPIVARA')
                self.telnet.inicia()
            except OSError as e:
                self.telnet = None
                self.st_n1mm.setText(_('Telnet: porta ocupada ({})').format(e))
        if c.get('n1mm_udp') == '1' and self.radio is None:
            from .n1mm import OuvinteRadioInfo
            r = OuvinteRadioInfo(int(c.get('udp_porta', 12060)))
            if r.inicia():
                self.radio = r

    def envia_indicativo(self, call):
        from . import n1mm
        msgs = []
        c = self.cfg
        if c.get('n1mm_digitar') == '1':
            ok, m = n1mm.digita_no_n1mm(call, c.get('n1mm_limpar') == '1')
            msgs.append(m)
        if c.get('n1mm_spot') == '1' and self.telnet:
            f = self.radio.freq_khz if self.radio else None
            if f:
                snr = self.dec.snr if self.dec else None
                wpm = self.dec.wpm if self.dec and self.dec.canal.calibrado else None
                self.telnet.envia(n1mm.linha_spot(c.get('indicativo') or 'CAPIVARA', call, f, snr, wpm))
                msgs.append(_('spot {} em {} kHz').format(call, f'{f:.1f}'))
            else:
                msgs.append(_('sem a frequência do N1MM para o spot'))
        if not msgs:
            msgs.append(_('{} copiado (ative a integração em Configurações)').format(call))
        QGuiApplication.clipboard().setText(call)
        self.statusBar().showMessage('  ➜  ' + ' · '.join(msgs), 5000)

    def _compacto(self, sim):
        self.cfg['compacto'] = '1' if sim else '0'
        self.moldura_cascata.setVisible(not sim)
        self.moldura_fita.setVisible(not sim)
        for a in (getattr(self, '_acoes_cascata', []) + getattr(self, '_acoes_zoom', [])
                  + getattr(self, '_acoes_arquivo', []) + [getattr(self, '_acao_logo', None)]):
            if a is None:
                continue
            a.setVisible(not sim)
        if sim:
            self.resize(self.width(), min(self.height(), 420))

    def _topo(self, sim):
        self.cfg['topo'] = '1' if sim else '0'
        geo = self.geometry()
        self.setWindowFlag(Qt.WindowStaysOnTopHint, sim)
        self.show()
        self.setGeometry(geo)

    def _restaura_janela(self):
        from PySide6.QtCore import QByteArray
        try:
            if self.cfg.get('geometria'):
                self.restoreGeometry(QByteArray.fromBase64(self.cfg['geometria'].encode()))
            if self.cfg.get('divisao'):
                self.divisor.restoreState(QByteArray.fromBase64(self.cfg['divisao'].encode()))
        except Exception:
            pass
        self._precisa_tamanhos = not self.cfg.get('divisao')
        self.bt_compacto.setChecked(self.cfg.get('compacto') == '1')
        if self.cfg.get('topo') == '1':
            self.setWindowFlag(Qt.WindowStaysOnTopHint, True)
            self.bt_topo.blockSignals(True)
            self.bt_topo.setChecked(True)
            self.bt_topo.blockSignals(False)

    def showEvent(self, ev):
        super().showEvent(ev)
        if getattr(self, '_precisa_tamanhos', False):
            self._precisa_tamanhos = False
            QTimer.singleShot(80, self._tamanhos_iniciais)

    def _tamanhos_iniciais(self):
        tam = self.divisor.sizes()
        total = sum(tam)
        filtros = self.divisor.widget(2).height()
        fita, texto = 110, 230
        cascata = max(150, total - filtros - fita - texto)
        self.divisor.setSizes([cascata, fita, filtros, max(120, total - cascata - fita - filtros)])

    # ------------------------------------------------------------- volume de entrada
    def _conecta_volume(self, nome):
        ok = self.vol.conecta(nome)
        self.sl_vol.setEnabled(ok)
        if ok:
            self._mostra_volume(self.vol.le())
            self.sl_vol.setToolTip(_('Volume de gravação de: {}').format(self.vol.nome))
        else:
            self.lb_vol.setText('–')
            self.sl_vol.setToolTip(self.vol.erro)
            self.statusBar().showMessage('  ' + self.vol.erro, 8000)

    def _mostra_volume(self, v):
        if v is None:
            return
        self.sl_vol.blockSignals(True)
        self.sl_vol.setValue(int(round(v)))
        self.sl_vol.blockSignals(False)
        self.lb_vol.setText(f'{v:.0f}%')

    def _volume_manual(self, v):
        if self.vol.ok:
            self.vol.ajusta(v)
            self.lb_vol.setText(f'{v}%')
            if self.bt_auto.isChecked():
                self.bt_auto.setChecked(False)   # mexeu na mão: desliga o Auto

    def _nivel_automatico(self):
        agora = time.time()
        if agora - self._t_auto < 0.5:
            return
        self._t_auto = agora
        d = self.dec
        pico = d.pico_janela
        d.pico_janela = -120.0
        if not (self.bt_auto.isChecked() and self.vol.ok and self.stream and not self.arquivo):
            return
        atual = self.vol.le()
        if atual is None:
            return
        novo = self.auto.decide(pico, d.saturacao, atual, agora)
        if novo is not None and abs(novo - atual) >= 1:
            if self.vol.ajusta(novo):
                self._mostra_volume(novo)
                self.statusBar().showMessage(_('  Auto: volume de entrada {}% → {}%').format(
                    f'{atual:.0f}', f'{novo:.0f}'), 3000)

    def _zoom(self, *_args):
        self.painel.span = float(self.cb_zoom.currentData())
        self.cfg['zoom'] = str(self.cb_zoom.currentData())
        self.painel.update()

    def _grava(self, ligado):
        if ligado:
            pasta = os.path.join(_pasta_documentos(), 'CapivaraCW')
            os.makedirs(pasta, exist_ok=True)
            self.grav_caminho = os.path.join(pasta, time.strftime('gravacao_%Y%m%d_%H%M%S.wav'))
            self.grav_blocos = []
            self.bt_grava.setText(_('■  Gravando…'))
        else:
            blocos = getattr(self, 'grav_blocos', None)
            self.grav_blocos = None
            self.bt_grava.setText(_('● Gravar'))
            if blocos and self.dec:
                from scipy.io import wavfile
                x = np.concatenate(blocos)
                x = np.clip(x, -1, 1)
                wavfile.write(self.grav_caminho, self.dec.fs, (x * 32767).astype(np.int16))
                QMessageBox.information(self, _('Gravação'),
                                        _('{} s gravados em:\n{}').format(f'{len(x) / self.dec.fs:.0f}',
                                                                            self.grav_caminho))

    # ------------------------------------------------------------- fontes
    def alterna(self):
        self.para() if self.rodando else self.inicia_placa()

    def _marca_rodando(self, sim, fonte=''):
        self.rodando = sim
        self.bt_iniciar.setText(_('■  Parar') if sim else _('▶  Iniciar'))
        self.bt_iniciar.setProperty('rodando', 'true' if sim else 'false')
        self.bt_iniciar.style().unpolish(self.bt_iniciar)
        self.bt_iniciar.style().polish(self.bt_iniciar)
        self.st_fonte.setText(fonte if sim else _('Parado'))

    def inicia_placa(self, reabrindo=False):
        try:
            import sounddevice as sd
        except Exception as e:
            QMessageBox.critical(self, _('Placa de som'), _('Não foi possível acessar o áudio: {}').format(e))
            return
        if not self.cfg.get('placa'):
            self.configuracoes()
            if not self.cfg.get('placa'):
                return
        fs = int(self.cfg.get('taxa', '48000'))
        if not reabrindo:          # reabrindo: mantém o decodificador e o texto
            self._novo_decodificador(fs)
            self._reaberturas = 0
        self.arquivo = None
        while not self.fila.empty():
            self.fila.get()

        def cb(dados, frames, tempo, status):
            self._t_bloco = time.monotonic()
            self.fila.put(dados[:, 0].copy())

        dispositivo = int(self.cfg['placa'])
        if reabrindo and getattr(self, '_nome_placa', ''):
            # depois de o USB cair, o Windows pode renumerar as placas: procura pelo nome
            try:
                for i, d in enumerate(sd.query_devices()):
                    if d['name'] == self._nome_placa and d['max_input_channels'] > 0:
                        dispositivo = i
                        break
            except Exception:
                pass
        try:
            self.stream = sd.InputStream(device=dispositivo, channels=1, samplerate=fs,
                                         dtype='float32', blocksize=int(fs * 0.02), latency='low',
                                         callback=cb)
            self.stream.start()
            self._t_bloco = time.monotonic()
        except Exception as e:
            self.stream = None
            if reabrindo:
                return False
            QMessageBox.critical(self, _('Placa de som'),
                                 _('Erro ao abrir a placa: {}\n\nTente outra taxa ou outra placa em Configurações.').format(e))
            return
        self._marca_rodando(True, _('Placa {} · {} Hz').format(self.cfg['placa'], fs))
        if not reabrindo:
            try:
                self._nome_placa = sd.query_devices(dispositivo)['name']
            except Exception:
                self._nome_placa = ''
            self._conecta_volume(self._nome_placa)
        return True

    def _vigia_audio(self):
        """A placa parou de mandar áudio (USB dormiu, driver reiniciou, Windows trocou o
        dispositivo)? Reabre sozinho, sem perder o texto."""
        parado = time.monotonic() - self._t_bloco
        if parado < 3.0:
            return
        registra_erro(f'placa sem áudio há {parado:.0f} s; reabrindo (tentativa {self._reaberturas + 1})')
        if self.stream is not None:
            try:
                self.stream.abort()
                self.stream.close()
            except Exception:
                pass
        self.stream = None
        self._reaberturas += 1
        ok = self.inicia_placa(reabrindo=True)
        if ok:
            self.statusBar().showMessage(_('  A placa de som parou de enviar áudio e foi reaberta automaticamente.'), 8000)
        else:
            self._t_bloco = time.monotonic()      # tenta de novo daqui a 3 s
            self.stream = None
            self.rodando = True
            self.st_fonte.setText(_('Placa sem áudio: tentando reabrir…'))
            if self._reaberturas % 10 == 0:
                self.statusBar().showMessage(_('  A placa de som não responde. Confira o cabo USB e o rádio.'), 8000)

    def abre_arquivo(self, caminho=None):
        if not caminho:
            caminho = QFileDialog.getOpenFileName(self, _('Abrir gravação'), '', _('Áudio WAV (*.wav)'))[0]
            if not caminho:
                return
        from scipy.io import wavfile
        self.para()
        fs, x = wavfile.read(caminho)
        x = x.astype(np.float32) / (np.iinfo(x.dtype).max if x.dtype.kind == 'i' else 1)
        if x.ndim == 2:
            x = x.mean(axis=1)
        self._novo_decodificador(fs)
        self.arquivo = [fs, x, 0, time.perf_counter()]
        self._marca_rodando(True, _('Arquivo: {}').format(os.path.basename(caminho)))

    def para(self):
        if self.bt_grava.isChecked():
            self.bt_grava.setChecked(False)
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception:
                pass
        self.stream = None
        if self.dec:
            self.dec.canal.encerra()
        self.arquivo = None
        self._marca_rodando(False)

    def configuracoes(self):
        d = DialogoConfig(self.cfg, self)
        if d.exec():
            antes = (self.cfg.get('n1mm_spot'), self.cfg.get('telnet'), self.cfg.get('n1mm_udp'), self.cfg.get('udp_porta'))
            idioma_antes = i18n.atual()
            self.cfg = d.valores(self.cfg)
            assistente.salva(self.cfg)
            if self.cfg.get('idioma') and self.cfg['idioma'] != idioma_antes:
                self._troca_idioma(self.cfg['idioma'])
            self._carrega_scp(avisar=True)
            depois = (self.cfg.get('n1mm_spot'), self.cfg.get('telnet'), self.cfg.get('n1mm_udp'), self.cfg.get('udp_porta'))
            if antes != depois:
                if self.radio and (self.cfg.get('n1mm_udp') != '1' or antes[3] != depois[3]):
                    self.radio.para()
                    self.radio = None
                if antes[1] != depois[1]:
                    self.telnet = None   # nova porta: abre outro servidor
                self._inicia_integracao()

    def _atualiza_titulo(self):
        sit, val = licenca.estado(self.cfg)
        base = f'Capivara Decoder CW {__version__}'
        if sit == 'licenciado':
            self.setWindowTitle(base + _(' — licenciado para {}').format(val))
        else:
            self.setWindowTitle(base + _(' — teste: {} dia(s) restante(s)').format(val))
        if hasattr(self, 'bt_licenca'):
            self.bt_licenca.setVisible(sit != 'licenciado')

    def ativar_licenca(self):
        sit, val = licenca.estado(self.cfg)
        if DialogoLicenca(self.cfg, sit, val, self).exec():
            self._atualiza_titulo()

    def _troca_idioma(self, novo):
        i18n.define(novo)   # as próximas mensagens já saem no idioma novo
        r = QMessageBox.question(self, 'Idioma / Language',
                                 _('O idioma foi alterado. Reiniciar o programa agora para aplicar em todas as telas?'),
                                 QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
        if r == QMessageBox.Yes:
            from PySide6.QtCore import QProcess
            self.close()
            QProcess.startDetached(sys.executable, sys.argv)
            QApplication.instance().quit()

    # ------------------------------------------------------------- laço
    def _tique(self):
        t0 = time.perf_counter()
        linhas = []
        if self.dec:
            if self.arquivo:
                fs, x, pos, tini = self.arquivo
                # toca o arquivo no ritmo do relógio (tempo real × velocidade)
                alvo = int((time.perf_counter() - tini) * fs * self.velocidade)
                alvo = min(alvo, len(x))
                if alvo > pos:
                    linhas.append(self.dec.processa(x[pos:alvo]))
                    self.arquivo[2] = alvo
                if alvo >= len(x):
                    self.para()
                    self.st_fonte.setText(_('Fim do arquivo'))
            # se a tela travou um tempo, não deixa o atraso virar bola de neve:
            # mais de 4 s de áudio na fila = descarta o excesso e segue no tempo real
            atraso = self.fila.qsize() * 0.02
            if atraso > 4.0:
                while self.fila.qsize() * 0.02 > 1.0:
                    self.fila.get()
                agora = time.monotonic()
                if agora - self._t_aviso_atraso > 30:
                    self._t_aviso_atraso = agora
                    registra_erro(f'processamento atrasado {atraso:.1f} s; fila descartada')
            while not self.fila.empty():
                bloco = self.fila.get()
                if getattr(self, 'grav_blocos', None) is not None:
                    self.grav_blocos.append(bloco)
                try:
                    linhas.append(self.dec.processa(bloco))
                except Exception:
                    # nunca deixa um erro parar a decodificação: anota e limpa o estado do filtro
                    registra_erro('erro ao processar áudio:\n' + traceback.format_exc())
                    self.dec.reinicia_estado()
            for l in linhas:
                if len(l):
                    self.painel.adiciona(l)
            # AFC move o filtro: reflete no controle
            if self.dec.afc and abs(self.dec.centro - self.sp_centro.value()) >= 5:
                self.sp_centro.blockSignals(True)
                self.sp_centro.setValue(int(round(self.dec.centro)))
                self.sp_centro.blockSignals(False)
                self.cfg['centro'] = str(self.sp_centro.value())
                self.painel.centro = self.dec.centro
                c = self.cfg
                self.st_filtro.setText(_('Filtro: {} Hz ± {} Hz, {} (AFC)').format(
                    c['centro'], int(c['largura']) // 2, _(c['inclinacao'].capitalize()).lower()))
            self.led.aceso = self.dec.ligado
            self.led.update()
            snr = self.dec.snr
            self.lb_snr.setText(f'{snr:.0f} dB')
            self.barra.valor = snr
            self.barra.marca = self.dec.squelch_efetivo()
            self.barra.update()
            self.lb_wpm.setText(str(self.dec.wpm) if self.dec.canal.calibrado else '–')
            self.medidor.pico = self.dec.pico_dbfs
            self.medidor.update()
            self.lb_dbfs.setText(f'{self.dec.pico_dbfs:.0f} dBFS')
            self._nivel_automatico()
            if self.dec.saturacao > 0.01:
                self.st_entrada.setText(_('⚠ ENTRADA SATURADA ({}%): baixe o volume de gravação').format(
                    f'{self.dec.saturacao * 100:.0f}'))
                self.st_entrada.setStyleSheet('color:#ffffff; background:#d93b3b; padding:0 10px; font-weight:600;')
                self.painel.aviso = _('ÁUDIO SATURADO — baixe o volume de entrada da placa')
            else:
                cor = COR['ambar'] if self.dec.pico_dbfs > -3 or self.dec.pico_dbfs < -45 else COR['fraco']
                self.st_entrada.setText(_('Entrada: {} dBFS').format(f'{self.dec.pico_dbfs:.0f}'))
                self.st_entrada.setStyleSheet(f'color:{cor}; padding:0 10px;')
                self.painel.aviso = ''
        self.painel.brilho = float(self.sl_brilho.value())
        self.painel.contraste = float(self.sl_contr.value())
        self.painel.update()
        self.fita.update()
        self.linha.update()
        self.historico.redesenha()
        if self.rodando and not self.arquivo:
            self._vigia_audio()
        if self.radio and self.radio.freq_khz and time.time() - self.radio.atualizado < 30:
            self.st_n1mm.setText(f'N1MM: {self.radio.freq_khz:.2f} kHz {self.radio.modo}')
        elif self.telnet:
            self.st_n1mm.setText(_('Telnet: porta {} · {} cliente(s)').format(self.telnet.porta, len(self.telnet.clientes)))
        gasto = time.perf_counter() - t0
        self.carga = 0.9 * self.carga + 0.1 * gasto / 0.03
        self.st_carga.setText(f'CPU: {min(self.carga, 9.99) * 100:.0f}%')

    def closeEvent(self, ev):
        self.para()
        self.cfg['geometria'] = bytes(self.saveGeometry().toBase64()).decode()
        self.cfg['divisao'] = bytes(self.divisor.saveState().toBase64()).decode()
        assistente.salva(self.cfg)
        super().closeEvent(ev)


def main(argv=None):
    if os.name == 'nt':
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('CapivaraDecoderCW.App')
        except Exception:
            pass
    app = QApplication(sys.argv if argv is None else argv)
    app.setApplicationName('Capivara Decoder CW')
    app.setStyle('Fusion')
    from PySide6.QtGui import QPalette
    pal = QPalette()
    for papel, cor in ((QPalette.Window, COR['fundo']), (QPalette.WindowText, COR['texto']),
                       (QPalette.Base, '#1a222d'), (QPalette.AlternateBase, COR['painel']),
                       (QPalette.Text, COR['texto']), (QPalette.Button, '#1e2733'),
                       (QPalette.ButtonText, COR['texto']), (QPalette.Highlight, '#24425a'),
                       (QPalette.HighlightedText, '#ffffff'), (QPalette.ToolTipBase, '#1a222d'),
                       (QPalette.ToolTipText, COR['texto']), (QPalette.PlaceholderText, COR['fraco'])):
        pal.setColor(papel, QColor(cor))
    app.setPalette(pal)
    app.setStyleSheet(QSS)
    aqui = os.path.dirname(os.path.abspath(__file__))
    for ico in (os.path.join(aqui, '..', '..', 'capivara.ico'), os.path.join(aqui, '..', 'capivara.ico'),
                os.path.join(aqui, 'capivara.png')):
        if os.path.exists(ico):
            app.setWindowIcon(QIcon(ico))
            break
    try:
        idioma = (assistente.carrega() or {}).get('idioma', '')
    except Exception:
        idioma = ''
    i18n.define(idioma or idioma_do_sistema())
    cfg_lic = dict(PADRAO, **(assistente.carrega() or {}))
    sit, val = licenca.estado(cfg_lic)
    if sit == 'expirado':
        if not DialogoLicenca(cfg_lic, sit).exec():
            return 0
    j = Janela()
    j.show()
    if sit == 'teste' and val <= 7:
        QTimer.singleShot(800, j.ativar_licenca)   # avisa na última semana
    args = (argv or sys.argv)[1:]
    if args and args[0].lower().endswith('.wav'):
        j.abre_arquivo(args[0])
    return app.exec()
