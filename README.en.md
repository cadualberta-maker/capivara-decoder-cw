<p align="center">
  <img src="docs/img/banner.png" alt="Capivara Decoder CW" width="100%">
</p>

<p align="center">
  <a href="../../releases/latest"><img alt="Download" src="https://img.shields.io/badge/download-v1.2.2-2ee6a6?style=for-the-badge"></a>
  <a href="https://antenaativa.com.br/decodificador-de-cw-capivara/"><img alt="AntenaAtiva.com.br" src="https://img.shields.io/badge/official_page-AntenaAtiva.com.br-C2410C?style=for-the-badge"></a>
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4?style=for-the-badge&logo=windows">
  <img alt="Linux" src="https://img.shields.io/badge/Linux-AppImage%20%7C%20.deb-f7c600?style=for-the-badge&logo=linux&logoColor=black">
  <img alt="Commercial license" src="https://img.shields.io/badge/license-commercial-ffbf3c?style=for-the-badge">
</p>

<p align="center">
  <a href="README.md">Português</a> · <b>English</b>
</p>

# Capivara Decoder CW 🇧🇷

**A real-time CW (Morse code) decoder, made in Brazil.**
Connect the radio to the sound card, click the signal and read the text. Callsigns
are highlighted and checked against Super Check Partial, and one click sends them
to N1MM Logger+.

🌐 **Official page:** [antenaativa.com.br/decodificador-de-cw-capivara](https://antenaativa.com.br/decodificador-de-cw-capivara/)

The program was written from scratch in Python and uses no code from any other
skimmer.

<p align="center">
  <img src="docs/img/en_principal.png" alt="Main window" width="85%">
</p>

## ✨ Features

- ⏳ **60-day free trial,** with every feature. After that, activate it with a license key tied to your callsign.

- 🎯 **The signal always sits in the middle of the screen:** click the waterfall to
  tune and use the mouse wheel to fine-tune.
- 🟢 **Dot-and-dash tape:** shows what the decoder "heard", with the letter and the
  code underneath.
- 🎛️ **Full filter set:** width from 50 to 1000 Hz, three slopes (Soft, Normal,
  Sharp), **AFC**, **noise blanker**, **squelch**, and automatic or fixed speed.
- 🔇 **High sensitivity without making up letters:** the squelch is calibrated to
  catch QRP signals without turning noise into text.
- 🎚️ **Input level on the main screen,** with an **Auto** button that keeps the
  sound card from clipping.
- ✅ **Callsign validation (Super Check Partial)** with Minimal, Normal, Aggressive
  and Paranoid levels, plus a suggestion of the correct callsign ("PY2AB? → PY2ABC").
- 📋 **N1MM Logger+ integration:** clicking a callsign sends it to the entry window,
  Telnet spots go to the bandmap, and the radio frequency arrives over UDP.
- 🪟 **Compact mode** and **always on top,** to sit next to N1MM during a contest.
- ⏺️ **Records and plays WAV files** at 1×, 2× or 4×.
- 🌐 **Portuguese and English,** chosen in Settings.

## ⬇️ Download

| System | File | How to install |
|---|---|---|
| **Windows 10/11** | `CapivaraDecoderCW-1.2.2-Instalador.exe` | Double-click. No admin rights or Python needed |
| **Linux (any)** | `CapivaraDecoderCW-1.2.2-x86_64.AppImage` | `chmod +x` and run |
| **Ubuntu / Debian / Mint** | `capivara-decoder-cw_1.2.2_amd64.deb` | `sudo apt install ./capivara-decoder-cw_1.2.2_amd64.deb` |

Get the files from the **[Releases](../../releases/latest)** page or from the **[official Capivara page on AntenaAtiva.com.br](https://antenaativa.com.br/decodificador-de-cw-capivara/)**, with the full manual and news.

## 📖 Manual

- **[User Manual (English)](docs/MANUAL.en.md)**: installation on Windows and Linux,
  connecting the radio, every screen explained, N1MM, Super Check Partial
  and troubleshooting.
- **[Manual do Usuário (português)](docs/MANUAL.pt-BR.md)**
- PDF versions: [English](docs/Manual_CapivaraDecoderCW_en.pdf) ·
  [português](docs/Manual_CapivaraDecoderCW_pt-BR.pdf)

<p align="center">
  <img src="docs/img/en_compacto.png" alt="Compact mode" width="48%">
  &nbsp;
  <img src="docs/img/en_config_anotada.png" alt="Settings" width="34%">
</p>

## 📊 Performance

These figures come from the project's test bench (`testes/banco.py`), which uses
real on-air recordings and synthetic QRP signals:

| Measure | Result |
|---|---|
| Character error rate (CER) on real recordings | **9.8%** (the previous version had 15.6%) |
| False letters on noise only (6 real and synthetic noise sources) | **0** |
| QRP signal at -5 dB SNR (2500 Hz), 50 Hz filter | **91%** of characters correct (the previous version got 58%) |

<p align="center"><img src="docs/img/sensibilidade.png" alt="Sensitivity" width="70%"></p>

## 🛠️ Running from source

Requires Python 3.10 or newer.

```bash
git clone https://github.com/cadualberta-maker/capivara-decoder-cw.git
cd capivara-decoder-cw
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt      # Windows: .venv\Scripts\pip ...
.venv/bin/python capivara_cw.py                # Windows: .venv\Scripts\python ...
```

To run the tests, use `python testes/banco.py` (or `--rapido` for a quick run).

### Building the packages

| Package | Command | Requirements |
|---|---|---|
| Windows installer | `instalador/montar_instalador.sh` | Linux with `curl`, `unzip`, `pip` and `makensis` (NSIS). Bundles the official *embeddable* Python |
| AppImage + .deb | `linux/montar_linux.sh` | Linux x86-64 with `curl`, `mksquashfs` and `dpkg-deb` |

## 📁 Layout

```
capivara_cw.py          entry point (GUI)
garimpo/
  gui.py                main window, settings and widgets (PySide6)
  simples.py            single-signal decoder: mixer, filters, calibrated squelch
  canal.py              element detector and adaptive Morse timing
  morse.py              Morse table
  scp.py                MASTER.SCP/DTA reader and callsign validation
  n1mm.py               N1MM: typing into the entry window, UDP RadioInfo, spots
  volume_entrada.py     input level control (Windows, Linux) and Auto
  i18n.py               translations (Portuguese ↔ English)
  telnet.py             DX Cluster-style Telnet server
  indicativos.py        callsign, CQ and TEST recognition
  skimmer.py, espectro.py, cascata.py   multichannel skimmer (command line)
garimpo_cw.py           command-line multichannel skimmer (experimental)
testes/                 test bench (CER, QRP, noise)
docs/                   manuals and images
instalador/             Windows installer script (NSIS)
linux/                  AppImage and .deb script
```

The source code and comments are in Portuguese. The interface is available in both
languages.

## 🤝 Contributing

- Found a bug? Open an **[Issue](../../issues)**. For decoding problems, attach a
  short WAV recording (use the **● Record** button).
- Translations live in `garimpo/i18n.py`. To add a language, add a dictionary like
  `EN`.
- Code suggestions are welcome through *Issues*. Before proposing a change, run `python testes/banco.py`: the
  noise-only test must still report **0 false letters**.

## 🔑 License key

Capivara Decoder CW is **free for 60 days**, with every feature. To keep using it
after that, get a license from the author (contact through the [Capivara page on Antena Ativa](https://antenaativa.com.br/decodificador-de-cw-capivara/)). The key works
for your callsign on any Windows or Linux computer.

## 📄 License

The source code is published for reference, but it is **not free software**: use after the
60 days requires a key, and removing the trial check, copying or reselling the program is
not allowed. See the [full license](LICENSE).

**A production of [AntenaAtiva.com.br](https://antenaativa.com.br/decodificador-de-cw-capivara/) ·
PY2CER, Carlos Rincon**

---

<p align="center"><i>73 from Capivara Decoder CW</i> 🐾</p>
