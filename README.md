# Editor de reels com régua

[![Editor de reels com régua](guia/assets/banner.jpg)](https://inematds.github.io/editor-de-reels/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 Guia de uso: **https://inematds.github.io/editor-de-reels/guia/** · 🛠️ [Construir do zero (PLAYBOOK)](PLAYBOOK.md)

🎬 Vídeo: **https://www.youtube.com/watch?v=83xxbCGDOyY**

## O que é

Um kit gratuito para editar reels gravados falando para a câmera com o Claude Code (ou outro agente que rode
comandos). O editor faz os 6 trabalhos de um editor de vídeo (limpar o bruto, ritmo, look, gráficos, som e
revisão) e para em cada um até você dizer sim. Cada trabalho passa por uma régua que aprova ou reprova com
números: silêncio que sobrou, gráfico demais, cor fora do seu look, volume errado, tela parada. Precisa de um
computador com Python 3 e FFmpeg; para animar os gráficos, do HyperFrames; para transcrever, do Whisper.
Tudo local e grátis.

## Comece pedindo à IA

```
Baixe https://github.com/inematds/editor-de-reels, leia o README e a skill em skill/editor-de-reels/SKILL.md,
rode os testes e me diga o que falta instalar. Não instale nada sem o meu ok. Depois crie a minha pasta de
regras e me ajude a escrever o meu estilo.md a partir de 2 a 4 capturas de vídeos de que eu gosto.
```

## As 6 réguas

| Trabalho | O que a régua confere | Aprova quando |
|---|---|---|
| 1. Corte | ilhas de voz pela forma de onda; tomada repetida e começo falso (fica a última) | a retranscrição do corte não tem repetição e nenhum silêncio passa de 0,7 s |
| 2. Ritmo | o mapa de ritmo (`mapa-ritmo.json`) | até 6 gráficos/min, rosto coberto ≤ 35%, gráfico de 1,4 a 8 s, 3 s de rosto entre gráficos, todo gráfico com um "por quê" |
| 3. Look | o código dos gráficos (html/css/js) contra o `estilo.md` | toda cor tem nome no estilo, no máximo 2 fontes, nenhum texto abaixo de 48 px |
| 4. Gráficos | folhas de storyboard sobre o vídeo real | nenhum gráfico sobre o rosto, cada um entra com a sua palavra |
| 5. Som | o master | −14 LUFS ±0,5 e pico ≤ −1,5 dBTP |
| 6. Revisão | folhas de 10 quadros/s + "nada parado mais de 4 s" + tela congelada, preta e flash | nenhum ERRO; o patch de um trecho mantém a duração idêntica |

Mais as **regras que aprendem**: cada nota sua reescreve uma regra (não acumula), e a regra é lida antes do próximo vídeo.

## A demonstração (medida em 20/12/2026)

Um trecho real do avatar do Nei, **sujado de propósito** (uma tomada repetida e uma pausa de 5 s) para mostrar o corte.

- Corte: 32,3 s → 23,8 s. O portão reprova o bruto (2 silêncios + 1 repetição) e aprova o corte.
- Ritmo: o mapa com 7 gráficos reprova com 9 erros; o de 2 gráficos + 1 detalhe aprova (5,1/min).
- Look: a versão com roxo, letra de 24 px e uma terceira fonte reprova com 5 erros; a versão do look aprova.
- Revisão: as folhas mostraram os cartões em cima do queixo → câmera em cartão → regra R1 reescrita.
- Som: −19,8 → −14,3 LUFS, pico −1,7 dBTP. Patch de 6,4 a 9,9 s com a duração idêntica (23,845 s).

Provas em [`exemplo/prova/`](exemplo/prova/) e vídeos leves em [`guia/assets/`](guia/assets/).

## Quanto custa

O guia e o kit são gratuitos, e os programas que ele usa também. O que você paga é o plano do Claude, para usar o Claude Code como editor: confira o preço no site oficial. O kit não chama nenhuma API paga, então não cobra por vídeo, mas cada edição gasta o limite do seu plano.

- **🧠 IA:** O Claude lê a transcrição, propõe o mapa de gráficos, cria e anima as artes, olha as folhas de quadros e conserta. Isso gasta o limite do seu plano.
- **⚙️ Programa, sem IA:** O Whisper transcreve, o FFmpeg corta e mixa, as réguas medem e o HyperFrames gera os gráficos em vídeo. Tudo no seu computador, sem gastar IA do plano.

## O que vem no kit

Este kit serve para editar com a IA os reels que você grava falando para a câmera, com cada etapa conferida e nada aprovado sem o seu sim. Para isso, você recebe:

**As peças principais**

- **[Roteiro do editor (skill)](skill/editor-de-reels/SKILL.md)**: guia o Claude Code nos 6 trabalhos da edição e manda parar em cada um até você dizer sim.
- **[Corte do bruto](kit/corte.py)**: detecta pausas e falas repetidas, propõe o corte para você aprovar e confere o resultado.
- **[Régua do ritmo](kit/ritmo.py)**: confere no plano do vídeo se há gráfico demais, rosto coberto demais ou gráfico sem um porquê.
- **[Régua do look](kit/look.py)**: lê o código dos gráficos e reprova cor sem nome no seu estilo, letra pequena e fonte de fora.
- **[Som e volume final](kit/som.py)**: cria 8 efeitos sonoros, mistura com a voz e a sua música, ajusta o volume final e mede o resultado.
- **[Revisão e conserto](kit/revisao.py)**: monta folhas de quadros, acusa tela parada ou preta e cola um trecho refeito de menos de 10 s.
- **[Regras e portão](kit/regras.py)**: guarda as suas notas como regras reescritas e só registra uma etapa se as anteriores têm o seu sim.
- **[Modelo do seu look](modelos/estilo.md)**: traz um exemplo de cores, letras e tamanho mínimo para você trocar pelos seus.

**O que vem junto**

- **[Exemplo antes e depois](exemplo/)**: mostra planos de ritmo e gráficos em duas versões: a que a régua reprova e a que ela aprova.
- **[Provas da demonstração](exemplo/prova/)**: reúne a proposta de corte, as medições de corte e som e as folhas de quadros de antes e depois.
- **[Playbook](PLAYBOOK.md)**: ensina a construir o kit do zero, passo a passo, com pedidos prontos para a IA.
- **[Testes](tests/test_kit.py)**: conferem, com vídeo e som criados na hora, se as peças do kit funcionam no seu computador.

---

## Instalação técnica

**Precisa:** Python 3.10+ e FFmpeg 6+ (com `ffprobe`). Opcional: Whisper (`pip install openai-whisper`, roda local),
Node + HyperFrames (para animar os gráficos), Claude Code. Sem bibliotecas Python extras: o kit usa só a biblioteca padrão.

```bash
git clone https://github.com/inematds/editor-de-reels && cd editor-de-reels
python3 -m unittest -v          # 10 testes com mídia sintética gerada pelo ffmpeg
python3 -m kit --help
```

Para usar a skill no Claude Code: copie `skill/editor-de-reels/` para `~/.claude/skills/` (ou para `.claude/skills/` do seu projeto)
e diga "edita este bruto". A skill chama o kit a partir da raiz deste repo.

### Comandos

```bash
python3 -m kit corte propor  bruto.mp4 palavras.json edicao/proposta-corte.json
python3 -m kit corte aplicar edicao/proposta-corte.json edicao/corte.mp4      # trava o corte
python3 -m kit corte conferir edicao/corte.mp4 --retranscricao palavras-corte.json
python3 -m kit ritmo edicao/mapa-ritmo.json
python3 -m kit look estilo.md graficos/
python3 -m kit som paleta edicao/sfx
python3 -m kit som mixar video.mp4 eventos-sfx.json edicao/sfx mix.mp4 [--musica trilha.mp3]
python3 -m kit som master mix.mp4 final.mp4
python3 -m kit revisao folhas final.mp4 edicao/folhas [--de 2.8 --ate 7]
python3 -m kit revisao parado --video final.mp4 --mapa edicao/mapa-ritmo.json
python3 -m kit revisao patch final.mp4 trecho.mp4 6.4 final2.mp4
python3 -m kit regras iniciar <pasta-dos-videos>
python3 -m kit regras nota <pasta> Gráficos "<sua nota>" "<regra reescrita>" [--regra R1] --video <nome>
python3 -m kit portao <pasta> aprovar corte|ritmo|look|graficos|som|revisao
```

Transcrição palavra a palavra (local): `whisper bruto.mp4 --model large-v3 --word_timestamps True --output_format json`.
O kit lê a lista plana `[{word,start,end}]`, `{"words": [...]}` ou `{"segments": [{"words": [...]}]}`.
Código de saída: 0 = APROVADO, 1 = REPROVADO (dá para usar em script).

### Arquivos

| Caminho | O que é |
|---|---|
| `kit/corte.py` | ilhas de voz, proposta, aplicar com trava, portão do corte |
| `kit/ritmo.py` | régua do mapa de ritmo (tetos ajustáveis) |
| `kit/look.py` | régua do look (cores com nome, fontes, tamanho mínimo) |
| `kit/som.py` | paleta de 8 efeitos por código, mix com ducking, master em duas passadas |
| `kit/revisao.py` | folhas de revisão, "nada parado", tela congelada/preta/flash, patch com fundido |
| `kit/regras.py` | regras.md + notas.md (uma nota reescreve uma regra) e o portão entre as fases |
| `skill/editor-de-reels/SKILL.md` | a skill do Claude Code que conduz os 6 trabalhos |
| `modelos/estilo.md` | modelo de look (exemplo: o look do INEMA) |
| `exemplo/` | mapas v1/v2, gráficos v1/v2, regras e provas da demo |
| `tests/test_kit.py` | testes: corte, repetição, ritmo, look, variante de cor, paleta+mix+master, folhas, tela parada, patch, regras, portão |

## O processo, do início ao fim

🧠 = você com o agente · ⚙️ = script do kit · 🤖 = o agente sozinho

| # | Passo | Comando / o que acontece | Quem |
|---|---|---|---|
| 1 | Gravar o bruto | celular na vertical; errou → 1 s de silêncio e repita a frase inteira | 🧠 |
| 2 | Ler as regras e o look | `regras/regras.md` e `estilo.md` antes de olhar o bruto | 🤖 |
| 3 | Transcrever | `whisper ... --word_timestamps True` | ⚙️ |
| 4 | Propor o corte | `kit corte propor` → lista do que sai e por quê | ⚙️ |
| 5 | Aprovar o corte | você lê a lista; `kit corte aplicar` (trava) + `kit corte conferir` | 🧠 ⚙️ |
| 6 | Mapa de ritmo | o agente escreve o mapa; `kit ritmo` até APROVADO; você aprova | 🤖 ⚙️ 🧠 |
| 7 | Look | `kit look` antes de cada render; página de teste no celular | ⚙️ 🧠 |
| 8 | Gráficos | brief de 4 linhas → pose final → `kit revisao folhas` (storyboard) → anima um, depois os outros | 🤖 🧠 |
| 9 | Som | `kit som paleta` → `mixar` → `master` por último; você ouve | ⚙️ 🧠 |
| 10 | Revisão | `kit revisao folhas` + `parado`; patch se < 10 s; revisor independente | ⚙️ 🤖 |
| 11 | Assistir e anotar | você assiste no celular; cada nota vira regra reescrita (`kit regras nota`) | 🧠 ⚙️ |

O editor nunca publica: o MP4 final fica na sua pasta.

## Licença

MIT. Feito por INEMA.CLUB · https://inema.club
