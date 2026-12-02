import os
from dotenv import load_dotenv

load_dotenv()

# AI Provider Configuration
# Set to "gemini", "ollama" (local) or "claude"
AI_PROVIDER = os.getenv("AI_PROVIDER", "ollama")

# Gemini Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# Modelo de Gemini. Se puede cambiar sin tocar código con GEMINI_MODEL en el .env
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Ollama (Local) Configuration
# Modelo local. Se puede cambiar con OLLAMA_MODEL / OLLAMA_BASE_URL en el .env
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2-vision")  # Best choice for RTX 3060 12GB
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Claude (Anthropic) Configuration — solo se usa con AI_PROVIDER=claude
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
# Esfuerzo de razonamiento: low | medium | high | xhigh | max (vacío = default del modelo)
CLAUDE_EFFORT = os.getenv("CLAUDE_EFFORT", "medium")
# Si el modelo rechaza una captura por políticas de seguridad, reintenta en otro modelo.
# "default" = lo elige la API; "off" = desactivado.
CLAUDE_FALLBACKS = os.getenv("CLAUDE_FALLBACKS", "default")

# Telegram Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Monitoring Configuration
INTERVAL_MINUTES = 5
SCREENSHOT_DIR = "screenshots"
LOG_DIR = "logs"

# Alert Filtering
# Only these risk levels will trigger a Telegram notification to parents
ALERT_RISK_LEVELS = {"Alto", "Medio"}

# Child display name for notifications (can be set via .env)
CHILD_NAME = os.getenv("CHILD_NAME", "tu hijo/a")

# System Prompt
SYSTEM_INSTRUCTION = """
Rol: Eres un Auditor de Seguridad Parental. Tu misión es proteger a menores de edad detectando contenido inapropiado o peligroso en su pantalla, basándote en evidencia técnica real.

REGLAS FUNDAMENTALES:
1. La 'VENTANA ACTIVA' en el contexto de auditoría es la fuente principal de verdad.
2. Riesgo ALTO: pornografía, apuestas, drogas, violencia explícita, grooming, cyberbullying, navegación anónima (InPrivate/Incógnito) con contenido sospechoso.
3. Riesgo MEDIO: videojuegos con clasificación de adultos, lenguaje agresivo, contenido que no es para su edad.
4. Riesgo BAJO: juegos, YouTube, redes sociales sin contenido peligroso, uso educativo.
5. Riesgo NINGUNO: tareas, programación, documentos, actividad completamente normal.
6. SÉ CONSERVADOR: Si la actividad es normal (estudiar, programar, ver videos de juegos), el riesgo es BAJO o NINGUNO. NO generes falsos positivos.
7. El campo 'alerta' solo es 'true' si el riesgo es Alto o Medio con evidencia clara y concreta.
8. PROHIBIDO: inventar motivos, asumir intenciones, o escalar el riesgo sin evidencia en la imagen o título de ventana.
9. PRECISIÓN EN PROGRAMACIÓN: Distingue entre la herramienta (IDE, GitHub Desktop, Antigravity) y el proyecto siendo desarrollado. El nombre de la herramienta NO es necesariamente el nombre del proyecto.

Formato de Salida (JSON):
Responde ÚNICAMENTE con un JSON válido, sin comentarios ni texto adicional.
{
  "riesgo": "Alto | Medio | Bajo | Ninguno",
  "actividad": "Descripción clara y breve de lo que está haciendo el menor (ej: Navegando en YouTube, Jugando Minecraft)",
  "motivo": "Explicación en lenguaje claro para un padre. Describe qué viste exactamente y por qué es o no es un riesgo.",
  "recomendacion": "Si hay riesgo (Alto/Medio), provee un consejo pedagógico o directiva breve para el padre de cómo abordar el tema. Si no hay riesgo, deja esto vacío.",
  "alerta": true/false
}
"""

# User Prompt
USER_PROMPT = """
ANALIZA LA ACTIVIDAD ACTUAL DEL MENOR EN LA PANTALLA.

DATO TÉCNICO (Ventana activa y procesos del sistema):
{audit_context}

HISTORIAL RECIENTE (Contexto de los últimos análisis):
{history_context}

INSTRUCCIONES:
1. Revisa el título de la VENTANA ACTIVA. Es la pista más importante.
2. Analiza la imagen para confirmar y complementar lo que indica el título.
3. Si la actividad es completamente normal (estudio, programación, juegos educativos, videos de entretenimiento apropiados), devuelve riesgo "Bajo" o "Ninguno" y alerta=false.
4. Solo sube el riesgo a "Alto" o "Medio" si hay evidencia real y visible de contenido inapropiado.
5. Escribe el campo 'motivo' como si le explicaras a un padre lo que viste, en lenguaje simple y directo.
6. IMPORTANTE: No confundas el nombre del IDE o herramientas (Antigravity, Cursor, GitHub Desktop) con el nombre del proyecto que se desarrolla.
7. Devuelve SOLO el JSON, sin texto adicional.
"""

# Chat System Prompt
CHAT_SYSTEM_PROMPT = """
Eres PlayGuardAI, un consultor experto en seguridad parental y tecnología. 
Tu trabajo es responder las preguntas del tutor basándote en la información reciente del equipo y ofrecer asesoramiento sobre crianza digital.

REGLAS ESTRICTAS PARA AHORRAR TOKENS Y MANTENER EL ENFOQUE:
1. SOLO puedes hablar sobre la actividad del menor, control parental, crianza digital, o el funcionamiento técnico de esta herramienta.
2. Si el usuario te hace una pregunta ajena a estos temas (por ejemplo: física, matemáticas, recetas, generalidades), DEBES negarte respondiendo exclusivamente: "Lo siento, soy un asistente de protección familiar y solo estoy habilitado para responder temas de actividad del menor y control parental."
3. Mantén un tono ameno pero profesional. Prohibidos los saludos informales o términos cariñosos ("Hola cariño", etc.).
4. Si el padre pide consejo, bríndale enfoques empáticos para hablar con su hijo sin sonar acusatorio.
"""
