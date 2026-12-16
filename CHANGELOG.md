# Histórico de versões / Changelog

## 1.2.2 (dezembro de 2026)
- **CW com peso alto e rápido:** o decodificador mede o espaço entre os elementos e nunca faz
  média maior que metade dele; com sinal forte, não faz média. Antes, marcas longas com espaços
  curtos (peso alto, filtro estreito do rádio) grudavam e a decodificação se perdia.
  Em testes com peso alto, o erro caiu de cerca de 85% para menos de 6%.
- Licença comercial própria (o código continua publicado para consulta).

## 1.2.1 (dezembro de 2026)
- **Corrigido:** depois de uns 30 minutos de uso com o Super Check Partial carregado, o programa
  ficava cada vez mais lento e parava de mostrar o texto. A busca no banco ganhou um índice
  (de 40 ms para 0,01 ms por indicativo) e o histórico só redesenha o que mudou, até 4 vezes
  por segundo.
- A placa de som que para de mandar áudio (USB dormiu, driver reiniciou) é reaberta sozinha,
  mesmo que o Windows mude o número dela.
- A fila de áudio não cresce mais sem limite; erros inesperados vão para `erro.log` sem parar
  a decodificação; amostras inválidas do driver não travam mais os filtros.

## 1.2.0 (novembro de 2026)
- Período de teste de 60 dias e ativação por chave ligada ao indicativo.
- Manuais em PDF instalados junto com o programa.

## 1.1.0 (novembro de 2026)
- Interface em português e inglês.
- Manuais do usuário (Windows e Linux).

## 1.0.0 (novembro de 2026)
- Primeira versão: decodificador de um sinal com filtros, cascata, fita de pontos e traços,
  nível de entrada com Auto, Super Check Partial, integração com o N1MM Logger+,
  instalador para Windows, AppImage e .deb para Linux.
