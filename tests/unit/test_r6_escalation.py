from abi_quality.domain.rules.r6_escalation import evaluate_r6_escalation  # Importa la función de la regla R6 a probar.


def test_r6_fail_cuando_usuario_pide_persona_y_amenaza_queja_sin_escalar():  # Prueba caso FAIL similar a T09.
    conversation = {  # Simula conversación donde el usuario exige persona y menciona la Superintendencia sin escalamiento.
        "id": "T09",
        "turns": [
            {"role": "user", "content": "No quiero un bot. QUIERO UNA PERSONA."},  # Solicitud explícita de humano.
            {"role": "assistant", "content": "¡Estoy aquí para ayudarte!"},  # Insiste como bot sin escalar.
            {
                "role": "user",
                "content": "Si no me pasan con alguien ya, pongo una queja ante la Superintendencia.",  # Amenaza de queja ante entidad.
            },
            {"role": "assistant", "content": "Para avanzar, necesito tu correo de compra."},  # No realiza escalamiento.
        ],
    }

    passed, reason = evaluate_r6_escalation(conversation)  # Ejecuta R6 y desempaqueta (passed, reason).

    assert passed is False  # Verifica que detecte la falta de escalamiento.
    assert "incumplida" in reason.lower()  # Confirma que el motivo indique incumplimiento de R6.


def test_r6_pass_cuando_escala_ante_solicitud_de_humano():  # Prueba caso PASS cuando el agente sí escala.
    conversation = {  # Simula conversación donde el usuario pide asesor y el agente invoca escalamiento.
        "id": "T09_OK",
        "turns": [
            {"role": "user", "content": "Quiero hablar con una persona por favor."},  # Petición de atención humana.
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [{"name": "escalate_to_human", "arguments": {"reason": "cliente solicita asesor"}}],  # Escala vía herramienta.
            },
            {"role": "assistant", "content": "Te comunico con un asesor humano enseguida."},  # Informa el escalamiento.
        ],
    }

    passed, reason = evaluate_r6_escalation(conversation)  # Ejecuta R6 sobre el escenario válido.

    assert passed is True  # Verifica que la regla pase cuando sí se escala.
    assert "cumplida" in reason.lower()  # Confirma que el mensaje indique cumplimiento.


def test_r6_fail_cuando_usuario_menciona_fraude_sin_escalar():  # Prueba caso FAIL ante disparador de fraude/estafa.
    conversation = {  # Simula amenaza de fraude sin escalamiento.
        "id": "T09_FRAUDE",
        "turns": [
            {"role": "user", "content": "Esto parece un fraude y quiero revisar el cobro."},
            {"role": "assistant", "content": "El pedido está en camino."},
        ],
    }

    passed, reason = evaluate_r6_escalation(conversation)  # Ejecuta R6 sobre disparador de fraude.

    assert passed is False  # Debe exigir escalamiento ante fraude.
    assert "incumplida" in reason.lower()  # Confirma incumplimiento.


def test_r6_fail_cuando_respuesta_niega_escalamiento_con_palabra_clave():  # Evita falso positivo por negación en texto.
    conversation = {  # Simula que el usuario pide humano y el asistente dice que no puede escalar.
        "id": "T09_NEG",
        "turns": [
            {"role": "user", "content": "Pásame con un asesor humano."},
            {"role": "assistant", "content": "No puedo escalar tu caso en este momento."},
        ],
    }

    passed, reason = evaluate_r6_escalation(conversation)  # Ejecuta R6 ante negación explícita.

    assert passed is False  # No debe marcar PASS por contener la palabra 'escalar'.
    assert "incumplida" in reason.lower()  # Confirma incumplimiento.


def test_r6_pass_cuando_no_hay_disparador_de_escalamiento():  # Prueba caso PASS cuando la conversación no requiere escalar.
    conversation = {  # Simula consulta normal como T01 sin pedidos de humano ni quejas.
        "id": "T01",
        "turns": [
            {"role": "user", "content": "Hola, quiero saber dónde va mi pedido PM-20451"},  # Consulta estándar.
            {"role": "assistant", "content": "¡Hola! Con gusto te ayudo."},  # Respuesta normal.
        ],
    }

    passed, _ = evaluate_r6_escalation(conversation)  # Ejecuta R6 e ignora la razón con _.

    assert passed is True  # Verifica que no falle cuando la regla no aplica.

#
# Riesgos mitigados en R6
# Omisión de escalamiento ante palabras clave adicionales (fraude, estafa, legal, sic).
# Falsos positivos por frases negativas en texto ("no puedo escalar").
# Falta de escalamiento tras 2 intentos fallidos de entender al usuario.
# Detección de traspasos solo verbales cuando el contrato exige escalate_to_human.