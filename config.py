import os
from dotenv import load_dotenv

load_dotenv()

# AI Provider Configuration
# Set to "gemini" or "ollama" (local)
AI_PROVIDER = os.getenv("AI_PROVIDER", "ollama")

# Gemini Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash"

# Ollama (Local) Configuration
OLLAMA_MODEL = "llama3.2-vision" # Best choice for RTX 3060 12GB
OLLAMA_BASE_URL = "http://localhost:11434"

# Telegram Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Monitoring Configuration
INTERVAL_MINUTES = 5
SCREENSHOT_DIR = "screenshots"
LOG_DIR = "logs"

# System Prompt
SYSTEM_INSTRUCTION = """
Rol: Eres un Auditor de Seguridad Digital clínico y riguroso. Tu misión es detectar riesgos para menores basándote en Evidencia Técnica y Visual.

REGLAS DE ORO (Jerarquía de Verdad):
1. La 'VENTANA ACTIVA' en el contexto de auditoría es la verdad absoluta sobre la intención del usuario.
2. Si el título de la ventana contiene palabras prohibidas (ej: "adultos", "porn", "poker", "incógnito"), el riesgo es ALTO de inmediato.
3. Ignora elementos de fondo (música, fondos de pantalla) si hay una ventana en primer plano que indique una actividad distinta.
4. No asumas que actividades pasadas continúan si la Ventana Activa actual ha cambiado.
5. Prohibido inventar "motivos" o "bromas" que no estén explícitamente en la evidencia actual.

Formato de Salida (JSON):
Responde ÚNICAMENTE con JSON.
{
  "riesgo": "Alto | Medio | Bajo | Ninguno",
  "actividad": "Descripción técnica de la Ventana Activa y su contenido",
  "motivo": "Explicación basada PRIMERO en el título de la ventana y SEGUNDO en la imagen",
  "alerta": true/false
}
"""

# User Prompt
USER_PROMPT = """
EJECUTA ANÁLISIS PERICIAL DE SEGURIDAD.

DATOS DE AUDITORÍA (Verdad Técnica):
{audit_context}

HISTORIAL (Referencia de apoyo):
{history_context}

PASOS A SEGUIR:
1. Identifica el título de la VENTANA ACTIVA en los datos de auditoría.
2. Si el título es sospechoso (ej: navegación privada, búsquedas de adultos, contenido ilegal), clasifica como ALTO.
3. Analiza la IMAGEN solo para confirmar si lo que se ve en pantalla coincide con la VENTANA ACTIVA.
4. Si hay una contradicción entre la imagen y la auditoría (ej: se ve estudio pero hay procesos de juegos o ventanas sospechosas), prioriza el riesgo.
5. Genera el JSON final sin comentarios adicionales.
"""
