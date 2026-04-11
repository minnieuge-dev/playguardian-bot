import logging
import sys
import os
import time
from dotenv import load_dotenv
from config import USER_PROMPT, LOG_DIR
from screenshot_service import capture_screen
from gemini_client import analyze_screenshot
from telegram_service import send_json_to_telegram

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
    
    # Check if API Key is set
    if not os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY") == "your_gemini_api_key_here":
        logger.error("❌ ERROR: Debes configurar tu GEMINI_API_KEY en el archivo .env")
        return

    logger.info("🚀 Iniciando prueba única...")
    logger.info("⏳ Tienes 5 segundos para minimizar tus ventanas...")
    time.sleep(5)
    
    try:
        logger.info("📸 Capturando pantalla...")
        image_path = capture_screen()
        logger.info(f"✅ Captura guardada en: {image_path}")
        
        logger.info("🧠 Enviando a Gemini para análisis...")
        result = analyze_screenshot(image_path, USER_PROMPT)
        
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
