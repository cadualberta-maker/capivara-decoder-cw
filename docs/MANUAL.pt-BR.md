# Capivara Decoder CW — Manual do Usuário

**Versão 1.2.2 · Windows e Linux** · [English version](MANUAL.en.md)

O Capivara Decoder CW transforma em texto o CW (código Morse) que sai do seu rádio.
O áudio entra pela placa de som e o programa mostra, em tempo real, o sinal na
cascata, os pontos e traços e o texto decodificado. Os indicativos aparecem
destacados e, no Windows, vão para o N1MM Logger+ com um clique.

---

## Sumário

1. [O que você precisa](#1-o-que-você-precisa)
2. [Instalação](#2-instalação)
   - [Windows](#21-windows)
   - [Linux](#22-linux)
3. [Ligando o rádio ao computador](#3-ligando-o-rádio-ao-computador)
4. [Primeira configuração](#4-primeira-configuração)
5. [A tela principal](#5-a-tela-principal)
6. [Decodificando passo a passo](#6-decodificando-passo-a-passo)
7. [Filtros e ajustes](#7-filtros-e-ajustes)
8. [Cores do texto](#8-cores-do-texto)
9. [Validação de indicativos (Super Check Partial)](#9-validação-de-indicativos-super-check-partial)
10. [Integração com o N1MM Logger+ (Windows)](#10-integração-com-o-n1mm-logger-windows)
11. [Modo compacto e "No topo"](#11-modo-compacto-e-no-topo)
12. [Gravar e abrir arquivos WAV](#12-gravar-e-abrir-arquivos-wav)
13. [Onde ficam os arquivos](#13-onde-ficam-os-arquivos)
14. [Problemas comuns](#14-problemas-comuns)
15. [Período de teste e licença](#15-período-de-teste-e-licença)

---

## 1. O que você precisa

| Item | Mínimo |
|---|---|
| Computador | Qualquer PC dos últimos 10 anos. O programa usa menos de 10% da CPU |
| Sistema | Windows 10 ou 11 (64 bits) · Linux x86-64 (Ubuntu 20.04 ou mais novo, Debian 11+, Fedora 36+, Mint 20+) |
| Áudio | Placa de som com entrada, ou a "USB Audio CODEC" de rádios com USB (IC-7300, IC-705, FT-991A, FT-710, TS-590, TS-890 etc.), ou uma interface como a SignaLink |
| Rádio | Qualquer receptor em modo CW (ou USB/LSB) com tom entre 300 e 1200 Hz |

---

## 2. Instalação

### 2.1 Windows

1. Baixe o **`CapivaraDecoderCW-1.2.2-Instalador.exe`** na página de
   [Releases](../../releases).
2. Dê dois cliques no instalador. Ele **não pede senha de administrador** e já traz
   tudo o que precisa: não é preciso instalar o Python.
3. Se aparecer **"O Windows protegeu o computador"** (SmartScreen), clique em
   **Mais informações › Executar assim mesmo**. O aviso aparece porque o instalador
   ainda não tem assinatura digital paga, e não indica vírus.
4. Ao terminar, abra o **Capivara Decoder CW** pelo atalho na Área de Trabalho ou no
   Menu Iniciar.

**Para desinstalar:** Configurações › Aplicativos › Capivara Decoder CW › Desinstalar.

### 2.2 Linux

Há dois formatos. Use o que for mais prático para você.

**AppImage (qualquer distribuição, sem instalar):**

```bash
chmod +x CapivaraDecoderCW-1.2.2-x86_64.AppImage
./CapivaraDecoderCW-1.2.2-x86_64.AppImage
```

> Se a distribuição reclamar de *FUSE*, rode com
> `./CapivaraDecoderCW-1.2.2-x86_64.AppImage --appimage-extract-and-run`.

**Pacote .deb (Ubuntu, Debian, Mint, Pop!_OS):**

```bash
sudo apt install ./capivara-decoder-cw_1.2.2_amd64.deb
```

Depois, abra o **Capivara Decoder CW** pelo menu de aplicativos ou rode
`capivara-decoder-cw` no terminal. Para remover:
`sudo apt remove capivara-decoder-cw`.

---

## 3. Ligando o rádio ao computador

**Rádio com USB (a maioria dos modelos atuais):** um único cabo USB leva o áudio.
No computador, a entrada aparece como **"USB Audio CODEC"** (Icom e Yaesu) ou
**"USB Audio Device"**. Instale antes o driver USB do fabricante do rádio.

**Rádio sem USB:** use uma interface (SignaLink, RigBlaster ou similar) ou um cabo da
saída de fone/ACC/DATA do rádio para a entrada **de linha** (azul) da placa de som.
Evite a entrada de microfone (rosa): ela tem ganho alto e satura com facilidade.

**No rádio:**

- Modo **CW** com filtro de 500 Hz ou mais largo. O Capivara tem filtros próprios e
  mais estreitos.
- Tom de CW (*pitch*) entre **500 e 800 Hz**. 600 ou 700 Hz são o mais comum.
- AGC em **rápido** ou **médio**.
- Se o rádio tiver controle de nível de saída USB/ACC (ex.: *USB AF Output Level*),
  comece em torno de 50%.

---

## 4. Primeira configuração

Abra o programa e clique em **⚙ Configurações** (item 5 da tela principal).

![Janela de Configurações](img/pt_BR_config_anotada.png)

| | Campo | O que fazer |
|---|---|---|
| **A** | **Idioma / Language** | Escolha **Português (Brasil)** ou **English**. Na primeira vez, o programa segue o idioma do sistema. Ao trocar e clicar em **Salvar**, ele oferece reiniciar para aplicar em todas as telas. |
| **B** | **Placa de som** e **Taxa de amostragem** | Escolha a entrada onde o rádio está ligado (ex.: *Microfone (USB Audio CODEC)*). Deixe **48000 Hz**. Se der erro ao iniciar, teste 44100 Hz. **No Linux**, escolha **pulse**, **pipewire** ou **default** para que o controle de nível funcione. |
| **C** | **Integração com o N1MM Logger+** | Só no Windows. Veja a [seção 10](#10-integração-com-o-n1mm-logger-windows). |
| **D** | **Validação de indicativos** | Nível de rigor e arquivo MASTER.SCP. Veja a [seção 9](#9-validação-de-indicativos-super-check-partial). |
| **E** | **Salvar / Cancelar** | Salva tudo. As configurações ficam guardadas para a próxima vez. |

---

## 5. A tela principal

![Tela principal com os itens numerados](img/pt_BR_principal_anotada.png)

| Nº | Item | Para que serve |
|---|---|---|
| 1 | **▶ Iniciar / ■ Parar** | Liga e desliga a escuta da placa de som. |
| 2 | **WAV… e 1× / 2× / 4×** | Abre uma gravação WAV e escolhe a velocidade de reprodução. |
| 3 | **Zoom** | Largura da cascata: 300, 500, 1000, 2000 ou 3000 Hz, sempre centrada no filtro. |
| 4 | **● Gravar** | Grava em WAV o áudio que está entrando. |
| 5 | **⚙ Configurações** | Idioma, placa de som, N1MM e validação de indicativos. |
| 6 | **Brilho ☀ e Contraste ◐** | Ajustam as cores da cascata. |
| 7 | **Compacto** | Esconde a cascata e a fita e deixa só os controles e o texto. |
| 8 | **📌 No topo** | Mantém o Capivara por cima das outras janelas (ex.: N1MM). |
| 9 | **Espectro e cascata** | Mostram os sinais. A faixa clara é o filtro e a linha tracejada é o centro. **Clique num sinal para sintonizar.** A **roda do mouse** faz ajuste fino de 10 Hz (com **Shift**, 50 Hz). |
| 10 | **Pontos e traços** | Cada elemento como chegou, com a letra decodificada e o código Morse embaixo. Ajuda a conferir o que o decodificador "ouviu". |
| 11 | **Entrada (volume da placa)** | Volume de gravação da placa sem abrir o painel do sistema, medidor em dBFS e botão **Auto**. |
| 12 | **Frequência central** | Tom do filtro em Hz. Digite ou use as setas. |
| 13 | **Largura** | Largura do filtro: 50 a 1000 Hz. |
| 14 | **Inclinação** | Formato do filtro: Suave, Normal ou Abrupta. |
| 15 | **Ajustes** | **AFC** (o filtro segue o sinal) e **Redutor de ruído** (corta estalos). |
| 16 | **Squelch** | Silencia o decodificador quando o sinal está abaixo do limiar escolhido (em dB). |
| 17 | **Velocidade** | **Auto** aprende a velocidade sozinho, ou você pode fixar um valor em WPM. |
| 18 | **Sinal, WPM e SNR** | O LED acende quando há sinal. WPM é a velocidade medida e SNR é a relação sinal/ruído. |
| 19 | **Linha de texto** | O texto corre da direita para a esquerda. **Clique num indicativo** para mandá-lo ao N1MM. Os botões **Limpar** e **Copiar** ficam ao lado. |
| 20 | **Histórico** | O texto que já passou, com a hora. Os indicativos também são clicáveis aqui. |
| 21 | **Barra de status** | Mostra a fonte do áudio, o nível de entrada, o filtro, o banco SCP e o uso de CPU. |

---

## 6. Decodificando passo a passo

1. **Configure a placa** (seção 4) e clique em **▶ Iniciar**.
2. **Confira o nível de entrada (item 11).** Os picos devem ficar entre as duas
   marquinhas do medidor (**-20 a -6 dBFS**). Com **Auto** ligado, o programa ajusta
   sozinho. Se aparecer **⚠ ENTRADA SATURADA** na barra de status, baixe o volume.
3. **Sintonize:** clique no traço do sinal na cascata (item 9). O filtro vai para o
   sinal e ele fica no meio da tela. Para ajustar fino, use a roda do mouse.
4. **Acompanhe a fita (item 10):** os pontos e traços devem aparecer limpos, um por
   elemento. Se estiverem picotados, estreite o filtro. Se o sinal estiver "borrado",
   alargue.
5. **Leia o texto** na linha (19) e no histórico (20).

**Dica:** para sinais fracos (QRP), use **Largura 100 Hz**, **Inclinação Normal**,
**Squelch 0** e **Velocidade Auto**. O decodificador foi calibrado para não
transformar ruído em letras nessa configuração.

---

## 7. Filtros e ajustes

| Situação | O que usar |
|---|---|
| Banda calma, sinal forte | Largura 200–300 Hz, Inclinação Normal |
| Sinal fraco (QRP, DX) | Largura 100 Hz (ou 50 Hz em último caso), Inclinação Normal |
| Estação vizinha muito perto (contest) | Largura 100 Hz, Inclinação **Abrupta** |
| Sinal com "eco" ou som de sino | Inclinação **Suave** |
| Estação derivando de frequência | **AFC** ligado |
| Estalos de chuva, cerca elétrica, motor | **Redutor de ruído** ligado |
| Aparecem letras soltas sem sinal nenhum | Suba o **Squelch** de 2 em 2 dB |
| Velocidade muito irregular (manipulador manual) | **Velocidade Auto**. Se o operador for muito constante, fixe o WPM. |

---

## 8. Cores do texto

| Cor | Significado |
|---|---|
| **Coral sublinhado com ✓** | Indicativo **confirmado** no banco Super Check Partial |
| **Coral** | Indicativo **provável**, aceito pelo nível de validação escolhido |
| Cinza com `(SUGESTÃO?)` | Parece indicativo, mas foi **rejeitado**. Entre parênteses vem o indicativo parecido que existe no banco |
| Azul | Palavras de serviço: CQ, DE, TEST, K, QRZ, TU, 5NN… |
| Rosa | Reportagem RST (599, 5NN…) |
| Cinza escuro com `*` | Caractere que não deu para ler com segurança |

---

## 9. Validação de indicativos (Super Check Partial)

O **Super Check Partial** (SCP) é uma lista de indicativos que realmente aparecem em
contests. O Capivara usa essa lista para separar indicativos verdadeiros de
"indicativos" criados por erros de decodificação.

**Como obter o arquivo MASTER.SCP:**

- **Se você usa o N1MM:** no N1MM, vá em *Tools › Download latest check partial
  file*. Depois, no Capivara, clique em **Procurar no N1MM** (área D das
  Configurações).
- **Sem o N1MM:** baixe o `MASTER.SCP` em
  [supercheckpartial.com](https://www.supercheckpartial.com/) e escolha o arquivo
  no botão 📁.

O programa aceita **MASTER.SCP** (texto) e **MASTER.DTA** (formato do N1MM).
Atualize o arquivo antes de cada contest.

**Níveis de validação:**

| Nível | Um indicativo é aceito quando… |
|---|---|
| **Mínima** | Tem formato de indicativo (prefixo + número + sufixo) |
| **Normal** | Está no banco **ou** foi decodificado igual **2 vezes** |
| **Agressiva** | Está no banco **ou** foi decodificado igual **3 vezes**, e não é "quase igual" a um indicativo do banco |
| **Paranoica** | **Só** se estiver no banco |

A **Normal** é o melhor ponto de partida. Em contest com muito QRM, use a
**Agressiva**. Para DX raro (que pode não estar no banco), use **Mínima** ou
**Normal**.

---

## 10. Integração com o N1MM Logger+ (Windows)

O N1MM só existe para Windows, então esta seção não se aplica ao Linux.
O servidor Telnet funciona em todos os sistemas e serve para qualquer logger que
aceite DX Cluster por Telnet.

### 10.1 Clique no indicativo → N1MM

Nas **Configurações › Integração com o N1MM Logger+**, marque:

- ☑ **Clique no indicativo digita na janela de entrada do N1MM**
- ☑ **Limpar os campos antes (Alt+W), cursor no Call**

Com o N1MM aberto, clique em qualquer indicativo na linha (19) ou no histórico
(20). O Capivara traz a janela de entrada do N1MM para a frente, limpa os campos e
digita o indicativo no campo **Call**. Ele **não aperta Enter**, então você confere
antes de logar.

### 10.2 Spots no bandmap do N1MM (opcional)

1. No Capivara, marque ☑ **Também enviar spot por Telnet** e preencha **Seu
   indicativo**. A porta padrão é **7300**.
2. No N1MM, abra **Window › Telnet**. Na aba **Clusters**, clique em **Edit list** e
   adicione a linha `Capivara  localhost:7300`.
3. Selecione **Capivara** e clique em **Connect**.

Daí em diante, cada indicativo clicado também vira um spot no bandmap.

### 10.3 Frequência do rádio vinda do N1MM (opcional)

Assim, os spots saem com a frequência certa.

1. No Capivara, marque ☑ **Pegar a frequência do rádio pelo N1MM (UDP RadioInfo)**,
   porta **12060**.
2. No N1MM, abra **Config › Configure Ports, Mode Control, Winkey, etc. › Broadcast
   Data**, marque **Radio** e coloque o endereço `127.0.0.1:12060`.

A barra de status passa a mostrar, por exemplo, `N1MM: 7025.30 kHz CW`.

---

## 11. Modo compacto e "No topo"

Durante o contest, a tela costuma estar ocupada pelo N1MM. Clique em **Compacto**
(item 7) para esconder a cascata e a fita, e em **📌 No topo** (item 8) para o
Capivara ficar sempre visível. Redimensione e posicione a janela onde preferir: o
tamanho e a posição ficam salvos.

![Modo compacto](img/pt_BR_compacto.png)

---

## 12. Gravar e abrir arquivos WAV

- **● Gravar** salva o áudio que está entrando em
  `Documentos/CapivaraCW/gravacao_AAAAMMDD_HHMMSS.wav`. Clique de novo para parar.
- **WAV…** abre uma gravação, de qualquer programa, para decodificar. Use **2×** ou
  **4×** para passar mais rápido.

As gravações ajudam a relatar problemas: se o decodificador errar algo, grave o
trecho e envie junto com a *Issue*.

---

## 13. Onde ficam os arquivos

| | Windows | Linux |
|---|---|---|
| Programa | `%LOCALAPPDATA%\Programs\Capivara Decoder CW` | AppImage: onde você salvou · .deb: `/opt/capivara-decoder-cw` |
| Configurações | `%APPDATA%\CapivaraCW\garimpo.ini` | `~/.config/CapivaraCW/garimpo.ini` |
| Registro de erro | `%APPDATA%\CapivaraCW\erro.log` | `~/.config/CapivaraCW/erro.log` |
| Gravações | `Documentos\CapivaraCW` | `~/Documentos/CapivaraCW` (ou `~/Documents/CapivaraCW`) |

Para voltar às configurações de fábrica, feche o programa e apague o arquivo
`garimpo.ini`.

---

## 14. Problemas comuns

**A cascata fica preta e o medidor não se mexe.**
A placa errada está selecionada, ou o rádio não está mandando áudio. Confira a placa
nas Configurações e o nível de saída USB/ACC no menu do rádio.

**"Erro ao abrir a placa".**
Outra taxa de amostragem pode resolver (44100 Hz). Feche programas que estejam
usando a mesma entrada com exclusividade (WSJT-X, fldigi).

**⚠ ENTRADA SATURADA.**
O áudio está alto demais e chega cortado. Ligue o **Auto** ou baixe o volume da
entrada (item 11) e o nível de saída do rádio.

**Aparecem letras com a banda vazia.**
Suba o **Squelch** e confira se o **Redutor de ruído** ajuda. Se continuar, grave
um trecho e envie no GitHub.

**O sinal está lá, mas sai texto errado.**
Confira na fita (item 10) se os pontos e traços estão certos. Estreite o filtro se
houver vizinhos, use **AFC** se o sinal deriva e deixe a **Velocidade** em Auto.

**O clique no indicativo não vai para o N1MM.**
O N1MM precisa estar aberto e com a janela de entrada visível. Confira a opção na
seção 10.1. A barra de status mostra a mensagem do que aconteceu.

**Linux: o controle de nível (Auto) não aparece.**
Nas Configurações, escolha a placa **pulse**, **pipewire** ou **default**. As
placas "hw:" não têm controle de volume pelo PulseAudio/PipeWire.

**O programa fechou sozinho.**
Envie o arquivo `erro.log` (veja a seção 13) numa *Issue* no GitHub.

---

## 15. Período de teste e licença

O programa funciona completo por **60 dias** a partir da primeira vez que é aberto.
Os dias que faltam aparecem no título da janela, por exemplo
*"Capivara Decoder CW — teste: 45 dia(s) restante(s)"*.

- Na última semana, o programa lembra do prazo ao abrir.
- Quando os 60 dias acabam, aparece a tela de licença. Sem a chave, o programa não
  abre.

![Tela de licença](img/pt_BR_licenca.png)

**Para ativar:**

1. Adquira a licença com o autor. Você recebe uma **chave** ligada ao seu
   **indicativo**.
2. Clique em **🔑 Ativar** na barra de cima, ou espere a tela aparecer no fim do
   teste.
3. Digite o seu **indicativo** e **cole a chave** (com ou sem os tracinhos), depois
   clique em **Ativar**.

A chave vale para o seu indicativo **em qualquer computador** (Windows ou Linux) e
não precisa de internet. Depois de ativado, o título mostra *"licenciado para
PY2XXX"* e o botão 🔑 some. Desinstalar e reinstalar não reinicia o período de
teste.

---

*Capivara Decoder CW: um decodificador CW brasileiro, feito do zero.
Uma produção AntenaAtiva.com.br · PY2CER, Carlos Rincon. 73!*
