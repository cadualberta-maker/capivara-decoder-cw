"""Controle do volume de GRAVAÇÃO da placa de som, de dentro do programa.

A saturação acontece dentro da placa (antes do programa receber o áudio), então
o único jeito de evitá-la é baixar o volume de entrada do próprio sistema:
  - Windows: volume do dispositivo de captura (Core Audio, via pycaw)
  - Linux:   volume da fonte padrão do PulseAudio/PipeWire (pactl)
"""
import re
import subprocess
import sys

from .i18n import _


def _normaliza(nome):
    return re.sub(r'\s+', ' ', (nome or '').lower()).strip()


class VolumeEntrada:
    def __init__(self):
        self._disp = None      # Windows: AudioDevice do pycaw
        self._pactl = False    # Linux
        self._mac = False      # macOS (osascript, entrada padrão)
        self.nome = ''
        self.erro = ''

    @property
    def ok(self):
        return self._disp is not None or self._pactl or self._mac

    # ----------------------------------------------------------- conexão
    def conecta(self, nome_placa):
        """Acha o controle de volume da placa escolhida (nome vindo do sounddevice)."""
        self._disp, self._pactl, self._mac, self.erro = None, False, False, ''
        try:
            if sys.platform.startswith('win'):
                return self._conecta_windows(nome_placa)
            if sys.platform.startswith('linux'):
                return self._conecta_linux(nome_placa)
            if sys.platform == 'darwin':
                return self._conecta_mac(nome_placa)
            self.erro = _('Controle de volume não disponível neste sistema.')
        except Exception as e:  # nunca derruba o programa por causa do volume
            self.erro = _('Controle de volume indisponível: {}').format(e)
        return False

    def _conecta_windows(self, nome_placa):
        from pycaw.pycaw import AudioUtilities
        from pycaw.constants import EDataFlow, DEVICE_STATE
        alvo = _normaliza(nome_placa)
        melhor, nota = None, 0
        for d in AudioUtilities.GetAllDevices(EDataFlow.eCapture.value, DEVICE_STATE.ACTIVE.value):
            nome = _normaliza(d.FriendlyName)
            if not nome:
                continue
            # MME corta o nome em 31 caracteres: compara pelo começo
            n = 0
            for a, b in zip(nome, alvo):
                if a != b:
                    break
                n += 1
            if nome == alvo:
                n += 1000
            if n > nota:
                melhor, nota = d, n
        if melhor is None or nota < 8:
            self.erro = _('Não achei o controle de volume desta placa no Windows.')
            return False
        melhor.EndpointVolume.GetMasterVolumeLevelScalar()   # testa o acesso
        self._disp = melhor
        self.nome = melhor.FriendlyName
        return True

    def _conecta_linux(self, nome_placa):
        n = _normaliza(nome_placa)
        if not any(k in n for k in ('pulse', 'pipewire', 'default')):
            self.erro = _('No Linux, use a placa "pulse", "pipewire" ou "default" para ajustar o volume aqui.')
            return False
        r = subprocess.run(['pactl', 'get-source-volume', '@DEFAULT_SOURCE@'],
                           capture_output=True, text=True, timeout=3)
        if r.returncode != 0:
            self.erro = _('pactl não respondeu (PulseAudio/PipeWire).')
            return False
        self._pactl = True
        self.nome = _('fonte padrão (PulseAudio/PipeWire)')
        return True

    def _conecta_mac(self, nome_placa):
        # o macOS só deixa mexer no volume da entrada PADRÃO do sistema
        r = subprocess.run(['osascript', '-e', 'input volume of (get volume settings)'],
                           capture_output=True, text=True, timeout=3)
        if r.returncode != 0 or not r.stdout.strip().isdigit():
            self.erro = _('Não consegui ler o volume de entrada do macOS.')
            return False
        self._mac = True
        self.nome = _('entrada padrão do macOS')
        return True

    # ----------------------------------------------------------- volume (0–100 %)
    def le(self):
        try:
            if self._disp is not None:
                return self._disp.EndpointVolume.GetMasterVolumeLevelScalar() * 100
            if self._pactl:
                r = subprocess.run(['pactl', 'get-source-volume', '@DEFAULT_SOURCE@'],
                                   capture_output=True, text=True, timeout=3)
                m = re.search(r'(\d+)%', r.stdout)
                return float(m.group(1)) if m else None
            if self._mac:
                r = subprocess.run(['osascript', '-e', 'input volume of (get volume settings)'],
                                   capture_output=True, text=True, timeout=3)
                return float(r.stdout.strip())
        except Exception as e:
            self.erro = str(e)
        return None

    def ajusta(self, porcento):
        porcento = max(0.0, min(100.0, float(porcento)))
        try:
            if self._disp is not None:
                self._disp.EndpointVolume.SetMasterVolumeLevelScalar(porcento / 100, None)
                return True
            if self._pactl:
                subprocess.run(['pactl', 'set-source-volume', '@DEFAULT_SOURCE@', f'{int(round(porcento))}%'],
                               capture_output=True, timeout=3)
                return True
            if self._mac:
                subprocess.run(['osascript', '-e', f'set volume input volume {int(round(porcento))}'],
                               capture_output=True, timeout=3)
                return True
        except Exception as e:
            self.erro = str(e)
        return False


class AutoNivel:
    """Ajuste automático: mantém os picos entre -20 e -6 dBFS, sem saturar."""

    def __init__(self):
        self.picos = []          # picos (dBFS) do último segundo
        self.baixo_desde = None

    def decide(self, pico_dbfs, saturacao, volume, agora):
        """Devolve o novo volume (%) ou None para não mexer. Chamar ~2x por segundo."""
        self.picos.append(pico_dbfs)
        self.picos = self.picos[-4:]
        p = max(self.picos)
        if saturacao > 0.003 or p > -3:
            self.baixo_desde = None
            # saturando: o pico medido não diz quanto sobra, então desce em passos firmes
            return max(1.0, volume * (0.6 if saturacao > 0.05 else 0.8))
        if p < -26:
            if self.baixo_desde is None:
                self.baixo_desde = agora
            elif agora - self.baixo_desde > 3 and volume < 100:
                self.baixo_desde = agora
                return min(100.0, max(volume * 1.25, volume + 2))
        else:
            self.baixo_desde = None
        return None
