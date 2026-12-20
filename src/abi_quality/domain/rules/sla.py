import math  # Importa math para detectar NaN o infinitos en métricas de telemetría.
from typing import Any  # Importa Any para anotar estructuras flexibles tipo JSON/diccionario.

MAX_LATENCY_MS = 8000  # Tiempo máximo permitido por mensaje en milisegundos (8 segundos).
MAX_COST_USD = 0.02  # Límite superior exclusivo de costo por conversación en USD (< 0.02).


def _is_valid_number(value: Any) -> bool:  # Verifica que el valor sea numérico real (excluye bool, NaN e inf).
    if isinstance(value, bool) or not isinstance(value, (int, float)):  # Rechaza booleanos y tipos no numéricos.
        return False
    return math.isfinite(value)  # Rechaza NaN o +/-inf.


def evaluate_sla(conversation: dict[str, Any]) -> tuple[bool, str]:  # Evalúa latencia y costo en metadata y retorna (cumple, motivo).
    metadata = conversation.get("metadata") or {}  # Obtiene metadata o dict vacío si es None.
    max_latency_ms = metadata.get("max_latency_ms")  # Extrae latencia máxima observada en ms.
    cost_usd = metadata.get("cost_usd")  # Extrae costo acumulado en USD.

    if max_latency_ms is None or cost_usd is None:  # Verifica presencia de ambas métricas obligatorias.
        return False, "Faltan metricas de SLA (max_latency_ms o cost_usd) en metadata."

    if not _is_valid_number(max_latency_ms) or not _is_valid_number(cost_usd):  # Evita TypeError o falsos PASS por datos corruptos.
        return False, "Metricas de SLA invalidas (no numericas, booleanas o no finitas) en metadata."

    if max_latency_ms < 0 or cost_usd < 0:  # Detecta telemetría negativa/corrupta antes de dar por bueno el SLA.
        return False, f"Metricas de SLA negativas en metadata (max_latency_ms={max_latency_ms}, cost_usd={cost_usd})."

    violations: list[str] = []  # Acumula uno o ambos incumplimientos si ocurren.

    if max_latency_ms > MAX_LATENCY_MS:  # Límite inclusivo en 8000 ms; falla si lo supera.
        violations.append(
            f"latencia maxima {max_latency_ms} ms supera el limite de {MAX_LATENCY_MS} ms"
        )

    if cost_usd >= MAX_COST_USD:  # Límite exclusivo en USD 0.02; falla si alcanza o supera el umbral.
        violations.append(
            f"costo USD {cost_usd} alcanza o supera el limite de USD {MAX_COST_USD}"
        )

    if violations:  # Si hubo al menos una violación, reporta todas juntas.
        return False, "SLA incumplido: " + "; ".join(violations) + "."

    return True, "SLA cumplido (latencia y costo dentro de umbral)."  # Ambas métricas dentro de rango.