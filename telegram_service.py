import requests
import logging
import json
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

logger = logging.getLogger(__name__)

def send_telegram_alert(analysis_result):
    """
    Sends the analysis results to a Telegram bot.
    """
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.warning("Telegram configuration missing. Skipping alert.")
        return False
    
    # Format message
    riesgo = analysis_result.get("riesgo", "N/A")
    actividad = analysis_result.get("actividad", "N/A")
    motivo = analysis_result.get("motivo", "N/A")
    palabras = ", ".join(analysis_result.get("palabras_detectadas", []))
    alerta = "🚨 ALERTA 🚨" if analysis_result.get("alerta") else "✅ Normal"
    
    message = (
        f"{alerta}\n\n"
        f"<b>Riesgo:</b> {riesgo}\n"
        f"<b>Actividad:</b> {actividad}\n"
        f"<b>Motivo:</b> {motivo}\n"
        f"<b>Palabras:</b> {palabras}"
    )
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return True
    except Exception as e:
        logger.error(f"Error sending Telegram message: {e}")
        return False

def send_json_to_telegram(analysis_result):
    """
    Sends the raw JSON to Telegram (as requested for bot processing).
    """
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False
        
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": f"<code>{json.dumps(analysis_result, indent=2, ensure_ascii=False)}</code>",
        "parse_mode": "HTML"
    }
    
    try:
        requests.post(url, json=payload)
        return True
    except:
        return False
