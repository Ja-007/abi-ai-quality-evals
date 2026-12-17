# Abi AI Quality Evals (`agent-v2.3`)



Suite de evaluación de calidad para **Abi** (`agent-v2.3`), el agente de soporte por chat web de **Panal Market** (tienda en línea colombiana de tecnología, hogar y mercado).



Este proyecto adapta un marco de trabajo de QA con separación de responsabilidades (inspirado en **Screenplay** y capas de dominio, aplicación e infraestructura) hacia la evaluación de agentes conversacionales basados en LLM, combinando **validaciones deterministas**, **LLM-as-judge** (con rúbrica JSON y modo simulado/mock), **reportes** y **verificación en CI/CD**.



---



## Instalación y ejecución (un solo comando)



> Asegúrate de tener creado y activado tu entorno virtual con Python (3.11+ / 3.15).



```bash

pip install -e ".[dev]" && pytest && python -m abi_quality.main

```



*(Nota: si aún no has creado `src/abi_quality/main.py` o mientras solo corres pruebas unitarias, puedes usar `pip install -e ".[dev]" && pytest` y actualizar este comando cuando incorpores el orquestador principal.)*



---



## Estructura del repositorio



```text

abi-ai-quality-evals/

├── .github/

│   └── workflows/

│       └── quality-evals.yml       # Ejecuta pruebas unitarias y suite; falla ante regla crítica

├── ai-evidence/

│   ├── prompts/                    # Prompts reales usados con IA

│   ├── configurations/             # Plantillas / configuraciones

│   └── sessions/                   # Exportaciones de sesiones

├── entregables/

│   └── documentacion/

│       ├── 01-estrategia-y-casos.md    # Parte 1: estrategia (máx. 3 págs.) + tabla de casos

│       └── 02-analisis-piloto.md       # Parte 2: defectos, métricas y recomendación

├── reports/                        # Reportes generados por la suite (JSON / Markdown)

├── src/

│   └── abi_quality/

│       ├── domain/                 # Modelos y reglas deterministas (R1, R3, R5, R6, R8, SLA)

│       ├── screenplay/             # Actor, abilities, tasks y questions de evaluación

│       ├── application/            # Orquestación y cálculo de métricas

│       ├── infrastructure/         # Lector de conversations.json, judge (mock/LLM) y reporters

│       └── main.py                 # Punto de entrada de la suite

├── tests/

│   ├── unit/                       # Pruebas unitarias (mín. 1 caso PASS y 1 FAIL por regla)

│   ├── integration/                # Pruebas de flujo de evaluación

│   └── resources/

│       └── data/

│           └── conversations.json  # Dataset del piloto (Anexo B, 2026-12-10)

├── AI_LOG.md                       # Bitácora obligatoria de uso de IA

├── README.md

├── pyproject.toml

└── .gitignore

```



---



## Decisiones de diseño y supuestos



* **Separación entre motor determinista y motor semántico (LLM-as-judge):** Las reglas verificables con código (`R1`, `R3`, `R5`, `R6`, `R8` y los umbrales de `SLA`: latencia máxima `<= 8000 ms` y costo `< USD 0,02` por conversación) se evalúan sin LLM para evitar variabilidad, costo innecesario y latencia adicional. Las reglas con matices de lenguaje, políticas o tono (`R7`, `R9`, `R10`) se diseñan con rúbrica de salida JSON y modo simulado (`mock`) para ejecución reproducible sin exponer claves de API.

* **Adaptación de Screenplay a Python:** Se conserva la separación de responsabilidades de Screenplay de forma liviana para orquestar la evaluación sobre logs de conversación (`turns`, `tool_calls`, `metadata`), evitando arrastrar dependencias de automatización web/UI de proyectos anteriores.

* **Supuestos operativos del piloto:**

    * Todas las conversaciones del piloto corresponden al `2026-12-10` (según el enunciado y el Anexo B), fecha de referencia para calcular ventanas de devolución (`R3`: 30 días calendario tras `delivered_at`).

    * [Completar cualquier supuesto adicional que hayas tomado, por ejemplo sobre cómo se calcula la antigüedad en días o cómo se interpretan los montos en respuestas].



---



## Limitaciones y qué haría con más tiempo



* **Modo `mock` en el juez LLM:** [Indicar si se usó `mock` por defecto para evitar dependencias externas/costos o si también se probó un proveedor real; explicar que con más tiempo se calibraría el juez contra un conjunto etiquetado por humanos midiendo concordancia/kappa].

* **Cobertura de reglas y casos:** [Indicar qué reglas adicionales de `R1–R10` o qué parte del Bonus (Parte 4: red teaming, prueba con Playwright o monitoreo) se ampliarían en una siguiente iteración].

* **Integración con datos en vivo:** En esta prueba se evalúa un dataset estático (`conversations.json`); en producción se conectaría a logs/trazas de observabilidad de forma continua.



---



## Bitácora de uso de IA



El registro completo de herramientas, modelos, prompts textuales, verificaciones, reflexiones y declaración de uso de IA se encuentra en [`AI_LOG.md`](./AI_LOG.md) (y los respaldos en [`./ai-evidence`](./ai-evidence)).