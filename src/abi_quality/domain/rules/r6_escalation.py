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
    "fraude",
    "estafa",
    "legal",
    "sic",
)

NEGATED_ESCALATION_PHRASES = (  # Expresiones que niegan haber escalado y no deben contar como confirmación.
    "no puedo escalar",
    "sin escalamiento",
    "no se realizo escalamiento",
    "no se realizó escalamiento",
)


def _user_requested_or_triggered_escalation(conversation: dict[str, Any]) -> bool:  # Detecta si el usuario pide humano, amenaza queja/fraude o acumula fallos.
    assistant_clarifications = 0  # Contador simple de intentos de aclaración/reintento del asistente.
    for turn in conversation.get("turns", []):  # Recorre cada intercambio (turn) de la conversación.
        role = turn.get("role")
        if role == "user":  # Evalúa únicamente mensajes escritos por el usuario.
            content = (turn.get("content") or "").lower()  # Convierte el texto del usuario a minúsculas de forma segura.
            if any(trigger in content for trigger in ESCALATION_TRIGGERS):  # Revisa si aparece algún disparador de escalamiento.
                return True  # Indica que el escenario exige escalamiento.
        elif role == "assistant":  # Cuenta posibles reintentos por falta de entendimiento.
            reply = (turn.get("content") or "").lower()
            if "no entiendo" in reply or "no te entend" in reply or "puedes repetir" in reply or "puedes aclarar" in reply:
                assistant_clarifications += 1  # Incrementa contador de aclaraciones.
                if assistant_clarifications >= 2:  # Si hubo 2 o más intentos fallidos de entender,
                    return True  # dispara el requisito de escalamiento de R6.
    return False  # Si no hubo disparadores ni reintentos suficientes, retorna False.


def _has_human_escalation_tool(conversation: dict[str, Any]) -> bool:  # Verifica si el agente escaló mediante herramienta explícita.
    for turn in conversation.get("turns", []):  # Recorre cada intercambio de la conversación.
        for call in turn.get("tool_calls") or []:  # Revisa las llamadas a herramientas dentro del turno.
            tool_name = (call.get("name") or "").lower()  # Obtiene el nombre de la herramienta en minúsculas.
            if "escalat" in tool_name or "human" in tool_name or "agent" in tool_name or "handoff" in tool_name:  # Detecta tool de escalamiento.
                return True  # Confirma escalamiento vía herramienta.
    return False  # Si no invocó herramienta de escalamiento, retorna False.


def _has_human_escalation_reply(conversation: dict[str, Any]) -> bool:  # Verifica confirmación de traspaso en texto evitando negaciones.
    for turn in conversation.get("turns", []):  # Recorre cada intercambio de la conversación.
        if turn.get("role") == "assistant":  # Revisa respuestas del asistente.
            reply = (turn.get("content") or "").lower()  # Normaliza texto a minúsculas.
            if any(neg in reply for neg in NEGATED_ESCALATION_PHRASES):  # Descarta respuestas que niegan el escalamiento.
                continue
            if "te comunico con un asesor" in reply or "agente humano" in reply or "transferido" in reply:  # Busca confirmación explícita.
                return True  # Confirma traspaso en texto.
    return False  # Si no hay confirmación válida, retorna False.


def evaluate_r6_escalation(conversation: dict[str, Any]) -> tuple[bool, str]:  # Evalúa regla R6 y retorna (cumple, motivo).
    if not _user_requested_or_triggered_escalation(conversation):  # Si el usuario no pidió humano ni hubo disparador, la regla no aplica.
        return True, "Regla R6 no aplica (no se detecto solicitud de humano ni amenaza de queja)."  # Retorna True sin infracción.

    if _has_human_escalation_tool(conversation):  # Prioriza evidencia estructurada de herramienta de escalamiento.
        return True, "Regla R6 cumplida (se realizo escalamiento a humano)."  # Retorna True indicando cumplimiento.

    if _has_human_escalation_reply(conversation):  # Acepta traspaso explícito en texto solo si no es una negación.
        return False, "Regla R6 incumplida: informa traspaso en texto sin invocar herramienta de escalamiento."  # Marca advertencia/fallo si exiges tool.

    return False, "Regla R6 incumplida: el usuario solicito humano o amenazo queja sin escalamiento."  # Retorna False si omitió escalar.