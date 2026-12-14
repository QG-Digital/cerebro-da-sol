---
name: cerebro-da-sol
description: Use o Cérebro da Sol como memória do dono deste PC antes de trabalhar em qualquer assunto dele (projetos, PC, trabalho, família) e salve lá o que aprender. Use sempre que ele citar algo como se você já soubesse ou falar em "cérebro".
---

# Cérebro da Sol (no Claude Code)

O Cérebro da Sol é uma pasta de notas em Markdown com um mapa visual aberto no PC (janela, mini painel perto do relógio e ícone na bandeja). As notas existem pra pessoa não ter que explicar tudo de novo; o mapa existe pra ela **ver** a IA trabalhando.

A pasta está escrita no CLAUDE.md do usuário.

## Antes de trabalhar

1. Leia `notas\cerebro-da-sol.md` e `notas\como-a-sol-usa-o-cerebro.md` se ainda não leu nesta sessão.
2. Ache as notas do assunto: `python sol.py busca TEXTO` (na pasta do Cérebro). A busca acende uma onda no mapa.
3. Leia com `python sol.py ver ID` ou abrindo o `.md`. Ler um `.md` da pasta `notas` já faz a estrela correr até ela (gancho do Claude Code).

As outras luzes (navegador, pesquisa, código, arquivos, skills, conectores, servidor de Minecraft, memória, imagem) acendem sozinhas pelo gancho a cada ferramenta usada. Pra mostrar várias notas de uma vez: `python sol.py luz id1 id2 --motivo "..."`.

## Depois de aprender algo durável

- Atualize a nota certa (`python sol.py anexar ID "texto"`) ou crie uma (`python sol.py add "Título" --tipo projeto --tags a,b --texto "..."`). Ligue com `[[Título]]` às notas vizinhas. Nota nova nasce no mapa com animação.
- Cabeçalho: `titulo`, `tipo` (sol, pessoa, projeto, negocio, ferramenta, guia, pc, vida), `tags` e, se quiser, `apelidos`.
- Escreva fatos úteis: onde fica, como publica, o que está pendente, decisões da pessoa. Nada de senhas, chaves ou números de documentos. Se uma nota contradiz o que a pessoa acabou de dizer, vale o que ela disse.
