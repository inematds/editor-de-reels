"""Trabalho 6 — revisar como um editor.

folhas:  10 quadros por segundo, 30 por folha, com o tempo escrito em cada quadro.
         O agente lê TODAS antes de te mostrar o vídeo. Dá para pedir só uma zona (--de/--ate).
parado:  nada parado mais de 4 s. Pelo mapa de ritmo (algo precisa acontecer na tela a cada
         <= 4 s; legenda não conta) e pelo vídeo (tela congelada, tela preta, flash).
         ERRO bloqueia a entrega; aviso só pede para olhar a folha daquele trecho.
patch:   conserta um trecho curto sem renderizar tudo: cola a janela nova sobre o vídeo com
         fundido de 0,2 s em cada borda, áudio original intocado, duração idêntica.
"""
import json
import math
import re
from pathlib import Path

from . import comum


def folhas(video, pasta, fps=10, colunas=6, linhas=5, de=None, ate=None, largura=270):
    comum.precisa_ffmpeg()
    p = Path(pasta)
    p.mkdir(parents=True, exist_ok=True)
    fonte = comum.fonte_padrao()
    desenha = ""
    if fonte:
        desenha = (f",drawtext=fontfile='{fonte}':text='%{{pts\\:hms}}':x=6:y=6:fontsize=22:"
                   "fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=4")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    if de is not None:
        cmd += ["-ss", str(de)]
    cmd += ["-i", str(video)]
    if ate is not None:
        cmd += ["-t", str(float(ate) - float(de or 0))]
    # setpts devolve o tempo real do vídeo ao carimbo quando a folha é de uma zona
    desloc = f",setpts=PTS+{float(de)}/TB" if de else ""
    cmd += ["-vf", f"fps={fps}{desloc},scale={largura}:-2{desenha},tile={colunas}x{linhas}:padding=4:color=0x0c0c10",
            "-q:v", "4", str(p / "folha-%03d.jpg")]
    comum.rodar(cmd)
    n = len(list(p.glob("folha-*.jpg")))
    total = (float(ate) if ate else comum.duracao(video)) - float(de or 0)
    print(f"{n} folhas ({math.ceil(total * fps)} quadros, {colunas * linhas} por folha) em {p}/")
    return 0


def _tempos(out, chave):
    return [float(x) for x in re.findall(chave + r":\s*([\d.]+)", out)]


def parado(video=None, mapa=None, saida=None, maximo=4.0):
    falhas, avisos = [], []
    if mapa:
        m = json.loads(Path(mapa).read_text(encoding="utf-8"))
        dur = float(m["duracao"])
        marcos = sorted({0.0, dur, *[float(x["desde"]) for x in m.get("trechos", [])],
                         *[float(x["ate"]) for x in m.get("trechos", [])],
                         *[float(t) for t in m.get("movimentos", [])]})
        # dentro de um gráfico longo, a animação dele conta como movimento a cada 'maximo' s
        for a, b in zip(marcos, marcos[1:]):
            dentro = any(float(x["desde"]) <= a and b <= float(x["ate"]) and x.get("capa") != "detalhe"
                         for x in m.get("trechos", []))
            if b - a > maximo and not dentro:
                falhas.append(f"{a:.1f}s -> {b:.1f}s: {b - a:.1f}s sem nada acontecer na tela "
                              f"(máx. {maximo}s; legenda não conta) -> ponha um zoom, um rótulo ou um movimento")
    if video:
        comum.precisa_ffmpeg()
        out = comum.rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-an", "-vf",
                           f"freezedetect=n=0.003:d={maximo},blackdetect=d=0.4:pix_th=0.08", "-f", "null", "-"])
        ini, fim = _tempos(out, "freeze_start"), _tempos(out, "freeze_end")
        total = comum.duracao(video)
        for k, a in enumerate(ini):
            b = fim[k] if k < len(fim) else total  # congelado até o fim: o ffmpeg não escreve o freeze_end
            falhas.append(f"tela congelada {b - a:.1f}s, de {a:.1f}s a {b:.1f}s")
        for a, b in zip(_tempos(out, "black_start"), _tempos(out, "black_end")):
            falhas.append(f"tela preta de {a:.2f}s a {b:.2f}s")
        out = comum.rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-an", "-vf",
                           "scale=160:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                           "-f", "null", "-"])
        ts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", out)]
        ys = [float(x) for x in re.findall(r"YAVG=([\d.]+)", out)]
        for i in range(1, len(ys) - 1):
            if ys[i] - ys[i - 1] > 60 and ys[i] - ys[i + 1] > 60:
                avisos.append(f"flash em {ts[i]:.2f}s (brilho {ys[i - 1]:.0f} -> {ys[i]:.0f}): é de propósito? "
                              "confira o quadro em tamanho cheio e o código")
    if not video and not mapa:
        raise SystemExit("passe o vídeo, o mapa de ritmo, ou os dois")
    rel = comum.veredito(falhas, avisos)
    return comum.imprime(rel, saida)


def patch(base, trecho, em, saida, fundido=0.2):
    comum.precisa_ffmpeg()
    em = float(em)
    d = comum.duracao(trecho)
    if d >= 10:
        raise SystemExit(f"o trecho tem {d:.1f}s: patch é para menos de 10 s; acima disso, renderize inteiro")
    fim = em + d
    filtro = (f"[1:v]format=yuva420p,setpts=PTS-STARTPTS+{em}/TB,"
              f"fade=t=in:st={em}:d={fundido}:alpha=1,fade=t=out:st={fim - fundido:.3f}:d={fundido}:alpha=1[p];"
              "[0:v][p]overlay=eof_action=pass:format=auto[v]")
    comum.rodar(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(base), "-i", str(trecho),
                 "-filter_complex", filtro, "-map", "[v]", "-map", "0:a?", "-c:a", "copy",
                 "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", str(saida)])
    d0, d1 = comum.duracao(base), comum.duracao(saida)
    falhas = [] if abs(d0 - d1) < 0.05 else [f"duração mudou: {d0:.3f}s -> {d1:.3f}s"]
    rel = comum.veredito(falhas)
    rel.update({"janela": f"{em:.2f}s a {fim:.2f}s", "fundido": fundido, "duracao_antes": round(d0, 3),
                "duracao_depois": round(d1, 3), "audio": "original, sem mexer",
                "proximo_passo": f"folha do depois: python3 -m kit revisao folhas {saida} <pasta> --de {max(0, em - 1):.1f} --ate {fim + 1:.1f}"})
    return comum.imprime(rel)
