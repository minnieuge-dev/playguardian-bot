import ollama
import json
import logging
import requests
from config import OLLAMA_BASE_URL, OLLAMA_MODEL, SYSTEM_INSTRUCTION, CHAT_SYSTEM_PROMPT

logger = logging.getLogger(__name__)

def analyze_screenshot(image_path, user_prompt, model=None):
    """
    Sends the screenshot to a local Ollama model for analysis.
    `model` permite probar otro modelo sin cambiar config (lo usa benchmark_modelos.py).
    """
    model = model or OLLAMA_MODEL
    try:
        logger.info(f"Using local model: {model}")
        
        # Read image
        with open(image_path, 'rb') as f:
            image_bytes = f.read()
            
        # Combine system instruction and user prompt for Ollama
        full_prompt = f"{SYSTEM_INSTRUCTION}\n\nUser Question: {user_prompt}\n\nIMPORTANT: Respond ONLY with a valid JSON object following the format requested."
        
        # Call Ollama
        response = ollama.chat(
            model=model,
            format='json',
            messages=[
                {
                    'role': 'user',
                    'content': full_prompt,
                    'images': [image_bytes]
                }
            ],
            options={
                "temperature": 0.1
            }
        )
        
        content = response['message']['content']
        
        # Clean up response if the model adds markdown backticks or extra text
        try:
            # Look for JSON structure if markdown is present
            if "{" in content and "}" in content:
                json_str = content[content.find("{"):content.rfind("}")+1]
                return json.loads(json_str)
            return json.loads(content)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse JSON from content: {content}")
            raise
        
    except Exception as e:
        logger.error(f"Error in local analysis: {e}")
        return {
            "riesgo": "Desconocido",
            "actividad": "Error en análisis local",
            "motivo": str(e),
            "alerta": True
        }


def interpret_activity(audit_context: str) -> str:
    """
    Text-only Ollama call: interprets the list of open windows/processes
    and returns a human-readable paragraph for the parent.
    """
    try:
        logger.info(f"Interpreting activity with local model: {OLLAMA_MODEL}")
        prompt = (
            "Eres un sistema automatizado de control parental. Se te da la lista de ventanas y procesos "
            "activos en la computadora de un menor. Redacta un párrafo claro, conversacional y fácil de entender en español para el padre "
            "explicando qué está haciendo el menor de un modo ameno (no seas demasiado técnico) y el propósito de las apps. "
            "IMPORTANTE: Distingue entre herramientas (IDE, GitHub Desktop, Antigravity) y el proyecto real. No confundas la herramienta con lo que se está desarrollando. "
            "IMPORTANTE: No incluyas NINGÚN tipo de saludo (PROHIBIDO usar 'Hola', 'Cariño', 'Estimado', etc.). "
            "Empieza el texto directamente con la información pero manteniendo un tono amable e informativo. "
            "Máximo 3 oraciones. Sin markdown.\n\nDATOS DEL SISTEMA:\n" + audit_context
        )
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.3}
        )
        return response["message"]["content"].strip()
    except Exception as e:
        logger.error(f"Error interpreting activity with Ollama: {e}")
        return "No se pudo obtener una interpretación de la actividad en este momento."


def generate_daily_summary(stats_text: str) -> str:
    """
    Text-only Ollama call: reads the aggregated daily stats and writes
    a narrative paragraph summarizing the child's day for the parent.
    """
    try:
        logger.info(f"Generating daily summary with local model: {OLLAMA_MODEL}")
        prompt = (
            "Eres un asistente de reportes de control parental. Se te da un resumen estadístico "
            "del uso de la computadora de un menor durante el día de hoy.\n"
            "Redacta un reporte claro, humano y conversacional en español para los tutores/padres, explicando cómo le fue al menor hoy. "
            "IMPORTANTE: ABSOLUTAMENTE PROHIBIDO usar saludos o términos de cariño (como 'Hola', 'Estimado', 'Cariño'). "
            "Empieza directo con el reporte y usa un tono ameno (no suenes súper técnico ni como una máquina fría). "
            "Concluye si fue productivo o de ocio, destaca tiempos relevantes y termina con una recomendación breve. "
            "Máximo 4 oraciones. Sin markdown.\n\nDATOS ESTADÍSTICOS DE HOY:\n" + stats_text
        )
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.4}
        )
        return response["message"]["content"].strip()
    except Exception as e:
        logger.error(f"Error generating daily summary with Ollama: {e}")
        return "No se pudo generar el resumen narrativo en este momento debido a un error."

def chat_with_parent(user_message: str, audit_context: str, history_context: str) -> str:
    """
    Answers a parent's free-text question using current context and history via local Ollama.
    """
    try:
        full_content = (
            f"DATOS ACTUALES DEL EQUIPO:\n{audit_context}\n\n"
            f"HISTORIAL RECIENTE:\n{history_context}\n\n"
            f"PREGUNTA DEL PADRE/TUTOR:\n{user_message}"
        )
        
        payload = {
            "model": OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": CHAT_SYSTEM_PROMPT},
                {"role": "user", "content": full_content}
            ],
            "stream": False,
            "options": {
                "temperature": 0.7
            }
        }
        
        url = f"{OLLAMA_BASE_URL}/api/chat"
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        
        data = response.json()
        return data["message"]["content"].strip()
        
    except Exception as e:
        logger.error(f"Error communicating with Ollama (Chat): {e}")
        return f"Ocurrió un error al consultar a la IA local: {e}"
