#!/usr/bin/env python3
"""Generador de contenido estructurado multi-formato (drtapia-audio).

Módulo público libre de datos sensibles: transforma un tema, anécdota o borrador
en escaletas, guiones base, cápsulas sociales, preguntas clave y metadatos YouTube.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
RUTA_PLANTILLAS = BASE_DIR / "plantillas_contenido.json"


def cargar_plantillas(ruta: Path | str | None = None) -> dict[str, dict[str, Any]]:
    """Carga las 6 plantillas editoriales desde plantillas_contenido.json."""
    destino = Path(ruta) if ruta else RUTA_PLANTILLAS
    datos = json.loads(destino.read_text(encoding="utf-8"))
    if not isinstance(datos, dict) or not datos:
        raise ValueError(f"Plantillas inválidas o vacías en {destino}")
    return datos


def crear_slug(texto: str) -> str:
    """Convierte un título en un identificador ASCII seguro para carpetas y archivos."""
    norm = unicodedata.normalize("NFKD", texto or "contenido")
    ascii_txt = norm.encode("ascii", "ignore").decode("ascii").lower()
    limpio = re.sub(r"[^a-z0-9]+", "-", ascii_txt).strip("-")
    return limpio[:64] or "contenido-audio"


def limpiar_fuente_texto(texto_crudo: str) -> str:
    """Normaliza texto plano, Markdown o HTML ligero para extracción de puntos."""
    txt = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", texto_crudo, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = html.unescape(txt)
    txt = re.sub(r"^#{1,6}\s+", "", txt, flags=re.MULTILINE)
    txt = re.sub(r"[*_`]+", "", txt)
    txt = re.sub(r"\r\n?", "\n", txt)
    txt = re.sub(r"[ \t]+", " ", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt.strip()


def extraer_puntos_clave(texto: str, maximo: int = 8) -> list[str]:
    """Extrae oraciones o ideas útiles del texto fuente."""
    limpio = limpiar_fuente_texto(texto)
    candidatos: list[str] = []
    for linea in limpio.splitlines():
        l = linea.strip(" -•*\t")
        if len(l) < 18:
            continue
        for parte in re.split(r"(?<=[.!?])\s+", l):
            p = parte.strip()
            if len(p) >= 18 and p not in candidatos:
                candidatos.append(p)
            if len(candidatos) >= maximo:
                return candidatos
    if not candidatos and limpio:
        candidatos.append(limpio)
    return candidatos


def _texto_para_bloque(puntos: list[str], indice: int, objetivo: str, titulo: str, idioma: str) -> str:
    if puntos:
        punto = puntos[indice % len(puntos)]
    else:
        punto = f"Desarrollo sobre {titulo}."
    if idioma == "en":
        return f"{punto} Focus: {objetivo}"
    return f"{punto} Enfoque editorial: {objetivo}"


def generar_paquete_contenido(
    titulo: str,
    tema: str = "",
    archivo: str | Path | None = None,
    formato: str = "historia_real",
    audiencia: str = "",
    idioma: str = "es",
    ruta_plantillas: Path | str | None = None,
) -> dict[str, Any]:
    """Construye la estructura completa de contenido sin depender de rutas externas."""
    plantillas = cargar_plantillas(ruta_plantillas)
    if formato not in plantillas:
        disponibles = ", ".join(sorted(plantillas.keys()))
        raise KeyError(f"Formato desconocido '{formato}'. Disponibles: {disponibles}")

    plantilla = plantillas[formato]
    texto_archivo = ""
    if archivo:
        ruta_in = Path(archivo).expanduser()
        texto_archivo = ruta_in.read_text(encoding="utf-8")

    fuente_unida = "\n\n".join(x for x in (tema.strip(), texto_archivo.strip()) if x)
    if not fuente_unida:
        raise ValueError("Debe proporcionar --tema o --archivo con contenido.")

    titulo_final = (titulo or "").strip()
    if not titulo_final:
        primera = extraer_puntos_clave(fuente_unida, maximo=1)
        titulo_final = (primera[0][:80].rstrip(".!? ") if primera else "Guion de Audio")

    slug = crear_slug(titulo_final)
    puntos = extraer_puntos_clave(fuente_unida, maximo=10)
    audiencia_final = audiencia or plantilla.get("audiencia", "publico_general")

    bloques_generados: list[dict[str, str]] = []
    for idx, b in enumerate(plantilla["bloques"]):
        desarrollo = _texto_para_bloque(
            puntos=puntos,
            indice=idx,
            objetivo=b["objetivo"],
            titulo=titulo_final,
            idioma=idioma,
        )
        bloques_generados.append({
            "id": b["id"],
            "titulo": b["titulo"],
            "objetivo": b["objetivo"],
            "contenido": desarrollo,
        })

    meta = {
        "titulo": titulo_final,
        "slug": slug,
        "fecha": date.today().isoformat(),
        "formato": formato,
        "formato_nombre": plantilla["nombre"],
        "audiencia": audiencia_final,
        "idioma": idioma,
        "duracion_objetivo": plantilla["duracion_objetivo"],
        "estilo_narrativo_sugerido": plantilla["estilo_narrativo_sugerido"],
        "tono_voz_sugerido": plantilla["tono_voz_sugerido"],
        "puntos_clave": puntos,
        "bloques": bloques_generados,
    }
    return meta


def escribir_entregables(meta: dict[str, Any], carpeta_salida: Path | str) -> list[str]:
    """Escribe los 6 archivos de salida en carpeta_salida y devuelve sus rutas."""
    out = Path(carpeta_salida).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    f_tema = out / "tema.json"
    f_tema.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. Escaleta editorial
    lineas_esc = [
        f"# Escaleta: {meta['titulo']}",
        "",
        f"- **Formato:** {meta['formato_nombre']} (`{meta['formato']}`)",
        f"- **Audiencia:** `{meta['audiencia']}` | **Idioma:** `{meta['idioma']}`",
        f"- **Duración objetivo:** {meta['duracion_objetivo']}",
        f"- **Estilo narrativo sugerido:** `{meta['estilo_narrativo_sugerido']}`",
        f"- **Tono vocal sugerido:** `{meta['tono_voz_sugerido']}`",
        "",
        "## Bloques de estructura",
        "",
    ]
    for i, b in enumerate(meta["bloques"], 1):
        lineas_esc.append(f"### {i}. {b['titulo']}")
        lineas_esc.append(f"- *Objetivo:* {b['objetivo']}")
        lineas_esc.append(f"- *Borrador:* {b['contenido']}")
        lineas_esc.append("")
    f_esc = out / "escaleta.md"
    f_esc.write_text("\n".join(lineas_esc), encoding="utf-8")

    # 3. Guion base (listo para motor_narrativa.py)
    lineas_guion = [f"# {meta['titulo']}", ""]
    for b in meta["bloques"]:
        lineas_guion.append(f"## {b['titulo']}")
        lineas_guion.append(b["contenido"])
        lineas_guion.append("")
    f_guion = out / "guion_base.txt"
    f_guion.write_text("\n".join(lineas_guion), encoding="utf-8")

    # 4. Cápsulas para redes sociales
    puntos = meta["puntos_clave"] or [meta["titulo"]]
    cap_lines = [
        f"# Cápsulas Cortas — {meta['titulo']}",
        "",
        "1. **Gancho reflexivo (15s):**",
        f"   > ¿Qué pasa cuando miramos de frente el punto clave de «{meta['titulo']}»? {puntos[0]}",
        "",
        "2. **Matiz de realidad (30s):**",
        f"   > {puntos[min(1, len(puntos) - 1)]} Sin promesas ni atajos: entender límites cambia la decisión.",
        "",
        "3. **Pregunta directa (15s):**",
        f"   > Antes de decidir sobre {meta['titulo']}, pregunta qué puede cambiar, qué no cambia y qué ocurre si decides esperar.",
        "",
    ]
    f_cap = out / "capsulas_redes.md"
    f_cap.write_text("\n".join(cap_lines), encoding="utf-8")

    # 5. Preguntas clave
    preg_lines = [
        f"# 5 Preguntas Clave — {meta['titulo']}",
        "",
        f"1. ¿Cuál es el problema real o la duda detrás de «{meta['titulo']}»?",
        "2. ¿Qué parte del relato suele exagerarse o simplificarse demasiado?",
        "3. ¿Cuáles son los factores individuales que cambian el resultado o riesgo?",
        "4. ¿En qué momento la mejor decisión es detenerse o elegir la alternativa conservadora?",
        "5. ¿Qué aprendizaje concreto debería llevarse el oyente al terminar el episodio?",
        "",
    ]
    f_preg = out / "preguntas_clave.md"
    f_preg.write_text("\n".join(preg_lines), encoding="utf-8")

    # 6. Metadatos YouTube
    caps_yt = []
    minuto = 0
    for b in meta["bloques"]:
        caps_yt.append(f"{minuto:02d}:00 {b['titulo']}")
        minuto += 1
    yt_txt = "\n".join([
        f"TÍTULO SUGERIDO: {meta['titulo']}",
        f"FORMATO: {meta['formato_nombre']} ({meta['duracion_objetivo']})",
        "",
        "DESCRIPCIÓN:",
        f"Análisis orientativo y narrado sobre «{meta['titulo']}». Contenido educativo con enfoque transparente y sin garantías artificiales.",
        "",
        "CAPÍTULOS:",
        *caps_yt,
        "",
    ])
    f_yt = out / "metadatos_youtube.txt"
    f_yt.write_text(yt_txt, encoding="utf-8")

    return [str(p) for p in (f_tema, f_esc, f_guion, f_cap, f_preg, f_yt)]


def _parsear_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        prog="generador_contenido",
        description="Generador multi-formato de contenido editorial (drtapia-audio).",
    )
    ap.add_argument("--listar", action="store_true", help="Lista las 6 plantillas de formato disponibles.")
    ap.add_argument("--titulo", default="", help="Título principal de la historia o episodio.")
    ap.add_argument("--tema", default="", help="Resumen o texto del tema a desarrollar.")
    ap.add_argument("--archivo", default="", help="Archivo .md/.txt/.html fuente opcional.")
    ap.add_argument("--formato", default="historia_real", help="Formato editorial a generar.")
    ap.add_argument("--audiencia", default="", help="Audiencia objetivo (pacientes, medicos, publico_general).")
    ap.add_argument("--idioma", default="es", choices=("es", "en"), help="Idioma base de salida.")
    ap.add_argument("--salida", default="", help="Carpeta de salida (por defecto ./salida/<slug>).")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parsear_args(argv)
    if args.listar:
        plantillas = cargar_plantillas()
        for pid, p in plantillas.items():
            print(
                f"{pid:<18} | {p['nombre']:<30} | {p['duracion_objetivo']:<14} | "
                f"narrativa={p['estilo_narrativo_sugerido']} | tono={p['tono_voz_sugerido']}"
            )
        return 0

    meta = generar_paquete_contenido(
        titulo=args.titulo,
        tema=args.tema,
        archivo=args.archivo or None,
        formato=args.formato,
        audiencia=args.audiencia,
        idioma=args.idioma,
    )
    destino = Path(args.salida) if args.salida else (BASE_DIR / "salida" / meta["slug"])
    archivos = escribir_entregables(meta, destino)
    print(json.dumps({
        "ok": True,
        "slug": meta["slug"],
        "titulo": meta["titulo"],
        "formato": meta["formato"],
        "estilo_narrativo_sugerido": meta["estilo_narrativo_sugerido"],
        "tono_voz_sugerido": meta["tono_voz_sugerido"],
        "carpeta_salida": str(destino.resolve()),
        "archivos": archivos,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
