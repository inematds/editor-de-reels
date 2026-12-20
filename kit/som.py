"""Trabalho 5 — o som: voz manda, efeitos por baixo, música com ducking e master por último.

paleta: gera 8 efeitos POR CÓDIGO (sem baixar nada, sem direito autoral).
mixar:  põe os efeitos nos segundos de eventos.json (~8 dB abaixo da voz) e, se quiser,
        uma música baixa que abaixa sozinha quando você fala (ducking).
master: volume final -14 LUFS (±0,5) com pico <= -1,5 dBTP; mostra o antes e o depois.
Ordem: vídeo final -> efeitos -> música -> master.
"""
import json
import re
from pathlib import Path

from . import comum

# nome: (duração, expressão do aevalsrc). t = tempo em segundos.
PALETA = {
    "varrida": (0.45, "(random(0)*2-1)*0.5*sin(PI*t/0.45)"),
    "pop": (0.12, "sin(2*PI*(900-3000*t)*t)*exp(-28*t)"),
    "teclado": (0.6, "(random(0)*2-1)*0.6*exp(-60*mod(t,0.075))"),
    "zumbido": (0.3, "0.35*sgn(sin(2*PI*110*t))*exp(-4*t)"),
    "golpe": (0.5, "sin(2*PI*(70-40*t)*t)*exp(-7*t)"),
    "ding": (0.9, "(sin(2*PI*1320*t)+0.5*sin(2*PI*2640*t))*0.5*exp(-5*t)"),
    "subida": (1.2, "0.4*sin(2*PI*(200+900*t)*t)*(t/1.2)"),
    "clique": (0.05, "(random(0)*2-1)*exp(-120*t)"),
}


def paleta(pasta):
    comum.precisa_ffmpeg()
    p = Path(pasta)
    p.mkdir(parents=True, exist_ok=True)
    for nome, (d, expr) in PALETA.items():
        comum.rodar(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                     f"aevalsrc='{expr}':s=48000:d={d}", "-af", "loudnorm=I=-22:TP=-3", "-ar", "48000",
                     str(p / f"{nome}.wav")])
    print(f"paleta: {len(PALETA)} efeitos em {p}/ ({', '.join(PALETA)})")
    return 0


def mixar(video, eventos, paleta_dir, saida, musica=None, musica_db=-24.0, efeitos_db=-8.0):
    """eventos.json: [{"tipo": "pop", "em": 17.2}, ...]"""
    comum.precisa_ffmpeg()
    ev = json.loads(Path(eventos).read_text(encoding="utf-8"))
    entradas = ["-i", str(video)]
    filtros = ["[0:a]asplit=2[voz][vozcmd]" if musica else "[0:a]anull[voz]"]
    rot = ["[voz]"]
    for k, e in enumerate(ev, start=1):
        wav = Path(paleta_dir) / f"{e['tipo']}.wav"
        if not wav.exists():
            raise SystemExit(f"efeito '{e['tipo']}' não existe em {paleta_dir}; rode: python3 -m kit som paleta {paleta_dir}")
        entradas += ["-i", str(wav)]
        ms = int(float(e["em"]) * 1000)
        # a paleta sai a -22 LUFS (~8 dB abaixo de uma voz a -14); efeitos_db ajusta a partir daí
        filtros.append(f"[{k}:a]adelay={ms}|{ms},volume={efeitos_db + 8}dB[e{k}]")
        rot.append(f"[e{k}]")
    if musica:
        m = len(ev) + 1
        entradas += ["-stream_loop", "-1", "-i", str(musica)]
        filtros.append(f"[{m}:a]volume={musica_db}dB[mus]")
        filtros.append("[mus][vozcmd]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[musd]")
        rot.append("[musd]")
    filtros.append("".join(rot) + f"amix=inputs={len(rot)}:normalize=0:duration=first[mix]")
    final = "[mix]"
    comum.rodar(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *entradas,
                 "-filter_complex", ";".join(filtros), "-map", "0:v?", "-map", final,
                 "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(saida)])
    print(f"mix: {saida} ({len(ev)} efeitos{', com música e ducking' if musica else ''})")
    print("próximo: python3 -m kit som master", saida, "<final.mp4>")
    return 0


def medir(arquivo):
    out = comum.rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arquivo), "-vn",
                       "-af", "ebur128=peak=true", "-f", "null", "-"])
    resumo = out[out.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", resumo)
    p = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", resumo)
    return (float(i.group(1)) if i else None, float(p.group(1)) if p and p.group(1) != "-inf" else None)


def master(entrada, saida, alvo=-14.0, pico=-1.5, margem=0.5, relatorio=None):
    comum.precisa_ffmpeg()
    i0, p0 = medir(entrada)
    out = comum.rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", str(entrada), "-vn", "-af",
                       f"loudnorm=I={alvo}:TP={pico - 0.3}:LRA=11:print_format=json", "-f", "null", "-"])
    j = json.loads(out[out.rfind("{"):out.rfind("}") + 1])
    filtro = (f"loudnorm=I={alvo}:TP={pico - 0.3}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}"
              f":measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}"
              ":linear=true,aresample=48000")
    comum.rodar(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(entrada), "-map", "0:v?",
                 "-map", "0:a", "-c:v", "copy", "-af", filtro, "-c:a", "aac", "-b:a", "192k", str(saida)])
    i1, p1 = medir(saida)
    if i1 is not None and abs(i1 - alvo) > margem:
        # 2ª passada: o loudnorm linear não chega ao alvo quando o pico segura; ganho fixo + limitador
        tmp = Path(saida).with_name(Path(saida).stem + ".passo2" + Path(saida).suffix)
        lim = 10 ** ((pico - 0.3) / 20)
        comum.rodar(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(saida), "-map", "0:v?",
                     "-map", "0:a", "-c:v", "copy", "-af",
                     f"volume={alvo - i1:.2f}dB,alimiter=limit={lim:.4f}:level=false,aresample=48000",
                     "-c:a", "aac", "-b:a", "192k", str(tmp)])
        tmp.replace(saida)
        i1, p1 = medir(saida)
    falhas = []
    if i1 is None or abs(i1 - alvo) > margem:
        falhas.append(f"volume {i1} LUFS fora de {alvo} ±{margem}")
    if p1 is not None and p1 > pico:
        falhas.append(f"pico {p1} dBTP acima de {pico}")
    rel = comum.veredito(falhas)
    rel.update({"antes_lufs": i0, "antes_pico": p0, "depois_lufs": i1, "depois_pico": p1, "saida": str(saida)})
    return comum.imprime(rel, relatorio)
