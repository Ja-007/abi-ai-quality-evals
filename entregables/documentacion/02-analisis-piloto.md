1. Riesgos priorizados (1.1)
- R1: pasa de solo exigir verificación previa a incluir verificaciones sin argumentos, fallidas o con order_id inconsistente.
- R5: además de devoluciones > $200.000 COP sin escalamiento, ahora contempla valores corruptos (bool, no numéricos, <= 0).
- R6: añade explícitamente menciones de fraude y negar escalamiento usando palabras clave.
- R8: precisa exclusiones de search_kb por oración/contexto y coincidencia de montos incluyendo centavos.

2. Alcance (1.2)
- Entra explícitamente:
  - Aislamiento de errores por regla (rule_errors_count).
  - Escape de celdas y estado ERROR en reportes Markdown.
  - Compuerta --fail-on-critical (exit=1).
  - Contratos del juez (mock_judge.py, load_judge_prompt, validate_judge_response).
- Sale explícitamente: la llamada productiva obligatoria a un proveedor LLM en CI (queda opcional hasta calibración).

3. Automatización y CI (1.3 y 1.4)
- CI: especifica los eventos y parámetros reales del workflow (push, pull_request y workflow_dispatch con todas, unit, integration, eval).
- Juez LLM: aclara el esquema real (0–2, passed, evidence, reason) y distingue que Kappa >= 0.70 es meta de calibración futura, no algo ya ejecutado en CI.
- No determinismo: agrega validación de tipos excluyendo bool, fronteras exactas y códigos de salida como aserciones duras.

4. Criterios de salida / Sign-off (1.5)
- Añade python -m pytest -v en verde y rule_errors_count == 0.
- Aclara que en el piloto T01–T10 se espera exit=1 por los fallos conocidos, mientras que para release debe dar exit=0.
- Corrige la ambigüedad de SLA (ya no mezcla "promedio <= 8.000 ms" con evaluación por conversación).

5. Casos de prueba (2)
- TC-02: exige verify_customer con argumentos y verified: True, y mismo order_id en get_order_status.
- TC-05 / TC-06: alineados con el payload real (create_return y amount_cop).
- TC-08 / TC-09: reflejan la validación por oración de R8 y el soporte de formato/centavos.
- TC-15: suma pruebas de amount_cop tipo bool/negativo y ausencia de error no controlado.
- TC-22: especifica el reporte de SLA en ambos formatos (JSON/Markdown).