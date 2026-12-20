"""Testes com mídia sintética gerada pelo ffmpeg (nada baixado, nada de IA). Rodar: python3 -m unittest -v"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from kit import corte, look, regras, revisao, ritmo, som
from kit import comum

AQUI = Path(__file__).resolve().parent.parent


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def j(self, nome, obj):
        p = self.tmp / nome
        p.write_text(json.dumps(obj, ensure_ascii=False))
        return p


class TestCorte(Base):
    def bruto(self):
        # 3 "falas" (tom) separadas por silêncio: 0-2 s, 3-4 s (começo falso), 5.5-8 s
        b = self.tmp / "bruto.mp4"
        expr = "0.5*sin(2*PI*220*t)*(between(t,0,2)+between(t,3,4)+between(t,5.5,8))"
        ff("-f", "lavfi", "-i", "color=c=gray:s=320x568:r=30:d=9", "-f", "lavfi", "-i",
           f"aevalsrc='{expr}':s=48000:d=9", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-c:a", "aac", str(b))
        pal = [{"word": w, "start": s, "end": s + 0.4} for w, s in
               [("Oi", 0.2), ("pessoal", 0.8), ("Hoje", 3.1), ("eu", 3.5),
                ("Hoje", 5.6), ("eu", 6.0), ("vou", 6.4), ("mostrar", 6.9)]]
        return b, self.j("palavras.json", pal)

    def test_propor_aplicar_conferir(self):
        b, pal = self.bruto()
        prop = self.tmp / "proposta.json"
        corte.propor(b, pal, prop)
        p = json.loads(prop.read_text())
        self.assertEqual(p["ilhas"], 3)
        tirado = [it for it in p["itens"] if not it["fica"]]
        self.assertEqual(len(tirado), 1)
        self.assertIn("fica a última", tirado[0]["motivo"])
        out = self.tmp / "corte.mp4"
        corte.aplicar(prop, out)
        self.assertLess(comum.duracao(out), 5.5)
        with self.assertRaises(SystemExit):  # corte travado
            corte.aplicar(prop, out)
        self.assertEqual(corte.conferir(out, silencio_max=0.7), 0)
        self.assertEqual(corte.conferir(b, silencio_max=0.7), 1)

    def test_repeticao_na_retranscricao(self):
        _, _ = self.bruto()
        pal = [{"word": w, "start": i * 0.3, "end": i * 0.3 + 0.2}
               for i, w in enumerate("hoje eu vou mostrar hoje eu vou mostrar o kit".split())]
        out = self.tmp / "c.mp4"
        ff("-f", "lavfi", "-i", "aevalsrc='0.5*sin(2*PI*220*t)':s=48000:d=3", str(out))
        self.assertEqual(corte.conferir(out, self.j("r.json", pal)), 1)


class TestRitmo(Base):
    def test_reprova_e_aprova(self):
        self.assertEqual(ritmo.conferir(AQUI / "exemplo/mapa-ritmo-v1.json"), 1)
        self.assertEqual(ritmo.conferir(AQUI / "exemplo/mapa-ritmo.json"), 0)

    def test_sem_por_que(self):
        m = self.j("m.json", {"duracao": 60, "trechos": [
            {"desde": 10, "ate": 13, "frase": "x", "capa": "grafico", "por_que": ""}]})
        self.assertEqual(ritmo.conferir(m), 1)


class TestLook(Base):
    def test_exemplos(self):
        est = AQUI / "modelos/estilo.md"
        self.assertEqual(look.conferir(est, [AQUI / "exemplo/graficos-v1"]), 1)
        self.assertEqual(look.conferir(est, [AQUI / "exemplo/graficos"]), 0)

    def test_variante_nao_reprova(self):
        css = self.tmp / "a.css"
        css.write_text(".x{color:#FACD18;font-family:Sora;font-size:60px}")
        self.assertEqual(look.conferir(AQUI / "modelos/estilo.md", [css]), 0)


class TestSomERevisao(Base):
    def video(self, nome, d=6, cor="gray", vol=0.05):
        v = self.tmp / nome
        ff("-f", "lavfi", "-i", f"testsrc2=s=320x568:r=30:d={d}", "-f", "lavfi", "-i",
           f"aevalsrc='{vol}*sin(2*PI*300*t)':s=48000:d={d}", "-shortest", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-c:a", "aac", str(v))
        return v

    def test_paleta_mix_master(self):
        pal = self.tmp / "sfx"
        som.paleta(pal)
        self.assertEqual(len(list(pal.glob("*.wav"))), 8)
        v = self.video("v.mp4")
        mix = self.tmp / "mix.mp4"
        som.mixar(v, self.j("e.json", [{"tipo": "pop", "em": 1.0}, {"tipo": "ding", "em": 3.0}]), pal, mix)
        mus = self.tmp / "musica.wav"
        ff("-f", "lavfi", "-i", "aevalsrc='0.3*sin(2*PI*440*t)':s=48000:d=2", str(mus))
        mixm = self.tmp / "mixm.mp4"  # música com ducking (em loop até o fim do vídeo)
        som.mixar(v, self.j("e2.json", [{"tipo": "pop", "em": 1.0}]), pal, mixm, musica=mus)
        self.assertAlmostEqual(comum.duracao(mixm), comum.duracao(v), delta=0.1)
        fim = self.tmp / "fim.mp4"
        self.assertEqual(som.master(mix, fim), 0)
        i, p = som.medir(fim)
        self.assertAlmostEqual(i, -14, delta=0.6)

    def test_folhas_parado_patch(self):
        v = self.video("v.mp4", d=6)
        revisao.folhas(v, self.tmp / "f")
        self.assertEqual(len(list((self.tmp / "f").glob("*.jpg"))), 2)  # 60 quadros / 30
        congelado = self.tmp / "parado.mp4"
        ff("-f", "lavfi", "-i", "color=c=gray:s=320x568:r=30:d=6", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           str(congelado))
        self.assertEqual(revisao.parado(video=congelado), 1)
        trecho = self.tmp / "t.mp4"
        ff("-f", "lavfi", "-i", "color=c=red:s=320x568:r=30:d=1", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           str(trecho))
        out = self.tmp / "p.mp4"
        self.assertEqual(revisao.patch(v, trecho, 2.0, out), 0)
        self.assertAlmostEqual(comum.duracao(out), comum.duracao(v), delta=0.05)


class TestRegras(Base):
    def test_nota_reescreve(self):
        regras.iniciar(self.tmp)
        regras.nota(self.tmp, "Gráficos", "o título cobriu meu rosto", "Os títulos nunca tapam meu rosto.")
        regras.nota(self.tmp, "Gráficos", "de novo cobriu os olhos",
                    "Nenhum texto toca o meu rosto, cabelo incluído, com margem; se não cabe, divide em duas linhas.",
                    regra_id="R1")
        txt = (self.tmp / "regras/regras.md").read_text()
        self.assertEqual(txt.count("[R1]"), 1)
        self.assertIn("cabelo incluído", txt)
        self.assertEqual((self.tmp / "regras/notas.md").read_text().count("| R1 ("), 2)

    def test_portao(self):
        self.assertEqual(regras.portao(self.tmp, "exigir", "ritmo"), 1)
        with self.assertRaises(SystemExit):
            regras.portao(self.tmp, "aprovar", "look")
        regras.portao(self.tmp, "aprovar", "corte")
        self.assertEqual(regras.portao(self.tmp, "exigir", "ritmo"), 0)


if __name__ == "__main__":
    unittest.main()
