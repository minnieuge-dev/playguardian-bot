import asyncio
import logging
import sys
import os
from config import INTERVAL_MINUTES, USER_PROMPT, LOG_DIR
from screenshot_service import capture_screen, cleanup_old_screenshots
from ai_client_factory import get_ai_client_analyzer
from telegram_service import send_telegram_alert, send_json_to_telegram, TelegramBotManager
from process_service import get_audit_context
from memory_service import save_to_history, get_formatted_history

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

async def monitoring_loop():
    """
    Main loop for periodic monitoring.
    """
    logger.info("Monitoring Agent loop started.")
    
    while True:
        try:
            logger.info("Taking screenshot for periodic analysis...")
            image_path = capture_screen()
            
            # Get the appropriate analyzer (Local or Cloud)
            analyze_screenshot = get_ai_client_analyzer()
            
            # Get Contexts (Audit and History)
            audit_context = get_audit_context()
            history_context = get_formatted_history()
            
            formatted_prompt = USER_PROMPT.format(
                audit_context=audit_context,
                history_context=history_context
            )
            
            logger.info("Analyzing with IA...")
            # Use to_thread to keep the event loop (and the bot) responsive during heavy analysis
            result = await asyncio.to_thread(analyze_screenshot, image_path, formatted_prompt)
            
            # Save to memory
            save_to_history(result)
            
            logger.info(f"Analysis complete: {result.get('riesgo')}")
            
            # Send results to Telegram (Async)
            await send_json_to_telegram(result)
            
            # If alert is true, send a more prominent alert
            if result.get("alerta"):
                await send_telegram_alert(result)
            
            # Cleanup
            cleanup_old_screenshots()
            
        except Exception as e:
            logger.error(f"Error in monitoring loop: {e}")
            
        logger.info(f"Sleeping for {INTERVAL_MINUTES} minutes...")
        await asyncio.sleep(INTERVAL_MINUTES * 60)

async def main():
    logger.info("Parental Security Agent (Pro) starting...")
    
    # Initialize and Start Bot
    bot_manager = TelegramBotManager()
    if bot_manager.initialize():
        # Start bot in background (non-blocking)
        await bot_manager.run()
        logger.info("Telegram Bot is online.")
    else:
        logger.error("Failed to initialize Telegram Bot. Check your .env file.")

    # Start the monitoring loop and keep the program running
    await monitoring_loop()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Agent stopped by user.")
