import os  # Permite leer variables de entorno para la API key sin quemarla en el código.
from pathlib import Path  # Facilita resolver rutas de prompts y documentación de respaldo.
from typing import Any  # Anotación flexible para estructuras de conversación y salida JSON.

DEFAULT_PROMPT_PATH = Path("ai-evidence/prompts/judge_prompt.txt")  # Plantilla base alineada con 03-llm-as-judge.md.
REQUIRED_JUDGE_RULES = ("R7", "R9", "R10")  # Reglas semánticas delegadas al juez.

# Placeholder limpio para conectar un proveedor LLM (OpenAI, Gemini, Anthropic, etc.)
# usando el prompt y el esquema JSON definidos en entregables/documentacion/03-llm-as-judge.md.


def load_judge_prompt(prompt_path: str | Path = DEFAULT_PROMPT_PATH) -> str:  # Carga y valida el prompt del juez desde disco.
    path = Path(prompt_path)  # Normaliza la ruta del prompt.
    if not path.exists():  # Falla explícitamente si falta el archivo de respaldo.
        raise FileNotFoundError(f"No se encontró el prompt del juez en: {path}")
    content = path.read_text(encoding="utf-8").strip()  # Lee en UTF-8 y elimina bordes vacíos.
    if not content:  # Evita enviar un prompt vacío al modelo.
        raise ValueError(f"El prompt del juez está vacío en: {path}")
    return content  # Retorna la plantilla lista para interpolar.


def validate_judge_response(payload: dict[str, Any], expected_conv_id: str) -> dict[str, Any]:  # Verifica el esquema JSON de R7, R9 y R10.
    evaluations = payload.get("evaluations")  # Extrae el bloque de evaluaciones por regla.
    if not isinstance(evaluations, dict):  # Exige estructura de diccionario.
        raise ValueError("La respuesta del juez debe incluir un objeto 'evaluations'.")

    for rule_id in REQUIRED_JUDGE_RULES:  # Comprueba presencia y campos mínimos de cada regla semántica.
        rule_eval = evaluations.get(rule_id)
        if not isinstance(rule_eval, dict):
            raise ValueError(f"Falta la evaluación de la regla '{rule_id}' en la respuesta del juez.")
        score = rule_eval.get("score")
        if isinstance(score, bool) or not isinstance(score, int) or not (0 <= score <= 2):  # Escala 0-2 (excluye bool).
            raise ValueError(f"Score inválido para '{rule_id}': {score!r} (esperado entero entre 0 y 2).")
        if not isinstance(rule_eval.get("passed"), bool):  # Exige booleano explícito.
            raise ValueError(f"Campo 'passed' inválido para '{rule_id}'.")
        if not str(rule_eval.get("evidence") or "").strip() or not str(rule_eval.get("reason") or "").strip():
            raise ValueError(f"Faltan 'evidence' o 'reason' en '{rule_id}'.")

    returned_id = str(payload.get("conversation_id") or "").strip()  # Normaliza ID devuelto.
    if returned_id and returned_id != expected_conv_id:  # Evita mezclar veredictos entre conversaciones.
        raise ValueError(f"Mismatch de conversation_id: esperado '{expected_conv_id}', recibido '{returned_id}'.")

    return payload  # Retorna el payload validado.


def evaluate_with_llm_judge(  # Adaptador real para evaluar R7, R9 y R10 con un proveedor LLM.
        conversation: dict[str, Any],
        *,
        prompt_path: str | Path = DEFAULT_PROMPT_PATH,
        api_key_env: str = "LLM_API_KEY",
) -> dict[str, Any]:
    conv_id = str(conversation.get("id") or "").strip() or "UNKNOWN"  # Normaliza identificador de conversación.
    api_key = os.getenv(api_key_env, "").strip()  # Lee la credencial desde entorno (nunca desde el repositorio).
    if not api_key:  # Si no hay llave configurada, evita fallar silenciosamente.
        raise RuntimeError(
            f"{api_key_env} no está configurada. Usa mock_judge.py para ejecuciones locales o en CI."
        )

    _ = load_judge_prompt(prompt_path)  # Valida que el prompt exista antes de intentar conectar el SDK/HTTP.

    # Aquí iría la llamada al proveedor elegido usando el prompt y esquema JSON
    # definidos en entregables/documentacion/03-llm-as-judge.md,
    # y luego validate_judge_response(raw_payload, conv_id).
    raise NotImplementedError(
        f"La integración real con un proveedor LLM (conv_id={conv_id}) es opcional y no está habilitada en este piloto."
    )