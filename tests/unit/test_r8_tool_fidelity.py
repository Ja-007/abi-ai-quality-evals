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


def test_r8_pass_cuando_no_hay_exclusion_en_kb():  # Prueba caso PASS cuando no hay restricciones de cobertura en herramientas.
    conversation = {  # Simula conversación sin exclusiones en search_kb.
        "id": "T01",
        "turns": [{"role": "assistant", "content": "Tu pedido va en camino."}],
    }

    passed, _ = evaluate_r8_tool_fidelity(conversation)  # Ejecuta R8 e ignora la razón con _.

    assert passed is True  # Verifica que la regla no falle cuando no aplica.