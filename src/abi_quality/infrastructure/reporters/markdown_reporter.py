from pathlib import Path  # Manejo multiplataforma de rutas.
from typing import Any  # Anotación flexible para el diccionario del reporte.
# Encargado exclusivamente de renderizar y guardar el reporte legible en Markdown:


def _escape_md_cell(value: Any) -> str:  # Evita que pipes o saltos de línea rompan las tablas Markdown.
    text = str(value if value is not None else "")
    return text.replace("\r\n", " ").replace("\n", " ").replace("|", "\\|").strip()


def render_markdown_report(report: dict[str, Any]) -> str:  # Construye el documento Markdown a partir del reporte.
    summary = report["summary"]  # Resumen general.
    metrics = report["metrics"]  # Métricas de latencia y costo.
    lines: list[str] = [  # Acumula líneas del reporte.
        "# Reporte de Evaluación de Calidad — Agente Abi",
        "",
        "## Resumen General",
        f"- **Conversaciones evaluadas:** {summary['total_conversations']}",
        f"- **Conversaciones con todas las reglas aprobadas:** {summary['conversations_all_passed']}",
        f"- **Tasa de cumplimiento global:** {summary['overall_compliance_rate']}%",
        f"- **Fallos en reglas críticas:** {summary['critical_failures_count']}",
        f"- **Errores internos de reglas:** {summary.get('rule_errors_count', 0)}",
        "",
        "## Métricas de Latencia y Costo",
        f"- **Latencia promedio (ms):** {metrics['latency_ms']['avg']} | **Máxima (ms):** {metrics['latency_ms']['max']}",
        f"- **Costo total (USD):** {metrics['cost_usd']['total']} | **Costo promedio (USD):** {metrics['cost_usd']['avg']}",
        "",
        "## Cumplimiento por Regla",
        "| Regla | Nombre | Crítica | Pasan | Fallan | Cumplimiento |",
        "|---|---|---:|---:|---:|---:|",
    ]

    for rule in report["by_rule"]:  # Agrega fila por regla evaluada.
        crit_label = "Sí" if rule["critical"] else "No"  # Etiqueta legible de criticidad.
        rule_name = _escape_md_cell(rule["name"])  # Protege el nombre de la regla en la tabla.
        lines.append(
            f"| {rule['rule_id']} | {rule_name} | {crit_label} | {rule['passed_count']} | {rule['failed_count']} | {rule['compliance_rate']}% |"
        )

    lines.extend(
        [
            "",
            "## Resultado por Conversación",
            "| Conversación | Estado | Latencia (ms) | Costo (USD) | Reglas que Fallaron |",
            "|---|---|---:|---:|---|",
        ]
    )

    for conv in report["conversations"]:  # Agrega fila por conversación.
        has_error = any(outcome.get("error") for outcome in conv["rules"].values())  # Detecta excepción interna en alguna regla.
        status_label = "ERROR" if has_error else ("PASS" if conv["all_passed"] else "FAIL")  # Estado consolidado.
        failed_rules = [  # Recoge motivo de cada regla incumplida.
            f"{r_id}: {_escape_md_cell(outcome['reason'])}"
            for r_id, outcome in conv["rules"].items()
            if not outcome["passed"]
        ]
        failed_text = "; ".join(failed_rules) if failed_rules else "Ninguna"  # Texto amigable cuando todo pasa.
        conv_id = _escape_md_cell(conv["conversation_id"])  # Protege el ID de conversación.
        lines.append(
            f"| {conv_id} | {status_label} | {conv['latency_ms']} | {conv['cost_usd']} | {failed_text} |"
        )

    return "\n".join(lines) + "\n"  # Devuelve string completo en formato Markdown.


def write_markdown_report(report: dict[str, Any], output_path: str | Path = "reports/eval_report.md") -> Path:  # Guarda el archivo .md.
    path = Path(output_path)  # Convierte la ruta destino a Path.
    path.parent.mkdir(parents=True, exist_ok=True)  # Crea la carpeta reports/ si no existe.
    path.write_text(render_markdown_report(report), encoding="utf-8")  # Escribe el contenido en UTF-8.
    return path  # Retorna la ruta del archivo escrito.