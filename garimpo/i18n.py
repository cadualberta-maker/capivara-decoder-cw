"""Idioma da interface: Português (Brasil) e Inglês.

Os textos do programa são escritos em português; _() devolve a tradução em inglês
quando esse idioma está ativo. Textos com {} são modelos para .format().
"""
import locale

IDIOMAS = {'pt_BR': 'Português (Brasil)', 'en': 'English'}
_atual = 'pt_BR'


def idioma_do_sistema():
    try:
        from PySide6.QtCore import QLocale
        nome = QLocale.system().name()
    except Exception:
        nome = (locale.getlocale()[0] or '')
    return 'pt_BR' if nome.lower().startswith('pt') else 'en'


def define(idioma):
    global _atual
    _atual = idioma if idioma in IDIOMAS else 'pt_BR'


def atual():
    return _atual


def _(texto):
    if _atual == 'pt_BR' or not texto:
        return texto
    t = EN.get(texto)
    if t is not None:
        return t
    if texto.isupper():                       # títulos em maiúsculas
        t = EN.get(texto.capitalize()) or EN.get(texto.title())
        if t:
            return t.upper()
    return texto


EN = {
    # ---------------------------------------------------------------- barra
    '▶  Iniciar': '▶  Start',
    '■  Parar': '■  Stop',
    'WAV…': 'WAV…',
    'Abrir uma gravação WAV': 'Open a WAV recording',
    'Velocidade de reprodução do arquivo WAV': 'WAV playback speed',
    'Zoom': 'Zoom',
    'Largura da cascata, sempre centrada no sinal': 'Waterfall span, always centered on the signal',
    '● Gravar': '● Record',
    '■  Gravando…': '■  Recording…',
    'Grava o áudio que está entrando num arquivo WAV (Documentos\\CapivaraCW)':
        'Records the incoming audio to a WAV file (Documents\\CapivaraCW)',
    '⚙  Configurações': '⚙  Settings',
    'Brilho da cascata': 'Waterfall brightness',
    'Contraste da cascata': 'Waterfall contrast',
    'Compacto': 'Compact',
    'Esconde a cascata e a fita: fica só controles e texto (bom ao lado do N1MM)':
        'Hides the waterfall and tape: only controls and text (good next to N1MM)',
    '📌 No topo': '📌 On top',
    'Mantém o Capivara por cima das janelas do N1MM': 'Keeps Capivara above the N1MM windows',
    # ---------------------------------------------------------------- painéis
    'Clique em Iniciar para ouvir a placa de som': 'Click Start to listen to the sound card',
    'PONTOS E TRAÇOS': 'DOTS AND DASHES',
    'Os pontos e traços aparecem aqui': 'Dots and dashes show up here',
    'ÁUDIO SATURADO — baixe o volume de entrada da placa': 'AUDIO CLIPPING — lower the sound card input level',
    'O texto decodificado fica guardado aqui. Clique num indicativo para mandar ao N1MM.':
        'Decoded text is kept here. Click a callsign to send it to N1MM.',
    'Limpar': 'Clear',
    'Copiar': 'Copy',
    'Copia todo o histórico': 'Copies the whole history',
    # ---------------------------------------------------------------- cartões
    'Entrada (volume da placa)': 'Input (sound card level)',
    'Volume de gravação da placa (o mesmo das Configurações de Som do Windows)':
        'Sound card recording level (the same as in the Windows Sound settings)',
    'Ajusta o volume sozinho: abaixa quando satura, sobe quando está fraco':
        'Adjusts the level by itself: lowers it when clipping, raises it when too weak',
    'Volume de gravação de: {}': 'Recording level of: {}',
    'Frequência central': 'Center frequency',
    'Largura': 'Width',
    'Inclinação': 'Slope',
    'Suave': 'Soft', 'Normal': 'Normal', 'Abrupta': 'Sharp',
    'Suave: menos "eco" no sinal. Abrupta: corta melhor sinais vizinhos.':
        'Soft: less "ringing". Sharp: rejects nearby signals better.',
    'Ajustes': 'Options',
    'AFC': 'AFC',
    'O filtro acompanha o sinal automaticamente se ele derivar': 'The filter follows the signal if it drifts',
    'Redutor de ruído': 'Noise blanker',
    'Corta estalos e ruído impulsivo antes do filtro': 'Removes clicks and impulse noise before the filter',
    'Squelch': 'Squelch',
    'Velocidade': 'Speed',
    'Auto': 'Auto',
    'Auto: aprende a velocidade sozinho. Ou fixe um valor.': 'Auto: learns the speed by itself. Or set a fixed value.',
    'Sinal': 'Signal',
    'WPM': 'WPM', 'SNR': 'SNR',
    # ---------------------------------------------------------------- barra de status
    'Parado': 'Stopped',
    'Fim do arquivo': 'End of file',
    'Placa {} · {} Hz': 'Card {} · {} Hz',
    'Arquivo: {}': 'File: {}',
    'Entrada: –': 'Input: –',
    'Entrada: {} dBFS': 'Input: {} dBFS',
    'Nível do áudio que chega na placa. Ideal: picos entre -20 e -6 dBFS.':
        'Audio level reaching the card. Ideal: peaks between -20 and -6 dBFS.',
    '⚠ ENTRADA SATURADA ({}%): baixe o volume de gravação': '⚠ INPUT CLIPPING ({}%): lower the recording level',
    'Filtro: {} Hz ± {} Hz, {}': 'Filter: {} Hz ± {} Hz, {}',
    'Filtro: {} Hz ± {} Hz, {} (AFC)': 'Filter: {} Hz ± {} Hz, {} (AFC)',
    'CPU: –': 'CPU: –',
    'SCP: –': 'SCP: –',
    'SCP: {} indicativos': 'SCP: {} calls',
    'SCP: erro ao ler': 'SCP: read error',
    'SCP: sem banco': 'SCP: no database',
    'Validação de indicativos (Configurações)': 'Callsign validation (Settings)',
    'Telnet: porta {} · {} cliente(s)': 'Telnet: port {} · {} client(s)',
    'Telnet: porta ocupada ({})': 'Telnet: port busy ({})',
    '  Auto: volume de entrada {}% → {}%': '  Auto: input level {}% → {}%',
    # ---------------------------------------------------------------- mensagens
    'Placa de som': 'Sound card',
    'Não foi possível acessar o áudio: {}': 'Could not access audio: {}',
    'Erro ao abrir a placa: {}\n\nTente outra taxa ou outra placa em Configurações.':
        'Error opening the sound card: {}\n\nTry another sample rate or card in Settings.',
    'Abrir gravação': 'Open recording',
    'Áudio WAV (*.wav)': 'WAV audio (*.wav)',
    'Gravação': 'Recording',
    '{} s gravados em:\n{}': '{} s recorded to:\n{}',
    'Super Check Partial': 'Super Check Partial',
    'Não consegui ler o banco:\n{}\n\n{}': 'Could not read the database:\n{}\n\n{}',
    '{} enviado ao N1MM': '{} sent to N1MM',
    'spot {} em {} kHz': 'spot {} at {} kHz',
    'sem a frequência do N1MM para o spot': 'no N1MM frequency for the spot',
    '{} copiado (ative a integração em Configurações)': '{} copied (enable the integration in Settings)',
    'Digitar no N1MM só funciona no Windows.': 'Typing into N1MM only works on Windows.',
    'Janela de entrada do N1MM não encontrada (o N1MM está aberto?).':
        'N1MM entry window not found (is N1MM running?).',
    'Telnet': 'Telnet',
    'Não foi possível abrir a porta {}: {}': 'Could not open port {}: {}',
    # ---------------------------------------------------------------- configurações
    'Configurações': 'Settings',
    'Salvar': 'Save',
    'Cancelar': 'Cancel',
    'Idioma / Language': 'Idioma / Language',
    'O idioma muda na hora.': 'The language changes right away.',
    'Placa de som (entrada)': 'Sound card (input)',
    'Taxa de amostragem (Hz)': 'Sample rate (Hz)',
    '(placas indisponíveis: {})': '(sound cards unavailable: {})',
    'INTEGRAÇÃO COM O N1MM LOGGER+': 'N1MM LOGGER+ INTEGRATION',
    'Clique no indicativo digita na janela de entrada do N1MM': 'Clicking a callsign types it into the N1MM entry window',
    'Limpar os campos antes (Alt+W), cursor no Call': 'Wipe the fields first (Alt+W), cursor in Call',
    'Também enviar spot por Telnet (bandmap do N1MM)': 'Also send a Telnet spot (N1MM bandmap)',
    'Porta Telnet do Capivara': 'Capivara Telnet port',
    'Seu indicativo (nos spots)': 'Your callsign (in spots)',
    'ex.: PY2XXX': 'e.g. PY2XXX',
    'Pegar a frequência do rádio pelo N1MM (UDP RadioInfo)': 'Get the radio frequency from N1MM (UDP RadioInfo)',
    'Porta UDP do RadioInfo': 'RadioInfo UDP port',
    'No N1MM: Window › Telnet › Clusters › Edit list: "Capivara  localhost:7300".\n'
    'Config › Configure Ports › Broadcast Data: marque "Radio" em 127.0.0.1:12060.':
        'In N1MM: Window › Telnet › Clusters › Edit list: "Capivara  localhost:7300".\n'
        'Config › Configure Ports › Broadcast Data: tick "Radio" at 127.0.0.1:12060.',
    'VALIDAÇÃO DE INDICATIVOS (SUPER CHECK PARTIAL)': 'CALLSIGN VALIDATION (SUPER CHECK PARTIAL)',
    'Nível': 'Level',
    'Mínima': 'Minimal', 'Agressiva': 'Aggressive', 'Paranoica': 'Paranoid',
    'Arquivo do banco': 'Database file',
    'MASTER.SCP ou MASTER.DTA': 'MASTER.SCP or MASTER.DTA',
    'Escolher o arquivo do banco': 'Choose the database file',
    'Procurar no N1MM': 'Find in N1MM',
    'Banco Super Check Partial': 'Super Check Partial database',
    'Super Check Partial (*.scp *.dta *.SCP *.DTA);;Todos (*.*)': 'Super Check Partial (*.scp *.dta *.SCP *.DTA);;All (*.*)',
    'será carregado ao salvar': 'will be loaded when you save',
    'encontrado: {}': 'found: {}',
    'não achei o banco do N1MM (Documentos › N1MM Logger+ › SupportFiles)':
        'N1MM database not found (Documents › N1MM Logger+ › SupportFiles)',
    '{} indicativos carregados': '{} callsigns loaded',
    'nenhum banco carregado': 'no database loaded',
    'Mínima: qualquer formato de indicativo · Normal: no banco ou decodificado 2×\n'
    'Agressiva: no banco ou 3× (e não "quase igual" a um do banco) · Paranoica: só o banco.\n'
    'O N1MM baixa o banco em Tools › Download latest check partial file.':
        'Minimal: anything shaped like a callsign · Normal: in the database or decoded 2×\n'
        'Aggressive: in the database or 3× (and not "almost equal" to one in it) · Paranoid: database only.\n'
        'N1MM downloads the database via Tools › Download latest check partial file.',
    # ---------------------------------------------------------------- volume
    'Não achei o controle de volume desta placa no Windows.': 'Could not find this card\'s level control in Windows.',
    'No Linux, use a placa "pulse", "pipewire" ou "default" para ajustar o volume aqui.':
        'On Linux, choose the "pulse", "pipewire" or "default" card to adjust the level here.',
    'pactl não respondeu (PulseAudio/PipeWire).': 'pactl did not respond (PulseAudio/PipeWire).',
    'Controle de volume não disponível neste sistema.': 'Level control is not available on this system.',
    # ---------------------------------------------------------------- erro fatal
    'O Capivara Decoder CW encontrou um erro e precisa fechar.\n\nDetalhes salvos em:\n{}\n\n{}':
        'Capivara Decoder CW hit an error and must close.\n\nDetails saved to:\n{}\n\n{}',
    'Controle de volume indisponível: {}': 'Level control unavailable: {}',
    'Capivara Decoder CW — erro': 'Capivara Decoder CW — error',
    'O idioma foi alterado. Reiniciar o programa agora para aplicar em todas as telas?':
        'The language was changed. Restart the program now to apply it to every screen?',
    'fonte padrão (PulseAudio/PipeWire)': 'default source (PulseAudio/PipeWire)',
    'Não consegui ler o volume de entrada do macOS.': 'Could not read the macOS input volume.',
    'entrada padrão do macOS': 'macOS default input',
    'Licença do Capivara Decoder CW': 'Capivara Decoder CW license',
    'O período de teste de {} dias terminou.': 'The {}-day trial period has ended.',
    'Período de teste: faltam {} dia(s).': 'Trial period: {} day(s) left.',
    'Para continuar usando, digite o seu indicativo e a chave de licença que você recebeu.\n'
    'A chave vale para o seu indicativo, em qualquer computador.':
        'To keep using the program, enter your callsign and the license key you received.\n'
        'The key works for your callsign, on any computer.',
    'Indicativo': 'Callsign',
    'Chave de licença': 'License key',
    'Ativar': 'Activate',
    'Sair do programa': 'Quit',
    'Continuar o teste': 'Continue trial',
    'Licença': 'License',
    'Licença ativada para {}. Obrigado e 73!': 'License activated for {}. Thank you and 73!',
    'Chave inválida para este indicativo. Confira as letras e tente de novo.':
        'Invalid key for this callsign. Check the letters and try again.',
    '🔑  Ativar': '🔑  Activate',
    'Digitar a chave de licença': 'Enter the license key',
    ' — licenciado para {}': ' — licensed to {}',
    ' — teste: {} dia(s) restante(s)': ' — trial: {} day(s) left',
    '  A placa de som parou de enviar áudio e foi reaberta automaticamente.':
        '  The sound card stopped sending audio and was reopened automatically.',
    'Placa sem áudio: tentando reabrir…': 'No audio from the sound card: trying to reopen…',
    '  A placa de som não responde. Confira o cabo USB e o rádio.':
        '  The sound card is not responding. Check the USB cable and the radio.',
}
