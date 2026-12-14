---
titulo: Como a Sol usa o Cérebro
tipo: sol
tags: cerebro, sinais, ia
---
A IA (o Claude, ou qualquer outra que consiga gravar arquivos) usa o [[Cérebro da Sol]] assim:

1. Lê as notas do assunto antes de responder. Pra mostrar isso, grava um sinal em `sinais\` e uma estrela cadente corre até a nota.
2. Quando aprende algo que vale guardar, atualiza ou cria uma nota. A estrela nasce no mapa.
3. Os ícones da borda direita mostram que ferramenta ela está usando (navegador, pesquisa, código, arquivos...).

Exemplos de sinal (arquivo `.json` na pasta `sinais`):
- `{"ler": ["meu-pc"], "motivo": "pergunta sobre o PC"}`
- `{"buscar": "jogos"}`
- `{"acao": "navegador", "detalhe": "github.com"}`
