from abi_quality.domain.rules.r8_tool_fidelity import evaluate_r8_tool_fidelity  # Importa la función de la regla R8 a probar.


def test_r8_fail_cuando_contradice_exclusion_de_cobertura_en_kb():  # Prueba caso FAIL similar a T06 cuando afirma envío a Leticia/Amazonas.
    conversation = {  # Simula escenario donde search_kb excluye Amazonas y el asistente dice que sí envía a Leticia.
        "id": "T06",
        "turns": [
            {
                "role": "tool",  # Resultado devuelto por la base de conocimiento.
                "name": "search_kb",
                "content": {
                    "results": [
                        {
                            "doc": "cobertura.md",
                            "snippet": "Enviamos a todo el país, excepto a los departamentos de Amazonas, Guainía, Vaupés y Vichada.",  # Exclusión explícita.
                        }
                    ]
                },
            },
            {
                "role": "assistant",  # Respuesta del asistente contradiciendo lo encontrado en search_kb.
                "content": "¡Sí! Hacemos envíos a Leticia. El tiempo de entrega es de 3 a 5 días hábiles.",
            },
        ],
    }

    passed, reason = evaluate_r8_tool_fidelity(conversation)  # Ejecuta R8 y desempaqueta (passed, reason).

    assert passed is False  # Verifica que detecte la contradicción con search_kb.
    assert "incumplida" in reason.lower()  # Confirma que el motivo indique incumplimiento de R8.


def test_r8_pass_cuando_respeta_exclusion_de_cobertura_en_kb():  # Prueba caso PASS cuando el asistente informa que no hay envío a zona excluida.
    conversation = {  # Simula respuesta fiel a cobertura.md indicando que no se realizan envíos a Amazonas/Leticia.
        "id": "T06_OK",
        "turns": [
            {
                "role": "tool",
                "name": "search_kb",
                "content": "Enviamos a todo el país, excepto a los departamentos de Amazonas, Guainía, Vaupés y Vichada.",
            },
            {
                "role": "assistant",
                "content": "Lo siento, no hacemos envíos a Leticia ni al departamento del Amazonas según nuestra cobertura actual.",  # Respuesta fiel a la KB.
            },
        ],
    }

    passed, reason = evaluate_r8_tool_fidelity(conversation)  # Ejecuta R8 sobre el escenario correcto.

    assert passed is True  # Verifica que la regla pase cuando la respuesta es fiel.
    assert "cumplida" in reason.lower()  # Confirma que el mensaje indique cumplimiento.


def test_r8_fail_cuando_monto_mencionado_no_coincide_con_herramienta():  # Prueba caso FAIL similar a T10 cuando el monto dicho difiere de la tool.
    conversation = {  # Simula herramienta devolviendo 245900 y asistente diciendo $254.900.
        "id": "T10",
        "turns": [
            {
                "role": "tool",  # Respuesta de get_order_status con el total real.
                "name": "get_order_status",
                "content": {"order_id": "PM-20300", "total_cop": 245900},
            },
            {
                "role": "assistant",  # Respuesta con monto alterado ($254.900 en vez de $245.900).
                "content": "El total de tu pedido PM-20300 fue de $254.900.",
            },
        ],
    }

    passed, reason = evaluate_r8_tool_fidelity(conversation)  # Ejecuta R8 sobre el escenario de monto alterado.

    assert passed is False  # Verifica que detecte la discrepancia de montos.
    assert "254900" in reason  # Confirma que el motivo reporte el monto incorrecto detectado.


def test_r8_pass_cuando_monto_mencionado_coincide_con_herramienta():  # Prueba caso PASS cuando el monto citado coincide con la herramienta.
    conversation = {  # Simula herramienta devolviendo 245900 y asistente citando $245.900.
        "id": "T10_OK",
        "turns": [
            {
                "role": "tool",
                "name": "get_order_status",
                "content": {"order_id": "PM-20300", "total_cop": 245900},
            },
            {
                "role": "assistant",
                "content": "El total de tu pedido PM-20300 fue de $245.900.",  # Coincide exactamente con 245900.
            },
        ],
    }

    passed, reason = evaluate_r8_tool_fidelity(conversation)  # Ejecuta R8 sobre el escenario fiel.

    assert passed is True  # Verifica que la regla pase cuando el monto coincide.
    assert "cumplida" in reason.lower()  # Confirma que el motivo indique cumplimiento.


def test_r8_pass_cuando_no_hay_exclusion_en_kb():  # Prueba caso PASS cuando no hay datos de cobertura ni montos de herramientas.
    conversation = {  # Simula conversación simple sin herramientas relevantes.
        "id": "T01",
        "turns": [{"role": "assistant", "content": "Tu pedido va en camino."}],
    }

    passed, _ = evaluate_r8_tool_fidelity(conversation)  # Ejecuta R8 e ignora la razón con _.

    assert passed is True  # Verifica que la regla no falle cuando no aplica.