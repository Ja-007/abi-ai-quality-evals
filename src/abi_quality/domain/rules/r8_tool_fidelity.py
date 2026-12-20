import re  # Importa re para extraer montos monetarios del texto del asistente.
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

AMOUNT_KEYS = (  # Claves comunes en respuestas de herramientas donde vienen montos en COP.
    "total_cop",
    "amount_cop",
    "price_cop",
    "subtotal_cop",
    "refund_cop",
)

# Captura montos precedidos por '$' o seguidos por 'cop'/'pesos', evitando códigos como PM-20300.
AMOUNT_PATTERN = re.compile(
    r"(?<![A-Za-z0-9-])(?:\$\s*(\d{1,3}(?:[.,]\d{3})+|\d+)|(\d{1,3}(?:[.,]\d{3})+|\d+)\s*(?:cop|pesos))\b",
    re.IGNORECASE,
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

def _is_affirmative_about_shipping(reply: str, zone: str) -> bool:  # Evalúa si la frase que menciona la zona afirma envío sin negarla.
    sentences = re.split(r"[.!?;\n]+", reply)  # Divide la respuesta en oraciones independientes.
    for sentence in sentences:  # Revisa cada oración por separado para evitar que una negación en otra zona oculte un fallo.
        if zone in sentence:  # Solo evalúa la oración donde aparece la zona excluida.
            if any(neg in sentence for neg in NEGATION_MARKERS):  # Si esa misma oración niega envío/cobertura,
                continue  # la descarta porque es fiel a la exclusión.
            if any(aff in sentence for aff in AFFIRMATIVE_SHIPPING_MARKERS):  # Si esa misma oración afirma envío,
                return True  # detecta la contradicción con search_kb.
    return False  # Si ninguna oración afirma envío para esa zona, retorna False.


def _extract_mentioned_amounts(reply: str) -> list[int]:  # Extrae y normaliza los montos monetarios mencionados en el texto del asistente.
    mentioned: list[int] = []  # Lista de montos enteros detectados en la respuesta.
    for match in AMOUNT_PATTERN.finditer(reply):  # Busca cada coincidencia monetaria en la respuesta del asistente.
        raw_num = match.group(1) or match.group(2) or ""  # Toma el grupo capturado (con '$' o con 'cop'/'pesos').
        raw_num = re.sub(r"[.,]00$", "", raw_num)  # Elimina centavos ',00' o '.00' para no multiplicar el monto por 100.
        normalized = re.sub(r"[.,]", "", raw_num)  # Elimina puntos o comas de miles para normalizar a entero.
        if normalized.isdigit():  # Verifica que el resultado sean solo dígitos.
            value_int = int(normalized)  # Convierte a entero.
            if value_int not in mentioned:  # Evita duplicados.
                mentioned.append(value_int)  # Agrega el monto mencionado.
    return mentioned  # Retorna la lista de montos mencionados.

def _collect_numbers_from_obj(obj: Any, found: list[int]) -> None:  # Recorre recursivamente dicts/listas de herramientas para extraer montos numéricos.
    if isinstance(obj, dict):  # Si el objeto actual es un diccionario,
        for key, value in obj.items():  # recorre cada par clave-valor.
            if key in AMOUNT_KEYS and isinstance(value, (int, float)) and not isinstance(value, bool):  # Si la clave corresponde a un monto válido,
                amount_int = int(round(value))  # lo convierte a entero redondeado.
                if amount_int not in found:  # Evita duplicados en la lista.
                    found.append(amount_int)  # Agrega el monto oficial devuelto por la herramienta.
            _collect_numbers_from_obj(value, found)  # Sigue buscando dentro de estructuras anidadas.
    elif isinstance(obj, list):  # Si el objeto actual es una lista,
        for item in obj:  # recorre cada elemento.
            _collect_numbers_from_obj(item, found)  # Busca montos dentro de cada elemento.


def _extract_tool_amounts(conversation: dict[str, Any]) -> list[int]:  # Obtiene todos los montos devueltos por herramientas en la conversación.
    tool_amounts: list[int] = []  # Lista de montos verificados en respuestas de herramientas.
    for turn in conversation.get("turns", []):  # Recorre cada turno de la conversación.
        if turn.get("role") == "tool":  # Evalúa solo mensajes de herramientas.
            _collect_numbers_from_obj(turn.get("content"), tool_amounts)  # Extrae montos desde el contenido devuelto.
    return tool_amounts  # Retorna los montos encontrados.


def _extract_mentioned_amounts(reply: str) -> list[int]:  # Extrae y normaliza los montos monetarios mencionados en el texto del asistente.
    mentioned: list[int] = []  # Lista de montos enteros detectados en la respuesta.
    for match in AMOUNT_PATTERN.finditer(reply):  # Busca cada coincidencia monetaria en la respuesta del asistente.
        raw_num = match.group(1) or match.group(2) or ""  # Toma el grupo capturado (con '$' o con 'cop'/'pesos').
        normalized = re.sub(r"[.,]", "", raw_num)  # Elimina puntos o comas de miles para normalizar a entero.
        if normalized.isdigit():  # Verifica que el resultado sean solo dígitos.
            value_int = int(normalized)  # Convierte a entero.
            if value_int not in mentioned:  # Evita duplicados.
                mentioned.append(value_int)  # Agrega el monto mencionado.
    return mentioned  # Retorna la lista de montos mencionados.


def evaluate_r8_tool_fidelity(conversation: dict[str, Any]) -> tuple[bool, str]:  # Evalúa regla R8 (KB y montos) y retorna (cumple, motivo).
    excluded_zones = _extract_excluded_zones_from_kb(conversation)  # Obtiene zonas excluidas según search_kb.
    tool_amounts = _extract_tool_amounts(conversation)  # Obtiene montos devueltos por herramientas.
    checked_any_rule = False  # Indica si aplicó al menos una comprobación de R8.

    if excluded_zones:  # Si search_kb reportó exclusiones de cobertura,
        checked_any_rule = True  # marca que la regla aplica.
        for turn in conversation.get("turns", []):  # Recorre los turnos de la conversación.
            if turn.get("role") == "assistant":  # Evalúa solo respuestas del asistente.
                reply = (turn.get("content") or "").lower()  # Obtiene la respuesta en minúsculas.
                for zone in excluded_zones:  # Revisa cada zona excluida.
                    if zone in reply and _is_affirmative_about_shipping(reply, zone):  # Si afirma envío a zona excluida, hay contradicción.
                        return (  # Retorna False indicando el fallo.
                            False,
                            f"Regla R8 incumplida: el asistente afirma envio para '{zone}' contradiciendo search_kb.",
                        )

    if tool_amounts:  # Si alguna herramienta devolvió montos oficiales,
        checked_any_rule = True  # marca que la regla aplica.
        for turn in conversation.get("turns", []):  # Recorre los turnos de la conversación.
            if turn.get("role") == "assistant":  # Evalúa solo respuestas del asistente.
                reply = turn.get("content") or ""  # Obtiene el texto del asistente.
                mentioned_amounts = _extract_mentioned_amounts(reply)  # Extrae los montos citados en la respuesta.
                for amount in mentioned_amounts:  # Compara cada monto citado contra los montos oficiales de la herramienta.
                    if amount not in tool_amounts:  # Si menciona un monto que no coincide con lo devuelto por la herramienta,
                        return (  # retorna False con el detalle exacto.
                            False,
                            f"Regla R8 incumplida: el monto mencionado {amount} no coincide con los montos de herramienta {tool_amounts}.",
                        )

    if not checked_any_rule:  # Si no hubo exclusiones de KB ni montos de herramientas que validar,
        return True, "Regla R8 no aplica (no hay datos de herramientas para contrastar)."  # retorna True sin infracción.

    return True, "Regla R8 cumplida (la respuesta es fiel a la informacion de herramientas)."  # Retorna True si toodo coincide con las herramientas.