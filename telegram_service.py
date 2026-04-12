import logging
import json
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, filters
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from screenshot_service import capture_screen, get_recent_screenshots
from process_service import get_active_window_title, get_visible_window_titles

logger = logging.getLogger(__name__)

class TelegramBotManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(TelegramBotManager, cls).__new__(cls)
            cls._instance.app = None
        return cls._instance

    def initialize(self):
        if not TELEGRAM_BOT_TOKEN:
            logger.warning("TELEGRAM_BOT_TOKEN not found. Bot will not start.")
            return False
            
        self.app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
        
        # Add Handlers
        self.app.add_handler(CommandHandler("start", self._start_command))
        self.app.add_handler(CommandHandler("obtener_captura", self._capture_command))
        self.app.add_handler(CommandHandler("obtener_ultimas_capturas", self._recent_captures_command))
        self.app.add_handler(CommandHandler("programas_abiertos", self._processes_command))
        
        return True

    def _security_check(self, update: Update):
        """Allows only the configured TELEGRAM_CHAT_ID to interact with the bot."""
        if str(update.effective_chat.id) != str(TELEGRAM_CHAT_ID):
            logger.warning(f"Unauthorized access attempt from Chat ID: {update.effective_chat.id}")
            return False
        return True

    async def _start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update): return
        await update.message.reply_text(
            "🛡️ **PlayGuardAI Bot Activo**\n\n"
            "Comandos disponibles:\n"
            "/obtener_captura - Captura de pantalla en tiempo real.\n"
            "/obtener_ultimas_capturas - Envía las últimas 5 capturas.\n"
            "/programas_abiertos - Lista ventanas y procesos actuales."
        )

    async def _capture_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update): return
        await update.message.reply_text("📸 Capturando pantalla...")
        try:
            path = capture_screen()
            with open(path, 'rb') as photo:
                await update.message.reply_photo(photo=photo, caption="Captura en tiempo real.")
        except Exception as e:
            await update.message.reply_text(f"❌ Error al capturar: {e}")

    async def _recent_captures_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update): return
        await update.message.reply_text("📂 Buscando últimas capturas...")
        paths = get_recent_screenshots(limit=5)
        if not paths:
            await update.message.reply_text("No hay capturas recientes para hoy.")
            return
            
        for path in reversed(paths):
            with open(path, 'rb') as photo:
                await update.message.reply_photo(photo=photo)

    async def _processes_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update): return
        active = get_active_window_title()
        visible = get_visible_window_titles()[:10]
        
        msg = (
            f"🖥️ **Estado del Sistema**\n\n"
            f"**Ventana Activa:** {active}\n\n"
            f"**Ventanas Visibles:**\n- " + "\n- ".join(visible)
        )
        await update.message.reply_text(msg)

    async def send_notification(self, message, is_html=True):
        """Sends a proactive notification to the configured Chat ID."""
        if not self.app or not TELEGRAM_CHAT_ID:
            return
        
        parse_mode = "HTML" if is_html else None
        await self.app.bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message, parse_mode=parse_mode)

    async def run(self):
        """Runs the bot polling."""
        if self.app:
            logger.info("Starting Telegram Bot polling...")
            await self.app.initialize()
            await self.app.start()
            await self.app.updater.start_polling()
            # We don't block here so it can run alongside the agent

# Helper functions to maintain compatibility with the rest of the app
# But converted to async
async def send_telegram_alert(analysis_result):
    bot = TelegramBotManager()
    
    riesgo = analysis_result.get("riesgo", "N/A")
    actividad = analysis_result.get("actividad", "N/A")
    motivo = analysis_result.get("motivo", "N/A")
    alerta = "🚨 ALERTA 🚨" if analysis_result.get("alerta") else "✅ Normal"
    
    message = (
        f"{alerta}\n\n"
        f"<b>Riesgo:</b> {riesgo}\n"
        f"<b>Actividad:</b> {actividad}\n"
        f"<b>Motivo:</b> {motivo}"
    )
    await bot.send_notification(message)

async def send_json_to_telegram(analysis_result):
    bot = TelegramBotManager()
    message = f"<code>{json.dumps(analysis_result, indent=2, ensure_ascii=False)}</code>"
    await bot.send_notification(message)
