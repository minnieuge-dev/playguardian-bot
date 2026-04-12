import logging
import json
import asyncio
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, ALERT_RISK_LEVELS, USER_PROMPT
from screenshot_service import capture_screen, get_recent_screenshots
from process_service import (
    get_active_window_title,
    get_visible_window_titles,
    classify_windows,
    get_audit_context,
    close_active_window,
    close_window_by_title,
    lock_workstation,
)
from ai_client_factory import get_ai_activity_interpreter, get_ai_client_analyzer, get_ai_daily_summarizer, get_ai_chat_responder
from memory_service import get_formatted_history
from analytics_service import get_today_stats, format_stats_for_ai, format_stats_for_telegram
from notification_service import notify_child_custom
from app_state import state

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
        self.app.add_handler(CommandHandler("ayuda", self._ayuda_command))
        self.app.add_handler(CommandHandler("analisis_rapido", self._quick_analysis_command))
        self.app.add_handler(CommandHandler("obtener_captura", self._quick_analysis_command)) # Alias histórico
        self.app.add_handler(CommandHandler("programas_abiertos", self._processes_command))
        self.app.add_handler(CommandHandler("resumen", self._daily_summary_command))
        self.app.add_handler(CommandHandler("cerrar_ventana", self._close_window_command))
        self.app.add_handler(CommandHandler("aviso_al_hijo", self._notify_child_command))
        self.app.add_handler(CommandHandler("config_intervalo", self._config_interval_command))
        self.app.add_handler(CommandHandler("shutdown", self._shutdown_command))
        self.app.add_handler(CommandHandler("permitir_juegos", self._permitir_juegos_command))
        self.app.add_handler(CommandHandler("bloquear_juegos", self._bloquear_juegos_command))
        
        # Add free-text handler for chat
        self.app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), self._handle_chat))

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
        await self._send_help_menu(update)

    async def _ayuda_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
        await self._send_help_menu(update)

    async def _send_help_menu(self, update: Update):
        await update.message.reply_text(
            "🛡️ <b>PlayGuardAI — Control Parental Inteligente</b>\n"
            "―――――――――――――――――――――――――\n"
            "Hola! El agente está activo y monitoreando el equipo.\n"
            "Solo recibirás una alerta cuando se detecte algo que requiera tu atención.\n\n"
            "📌 <b>Monitoreo y Reportes:</b>\n"
            "/ayuda — Muestra esta lista de comandos\n"
            "/programas_abiertos — Ver qué está haciendo en vivo (con IA)\n"
            "/analisis_rapido — (o /obtener_captura) Analizar pantalla actual sin enviar imagen\n"
            "/resumen — Resumen estadístico y diagnóstico del día\n\n"
            "🎮 <b>Control Remoto:</b>\n"
            "/shutdown — Bloquea el Windows (pide contraseña para volver)\n"
            "/bloquear_juegos — Activa el Modo Estudio (cierra juegos automáticamente)\n"
            "/permitir_juegos — Desactiva el Modo Estudio\n"
            "/aviso_al_hijo [mensaje] — Enviar cartel a la pantalla\n"
            "/cerrar_ventana — Cierra la app que está usando ahora\n"
            "/config_intervalo [min] — Cambiar frecuencia de monitoreo\n\n"
            "<i>Desarrollado con ❤️ para la seguridad digital de tu familia.</i>",
            parse_mode="HTML",
        )

    async def _quick_analysis_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
        
        # Feedback inicial
        status_msg = await update.message.reply_text("📸 Analizando pantalla con IA (la imagen no se enviará por privacidad)...")
        
        try:
            # 1. Capturar pantalla
            path = capture_screen()
            
            # 2. Preparar contexto para la IA
            audit_context = get_audit_context()
            history_context = get_formatted_history()
            
            formatted_prompt = USER_PROMPT.format(
                audit_context=audit_context,
                history_context=history_context
            )
            
            # 3. Analizar con IA (Gemini/Ollama)
            analyze_screenshot = get_ai_client_analyzer()
            # Ejecutamos en hilo para no bloquear al bot
            result = await asyncio.to_thread(analyze_screenshot, path, formatted_prompt)
            
            # 4. Formatear reporte
            riesgo = result.get("riesgo", "Desconocido")
            actividad = result.get("actividad", "N/A")
            motivo = result.get("motivo", "N/A")
            recomendacion = result.get("recomendacion", "").strip()
            emoji = RISK_EMOJI.get(riesgo, "⚪")
            
            caption = (
                f"🛡️ <b>Análisis de Seguridad — PlayGuardAI</b>\n"
                f"――――――――――――――――――――――――\n\n"
                f"{emoji} <b>Nivel de Riesgo: {riesgo.upper()}</b>\n\n"
                f"📋 <b>Actividad Reconocida:</b>\n{actividad}\n\n"
                f"🔍 <b>Análisis pericial:</b>\n<i>{motivo}</i>\n\n"
            )
            
            if recomendacion:
                caption += f"💡 <b>Sugerencia Pedagógica:</b>\n<i>{recomendacion}</i>\n\n"
                
            caption += (
                f"🔒 <i>Privacidad: La imagen fue analizada y almacenada localmente.</i>\n"
                f"🕐 <i>Análisis a las {datetime.now().strftime('%H:%M:%S')}</i>"
            )
            
            await status_msg.edit_text(caption, parse_mode="HTML")
            
        except Exception as e:
            logger.error(f"Error en comando de análisis rápido: {e}")
            await status_msg.edit_text(f"❌ Error al procesar el análisis: {e}")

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

    async def _daily_summary_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return

        thinking_msg = await update.message.reply_text("📊 Recopilando datos de hoy y generando el resumen...")

        stats = get_today_stats()
        stats_ai_text = format_stats_for_ai(stats)
        
        summarizer = get_ai_daily_summarizer()
        narrative = await asyncio.to_thread(summarizer, stats_ai_text)
        
        telegram_stats = format_stats_for_telegram(stats)
        
        msg = (
            f"📊 <b>Resumen de Actividad de Hoy</b>\n"
            f"――――――――――――――――――――――――\n\n"
            f"📝 <b>En pocas palabras:</b>\n<i>{narrative}</i>\n\n"
            f"⏱️ <b>Tiempo por Categoría:</b>\n{telegram_stats}\n\n"
            f"🔍 Muestras analizadas hoy: {stats['total_entries']} (intervalos de {stats['interval_minutes']}m)"
        )
        
        await thinking_msg.delete()
        await update.message.reply_text(msg, parse_mode="HTML")

    async def _close_window_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
        
        windows = get_visible_window_titles()
        if not windows:
            await update.message.reply_text("No hay ventanas visibles identificadas.")
            return

        # Use only top 15 windows
        top_windows = windows[:15]

        # Present the list if no arg was provided
        if not context.args:
            lines = ["🛑 <b>Selecciona una ventana para cerrar</b>\nEnvía `/cerrar_ventana [número]`:\n"]
            for i, title in enumerate(top_windows, 1):
                # Escape HTML simply just in case title holds < or >
                safe_title = title.replace('<', '&lt;').replace('>', '&gt;')
                lines.append(f"<b>{i}.</b> <code>{safe_title}</code>")
                
            msg = "\n".join(lines)
            await update.message.reply_text(msg, parse_mode="HTML")
            return
            
        # If an arg is provided, try to close by index
        try:
            index = int(context.args[0]) - 1
            if index < 0 or index >= len(top_windows):
                await update.message.reply_text("❌ Número inválido. Usa `/cerrar_ventana` para ver la lista.")
                return
                
            target_title = top_windows[index]
            success = close_window_by_title(target_title)
            
            if success:
                await update.message.reply_text(
                    f"✅ <b>Acción ejecutada:</b>\nSe ha forzado el cierre de la ventana:\n<code>{target_title}</code>", 
                    parse_mode="HTML"
                )
            else:
                await update.message.reply_text(f"❌ No se pudo cerrar: <code>{target_title}</code> (podría haberse cerrado sola o requiere permisos).", parse_mode="HTML")
                
        except ValueError:
            await update.message.reply_text("❌ Por favor ingresa el número de la ventana que quieres cerrar.")

    async def _notify_child_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
            
        if not context.args:
            await update.message.reply_text("⚠️ Debes incluir un mensaje. Ejemplo:\n/aviso_al_hijo Ya es hora de cenar")
            return
            
        message = " ".join(context.args)
        notify_child_custom(message)
        await update.message.reply_text(f"✅ Mensaje enviado a la pantalla:\n<i>\"{message}\"</i>", parse_mode="HTML")

    async def _config_interval_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
            
        if not context.args:
            await update.message.reply_text(f"⏳ El intervalo actual es de <b>{state.get('interval_minutes', 5)} minutos</b>.\nPara cambiarlo usa: /config_intervalo [minutos]", parse_mode="HTML")
            return
            
        try:
            new_val = int(context.args[0])
            if new_val < 1:
                raise ValueError()
            state["interval_minutes"] = new_val
            await update.message.reply_text(f"✅ Intervalo de monitoreo actualizado a <b>{new_val} minutos</b>.\nAplicará a partir del próximo ciclo.", parse_mode="HTML")
        except ValueError:
            await update.message.reply_text("❌ Por favor ingresa un número entero positivo mayor a 0.")

    async def _shutdown_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
        lock_workstation()
        await update.message.reply_text("🔒 <b>Sesión Bloqueada</b>\nSe ha forzado el bloqueo del equipo (requiere contraseña).", parse_mode="HTML")

    async def _permitir_juegos_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
        state["block_games"] = False
        await update.message.reply_text("🎮 <b>Modo Estudio Desactivado</b>\nLos juegos ya no se cerrarán automáticamente.", parse_mode="HTML")

    async def _bloquear_juegos_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
        state["block_games"] = True
        await update.message.reply_text("📚 <b>Modo Estudio Activado</b>\nCualquier juego que se abra (o esté abierto) se cerrará rápido.", parse_mode="HTML")

    async def _handle_chat(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._security_check(update):
            return
            
        user_text = update.message.text
        
        # Send thinking feedback
        thinking_msg = await update.message.reply_text("💬 <i>Escribiendo...</i>", parse_mode="HTML")
        
        try:
            # Prepare context
            audit_context = get_audit_context()
            history_context = get_formatted_history()
            
            responder = get_ai_chat_responder()
            ai_response = await asyncio.to_thread(responder, user_text, audit_context, history_context)
            
            await thinking_msg.delete()
            await update.message.reply_text(ai_response, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Error handling chat message: {e}")
            await thinking_msg.edit_text("❌ Ocurrió un error al procesar tu consulta.")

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
    recomendacion = analysis_result.get("recomendacion", "").strip()
    emoji = RISK_EMOJI.get(riesgo, "⚪")
    timestamp = datetime.now().strftime("%H:%M:%S")

    caption = (
        f"🚨 <b>ALERTA DE SEGURIDAD — PlayGuardAI</b>\n\n"
        f"{emoji} <b>Nivel de Riesgo: {riesgo.upper()}</b>\n\n"
        f"📋 <b>Actividad detectada:</b>\n{actividad}\n\n"
        f"🔍 <b>Motivo:</b>\n{motivo}\n\n"
    )
    
    if recomendacion:
        caption += f"💡 <b>Sugerencia:</b>\n<i>{recomendacion}</i>\n\n"
        
    caption += (
        f"🔒 <i>Imagen almacenada localmente de forma segura.</i>\n"
        f"🕐 <i>Detectado a las {timestamp}</i>"
    )

    await bot.send_notification(caption)
