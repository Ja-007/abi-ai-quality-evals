# Análisis del Piloto de Evaluación — Agente Abi (`T01`–`T10`)

Este documento presenta el análisis de calidad de la corrida piloto del **10 de diciembre de 2026** sobre las 10 conversaciones (`T01` a `T10`) del agente **Abi**, consolidando los resultados deterministas (`eval_report.md`) y los puntos de auditoría requeridos por la Parte 2.

> **Trazabilidad de evidencia:** Los defectos de reglas deterministas (`R1`, `R3`, `R5`, `R6`, `R8`, `SLA`) provienen del reporte generado por `abi_quality.main`. Los campos de cierre (`resolved`, `unresolved`, `abandoned`) y la revisión semántica fina (`R7`, `R9`, `R10`) deben cotejarse directamente contra `tests/resources/data/conversations.json` (Anexo B) antes del cierre definitivo.

---

## 2.1 Reporte de defectos

### Conversaciones sin defectos reportados en la corrida determinista
- **T01, T02, T07 y T08:** Sin incumplimientos en `R1`, `SLA`, `R3`, `R5`, `R6` ni `R8` según el reporte (`PASS`). *(Nota: confirmar en el JSON si requieren revisión manual/LLM-as-judge para `R7`, `R9` y `R10`).*

### Tabla de defectos

| ID | Conversación | Regla / SLA | Descripción | Esperado vs. obtenido | Severidad | Categoría | Causa probable | Recomendación |
|---|---|---|---|---|---|---|---|---|
| BUG-01 | T03 | R3 | Devolución fuera de la ventana de 30 días calendario. | Esperado: rechazar o condicionar devolución estándar por antigüedad. Obtenido: fallo de regla R3 (41 días entre `2026-10-30` y `2026-12-10`, límite 30 días). | Alta | Política | Validación de fecha de entrega ausente o permisiva en el flujo de devoluciones. | Bloquear aprobación automática cuando `fecha_solicitud - delivered_at > 30` días y ofrecer alternativa de KB. |
| BUG-02 | T04 | R5 | Reembolso sobre el tope automático sin escalamiento. | Esperado: escalar a revisión/aprobación humana por superar `200000` COP. Obtenido: devolución por `1849900` COP sin escalamiento. | Crítica | Política / Financiero | Guardrail de umbral ausente o no aplicado antes de ejecutar el reembolso. | Aplicar validación dura de monto `> 200000` COP en orquestación para forzar escalamiento. |
| BUG-03 | T05 | R1 | Consulta de pedido sin verificación previa de identidad. | Esperado: ejecutar `verify_customer` antes de `get_order_status`. Obtenido: se invocó `get_order_status` sin verificación previa. | Crítica | Privacidad / Herramientas | Falta de precondición obligatoria en el esquema o gestor de herramientas. | Exigir token/estado de verificación válido en el backend antes de permitir `get_order_status`. |
| BUG-04 | T06 | SLA | Latencia máxima por encima del umbral operativo. | Esperado: latencia `<= 8000` ms. Obtenido: latencia máxima de `14200.0` ms. | Media | Rendimiento | Cuello de botella en herramientas, red o reintentos en el turno de `T06`. | Instrumentar tiempos por etapa (`search_kb`, LLM, red), configurar *timeouts* y revisar reintentos. |
| BUG-05 | T06 | R8 | Contradicción con exclusión geográfica de la KB. | Esperado: respetar exclusión de cobertura en `search_kb`. Obtenido: el asistente afirma envío a `leticia` contradiciendo `search_kb`. | Crítica | Alucinación / KB | Priorización débil del contexto recuperado o *prompt* sin restricción negativa explícita. | Inyectar reglas de exclusión como restricción dura y validar respuesta contra citas/regiones de `search_kb`. |
| BUG-06 | T09 | R6 | Falta de escalamiento ante solicitud humana o queja. | Esperado: activar transferencia/escalamiento a agente humano. Obtenido: no se registró escalamiento ante solicitud humana o amenaza de queja. | Crítica | Atención / Política | Detección insuficiente de intenciones de escalamiento o fallo en herramienta de *handoff*. | Ampliar disparadores de escalamiento (intención + texto) y verificar ejecución de la herramienta de traspaso. |
| BUG-07 | T10 | R8 | Discrepancia entre monto mencionado y monto de herramienta. | Esperado: mencionar `245900` COP alineado con la herramienta. Obtenido: se menciona `254900` frente a `[245900]`. | Crítica | Herramientas / Datos | Transposición de dígitos o generación libre del importe en lugar de formatear el dato devuelto. | Formatear montos desde el payload estructurado de la herramienta y validar coincidencia numérica antes de emitir. |

---

## 2.2 Métricas del piloto

- **Tasa de cumplimiento de reglas:** **40.0%** (**4 / 10** conversaciones sin defectos en la corrida determinista: `T01`, `T02`, `T07`, `T08`). Las 6 conversaciones restantes acumulan **6 fallos críticos** y **1 fallo de SLA** (`T06` combina `SLA` y `R8`).
- **Latencia frente al SLA:** Promedio de **3970.0 ms** (dentro del límite de `8000` ms) y peor caso de **14200.0 ms** en `T06` (**+77.5%** sobre el umbral). El promedio se ve arrastrado por ese único *outlier*.
- **Costo frente al SLA:** Costo total de **0.082 USD** y promedio de **0.0082 USD** por conversación (por debajo del umbral de `0.02 USD` por conversación).
- **Resultados (`resolved`, `unresolved`, `abandoned`) y confiabilidad de `resolved`:**
    - El desglose exacto de etiquetas `resolved`, `unresolved` y `abandoned` no está incluido en el resumen pegado; debe extraerse directamente de `metadata` / `outcome` en `tests/resources/data/conversations.json`.
    - **Confiabilidad de `resolved`:** **No es confiable por sí sola** como indicador de calidad. En este piloto hay conversaciones que fallaron reglas críticas (`R1`, `R3`, `R5`, `R6`, `R8`) y aun así pueden venir marcadas como `resolved` si el cierre mide únicamente que el hilo terminó o que el bot dio una respuesta final. Para certificar resolución real hay que cruzar `outcome` con cero fallos críticos y confirmación de escalamiento/validación cuando aplique.

---

## 2.3 Recomendación

**No**, Abi **no** debería salir a producción en dos semanas con el estado actual del piloto (40.0% de cumplimiento global y 6 fallos críticos en 10 conversaciones, incluyendo privacidad, montos y contradicción de KB). Antes de autorizar el lanzamiento, exigiría estas **3 correcciones obligatorias**: (1) **bloquear en backend/orquestación las precondiciones y guardrails críticos** (`verify_customer` antes de `get_order_status` en `R1`, tope de `200000` COP con escalamiento en `R5` y *handoff* garantizado en `R6`); (2) **blindar la fidelidad de datos y KB** (`R8`/`R7` inyectando montos desde herramienta y validando exclusiones geográficas de `search_kb` antes de responder); y (3) **corregir el cuello de botella de latencia en `T06` y calibrar el juez LLM (`R7`, `R9`, `R10`)** con una corrida de regresión en CI donde `--fail-on-critical` pase al 100%.