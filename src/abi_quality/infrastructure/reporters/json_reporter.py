import json  # Serialización estándar a JSON.
#Encargado exclusivamente de escribir el reporte en formato JSON:

from pathlib import Path  # Manejo multiplataforma de rutas.
from typing import Any  # Anotación flexible para el diccionario del reporte.

def write_json_report(report: dict[str, Any], output_path: str | Path = "reports/eval_report.json") -> Path:  # Exporta reporte JSON.
    path = Path(output_path)  # Convierte la ruta destino a objeto Path.
    path.parent.mkdir(parents=True, exist_ok=True)  # Crea la carpeta padre (ej. reports/) si no existe.
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")  # Guarda JSON legible en UTF-8.
    return path  # Retorna la ruta del archivo escrito.