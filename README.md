# Abi AI Quality Evals (`agent-v2.3`)

Suite de evaluación de calidad para **Abi** (`agent-v2.3`), el agente de soporte por chat web de **Panal Market** (tienda en línea colombiana de tecnología, hogar y mercado).

Este proyecto adapta una arquitectura por capas (**dominio**, **aplicación** e **infraestructura**) hacia la evaluación de agentes conversacionales basados en LLM, combinando **validaciones deterministas**, **LLM-as-judge** (con rúbrica JSON, modo simulado `mock` y adaptador reservado para proveedor real), **reportes** y **verificación en CI/CD** mediante GitHub Actions.

---

## Instalación y ejecución

> Asegúrate de tener creado y activado tu entorno virtual con Python (3.11+ / 3.14+).

```bash
pip install -e ".[dev]" && python -m pytest && python -m abi_quality.main --input tests/resources/data/conversations.json --output-dir reports --fail-on-critical
```

Para ejecutar solo la suite de pruebas (24 pruebas unitarias y de integración):

```bash
python -m pytest -v
```

---

## Estructura del repositorio

```text
abi-ai-quality-evals/
├── .github/
│   └── workflows/
│       └── quality-evals.yml          # Ejecuta pytest y la suite con --fail-on-critical
├── ai-evidence/
│   ├── prompts/                       # Prompts reales usados con IA
│   ├── configurations/                # Plantillas / configuraciones
│   └── sessions/                      # Exportaciones de sesiones
├── entregables/
│   └── documentacion/
│       ├── 01-estrategia-y-casos.md   # Parte 1: estrategia y tabla de casos
│       ├── 02-analisis-piloto.md      # Parte 2: defectos, métricas y recomendación
│       └── 03-llm-as-judge.md         # Parte 3.2: diseño LLM-as-judge (R7, R9, R10)
├── reports/                           # Reportes generados por la suite (JSON / Markdown)
├── src/
│   └── abi_quality/
│       ├── application/
│       │   ├── orchestrators/
│       │   │   └── evaluation_orchestrator.py
│       │   └── services/
│       │       └── metrics_service.py
│       ├── domain/
│       │   └── rules/                 # R1, R3, R5, R6, R8 y SLA
│       ├── infrastructure/
│       │   ├── judge/
│       │   │   ├── llm_judge.py       # Placeholder para integración opcional con LLM
│       │   │   └── mock_judge.py      # Juez simulado determinista (sin API keys)
│       │   ├── readers/
│       │   │   └── json_conversation_reader.py
│       │   └── reporters/
│       │       ├── json_reporter.py
│       │       └── markdown_reporter.py
│       └── main.py                    # Punto de entrada CLI de la suite
├── tests/
│   ├── unit/                          # Pruebas unitarias por regla y lector JSON
│   ├── integration/                   # Pruebas de flujo de evaluación y reportes
│   └── resources/
│       └── data/
│           └── conversations.json     # Dataset del piloto (T01–T10, 2026-12-10)
├── AI_LOG.md                          # Bitácora obligatoria de uso de IA
├── README.md
├── pyproject.toml
└── .gitignore
```

---

## Decisiones de diseño y supuestos

- **Separación entre motor determinista y motor semántico (LLM-as-judge):** Las reglas verificables con código (`R1`, `R3`, `R5`, `R6`, `R8` y los umbrales de `SLA`: latencia máxima `<= 8000 ms` y costo `< USD 0,02` por conversación) se evalúan sin LLM para evitar variabilidad, costo y latencia adicional. Las reglas con matices de lenguaje, políticas o tono (`R7`, `R9`, `R10`) se especifican en `03-llm-as-judge.md` con salida JSON y modo `mock` reproducible.
- **Limpieza arquitectónica:** Se omitieron capas sin uso efectivo en el piloto (como `screenplay/` y `models/` vacíos) para mantener el repositorio enfocado en componentes ejecutables y verificados.
- **Supuestos operativos del piloto:**
  - Fecha de referencia `2026-12-10` para calcular ventanas de devolución (`R3`: 30 días calendario tras `delivered_at`).
  - Los montos reportados por herramientas se contrastan con los montos mencionados en las respuestas del agente (`R8`), y las exclusiones geográficas de `search_kb` se validan contra contradicciones explícitas.

---

## Limitaciones y qué haría con más tiempo

- **Modo `mock` en el juez LLM:** Por defecto se usa `mock_judge.py` para evitar dependencias externas, costos y exposición de credenciales en CI; `llm_judge.py` queda como adaptador reservado. Con más tiempo, calibraría un juez real contra un *golden set* etiquetado por humanos midiendo acuerdo (Kappa de Cohen) y *recall* en reglas críticas.
- **Cobertura de reglas y casos:** Ampliaría el dataset más allá de `T01–T10` con casos borde adicionales y evaluaría escenarios de red teaming o monitoreo continuo.
- **Integración con datos en vivo:** En esta entrega se evalúa el dataset estático `conversations.json`; en producción se conectaría a trazas y logs en tiempo real.

---

## Bitácora de uso de IA

El registro completo de herramientas, modelos, prompts textuales, verificaciones, reflexiones y declaración de uso de IA se encuentra en [`AI_LOG.md`](./AI_LOG.md) (y los respaldos en [`./ai-evidence`](./ai-evidence)).