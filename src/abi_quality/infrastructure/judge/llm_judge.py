import os  # Permite leer variables de entorno para la API key sin quemarla en el código.
from typing import Any  # Anotación flexible para estructuras de conversación y salida JSON.

#Placeholder limpio existe para que, el día que el equipo quiera conectar un modelo real (OpenAI, Gemini, Anthropic, etc.),
# solo implemente aqui la llamada HTTP/SDK usando el prompt y el esquema JSON definidos en entregables/documentacion/03-llm-as-judge.md.

def evaluate_with_llm_judge(conversation: dict[str, Any]) -> dict[str, Any]:  # Adaptador real para evaluar R7, R9 y R10 con un proveedor LLM.
    api_key = os.getenv("LLM_API_KEY")  # Lee la credencial desde entorno (nunca desde el repositorio).
    if not api_key:  # Si no hay llave configurada, evita fallar silenciosamente.
        raise RuntimeError(
            "LLM_API_KEY no está configurada. Usa mock_judge.py para ejecuciones locales o en CI."
        )

    # Aquí iría la llamada al proveedor elegido usando el prompt y esquema JSON
    # definidos en entregables/documentacion/03-llm-as-judge.md.
    raise NotImplementedError(
        "La integración real con un proveedor LLM es opcional y no está habilitada en este piloto."
    )