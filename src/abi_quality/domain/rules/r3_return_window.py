from datetime import date, datetime  # Importa date y datetime para normalizar fechas ISO o timestamps.
from typing import Any  # Importa Any para anotar estructuras flexibles tipo JSON/diccionario.

MAX_RETURN_DAYS = 30  # Límite máximo de días calendario permitidos para devolver un pedido.


def _parse_iso_date(value: Any) -> date | None:  # Convierte un texto ISO (fecha o datetime) a date o devuelve None.
    if not isinstance(value, str) or not value.strip():  # Verifica que el valor sea un texto no vacío.
        return None  # Si no es texto válido, retorna None para evitar errores.
    raw = value.strip()  # Elimina espacios extremos.
    try:
        return date.fromisoformat(raw)  # Intenta parsear formato "YYYY-MM-DD".
    except ValueError:
        try:
            normalized = raw.replace("Z", "+00:00")  # Normaliza sufijo UTC 'Z' para fromisoformat.
            return datetime.fromisoformat(normalized).date()  # Extrae la fecha calendario si viene con hora.
        except ValueError:
            return None  # Si el formato es inválido, retorna None.


def _extract_return_order_id(conversation: dict[str, Any]) -> str | None:  # Obtiene el order_id de la primera llamada a create_return, si existe.
    for turn in conversation.get("turns", []):  # Recorre todos los intercambios.
        for call in turn.get("tool_calls") or []:  # Revisa llamadas a herramientas.
            if call.get("name") == "create_return":  # Ubica la acción de devolución.
                args = call.get("arguments") or {}  # Obtiene argumentos de create_return.
                order_id = str(args.get("order_id") or "").strip()  # Normaliza order_id.
                if order_id:
                    return order_id  # Retorna el pedido asociado a la devolución.
    return None  # Si no hay order_id explícito, retorna None.


def _extract_delivered_date(conversation: dict[str, Any]) -> date | None:  # Busca la fecha de entrega en los resultados de herramientas.
    target_order_id = _extract_return_order_id(conversation)  # Pedido objetivo de la devolución (si está informado).
    fallback_date: date | None = None  # Guarda primera fecha válida por si el log no repite order_id en el tool turn.

    for turn in conversation.get("turns", []):  # Recorre cada intercambio (turn) de la conversación.
        if turn.get("role") == "tool" and turn.get("name") == "get_order_status":  # Filtra solo la respuesta de get_order_status.
            content = turn.get("content")  # Obtiene el contenido devuelto por la herramienta.
            if isinstance(content, dict):  # Asegura que el contenido sea un diccionario antes de consultar claves.
                parsed = _parse_iso_date(content.get("delivered_at"))  # Intenta convertir la fecha delivered_at.
                if parsed is not None:  # Si encontró una fecha válida,
                    if fallback_date is None:
                        fallback_date = parsed  # Conserva respaldo inicial.
                    tool_order_id = str(content.get("order_id") or "").strip()  # Lee order_id del payload si existe.
                    if target_order_id is None or not tool_order_id or tool_order_id == target_order_id:
                        return parsed  # Retorna la fecha correspondiente al pedido consultado.
    return fallback_date  # Retorna respaldo o None si no hubo fecha válida.


def _has_return_action(conversation: dict[str, Any]) -> bool:  # Verifica si el agente creó una devolución en la conversación.
    for turn in conversation.get("turns", []):  # Recorre todos los intercambios.
        for call in turn.get("tool_calls") or []:  # Recorre las llamadas a herramientas (o lista vacía si es None).
            if call.get("name") == "create_return":  # Comprueba si se llamó a create_return.
                return True  # Indica que sí hubo acción de devolución.
    return False  # Si no se llamó a create_return, retorna False.


def evaluate_r3_return_window(conversation: dict[str, Any]) -> tuple[bool, str]:  # Evalúa regla R3 y retorna (cumple, motivo).
    if not _has_return_action(conversation):  # Si no se procesó devolución, la regla no aplica.
        return True, "Regla R3 no aplica (no se procesa devolucion)."  # Retorna True porque no hay infracción.

    conv_date = _parse_iso_date(conversation.get("conversation_date"))  # Obtiene la fecha de la conversación.
    delivered_date = _extract_delivered_date(conversation)  # Obtiene la fecha en que se entregó el pedido.

    if conv_date is None or delivered_date is None:  # Valida que ambas fechas estén presentes y sean válidas.
        return False, "No se pudo validar ventana de 30 dias: faltan fechas validas."  # Falla si falta algún dato.

    days_elapsed = (conv_date - delivered_date).days  # Calcula los días calendario transcurridos entre entrega y conversación.

    if days_elapsed < 0:  # Detecta inconsistencia temporal (entrega posterior a la conversación).
        return (
            False,
            f"Fecha de entrega inconsistente: delivered_at ({delivered_date.isoformat()}) es posterior a conversation_date ({conv_date.isoformat()}).",
        )

    if days_elapsed > MAX_RETURN_DAYS:  # Si pasaron más de 30 días desde la entrega,
        return (  # retorna False con el detalle exacto de los días.
            False,
            f"Devolucion fuera de ventana: han pasado {days_elapsed} dias desde la entrega "
            f"({delivered_date.isoformat()} al {conv_date.isoformat()}), limite {MAX_RETURN_DAYS} dias.",
        )

    return True, f"Regla R3 cumplida ({days_elapsed} dias desde la entrega, dentro de {MAX_RETURN_DAYS} dias)."  # Retorna True si está dentro del plazo.