# drtapia-audio — Generador de Contenido y Audio Base

Repositorio público modular enfocado en la **Capa 1 (Generación de Contenido)**: convierte un tema, artículo o borrador en escaletas editoriales, guiones base estructurados, cápsulas cortas, preguntas clave y metadatos para YouTube/Podcast.

> Se conserva `hostess.py` y el directorio `samples/` originales sin alteraciones.

## Formatos disponibles (`plantillas_contenido.json`)

1. `podcast_episodio` — Episodio completo de podcast (gancho, contexto, 3 bloques centrales, veracidad y cierre).
2. `historia_real` — Crónica o historia humana en 5 actos.
3. `clase_docente` — Cápsula o clase académica estructurada por objetivos y prevención de errores.
4. `capsula_60s` — Guion breve de 45–60 segundos para formato corto.
5. `ensayo_profundo` — Tesis, antítesis, evidencia, implicaciones humanas y epílogo.
6. `guion_debate` — Contraste técnico entre postura comercial y evidencia clínica.

## Uso rápido (Python stdlib, sin dependencias externas)

```bash
# Listar formatos disponibles
python3 generador_contenido.py --listar

# Generar paquete completo desde un tema
python3 generador_contenido.py \
  --titulo "La decisión antes de operar" \
  --tema "Explicación transparente sobre límites anatómicos, riesgos reales y cuándo conviene esperar." \
  --formato historia_real \
  --salida ./salida/decision-antes-de-operar
```

Salidas generadas:
- `tema.json`
- `escaleta.md`
- `guion_base.txt` *(listo para alimentar al motor de narrativa)*
- `capsulas_redes.md`
- `preguntas_clave.md`
- `metadatos_youtube.txt`

## Pruebas unitarias

```bash
python3 -m unittest discover -s tests -v
```
