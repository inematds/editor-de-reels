"""Funções comuns do kit: ffmpeg, leitura de transcrição, relatório."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def precisa_ffmpeg():
    for b in ("ffmpeg", "ffprobe"):
        if not shutil.which(b):
            sys.exit(f"falta o {b}. Instale o FFmpeg (https://ffmpeg.org) e rode de novo.")


def rodar(cmd, ok_codes=(0,)):
    """Roda um comando e devolve stderr+stdout (o ffmpeg escreve as medidas no stderr)."""
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode not in ok_codes:
        sys.exit(f"comando falhou ({r.returncode}): {' '.join(map(str, cmd))[:300]}\n{r.stderr[-1500:]}")
    return r.stderr + r.stdout


def duracao(arquivo):
    out = rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=nw=1:nk=1", str(arquivo)])
    return float(out.strip().splitlines()[-1])


def tem_audio(arquivo):
    out = rodar(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                 "stream=index", "-of", "csv=p=0", str(arquivo)])
    return bool(out.strip())


def silencios(arquivo, limiar_db=-35.0, minimo=0.35):
    """Lista de (inicio, fim) dos trechos em silêncio, pela forma de onda."""
    out = rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arquivo), "-vn", "-af",
                 f"silencedetect=noise={limiar_db}dB:d={minimo}", "-f", "null", "-"])
    ini, res = None, []
    for linha in out.splitlines():
        m = re.search(r"silence_start: (-?[\d.]+)", linha)
        if m:
            ini = max(0.0, float(m.group(1)))
        m = re.search(r"silence_end: ([\d.]+)", linha)
        if m and ini is not None:
            res.append((ini, float(m.group(1))))
            ini = None
    if ini is not None:
        res.append((ini, duracao(arquivo)))
    return res


def ilhas_de_voz(arquivo, limiar_db=-35.0, minimo=0.35, folga=0.08):
    """Complemento dos silêncios: onde há voz. As bordas saem do som, não do texto."""
    total = duracao(arquivo)
    sil = silencios(arquivo, limiar_db, minimo)
    ilhas, t = [], 0.0
    for a, b in sil:
        if a - t > 0.05:
            ilhas.append((t, a))
        t = b
    if total - t > 0.05:
        ilhas.append((t, total))
    return [(max(0.0, a - folga), min(total, b + folga)) for a, b in ilhas], total


def ler_palavras(caminho):
    """Aceita: lista plana [{word,start,end}], {"words": [...]}, ou {"segments": [{"words": [...]}]}."""
    d = json.loads(Path(caminho).read_text(encoding="utf-8"))
    if isinstance(d, dict) and "words" in d:
        d = d["words"]
    elif isinstance(d, dict) and "segments" in d:
        d = [w for s in d["segments"] for w in s.get("words", [])]
    out = []
    for w in d:
        txt = (w.get("word") or w.get("text") or "").strip()
        if txt:
            out.append({"word": txt, "start": float(w["start"]), "end": float(w["end"])})
    return out


def normaliza(txt):
    txt = txt.lower()
    txt = re.sub(r"[^\wáéíóúâêôãõçàüñ ]+", " ", txt)
    return re.sub(r"\s+", " ", txt).strip()


def veredito(falhas, avisos=()):
    return {"veredito": "REPROVADO" if falhas else "APROVADO",
            "falhas": list(falhas), "avisos": list(avisos)}


def imprime(rel, saida=None):
    txt = json.dumps(rel, ensure_ascii=False, indent=2)
    if saida:
        Path(saida).parent.mkdir(parents=True, exist_ok=True)
        Path(saida).write_text(txt + "\n", encoding="utf-8")
    print(f"\n== {rel.get('veredito', 'OK')} ==")
    for f in rel.get("falhas", []):
        print("  ERRO :", f)
    for a in rel.get("avisos", []):
        print("  aviso:", a)
    for k, v in rel.items():
        if k not in ("veredito", "falhas", "avisos") and not isinstance(v, (list, dict)):
            print(f"  {k}: {v}")
    if saida:
        print(f"  relatório: {saida}")
    return 1 if rel.get("veredito") == "REPROVADO" else 0


def fonte_padrao():
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/Library/Fonts/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if Path(f).exists():
            return f
    return None
