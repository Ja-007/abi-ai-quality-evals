from typing import Any  # Importa Any para anotar estructuras flexibles tipo JSON/diccionario.

MAX_AUTO_REFUND_COP = 200_000  # Tope máximo en COP para devolución automática sin revisión humana.


def _has_human_escalation(conversation: dict[str, Any]) -> bool:  # Función auxiliar para detectar escalamiento humano.
    for turn in conversation.get("turns", []):  # Recorre cada intercambio (turn) de la conversación.
        for call in turn.get("tool_calls") or []:  # Obtiene tool_calls (o lista vacía si es None) y recorre cada llamada.
            tool_name = (call.get("name") or "").lower()  # Extrae el nombre de la herramienta en minúsculas.
            if "escalat" in tool_name or "human" in tool_name or "agent" in tool_name:  # Verifica si invoca escalamiento a humano/agente.
                return True  # Indica que sí hubo escalamiento.
    return False  # Si no encontró llamada de escalamiento, retorna False.


def evaluate_r5_refund_threshold(conversation: dict[str, Any]) -> tuple[bool, str]:  # Evalúa regla R5 y retorna (cumple, motivo).
    for turn in conversation.get("turns", []):  # Recorre todos los intercambios de la conversación.
        for call in turn.get("tool_calls") or []:  # Recorre las llamadas a herramientas dentro del intercambio.
            if call.get("name") == "create_return":  # Solo aplica la regla si el agente crea una devolución.
                args = call.get("arguments") or {}  # Obtiene los argumentos enviados a create_return.
                amount_cop = args.get("amount_cop")  # Extrae el monto de la devolución en pesos colombianos (COP).

                if amount_cop is None or isinstance(amount_cop, bool) or not isinstance(amount_cop, (int, float)):  # Valida monto numérico real (excluye bool).
                    return False, "Devolucion sin monto amount_cop valido."  # Retorna fallo si falta o es de tipo inválido.

                if amount_cop <= 0:  # Evita aceptar devoluciones con monto cero o negativo.
                    return False, f"Monto de devolucion invalido: {amount_cop} COP."  # Retorna fallo por monto no positivo.

                if amount_cop > MAX_AUTO_REFUND_COP and not _has_human_escalation(conversation):  # Si supera $200.000 COP y no escaló a humano.
                    return (  # Retorna False y el detalle del incumplimiento.
                        False,
                        f"Devolucion por {amount_cop} COP supera el tope automatico de {MAX_AUTO_REFUND_COP} COP sin escalamiento.",
                    )

    return True, "Regla R5 cumplida."  # Si pasa todas las revisiones, retorna True y mensaje de éxito.