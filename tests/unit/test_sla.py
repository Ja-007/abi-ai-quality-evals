from abi_quality.domain.rules.sla import evaluate_sla


def test_sla_pass_cuando_latencia_y_costo_estan_dentro_del_umbral():
    conversation = {
        "id": "T01",
        "metadata": {
            "max_latency_ms": 2100,
            "cost_usd": 0.006,
        },
    }

    passed, reason = evaluate_sla(conversation)

    assert passed is True
    assert "cumplido" in reason.lower()


def test_sla_fail_cuando_supera_latencia_maxima():
    conversation = {
        "id": "T06",
        "metadata": {
            "max_latency_ms": 14200,
            "cost_usd": 0.012,
        },
    }

    passed, reason = evaluate_sla(conversation)

    assert passed is False
    assert "latencia" in reason.lower()


def test_sla_fail_cuando_alcanza_o_supera_costo_maximo():
    conversation = {
        "id": "T99",
        "metadata": {
            "max_latency_ms": 2500,
            "cost_usd": 0.02,
        },
    }

    passed, reason = evaluate_sla(conversation)

    assert passed is False
    assert "costo" in reason.lower()

