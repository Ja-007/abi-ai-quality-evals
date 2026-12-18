# Bitácora de uso de IA — Abi AI Quality Evals (`agent-v2.3`)

## 1. Herramientas y modelos

| Herramienta | Modelo y versión | Modo de uso | Para qué la usaste |
| :--- | :--- | :--- | :--- |
| Gemini | Modo Auto (versión exacta no expuesta en la sesión) | Chat web | Redacción y alineación de `01-estrategia-y-casos.md`, `02-analisis-piloto.md`, `03-llm-as-judge.md`, `README.md`, `main.py`, `llm_judge.py`, `.github/workflows/quality-evals.yml` y revisión de `AI_LOG.md`. |
| No aplica | No aplica | No aplica | No se utilizó otra herramienta de IA adicional en el flujo documentado. |

## 2. Registro de interacciones

Estimación de autocompletado del editor: `[Completar % estimado, p. ej., <10%]`.

| # | Parte | Objetivo | Prompt (texto exacto o enlace) | Contexto que le diste | Qué devolvió | Qué aceptaste, corregiste o descartaste, y por qué | Cómo lo verificaste |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 3.2 | Obtener Markdown crudo con símbolos (`#`, `|`, `` ` ``) | `"no puedo usarlo asi tiene que estar formateado"` (+ captura de vista previa renderizada) | Vista previa renderizada de `03-llm-as-judge.md` | Bloque ```` ```markdown ```` con rúbrica, escala, prompt, JSON y validación humana | Se copió al archivo y se revisó que conservara encabezados, tablas y bloques sin escapar. |
| 2 | 3.2 | Definir el propósito de `llm_judge.py` | `"tenia este archivo vacio para que es llm_judge.py"` | Archivo vacío `llm_judge.py` y existencia de `mock_judge.py` | Explicación de desacoplamiento + *placeholder* con `LLM_API_KEY` por entorno | Se aceptó el rol de adaptador opcional sin API keys en repo; se descartó dejarlo vacío. |
| 3 | 3.4 | Crear workflow de CI | `"si avancemos con  (.github/workflows/quality-evals.yml)."` | Estado de la Parte 3 y necesidad de correr `pytest` + `--fail-on-critical` | YAML de GitHub Actions con `checkout`, `setup-python`, `pytest`, CLI y `upload-artifact` | Se aceptó la estructura y se ajustó el entrypoint a `abi_quality.main` tras detectar que `run_evals` no existía. |
| 4 | 3.3 / Limpieza | Conectar CLI y limpiar carpetas vacías | `"NO TENGO NADA DE ESTO ... ESTAN VACIOS main.py __init__.py ... screenplay/ ... models/"` | Árbol real del repo con `screenplay/` y `models/` vacíos | `main.py` con `argparse`, ajuste del workflow y recomendación de borrar carpetas sin uso | Se descartó dejar carpetas vacías; se eliminaron `screenplay/` y `models/` y se verificó lector sin duplicados. |
| 5 | 2 | Completar análisis del piloto con reporte real | Salida de `reports/eval_report.md` + `"en cuanto a 02-analisis-piloto.md esta vacio"` y posterior requerimiento de Parte 2 | 10 conversaciones (`T01`–`T10`), 40.0% cumplimiento, 6 fallos críticos | Borradores y tabla `BUG-01`–`BUG-07`, métricas SLA y recomendación condicionada | Se aceptaron defectos deterministas; se marcaron `resolved`/`unresolved`/`abandoned` y `R7`/`R9`/`R10` como pendientes de cotejar en JSON. |
| 6 | 1 | Estrategia y tabla de casos de prueba | Requerimiento de Parte 1 (`01-estrategia-y-casos.md`) | Riesgos, alcance, juez LLM, no determinismo, criterios de salida y formato de tabla | Documento con Top 5 riesgos, alcance, criterios y 22 casos (`TC-01`–`TC-22`) | Se revisó cobertura de límites (día 30/31, `$200.000` COP), multi-turno y casos adversariales. |
| 7 | 5 / Meta | Completar bitácora obligatoria | Requerimiento de `AI_LOG.md` (secciones 1 a 5 y declaración) | Borrador previo con inconsistencia de Screenplay y estado real del repo | Bitácora estructurada con trazabilidad, exclusiones y cierre | Se corrigió la referencia a `screenplay/`/`models/` eliminados y se añadieron marcadores para datos no presentes en chat. |

*(Si usaste IA en otras sesiones para las reglas deterministas `R1`–`R8` o `pytest`, agrega sus filas aquí con el prompt textual correspondiente).*

## 3. Mecanismos y flujo de trabajo

Trabajé mediante chat asistido sin ejecución autónoma de comandos ni edición directa de archivos por parte del modelo: yo apliqué los cambios en local, ejecuté Git y corrí las verificaciones. No usé servidores MCP, RAG ni encadenamiento multi-modelo automatizado; me apoyé en plantillas de documentación y en la estructura del repositorio. La ejecución de `pytest`, la corrida del CLI sobre `conversations.json` y la revisión de coherencia entre archivos las hice directamente. Los archivos de respaldo y configuraciones se guardan en `ai-evidence/` (`prompts/`, `configurations/` y `sessions/`).

## 4. Evidencia

- **Respaldos en repositorio:** `ai-evidence/prompts/`, `ai-evidence/configurations/` y `ai-evidence/sessions/` (sin llaves de API, tokens ni datos personales).
- **Historial de Git:** Commits incrementales sin *squash*, prefijados con `[ia]` cuando el contenido provino principalmente de IA.
- **Parámetros del LLM-as-judge (Parte 3):** En el piloto y CI se usa `mock_judge.py` (`mock-judge-v1`, sin proveedor externo ni API keys). Para una ejecución real opcional en `llm_judge.py`, el diseño fija `temperature: 0`, salida JSON estricta y validación de esquema contra `03-llm-as-judge.md`.

## 5. Reflexión

La IA aceleró sobre todo la redacción estructurada de rúbricas, tablas de defectos y plantillas de CI/CD. Su error más claro fue asumir artefactos inexistentes o inconsistentes con el árbol real —como sugerir `abi_quality.application.run_evals` cuando el entrypoint era `main.py`, proponer conservar archivos vacíos de `screenplay/`/`models/` y dejar un primer borrador de `02-analisis-piloto.md` sin el formato `BUG-xx` exigido—. La próxima vez auditaría el árbol y los imports antes de pedir borradores y exigiría desde el primer turno el formato exacto de la rúbrica.

Declaro que esta bitácora refleja todo el uso de IA que hice en la prueba y que puedo explicar y reproducir cualquier parte de mi entrega.