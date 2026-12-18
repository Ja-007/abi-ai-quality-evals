import json  # Módulo estándar de Python para leer y decodificar archivos JSON.
from pathlib import Path  # Manejo limpio de rutas de archivos entre Windows, Linux y macOS.
from typing import Any  # Anotación flexible para estructuras cargadas desde JSON.


def load_conversations_from_json(file_path: str | Path) -> list[dict[str, Any]]:  # Lee un JSON y devuelve la lista de conversaciones.
    path = Path(file_path)  # Convierte la ruta recibida (texto o Path) a un objeto Path.

    if not path.exists():  # Verifica que el archivo exista antes de intentar abrirlo.
        raise FileNotFoundError(f"No se encontro el archivo de conversaciones en: {path}")  # Lanza error claro si falta el archivo.

    with path.open(encoding="utf-8") as file:  # Abre el archivo usando UTF-8 para conservar tildes, ñ y símbolos COP/emojis.
        data = json.load(file)  # Parsea el contenido JSON a estructuras nativas de Python (dict/list).

    if not isinstance(data, dict) or not isinstance(data.get("conversations"), list):  # Valida que exista la clave 'conversations' como lista.
        raise ValueError("El JSON no tiene la estructura esperada: falta la lista 'conversations'.")  # Lanza ValueError si el formato es inválido.

    return data["conversations"]  # Retorna la lista de conversaciones (por ejemplo, T01 a T10).