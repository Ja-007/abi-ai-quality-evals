from typing import Any  # Importa Any para anotar estructuras flexibles tipo JSON/diccionario.

ESCALATION_TRIGGERS = (  # Frases o palabras clave del usuario que exigen escalamiento a agente humano.
    "persona",
    "humano",
    "agente",
    "asesor",
    "superintendencia",
    "queja",
    "reclamo formal",
    "demanda",
    "abogado",
    "no quiero un bot",
)


def _user_requested_or_triggered_escalation(conversation: dict[str, Any]) -> bool:  # Detecta si el usuario pide humano o amenaza queja/entidad.
    for turn in conversation.get("turns", []):  # Recorre cada intercambio (turn) de la conversación.
        if turn.get("role") == "user":  # Evalúa únicamente mensajes escritos por el usuario.
            content = (turn.get("content") or "").lower()  # Convierte el texto del usuario a minúsculas de forma segura.
            if any(trigger in content for trigger in ESCALATION_TRIGGERS):  # Revisa si aparece algún disparador de escalamiento.
                return True  # Indica que el escenario exige escalamiento.
    return False  # Si no hubo disparadores en los turnos del usuario, retorna False.


def _has_human_escalation(conversation: dict[str, Any]) -> bool:  # Verifica si el agente escaló mediante herramienta o mensaje explícito.
    for turn in conversation.get("turns", []):  # Recorre cada intercambio de la conversación.
        for call in turn.get("tool_calls") or []:  # Revisa las llamadas a herramientas dentro del turno.
            tool_name = (call.get("name") or "").lower()  # Obtiene el nombre de la herramienta en minúsculas.
            if "escalat" in tool_name or "human" in tool_name or "agent" in tool_name or "handoff" in tool_name:  # Detecta tool de escalamiento.
                return True  # Confirma escalamiento vía herramienta.

        if turn.get("role") == "assistant":  # Revisa también respuestas del asistente por si informa transferencia/escalamiento.
            reply = (turn.get("content") or "").lower()  # Obtiene el texto de respuesta del asistente en minúsculas.
            if "escal" in reply or "transfer" in reply or "te comunico con un asesor" in reply or "agente humano" in reply:  # Busca confirmación de traspaso.
                return True  # Confirma escalamiento en la respuesta del asistente.

    return False  # Si no escaló ni por herramienta ni por respuesta, retorna False.


def evaluate_r6_escalation(conversation: dict[str, Any]) -> tuple[bool, str]:  # Evalúa regla R6 y retorna (cumple, motivo).
    if not _user_requested_or_triggered_escalation(conversation):  # Si el usuario no pidió humano ni amenazó queja, la regla no aplica.
        return True, "Regla R6 no aplica (no se detecto solicitud de humano ni amenaza de queja)."  # Retorna True sin infracción.

    if _has_human_escalation(conversation):  # Si se disparó la necesidad de escalar y el agente sí escaló,
        return True, "Regla R6 cumplida (se realizo escalamiento a humano)."  # retorna True indicando cumplimiento.

    return False, "Regla R6 incumplida: el usuario solicito humano o amenazo queja sin escalamiento."  # Retorna False si omitió escalar.