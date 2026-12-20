"""Trabalho 1 — limpar o bruto.

propor: ilhas de voz (pela forma de onda) + palavras da transcrição -> proposta de corte
        (tira silêncio, tomada repetida e começo falso; quando duas ilhas dizem quase o mesmo,
        fica a ÚLTIMA). Nada é cortado aqui: você lê a proposta antes.
aplicar: corta a partir do BRUTO (nunca em cima de outro corte) e trava o corte.
conferir: o portão do corte -> nenhum silêncio longo e nenhuma repetição na retranscrição.
"""
import hashlib
import json
from difflib import SequenceMatcher
from pathlib import Path

from . import comum


def _texto_da_ilha(ilha, palavras):
    a, b = ilha
    return " ".join(w["word"] for w in palavras if a <= (w["start"] + w["end"]) / 2 <= b)


def _parecidas(t1, t2):
    n1, n2 = comum.normaliza(t1), comum.normaliza(t2)
    if not n1 or not n2:
        return 0.0
    # começo falso: a ilha 1 é o início da ilha 2 ("Hoje eu vou..." / "Hoje eu vou te mostrar...")
    if len(n1) >= 6 and n2.startswith(n1[: max(6, int(len(n1) * 0.8))]):
        return 1.0
    return SequenceMatcher(None, n1, n2).ratio()


def propor(bruto, transcricao, saida, limiar_db=-35.0, minimo=0.6, parecido=0.72, janela=3):
    comum.precisa_ffmpeg()
    palavras = comum.ler_palavras(transcricao)
    ilhas, total = comum.ilhas_de_voz(bruto, limiar_db, minimo)
    itens = [{"n": i + 1, "desde": round(a, 2), "ate": round(b, 2),
              "texto": _texto_da_ilha((a, b), palavras), "fica": True, "motivo": ""}
             for i, (a, b) in enumerate(ilhas)]
    for i, it in enumerate(itens):
        if not comum.normaliza(it["texto"]):
            it["fica"], it["motivo"] = False, "ruído sem fala"
            continue
        for j in range(i + 1, min(len(itens), i + 1 + janela)):
            r = _parecidas(it["texto"], itens[j]["texto"])
            if r >= parecido:
                it["fica"] = False
                it["motivo"] = f"repete a ilha {itens[j]['n']} (parecida {r:.0%}); fica a última"
                break
    ficam = [it for it in itens if it["fica"]]
    depois = sum(it["ate"] - it["desde"] for it in ficam)
    rel = {"bruto": str(bruto), "duracao_antes": round(total, 2), "duracao_depois": round(depois, 2),
           "ilhas": len(itens), "ilhas_que_ficam": len(ficam),
           "tirado": [f"{it['desde']:.2f}-{it['ate']:.2f}s \"{it['texto'][:60]}\": {it['motivo']}"
                      for it in itens if not it["fica"]],
           "itens": itens,
           "proximo_passo": "leia 'tirado'. Concorda? python3 -m kit corte aplicar <proposta> <saida.mp4>"}
    Path(saida).write_text(json.dumps(rel, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"bruto {total:.1f}s -> corte {depois:.1f}s | {len(itens)} ilhas, ficam {len(ficam)}")
    for t in rel["tirado"]:
        print("  sai:", t)
    print(f"proposta: {saida} (nada foi cortado ainda)")
    return 0


def aplicar(proposta, saida, refazer=False):
    comum.precisa_ffmpeg()
    p = json.loads(Path(proposta).read_text(encoding="utf-8"))
    trava = Path(saida).with_suffix(".trava.json")
    if trava.exists() and not refazer:
        raise SystemExit(f"o corte já está travado ({trava}). Mudar o corte desloca tudo o que foi "
                         "animado; se é isso mesmo, rode de novo com --refazer.")
    ficam = [it for it in p["itens"] if it["fica"]]
    if not ficam:
        raise SystemExit("a proposta não deixa nenhuma ilha")
    audio = comum.tem_audio(p["bruto"])
    partes, rotulos = [], []
    for k, it in enumerate(ficam):
        a, b = it["desde"], it["ate"]
        partes.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{k}]")
        rot = f"[v{k}]"
        if audio:
            partes.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,"
                          f"afade=t=in:d=0.02,afade=t=out:st={max(0, b - a - 0.02):.3f}:d=0.02[a{k}]")
            rot += f"[a{k}]"
        rotulos.append(rot)
    n = len(ficam)
    partes.append("".join(rotulos) + f"concat=n={n}:v=1:a={1 if audio else 0}" + ("[v][a]" if audio else "[v]"))
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", p["bruto"],
           "-filter_complex", ";".join(partes), "-map", "[v]"]
    if audio:
        cmd += ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(saida)]
    comum.rodar(cmd)
    h = hashlib.sha256(Path(proposta).read_bytes()).hexdigest()[:16]
    trava.write_text(json.dumps({"proposta": str(proposta), "sha": h, "duracao": comum.duracao(saida),
                                 "regra": "corte travado: gráficos, legendas e som saem deste arquivo"},
                                ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"corte: {saida} ({comum.duracao(saida):.2f}s) | trava: {trava}")
    print("próximo: retranscreva o corte e rode o portão -> python3 -m kit corte conferir ...")
    return 0


def conferir(corte, retranscricao=None, saida=None, silencio_max=0.7, limiar_db=-35.0):
    """Portão: retranscrição sem repetição + nenhum silêncio longo."""
    comum.precisa_ffmpeg()
    falhas, avisos = [], []
    for a, b in comum.silencios(corte, limiar_db, silencio_max):
        falhas.append(f"silêncio de {b - a:.1f}s em {a:.1f}s (máximo {silencio_max}s)")
    if retranscricao:
        pal = [comum.normaliza(w["word"]) for w in comum.ler_palavras(retranscricao)]
        ini = [w["start"] for w in comum.ler_palavras(retranscricao)]
        visto, ultimo = {}, -9
        for i in range(len(pal) - 3):
            g = " ".join(pal[i:i + 4])
            if g in visto and ini[i] - ini[visto[g]] < 12:
                if i != ultimo + 1:  # uma linha por repetição, não uma por palavra
                    falhas.append(f"repetição \"{g}…\" em {ini[visto[g]]:.1f}s e de novo em {ini[i]:.1f}s")
                ultimo = i
            visto.setdefault(g, i)
    else:
        avisos.append("sem retranscrição: só os silêncios foram conferidos")
    rel = comum.veredito(falhas, avisos)
    rel["duracao"] = round(comum.duracao(corte), 2)
    return comum.imprime(rel, saida)
