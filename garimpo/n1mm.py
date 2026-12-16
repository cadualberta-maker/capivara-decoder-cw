"""Integração com o N1MM Logger+.

Três formas, que podem ser usadas juntas:
  1. Digitar o indicativo na janela de entrada do N1MM (Windows): traz a janela
     "... VFO A" para a frente, opcionalmente limpa os campos (Alt+W) e digita.
  2. Spot por Telnet: o N1MM conecta no Capivara (Telnet, localhost:7300) e o
     indicativo aparece no bandmap e acima do campo Call.
  3. Frequência do rádio: o Capivara ouve o "RadioInfo" que o N1MM transmite
     por UDP (porta 12060) para saber a frequência do spot.
"""
import re
import socket
import sys
import threading
import time

from .i18n import _

PROCESSO_N1MM = 'n1mmlogger.net.exe'


# --------------------------------------------------------------- frequência
class OuvinteRadioInfo:
    """Escuta os pacotes <RadioInfo> do N1MM e guarda a frequência atual."""

    def __init__(self, porta=12060):
        self.porta = porta
        self.freq_khz = None
        self.modo = ''
        self.atualizado = 0.0
        self._sock = None
        self._ativo = False

    def inicia(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(('', self.porta))
            s.settimeout(1.0)
        except OSError:
            return False
        self._sock = s
        self._ativo = True
        threading.Thread(target=self._laco, daemon=True).start()
        return True

    def para(self):
        self._ativo = False

    def _laco(self):
        while self._ativo:
            try:
                dados = self._sock.recvfrom(65535)[0]
            except socket.timeout:
                continue
            except OSError:
                break
            txt = dados.decode('utf-8', 'ignore')
            if '<RadioInfo' not in txt:
                continue
            # o N1MM manda a frequência em dezenas de Hz (1420000 = 14200,00 kHz)
            m = re.search(r'<Freq>\s*(\d+)\s*</Freq>', txt)
            if m:
                self.freq_khz = int(m.group(1)) / 100.0
                self.atualizado = time.time()
            m = re.search(r'<Mode>\s*([^<]*)</Mode>', txt)
            if m:
                self.modo = m.group(1).strip()


def linha_spot(meu_call, call, freq_khz, snr=None, wpm=None):
    """Linha de spot no formato de DX Cluster (o N1MM lê esse formato)."""
    hhmm = time.strftime('%H%M', time.gmtime())
    coment = 'CW'
    if snr is not None:
        coment += f' {int(snr):2d} dB'
    if wpm:
        coment += f' {int(wpm):2d} WPM'
    orig = f"{meu_call}-#:"
    return f"DX de {orig:<10}{freq_khz:>9.1f}  {call:<13}{coment:<31}{hhmm}Z"


# --------------------------------------------------------------- digitar
def disponivel_digitar():
    return sys.platform.startswith('win')


def digita_no_n1mm(call, limpar=True):
    """Coloca o indicativo no campo Call da janela de entrada do N1MM.

    Devolve (ok, mensagem). Só no Windows.
    """
    if not disponivel_digitar():
        return False, _('Digitar no N1MM só funciona no Windows.')
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.WinDLL('user32', use_last_error=True)
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)

    def processo(hwnd):
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        h = kernel32.OpenProcess(0x1000, False, pid.value)  # QUERY_LIMITED_INFORMATION
        if not h:
            return ''
        try:
            buf = ctypes.create_unicode_buffer(1024)
            n = wintypes.DWORD(1024)
            if kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)):
                return buf.value.lower().replace('\\', '/').split('/')[-1]
            return ''
        finally:
            kernel32.CloseHandle(h)

    candidatas = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def enum(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        n = user32.GetWindowTextLengthW(hwnd)
        if n <= 0:
            return True
        buf = ctypes.create_unicode_buffer(n + 1)
        user32.GetWindowTextW(hwnd, buf, n + 1)
        titulo = buf.value
        # janela de entrada: "14200,00 USB Manual - VFO A"
        if re.search(r'VFO [AB]\b', titulo) and processo(hwnd) == PROCESSO_N1MM:
            candidatas.append((titulo, hwnd))
        return True

    user32.EnumWindows(enum, 0)
    if not candidatas:
        return False, _('Janela de entrada do N1MM não encontrada (o N1MM está aberto?).')
    # prefere VFO A
    candidatas.sort(key=lambda t: 0 if 'VFO A' in t[0] else 1)
    hwnd = candidatas[0][1]

    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.08)

    # ---- teclado (SendInput)
    INPUT_KEYBOARD, KEYUP, UNICODE = 1, 0x0002, 0x0004
    ULONG_PTR = ctypes.c_size_t

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [('wVk', wintypes.WORD), ('wScan', wintypes.WORD), ('dwFlags', wintypes.DWORD),
                    ('time', wintypes.DWORD), ('dwExtraInfo', ULONG_PTR)]

    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD),
                    ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', ULONG_PTR)]

    class _U(ctypes.Union):
        _fields_ = [('ki', KEYBDINPUT), ('mi', MOUSEINPUT)]

    class INPUT(ctypes.Structure):
        _anonymous_ = ('u',)
        _fields_ = [('type', wintypes.DWORD), ('u', _U)]

    def envia(lista):
        arr = (INPUT * len(lista))(*lista)
        user32.SendInput(len(lista), arr, ctypes.sizeof(INPUT))

    def tecla(vk, solta=False):
        return INPUT(type=INPUT_KEYBOARD, ki=KEYBDINPUT(vk, 0, KEYUP if solta else 0, 0, 0))

    def caractere(c, solta=False):
        return INPUT(type=INPUT_KEYBOARD, ki=KEYBDINPUT(0, ord(c), UNICODE | (KEYUP if solta else 0), 0, 0))

    VK_MENU, VK_W = 0x12, 0x57
    if limpar:  # Alt+W = Wipe no N1MM: limpa os campos e põe o cursor no Call
        envia([tecla(VK_MENU), tecla(VK_W), tecla(VK_W, True), tecla(VK_MENU, True)])
        time.sleep(0.06)
    seq = []
    for c in call:
        seq += [caractere(c), caractere(c, True)]
    envia(seq)
    return True, _('{} enviado ao N1MM').format(call)
