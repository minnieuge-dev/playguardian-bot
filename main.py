import time
import logging
import sys
import os
from config import INTERVAL_MINUTES, USER_PROMPT, LOG_DIR
from screenshot_service import capture_screen, cleanup_old_screenshots
from gemini_client import analyze_screenshot
from telegram_service import send_telegram_alert, send_json_to_telegram

# Configure logging
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "agent.log")),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def run_agent():
    logger.info("Parental Security Agent started.")
    logger.info(f"Interval: {INTERVAL_MINUTES} minutes.")
    
    while True:
        try:
            logger.info("Taking screenshot...")
            image_path = capture_screen()
            
            logger.info("Analyzing with Gemini...")
            result = analyze_screenshot(image_path, USER_PROMPT)
            
            logger.info(f"Analysis complete: {result.get('riesgo')}")
            
            # Send results to Telegram
            send_json_to_telegram(result)
            
            # If alert is true, send a more prominent alert
            if result.get("alerta"):
                send_telegram_alert(result)
            
            # Cleanup
            cleanup_old_screenshots()
            
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
            
        logger.info(f"Sleeping for {INTERVAL_MINUTES} minutes...")
        time.sleep(INTERVAL_MINUTES * 60)

if __name__ == "__main__":
    run_agent()
