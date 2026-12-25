# Editor with a Scorecard

[![Editor with a Scorecard](guia/assets/banner-en.jpg)](https://inematds.github.io/editor-de-reels/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 User guide **https://inematds.github.io/editor-de-reels/guia/en/** · 🛠️ [Build from scratch (PLAYBOOK) (in Portuguese)](PLAYBOOK.md)

🎬 Video (in Portuguese): **https://www.youtube.com/watch?v=83xxbCGDOyY**

## What it is

A free kit for editing talking-head reels with Claude Code (or another agent that can run
commands). The editor handles six video editing tasks: trimming raw footage, pacing, visual style, graphics,
sound, and review. It pauses after each task for your approval. Each task has measurable pass/fail criteria
that catch leftover silence, too many graphics, off-palette colors, incorrect audio levels, and static shots.
You need a computer with Python 3 and FFmpeg, plus HyperFrames for animating graphics and Whisper for
transcription. Everything runs locally and is free.

## Start by asking the AI

```
Download https://github.com/inematds/editor-de-reels, read the README and the skill at skill/editor-de-reels/SKILL.md,
run the tests, and tell me what I still need to install. Don't install anything without my approval. Then create my
rules folder and help me write my estilo.md based on 2 to 4 screenshots from videos I like.
```

## The six quality checks

| Task | What it checks | Pass criteria |
|---|---|---|
| 1. Cut | speech segments in the waveform, repeated takes, and false starts (keeps the last take) | the cut's new transcript contains no repetitions, and no silence exceeds 0.7 s |
| 2. Pacing | the pacing map (`mapa-ritmo.json`) | up to 6 graphics/min, face covered ≤ 35%, graphics last 1.4 to 8 s, face visible for 3 s between graphics, and every graphic has a reason to be there |
| 3. Look | the graphics code (html/css/js) against `estilo.md` | every color is named in the style guide, no more than 2 fonts, and no text smaller than 48 px |
| 4. Graphics | storyboard sheets over the actual footage | no graphic covers the face, and each graphic appears when its cue word is spoken |
| 5. Sound | the audio master | −14 LUFS ±0.5 and peak ≤ −1.5 dBTP |
| 6. Review | sheets at 10 frames/s, the 4 s limit on static shots, and checks for frozen frames, black frames, and flashes | no `ERRO` results, and patching a segment preserves the exact duration |

The **rules learn from your feedback**. Each note rewrites a rule in place, and the editor reads the updated rule before the next video.

## The demo (measured on December 20, 2026)

A real clip of Nei's avatar, **deliberately altered** with a repeated take and a 5 s pause to demonstrate the cut.

- **Cut** — 32.3 s → 23.8 s. The check rejects the raw footage (2 silences + 1 repetition) and passes the cut.
- **Pacing** — The map with 7 graphics fails with 9 errors. The map with 2 graphics + 1 small detail passes (5.1/min).
- **Look** — The version with purple, 24 px text, and a third font fails with 5 errors. The version that follows the style guide passes.
- **Review** — The sheets showed cards covering the chin → camera feed moved into a card → rule R1 rewritten.
- **Sound** — −19.8 → −14.3 LUFS, with a peak of −1.7 dBTP. Patching from 6.4 to 9.9 s kept the exact duration (23.845 s).

See the test evidence in [`exemplo/prova/`](exemplo/prova/) and lightweight videos in [`guia/assets/`](guia/assets/).

## How much it costs

The guide and the kit are free, and so are the programs it uses. What you pay for is the Claude plan, to use Claude Code as your editor: check the price on the official website. The kit doesn't call any paid API, so it doesn't charge per video, but each edit uses up part of your plan's usage limit.

- **🧠 AI:** Claude reads the transcript, proposes the graphics map, creates and animates the graphics, reviews the frame sheets, and fixes what's wrong. This uses up your plan's usage limit.
- **⚙️ Software, no AI:** Whisper transcribes, FFmpeg cuts and mixes, the scorecards measure, and HyperFrames turns the graphics into video. It all runs on your computer, without using any of your plan's AI.

## What’s in the kit

This kit helps you edit the reels you record talking to the camera with AI, with checks at every step and your approval required to move forward. Here’s what you get:

**The main pieces**

- **[Editor workflow (skill) (in Portuguese)](skill/editor-de-reels/SKILL.md)**: guides Claude Code through all 6 editing tasks and tells it to wait for your approval at each step.
- **[Raw footage cut](kit/corte.py)**: finds pauses and repeated lines, proposes cuts for you to approve, and checks the result.
- **[Pacing scorecard](kit/ritmo.py)**: checks the pacing plan for too many graphics, too much time with your face covered, or graphics that serve no clear purpose.
- **[Look scorecard](kit/look.py)**: checks the graphics code and flags colors outside your palette, text that is too small, and fonts outside your style rules.
- **[Sound and final volume](kit/som.py)**: creates 8 sound effects, mixes them with your voice and music, adjusts the final volume, and measures the result.
- **[Review and repair](kit/revisao.py)**: creates frame sheets, flags frozen or black frames, and splices in a revised clip under 10 seconds long.
- **[Your rules and approvals](kit/regras.py)**: turns your feedback into updated rules and records each step only after you’ve approved the previous ones.
- **[Style template (in Portuguese)](modelos/estilo.md)**: gives you sample colors, fonts, and a minimum text size to replace with your own choices.

**What’s included**

- **[Before-and-after example](exemplo/)**: shows the pacing plan and graphics in two versions, one that fails the scorecard and one that passes.
- **[Demo results](exemplo/prova/)**: includes the proposed cuts, the cut and audio measurements, and the before-and-after frame sheets.
- **[Playbook (in Portuguese)](PLAYBOOK.md)**: walks you through building the kit from scratch with ready-to-use AI prompts.
- **[Tests](tests/test_kit.py)**: use video and audio generated on the spot to check that the kit’s pieces work on your computer.

---

## Technical installation

**Required** — Python 3.10+ and FFmpeg 6+ (with `ffprobe`). **Optional** — Whisper (`pip install openai-whisper`, runs locally),
Node + HyperFrames (for animating graphics), and Claude Code. The kit uses only the Python standard library.

```bash
git clone https://github.com/inematds/editor-de-reels && cd editor-de-reels
python3 -m unittest -v          # 10 tests with synthetic media generated by ffmpeg
python3 -m kit --help
```

To use the skill in Claude Code, copy `skill/editor-de-reels/` to `~/.claude/skills/` (or to `.claude/skills/` in your project)
and say “edit this raw footage.” The skill runs the kit from the repository root.

### Commands

```bash
python3 -m kit corte propor  bruto.mp4 palavras.json edicao/proposta-corte.json
python3 -m kit corte aplicar edicao/proposta-corte.json edicao/corte.mp4      # locks the cut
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

For local word-level transcription, run `whisper bruto.mp4 --model large-v3 --word_timestamps True --output_format json`.
The kit accepts a flat list `[{word,start,end}]`, `{"words": [...]}`, or `{"segments": [{"words": [...]}]}`.
Scripts can use the exit codes 0 (`APROVADO`, passed) and 1 (`REPROVADO`, failed).

### Files

| Path | What it is |
|---|---|
| `kit/corte.py` | speech segments, cut proposal, cut application and locking, and cut approval |
| `kit/ritmo.py` | pacing map checks with adjustable limits |
| `kit/look.py` | look checks for named colors, fonts, and minimum text size |
| `kit/som.py` | 8 sound effects generated in code, mixing with ducking, and two-pass mastering |
| `kit/revisao.py` | review sheets, checks for static shots, frozen frames, black frames, and flashes, and patching with a crossfade |
| `kit/regras.py` | regras.md + notas.md (one note rewrites one rule) and approval between stages |
| `skill/editor-de-reels/SKILL.md` | the Claude Code skill that guides all six tasks |
| `modelos/estilo.md` | visual style template using the INEMA look as an example |
| `exemplo/` | v1/v2 maps, v1/v2 graphics, rules, and demo evidence |
| `tests/test_kit.py` | tests for cuts, repetitions, pacing, look, color variants, sound effects, mixing, mastering, review sheets, static shots, patching, rules, and approvals |

## The process, start to finish

🧠 = you with the agent · ⚙️ = kit script · 🤖 = the agent on its own

| # | Step | Command / what happens | Who |
|---|---|---|---|
| 1 | Record the raw footage | Hold your phone vertically. If you make a mistake, pause for 1 s and repeat the entire sentence. | 🧠 |
| 2 | Read the rules and the look | Read `regras/regras.md` and `estilo.md` before reviewing the raw footage. | 🤖 |
| 3 | Transcribe | `whisper ... --word_timestamps True` | ⚙️ |
| 4 | Propose the cut | `kit corte propor` → list of what to remove and why | ⚙️ |
| 5 | Approve the cut | Read the list, then run `kit corte aplicar` (locks the cut) + `kit corte conferir`. | 🧠 ⚙️ |
| 6 | Map the pacing | The agent writes the map and runs `kit ritmo` until it returns `APROVADO`. Then you approve it. | 🤖 ⚙️ 🧠 |
| 7 | Check the look | Run `kit look` before each render and check the test page on your phone. | ⚙️ 🧠 |
| 8 | Create graphics | 4-line brief → final pose → `kit revisao folhas` (storyboard) → animate one graphic, then the rest | 🤖 🧠 |
| 9 | Mix and master the sound | `kit som paleta` → `mixar` → `master`. Then you listen. | ⚙️ 🧠 |
| 10 | Review | Run `kit revisao folhas` + `parado`, patch segments under 10 s, and have an independent reviewer check the result. | ⚙️ 🤖 |
| 11 | Watch and take notes | Watch on your phone. Each note rewrites a rule (`kit regras nota`). | 🧠 ⚙️ |

The editor leaves the final MP4 in your folder for you to publish.

## License

MIT. Made by INEMA.CLUB · https://inema.club