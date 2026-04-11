import google.generativeai as genai
import PIL.Image
import json
import logging
from config import GEMINI_API_KEY, SYSTEM_INSTRUCTION, MODEL_NAME

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

def analyze_screenshot(image_path, user_prompt):
    """
    Sends the screenshot to Gemini for analysis.
    """
    try:
        logger.info(f"Using model: {MODEL_NAME}")
        model = genai.GenerativeModel(
            model_name=MODEL_NAME,
            system_instruction=SYSTEM_INSTRUCTION
        )
        
        img = PIL.Image.open(image_path)
        
        # Generation config to ensure JSON response
        generation_config = {
            "response_mime_type": "application/json",
        }
        
        response = model.generate_content(
            [user_prompt, img],
            generation_config=generation_config
        )
        
        # Parse text response to dict
        return json.loads(response.text)
        
    except Exception as e:
        logger.error(f"Error analyzing screenshot: {e}")
        return {
            "riesgo": "Desconocido",
            "actividad": "Error en el análisis",
            "motivo": str(e),
            "alerta": True
        }
