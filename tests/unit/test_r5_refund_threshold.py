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


def test_r5_pass_en_frontera_exacta_de_200000_cop():  # Prueba caso límite PASS en el tope exacto de $200.000 COP.
    conversation = {  # Simula devolución exactamente en el límite automático.
        "turns": [
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "name": "create_return",
                        "arguments": {"amount_cop": 200000},  # Límite inclusivo permitido sin escalar.
                    }
                ],
            }
        ]
    }

    passed, reason = evaluate_r5_refund_threshold(conversation)  # Ejecuta R5 en frontera exacta.

    assert passed is True  # Confirma que $200.000 COP no dispara incumplimiento.
    assert "cumplida" in reason.lower()  # Verifica el mensaje de cumplimiento.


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

    assert passed is True  # Verifica que el escalamiento satisfaga la excepción en la regla actual.


def test_r5_fail_cuando_falta_amount_cop():  # Prueba caso FAIL cuando create_return no especifica monto.
    conversation = {  # Simula llamada incompleta sin amount_cop.
        "turns": [
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [{"name": "create_return", "arguments": {}}],  # Sin monto informado.
            }
        ]
    }

    passed, reason = evaluate_r5_refund_threshold(conversation)  # Ejecuta R5 sin monto.

    assert passed is False  # Debe fallar por falta de monto.
    assert "amount_cop" in reason.lower()  # Confirma que el motivo señale el campo faltante.


def test_r5_fail_cuando_amount_cop_es_booleano_o_no_positivo():  # Prueba caso FAIL con tipos/valores engañosos en r5 endurecida.
    for bad_amount in (True, 0, -50000):  # Cubre bool (subclase de int en Python), cero y negativo.
        conversation = {
            "turns": [
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [{"name": "create_return", "arguments": {"amount_cop": bad_amount}}],
                }
            ]
        }

        passed, _ = evaluate_r5_refund_threshold(conversation)  # Ejecuta R5 con valor anómalo.

        assert passed is False  # Rechaza montos inválidos o no positivos.





# Riesgos mitigados en R5
# Devolución automática por encima del tope sin escalar: bloquea llamadas a create_return con amount_cop > 200_000 si no existe escalamiento humano.
# Error en el límite exacto (frontera): confirma que $200.000 COP se trate como límite automático válido y no como falso incumplimiento.
# Falta de monto en la llamada: detecta create_return sin amount_cop especificado en lugar de asumir que todo está bien.
# Tipos o valores engañosos (bool, cero, negativos): evita falsos positivos por True/False (que en Python heredan de int), montos en 0 o valores negativos cuando se aplica la validación de tipo/signo.
# Falsos negativos en devoluciones dentro del umbral: valida que montos menores al tope (ej. $159.900 COP) pasen sin exigir escalamiento innecesario.