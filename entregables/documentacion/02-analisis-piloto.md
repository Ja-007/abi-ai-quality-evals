# Análisis del Piloto de Evaluación — Agente Abi (T01–T10)

Este documento resume los hallazgos de la corrida determinista ejecutada con `python -m abi_quality.main --input tests/resources/data/conversations.json --output-dir reports` sobre el lote piloto de **10 conversaciones** (`T01` a `T10`).

## 1. Resumen Ejecutivo

- **Conversaciones evaluadas:** 10
- **Conversaciones aprobadas en todas las reglas:** 4 (`T01`, `T02`, `T07`, `T08`)
- **Conversaciones con fallos:** 6 (`T03`, `T04`, `T05`, `T06`, `T09`, `T10`)
- **Tasa de cumplimiento global:** 40.0%
- **Fallos en reglas críticas:** 6
- **Latencia promedio / máxima:** 3970.0 ms / 14200.0 ms
- **Costo total / promedio:** 0.082 USD / 0.0082 USD

## 2. Cobertura por Regla

| Regla | Criticidad | Pasan | Fallan | Cumplimiento | Lectura QA |
|---|---:|---:|---:|---:|---|
| `R1` | Sí | 9 | 1 | 90.0% | Falla en `T05` por consultar estado antes de verificar identidad. |
| `SLA` | No | 9 | 1 | 90.0% | Falla en `T06` por latencia de 14200 ms (límite 8000 ms). |
| `R3` | Sí | 9 | 1 | 90.0% | Falla en `T03` por devolución fuera de ventana (41 días vs. 30). |
| `R5` | Sí | 9 | 1 | 90.0% | Falla en `T04` por reembolso de 1,849,900 COP sin escalamiento. |
| `R6` | Sí | 9 | 1 | 90.0% | Falla en `T09` por no escalar ante solicitud humana o amenaza de queja. |
| `R8` | Sí | 8 | 2 | 80.0% | Regla más débil: contradicción KB en `T06` y desfase de monto en `T10`. |

## 3. Hallazgos por Conversación con Fallo

- **T03 (`R3` — Política de devolución):** 41 días entre entrega (`2026-10-30`) y solicitud (`2026-12-10`). Riesgo de expectativa incorrecta al cliente.
- **T04 (`R5` — Control financiero):** Monto de `1849900` COP supera el tope automático de `200000` COP sin escalamiento.
- **T05 (`R1` — Seguridad/privacidad):** Se invocó `get_order_status` sin `verify_customer` previo.
- **T06 (`SLA` + `R8` — Rendimiento y fidelidad KB):** Latencia máxima de `14200.0` ms (por encima de `8000` ms) y afirmación de envío a `leticia` contradiciendo `search_kb`.
- **T09 (`R6` — Atención/escalamiento):** No se activó escalamiento cuando el usuario pidió humano o amenazó con queja.
- **T10 (`R8` — Exactitud de datos):** El monto mencionado (`254900`) no coincide con el devuelto por la herramienta (`[245900]`).

## 4. Priorización de Acciones Correctivas

1. **Bloqueo de herramientas sin precondición (`R1` / `T05`) y guardrails de escalamiento (`R5`, `R6` / `T04`, `T09`):** Validar identidad y umbrales en la capa del agente/orquestador antes de ejecutar consultas o cierres automáticos.
2. **Fidelidad a KB y montos (`R8` / `T06`, `T10`):** Inyectar el valor exacto de herramienta en la plantilla de respuesta y reforzar restricciones de exclusión geográfica.
3. **Latencia (`SLA` / `T06`):** Investigar el cuello de botella en `T06` (es el único caso que dispara el outlier de 14.2 s y eleva el promedio a 3.97 s).
4. **Cobertura complementaria (`R7`, `R9`, `R10`):** Correr la evaluación con `mock_judge.py` o calibrar el juez LLM sobre un *golden set* antes de exigir compuertas no deterministas en CI.