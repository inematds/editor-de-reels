"""Trabalho 3 — o look: cor, letra e tamanho que se reconhecem.

Lê o bloco ```look do seu estilo.md e confere o CÓDIGO dos gráficos (html/css/js):
  - toda cor usada tem nome no estilo.md (o que não tem nome não se usa);
    tom quase igual a uma cor nomeada vira "variante" (aviso, não reprova);
  - no máximo as famílias de letra do estilo (2);
  - nenhum texto abaixo do tamanho mínimo (48 px em vídeo vertical).
Não olha o rosto, capturas nem vídeos de fundo: só o que você desenhou.
"""
import re
from pathlib import Path

from . import comum

GENERICAS = {"sans-serif", "serif", "monospace", "system-ui", "inherit", "initial", "cursive",
             "ui-sans-serif", "ui-monospace", "-apple-system", "blinkmacsystemfont", "emoji"}


def ler_estilo(caminho):
    txt = Path(caminho).read_text(encoding="utf-8")
    m = re.search(r"```look\s*\n(.*?)```", txt, re.S)
    if not m:
        raise SystemExit(f"{caminho}: falta o bloco ```look (veja modelos/estilo.md)")
    cores, fontes, minimo = {}, [], 48
    for linha in m.group(1).splitlines():
        if ":" not in linha or linha.strip().startswith("#"):
            continue
        k, v = (s.strip() for s in linha.split(":", 1))
        if re.fullmatch(r"#[0-9a-fA-F]{6}", v):
            cores[k] = _rgb(v)
        elif k.startswith("fonte"):
            fontes.append(v.lower())
        elif k == "tamanho-minimo":
            minimo = int(re.sub(r"\D", "", v))
    return cores, fontes, minimo


def _rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def conferir(estilo, arquivos, saida=None, tolerancia=24):
    cores, fontes, minimo = ler_estilo(estilo)
    falhas, avisos = [], []
    caminhos = []
    for a in arquivos:
        p = Path(a)
        caminhos += sorted(x for e in ("*.html", "*.css", "*.js") for x in p.rglob(e)) if p.is_dir() else [p]
    usadas_fontes, n_cores = set(), 0
    for arq in caminhos:
        txt = arq.read_text(encoding="utf-8", errors="ignore")
        achadas = [(m.group(0), _rgb(m.group(1))) for m in re.finditer(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", txt)]
        achadas += [(m.group(0), tuple(int(float(x)) for x in m.groups()[:3]))
                    for m in re.finditer(r"rgba?\(\s*([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)", txt)]
        for bruto, rgb in achadas:
            n_cores += 1
            nome, d = min(((k, _dist(rgb, v)) for k, v in cores.items()), key=lambda x: x[1])
            if d == 0:
                continue
            if d <= tolerancia:
                avisos.append(f"{arq.name}: {bruto} é variante de '{nome}'")
            else:
                falhas.append(f"{arq.name}: cor {bruto} sem nome no estilo (a mais perto é '{nome}'): "
                              "dê um nome no estilo.md ou troque pela cor do look")
        for m in re.finditer(r"font-family\s*:\s*([^;\"}]+)", txt):
            for f in m.group(1).split(","):
                f = f.strip().strip("'\"").lower()
                if f and f not in GENERICAS and not f.startswith("var("):
                    usadas_fontes.add(f)
        for m in re.finditer(r"font-size\s*:\s*([\d.]+)px", txt):
            if float(m.group(1)) < minimo:
                falhas.append(f"{arq.name}: texto de {m.group(1)}px (mínimo {minimo}px): diga menos, não diminua a letra")
    fora = sorted(f for f in usadas_fontes if f not in fontes)
    if fora:
        falhas.append(f"fonte fora do estilo: {', '.join(fora)} (uma terceira fonte já é outro look)")
    if len(fontes) > 2:
        falhas.append(f"o estilo tem {len(fontes)} famílias de letra; o teto é 2")
    falhas = list(dict.fromkeys(falhas))
    avisos = list(dict.fromkeys(avisos))
    rel = comum.veredito(falhas, avisos)
    rel.update({"arquivos": len(caminhos), "cores_lidas": n_cores, "cores_no_estilo": len(cores),
                "tamanho_minimo": minimo})
    return comum.imprime(rel, saida)
