from google import genai
from google.genai import types
import PIL.Image
import json
import logging
from config import GEMINI_API_KEY, SYSTEM_INSTRUCTION, MODEL_NAME, CHAT_SYSTEM_PROMPT

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Client
# Sin GEMINI_API_KEY no se crea el cliente, así el bot puede arrancar con Ollama o Claude
# sin tener una clave de Gemini. Las funciones de este módulo fallan con un error claro.
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

ACTIVITY_INTERPRETER_PROMPT = """
Eres un asistente de control parental. Se te proporciona la lista de ventanas y procesos activos en la computadora de un menor de edad.

Tu única tarea es redactar un párrafo claro, ameno y en español para el PADRE, explicando:
1. Qué está haciendo el menor en este momento (app principal y secundarias).
2. El propósito de cada aplicación relevante (ej: GitHub Desktop = gestión de código fuente).
3. Si la combinación de apps tiene algo inusual o destacable, mencínalo.
4. Clasifica la actividad en una categoría: Estudio/Programación, Entretenimiento, Comunicación, u Otro.

IMPORTANTE:
- IMPORTANTE: Distingue entre herramientas (IDE, GitHub Desktop, Antigravity) y el proyecto real. No menciones el nombre del IDE como si fuera el nombre del proyecto.
- NO incluyas saludos ni frases introductorias (PROHIBIDO usar "Hola", "Cariño", "Estimado", etc.). Empieza directamente con la información.
- No inventes información que no esté en los datos.
- El texto debe ser conversacional, humano y fácil de entender para un padre (no seas demasiado técnico).
- Máximo 3 oraciones.
- No uses markdown, solo texto plano.
"""

DAILY_SUMMARY_PROMPT = """
Eres un asistente de control parental experto. Se te proporciona el resumen estadístico de la actividad digital del día de un menor.

Tu tarea es redactar un reporte claro, ameno y humano para el PADRE/TUTOR. El reporte debe:
1. NO incluir saludos ni frases introductorias de ningún tipo (PROHIBIDO usar "Hola", "Cariño", "Estimado", etc.). El sistema cortará la respuesta si usas saludos. Comienza directamente con la evaluación.
2. Comenzar con un párrafo de conclusión general sobre si fue un día productivo, ocioso o mixto.
3. Destacar si el menor usó apps educativas o productivas (programación, estudio, etc.).
4. Señalar cuánto tiempo de ocio/juego hubo respecto al tiempo de estudio.
5. Si hubo contenido sospechoso o preocupante, mencionarlo con seriedad.
6. Terminar con una recomendación breve.

IMPORTANTE:
- Sé directo pero usa un tono humano y conversacional (evita sonar demasiado técnico o como una máquina fría).
- Está totalmente prohibido usar un tono empalagoso o incluir cualquier saludo afectuoso. Usa un tono ameno pero informativo.
- Máximo 4 oraciones en el párrafo narrativo.
- No uses markdown ni emojis, solo texto plano.
"""

def analyze_screenshot(image_path, user_prompt, model=None):
    """
    Sends the screenshot to Gemini for analysis using the new SDK.
    `model` permite probar otro modelo sin cambiar config (lo usa benchmark_modelos.py).
    """
    model = model or MODEL_NAME
    try:
        logger.info(f"Using model: {model} (New SDK)")
        
        with open(image_path, "rb") as f:
            image_bytes = f.read()

        response = client.models.generate_content(
            model=model,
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


def generate_daily_summary(stats_text: str) -> str:
    """
    Text-only Gemini call: reads the aggregated daily stats and writes
    a narrative paragraph summarizing the child's day for the parent.
    """
    try:
        logger.info("Generating daily summary with Gemini")
        response = client.models.generate_content(
            model=MODEL_NAME,
            config=types.GenerateContentConfig(
                system_instruction=DAILY_SUMMARY_PROMPT,
                temperature=0.4,
            ),
            contents=[
                f"DATOS ESTADÍSTICOS DE HOY:\n{stats_text}"
            ]
        )
        return response.text.strip()
    except Exception as e:
        logger.error(f"Error in Gemini Daily Summarizer: {e}")
        return "El sistema de IA no está disponible en este momento."

def chat_with_parent(user_message: str, audit_context: str, history_context: str) -> str:
    """
    Answers a parent's free-text question using current context and history.
    """
    if not GEMINI_API_KEY:
        logger.error("No Gemini API key configured for chat.")
        return "Error: No API key configurada."
        
    try:
        from google import genai
        from google.genai import types
        
        client = genai.Client(api_key=GEMINI_API_KEY)
        
        full_content = (
            f"DATOS ACTUALES DEL EQUIPO:\n{audit_context}\n\n"
            f"HISTORIAL RECIENTE:\n{history_context}\n\n"
            f"PREGUNTA DEL PADRE/TUTOR:\n{user_message}"
        )
        
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[full_content],
            config=types.GenerateContentConfig(
                system_instruction=CHAT_SYSTEM_PROMPT,
                temperature=0.7,
            ),
        )
        return response.text.strip()
    except Exception as e:
        logger.error(f"Error communicating with Gemini (Chat): {e}")
        return f"Ocurrió un error al consultar a la IA: {e}"
