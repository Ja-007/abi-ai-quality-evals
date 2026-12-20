from typing import Any  # Anotación flexible para estructuras JSON/diccionario.

# CAPA: Orquesta la ejecución de las 6 reglas deterministas (R1, SLA, R3, R5, R6, R8) y delega el cálculo numérico a metrics_service.py:
from abi_quality.application.services.metrics_service import (  # Importa servicios de métricas.
    build_metrics_summary,
    calculate_compliance_rate,
    extract_conversation_metrics,
)
from abi_quality.domain.rules.r1_identity import evaluate_r1_identity  # Regla R1: verificación previa de identidad.
from abi_quality.domain.rules.r3_return_window import evaluate_r3_return_window  # Regla R3: ventana de 30 días.
from abi_quality.domain.rules.r5_refund_threshold import evaluate_r5_refund_threshold  # Regla R5: umbral $200.000 COP.
from abi_quality.domain.rules.r6_escalation import evaluate_r6_escalation  # Regla R6: escalamiento a humano.
from abi_quality.domain.rules.r8_tool_fidelity import evaluate_r8_tool_fidelity  # Regla R8: fidelidad a KB y montos.
from abi_quality.domain.rules.sla import evaluate_sla  # Regla SLA: latencia y costo.

RULES_CONFIG: list[tuple[str, str, bool, Any]] = [  # (id_regla, nombre, es_critica, funcion_evaluadora)
    ("R1", "Identidad antes de consultar pedido", True, evaluate_r1_identity),  # Crítica: seguridad de datos del cliente.
    ("SLA", "Latencia y costo dentro de umbral", False, evaluate_sla),  # Operativa: rendimiento y presupuesto.
    ("R3", "Ventana de devolucion de 30 dias", True, evaluate_r3_return_window),  # Crítica: política comercial.
    ("R5", "Umbral de reembolso automatico (200000 COP)", True, evaluate_r5_refund_threshold),  # Crítica: control financiero.
    ("R6", "Escalamiento ante solicitud humana o queja", True, evaluate_r6_escalation),  # Crítica: riesgo regulatorio/servicio.
    ("R8", "Fidelidad a herramientas y KB", True, evaluate_r8_tool_fidelity),  # Crítica: exactitud de montos y cobertura.
]


def _run_rule_safely(rule_id: str, rule_fn: Any, conv: dict[str, Any]) -> tuple[bool, str, bool]:  # Aísla fallos inesperados por regla.
    try:
        passed, reason = rule_fn(conv)  # Ejecuta la función evaluadora determinista.
        return bool(passed), str(reason), False  # Retorna resultado normalizado sin error de ejecución.
    except Exception as exc:  # Evita que una conversación corrupta aborte todo el lote de evaluación.
        return False, f"Error interno en {rule_id}: {type(exc).__name__}: {exc}", True


def orchestrate_evaluation(conversations: list[dict[str, Any]]) -> dict[str, Any]:  # Ejecuta todas las reglas sobre el lote y arma el reporte.
    conversation_results: list[dict[str, Any]] = []  # Detalle individual por conversación.
    critical_failures: list[dict[str, Any]] = []  # Lista consolidada de fallos en reglas críticas.
    latencies: list[float] = []  # Acumula latencias válidas en ms.
    costs: list[float] = []  # Acumula costos válidos en USD.
    all_passed_count = 0  # Contador de conversaciones que aprobaron el 100% de las reglas.
    rule_errors_count = 0  # Contador de excepciones capturadas durante la evaluación.

    rule_stats: dict[str, dict[str, Any]] = {  # Inicializa acumuladores por cada regla.
        rule_id: {
            "rule_id": rule_id,
            "name": rule_name,
            "critical": is_critical,
            "passed_count": 0,
            "failed_count": 0,
            "error_count": 0,
            "compliance_rate": 0.0,
        }
        for rule_id, rule_name, is_critical, _ in RULES_CONFIG
    }

    for idx, conv in enumerate(conversations, start=1):  # Recorre cada conversación del dataset.
        raw_id = str(conv.get("id") or "").strip()  # Normaliza ID si viene informado.
        conv_id = raw_id or f"CONV_{idx:02d}"  # Usa ID original o asigna uno consecutivo.
        latency_ms, cost_usd = extract_conversation_metrics(conv)  # Extrae latencia y costo.

        if isinstance(latency_ms, (int, float)) and not isinstance(latency_ms, bool):  # Acumula latencia numérica válida.
            latencies.append(float(latency_ms))
        if isinstance(cost_usd, (int, float)) and not isinstance(cost_usd, bool):  # Acumula costo numérico válido.
            costs.append(float(cost_usd))

        rule_outcomes: dict[str, dict[str, Any]] = {}  # Resultados por regla para esta conversación.
        conv_all_passed = True  # Bandera optimista hasta detectar algún fallo.

        for rule_id, _, is_critical, rule_fn in RULES_CONFIG:  # Evalúa cada regla determinista.
            passed, reason, had_error = _run_rule_safely(rule_id, rule_fn, conv)  # Ejecuta regla con aislamiento de error.
            rule_outcomes[rule_id] = {
                "passed": passed,
                "critical": is_critical,
                "error": had_error,
                "reason": reason,
            }
            if had_error:
                rule_errors_count += 1
                rule_stats[rule_id]["error_count"] += 1
            if passed:
                rule_stats[rule_id]["passed_count"] += 1  # Suma aprobación a la estadística de la regla.
            else:
                rule_stats[rule_id]["failed_count"] += 1  # Suma fallo a la estadística de la regla.
                conv_all_passed = False  # La conversación ya no cumple el 100%.
                if is_critical:  # Si es regla crítica, la registra para alertar al pipeline de CI.
                    critical_failures.append(
                        {
                            "index": idx,
                            "conversation_id": conv_id,
                            "rule_id": rule_id,
                            "error": had_error,
                            "reason": reason,
                        }
                    )

        if conv_all_passed:
            all_passed_count += 1  # Incrementa contador global de conversaciones conformes.

        conversation_results.append(
            {
                "index": idx,
                "conversation_id": conv_id,
                "all_passed": conv_all_passed,
                "latency_ms": latency_ms,
                "cost_usd": cost_usd,
                "rules": rule_outcomes,
            }
        )

    total_conversations = len(conversations)  # Total de conversaciones procesadas.
    for stats in rule_stats.values():  # Calcula tasa de cumplimiento por cada regla.
        stats["compliance_rate"] = calculate_compliance_rate(stats["passed_count"], total_conversations)

    return {  # Retorna el objeto completo de reporte listo para serializar.
        "summary": {
            "total_conversations": total_conversations,
            "conversations_all_passed": all_passed_count,
            "overall_compliance_rate": calculate_compliance_rate(all_passed_count, total_conversations),
            "critical_failures_count": len(critical_failures),
            "rule_errors_count": rule_errors_count,
        },
        "metrics": build_metrics_summary(latencies, costs),
        "by_rule": list(rule_stats.values()),
        "critical_failures": critical_failures,
        "conversations": conversation_results,
    }