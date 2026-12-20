"""Trabalho 2 — mapa de ritmo: que frase leva gráfico, e por quê.

O mapa é um JSON com a duração do corte e os trechos que NÃO são só o rosto:
  {"duracao": 38.5, "trechos": [
     {"desde": 17.0, "ate": 20.5, "frase": "metodologia, processo e guia",
      "capa": "grafico", "cobre_rosto": true, "por_que": "lista de 3 coisas"}]}
capa: grafico (desenhado: fichas, número, comparação) | captura (algo real: site, mensagem)
      | imagem (apoio) | detalhe (algo pequeno que não cobre o rosto: zoom, rótulo).
Tetos padrão (mude no seu regras.md, nunca por vídeo): 6 gráficos/min, rosto coberto <= 35%,
cada gráfico de 1,4 a 8 s, pelo menos 3 s de rosto entre dois gráficos; aviso com mais de 15 s
seguidos só de rosto.
"""
import json
from pathlib import Path

from . import comum

TETOS = {"graficos_por_min": 6.0, "rosto_coberto_max": 0.35, "grafico_min": 1.4,
         "grafico_max": 8.0, "rosto_entre": 3.0, "so_rosto_aviso": 15.0}
GRANDES = {"grafico", "captura", "imagem"}


def conferir(mapa, saida=None, **tetos):
    t = {**TETOS, **{k: v for k, v in tetos.items() if v is not None}}
    m = json.loads(Path(mapa).read_text(encoding="utf-8"))
    dur = float(m["duracao"])
    trechos = sorted(m.get("trechos", []), key=lambda x: x["desde"])
    falhas, avisos = [], []
    grandes = [x for x in trechos if x.get("capa") in GRANDES]
    for x in trechos:
        if not str(x.get("por_que", "")).strip():
            falhas.append(f"{x['desde']}s \"{x.get('frase', '')[:40]}\": sem por_que (se não acha o porquê, o gráfico sobra)")
        if x.get("capa") not in GRANDES | {"detalhe"}:
            falhas.append(f"{x['desde']}s: capa '{x.get('capa')}' desconhecida")
    por_min = len(grandes) / (dur / 60) if dur else 0
    if por_min > t["graficos_por_min"]:
        falhas.append(f"{por_min:.1f} gráficos/min (teto {t['graficos_por_min']})")
    coberto = sum(x["ate"] - x["desde"] for x in grandes if x.get("cobre_rosto", True))
    frac = coberto / dur if dur else 0
    if frac > t["rosto_coberto_max"]:
        falhas.append(f"rosto coberto {frac:.0%} do tempo (teto {t['rosto_coberto_max']:.0%})")
    for x in grandes:
        d = x["ate"] - x["desde"]
        if d < t["grafico_min"] or d > t["grafico_max"]:
            falhas.append(f"{x['desde']}s: gráfico de {d:.1f}s (de {t['grafico_min']} a {t['grafico_max']}s)")
    for a, b in zip(grandes, grandes[1:]):
        vao = b["desde"] - a["ate"]
        if vao < t["rosto_entre"]:
            falhas.append(f"{a['ate']}s -> {b['desde']}s: só {max(vao, 0):.1f}s de rosto entre dois gráficos "
                          f"(mínimo {t['rosto_entre']}s)")
    marcos = [0.0] + [v for x in grandes for v in (x["desde"], x["ate"])] + [dur]
    for a, b in zip(marcos[::2], marcos[1::2]):
        if b - a > t["so_rosto_aviso"]:
            avisos.append(f"{a:.1f}s -> {b:.1f}s: {b - a:.1f}s seguidos só de rosto; algo pequeno acontece aí?")
    rel = comum.veredito(falhas, avisos)
    rel.update({"graficos": len(grandes), "graficos_por_min": round(por_min, 1),
                "rosto_visivel": f"{1 - frac:.0%}", "duracao": dur})
    return comum.imprime(rel, saida)
