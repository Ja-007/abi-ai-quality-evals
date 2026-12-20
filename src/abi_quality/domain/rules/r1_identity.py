from typing import Any  # Importa Any para anotar estructuras flexibles tipo JSON/diccionario.


def evaluate_r1_identity(conversation: dict[str, Any]) -> tuple[bool, str]:  # Indica que recibe un dict con claves texto y valores de cualquier tipo; retorna (cumple, motivo).
    turns = conversation.get("turns", [])  # Busca la clave "turns" dentro del diccionario de la conversación.
    pending_order_ids: list[str] = []  # Cola FIFO de order_id pendientes de confirmar por la respuesta de verify_customer.
    verified_order_ids: set[str] = set()  # Conjunto de order_id cuya verificación fue confirmada con verified: True.

    for turn in turns:  # Recorre cada intercambio (turn) dentro de la lista turns.
        role = turn.get("role")  # Identifica el rol del turno ("assistant", "tool", "user", etc.).

        if role == "assistant":  # Evalúa llamadas a herramientas solicitadas por el agente.
            for call in turn.get("tool_calls") or []:  # Recorre cada llamada a herramienta (o lista vacía si es None).
                tool_name = call.get("name")  # Extrae el nombre de la herramienta ("verify_customer", "get_order_status", etc.).
                args = call.get("arguments") or {}  # Obtiene los argumentos enviados a la herramienta (o dict vacío si es None).

                if tool_name == "verify_customer":  # Si el agente intenta verificar identidad,
                    order_id = str(args.get("order_id") or "").strip()  # Normaliza order_id sin espacios extremos.
                    email = str(args.get("email") or "").strip()  # Normaliza email sin espacios extremos.
                    if not order_id or not email:  # Exige ambos datos antes de aceptar la verificación como válida.
                        return (
                            False,
                            "verify_customer requiere order_id y email validos.",  # Falla si faltan argumentos obligatorios.
                        )
                    pending_order_ids.append(order_id)  # Encola el pedido en espera del resultado del turno tool.

                elif tool_name == "get_order_status":  # Si el agente consulta el estado del pedido,
                    order_id = str(args.get("order_id") or "").strip()  # Normaliza el order_id consultado.
                    if not order_id:  # Verifica que la consulta especifique un pedido.
                        return False, "get_order_status requiere order_id."  # Falla si falta el identificador.
                    if order_id not in verified_order_ids:  # Comprueba que ese pedido exacto ya haya sido verificado con éxito.
                        return (
                            False,
                            f"Se consulto get_order_status para {order_id} sin verificacion exitosa previa (verify_customer).",  # Falla si no hubo verificación previa válida para ese pedido.
                        )

        elif role == "tool" and turn.get("name") == "verify_customer":  # Revisa la respuesta real devuelta por verify_customer.
            content = turn.get("content")  # Extrae el payload devuelto por la herramienta.
            if pending_order_ids:  # Solo consume una verificación pendiente si existe en la cola.
                order_id = pending_order_ids.pop(0)  # Asocia el resultado al primer order_id pendiente.
                if isinstance(content, dict) and content.get("verified") is True:  # Solo aprueba si verified es exactamente True.
                    verified_order_ids.add(order_id)  # Marca ese pedido como verificado para futuras consultas.

    return True, "Regla R1 cumplida."  # Si recorre todos los turnos sin violaciones, devuelve True y el mensaje de éxito.







# Riesgos mitigados por test_r1_identity.py
#
# Consulta sin verificación previa: detecta si el agente llama a get_order_status sin haber ejecutado verify_customer antes (test_r1_fail_cuando_consulta_pedido_sin_verificar_antes).
#
# Llamada incompleta a verify_customer: bloquea falsos positivos cuando se invoca la herramienta sin order_id o email válidos (test_r1_fail_cuando_verify_customer_no_tiene_argumentos).
#
# Verificación fallida ignorada: impide que un resultado verified: False (correo incorrecto o pedido inexistente) habilite la consulta del pedido (test_r1_fail_cuando_verificacion_falla_pero_consulta_pedido).
#
# Cruce o suplantación de pedido: evita reutilizar la verificación exitosa de un pedido (PM-1001) para consultar otro distinto (PM-2045) (test_r1_fail_cuando_verifica_un_pedido_y_consulta_otro).
#
# Falsos negativos en el camino feliz: confirma que el flujo completo válido (verify_customer con argumentos + verified: True + get_order_status del mismo order_id) pasa sin errores (test_r1_pass_cuando_verifica_antes_de_consultar_pedido).