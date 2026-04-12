from google import genai
from google.genai import types
import PIL.Image
import json
import logging
from config import GEMINI_API_KEY, SYSTEM_INSTRUCTION, MODEL_NAME

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Client
client = genai.Client(api_key=GEMINI_API_KEY)

ACTIVITY_INTERPRETER_PROMPT = """
Eres un asistente de control parental. Se te proporciona la lista de ventanas y procesos activos en la computadora de un menor de edad.

Tu única tarea es redactar un párrafo claro, amigable y en español para el PADRE, explicando:
1. Qué está haciendo el menor en este momento (app principal y secundarias).
2. El propósito de cada aplicación relevante (ej: GitHub Desktop = gestión de código fuente).
3. Si la combinación de apps tiene algo inusual o destacable, mencínalo.
4. Clasifica la actividad en una categoría: Estudio/Programación, Entretenimiento, Comunicación, u Otro.

IMPORTANTE:
- No inventes información que no esté en los datos.
- El texto debe ser warm, directo y fácil de entender para un padre no técnico.
- Máximo 3 oraciones.
- No uses markdown, solo texto plano.
"""

def analyze_screenshot(image_path, user_prompt):
    """
    Sends the screenshot to Gemini for analysis using the new SDK.
    """
    try:
        logger.info(f"Using model: {MODEL_NAME} (New SDK)")
        
        with open(image_path, "rb") as f:
            image_bytes = f.read()

        response = client.models.generate_content(
            model=MODEL_NAME,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json"
            ),
            contents=[
                user_prompt,
                types.Part.from_bytes(data=image_bytes, mime_type="image/png")
            ]
        )
        
        # Parse text response to dict
        return json.loads(response.text)
        
    except Exception as e:
        logger.error(f"Error analyzing screenshot with Gemini: {e}")
        return {
            "riesgo": "Desconocido",
            "actividad": "Error en el análisis",
            "motivo": str(e),
            "alerta": True
        }


def interpret_activity(audit_context: str) -> str:
    """
    Text-only Gemini call: interprets the list of open windows/processes
    and returns a human-readable paragraph for the parent.
    """
    try:
        logger.info("Interpreting activity with Gemini (text-only)")
        response = client.models.generate_content(
            model=MODEL_NAME,
            config=types.GenerateContentConfig(
                system_instruction=ACTIVITY_INTERPRETER_PROMPT,
                temperature=0.3,
            ),
            contents=[
                f"DATOS DEL SISTEMA:\n{audit_context}"
            ]
        )
        return response.text.strip()
    except Exception as e:
        logger.error(f"Error interpreting activity with Gemini: {e}")
        return "No se pudo obtener una interpretación de la actividad en este momento."
