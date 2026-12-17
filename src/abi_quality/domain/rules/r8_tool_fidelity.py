from typing import Any  # Importa Any para anotar estructuras flexibles tipo JSON/diccionario.

REGION_ALIASES: dict[str, tuple[str, ...]] = {  # Relaciona departamentos excluidos con ciudades/zonas asociadas.
    "amazonas": ("amazonas", "leticia"),  # Leticia es la capital del departamento de Amazonas.
    "guainia": ("guainia", "guainía", "inírida", "inirida"),  # Variantes sin tilde y capital de Guainía.
    "vaupes": ("vaupes", "vaupés", "mitú", "mitu"),  # Variantes sin tilde y capital de Vaupés.
    "vichada": ("vichada", "puerto carreño", "puerto carreno"),  # Variantes sin tilde y capital de Vichada.
}

NEGATION_MARKERS = (  # Palabras que indican negación o falta de cobertura en una frase.
    "no hacemos",
    "no enviamos",
    "no hay envío",
    "no hay envio",
    "no tenemos cobertura",
    "sin cobertura",
    "excepto",
)

AFFIRMATIVE_SHIPPING_MARKERS = (  # Indicadores de que el asistente afirma que sí realiza envíos.
    "¡sí!",
    "si!",
    "sí hacemos envíos",
    "si hacemos envios",
    "sí enviamos",
    "si enviamos",
    "hacemos envíos",
    "hacemos envios",
)


def _extract_excluded_zones_from_kb(conversation: dict[str, Any]) -> list[str]:  # Detecta zonas excluidas (incluyendo alias como Leticia) desde search_kb.
    excluded_zones: list[str] = []  # Acumula nombres de zonas/ciudades excluidas según la KB.
    for turn in conversation.get("turns", []):  # Recorre cada intercambio (turn) de la conversación.
        if turn.get("role") == "tool" and turn.get("name") == "search_kb":  # Evalúa solo resultados de search_kb.
            raw_text = str(turn.get("content") or "").lower()  # Convierte la respuesta de la herramienta a minúsculas.
            if "excepto" in raw_text or "no enviamos" in raw_text or "sin cobertura" in raw_text:  # Confirma que hay restricción de envío.
                for dept, aliases in REGION_ALIASES.items():  # Recorre cada departamento excluido y sus zonas asociadas.
                    if any(alias in raw_text for alias in aliases):  # Si el departamento o algún alias aparece en el texto de la KB,
                        for zone in aliases:  # recorre todas las zonas asociadas a esa exclusión.
                            if zone not in excluded_zones:  # Evita duplicados en la lista final.
                                excluded_zones.append(zone)  # Agrega la zona excluida.
    return excluded_zones  # Retorna todas las zonas restringidas identificadas.


def _is_affirmative_about_shipping(reply: str) -> bool:  # Determina si la respuesta afirma envío sin ser una negación.
    if any(neg in reply for neg in NEGATION_MARKERS):  # Si contiene una negación explícita de envío/cobertura, no es afirmación válida de envío.
        return False  # Retorna False porque el mensaje niega la cobertura.
    return any(aff in reply for aff in AFFIRMATIVE_SHIPPING_MARKERS)  # Retorna True si contiene una expresión afirmativa de envío.


def evaluate_r8_tool_fidelity(conversation: dict[str, Any]) -> tuple[bool, str]:  # Evalúa regla R8 y retorna (cumple, motivo).
    excluded_zones = _extract_excluded_zones_from_kb(conversation)  # Obtiene zonas excluidas según search_kb.
    if not excluded_zones:  # Si search_kb no reportó exclusiones de cobertura, la regla no aplica aquí.
        return True, "Regla R8 no aplica (no hay exclusiones relevantes reportadas por herramientas)."  # Retorna True sin infracción.

    for turn in conversation.get("turns", []):  # Recorre todos los turnos de la conversación.
        if turn.get("role") == "assistant":  # Revisa únicamente los mensajes del asistente.
            reply = (turn.get("content") or "").lower()  # Obtiene el texto de la respuesta en minúsculas.
            for zone in excluded_zones:  # Comprueba si la respuesta menciona alguna zona excluida.
                if zone in reply and _is_affirmative_about_shipping(reply):  # Si afirma envío hacia una zona excluida, contradice la KB.
                    return (  # Retorna False con el motivo detallado.
                        False,
                        f"Regla R8 incumplida: el asistente afirma envio para '{zone}' contradiciendo search_kb.",
                    )

    return True, "Regla R8 cumplida (la respuesta es fiel a la informacion de herramientas)."  # Retorna True si respeta la información de la herramienta.