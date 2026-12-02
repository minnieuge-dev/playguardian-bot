import logging
from config import AI_PROVIDER
import gemini_client
import ollama_client
import claude_client

logger = logging.getLogger(__name__)

# Proveedores disponibles. Cualquier valor que no sea "ollama" ni "claude" usa Gemini,
# igual que antes.
_PROVIDERS = {
    "ollama": ollama_client,
    "claude": claude_client,
    "gemini": gemini_client,
}


def get_provider_module(provider=None):
    """Devuelve el módulo cliente para el proveedor indicado (o el de AI_PROVIDER)."""
    name = (provider or AI_PROVIDER or "").lower()
    return _PROVIDERS.get(name, gemini_client)


def get_ai_client_analyzer():
    """
    Returns the appropriate screenshot analysis function based on the AI_PROVIDER setting.
    """
    module = get_provider_module()
    if module is ollama_client:
        logger.info("Initializing Local AI Client (Ollama)")
    elif module is claude_client:
        logger.info("Initializing Cloud AI Client (Claude)")
    else:
        logger.info("Initializing Cloud AI Client (Gemini)")
    return module.analyze_screenshot


def get_ai_activity_interpreter():
    """
    Returns the appropriate text-only activity interpretation function
    based on the AI_PROVIDER setting.
    """
    return get_provider_module().interpret_activity


def get_ai_daily_summarizer():
    """
    Returns the appropriate daily summary generation function
    based on the AI_PROVIDER setting.
    """
    return get_provider_module().generate_daily_summary


def get_ai_chat_responder():
    """
    Returns the appropriate free-text chat handler for the parent
    based on the AI_PROVIDER setting.
    """
    return get_provider_module().chat_with_parent
