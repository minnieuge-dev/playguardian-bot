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
