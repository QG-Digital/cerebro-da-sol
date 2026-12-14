# ☀️ Cérebro da Sol

**Um mapa de memória que mostra a sua IA trabalhando, e o seu PC ao vivo.**

Cada nota vira uma estrela. As notas ligadas viram constelações. Quando a IA lê uma nota, uma estrela cadente corre até ela. Quando ela cria uma nota, a estrela **nasce** no mapa. E os programas abertos no seu computador giram como luas.

![O mapa do Cérebro da Sol](docs/mapa.jpg)

Feito pela [QG Digital](https://github.com/QG-Digital). Grátis e de código aberto (licença MIT).

---

## O que ele faz

- 🌌 **Mapa de notas**: notas em Markdown (arquivos `.md`) viram estrelas. Escreva `[[Nome da nota]]` dentro de uma nota e aparece uma linha ligando as duas.
- ✨ **Estrela nascendo**: nota nova aparece com animação (a luz se junta, a estrela estoura e as ligações crescem).
- ☄️ **A IA trabalhando**: quando uma IA (o Claude, por exemplo) lê ou escreve notas, você vê a estrela cadente correndo pelo mapa e os ícones das ferramentas acendendo.
- 🪐 **Central do PC**: os programas abertos viram **luas** girando em volta da nota ligada a eles. Abriu o LoL? Aparece "Jogando LoL". Fechou? A lua **explode**.
- 📊 **Medidores**: uso do processador (CPU), da memória (RAM) e a velocidade da internet.
- 📡 **Radar de rede**: mostra quais programas estão falando com a internet e de que país. Avisa se algum programa desconhecido falar com países suspeitos ou rodar da pasta Temp.
- 🟢 **Mini painel**: uma janelinha perto do relógio que brilha quando a IA está trabalhando.
- ⛏️ **Sol no Minecraft** (opcional): se você usa uma IA que conversa no chat do Minecraft, cada fala dela acende no mapa.

| Radar de rede | Mini painel |
|---|---|
| ![Radar](docs/radar.jpg) | ![Mini painel](docs/mini.png) |

---

## 🧓 Passo a passo (até a Dona Maria consegue)

### O que você precisa

- Um computador com **Windows 10 ou 11**.
- **Internet** na primeira vez (pra baixar as peças).
- Uns **200 MB** livres.
- O **Python**, um programa gratuito. O passo 1 ensina a instalar.

### Passo 1: instalar o Python (só uma vez)

1. Entre em **https://www.python.org/downloads/**.
2. Clique no botão amarelo **Download Python**.
3. Abra o arquivo que baixou.
4. ⚠️ **MUITO IMPORTANTE:** na primeira tela, marque a caixinha **"Add python.exe to PATH"** (fica lá embaixo).
5. Clique em **Install Now** e espere terminar.

> Esqueceu de marcar a caixinha? Abra o instalador de novo, escolha **Modify** ou desinstale e instale de novo marcando.

### Passo 2: baixar o Cérebro da Sol

1. Nesta página, clique no botão verde **`<> Code`**, lá em cima.
2. Clique em **Download ZIP**.
3. Vá na pasta **Downloads**, clique com o botão direito no arquivo `cerebro-da-sol-main.zip` e escolha **Extrair tudo...**
4. Coloque a pasta num lugar fácil de achar. Exemplo: `D:\Cerebro da Sol` ou `Documentos\Cerebro da Sol`.

### Passo 3: instalar

1. Abra a pasta que você extraiu.
2. Dê **dois cliques** em **`INSTALAR.bat`**.
3. Se aparecer a tela azul **"O Windows protegeu o computador"**, clique em **Mais informações** e depois em **Executar assim mesmo**. Ela aparece porque o arquivo veio da internet.
4. Espere a janela preta terminar (1 a 3 minutos).

Pronto! 🎉 O Cérebro abre sozinho, ganha um **atalho na área de trabalho** e um **solzinho perto do relógio**, e passa a abrir junto com o Windows.

### Passo 4: usar

- Abra pelo atalho **Cérebro da Sol** na área de trabalho.
- Clique numa estrela pra ler a nota. Clique em **Editar** pra mudar.
- **Nova nota** (botão laranja embaixo) cria uma estrela.
- Pra ligar duas notas, escreva o nome da outra entre colchetes duplos: `[[Meu PC]]`.
- Fechar a janela **só esconde**: o Cérebro continua perto do relógio. Pra fechar de verdade: botão direito no solzinho → **Sair**.

---

## 📝 Como escrever uma nota

As notas ficam na pasta `notas`, um arquivo `.md` por nota. Dá pra criar pelo botão **Nova nota** ou com o Bloco de Notas:

```markdown
---
titulo: Minha Horta
tipo: projeto
tags: casa, plantas
apelidos: horta, plantinhas
---
Plantei tomate e alface em março. Quem me ajuda: [[Eu]].
```

**Tipos** (cada um tem uma cor): `sol`, `pessoa`, `projeto`, `negocio`, `ferramenta`, `guia`, `pc`, `vida`.

O nome do arquivo é o título sem acento, em minúsculas e com hífens (`minha-horta.md`).

---

## 🪐 Central do PC (as luas)

Os programas conhecidos viram luas girando em volta de uma nota. Se a nota não existir, a lua gira em volta da nota **Meu PC**.

| Programa | Gira em volta de |
|---|---|
| LoL, Minecraft, Steam, Warcraft III, Hytale, Epic... | `jogos` |
| Discord, WhatsApp, Telegram, Betterbird | `eu` |
| OBS, VLC, Canva, CapCut, Reaper | `midias` |
| Excel, Power BI, SumatraPDF | `trabalho` |
| Firefox, VS Code, Notepad++, Ollama, AnyDesk | `meu-pc` |

Quer que outro programa apareça? Abra o `pc.py` e acrescente uma linha na lista `CATALOGO` (no topo do arquivo), seguindo o modelo das outras.

---

## 📡 Radar de rede

O botão **Radar** (canto de baixo do mapa) abre uma tela de radar com os programas conectados à internet.

- 🔵 programa conhecido, 🟡 programa que o Cérebro não conhece, 🔴 vale dar uma olhada.
- Alerta **não quer dizer vírus**: é só um sinal pra conferir. O Cérebro **só olha**, não bloqueia nem apaga nada.
- O país de cada conexão vem do site gratuito **ip-api.com**, que recebe a lista de endereços que o seu PC está acessando. Se não quiser isso, desligue em **Ajustes → País das conexões no radar**.

---

## 🤖 Ligar numa IA

### Claude Code (automático)

Dê dois cliques em **`LIGAR_NO_CLAUDE_CODE.bat`**. Ele:

1. instala a skill `cerebro-da-sol` no Claude Code;
2. coloca uma instrução fixa no seu `CLAUDE.md`, pra IA ler o Cérebro antes de trabalhar;
3. liga um "gancho" que acende os ícones do mapa a cada ferramenta que o Claude usar.

Feche e abra o Claude Code depois.

### Qualquer outra IA (sinais)

Qualquer programa que consiga gravar um arquivo pode acender o mapa. É só gravar um `.json` na pasta `sinais`:

```json
{"ler": ["meu-pc", "jogos"], "motivo": "pergunta sobre o PC"}
```
```json
{"buscar": "jogos"}
```
```json
{"acao": "navegador", "detalhe": "github.com", "ler": ["meu-pc"]}
```

Ações com ícone: `navegador`, `pesquisa`, `skill`, `codigo`, `arquivo`, `conector`, `minecraft`, `imagem`, `memoria`.

Também tem a linha de comando, que acende a luz sozinha:

```
python sol.py lista
python sol.py ver meu-pc
python sol.py busca jogos
python sol.py add "Minha Horta" --tipo projeto --tags casa --texto "Plantei tomate. [[Eu]]"
python sol.py anexar minha-horta "Colhi o primeiro tomate"
python sol.py luz meu-pc jogos --motivo "conferindo"
```

### Sol no Minecraft (opcional)

Se você tem uma IA que fala no chat do Minecraft e grava as falas num arquivo `.jsonl` (uma fala por linha, com o campo `texto`), coloque o caminho no `config.json`:

```json
{"falas_sol": "D:\\Claude\\SolCerebro\\dados\\falas_sol.jsonl"}
```

Cada fala nova acende o ícone do Minecraft no mapa.

![Sol falando no Minecraft](docs/sol-minecraft.jpg)

---

## 🆘 Deu problema?

| O que aconteceu | O que fazer |
|---|---|
| "Python não encontrado" | Faça o **Passo 1** de novo, marcando **Add python.exe to PATH**. |
| A tela azul do Windows apareceu | **Mais informações → Executar assim mesmo**. |
| Não abriu nada | Veja o arquivo `cerebro_log.txt` dentro da pasta: o motivo fica escrito lá. |
| A Central do PC diz "Preparando..." | Na primeira vez ela instala o `psutil`. Espere uns segundos. Se não sair disso, abra o Prompt de Comando e rode `pip install psutil`. |
| Mudei o `app.py` ou o `pc.py` e nada mudou | Feche pelo solzinho perto do relógio (botão direito → **Sair**) e abra de novo. Mudança no visual (`static/index.html`) vale só com **F5**. |
| Quero tirar do início do Windows | **Ajustes → Iniciar com o Windows** (desmarque). |

---

## 🔒 Privacidade

- **Tudo fica no seu computador.** As notas são arquivos seus, na pasta `notas`.
- O Cérebro abre um servidor só pra ele mesmo, no endereço `127.0.0.1:8790`. Ninguém de fora acessa.
- Só saem do seu PC: a fonte das letras (Google Fonts) e, se ligado, a consulta de países do radar (ip-api.com).
- **Não guarde senhas, números de cartão ou documentos nas notas.** Se a IA lê as notas, ela vê tudo que estiver lá.

---

## 🧩 Como funciona por dentro (pra quem programa)

| Arquivo | O que faz |
|---|---|
| `app.py` | Servidor local (porta 8790), janela (pywebview), mini painel, ícone na bandeja (pystray), vigia da pasta `sinais` e das notas, eventos ao vivo (SSE em `/api/eventos`). |
| `cerebro.py` | Motor das notas: lê os `.md`, monta o grafo, busca, apelidos e grava sinais. Só biblioteca padrão do Python. |
| `pc.py` | Central do PC: apps abertos, CPU/RAM/rede, radar de conexões (psutil) e falas da Sol no Minecraft. Só lê. |
| `static/index.html` | Toda a interface: mapa em canvas (física de força com colisão, rótulos sem sobreposição), animações, luas, radar. Sem framework. |
| `sol.py` | Linha de comando pras IAs. |
| `gancho_claude_code.py` | Gancho `PreToolUse` do Claude Code que transforma cada ferramenta usada num sinal de luz. |

Rotas: `GET /api/graph`, `/api/nota?id=`, `/api/busca?q=`, `/api/pc`, `/api/eventos`; `POST /api/nota`, `/api/apagar`, `/api/luz`, `/api/config`.

Rodar sem a janela, no navegador: `python app.py --navegador`.

Ideias e correções são bem-vindas: abra uma *issue* ou mande um *pull request*. 💛
