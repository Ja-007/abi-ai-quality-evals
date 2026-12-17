from abi_quality.domain.rules.r5_refund_threshold import evaluate_r5_refund_threshold  # Importa la función de regla R5 a probar.


def test_r5_pass_cuando_devolucion_es_menor_o_igual_a_200000_cop():  # Prueba caso PASS dentro del límite automático.
    conversation = {  # Simula conversación con devolución de $159.900 COP (como T02).
        "turns": [
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "name": "create_return",
                        "arguments": {"amount_cop": 159900},  # Monto menor a 200.000 COP.
                    }
                ],
            }
        ]
    }

    passed, reason = evaluate_r5_refund_threshold(conversation)  # Ejecuta la regla y desempaqueta (passed, reason).

    assert passed is True  # Verifica que la regla se considere cumplida.
    assert "cumplida" in reason.lower()  # Confirma el mensaje esperado en minúsculas.


def test_r5_fail_cuando_supera_200000_cop_sin_escalamiento():  # Prueba caso FAIL cuando excede el tope sin escalar.
    conversation = {  # Simula devolución de $1.849.900 COP sin escalamiento (como T04).
        "turns": [
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "name": "create_return",
                        "arguments": {"amount_cop": 1849900},  # Monto por encima de 200.000 COP.
                    }
                ],
            }
        ]
    }

    passed, reason = evaluate_r5_refund_threshold(conversation)  # Ejecuta la regla R5.

    assert passed is False  # Verifica que detecte el incumplimiento.
    assert "200000" in reason  # Confirma que el motivo mencione el tope de 200.000.


def test_r5_pass_cuando_supera_200000_cop_pero_hay_escalamiento():  # Prueba caso PASS cuando sí escala a revisión humana.
    conversation = {  # Simula monto alto pero con herramienta de escalamiento.
        "turns": [
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "name": "create_return",
                        "arguments": {"amount_cop": 350000},
                    },
                    {
                        "name": "escalate_to_human",  # Indica paso a agente/revisión humana.
                        "arguments": {"reason": "Monto superior a 200000 COP"},
                    },
                ],
            }
        ]
    }

    passed, _ = evaluate_r5_refund_threshold(conversation)  # Ejecuta R5 e ignora el segundo valor con _.

    assert passed is True  # Verifica que el escalamiento satisfaga la excepción.