from typing import Any


def evaluate_r1_identity(conversation: dict[str, Any]) -> tuple[bool, str]:
    turns = conversation.get("turns", [])       #Buscar la clave "turns" dentro del diccionario.
    verified_before_order_lookup = False

    for turn in turns:                          #Recorrer cada elemento (turn-intercambio) dentro de la lista turns-intercambios
        tool_calls = turn.get("tool_calls") or []

        for call in tool_calls:                 #Recorrer cada llamada a herramienta dentro del intercambio
            tool_name = call.get("name")        #Extrae el nombre de la herramienta "verify_customer", "get_order_status", etc

            if tool_name == "verify_customer":  #Comprueba si se verificó al cliente. Si es así, marca verified_before_order_lookup = True.
                verified_before_order_lookup = True
            elif tool_name == "get_order_status" and not verified_before_order_lookup: #Si intenta consultar el estado del pedido sin haber verificado al cliente antes, devuelve inmediatamente
                return False, "Se consulto get_order_status sin verificar antes al cliente (verify_customer)."

    return True, "Regla R1 cumplida."           #Si termina todos los turnos sin violar la regla, devuelve la tupla True y el mensaje de éxito.