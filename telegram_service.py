import logging
import json
import asyncio
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, filters
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, ALERT_RISK_LEVELS
from screenshot_service import capture_screen, get_recent_screenshots
from process_service import (
    get_active_window_title,
    get_visible_window_titles,
    classify_windows,
    get_audit_context,
)
from ai_client_factory import get_ai_activity_interpreter

logger = logging.getLogger(__name__)

# Emoji map for risk levels
RISK_EMOJI = {
    "Alto": "🔴",
    "Medio": "🟡",
    "Bajo": "🟢",
    "Ninguno": "✅",
    "Desconocido": "⚪",
}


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
        if not self._security_check(update):
            return
        await update.message.reply_text(
            "🛡️ <b>PlayGuardAI — Control Parental Inteligente</b>\n"
            "―――――――――――――――――――――――――\n"
            "Hola! El agente está activo y monitoreando el equipo.\n"
            "Solo recibirás una alerta cuando se detecte algo que requiera tu atención.\n\n"
            "📌 <b>Comandos disponibles:</b>\n"
            "/programas_abiertos — Ver qué está haciendo ahora\n"
            "/obtener_captura — Ver la pantalla en tiempo real\n"
            "/obtener_ultimas_capturas — Últimas 5 capturas del día\n\n"
            "<i>Desarrollado con ❤️ para la seguridad digital de tu familia.</i>",
            parse_mode="HTML",
        )

    async def _capture_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
        await update.message.reply_text("📸 Capturando pantalla...")
        try:
            path = capture_screen()
            with open(path, "rb") as photo:
                await update.message.reply_photo(
                    photo=photo,
                    caption=f"📸 Captura en tiempo real — {datetime.now().strftime('%H:%M:%S')}",
                )
        except Exception as e:
            await update.message.reply_text(f"❌ Error al capturar: {e}")

    async def _recent_captures_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
        await update.message.reply_text("📂 Buscando últimas capturas...")
        paths = get_recent_screenshots(limit=5)
        if not paths:
            await update.message.reply_text("No hay capturas recientes para hoy.")
            return

        for path in reversed(paths):
            ts = datetime.fromtimestamp(
                __import__("os").path.getctime(path)
            ).strftime("%H:%M:%S")
            with open(path, "rb") as photo:
                await update.message.reply_photo(photo=photo, caption=f"🕐 {ts}")

    async def _processes_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return

        # Send immediate feedback while AI thinks
        thinking_msg = await update.message.reply_text(
            "🧠 Consultando a la IA... esto puede tardar unos segundos."
        )

        active = get_active_window_title()
        visible = get_visible_window_titles()
        top_windows = visible[:12]
        audit_data = get_audit_context()

        # ── AI-powered interpretation (runs in thread to not block the bot) ──
        interpreter = get_ai_activity_interpreter()
        ai_summary = await asyncio.to_thread(interpreter, audit_data)

        # Classify visible windows into friendly labels (static, for the app list)
        classified = classify_windows(top_windows)
        classified_map = {title: label for title, label in classified}

        lines = []
        for title in top_windows:
            if title in classified_map:
                lines.append(classified_map[title])
            elif title.strip():
                lines.append(f"🔹 {title}")

        seen, unique_lines = set(), []
        for line in lines:
            if line not in seen:
                seen.add(line)
                unique_lines.append(line)

        timestamp = datetime.now().strftime("%H:%M:%S")

        msg = (
            f"📱 <b>Reporte de Actividad Actual</b>\n"
            f"――――――――――――――――――――――――\n\n"
            f"🧠 <b>Interpretación de la IA:</b>\n<i>{ai_summary}</i>\n\n"
            f"💻 <b>Ventana activa ahora mismo:</b>\n<code>{active}</code>\n\n"
            f"📂 <b>Aplicaciones detectadas:</b>\n"
            + "\n".join(f"  {line}" for line in unique_lines)
            + f"\n\n🕐 <i>Consultado a las {timestamp}</i>"
        )

        # Delete the "thinking" message and send the final report
        await thinking_msg.delete()
        await update.message.reply_text(msg, parse_mode="HTML")

    async def send_notification(self, message: str, is_html: bool = True):
        """Sends a proactive text notification to the configured Chat ID."""
        if not self.app or not TELEGRAM_CHAT_ID:
            return
        parse_mode = "HTML" if is_html else None
        await self.app.bot.send_message(
            chat_id=TELEGRAM_CHAT_ID, text=message, parse_mode=parse_mode
        )

    async def send_photo_notification(self, photo_path: str, caption: str):
        """Sends a photo to the configured Chat ID with an HTML caption."""
        if not self.app or not TELEGRAM_CHAT_ID:
            return
        try:
            with open(photo_path, "rb") as photo:
                await self.app.bot.send_photo(
                    chat_id=TELEGRAM_CHAT_ID,
                    photo=photo,
                    caption=caption,
                    parse_mode="HTML",
                )
        except Exception as e:
            logger.error(f"Error sending photo to Telegram: {e}")

    async def run(self):
        """Runs the bot polling in the background (non-blocking)."""
        if self.app:
            logger.info("Starting Telegram Bot polling...")
            await self.app.initialize()
            await self.app.start()
            await self.app.updater.start_polling()


# ─────────────────────────────────────────────
#  Public helper used by main.py
# ─────────────────────────────────────────────

async def send_alert_to_telegram(analysis_result: dict, image_path: str | None = None):
    """
    Sends a formatted, human-readable alert to the parents' Telegram chat.
    Includes the screenshot as a photo if `image_path` is provided.
    Only call this function when riesgo is in ALERT_RISK_LEVELS.
    """
    bot = TelegramBotManager()

    riesgo = analysis_result.get("riesgo", "Desconocido")
    actividad = analysis_result.get("actividad", "No determinada")
    motivo = analysis_result.get("motivo", "Sin información adicional")
    emoji = RISK_EMOJI.get(riesgo, "⚪")
    timestamp = datetime.now().strftime("%H:%M:%S")

    caption = (
        f"🚨 <b>ALERTA DE SEGURIDAD — PlayGuardAI</b>\n\n"
        f"{emoji} <b>Nivel de Riesgo: {riesgo.upper()}</b>\n\n"
        f"📋 <b>Actividad detectada:</b>\n{actividad}\n\n"
        f"🔍 <b>Motivo:</b>\n{motivo}\n\n"
        f"🕐 <i>Detectado a las {timestamp}</i>"
    )

    if image_path:
        await bot.send_photo_notification(photo_path=image_path, caption=caption)
    else:
        await bot.send_notification(caption)
