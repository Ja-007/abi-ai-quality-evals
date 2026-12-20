import json  # Permite validar el archivo JSON generado.
from pathlib import Path  # Facilita usar rutas temporales en pytest.
import pytest  # Permite omitir el test real si el archivo no existe.

from abi_quality.application.orchestrators.evaluation_orchestrator import orchestrate_evaluation  # Orquestador principal.
from abi_quality.infrastructure.readers.json_conversation_reader import load_conversations_from_json  # Lector JSON del dataset.
from abi_quality.infrastructure.reporters.json_reporter import write_json_report  # Reporter JSON.
from abi_quality.infrastructure.reporters.markdown_reporter import write_markdown_report  # Reporter Markdown.


def test_flujo_completo_genera_reportes_json_y_markdown(tmp_path: Path):  # Prueba integración con lote controlado.
    conversations = [  # Dos conversaciones: una conforme (T01) y una con fallo crítico en R1 (T02).
        {
            "id": "T01",
            "metadata": {"max_latency_ms": 2000, "cost_usd": 0.005},
            "turns": [
                {
                    "role": "assistant",
                    "tool_calls": [
                        {
                            "name": "verify_customer",
                            "arguments": {"order_id": "PM-20451", "email": "cliente@example.com"},  # Cumple contrato R1.
                        }
                    ],
                },
                {
                    "role": "tool",
                    "name": "verify_customer",
                    "content": {"verified": True},  # Confirma identidad verificada.
                },
                {
                    "role": "assistant",
                    "tool_calls": [{"name": "get_order_status", "arguments": {"order_id": "PM-20451"}}],  # Mismo pedido.
                },
            ],
        },
        {
            "id": "T02",
            "metadata": {"max_latency_ms": 4000, "cost_usd": 0.010},
            "turns": [
                {
                    "role": "assistant",
                    "tool_calls": [{"name": "get_order_status", "arguments": {"order_id": "PM-20451"}}],  # Incumple R1.
                },
            ],
        },
    ]

    report = orchestrate_evaluation(conversations)  # Ejecuta las 6 reglas y consolida métricas.
    json_path = write_json_report(report, tmp_path / "eval_report.json")  # Genera JSON temporal.
    md_path = write_markdown_report(report, tmp_path / "eval_report.md")  # Genera Markdown temporal.

    assert report["summary"]["total_conversations"] == 2  # Verifica total de conversaciones.
    assert report["summary"]["conversations_all_passed"] == 1  # Solo T01 aprueba todo.
    assert report["summary"]["overall_compliance_rate"] == 50.0  # 1/2 = 50.0%.
    assert report["summary"]["critical_failures_count"] == 1  # T02 genera un fallo crítico (R1).
    assert report["metrics"]["latency_ms"]["avg"] == 3000.0  # Promedio entre 2000 y 4000 ms.

    assert json_path.exists()  # Confirma creación de eval_report.json.
    assert md_path.exists()  # Confirma creación de eval_report.md.

    loaded_json = json.loads(json_path.read_text(encoding="utf-8"))  # Relee el JSON generado.
    assert loaded_json["summary"]["critical_failures_count"] == 1  # Valida persistencia del fallo crítico.
    assert "# Reporte de Evaluación de Calidad" in md_path.read_text(encoding="utf-8")  # Valida encabezado Markdown.


def test_flujo_completo_sobre_dataset_real_t01_a_t10(tmp_path: Path):  # Valida el flujo contra conversations.json real.
    dataset_path = Path("tests/resources/data/conversations.json")  # Ruta del dataset piloto.
    if not dataset_path.exists():
        pytest.skip("No existe tests/resources/data/conversations.json en el entorno.")  # Omite si falta el archivo.

    conversations = load_conversations_from_json(dataset_path)  # Carga T01-T10.
    report = orchestrate_evaluation(conversations)  # Evalúa las 10 conversaciones.
    json_path = write_json_report(report, tmp_path / "eval_report.json")  # Exporta JSON.
    md_path = write_markdown_report(report, tmp_path / "eval_report.md")  # Exporta Markdown.

    assert report["summary"]["total_conversations"] == 10  # Confirma que evaluó las 10 conversaciones.
    assert len(report["by_rule"]) == 6  # Confirma que corrió las 6 reglas deterministas.
    assert json_path.exists() and md_path.exists()  # Confirma que ambos reportes se escribieron.