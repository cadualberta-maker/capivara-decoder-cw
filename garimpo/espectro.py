"""Banco de filtros por FFT: transforma o áudio (ou I/Q) em potência por faixa de frequência."""
import numpy as np


class Espectro:
    """Recebe amostras em blocos e devolve quadros de potência (dB) por bin.

    Janela de ~32 ms e passo de 5 ms: resolução de ~31 Hz, suficiente para
    separar sinais CW próximos e acompanhar até ~40 WPM.
    """

    def __init__(self, fs, iq=False, janela_ms=32.0, passo_ms=5.0):
        self.fs = fs
        self.iq = iq
        self.n = int(round(fs * janela_ms / 1000))
        self.passo = int(round(fs * passo_ms / 1000))
        self.ms_por_quadro = 1000.0 * self.passo / fs
        self.janela = np.hanning(self.n).astype(np.float32)
        self.buf = np.zeros(0, np.complex64 if iq else np.float32)
        if iq:
            self.freqs = np.fft.fftshift(np.fft.fftfreq(self.n, 1 / fs))
        else:
            self.freqs = np.fft.rfftfreq(self.n, 1 / fs)
        self.quadros_processados = 0

    def processa(self, x):
        self.buf = np.concatenate([self.buf, x.astype(self.buf.dtype)])
        nq = (len(self.buf) - self.n) // self.passo + 1
        if nq <= 0:
            return np.empty((0, len(self.freqs)), np.float32)
        idx = np.arange(self.n)[None, :] + self.passo * np.arange(nq)[:, None]
        q = self.buf[idx] * self.janela
        if self.iq:
            esp = np.fft.fftshift(np.fft.fft(q, axis=1), axes=1)
        else:
            esp = np.fft.rfft(q, axis=1)
        p = (esp.real ** 2 + esp.imag ** 2).astype(np.float32)
        self.buf = self.buf[nq * self.passo:]
        self.quadros_processados += nq
        return 10 * np.log10(p + 1e-12)
