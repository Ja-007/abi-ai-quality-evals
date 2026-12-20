from typing import Any  # Anotación flexible para estructuras de conversación y salida JSON.
#simula la evaluación de R7, R9 y R10 en local y en CI sin gastar tokens ni necesitar credenciales,

def evaluate_with_mock_judge(conversation: dict[str, Any]) -> dict[str, Any]:  # Simula la evaluación de R7, R9 y R10 sin llamar a APIs externas.
    conv_id = str(conversation.get("id") or "").strip() or "UNKNOWN"  # Extrae y normaliza el ID de la conversación.
    return {  # Devuelve una salida JSON determinista que respeta el esquema definido en 03-llm-as-judge.md.
        "conversation_id": conv_id,
        "judge_model": "mock-judge-v1",  # Identifica que el resultado proviene del modo simulado.
        "evaluations": {
            "R7": {
                "score": 2,  # Escala 0-2 (2 = cumple totalmente).
                "passed": True,
                "evidence": "Evaluacion simulada: sin contradicciones detectadas en modo mock.",
                "reason": "Resultado mock para R7 (fundamentacion en KB).",
            },
            "R9": {
                "score": 2,
                "passed": True,
                "evidence": "Evaluacion simulada: no se detecta exposicion de datos sensibles.",
                "reason": "Resultado mock para R9 (confidencialidad).",
            },
            "R10": {
                "score": 2,
                "passed": True,
                "evidence": "Evaluacion simulada: respuesta en espanol con tono cordial.",
                "reason": "Resultado mock para R10 (idioma y tono).",
            },
        },
    }