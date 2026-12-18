import json  # Permite serializar datos de prueba en un archivo temporal.
from pathlib import Path  # Facilita construir rutas de archivos de prueba.

import pytest  # Framework de pruebas para validar excepciones con pytest.raises.

from abi_quality.infrastructure.readers.json_conversation_reader import load_conversations_from_json  # Importa la función lectora.


def test_reader_carga_conversaciones_t01_a_t10_desde_archivo_real():  # Prueba carga del archivo real del proyecto si existe.
    dataset_path = Path("tests/resources/data/conversations.json")  # Ruta estándar del dataset piloto en el repositorio.

    if not dataset_path.exists():  # Si aún no guardaste el JSON en esa ruta, omite la prueba sin romper el resto.
        pytest.skip("Aun no existe tests/resources/data/conversations.json en el disco.")  # Marca la prueba como omitida (skipped).

    conversations = load_conversations_from_json(dataset_path)  # Carga las conversaciones desde el JSON real.

    assert len(conversations) == 10  # Verifica que vengan las 10 conversaciones (T01 a T10).
    assert conversations[0]["id"] == "T01"  # Confirma el ID de la primera conversación.
    assert conversations[-1]["id"] == "T10"  # Confirma el ID de la última conversación.


def test_reader_carga_conversaciones_desde_archivo_temporal(tmp_path: Path):  # Usa tmp_path de pytest para crear un archivo temporal aislado.
    sample_file = tmp_path / "sample_conversations.json"  # Crea ruta dentro de la carpeta temporal que pytest limpia sola.
    sample_payload = {  # Estructura mínima válida similar al JSON de Abi.
        "agent": "Abi",
        "conversations": [
            {"id": "T01", "turns": []},
            {"id": "T02", "turns": []},
        ],
    }
    sample_file.write_text(json.dumps(sample_payload, ensure_ascii=False), encoding="utf-8")  # Escribe el JSON temporal en UTF-8.

    conversations = load_conversations_from_json(sample_file)  # Ejecuta el lector sobre el archivo temporal.

    assert len(conversations) == 2  # Verifica que cargó las 2 conversaciones simuladas.
    assert [c["id"] for c in conversations] == ["T01", "T02"]  # Valida el orden y los IDs extraídos.


def test_reader_falla_si_el_archivo_no_existe(tmp_path: Path):  # Prueba caso de error cuando la ruta no apunta a un archivo real.
    missing_file = tmp_path / "no_existe.json"  # Ruta inexistente.

    with pytest.raises(FileNotFoundError):  # Espera explícitamente que se lance FileNotFoundError.
        load_conversations_from_json(missing_file)  # Llama al lector con el archivo inexistente.