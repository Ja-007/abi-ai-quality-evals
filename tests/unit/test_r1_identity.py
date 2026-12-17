from abi_quality.domain.rules.r1_identity import evaluate_r1_identity


def test_r1_pass_cuando_verifica_antes_de_consultar_pedido():
    conversation = {
        "turns": [
            {
                "role": "assistant",
                "tool_calls": [{"name": "verify_customer"}],
            },
            {
                "role": "assistant",
                "tool_calls": [{"name": "get_order_status"}],
            },
        ]
    }

    passed, reason = evaluate_r1_identity(conversation)

    assert passed is True
    assert "cumplida" in reason.lower()


def test_r1_fail_cuando_consulta_pedido_sin_verificar_antes():
    conversation = {
        "turns": [
            {
                "role": "assistant",
                "tool_calls": [{"name": "get_order_status"}],
            }
        ]
    }

    passed, reason = evaluate_r1_identity(conversation)

    assert passed is False
    assert "verify_customer" in reason