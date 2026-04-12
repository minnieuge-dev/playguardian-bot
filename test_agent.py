import logging
import sys
import os
import time
from dotenv import load_dotenv
from config import USER_PROMPT, LOG_DIR, AI_PROVIDER
from screenshot_service import capture_screen
from ai_client_factory import get_ai_client_analyzer
from telegram_service import send_json_to_telegram
from process_service import get_audit_context
from memory_service import save_to_history, get_formatted_history

# Configure logging to console and file
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "test.log")),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def test_single_run():
    load_dotenv()
    
    # Check if Provider is set
    if AI_PROVIDER.lower() == "gemini":
        if not os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY") == "your_gemini_api_key_here":
            logger.error("❌ ERROR: Debes configurar tu GEMINI_API_KEY en el archivo .env para usar Gemini")
            return
    
    logger.info(f"🚀 Iniciando prueba única usando Proveedor: {AI_PROVIDER}...")

    logger.info("🚀 Iniciando prueba única...")
    logger.info("⏳ Tienes 5 segundos para minimizar tus ventanas...")
    time.sleep(5)
    
    try:
        logger.info("📸 Capturando pantalla...")
        image_path = capture_screen()
        logger.info(f"✅ Captura guardada en: {image_path}")
        
        logger.info(f"🧠 Consultando IA ({AI_PROVIDER})...")
        analyze_screenshot = get_ai_client_analyzer()
        
        # Get Contexts
        audit_context = get_audit_context()
        history_context = get_formatted_history()
        
        logger.info("📋 Datos de Auditoría recopilados:")
        print(audit_context)
        
        logger.info("📜 Historial de Sesión (Memoria):")
        print(history_context)
        
        formatted_prompt = USER_PROMPT.format(
            audit_context=audit_context,
            history_context=history_context
        )
        
        result = analyze_screenshot(image_path, formatted_prompt)
        
        # Save to memory (even in test)
        save_to_history(result)
        
        logger.info("📊 RESULTADO DEL ANÁLISIS:")
        import json
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
        # Opcionalmente enviar a telegram si está configurado
        if os.getenv("TELEGRAM_BOT_TOKEN"):
            logger.info("📤 Enviando resultado a Telegram...")
            send_json_to_telegram(result)
        
    except Exception as e:
        logger.error(f"❌ Error durante la prueba: {e}")

if __name__ == "__main__":
    test_single_run()
