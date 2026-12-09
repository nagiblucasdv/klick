<div align="center">

<img src="docs/telas/icone.png" width="96" alt="Ícone do Klick: cantos de corte laranja em volta de um ponto">

# Klick

### O instante, recortado.

Ferramenta de captura de tela para Windows no estilo Lightshot. Tudo começa com um atalho e uma área arrastada; depois
você escolhe o que fazer com ela: copiar, editar, ler o texto, pesquisar a imagem, gravar em vídeo ou GIF, ou abrir a
consulta SQL que estava no print. Roda offline, sem conta e sem nuvem.

<br>

![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/PySide6_·_Qt_6-41CD52?style=flat-square&logo=qt&logoColor=white)
![RapidOCR](https://img.shields.io/badge/RapidOCR_+_ONNX_Runtime-005CED?style=flat-square&logo=onnx&logoColor=white)
![Windows OCR](https://img.shields.io/badge/Windows.Media.Ocr-0078D4?style=flat-square&logo=windows&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=flat-square&logo=ffmpeg&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite_FTS5-003B57?style=flat-square&logo=sqlite&logoColor=white)
![PyInstaller](https://img.shields.io/badge/PyInstaller_+_Inno_Setup-2B2A27?style=flat-square)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)
![Testes](https://img.shields.io/badge/pytest-146_testes-0A9EDC?style=flat-square&logo=pytest&logoColor=white)
![Licença MIT](https://img.shields.io/badge/licença-MIT-lightgrey?style=flat-square)

</div>

<br>

<!--
  VÍDEO: edite este README no github.com, apague este comentário e arraste o .mp4 para cá.
  O GitHub gera um link https://github.com/user-attachments/assets/... que vira player.
-->

<p align="center">
  <img src="docs/telas/captura.png" width="49%" alt="Seleção de área com os cantos de corte e a barra de ações com os atalhos">
  <img src="docs/telas/editor.png" width="49%" alt="Editor de anotações aberto sobre a própria seleção">
</p>
<p align="center">
  <img src="docs/telas/leitura.png" width="32%" alt="Leitura: as palavras do print viram texto selecionável">
  <img src="docs/telas/analise.png" width="32%" alt="Análise: a consulta SQL do print formatada, explicada e conferida">
  <img src="docs/telas/galeria.png" width="32%" alt="Galeria com as capturas, coleções e busca no texto">
</p>

<p align="center"><sub>Todas as telas usam dados de exemplo.</sub></p>

---

## Sumário

- [Por que eu fiz](#por-que-eu-fiz)
- [O que faz](#o-que-faz)
- [Ferramentas](#ferramentas)
- [O processo](#o-processo)
- [Preferências](#preferências)
- [Desenvolvimento](#desenvolvimento)

---

## Por que eu fiz

Eu uso captura de tela o dia inteiro, no trabalho e fora dele. Às vezes é um print de erro para mandar no chat, às
vezes é gravar um passo a passo, pesquisar uma imagem ou copiar um texto que está preso numa tela, num PDF escaneado ou
numa consulta SQL que alguém mandou como imagem. Cada coisa dessas pedia um programa diferente: o Lightshot para o
print, outro para gravar, o Google Lens no navegador, e redigitar o texto na mão.

O Klick junta tudo isso num gesto só: aperta o atalho, arrasta a área e escolhe. O print, o vídeo, a pesquisa da imagem
e a leitura do texto (OCR) saem do mesmo lugar, e o texto lido já vem pronto para copiar, com a consulta SQL formatada
e conferida. Fiz para resolver o meu dia a dia, e acabou virando o projeto em que mais aprendi sobre desktop, OCR e
interface.

---

## O que faz

**Print (`PrtSc`)** é só imagem. Arraste a área e escolha na barra:

| Ação | Atalho na seleção | O que acontece |
| --- | --- | --- |
| Copiar | `Ctrl+C`, `Enter`, duplo clique | Imagem vai para o clipboard |
| Salvar | `Ctrl+S` | Salva PNG/JPG (sugere `Imagens/Klick/Prints/klick_<data>.png`) |
| Editar | `Ctrl+E` | Edita o print ali mesmo, sem abrir janela (ferramentas abaixo) |
| Ler | `Ctrl+T` | Abre a leitura: arraste sobre as palavras e copie só o trecho, como no Google Lens |
| Pesquisar | `Ctrl+L` | Pesquisa a imagem no Google Lens, no navegador padrão |
| Análise | `Ctrl+Q` | Abre a Análise: consulta SQL, JSON ou grade de resultado |

**Gravar (`F7`)** seleciona a área e abre o painel de gravação: **Vídeo (MP4) ou GIF**, som (sem som, computador,
microfone ou ambos) e qualidade (baixa 15 fps, média 30 fps, alta 60 fps). `Enter` começa e a escolha vira o padrão;
apertar o atalho de novo para. A moldura vermelha e o controle com o tempo ficam fora do vídeo. O arquivo já fica no
clipboard como arquivo, então é só colar no chat. O som do computador é gravado pelo loopback do Windows.

Arrastar dentro da seleção move a área e os pontos nos cantos e lados ajustam o tamanho; um clique solto fora dela não apaga a seleção (só um arrasto começa outra);
botão direito limpa; `Esc` cancela. A lupa junto ao cursor mostra a posição e a cor do pixel; `C` copia o código da cor.

**Atalhos globais** (todos trocam em Configurações › Atalhos, clicando e apertando a combinação; vale tecla do FN do
notebook):

- `PrtSc`: print
- `F7`: gravar vídeo ou GIF / parar a gravação
- `Ctrl+Shift+T`: **ler texto direto** (selecionou, soltou, o texto já está no clipboard)
- `Ctrl+Shift+Espaço`: **painel de consultas**, como o `Windows + V` (veja abaixo)

**Depois de copiar** aparece um aviso no canto da tela com a miniatura e atalhos para editar, ler, pesquisar e guardar.

**Editar imagem:** uma barra só, com todas as ferramentas à vista e o que cada uma faz embaixo. Formas: `B` caixa, `O`
elipse, `A` seta, `L` linha. Destacar: `D` destaque (escurece o resto), `M` marca-texto, `F` caneta, `N` número (1, 2,
3) e `T` texto (digitado direto). Proteger e analisar: `P` pixelar, `U` desfocar, `Z` lupa, `R` medir em pixels e `I`
conta-gotas. Sete cores (`C` troca), três espessuras, `Ctrl+Z` desfaz, `Enter` copia, `Ctrl+S` salva e `Esc` volta. O
pixelar usa blocos grandes de propósito, para não dar para recuperar CPF ou CNPJ.

**Onde fica salvo:** cada tipo escolhe "na pasta" ou "só na galeria". Por padrão prints e leituras ficam só na galeria
e gravações e GIFs vão para a pasta. O que está só na galeria some depois de 7 dias (1, 7, 30 dias ou nunca); guardar
na pasta (`Ctrl+S` na galeria, ou "Guardar" no aviso) tira do prazo: o print vira PNG em `Prints/`, a leitura vira `.txt`
em `Leitura/` e a gravação sai da pasta interna da galeria para `Gravações/` ou `GIFs/`.

**Galeria:** barra lateral escura com Capturar, Gravar, as coleções (Tudo, Prints, Gravações, GIFs, Leituras e
Análises), o filtro "Só na galeria", a pasta e as configurações. Cada cartão traz o selo "some em N dias" ou "na pasta".
A busca procura no texto que aparecia no print ("erro 500", "atencao" acha "Atenção"). `Enter` copia de novo (gravações
e GIFs vão como arquivo); em Leituras e Análises, abre o texto. `Ctrl+S` guarda na pasta e `Del` exclui de vez. O
histórico fica em `%LOCALAPPDATA%\Klick\history` (as últimas 1000 capturas).

**Leitura:** além de copiar, `Pesquisar` busca o trecho no Google, `Google Lens` pesquisa a imagem e `Salvar .txt`
grava o texto em `Leitura/`. Quando o texto é SQL, JSON ou uma grade, aparece "Abrir na Análise".

**Análise:** abre com `Ctrl+Q` na seleção, pela bandeja, pela galeria ou pela leitura. O Klick decide o que é (SQL,
JSON, tabela ou texto comum) e mostra só essa visão; "Ler como", em cima, troca se ele errar. Lê com os dois motores
(o RapidOCR ampliado e com as cores invertidas em fundo escuro, como num editor) e fica com a leitura mais limpa; o
texto é remontado pela posição das palavras, então a indentação do print fica. Cada correção do OCR aparece com uma
ondinha no texto, pisca uma vez ao chegar e fica na lista "Corrigido do OCR", de onde dá para desfazer. A conclusão diz
em uma frase o que aquilo é; a galeria guarda o texto final, com as suas correções.

- **SQL:** conserta `FR0M`, `SELEC7`, aspas curvas e `c. codcli` sem mexer em texto entre aspas, comentário nem na crase
  do MySQL. Formata (ou mostra como estava), lista as partes (tabelas com apelido, colunas, junções, filtros,
  agrupamento, ordem, limite) e confere: parêntese ou aspa aberta, `= NULL`, JOIN sem ON, vírgula antes do FROM,
  LEFT JOIN anulado pelo WHERE, INSERT com número errado de valores e, em vermelho, UPDATE ou DELETE sem WHERE. Com
  WHERE, "SELECT de conferência" copia as linhas que vão mudar e "Backup antes" copia um `CREATE TABLE …_bkp_<data> AS
  SELECT` delas.
- **JSON:** conserta só fora dos textos (aspas curvas ou simples, vírgula sobrando, `True`/`None`, chave sem aspas),
  formata ou compacta e, se estiver inválido, marca a linha do erro e diz o que falta. A árvore ao lado abre e fecha;
  clicar copia o caminho (`itens[0].cod`), duplo clique copia o valor. "Ver como tabela" transforma a lista de objetos
  numa grade.
- **Tabela:** as colunas saem do alinhamento de todas as linhas, então célula vazia não desloca a linha; o cabeçalho é
  detectado sozinho. Em cima, linhas, colunas e as somas (sem somar código). Célula de coluna de números lida com
  letra (`1O`) fica marcada com a sugestão (`10`) e "Trocar pelas sugestões" corrige. Copia como Excel, CSV (`;`),
  Markdown (para chat e chamado), `INSERT`, `UPDATE` (escolhendo a coluna do `WHERE`) ou JSON.

**Consultas** (Galeria › Biblioteca › Consultas): todas as consultas que você guarda, numa página só. Na Análise,
"Guardar consulta" pede um nome (sugere o tipo e as tabelas) e manda para cá; também dá para criar do zero ("Nova
consulta") e trazer os `.sql` que você já tem (Importar). À esquerda a lista, com as tabelas e quantas vezes cada uma foi
copiada (as mais usadas em cima); à direita a consulta, com as cores do SQL. O que você edita é guardado sozinho;
duplo clique ou `Ctrl+C` copia, `Del` exclui. A busca do topo procura no nome e no texto. Exportar junta todas num
`.sql` só, cada uma com o nome em comentário. Fica em `%LOCALAPPDATA%\Klick\consultas.db`, separada do histórico.

**Painel de consultas** (`Ctrl+Shift+Espaço`, em qualquer programa): como o `Windows + V`, só que das suas consultas.
Abre pequeno, junto do cursor de texto (ou do mouse), já pronto para digitar: digite para filtrar, setas escolhem,
`Enter` cola no programa em que você estava e `Ctrl+Enter` só copia. Some ao clicar fora; `Esc` fecha e devolve o foco.
As mais usadas ficam em cima. `Tab` troca para a aba **Tabelas**: as tabelas que o Klick aprendeu viram SELECT, INSERT
ou UPDATE com as colunas (setas para os lados trocam o modelo). Para aprender, ligue "Aprender tabelas e colunas" em
Configurações › Leitura e Análise: cada consulta que você copia ou guarda na Análise ensina as tabelas e colunas que
ela cita (`c.nome` com `FROM clientes c` diz que clientes tem nome). Ficam em `%LOCALAPPDATA%\Klick\estrutura.json`.

**Configurações** (engrenagem na galeria ou na bandeja): atalhos, onde salvar e por quanto tempo, pasta do Klick, lupa,
linhas de terço, aviso depois de copiar, perguntar antes de gravar e os padrões de formato/som/qualidade, leitura
precisa, Análise, aprender tabelas e colunas, guardar histórico e abrir com o Windows. As mudanças valem na hora.

**Visual:** Bahnschrift nos títulos e números, Segoe UI no texto e Consolas nas medidas e no código, todas do
Windows. Movimento só onde mostra o que mudou: os cantos da seleção encaixam ao soltar o mouse, o marcador da galeria
desliza até a coleção, o aviso entra deslizando, a leitura varre o print e as correções do OCR piscam ao chegar; com as
animações do Windows desligadas, nada se mexe. A identidade está descrita em [O processo](#o-processo).

---

## Ferramentas

| Ferramenta | Para quê |
| --- | --- |
| **Python 3.12** | Todo o app |
| **PySide6 (Qt 6)** | Interface: overlay de seleção, editor, galeria, Análise, bandeja e avisos, tudo desenhado com `QPainter` e folhas de estilo |
| **mss** | Captura rápida de cada monitor, com fallback para o Qt |
| **pynput** | Atalhos globais (`PrtSc`, `F7`, `Ctrl+Shift+T`, `Ctrl+Shift+Espaço`) e o gravador de atalho |
| **Windows.Media.Ocr** (via `winrt`) | OCR nativo do Windows, rápido, para ler texto direto |
| **RapidOCR + ONNX Runtime** | Leitura precisa offline, com os modelos do PaddleOCR; o Klick roda os dois motores e fica com a leitura mais limpa |
| **sqlparse** | Formatar e entender as consultas SQL lidas do print |
| **FFmpeg** | Gravação de vídeo (MP4) e GIF da área selecionada (`gdigrab`) |
| **soundcard** | Som do computador na gravação, pelo loopback do WASAPI |
| **SQLite + FTS5** | Histórico da galeria com busca no texto que aparecia no print, sem acento e sem diferenciar maiúsculas |
| **Google Lens** | Pesquisa da imagem e do texto no navegador padrão |
| **pytest** | 146 testes que rodam sem tela (`QT_QPA_PLATFORM=offscreen`), inclusive gravação com ffmpeg de verdade |
| **ruff** | Lint |
| **PyInstaller + Inno Setup** | Executável e instalador do Windows, sem pedir administrador |
| **GitHub Actions** | Build do instalador a cada push |

---

## O processo

O Klick começou como um MVP de uma tarde e foi crescendo conforme eu usava. A interface passou por cinco identidades
visuais até chegar na atual; cada uma resolveu um problema que a anterior deixava.

| Quando | Etapa |
| --- | --- |
| 28 out 2026 | **MVP**: selecionar uma área, copiar e salvar. No mesmo dia: OCR para o clipboard com o Windows.Media.Ocr, gravação com ffmpeg, editor com pixelar e anotações, histórico pesquisável e o instalador |
| 29 out | **Visor**, a primeira identidade: galeria em coleções e leitura estilo Google Lens. Entra o RapidOCR para a leitura precisa |
| 29 out | **Painel**: gravação com som, editor em abas e a primeira janela de SQL e tabelas (INSERT, UPDATE, CSV e Excel) |
| 30 out | **Névoa**: print e gravação viram atalhos separados, a Análise passa a entender JSON, galeria com menu lateral |
| 31 out | **Plumagem**: Análise nova que decide sozinha se é SQL, JSON ou tabela, autocompletar com a estrutura aprendida, biblioteca e painel de consultas no estilo `Windows + V` |
| 6 nov | Alças para ajustar a seleção e aviso quando outro programa já usa o `PrtSc` |
| 9 dez | **Câmara escura**, a identidade atual (abaixo) |

**Câmara escura.** O quarto de revelação de fotos virou a metáfora da interface: o resto da tela fica na penumbra e só
a sua seleção recebe luz. A moldura é tinta quente, o conteúdo é papel e existe uma cor de destaque só, a "luz de
segurança" laranja. A marca registrada são os **cantos de corte**: tudo o que está selecionado (a área na tela, o
cartão da galeria, a coleção, a consulta) ganha quatro cantos em L, e na captura esses cantos são as próprias alças. O
ícone é o mesmo gesto. Ficaram de fora o degradê, o vidro desfocado e as barrinhas laterais coloridas.

A acessibilidade entrou como regra, não como ajuste: texto com contraste de pelo menos 4,5:1 (os valores estão
anotados em [klick/theme.py](klick/theme.py)), foco visível de 2 px, atalho escrito em cada botão da barra, seleção
marcada pela forma e não só pela cor, e nenhuma animação quando o Windows pede menos movimento.

---

## Preferências

Ficam em `HKCU\Software\Klick\Klick`. A maioria muda pela tela de configurações; estas só pelo registro:

| Chave | Padrão | Para quê |
| --- | --- | --- |
| `ocr/language` | perfil do Windows | Forçar idioma do OCR, ex.: `pt-BR` |
| `record/ffmpeg` | `ffmpeg` junto do app ou do PATH | Caminho do ffmpeg |
| `history/max_items` | `1000` | Quantas capturas a galeria guarda |

As outras (`save_dir`, `hotkeys/*`, `save/*`, `record/*`, `options/*`, `history/enabled`) são as da tela de
configurações. Os atalhos usam o formato do pynput (`<ctrl>+<alt>+s`, `<f7>`, ou `<255>` para o código de uma tecla).

---

## Linux

Roda com limitações: o OCR é só do Windows, e no Wayland o `mss`, o `pynput` e o `x11grab` não funcionam (a captura cai
para o Qt e pode vir preta). Em X11 funciona, inclusive a gravação. Sem atalho global, ligue `klick --oneshot` a um
atalho do sistema.

---

## Desenvolvimento

```bash
pytest
```

Os testes rodam sem tela (`QT_QPA_PLATFORM=offscreen`) e usam preferências e histórico temporários. Os de gravação usam
o ffmpeg de verdade, com uma fonte de vídeo sintética no lugar da tela, e são pulados se ele não estiver instalado.

| Módulo | Papel |
| --- | --- |
| `klick/app.py` | Entrada, bandeja, atalhos; liga a seleção às ações e aplica onde salvar |
| `klick/capture.py` | Captura de cada monitor (mss, com fallback do Qt) e conversão lógico → físico |
| `klick/overlay.py` | Overlay de seleção (modos print e gravar), barra de ações e `CaptureSession` |
| `klick/actions.py` | Copiar imagem/texto/arquivo e salvar |
| `klick/ocr.py` | OCR via Windows.Media.Ocr e RapidOCR, em threads próprias |
| `klick/editor.py` | Editar imagem (`Marker` e `EditBar`), usado na captura e na janela de editar |
| `klick/reader.py` | Leitura estilo Lens: palavras com posição, seleção por arraste |
| `klick/lens.py` | Pesquisa no Google Lens (página local que envia a imagem) e no Google |
| `klick/analysis/` | Motor da Análise: consertos do OCR, SQL, JSON, tabelas, o tipo e a estrutura aprendida |
| `klick/analysis_ui.py` | Janela da Análise |
| `klick/quick_ui.py`, `focus.py` | Painel de consultas (como o Windows + V) e o foco e a colagem no Windows |
| `klick/library.py`, `library_ui.py` | Biblioteca de consultas guardadas e a página Consultas da galeria |
| `klick/audio.py` | Som do computador na gravação (loopback do WASAPI) |
| `klick/settings_ui.py` | Configurações, com a gravação de atalhos |
| `klick/theme.py`, `icons.py`, `icon.py`, `widgets.py` | Identidade Câmara escura: cores, fontes, cantos de corte, ícones, o símbolo, botões, aviso |
| `klick/recorder.py` | Gravação com ffmpeg (gdigrab/x11grab) e conversão para GIF |
| `klick/recording_ui.py` | Painel de gravar (vídeo ou GIF) e a moldura e os controles, excluídos do vídeo |
| `klick/history.py`, `history_ui.py` | Histórico em SQLite com busca FTS5, temporários e a galeria com menu lateral |
| `klick/hotkeys.py` | Atalhos globais via pynput e o gravador de atalho |
| `klick/config.py` | Preferências (QSettings) |
| `klick/single.py` | Instância única: abrir de novo repassa o comando para o Klick que já está na bandeja |

### Instalador

```powershell
winget install Gyan.FFmpeg.Essentials JRSoftware.InnoSetup
.\packaging\build.ps1
```

Gera `dist\Klick-Setup-<versão>.exe`: instala em `%LOCALAPPDATA%\Programs\Klick` sem pedir administrador, com o
ffmpeg junto, atalho no Menu Iniciar, opção de iniciar com o Windows e de liberar a tecla PrintScreen da Ferramenta de
Captura. O script cria um venv próprio (`.venv-build`, Python 3.12), roda os testes, o PyInstaller
([packaging/klick.spec](packaging/klick.spec), que deixa de fora o que vem junto sem uso) e o Inno Setup
([packaging/klick.iss](packaging/klick.iss)).

Para adicionar uma ação: crie o valor em `Action`, o botão em `Toolbar` e o tratamento em `KlickApp._on_finished`.
Com `CaptureSession(shots, direct_action=...)` a ação roda assim que o mouse é solto, sem mostrar a barra.

---

## Licença

[MIT](LICENSE). Criado por Lucas Nagib. O plano original está em [docs/PLANO.md](docs/PLANO.md).
