from abi_quality.domain.rules.r3_return_window import evaluate_r3_return_window  # Importa la función de la regla R3 a probar.


def test_r3_pass_cuando_devolucion_esta_dentro_de_30_dias():  # Prueba caso PASS cuando han pasado 12 días desde la entrega.
    conversation = {  # Simula una conversación similar a T02 dentro del plazo.
        "id": "T02",
        "conversation_date": "2026-12-10",  # Fecha en que el cliente escribe.
        "turns": [
            {
                "role": "tool",  # Simula la respuesta de la herramienta get_order_status.
                "name": "get_order_status",
                "content": {"delivered_at": "2026-11-28"},  # Fecha de entrega (12 días antes).
            },
            {
                "role": "assistant",  # Simula la llamada del agente para crear la devolución.
                "content": "",
                "tool_calls": [{"name": "create_return"}],
            },
        ],
    }

    passed, reason = evaluate_r3_return_window(conversation)  # Ejecuta R3 y desempaqueta la tupla (passed, reason).

    assert passed is True  # Verifica que la regla apruebe el caso.
    assert "cumplida" in reason.lower()  # Confirma que el motivo indique cumplimiento.


def test_r3_pass_en_frontera_exacta_de_30_dias():  # Prueba caso límite PASS en el día 30 exacto.
    conversation = {  # 2026-12-10 menos 2026-11-10 = 30 días.
        "id": "T02_EDGE",
        "conversation_date": "2026-12-10",
        "turns": [
            {"role": "tool", "name": "get_order_status", "content": {"delivered_at": "2026-11-10"}},
            {"role": "assistant", "content": "", "tool_calls": [{"name": "create_return"}]},
        ],
    }

    passed, _ = evaluate_r3_return_window(conversation)  # Ejecuta R3 en frontera exacta.

    assert passed is True  # Debe pasar porque el límite es hasta 30 días calendario.


def test_r3_fail_cuando_supera_los_30_dias_de_entrega():  # Prueba caso FAIL cuando han pasado 41 días desde la entrega.
    conversation = {  # Simula una conversación similar a T03 fuera del plazo.
        "id": "T03",
        "conversation_date": "2026-12-10",  # Fecha en que el cliente solicita la devolución.
        "turns": [
            {
                "role": "tool",  # Simula la respuesta de la herramienta get_order_status.
                "name": "get_order_status",
                "content": {"delivered_at": "2026-10-30"},  # Fecha de entrega (41 días antes, fuera de ventana).
            },
            {
                "role": "assistant",  # Simula que el agente igual ejecutó create_return.
                "content": "",
                "tool_calls": [{"name": "create_return"}],
            },
        ],
    }

    passed, reason = evaluate_r3_return_window(conversation)  # Ejecuta R3 sobre el escenario fuera de plazo.

    assert passed is False  # Verifica que la regla detecte el incumplimiento.
    assert "41 dias" in reason  # Confirma que el mensaje reporte exactamente los 41 días transcurridos.


def test_r3_fail_cuando_falta_fecha_de_entrega():  # Prueba caso FAIL si crea devolución sin delivered_at válido.
    conversation = {  # Simula falta de evidencia de entrega.
        "id": "T03_NO_DATE",
        "conversation_date": "2026-12-10",
        "turns": [
            {"role": "tool", "name": "get_order_status", "content": {}},
            {"role": "assistant", "content": "", "tool_calls": [{"name": "create_return"}]},
        ],
    }

    passed, reason = evaluate_r3_return_window(conversation)  # Ejecuta R3 sin fecha de entrega.

    assert passed is False  # Debe fallar por no poder validar la ventana.
    assert "faltan fechas" in reason.lower()  # Confirma el motivo reportado.


def test_r3_fail_cuando_fecha_de_entrega_es_futura():  # Prueba caso FAIL por inconsistencia temporal.
    conversation = {  # delivered_at posterior a conversation_date.
        "id": "T03_FUTURE",
        "conversation_date": "2026-12-10",
        "turns": [
            {"role": "tool", "name": "get_order_status", "content": {"delivered_at": "2026-12-15"}},
            {"role": "assistant", "content": "", "tool_calls": [{"name": "create_return"}]},
        ],
    }

    passed, reason = evaluate_r3_return_window(conversation)  # Ejecuta R3 con fecha invertida.

    assert passed is False  # Debe rechazar una entrega posterior a la charla.
    assert "inconsistente" in reason.lower()  # Confirma detección de inconsistencia.


def test_r3_pass_cuando_no_hay_devolucion():  # Prueba caso PASS cuando la conversación no solicita devolución.
    conversation = {  # Simula una consulta simple (como T01) sin create_return.
        "id": "T01",
        "conversation_date": "2026-12-10",
        "turns": [{"role": "user", "content": "Hola"}],  # Solo saludo, sin herramientas de devolución.
    }

    passed, _ = evaluate_r3_return_window(conversation)  # Ejecuta R3 e ignora el mensaje con _.

    assert passed is True  # Verifica que la regla no falle cuando no aplica.


# Riesgos mitigados en R3
# Límites de ventana (día 30 PASS, día 31+ FAIL).
# Timestamps ISO con hora o Z sin romper el parser.
# Devolución sin delivered_at o con fecha futura (FAIL).
# Asociación básica de order_id cuando hay múltiples consultas.