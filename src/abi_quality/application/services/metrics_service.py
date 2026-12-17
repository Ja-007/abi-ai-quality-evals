from typing import Any  # Anotación flexible para estructuras de conversación y resultados.
#CAPA: Encargado únicamente de calcular métricas agregadas (latencia, costo y tasas de cumplimiento):

def extract_conversation_metrics(conversation: dict[str, Any]) -> tuple[float | None, float | None]:  # Extrae latencia (ms) y costo (USD).
    metadata = conversation.get("metadata") or {}  # Obtiene metadata o diccionario vacío si no existe.
    raw_latency = metadata.get("max_latency_ms")  # Lee la latencia máxima reportada en la conversación.
    raw_cost = metadata.get("cost_usd")  # Lee el costo total reportado en USD.

    latency_ms = float(raw_latency) if isinstance(raw_latency, (int, float)) and not isinstance(raw_latency, bool) else None  # Valida tipo numérico.
    cost_usd = float(raw_cost) if isinstance(raw_cost, (int, float)) and not isinstance(raw_cost, bool) else None  # Valida tipo numérico.
    return latency_ms, cost_usd  # Retorna la tupla (latencia_ms, costo_usd).


def build_metrics_summary(latencies: list[float], costs: list[float]) -> dict[str, Any]:  # Calcula promedios, máximos y totales operativos.
    return {
        "latency_ms": {
            "count": len(latencies),  # Cantidad de conversaciones con dato de latencia.
            "avg": round(sum(latencies) / len(latencies), 2) if latencies else None,  # Latencia promedio en milisegundos.
            "max": max(latencies) if latencies else None,  # Latencia máxima registrada.
        },
        "cost_usd": {
            "count": len(costs),  # Cantidad de conversaciones con dato de costo.
            "total": round(sum(costs), 6) if costs else None,  # Costo acumulado en USD.
            "avg": round(sum(costs) / len(costs), 6) if costs else None,  # Costo promedio por conversación.
        },
    }


def calculate_compliance_rate(passed_count: int, total_count: int) -> float:  # Calcula porcentaje de cumplimiento con dos decimales.
    if total_count <= 0:  # Evita división por cero si el lote está vacío.
        return 0.0  # Retorna 0.0% cuando no hay conversaciones.
    return round((passed_count / total_count) * 100, 2)  # Devuelve porcentaje redondeado.