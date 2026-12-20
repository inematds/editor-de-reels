# PLAYBOOK — construir o editor-de-reels do zero

## 1. O que você vai construir

Um editor de reels que roda no seu computador: o agente (Claude Code ou outro) faz os 6 trabalhos de um editor de vídeo
e cada um passa por uma **régua**, um script que aprova ou reprova com números. Nada vai ao ar sozinho: entre um
trabalho e outro há um **portão** que só abre com o seu sim.

```
bruto.mp4 ─► transcrever (Whisper) ─► [1 CORTE] propor → você lê → aplicar (trava) → portão
                                         │
            regras.md + estilo.md ──────►├► [2 RITMO] mapa-ritmo.json → régua
                                         ├► [3 LOOK] código dos gráficos → régua
                                         ├► [4 GRÁFICOS] HyperFrames → folhas de storyboard → você olha
                                         ├► [5 SOM] paleta → mix (ducking) → master −14 LUFS → régua
                                         └► [6 REVISÃO] folhas 10 q/s + "nada parado" + patch → revisor
                                                    │
                       sua nota ─► regra reescrita em regras.md (lida antes do próximo vídeo)
```

## 2. Antes de começar

- **Precisa:** Python 3.10 ou mais novo, FFmpeg 6 ou mais novo (com `ffprobe`), Git. Opcional: Whisper local
  (`pip install openai-whisper`), Node 18+ e HyperFrames (para animar), Claude Code.
- **Custo (20/12/2026):** o kit é grátis e local. O Claude Code precisa de um plano pago do Claude. Nenhuma API é chamada pelo kit.
- **Testado em:** Ubuntu (Linux aarch64), Python 3.12.3, FFmpeg 6.1.1, em 20/12/2026. O Whisper do passo 12 foi testado pelo transcritor local que já estava instalado; o `pip install openai-whisper` em máquina limpa não foi rodado.

## 3. A árvore final

```
editor-de-reels/
├── kit/
│   ├── __init__.py        vazio: transforma a pasta em pacote (python3 -m kit)
│   ├── __main__.py        a linha de comando: corte, ritmo, look, som, revisao, regras, portao
│   ├── comum.py           ffmpeg (duração, silêncios, ilhas de voz), leitura de transcrição, relatório
│   ├── corte.py           trabalho 1: propor, aplicar com trava, portão do corte
│   ├── ritmo.py           trabalho 2: régua do mapa de ritmo
│   ├── look.py            trabalho 3: régua do look
│   ├── som.py             trabalho 5: paleta por código, mix com ducking, master
│   ├── revisao.py         trabalho 6: folhas, nada parado, patch
│   └── regras.py          regras que aprendem + portão entre fases
├── skill/editor-de-reels/SKILL.md   a skill que o Claude Code segue
├── modelos/estilo.md      modelo de look (bloco ```look lido pela régua)
├── exemplo/               mapas, gráficos v1 (errado) e v2 (certo), regras, provas da demo
├── tests/test_kit.py      10 testes com mídia sintética
├── README.md / .en / .es  o que é + instalação técnica + o processo
└── guia/                  a página do projeto (GitHub Pages)
```

## 4. Passos

### Passo 1 — Pasta e pacote 🧠
Objetivo: um pacote Python que roda com `python3 -m kit`.
```bash
mkdir -p ~/projetos/editor-de-reels/{kit,tests,modelos,exemplo,skill/editor-de-reels} && cd ~/projetos/editor-de-reels
git init -b main && touch kit/__init__.py
```
Conferência: `ls kit → __init__.py`

### Passo 2 — As funções comuns 🤖
Objetivo: medir silêncio e achar as **ilhas de voz** (os trechos com fala), pela forma de onda.
Arquivo: `kit/comum.py`. O trecho que importa: o `silencedetect` do ffmpeg dá os silêncios; as ilhas são o que sobra,
com uma folga de 0,08 s para não comer o começo da palavra.
```python
def ilhas_de_voz(arquivo, limiar_db=-35.0, minimo=0.35, folga=0.08):
    total = duracao(arquivo)
    sil = silencios(arquivo, limiar_db, minimo)
    ilhas, t = [], 0.0
    for a, b in sil:
        if a - t > 0.05:
            ilhas.append((t, a))
        t = b
    ...
```
Prompt para o agente:
```
Crie kit/comum.py só com a biblioteca padrão do Python e chamadas ao ffmpeg/ffprobe: duracao(), tem_audio(),
silencios() com silencedetect, ilhas_de_voz() (complemento dos silêncios, folga de 0,08 s), ler_palavras() que aceita
a lista plana [{word,start,end}], {"words": [...]} ou {"segments": [{"words": [...]}]}, normaliza() de texto,
veredito(falhas, avisos) e imprime(relatorio) que devolve 1 quando REPROVADO.
```
Conferência: `python3 -c "from kit import comum; print(comum.normaliza('Olá, MUNDO!'))" → olá mundo`

### Passo 3 — Corte (trabalho 1) 🤖
Objetivo: propor o corte sem cortar; aplicar só depois do sim, sempre do bruto, e travar.
Arquivo: `kit/corte.py`. Regras do código: (1) ilha sem palavra = ruído; (2) duas ilhas parecidas dentro de 3 ilhas,
ou uma que é o começo da outra = **fica a última**; (3) `aplicar` grava `<corte>.trava.json` e se recusa a refazer sem
`--refazer`; (4) `conferir` reprova silêncio acima de 0,7 s e 4 palavras repetidas em menos de 12 s na retranscrição.
Prompt:
```
Crie kit/corte.py com propor(bruto, palavras, saida), aplicar(proposta, saida, refazer) e conferir(corte, retranscricao).
propor junta as palavras em cada ilha de voz e marca para sair a ilha parecida com uma das 3 seguintes (difflib ≥ 0,72,
ou começo igual = começo falso), dizendo o motivo; grava a proposta em JSON e não corta nada. aplicar corta do bruto
com trim/atrim + concat (micro-fade de 20 ms no áudio) e grava uma trava. conferir reprova silêncio > 0,7 s e
repetição de 4 palavras na retranscrição, uma linha por repetição.
```
Conferência: `python3 -m unittest tests.test_kit.TestCorte → OK`

### Passo 4 — Ritmo (trabalho 2) 🤖
Objetivo: uma régua para o mapa de ritmo. Arquivo: `kit/ritmo.py`. Tetos: 6 gráficos/min; rosto coberto ≤ 35%;
gráfico de 1,4 a 8 s; 3 s de rosto entre gráficos; aviso com mais de 15 s só de rosto; todo trecho com `por_que`.
Formato do mapa: `exemplo/mapa-ritmo.json`.
Conferência: `python3 -m kit ritmo exemplo/mapa-ritmo-v1.json → REPROVADO (9 erros)` e
`python3 -m kit ritmo exemplo/mapa-ritmo.json → APROVADO`

### Passo 5 — Look (trabalho 3) 🤖
Objetivo: comparar o código dos gráficos com o bloco ```look do `estilo.md`. Arquivo: `kit/look.py`.
Cor a até 24 de distância (RGB) de uma cor nomeada = variante (aviso); mais longe = erro. Fonte fora das 2 do estilo = erro.
`font-size` abaixo do mínimo = erro.
Conferência: `python3 -m kit look modelos/estilo.md exemplo/graficos-v1 → REPROVADO (5 erros)`;
`python3 -m kit look modelos/estilo.md exemplo/graficos → APROVADO`

### Passo 6 — Som (trabalho 5) 🤖
Objetivo: efeitos sem direito autoral, mix e master. Arquivo: `kit/som.py`.
- `paleta`: 8 efeitos com `aevalsrc` (fórmula matemática vira som), normalizados a −22 LUFS (cerca de 8 dB abaixo de uma voz a −14).
- `mixar`: `adelay` põe cada efeito no seu segundo; música opcional com `sidechaincompress` (abaixa quando a voz entra).
- `master`: `loudnorm` em duas passadas para −14 LUFS e pico ≤ −1,5 dBTP; se não chegar a ±0,5, uma segunda passada de ganho + limitador.
Conferência: `python3 -m unittest tests.test_kit.TestSomERevisao.test_paleta_mix_master → OK`

### Passo 7 — Revisão (trabalho 6) 🤖
Objetivo: ver o vídeo como um editor. Arquivo: `kit/revisao.py`.
- `folhas`: `fps=10` + carimbo de tempo (`drawtext`) + `tile=6x5` → 30 quadros por folha.
- `parado`: pelo mapa (nada acontece por mais de 4 s = erro) e pelo vídeo (`freezedetect`, `blackdetect`, flash por salto de brilho).
- `patch`: o trecho novo entra por cima com `overlay` e fundido de 0,2 s na transparência; áudio copiado; confere a duração.
Conferência: `python3 -m unittest tests.test_kit.TestSomERevisao.test_folhas_parado_patch → OK`

### Passo 8 — Regras e portão 🤖
Objetivo: cada nota reescreve uma regra; cada fase só abre com a anterior aprovada. Arquivo: `kit/regras.py`.
Conferência:
```bash
python3 -m kit regras iniciar /tmp/teste && python3 -m kit portao /tmp/teste exigir ritmo
→ PARADO: 'ritmo' só começa com corte aprovado(s) por você
```

### Passo 9 — Linha de comando 🤖
Arquivo: `kit/__main__.py` (argparse com os subcomandos). Conferência: `python3 -m kit --help → lista os 7 comandos`

### Passo 10 — Testes 🤖
Arquivo: `tests/test_kit.py`: gera vídeo e som com `lavfi` (cor, `testsrc2`, tom) e confere cada régua nos dois sentidos
(reprova o errado, aprova o certo). Conferência: `python3 -m unittest -v → Ran 10 tests … OK`

### Passo 11 — A skill do agente 🧠🤖
Arquivo: `skill/editor-de-reels/SKILL.md`: a ordem dos 6 trabalhos, o que o agente não faz (gravar, decidir a
mensagem, publicar, passar de portão sem sim) e os 4 passos de uma nota. Copie para `~/.claude/skills/`.
Conferência: no Claude Code, digite `/` → aparece `editor-de-reels`.

### Passo 12 — O primeiro vídeo 🧠
Grave 1 minuto falando para a câmera, celular na vertical. Errou? 1 s de silêncio e repita a frase inteira. Diga ao agente:
```
Edita este bruto com o editor-de-reels: leia as minhas regras e o meu estilo, transcreva, e me mostre o que vai sair
do corte antes de cortar. Não anime nada ainda.
```
Conferência: a proposta lista o que sai e o porquê; depois do seu sim, `kit corte conferir → APROVADO`.

## 5. Agendamento e monitoramento

Não há timer: o editor roda quando você chama. O estado de cada vídeo fica em `<pasta>/edicao/estado.json`
(`python3 -m kit portao <pasta>` mostra as fases aprovadas) e cada régua grava o relatório com `--relatorio`.

## 6. Quando der errado

| Sintoma | Causa | Correção |
|---|---|---|
| master parou em −14,9 LUFS | o `loudnorm` linear não chega ao alvo quando o pico segura | segunda passada de ganho + `alimiter` (já no `som.py`) |
| tela congelada até o fim não foi pega | o ffmpeg não escreve `freeze_end` quando o congelamento vai até o último quadro | sem `freeze_end`, o fim é a duração do vídeo (já no `revisao.py`) |
| mapa aprovou, mas o gráfico cobriu o queixo | o mapa diz "não cobre", quem vê é a folha | ler as folhas sempre; se o rosto ocupa a tela, câmera em cartão |
| ruído de fundo vira "ilha de voz" | limiar de silêncio baixo demais | `--limiar-db -30`, ou regravar sem barulho |
| música de fundo na gravação | não há silêncio entre as frases | regrave sem música; a música entra depois, no mix |

## 7. Próximos passos

- Ajustar os tetos do ritmo e o mínimo de letra para vídeo horizontal (16:9) e gravar a mudança como regra.
- Ligar o editor a uma pasta de "brutos" e deixar o agente propor o corte de cada vídeo novo (o portão continua seu).
- Trocar o Whisper por outro transcritor local: basta gerar a lista de palavras com início e fim.
