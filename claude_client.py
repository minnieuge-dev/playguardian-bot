"""
Cliente de Claude (Anthropic) para PlayGuardian.

Se activa solo con AI_PROVIDER=claude en el .env. Expone las mismas cuatro
funciones que gemini_client y ollama_client, así el resto del bot no cambia.

Variables de entorno:
    ANTHROPIC_API_KEY   clave de la API de Anthropic (obligatoria)
    CLAUDE_MODEL        por defecto claude-opus-5-5 (ej: claude-fable-5, claude-sonnet-5-5)
    CLAUDE_EFFORT       low | medium | high | xhigh | max (por defecto medium)
    CLAUDE_FALLBACKS    default | off (por defecto default)
"""
import base64
import io
import json
import logging

from config import (
    ANTHROPIC_API_KEY,
    CLAUDE_MODEL,
    CLAUDE_EFFORT,
    CLAUDE_FALLBACKS,
    SYSTEM_INSTRUCTION,
    CHAT_SYSTEM_PROMPT,
)
# Se reutilizan los mismos prompts que usa Gemini para que la comparación sea justa.
from gemini_client import ACTIVITY_INTERPRETER_PROMPT, DAILY_SUMMARY_PROMPT

logger = logging.getLogger(__name__)

# La API acepta hasta 5 MB por imagen (ya codificada en base64, que ocupa 4/3 del archivo).
# Por debajo de este tamaño se manda el PNG tal cual, a resolución completa.
MAX_IMAGE_BYTES = (5 * 1024 * 1024 * 3) // 4

# Modelos que aceptan el parámetro de fallback del lado del servidor.
_FALLBACK_MODELS = {
    "claude-fable-5-2",
    "claude-fable-5-1",
    "claude-opus-5-5",
    "claude-opus-5",
    "claude-sonnet-5-5",
}
_FALLBACK_BETA = "server-side-fallback-2026-07-01"

# Esquema JSON que tiene que devolver el análisis de capturas (mismo formato que Gemini/Ollama).
ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "riesgo": {"type": "string", "enum": ["Alto", "Medio", "Bajo", "Ninguno"]},
        "actividad": {"type": "string"},
        "motivo": {"type": "string"},
        "recomendacion": {"type": "string"},
        "alerta": {"type": "boolean"},
    },
    "required": ["riesgo", "actividad", "motivo", "recomendacion", "alerta"],
    "additionalProperties": False,
}

_client = None


def _get_client():
    """Crea el cliente la primera vez que se usa (así Gemini/Ollama no necesitan el paquete)."""
    global _client
    if _client is None:
        import anthropic
        _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY) if ANTHROPIC_API_KEY else anthropic.Anthropic()
    return _client


def _create(model, system, content, output_format=None, max_tokens=16000):
    """Una sola llamada a la API de mensajes, con esfuerzo y fallback configurables."""
    kwargs = {
        "model": model,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": content}],
    }
    output_config = {}
    if CLAUDE_EFFORT:
        output_config["effort"] = CLAUDE_EFFORT
    if output_format:
        output_config["format"] = output_format
    if output_config:
        kwargs["output_config"] = output_config

    client = _get_client()
    if CLAUDE_FALLBACKS.lower() != "off" and model in _FALLBACK_MODELS:
        response = client.beta.messages.create(
            betas=[_FALLBACK_BETA], fallbacks=CLAUDE_FALLBACKS, **kwargs
        )
    else:
        response = client.messages.create(**kwargs)

    if response.stop_reason == "refusal":
        raise RuntimeError("El modelo rechazó la solicitud (stop_reason=refusal).")
    if response.stop_reason == "max_tokens":
        raise RuntimeError("La respuesta se cortó por max_tokens.")
    return "".join(b.text for b in response.content if b.type == "text").strip()


def _image_block(image_path):
    """
    Devuelve la captura como bloque de imagen a resolución completa.
    Si el PNG supera el límite de tamaño, se re-codifica a JPEG con la misma resolución.
    """
    with open(image_path, "rb") as f:
        data = f.read()
    media_type = "image/png"
    if len(data) > MAX_IMAGE_BYTES:
        import PIL.Image
        img = PIL.Image.open(io.BytesIO(data)).convert("RGB")
        for quality in (92, 85, 75, 60):
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=quality)
            if buf.tell() <= MAX_IMAGE_BYTES:
                break
        data = buf.getvalue()
        media_type = "image/jpeg"
        logger.info(f"Captura re-codificada a JPEG ({len(data) // 1024} KB) para no pasar el límite.")
    return {
        "type": "image",
        "source": {
            "type": "base64",
            "media_type": media_type,
            "data": base64.standard_b64encode(data).decode("utf-8"),
        },
    }


def analyze_screenshot(image_path, user_prompt, model=None):
    """Envía la captura a Claude y devuelve el dict de análisis (riesgo, actividad, motivo...)."""
    model = model or CLAUDE_MODEL
    try:
        logger.info(f"Using Claude model: {model}")
        text = _create(
            model,
            SYSTEM_INSTRUCTION,
            [_image_block(image_path), {"type": "text", "text": user_prompt}],
            output_format={"type": "json_schema", "schema": ANALYSIS_SCHEMA},
        )
        return json.loads(text)
    except Exception as e:
        logger.error(f"Error analyzing screenshot with Claude: {e}")
        return {
            "riesgo": "Desconocido",
            "actividad": "Error en el análisis",
            "motivo": str(e),
            "alerta": True,
        }


def interpret_activity(audit_context: str) -> str:
    try:
        logger.info("Interpreting activity with Claude (text-only)")
        return _create(
            CLAUDE_MODEL,
            ACTIVITY_INTERPRETER_PROMPT,
            f"DATOS DEL SISTEMA:\n{audit_context}",
        )
    except Exception as e:
        logger.error(f"Error interpreting activity with Claude: {e}")
        return "No se pudo obtener una interpretación de la actividad en este momento."


def generate_daily_summary(stats_text: str) -> str:
    try:
        logger.info("Generating daily summary with Claude")
        return _create(
            CLAUDE_MODEL,
            DAILY_SUMMARY_PROMPT,
            f"DATOS ESTADÍSTICOS DE HOY:\n{stats_text}",
        )
    except Exception as e:
        logger.error(f"Error in Claude Daily Summarizer: {e}")
        return "El sistema de IA no está disponible en este momento."


def chat_with_parent(user_message: str, audit_context: str, history_context: str) -> str:
    try:
        full_content = (
            f"DATOS ACTUALES DEL EQUIPO:\n{audit_context}\n\n"
            f"HISTORIAL RECIENTE:\n{history_context}\n\n"
            f"PREGUNTA DEL PADRE/TUTOR:\n{user_message}"
        )
        return _create(CLAUDE_MODEL, CHAT_SYSTEM_PROMPT, full_content)
    except Exception as e:
        logger.error(f"Error communicating with Claude (Chat): {e}")
        return f"Ocurrió un error al consultar a la IA: {e}"
