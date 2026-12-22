<p align="center">
  <img src="docs/img/banner.png" alt="Capivara Decoder CW" width="100%">
</p>

<p align="center">
  <a href="../../releases/latest"><img alt="Download" src="https://img.shields.io/badge/baixar-v1.2.2-2ee6a6?style=for-the-badge"></a>
  <a href="https://antenaativa.com.br/decodificador-de-cw-capivara/"><img alt="AntenaAtiva.com.br" src="https://img.shields.io/badge/p%C3%A1gina_oficial-AntenaAtiva.com.br-C2410C?style=for-the-badge"></a>
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4?style=for-the-badge&logo=windows">
  <img alt="Linux" src="https://img.shields.io/badge/Linux-AppImage%20%7C%20.deb-f7c600?style=for-the-badge&logo=linux&logoColor=black">
  <img alt="Licença comercial" src="https://img.shields.io/badge/licen%C3%A7a-comercial-ffbf3c?style=for-the-badge">
</p>

<p align="center">
  <b>Português</b> · <a href="README.en.md">English</a>
</p>

# Capivara Decoder CW 🇧🇷

**Decodificador de CW (código Morse) em tempo real, feito no Brasil.**
Ligue o rádio na placa de som, clique no sinal e leia o texto. Os indicativos
aparecem destacados, conferidos no Super Check Partial, e com um clique vão para o
N1MM Logger+.

🌐 **Página oficial:** [antenaativa.com.br/decodificador-de-cw-capivara](https://antenaativa.com.br/decodificador-de-cw-capivara/)

O programa foi escrito do zero, em Python, e não usa código de nenhum outro skimmer.

<p align="center">
  <img src="docs/img/pt_BR_principal.png" alt="Tela principal" width="85%">
</p>

## ✨ Recursos

- ⏳ **60 dias de teste grátis,** com todos os recursos. Depois, ative com uma chave de licença ligada ao seu indicativo.

- 🎯 **Sinal sempre no centro da tela:** clique na cascata para sintonizar e use a
  roda do mouse para o ajuste fino.
- 🟢 **Fita de pontos e traços:** mostra o que o decodificador "ouviu", com a letra e
  o código embaixo.
- 🎛️ **Filtros completos:** largura de 50 a 1000 Hz, três inclinações (Suave, Normal,
  Abrupta), **AFC**, **redutor de ruído**, **squelch** e velocidade automática ou fixa.
- 🔇 **Alta sensibilidade sem inventar letras:** o squelch é calibrado para pegar
  sinais QRP sem transformar ruído em texto.
- 🎚️ **Nível de entrada na própria tela,** com o botão **Auto**, que evita saturar a
  placa.
- ✅ **Validação de indicativos (Super Check Partial)** com os níveis Mínima, Normal,
  Agressiva e Paranoica, e sugestão do indicativo correto ("PY2AB? → PY2ABC").
- 📋 **Integração com o N1MM Logger+:** o clique no indicativo vai para a janela de
  entrada, há spots por Telnet no bandmap e a frequência do rádio chega por UDP.
- 🪟 **Modo compacto** e **sempre no topo,** para ficar ao lado do N1MM no contest.
- ⏺️ **Grava e reproduz WAV** a 1×, 2× ou 4×.
- 🌐 **Português e inglês,** escolhidos nas Configurações.

## ⬇️ Download

| Sistema | Arquivo | Como instalar |
|---|---|---|
| **Windows 10/11** | `CapivaraDecoderCW-1.2.2-Instalador.exe` | Dois cliques. Não precisa de administrador nem de Python |
| **Linux (qualquer)** | `CapivaraDecoderCW-1.2.2-x86_64.AppImage` | `chmod +x` e abrir |
| **Ubuntu / Debian / Mint** | `capivara-decoder-cw_1.2.2_amd64.deb` | `sudo apt install ./capivara-decoder-cw_1.2.2_amd64.deb` |

Baixe os arquivos na página **[Releases](../../releases/latest)** ou na **[página oficial do Capivara no AntenaAtiva.com.br](https://antenaativa.com.br/decodificador-de-cw-capivara/)**, que tem o manual completo, vídeos e novidades.

## 📖 Manual

- **[Manual do Usuário (português)](docs/MANUAL.pt-BR.md)**: instalação no Windows,
  Linux, ligação do rádio, todas as telas explicadas, N1MM, Super Check Partial
  e solução de problemas.
- **[User Manual (English)](docs/MANUAL.en.md)**
- Versões em PDF: [português](docs/Manual_CapivaraDecoderCW_pt-BR.pdf) ·
  [English](docs/Manual_CapivaraDecoderCW_en.pdf)

<p align="center">
  <img src="docs/img/pt_BR_compacto.png" alt="Modo compacto" width="48%">
  &nbsp;
  <img src="docs/img/pt_BR_config_anotada.png" alt="Configurações" width="34%">
</p>

## 📊 Desempenho

Os números abaixo vêm do banco de testes do projeto (`testes/banco.py`), com
gravações reais de banda e sinais QRP sintéticos:

| Medida | Resultado |
|---|---|
| Taxa de erro de caracteres (CER) em gravações reais | **9,8%** (a versão anterior tinha 15,6%) |
| Letras falsas com só ruído (6 fontes de ruído reais e sintéticas) | **0** |
| Sinal QRP a -5 dB SNR (2500 Hz), filtro de 50 Hz | **91%** dos caracteres corretos (a versão anterior acertava 58%) |

<p align="center"><img src="docs/img/sensibilidade.png" alt="Sensibilidade" width="70%"></p>

## 🛠️ Rodar a partir do código-fonte

Requer Python 3.10 ou mais novo.

```bash
git clone https://github.com/cadualberta-maker/capivara-decoder-cw.git
cd capivara-decoder-cw
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt      # Windows: .venv\Scripts\pip ...
.venv/bin/python capivara_cw.py                # Windows: .venv\Scripts\python ...
```

Para rodar os testes, use `python testes/banco.py` (ou `--rapido`).

### Montar os pacotes

| Pacote | Comando | Requisitos |
|---|---|---|
| Instalador Windows | `instalador/montar_instalador.sh` | Linux com `curl`, `unzip`, `pip` e `makensis` (NSIS). Embute o Python oficial *embeddable* |
| AppImage + .deb | `linux/montar_linux.sh` | Linux x86-64 com `curl`, `mksquashfs` e `dpkg-deb` |

## 📁 Estrutura

```
capivara_cw.py          ponto de entrada (interface gráfica)
garimpo/
  gui.py                janela principal, configurações e widgets (PySide6)
  simples.py            decodificador de um sinal: mixer, filtros e squelch calibrado
  canal.py              detector de elementos e temporização Morse adaptativa
  morse.py              tabela Morse
  scp.py                leitura do MASTER.SCP/DTA e validação de indicativos
  n1mm.py               N1MM: digitação na janela, UDP RadioInfo, spots
  volume_entrada.py     controle de nível da entrada (Windows, Linux) e Auto
  i18n.py               traduções (português ↔ inglês)
  telnet.py             servidor Telnet no formato DX Cluster
  indicativos.py        reconhecimento de indicativos, CQ e TEST
  skimmer.py, espectro.py, cascata.py   skimmer multicanal (linha de comando)
garimpo_cw.py           skimmer multicanal pela linha de comando (experimental)
testes/                 banco de testes (CER, QRP, ruído)
docs/                   manuais e imagens
instalador/             script do instalador Windows (NSIS)
linux/                  script do AppImage e do .deb
```

## 🤝 Como contribuir

- Achou um erro? Abra uma **[Issue](../../issues)**. Se for de decodificação, anexe
  uma gravação WAV curta (use o botão **● Gravar**).
- As traduções ficam em `garimpo/i18n.py`. Para incluir outro idioma, acrescente um
  dicionário como o `EN`.
- Sugestões de código são bem-vindas pelas *Issues*. Antes de propor uma mudança, rode `python testes/banco.py`: o
  teste "Só ruído" precisa continuar dando **0 letras falsas**.

## 🔑 Licença de uso

O Capivara Decoder CW pode ser usado **grátis por 60 dias**, com todos os recursos.
Para continuar depois disso, adquira uma licença com o autor (contato pela [página do Capivara no Antena Ativa](https://antenaativa.com.br/decodificador-de-cw-capivara/)).
A chave vale para o seu indicativo, em qualquer computador Windows ou Linux.

## 📄 Licença

O código está publicado para consulta, mas **não é software livre**: o uso depois dos 60 dias
exige chave, e é proibido remover o bloqueio do teste, copiar ou revender o programa. Veja a
[licença completa](LICENSE).

**Uma produção [AntenaAtiva.com.br](https://antenaativa.com.br/decodificador-de-cw-capivara/) ·
PY2CER, Carlos Rincon**

---

<p align="center"><i>73 de Capivara Decoder CW</i> 🐾</p>
