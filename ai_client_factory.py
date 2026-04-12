import logging
from config import AI_PROVIDER
import gemini_client
import ollama_client

logger = logging.getLogger(__name__)

def get_ai_client_analyzer():
    """
    Returns the appropriate analysis function based on the AI_PROVIDER setting.
    """
    if AI_PROVIDER.lower() == "ollama":
        logger.info("Initializing Local AI Client (Ollama)")
        return ollama_client.analyze_screenshot
    else:
        logger.info("Initializing Cloud AI Client (Gemini)")
        return gemini_client.analyze_screenshot
