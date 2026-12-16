# Capivara Decoder CW — User Manual

**Version 1.2.2 · Windows and Linux** · [Versão em português](MANUAL.pt-BR.md)

Capivara Decoder CW turns the CW (Morse code) coming out of your radio into text.
Audio goes in through the sound card. In real time, the program shows the signal
on a waterfall, the dots and dashes, and the decoded text. Callsigns are
highlighted, and on Windows one click sends them to N1MM Logger+.

---

## Contents

1. [What you need](#1-what-you-need)
2. [Installation](#2-installation)
   - [Windows](#21-windows)
   - [Linux](#22-linux)
3. [Connecting the radio to the computer](#3-connecting-the-radio-to-the-computer)
4. [First-time setup](#4-first-time-setup)
5. [The main window](#5-the-main-window)
6. [Decoding step by step](#6-decoding-step-by-step)
7. [Filters and options](#7-filters-and-options)
8. [Text colors](#8-text-colors)
9. [Callsign validation (Super Check Partial)](#9-callsign-validation-super-check-partial)
10. [N1MM Logger+ integration (Windows)](#10-n1mm-logger-integration-windows)
11. [Compact mode and "On top"](#11-compact-mode-and-on-top)
12. [Recording and opening WAV files](#12-recording-and-opening-wav-files)
13. [Where files are kept](#13-where-files-are-kept)
14. [Troubleshooting](#14-troubleshooting)
15. [Trial period and license](#15-trial-period-and-license)

---

## 1. What you need

| Item | Minimum |
|---|---|
| Computer | Any PC from the last 10 years. The program uses less than 10% CPU |
| OS | Windows 10 or 11 (64-bit) · Linux x86-64 (Ubuntu 20.04 or newer, Debian 11+, Fedora 36+, Mint 20+) |
| Audio | A sound card with an input, the "USB Audio CODEC" of a USB-equipped radio (IC-7300, IC-705, FT-991A, FT-710, TS-590, TS-890…), or an interface such as a SignaLink |
| Radio | Any receiver in CW mode (or USB/LSB) with a tone between 300 and 1200 Hz |

---

## 2. Installation

### 2.1 Windows

1. Download **`CapivaraDecoderCW-1.2.2-Instalador.exe`** from the
   [Releases](../../releases) page.
2. Double-click the installer. It **doesn't ask for administrator rights** and comes
   with everything it needs, so you don't have to install Python.
3. If **"Windows protected your PC"** (SmartScreen) appears, click **More info ›
   Run anyway**. The warning appears because the installer doesn't have a paid
   code-signing certificate yet. It doesn't mean there is a virus.
4. When it finishes, open **Capivara Decoder CW** from the desktop or Start menu
   shortcut.

**To uninstall:** Settings › Apps › Capivara Decoder CW › Uninstall.

### 2.2 Linux

There are two formats. Use whichever suits you.

**AppImage (any distribution, nothing to install):**

```bash
chmod +x CapivaraDecoderCW-1.2.2-x86_64.AppImage
./CapivaraDecoderCW-1.2.2-x86_64.AppImage
```

> If your distribution complains about *FUSE*, run
> `./CapivaraDecoderCW-1.2.2-x86_64.AppImage --appimage-extract-and-run`.

**.deb package (Ubuntu, Debian, Mint, Pop!_OS):**

```bash
sudo apt install ./capivara-decoder-cw_1.2.2_amd64.deb
```

Then open **Capivara Decoder CW** from the applications menu, or run
`capivara-decoder-cw` in a terminal. To remove it:
`sudo apt remove capivara-decoder-cw`.

---

## 3. Connecting the radio to the computer

**Radio with USB (most current models):** a single USB cable carries the audio. On
the computer, the input shows up as **"USB Audio CODEC"** (Icom and Yaesu) or
**"USB Audio Device"**. Install the radio maker's USB driver first.

**Radio without USB:** use an interface (SignaLink, RigBlaster or similar), or run a
cable from the radio's headphone/ACC/DATA output to the sound card's **line** input
(blue). Avoid the microphone input (pink): its gain is high and it clips easily.

**On the radio:**

- **CW** mode with a 500 Hz or wider filter. Capivara has its own, narrower filters.
- CW tone (*pitch*) between **500 and 800 Hz**. 600 or 700 Hz is most common.
- AGC **fast** or **medium**.
- If the radio has a USB/ACC output level setting (e.g. *USB AF Output Level*),
  start at around 50%.

---

## 4. First-time setup

Open the program and click **⚙ Settings** (item 5 on the main window).

![Settings window](img/en_config_anotada.png)

| | Field | What to do |
|---|---|---|
| **A** | **Idioma / Language** | Choose **Português (Brasil)** or **English**. The first time, the program follows the system language. When you change it and click **Save**, it offers to restart so every screen uses the new language. |
| **B** | **Sound card (input)** and **Sample rate** | Choose the input the radio is connected to (e.g. *Microphone (USB Audio CODEC)*). Leave **48000 Hz**. If you get an error when starting, try 44100 Hz. **On Linux**, choose **pulse**, **pipewire** or **default** so the level control works. |
| **C** | **N1MM Logger+ integration** | Windows only. See [section 10](#10-n1mm-logger-integration-windows). |
| **D** | **Callsign validation** | Strictness level and the MASTER.SCP file. See [section 9](#9-callsign-validation-super-check-partial). |
| **E** | **Save / Cancel** | Saves everything. Settings are kept for next time. |

---

## 5. The main window

![Main window with numbered items](img/en_principal_anotada.png)

| # | Item | What it does |
|---|---|---|
| 1 | **▶ Start / ■ Stop** | Starts and stops listening to the sound card. |
| 2 | **WAV… and 1× / 2× / 4×** | Opens a WAV recording and sets the playback speed. |
| 3 | **Zoom** | Waterfall span: 300, 500, 1000, 2000 or 3000 Hz, always centered on the filter. |
| 4 | **● Record** | Records the incoming audio to a WAV file. |
| 5 | **⚙ Settings** | Language, sound card, N1MM and callsign validation. |
| 6 | **Brightness ☀ and Contrast ◐** | Adjust the waterfall colors. |
| 7 | **Compact** | Hides the waterfall and the tape, leaving only the controls and the text. |
| 8 | **📌 On top** | Keeps Capivara above other windows (e.g. N1MM). |
| 9 | **Spectrum and waterfall** | Show the signals. The light band is the filter and the dashed line is its center. **Click a signal to tune it.** The **mouse wheel** fine-tunes in 10 Hz steps (50 Hz with **Shift**). |
| 10 | **Dots and dashes** | Each element as it arrived, with the decoded letter and its Morse code underneath. Use it to check what the decoder "heard". |
| 11 | **Input (sound card level)** | The card's recording level without opening the system panel, a dBFS meter and the **Auto** button. |
| 12 | **Center frequency** | Filter tone in Hz. Type a value or use the arrows. |
| 13 | **Width** | Filter width: 50 to 1000 Hz. |
| 14 | **Slope** | Filter shape: Soft, Normal or Sharp. |
| 15 | **Options** | **AFC** (the filter follows the signal) and **Noise blanker** (removes clicks). |
| 16 | **Squelch** | Mutes the decoder when the signal is below the chosen threshold (in dB). |
| 17 | **Speed** | **Auto** learns the speed by itself, or you can fix a WPM value. |
| 18 | **Signal, WPM and SNR** | The LED lights up when a signal is present. WPM is the measured speed and SNR is the signal-to-noise ratio. |
| 19 | **Text line** | Text scrolls from right to left. **Click a callsign** to send it to N1MM. The **Clear** and **Copy** buttons sit beside it. |
| 20 | **History** | Earlier text, with the time. Callsigns are clickable here too. |
| 21 | **Status bar** | Shows the audio source, input level, filter, SCP database and CPU use. |

---

## 6. Decoding step by step

1. **Set up the sound card** (section 4) and click **▶ Start**.
2. **Check the input level (item 11).** Peaks should sit between the two small
   marks on the meter (**-20 to -6 dBFS**). With **Auto** on, the program adjusts it
   for you. If **⚠ INPUT CLIPPING** appears in the status bar, lower the level.
3. **Tune in:** click the signal's trace on the waterfall (item 9). The filter jumps
   to the signal and the signal moves to the middle of the screen. Use the mouse
   wheel for fine tuning.
4. **Watch the tape (item 10):** dots and dashes should look clean, one per element.
   If they look chopped up, narrow the filter. If the signal looks smeared, widen it.
5. **Read the text** on the line (19) and in the history (20).

**Tip:** for weak signals (QRP), use **Width 100 Hz**, **Slope Normal**,
**Squelch 0** and **Speed Auto**. The decoder is calibrated not to turn noise into
letters with these settings.

---

## 7. Filters and options

| Situation | What to use |
|---|---|
| Quiet band, strong signal | Width 200–300 Hz, Slope Normal |
| Weak signal (QRP, DX) | Width 100 Hz (50 Hz as a last resort), Slope Normal |
| Very close neighbor (contest) | Width 100 Hz, Slope **Sharp** |
| Signal with "echo" or a ringing sound | Slope **Soft** |
| Station drifting in frequency | **AFC** on |
| Rain static, electric fence, motor clicks | **Noise blanker** on |
| Stray letters with no signal at all | Raise **Squelch** 2 dB at a time |
| Very uneven sending (straight key) | **Speed Auto**. If the operator is very steady, fix the WPM. |

---

## 8. Text colors

| Color | Meaning |
|---|---|
| **Coral, underlined, with ✓** | Callsign **confirmed** in the Super Check Partial database |
| **Coral** | **Likely** callsign, accepted by the chosen validation level |
| Grey with `(SUGGESTION?)` | Looks like a callsign but was **rejected**. The similar callsign that does exist in the database is shown in brackets |
| Blue | Procedural words: CQ, DE, TEST, K, QRZ, TU, 5NN… |
| Pink | RST report (599, 5NN…) |
| Dark grey with `*` | A character that could not be read reliably |

---

## 9. Callsign validation (Super Check Partial)

**Super Check Partial** (SCP) is a list of callsigns that actually show up in
contests. Capivara uses it to tell real callsigns apart from "callsigns" produced
by decoding errors.

**How to get the MASTER.SCP file:**

- **If you use N1MM:** in N1MM, go to *Tools › Download latest check partial file*.
  Then, in Capivara, click **Find in N1MM** (area D in Settings).
- **Without N1MM:** download `MASTER.SCP` from
  [supercheckpartial.com](https://www.supercheckpartial.com/) and pick it with the
  📁 button.

The program reads **MASTER.SCP** (text) and **MASTER.DTA** (N1MM format). Update
the file before each contest.

**Validation levels:**

| Level | A callsign is accepted when… |
|---|---|
| **Minimal** | It is shaped like a callsign (prefix + digit + suffix) |
| **Normal** | It is in the database **or** was decoded the same way **twice** |
| **Aggressive** | It is in the database **or** was decoded the same way **3 times**, and it is not "almost equal" to a callsign in the database |
| **Paranoid** | **Only** if it is in the database |

**Normal** is the best place to start. In a contest with heavy QRM, use
**Aggressive**. For rare DX (which may not be in the database), use **Minimal** or
**Normal**.

---

## 10. N1MM Logger+ integration (Windows)

N1MM only runs on Windows, so this section doesn't apply to Linux. The Telnet
server works on every system, with any logger that accepts a DX Cluster over Telnet.

### 10.1 Click a callsign → N1MM

In **Settings › N1MM Logger+ integration**, tick:

- ☑ **Clicking a callsign types it into the N1MM entry window**
- ☑ **Wipe the fields first (Alt+W), cursor in Call**

With N1MM open, click any callsign on the line (19) or in the history (20).
Capivara brings the N1MM entry window to the front, wipes the fields and types the
callsign into the **Call** field. It **does not press Enter**, so you can check it
before logging.

### 10.2 Spots on the N1MM bandmap (optional)

1. In Capivara, tick ☑ **Also send a Telnet spot** and fill in **Your callsign**.
   The default port is **7300**.
2. In N1MM, open **Window › Telnet**. On the **Clusters** tab, click **Edit list**
   and add the line `Capivara  localhost:7300`.
3. Select **Capivara** and click **Connect**.

From then on, every callsign you click also becomes a spot on the bandmap.

### 10.3 Radio frequency from N1MM (optional)

This makes spots go out with the right frequency.

1. In Capivara, tick ☑ **Get the radio frequency from N1MM (UDP RadioInfo)**, port
   **12060**.
2. In N1MM, open **Config › Configure Ports, Mode Control, Winkey, etc. › Broadcast
   Data**, tick **Radio** and enter the address `127.0.0.1:12060`.

The status bar then shows, for example, `N1MM: 7025.30 kHz CW`.

---

## 11. Compact mode and "On top"

During a contest, N1MM usually fills the screen. Click **Compact** (item 7) to hide
the waterfall and the tape, and **📌 On top** (item 8) so Capivara always stays
visible. Resize and place the window wherever you like: its size and position are
saved.

![Compact mode](img/en_compacto.png)

---

## 12. Recording and opening WAV files

- **● Record** saves the incoming audio to
  `Documents/CapivaraCW/gravacao_YYYYMMDD_HHMMSS.wav`. Click again to stop.
- **WAV…** opens a recording, from any program, for decoding. Use **2×** or **4×**
  to go faster.

Recordings help with bug reports: if the decoder gets something wrong, record that
part and attach it to the *Issue*.

---

## 13. Where files are kept

| | Windows | Linux |
|---|---|---|
| Program | `%LOCALAPPDATA%\Programs\Capivara Decoder CW` | AppImage: wherever you saved it · .deb: `/opt/capivara-decoder-cw` |
| Settings | `%APPDATA%\CapivaraCW\garimpo.ini` | `~/.config/CapivaraCW/garimpo.ini` |
| Error log | `%APPDATA%\CapivaraCW\erro.log` | `~/.config/CapivaraCW/erro.log` |
| Recordings | `Documents\CapivaraCW` | `~/Documents/CapivaraCW` |

To go back to the factory settings, close the program and delete `garimpo.ini`.

---

## 14. Troubleshooting

**The waterfall stays black and the meter doesn't move.**
The wrong sound card is selected, or the radio isn't sending audio. Check the card in
Settings and the USB/ACC output level in the radio's menu.

**"Error opening the sound card".**
A different sample rate may fix it (44100 Hz). Close programs that may be using the
same input exclusively (WSJT-X, fldigi).

**⚠ INPUT CLIPPING.**
The audio is too loud and arrives clipped. Turn **Auto** on, or lower the input level
(item 11) and the radio's output level.

**Letters appear on an empty band.**
Raise the **Squelch** and see whether the **Noise blanker** helps. If it keeps
happening, record a sample and post it on GitHub.

**The signal is there, but the text is wrong.**
Check on the tape (item 10) whether the dots and dashes are right. Narrow the filter
if there are neighbors, use **AFC** if the signal drifts, and leave **Speed** on
Auto.

**Clicking a callsign doesn't reach N1MM.**
N1MM must be open with its entry window visible. Check the option in section 10.1.
The status bar shows a message saying what happened.

**Linux: the level control (Auto) doesn't show up.**
In Settings, choose the **pulse**, **pipewire** or **default** device. "hw:" devices
have no volume control through PulseAudio/PipeWire.

**The program closed by itself.**
Attach the `erro.log` file (see section 13) to a GitHub *Issue*.

---

## 15. Trial period and license

The program is fully functional for **60 days** from the first time you open it.
The days left are shown in the window title, for example
*"Capivara Decoder CW — trial: 45 day(s) left"*.

- During the last week, the program reminds you of the deadline when it opens.
- When the 60 days are over, the license screen appears. Without a key, the program
  won't open.

![License screen](img/en_licenca.png)

**To activate:**

1. Get a license from the author. You receive a **key** tied to your **callsign**.
2. Click **🔑 Activate** on the top bar, or wait for the screen to appear when the
   trial ends.
3. Type your **callsign**, **paste the key** (with or without the dashes), then
   click **Activate**.

The key works for your callsign **on any computer** (Windows or Linux) and needs no
internet connection. Once activated, the title shows *"licensed to PY2XXX"* and the
🔑 button disappears. Uninstalling and reinstalling does not restart the trial.

---

*Capivara Decoder CW: a Brazilian CW decoder, written from scratch.
A production of AntenaAtiva.com.br · PY2CER, Carlos Rincon. 73!*
