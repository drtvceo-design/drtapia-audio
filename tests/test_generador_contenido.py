"""Pruebas unitarias del generador de contenido (drtapia-audio público)."""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import generador_contenido as gc  # noqa: E402

FORMATOS_ESPERADOS = {
    "podcast_episodio",
    "historia_real",
    "clase_docente",
    "capsula_60s",
    "ensayo_profundo",
    "guion_debate",
}


class TestGeneradorContenido(unittest.TestCase):
    def test_seis_plantillas_completas(self):
        plantillas = gc.cargar_plantillas()
        self.assertEqual(set(plantillas.keys()), FORMATOS_ESPERADOS)
        for fid, cfg in plantillas.items():
            self.assertGreaterEqual(len(cfg["bloques"]), 4, f"Pocos bloques en {fid}")
            self.assertTrue(cfg["estilo_narrativo_sugerido"])
            self.assertTrue(cfg["tono_voz_sugerido"])

    def test_generacion_completa_en_tempdir(self):
        with tempfile.TemporaryDirectory() as tmp:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = gc.main([
                    "--titulo",
                    "Calma bajo presión clínica",
                    "--tema",
                    "Tomar decisiones prudentes exige evaluar riesgos reales y respetar el límite de lo posible. Decir no a tiempo protege al paciente.",
                    "--formato",
                    "historia_real",
                    "--salida",
                    tmp,
                ])
            self.assertEqual(rc, 0)
            res = json.loads(buf.getvalue())
            self.assertTrue(res["ok"])
            self.assertEqual(len(res["archivos"]), 6)
            for nombre in (
                "tema.json",
                "escaleta.md",
                "guion_base.txt",
                "capsulas_redes.md",
                "preguntas_clave.md",
                "metadatos_youtube.txt",
            ):
                p = Path(tmp) / nombre
                self.assertTrue(p.exists(), f"Falta {nombre}")
                self.assertGreater(len(p.read_text(encoding="utf-8").strip()), 20)
            tema = json.loads((Path(tmp) / "tema.json").read_text(encoding="utf-8"))
            self.assertEqual(tema["formato"], "historia_real")

    def test_privacidad_sin_rutas_ni_pesos_personales(self):
        patrones_prohibidos = ("/Users/", ".cache_huella_vocal", "NUREJ", "CUD ")
        yo = Path(__file__).resolve()
        for archivo in ROOT.rglob("*"):
            if ".git" in archivo.parts or "__pycache__" in archivo.parts or not archivo.is_file():
                continue
            if archivo.resolve() == yo:
                continue
            if archivo.suffix in {".py", ".json", ".md", ".txt"}:
                contenido = archivo.read_text(encoding="utf-8", errors="ignore")
                for patron in patrones_prohibidos:
                    self.assertNotIn(patron, contenido, f"Patrón privado '{patron}' en {archivo}")


if __name__ == "__main__":
    unittest.main()
