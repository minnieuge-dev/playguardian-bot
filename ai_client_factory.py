import logging
from config import AI_PROVIDER
import gemini_client
import ollama_client

logger = logging.getLogger(__name__)

def get_ai_client_analyzer():
    """
    Returns the appropriate screenshot analysis function based on the AI_PROVIDER setting.
    """
    if AI_PROVIDER.lower() == "ollama":
        logger.info("Initializing Local AI Client (Ollama)")
        return ollama_client.analyze_screenshot
    else:
        logger.info("Initializing Cloud AI Client (Gemini)")
        return gemini_client.analyze_screenshot


def get_ai_activity_interpreter():
    """
    Returns the appropriate text-only activity interpretation function
    based on the AI_PROVIDER setting.
    """
    if AI_PROVIDER.lower() == "ollama":
        return ollama_client.interpret_activity
    else:
        return gemini_client.interpret_activity


def get_ai_daily_summarizer():
    """
    Returns the appropriate daily summary generation function
    based on the AI_PROVIDER setting.
    """
    if AI_PROVIDER.lower() == "ollama":
        return ollama_client.generate_daily_summary
    else:
        return gemini_client.generate_daily_summary


def get_ai_chat_responder():
    """
    Returns the appropriate free-text chat handler for the parent
    based on the AI_PROVIDER setting.
    """
    if AI_PROVIDER.lower() == "ollama":
        return ollama_client.chat_with_parent
    else:
        return gemini_client.chat_with_parent

