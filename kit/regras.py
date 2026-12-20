"""Regras que aprendem: cada nota sua vira uma regra reescrita, não uma regra a mais.

A pasta regras/ fica na pasta dos SEUS vídeos (fora da skill):
  regras.md -> 6 seções (Corte, Ritmo, Look, Gráficos, Som, Revisão), uma regra por linha
               no formato "- [R3] o que se faz. Como se cumpre. Como se confere."
  notas.md  -> uma linha por nota: data | vídeo | nota literal | regra mudada | antes -> depois
Uma nota -> 4 passos: (1) conserta o vídeo; (2) acha a regra que causou e a REESCREVE;
(3) registra a linha em notas.md; (4) mostra antes/depois e espera o seu OK.
Este script faz os passos 2 e 3 depois do seu OK, e avisa regra reescrita 2 vezes ou mais.

E o portão entre as fases: cada fase só começa com a anterior aprovada por você.
"""
import datetime as dt
import json
import re
from pathlib import Path

SECOES = ["Corte", "Ritmo", "Look", "Gráficos", "Som", "Revisão"]
FASES = ["corte", "ritmo", "look", "graficos", "som", "revisao"]


def iniciar(pasta):
    p = Path(pasta) / "regras"
    p.mkdir(parents=True, exist_ok=True)
    r = p / "regras.md"
    if not r.exists():
        r.write_text("# Minhas regras de edição\n\nO editor lê este arquivo ANTES de cada vídeo, antes de olhar o bruto.\n"
                     "Regra boa diz o que se faz, como se cumpre e como se confere. Regras se reescrevem, não se empilham.\n\n"
                     + "".join(f"## {s}\n\n" for s in SECOES), encoding="utf-8")
    n = p / "notas.md"
    if not n.exists():
        n.write_text("# Notas\n\n| data | vídeo | nota | regra | antes -> depois |\n|---|---|---|---|---|\n",
                     encoding="utf-8")
    print(f"regras em {p}/ (regras.md + notas.md)")
    return 0


def _ler(pasta):
    p = Path(pasta) / "regras" / "regras.md"
    if not p.exists():
        raise SystemExit(f"não achei {p}; rode: python3 -m kit regras iniciar {pasta}")
    return p, p.read_text(encoding="utf-8")


def nota(pasta, secao, texto_nota, regra_nova, video="-", regra_id=None):
    p, txt = _ler(pasta)
    if secao not in SECOES:
        raise SystemExit(f"seção '{secao}' não existe; use uma de: {', '.join(SECOES)}")
    ids = [int(x) for x in re.findall(r"\[R(\d+)\]", txt)]
    antes = "(nova)"
    if regra_id:
        m = re.search(rf"^- \[{re.escape(regra_id)}\] (.*)$", txt, re.M)
        if not m:
            raise SystemExit(f"regra {regra_id} não existe")
        antes = m.group(1)
        txt = txt.replace(m.group(0), f"- [{regra_id}] {regra_nova}")
        rid = regra_id
    else:
        rid = f"R{max(ids, default=0) + 1}"
        cab = f"## {secao}\n\n"
        i = txt.index(cab) + len(cab)
        txt = txt[:i] + f"- [{rid}] {regra_nova}\n" + txt[i:]
    p.write_text(txt, encoding="utf-8")
    linha = (f"| {dt.date.today()} | {video} | {texto_nota.replace('|', '/')} | {rid} ({secao}) | "
             f"{antes.replace('|', '/')} -> {regra_nova.replace('|', '/')} |\n")
    n = p.parent / "notas.md"
    n.write_text(n.read_text(encoding="utf-8") + linha, encoding="utf-8")
    vezes = n.read_text(encoding="utf-8").count(f"| {rid} (")
    print(f"{rid} em {secao}: {antes} -> {regra_nova}")
    if vezes >= 3:
        print(f"aviso: a {rid} já foi reescrita {vezes - 1} vezes; talvez a regra esteja no lugar errado")
    return 0


def conferir(pasta):
    p, txt = _ler(pasta)
    ids = re.findall(r"^- \[(R\d+)\]", txt, re.M)
    rep = sorted({i for i in ids if ids.count(i) > 1})
    falhas = [f"regra repetida: {i}" for i in rep]
    curtas = [l for l in re.findall(r"^- \[R\d+\] (.*)$", txt, re.M) if len(l.split()) < 6]
    avisos = [f"regra curta demais (parece desejo, não regra): \"{c}\"" for c in curtas]
    print(f"{len(ids)} regras em {len(SECOES)} seções")
    for f in falhas:
        print("  ERRO :", f)
    for a in avisos:
        print("  aviso:", a)
    return 1 if falhas else 0


def _estado(pasta):
    return Path(pasta) / "edicao" / "estado.json"


def portao(pasta, acao="ver", fase=None):
    e = _estado(pasta)
    est = json.loads(e.read_text(encoding="utf-8")) if e.exists() else {}
    if acao == "aprovar":
        if fase not in FASES:
            raise SystemExit(f"fase '{fase}' não existe; use: {', '.join(FASES)}")
        i = FASES.index(fase)
        falta = [f for f in FASES[:i] if f not in est]
        if falta:
            raise SystemExit(f"não dá para aprovar '{fase}' antes de: {', '.join(falta)}")
        est[fase] = dt.datetime.now().isoformat(timespec="seconds")
        e.parent.mkdir(parents=True, exist_ok=True)
        e.write_text(json.dumps(est, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif acao == "exigir":
        i = FASES.index(fase)
        falta = [f for f in FASES[:i] if f not in est]
        if falta:
            print(f"PARADO: '{fase}' só começa com {', '.join(falta)} aprovado(s) por você")
            return 1
    for f in FASES:
        print(f"  {'✔' if f in est else '·'} {f}{'  ' + est[f] if f in est else ''}")
    return 0
