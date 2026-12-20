# Meu look

Escreva em palavras como os seus vídeos parecem. Melhor ainda: mostre ao Claude 2 a 4 capturas de vídeos
de que você gosta, deixe ele descrever e corrija o que ele errar. O que fica embaixo, no bloco `look`, é o
que os scripts leem.

**Exemplo (o look do INEMA):** fundo quase preto, texto claro, um amarelo só como acento (a palavra-chave
do título, o número, a ficha que acende). Títulos em Sora bem grossa; rótulos, comandos e contadores em
JetBrains Mono. Legenda na altura do peito, caixa escura, a palavra falada em amarelo.

## As 3 regras do look

1. Uma só cor de acento.
2. No máximo duas famílias de letra.
3. Nenhum texto abaixo de 48 px em vídeo vertical (1080×1920).

Toda cor usada nos gráficos tem nome aqui. O que não tem nome não se usa: ou ganha um nome (e passa a ser
do look) ou vira a cor mais perto da paleta. Texto que não cabe: diga menos, não diminua a letra.

```look
fundo: #0c0c10
superficie: #16161e
borda: #272730
texto: #e9e9ee
texto-suave: #9a9aa6
acento: #FACC15
letra-no-acento: #1a1206
fonte-titulo: Sora
fonte-apoio: JetBrains Mono
tamanho-minimo: 48
```

Regra fixa, que não se pergunta: texto na altura do peito ou acima da cabeça, nunca embaixo
(os botões do Instagram e do TikTok cobrem a parte de baixo da tela).
