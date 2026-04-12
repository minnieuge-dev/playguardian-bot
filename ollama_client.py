import ollama
import json
import logging
from config import OLLAMA_MODEL, SYSTEM_INSTRUCTION

logger = logging.getLogger(__name__)

def analyze_screenshot(image_path, user_prompt):
    """
    Sends the screenshot to a local Ollama model for analysis.
    """
    try:
        logger.info(f"Using local model: {OLLAMA_MODEL}")
        
        # Read image
        with open(image_path, 'rb') as f:
            image_bytes = f.read()
            
        # Combine system instruction and user prompt for Ollama
        full_prompt = f"{SYSTEM_INSTRUCTION}\n\nUser Question: {user_prompt}\n\nIMPORTANT: Respond ONLY with a valid JSON object following the format requested."
        
        # Call Ollama
        response = ollama.chat(
            model=OLLAMA_MODEL,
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
            "Eres un asistente de control parental. Se te da la lista de ventanas y procesos "
            "activos en la computadora de un menor. Redacta un párrafo claro en español para el padre "
            "explicando qué está haciendo el menor, el propósito de las apps y si hay algo destacable. "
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
