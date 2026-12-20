"""editor-de-reels: os 6 trabalhos do editor, cada um com um medidor que aprova ou reprova com números.

  python3 -m kit corte propor  <bruto.mp4> <palavras.json> <proposta.json>
  python3 -m kit corte aplicar <proposta.json> <corte.mp4> [--refazer]
  python3 -m kit corte conferir <corte.mp4> [--retranscricao palavras-corte.json]
  python3 -m kit ritmo <mapa-ritmo.json>
  python3 -m kit look <estilo.md> <pasta-ou-arquivos-dos-graficos...>
  python3 -m kit som paleta <pasta>
  python3 -m kit som mixar <video.mp4> <eventos.json> <pasta-paleta> <saida.mp4> [--musica m.mp3]
  python3 -m kit som master <entrada.mp4> <final.mp4>
  python3 -m kit revisao folhas <video.mp4> <pasta> [--de 2.8 --ate 7]
  python3 -m kit revisao parado [--video v.mp4] [--mapa mapa-ritmo.json]
  python3 -m kit revisao patch <base.mp4> <trecho.mp4> <inicio_s> <saida.mp4>
  python3 -m kit regras iniciar|conferir <pasta-dos-videos>
  python3 -m kit regras nota <pasta> <Seção> "<sua nota>" "<regra reescrita>" [--regra R3] [--video x]
  python3 -m kit portao <pasta> [ver|aprovar|exigir] [fase]
"""
import argparse
import sys

from . import corte, look, regras, revisao, ritmo, som


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m kit", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("corte").add_subparsers(dest="acao", required=True)
    x = c.add_parser("propor"); x.add_argument("bruto"); x.add_argument("palavras"); x.add_argument("saida")
    x.add_argument("--limiar-db", type=float, default=-35.0); x.add_argument("--minimo", type=float, default=0.6)
    x.add_argument("--parecido", type=float, default=0.72)
    x = c.add_parser("aplicar"); x.add_argument("proposta"); x.add_argument("saida")
    x.add_argument("--refazer", action="store_true")
    x = c.add_parser("conferir"); x.add_argument("corte"); x.add_argument("--retranscricao")
    x.add_argument("--relatorio"); x.add_argument("--silencio-max", type=float, default=0.7)

    x = sub.add_parser("ritmo"); x.add_argument("mapa"); x.add_argument("--relatorio")
    x = sub.add_parser("look"); x.add_argument("estilo"); x.add_argument("arquivos", nargs="+")
    x.add_argument("--relatorio")

    s = sub.add_parser("som").add_subparsers(dest="acao", required=True)
    x = s.add_parser("paleta"); x.add_argument("pasta")
    x = s.add_parser("mixar"); x.add_argument("video"); x.add_argument("eventos"); x.add_argument("paleta")
    x.add_argument("saida"); x.add_argument("--musica"); x.add_argument("--musica-db", type=float, default=-24.0)
    x = s.add_parser("master"); x.add_argument("entrada"); x.add_argument("saida"); x.add_argument("--relatorio")

    r = sub.add_parser("revisao").add_subparsers(dest="acao", required=True)
    x = r.add_parser("folhas"); x.add_argument("video"); x.add_argument("pasta")
    x.add_argument("--de", type=float); x.add_argument("--ate", type=float)
    x = r.add_parser("parado"); x.add_argument("--video"); x.add_argument("--mapa"); x.add_argument("--relatorio")
    x = r.add_parser("patch"); x.add_argument("base"); x.add_argument("trecho"); x.add_argument("em")
    x.add_argument("saida")

    g = sub.add_parser("regras").add_subparsers(dest="acao", required=True)
    g.add_parser("iniciar").add_argument("pasta")
    g.add_parser("conferir").add_argument("pasta")
    x = g.add_parser("nota"); x.add_argument("pasta"); x.add_argument("secao"); x.add_argument("nota")
    x.add_argument("regra_nova"); x.add_argument("--regra"); x.add_argument("--video", default="-")

    x = sub.add_parser("portao"); x.add_argument("pasta"); x.add_argument("acao", nargs="?", default="ver")
    x.add_argument("fase", nargs="?")

    a = ap.parse_args(argv)
    if a.cmd == "corte":
        if a.acao == "propor":
            return corte.propor(a.bruto, a.palavras, a.saida, a.limiar_db, a.minimo, a.parecido)
        if a.acao == "aplicar":
            return corte.aplicar(a.proposta, a.saida, a.refazer)
        return corte.conferir(a.corte, a.retranscricao, a.relatorio, a.silencio_max)
    if a.cmd == "ritmo":
        return ritmo.conferir(a.mapa, a.relatorio)
    if a.cmd == "look":
        return look.conferir(a.estilo, a.arquivos, a.relatorio)
    if a.cmd == "som":
        if a.acao == "paleta":
            return som.paleta(a.pasta)
        if a.acao == "mixar":
            return som.mixar(a.video, a.eventos, a.paleta, a.saida, a.musica, a.musica_db)
        return som.master(a.entrada, a.saida, relatorio=a.relatorio)
    if a.cmd == "revisao":
        if a.acao == "folhas":
            return revisao.folhas(a.video, a.pasta, de=a.de, ate=a.ate)
        if a.acao == "parado":
            return revisao.parado(a.video, a.mapa, a.relatorio)
        return revisao.patch(a.base, a.trecho, a.em, a.saida)
    if a.cmd == "regras":
        if a.acao == "iniciar":
            return regras.iniciar(a.pasta)
        if a.acao == "conferir":
            return regras.conferir(a.pasta)
        return regras.nota(a.pasta, a.secao, a.nota, a.regra_nova, a.video, a.regra)
    if a.cmd == "portao":
        return regras.portao(a.pasta, a.acao, a.fase)


if __name__ == "__main__":
    sys.exit(main())
