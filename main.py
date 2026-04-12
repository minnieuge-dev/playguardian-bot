import asyncio
import logging
import sys
import os
import signal
import subprocess
from config import USER_PROMPT, LOG_DIR, ALERT_RISK_LEVELS
from app_state import state
from screenshot_service import capture_screen, cleanup_old_screenshots
from ai_client_factory import get_ai_client_analyzer
from telegram_service import send_alert_to_telegram, TelegramBotManager
from process_service import get_audit_context, get_game_windows, close_window_by_title, kill_game_processes
from memory_service import save_to_history, get_formatted_history
from notification_service import notify_child_capture, notify_child_startup, notify_child_game_blocked

# Configure logging
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "agent.log")),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


async def monitoring_loop():
    """
    Main loop for periodic monitoring.
    - Takes a screenshot and notifies the child every cycle.
    - Only alerts parents when risk is Alto or Medio (alerta=true).
    """
    logger.info("Monitoring Agent loop started.")

    while True:
        try:
            logger.info("Taking screenshot for periodic analysis...")
            image_path = capture_screen()

            # ── Transparency: always notify the child that a capture was taken ──
            notify_child_capture()

            # Get the appropriate analyzer (Local or Cloud)
            analyze_screenshot = get_ai_client_analyzer()

            # Build contexts
            audit_context = get_audit_context()
            history_context = get_formatted_history()

            formatted_prompt = USER_PROMPT.format(
                audit_context=audit_context,
                history_context=history_context,
            )

            logger.info("Analyzing with AI...")
            # Run in thread to keep the event loop (and the bot) responsive
            result = await asyncio.to_thread(analyze_screenshot, image_path, formatted_prompt)

            # Save to session memory
            save_to_history(result)

            riesgo = result.get("riesgo", "Ninguno")
            alerta = result.get("alerta", False)

            logger.info(f"Analysis complete — Risk: {riesgo} | Alert: {alerta}")

            # ── Smart alerting: only notify parents when there is a real risk ──
            if riesgo in ALERT_RISK_LEVELS and alerta:
                logger.info("⚠️  Risk detected — Sending alert with screenshot to Telegram.")
                await send_alert_to_telegram(result, image_path)
            else:
                logger.info(f"✅ Risk [{riesgo}] — No alert. Parents are not disturbed.")

            # Cleanup old screenshots
            cleanup_old_screenshots()

        except Exception as e:
            logger.error(f"Error in monitoring loop: {e}")

        current_interval = state.get("interval_minutes", 5)
        logger.info(f"Sleeping for {current_interval} minutes...")
        await asyncio.sleep(current_interval * 60)


async def game_blocker_loop():
    """
    Background loop that continuously checks if 'block_games' study mode is active.
    If active, it kills any game windows it finds.
    """
    logger.info("Game blocker loop initialized (Study Mode ready).")
    while True:
        try:
            if state.get("block_games"):
                # 1. Kill visible game windows
                game_titles = get_game_windows()
                for title in game_titles:
                    logger.info(f"Study Mode Active 📚 — Forcing game strictly closed: {title}")
                    close_window_by_title(title)
                    notify_child_game_blocked(title)
                
                # 2. Kill background gaming services/launchers
                killed_procs = kill_game_processes()
                for proc in killed_procs:
                    logger.info(f"Study Mode Active 📚 — Terminated background service: {proc}")
                    notify_child_game_blocked(proc)
        except Exception as e:
            logger.error(f"Error in game blocker loop: {e}")
        
        # Fast 10-second polling for game killer
        await asyncio.sleep(10)


def send_panic_alert():
    """
    Synchronous emergency alert for when the process is terminating.
    Used during signal handling.
    """
    bot = TelegramBotManager()
    if bot.app:
        # We run this synchronously since the loop might be closing
        alert_msg = "⚠️ <b>ALERTA DE SEGURIDAD:</b> El sistema PlayGuardAI en este equipo ha sido <u>cerrado manualmente</u> o el equipo se está apagando."
        try:
            # We use a trick to send without needing the full async loop if possible, 
            # or just log it if we are already out.
            asyncio.run(bot.send_notification(alert_msg))
        except:
            logger.error("Could not send panic alert to Telegram (System closing).")

def handle_exit_signal(sig, frame):
    logger.warning(f"Termination signal received ({sig}). Sending panic alert...")
    send_panic_alert()
    sys.exit(0)

def ensure_vigilante():
    """Starts the vigilante.py companion if it's not running."""
    import psutil
    is_running = False
    for proc in psutil.process_iter(['cmdline']):
        try:
            cmdline = proc.info.get('cmdline')
            if cmdline and any("vigilante.py" in arg for arg in cmdline):
                is_running = True
                break
        except:
            continue
    
    if not is_running:
        logger.info("Vigilante companion not found. Launching secondary protection...")
        try:
            # Launch without window
            subprocess.Popen([sys.executable.replace("python.exe", "pythonw.exe"), "vigilante.py"], 
                             creationflags=0x08000000) # CREATE_NO_WINDOW
        except Exception as e:
            logger.error(f"Failed to launch vigilante: {e}")

async def main():
    logger.info("PlayGuardAI — Parental Security Agent starting...")

    # Register exit signals
    signal.signal(signal.SIGINT, handle_exit_signal)
    signal.signal(signal.SIGTERM, handle_exit_signal)

    # Ensure watchdog is alive
    ensure_vigilante()

    # Initialize and start Telegram bot
    bot_manager = TelegramBotManager()
    if bot_manager.initialize():
        await bot_manager.run()
        logger.info("Telegram Bot is online.")
    else:
        logger.error("Failed to initialize Telegram Bot. Check your .env file.")

    # Notify the child that monitoring has started
    notify_child_startup()

    # Start monitoring and blocking loops concurrently
    await asyncio.gather(
        monitoring_loop(),
        game_blocker_loop()
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Agent stopped by user.")
