from abi_quality.domain.rules.sla import evaluate_sla  # Importa la función de SLA a auditar.


def test_sla_pass_cuando_latencia_y_costo_estan_dentro_del_umbral():  # Caso base PASS (similar a T01).
    conversation = {
        "id": "T01",
        "metadata": {
            "max_latency_ms": 2100,  # Muy por debajo de 8000 ms.
            "cost_usd": 0.006,  # Muy por debajo de 0.02 USD.
        },
    }

    passed, reason = evaluate_sla(conversation)  # Ejecuta la regla SLA.

    assert passed is True  # Confirma aprobación dentro de umbral.
    assert "cumplido" in reason.lower()  # Verifica el motivo esperado.


def test_sla_pass_en_frontera_exacta_de_latencia():  # Verifica que 8000 ms sea inclusivo (PASS).
    conversation = {
        "id": "T01_EDGE",
        "metadata": {
            "max_latency_ms": 8000,  # Límite máximo permitido.
            "cost_usd": 0.0199,  # Justo por debajo de 0.02 USD.
        },
    }

    passed, _ = evaluate_sla(conversation)  # Evalúa frontera de latencia.

    assert passed is True  # No debe generar falso negativo en 8000 ms.


def test_sla_fail_cuando_supera_latencia_maxima():  # Caso base FAIL por latencia (similar a T06).
    conversation = {
        "id": "T06",
        "metadata": {
            "max_latency_ms": 14200,  # Excede 8000 ms.
            "cost_usd": 0.012,  # Costo dentro de umbral.
        },
    }

    passed, reason = evaluate_sla(conversation)  # Ejecuta SLA.

    assert passed is False  # Debe rechazar por latencia.
    assert "latencia" in reason.lower()  # Confirma diagnóstico de latencia.


def test_sla_fail_cuando_alcanza_o_supera_costo_maximo():  # Caso base FAIL en borde exclusivo de costo (similar a T99).
    conversation = {
        "id": "T99",
        "metadata": {
            "max_latency_ms": 2500,  # Latencia válida.
            "cost_usd": 0.02,  # Límite exclusivo: 0.02 ya incumple.
        },
    }

    passed, reason = evaluate_sla(conversation)  # Ejecuta SLA.

    assert passed is False  # Debe rechazar en 0.02 USD.
    assert "costo" in reason.lower()  # Confirma diagnóstico de costo.


def test_sla_fail_acumula_latencia_y_costo():  # Evita ocultar uno de los dos incumplimientos.
    conversation = {
        "id": "T99_BOTH",
        "metadata": {
            "max_latency_ms": 9500,
            "cost_usd": 0.05,
        },
    }

    passed, reason = evaluate_sla(conversation)  # Ejecuta SLA con doble violación.

    assert passed is False  # Debe fallar.
    assert "latencia" in reason.lower()  # Reporta latencia.
    assert "costo" in reason.lower()  # Reporta costo.


def test_sla_fail_cuando_faltan_metricas():  # Detecta metadata incompleta como fallo de gate.
    conversation = {
        "id": "T99_MISSING",
        "metadata": {"max_latency_ms": 2000},  # Falta cost_usd.
    }

    passed, reason = evaluate_sla(conversation)  # Ejecuta SLA sin costo.

    assert passed is False  # No debe pasar con métricas incompletas.
    assert "faltan metricas" in reason.lower()  # Confirma el motivo.


def test_sla_fail_con_valores_corruptos_o_negativos():  # Mitiga telemetría inválida (bool, NaN, negativos).
    for bad_meta in (
            {"max_latency_ms": True, "cost_usd": 0.01},
            {"max_latency_ms": 1000, "cost_usd": float("nan")},
            {"max_latency_ms": -10, "cost_usd": 0.01},
    ):
        passed, _ = evaluate_sla({"metadata": bad_meta})  # Evalúa cada muestra corrupta.
        assert passed is False  # Debe bloquear datos anómalos.

# Riesgos mitigados en SLA
# Falsos positivos en telemetría rota: rechaza bool, NaN y valores negativos en vez de dar True silencioso.
# Error en bordes del contrato: valida <= 8000 ms y < 0.02 USD.
# Ocultamiento de fallos parciales: exige que ambos umbrales se reporten cuando fallan a la vez.