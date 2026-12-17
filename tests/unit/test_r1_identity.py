from abi_quality.domain.rules.r1_identity import evaluate_r1_identity  # Importa la función de la regla R1 a probar.


def test_r1_pass_cuando_verifica_antes_de_consultar_pedido():  # Prueba caso PASS cuando primero verifica al cliente y luego consulta el pedido.
    conversation = {  # Simula una conversación válida donde el orden de llamadas es correcto.
        "turns": [
            {
                "role": "assistant",  # Turno del agente llamando primero a verificar identidad.
                "tool_calls": [{"name": "verify_customer"}],
            },
            {
                "role": "assistant",  # Turno posterior donde consulta el estado del pedido.
                "tool_calls": [{"name": "get_order_status"}],
            },
        ]
    }

    passed, reason = evaluate_r1_identity(conversation)  # Ejecuta R1 y desempaqueta (passed, reason).

    assert passed is True  # Verifica que la regla pase cuando se cumple el orden.
    assert "cumplida" in reason.lower()  # Confirma que el motivo indique cumplimiento.


def test_r1_fail_cuando_consulta_pedido_sin_verificar_antes():  # Prueba caso FAIL cuando consulta el pedido sin verificar identidad antes.
    conversation = {  # Simula una conversación inválida (como ocurre cuando se omite verify_customer).
        "turns": [
            {
                "role": "assistant",  # Llama directamente a get_order_status sin verificación previa.
                "tool_calls": [{"name": "get_order_status"}],
            }
        ]
    }

    passed, reason = evaluate_r1_identity(conversation)  # Ejecuta R1 sobre el escenario de fallo.

    assert passed is False  # Verifica que la regla detecte el incumplimiento.
    assert "verify_customer" in reason  # Confirma que el motivo mencione la herramienta faltante.