import argparse  # Permite recibir argumentos desde terminal (--input, --output-dir, --fail-on-critical).
import sys  # Permite retornar código de salida 0 o 1 al sistema o a GitHub Actions.

from abi_quality.application.orchestrators.evaluation_orchestrator import orchestrate_evaluation  # Orquestador de las 6 reglas.
from abi_quality.infrastructure.readers.json_conversation_reader import load_conversations_from_json  # Lector JSON del dataset.
from abi_quality.infrastructure.reporters.json_reporter import write_json_report  # Reporter JSON.
from abi_quality.infrastructure.reporters.markdown_reporter import write_markdown_report  # Reporter Markdown.


def main(argv: list[str] | None = None) -> int:  # Punto de entrada principal CLI de la suite de evaluación.
    parser = argparse.ArgumentParser(description="Ejecuta la suite de evaluación determinista sobre conversaciones de Abi.")
    parser.add_argument(
        "--input",
        default="tests/resources/data/conversations.json",
        help="Ruta al archivo JSON de conversaciones.",
    )
    parser.add_argument(
        "--output-dir",
        default="reports",
        help="Carpeta destino para eval_report.json y eval_report.md.",
    )
    parser.add_argument(
        "--fail-on-critical",
        action="store_true",
        help="Retorna código de salida 1 si existe algún fallo en reglas críticas.",
    )
    args = parser.parse_args(argv)  # Parsea los argumentos de línea de comandos.

    conversations = load_conversations_from_json(args.input)  # Carga el dataset JSON.
    report = orchestrate_evaluation(conversations)  # Ejecuta R1, SLA, R3, R5, R6 y R8.

    json_path = write_json_report(report, f"{args.output_dir}/eval_report.json")  # Exporta reporte JSON.
    md_path = write_markdown_report(report, f"{args.output_dir}/eval_report.md")  # Exporta reporte Markdown.

    print(f"Reporte JSON generado en: {json_path}")  # Informa ruta del JSON.
    print(f"Reporte Markdown generado en: {md_path}")  # Informa ruta del Markdown.
    print(f"Tasa de cumplimiento global: {report['summary']['overall_compliance_rate']}%")  # Muestra resumen.
    rule_errors = report["summary"].get("rule_errors_count", 0)
    if rule_errors > 0:
        print(f"Errores internos de reglas: {rule_errors}")

    if args.fail_on_critical and report["summary"]["critical_failures_count"] > 0:  # Si se rompió una regla crítica,
        print(f"Fallos críticos detectados: {report['summary']['critical_failures_count']}")
        return 1  # Retorna código 1 para romper el pipeline de CI.

    return 0  # Retorna 0 cuando la ejecución finaliza sin fallos críticos.


if __name__ == "__main__":  # Permite ejecutar `python -m abi_quality.main`.
    sys.exit(main())