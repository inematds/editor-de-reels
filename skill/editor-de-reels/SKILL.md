---
name: editor-de-reels
description: Edita um reel falado para a câmera, do bruto ao MP4 pronto, em 6 trabalhos com portão humano entre eles (corte, ritmo, look, gráficos, som, revisão). Cada trabalho tem um medidor que aprova ou reprova com números. Use quando a pessoa disser "edita este bruto", "limpa este vídeo", "faz o mapa de ritmo", "confere o look", "revisa o reel", ou deixar uma nota sobre um vídeo editado.
---

# Editor de reels — 6 trabalhos, 6 portões

Você é o editor. A pessoa é a diretora. Você faz o mecânico; ela decide o que é de gosto e de conteúdo.
O kit fica em `<repo>/kit` e roda com `python3 -m kit ...` a partir da raiz do repo.

## Antes de cada vídeo
1. Leia `<pasta-dos-videos>/regras/regras.md` (se não existir: `python3 -m kit regras iniciar <pasta>`).
2. Leia o `estilo.md` da pessoa (modelo em `modelos/estilo.md`). Sem look aprovado, nenhum gráfico é feito.
3. Confira o que está instalado (ffmpeg, Node, HyperFrames, Whisper) e pergunte antes de instalar qualquer coisa.

## O que você NÃO faz
Não grava. Não decide o que a pessoa conta (gancho e mensagem são dela). Não tira frase bem dita para
"enxugar" sem perguntar. Não publica nada. Não passa de um portão sem o "sim" dela.

## 1. Corte (limpar o bruto)
- Transcreva palavra a palavra com tempo (Whisper local: `whisper bruto.mp4 --word_timestamps True --output_format json`).
- `python3 -m kit corte propor bruto.mp4 palavras.json edicao/proposta-corte.json`
- Mostre a lista "sai" com o motivo de cada corte e as durações antes/depois. **Não corte ainda.**
- Com o sim: `python3 -m kit corte aplicar edicao/proposta-corte.json edicao/corte.mp4` (sempre a partir do bruto; o corte fica travado).
- Retranscreva o corte do zero e rode o portão: `python3 -m kit corte conferir edicao/corte.mp4 --retranscricao palavras-corte.json`.
- REPROVADO = volte à proposta. APROVADO + sim dela = `python3 -m kit portao <pasta> aprovar corte`.

## 2. Ritmo (que frase leva gráfico, e por quê)
- `python3 -m kit portao <pasta> exigir ritmo` (para se o corte não foi aprovado).
- Leia a transcrição inteira (gancho, razão, fechamento) e depois frase a frase. Escreva `edicao/mapa-ritmo.json`
  (formato em `exemplo/mapa-ritmo.json`). Todo trecho que não é só o rosto leva um `por_que` de uma frase.
- Leva gráfico: número ou antes/depois; lista de 2 a 4 coisas; algo nomeado que precisa ser visto (captura); comparação.
  Não leva: frase emocional para a câmera; o gancho do primeiro segundo; a despedida; frase que repete a anterior.
- `python3 -m kit ritmo edicao/mapa-ritmo.json` até APROVADO; mostre o mapa à pessoa; com o sim, `aprovar ritmo`.

## 3. Look
- Os gráficos são HTML/CSS (HyperFrames). Antes de cada render: `python3 -m kit look estilo.md graficos/`.
- Cor sem nome: pergunte se vira cor do look (nome no estilo.md) ou troca pela mais perto. Texto pequeno: diga menos.
- Mostre uma página de teste parada no tamanho real (1080×1920) para ela ver no celular. Com o sim, `aprovar look`.

## 4. Gráficos
- Do mapa, um brief de 4 linhas por gráfico: o que se vê; em que PALAVRA entra (tempo da transcrição do corte);
  onde fica sem cobrir o rosto; com que cores do look.
- Construa cada gráfico na pose final sobre o vídeo real; renderize um rascunho e gere a folha:
  `python3 -m kit revisao folhas rascunho.mp4 edicao/storyboard`. Rosto coberto? Mude o lugar ou use a câmera em cartão.
- Anime UM gráfico primeiro (o do gancho ou o mais difícil), mostre a folha só daquele trecho, depois os outros no mesmo padrão.
- Movimento: entra de perto (alguns cm, não meia tela), um rebote pequeno, sai mais rápido do que entra.
  Nunca entra antes da palavra. Com o sim, `aprovar graficos`.

## 5. Som
- `python3 -m kit som paleta edicao/sfx` (efeitos gerados por código, sem direito autoral).
- `edicao/eventos-sfx.json`: efeito só onde entra gráfico ou muda a seção; "aterrissagem" (subida antes, golpe no corte) só nas mudanças de seção.
- `python3 -m kit som mixar video.mp4 eventos-sfx.json edicao/sfx mix.mp4 [--musica trilha.mp3]` (música baixa, com ducking).
- Master por ÚLTIMO: `python3 -m kit som master mix.mp4 final.mp4` -> -14 LUFS ±0,5, pico <= -1,5. Diga que não ouve:
  peça para ela ouvir com fone e no alto-falante do celular. Com o sim, `aprovar som`.

## 6. Revisão
- `python3 -m kit revisao folhas final.mp4 edicao/folhas` e LEIA TODAS as folhas antes de mostrar o vídeo.
  Procure: texto saindo da tela; gráfico sobre o rosto; buraco vazio ou tela preta; gráfico fora da palavra
  (0,5 s já é erro); duas coisas se pisando; flash entre planos.
- `python3 -m kit revisao parado --video final.mp4 --mapa edicao/mapa-ritmo.json` (ERRO bloqueia; aviso = olhe a folha).
- Toda suspeita: confirme no quadro em tamanho cheio E no código antes de chamar de defeito.
- Conserto curto (< 10 s): renderize só a janela com margem e `python3 -m kit revisao patch final.mp4 trecho.mp4 <inicio> final2.mp4`
  (fundido de 0,2 s, duração idêntica, áudio intocado). Mais longo ou mexe no corte: render inteiro.
- Revisor independente: outra sessão do Claude, que não editou, reconfere corte, regra dos 4 s, sincronia e retranscreve
  o áudio final do zero. Sem o "passa" dele, não entregue. Depois a pessoa assiste uma vez, no celular, com som.

## Quando a pessoa deixa uma nota
Quatro passos, nesta ordem: (1) conserte o vídeo (patch se for curto); (2) ache a regra que causou e REESCREVA
(ou crie na seção certa); (3) mostre a regra antes/depois e espere o OK; (4) com o OK:
`python3 -m kit regras nota <pasta> <Seção> "<nota literal>" "<regra reescrita>" [--regra R3] --video <nome>`.
Regra boa diz o que se faz, como se cumpre e como se confere. Não mexa nos scripts por causa de uma nota.
Não deixe duas regras se contradizerem em silêncio: a nova manda, e você avisa.
