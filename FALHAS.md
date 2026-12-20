# FALHAS

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 2026-12-20 | `python3 -m unittest` achava 0 testes (faltava `tests/__init__.py`), pego ao rodar o PLAYBOOK do zero | criar `tests/__init__.py` | infra |
| 2026-12-20 | demo: mapa de ritmo dizia "não cobre o rosto", mas as folhas mostraram os cartões no queixo (rosto ocupa a tela no 9:16) | câmera em cartão nas janelas dos gráficos + regra R1 reescrita; a folha é obrigatória mesmo com a régua aprovada | prompt |
| 2026-12-20 | `revisao parado` não pegava tela congelada até o último quadro (ffmpeg não escreve `freeze_end`) | sem `freeze_end`, fim = duração do vídeo | infra |
| 2026-12-20 | `som master` parava em −14,9 LUFS com picos fortes (loudnorm linear segura o ganho) | segunda passada: ganho fixo + `alimiter` | infra |
