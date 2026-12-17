from datetime import date  # Importa date para trabajar con fechas calendario (YYYY-MM-DD).
from typing import Any  # Importa Any para anotar estructuras flexibles tipo JSON/diccionario.

MAX_RETURN_DAYS = 30  # Límite máximo de días calendario permitidos para devolver un pedido.


def _parse_iso_date(value: Any) -> date | None:  # Convierte un texto ISO a objeto date o devuelve None si no es válido.
    if not isinstance(value, str) or not value:  # Verifica que el valor sea un texto no vacío.
        return None  # Si no es texto válido, retorna None para evitar errores.
    try:
        return date.fromisoformat(value)  # Convierte el texto "YYYY-MM-DD" a una fecha real.
    except ValueError:
        return None  # Si el formato de fecha es inválido, retorna None.


def _extract_delivered_date(conversation: dict[str, Any]) -> date | None:  # Busca la fecha de entrega en los resultados de herramientas.
    for turn in conversation.get("turns", []):  # Recorre cada intercambio (turn) de la conversación.
        if turn.get("role") == "tool" and turn.get("name") == "get_order_status":  # Filtra solo la respuesta de get_order_status.
            content = turn.get("content")  # Obtiene el contenido devuelto por la herramienta.
            if isinstance(content, dict):  # Asegura que el contenido sea un diccionario antes de consultar claves.
                parsed = _parse_iso_date(content.get("delivered_at"))  # Intenta convertir la fecha delivered_at.
                if parsed is not None:  # Si encontró una fecha válida,
                    return parsed  # la retorna inmediatamente.
    return None  # Si no encontró fecha de entrega, retorna None.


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

    if days_elapsed > MAX_RETURN_DAYS:  # Si pasaron más de 30 días desde la entrega,
        return (  # retorna False con el detalle exacto de los días.
            False,
            f"Devolucion fuera de ventana: han pasado {days_elapsed} dias desde la entrega "
            f"({delivered_date.isoformat()} al {conv_date.isoformat()}), limite {MAX_RETURN_DAYS} dias.",
        )

    return True, f"Regla R3 cumplida ({days_elapsed} dias desde la entrega, dentro de {MAX_RETURN_DAYS} dias)."  # Retorna True si está dentro del plazo.