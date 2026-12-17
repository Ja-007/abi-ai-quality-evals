from typing import Any

MAX_LATENCY_MS = 8000
MAX_COST_USD = 0.02


def evaluate_sla(conversation: dict[str, Any]) -> tuple[bool, str]:
    metadata = conversation.get("metadata") or {}
    max_latency_ms = metadata.get("max_latency_ms")
    cost_usd = metadata.get("cost_usd")

    if max_latency_ms is None or cost_usd is None:
        return False, "Faltan metricas de SLA (max_latency_ms o cost_usd) en metadata."

    violations: list[str] = [] #acumular uno o ambos incumplimientos si ocurren.

    if max_latency_ms > MAX_LATENCY_MS:
        violations.append(
            f"latencia maxima {max_latency_ms} ms supera el limite de {MAX_LATENCY_MS} ms"
        )

    if cost_usd >= MAX_COST_USD:
        violations.append(
            f"costo USD {cost_usd} alcanza o supera el limite de USD {MAX_COST_USD}"
        )

    if violations:
        return False, "SLA incumplido: " + "; ".join(violations) + "."

    return True, "SLA cumplido (latencia y costo dentro de umbral)."