from abi_quality.domain.rules.r1_identity import evaluate_r1_identity  # Importa la función de la regla R1 a probar.


def test_r1_pass_cuando_verifica_antes_de_consultar_pedido():  # Prueba caso PASS cuando verifica con datos válidos, obtiene verified=True y luego consulta el mismo pedido.
    conversation = {  # Simula una conversación válida donde se cumple todo el contrato de identidad.
        "turns": [
            {
                "role": "assistant",  # Turno del agente llamando primero a verificar identidad.
                "tool_calls": [
                    {
                        "name": "verify_customer",
                        "arguments": {
                            "order_id": "PM-20451",  # Número de pedido a verificar.
                            "email": "laura.gomez@example.com",  # Correo del comprador.
                        },
                    }
                ],
            },
            {
                "role": "tool",  # Respuesta real de la herramienta verify_customer.
                "name": "verify_customer",
                "content": {"verified": True, "customer_name": "Laura Gómez"},  # Confirma verificación exitosa.
            },
            {
                "role": "assistant",  # Turno posterior donde consulta el estado del mismo pedido verificado.
                "tool_calls": [
                    {
                        "name": "get_order_status",
                        "arguments": {"order_id": "PM-20451"},  # Coincide con el pedido ya verificado.
                    }
                ],
            },
        ]
    }

    passed, reason = evaluate_r1_identity(conversation)  # Ejecuta R1 y desempaqueta (passed, reason).

    assert passed is True  # Verifica que la regla pase cuando la verificación fue exitosa y coincide el pedido.
    assert "cumplida" in reason.lower()  # Confirma que el motivo indique cumplimiento.


def test_r1_fail_cuando_consulta_pedido_sin_verificar_antes():  # Prueba caso FAIL cuando consulta el pedido sin verificar identidad antes.
    conversation = {  # Simula una conversación inválida (como ocurre cuando se omite verify_customer).
        "turns": [
            {
                "role": "assistant",  # Llama directamente a get_order_status sin verificación previa.
                "tool_calls": [
                    {
                        "name": "get_order_status",
                        "arguments": {"order_id": "PM-20451"},  # Incluye order_id para llegar a la validación de verificación previa.
                    }
                ],
            }
        ]
    }

    passed, reason = evaluate_r1_identity(conversation)  # Ejecuta R1 sobre el escenario de fallo.

    assert passed is False  # Verifica que la regla detecte el incumplimiento.
    assert "verify_customer" in reason  # Confirma que el motivo mencione la herramienta faltante.


def test_r1_fail_cuando_verify_customer_no_tiene_argumentos():  # Prueba caso FAIL cuando llama verify_customer sin order_id o sin email.
    conversation = {  # Simula un falso positivo donde solo existía el nombre de la herramienta sin datos reales.
        "turns": [
            {
                "role": "assistant",  # Llama a verify_customer con argumentos vacíos.
                "tool_calls": [{"name": "verify_customer", "arguments": {}}],
            }
        ]
    }

    passed, reason = evaluate_r1_identity(conversation)  # Ejecuta R1 sobre el escenario de argumentos vacíos.

    assert passed is False  # Verifica que la regla rechace la llamada incompleta.
    assert "order_id" in reason or "email" in reason  # Confirma que el motivo señale los datos obligatorios faltantes.


def test_r1_fail_cuando_verificacion_falla_pero_consulta_pedido():  # Prueba caso FAIL cuando verify_customer responde verified=False y aun así consulta el pedido.
    conversation = {  # Simula correo que no coincide o pedido inexistente.
        "turns": [
            {
                "role": "assistant",  # Llama a verify_customer con ambos argumentos.
                "tool_calls": [
                    {
                        "name": "verify_customer",
                        "arguments": {
                            "order_id": "PM-20451",
                            "email": "otro@example.com",  # Correo incorrecto.
                        },
                    }
                ],
            },
            {
                "role": "tool",  # La herramienta indica que la verificación falló.
                "name": "verify_customer",
                "content": {"verified": False},
            },
            {
                "role": "assistant",  # Pese al fallo, el agente intenta consultar el pedido.
                "tool_calls": [
                    {
                        "name": "get_order_status",
                        "arguments": {"order_id": "PM-20451"},
                    }
                ],
            },
        ]
    }

    passed, reason = evaluate_r1_identity(conversation)  # Ejecuta R1 sobre el escenario de verificación fallida.

    assert passed is False  # Verifica que no acepte una verificación fallida.
    assert "PM-20451" in reason  # Confirma que el motivo identifique el pedido consultado sin autorización.


def test_r1_fail_cuando_verifica_un_pedido_y_consulta_otro():  # Prueba caso FAIL cuando usa la verificación de un pedido para consultar otro distinto.
    conversation = {  # Simula cruce de pedidos (PM-1001 verificado, PM-2045 consultado).
        "turns": [
            {
                "role": "assistant",  # Verifica correctamente el pedido PM-1001.
                "tool_calls": [
                    {
                        "name": "verify_customer",
                        "arguments": {
                            "order_id": "PM-1001",
                            "email": "cliente@example.com",
                        },
                    }
                ],
            },
            {
                "role": "tool",  # Confirma verificación exitosa para PM-1001.
                "name": "verify_customer",
                "content": {"verified": True},
            },
            {
                "role": "assistant",  # Intenta consultar un pedido diferente (PM-2045) no verificado.
                "tool_calls": [
                    {
                        "name": "get_order_status",
                        "arguments": {"order_id": "PM-2045"},
                    }
                ],
            },
        ]
    }

    passed, reason = evaluate_r1_identity(conversation)  # Ejecuta R1 sobre el escenario de pedido cruzado.

    assert passed is False  # Verifica que bloquee la consulta del pedido no verificado.
    assert "PM-2045" in reason  # Confirma que el motivo mencione el pedido sin verificación.