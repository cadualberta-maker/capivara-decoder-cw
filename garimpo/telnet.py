"""Servidor Telnet no formato DX Cluster: loggers recebem os spots automaticamente."""
import asyncio
import threading
import time


class ServidorTelnet:
    def __init__(self, porta, indicativo, nome='', qth='', grid='', senha=None):
        self.porta = porta
        self.indicativo = indicativo
        self.nome, self.qth, self.grid = nome, qth, grid
        self.senha = senha
        self.clientes = set()
        self.loop = None
        self.pronto = threading.Event()

    def inicia(self):
        threading.Thread(target=self._roda, daemon=True).start()
        self.pronto.wait(5)

    def _roda(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        srv = self.loop.run_until_complete(
            asyncio.start_server(self._cliente, '0.0.0.0', self.porta))
        self.pronto.set()
        try:
            self.loop.run_forever()
        finally:
            srv.close()

    async def _cliente(self, leitor, escritor):
        try:
            from . import __version__
            op = f" por {self.nome}," if self.nome else ''
            escritor.write(
                f"Bem-vindo a porta Telnet do Garimpo CW {__version__}!\r\n"
                f"Estacao operada{op} {self.indicativo} em {self.qth}{' (' + self.grid + ')' if self.grid else ''}\r\n"
                "Digite seu indicativo: ".encode('latin-1', 'replace'))
            await escritor.drain()
            call = (await leitor.readline()).decode('latin-1', 'ignore').strip().upper() or 'ANON'
            if self.senha:
                escritor.write(b"Digite sua senha: ")
                await escritor.drain()
                if (await leitor.readline()).decode('latin-1', 'ignore').strip() != self.senha:
                    escritor.write(b"Senha incorreta.\r\n")
                    escritor.close()
                    return
            hora = time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())
            escritor.write(f"{call} de {self.indicativo} {hora} GarimpoCW >\r\n".encode('latin-1'))
            await escritor.drain()
            self.clientes.add(escritor)
            while True:  # aceita comandos simples
                linha = await leitor.readline()
                if not linha:
                    break
                cmd = linha.decode('latin-1', 'ignore').strip().upper()
                if cmd in ('BYE', 'QUIT', 'SAIR', 'B', 'Q'):
                    escritor.write("73! Ate logo.\r\n".encode('latin-1'))
                    await escritor.drain()
                    break
        except (ConnectionError, asyncio.IncompleteReadError):
            pass
        finally:
            self.clientes.discard(escritor)
            escritor.close()

    def envia(self, linha):
        if self.loop:
            self.loop.call_soon_threadsafe(self._envia, linha)

    def _envia(self, linha):
        dado = (linha + "\r\n").encode('latin-1', 'replace')
        for e in list(self.clientes):
            try:
                e.write(dado)
            except Exception:
                self.clientes.discard(e)
