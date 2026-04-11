# PlayGuardAI - Agente de Seguridad Parental (MVP)

Sistema de monitoreo de seguridad para menores que toma capturas de pantalla periódicas y las analiza usando inteligencia artificial (Gemini) para detectar contenido de riesgo.

## Características Principales
- **Captura Automática**: Cada 5 minutos (configurable en `config.py`).
- **Análisis de Contexto con IA**: Utiliza **Gemini 2.5 Flash** para entender qué está pasando realmente en la pantalla (evitando los falsos positivos del OCR simple).
- **Categorías de Riesgo**: Violencia, Contenido Adulto, Ciberbullying, Privacidad y Ocio Excesivo.
- **Alertas a Telegram**: Notificaciones en tiempo real al padre con el nivel de riesgo, motivo y palabras detectadas.
- **Seguridad y Logs**: Registro detallado de actividad en la carpeta `/logs`.

## Requisitos del Sistema (Linux)
Antes de empezar, instala las dependencias de captura y entorno:
```bash
sudo apt update && sudo apt install python3-venv scrot python3-tk tesseract-ocr tesseract-ocr-spa
```

## Instalación y Configuración
1. **Clonar el proyecto** y entrar a la carpeta.
2. **Crear Entorno Virtual**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Configurar Credenciales**:
   Crea un archivo `.env` basado en `.env.example`:
   ```env
   GEMINI_API_KEY=tu_clave_de_pago
   TELEGRAM_BOT_TOKEN=token_de_tu_bot
   TELEGRAM_CHAT_ID=tu_id_de_chat
   ```

## Uso del Sistema
- **Prueba de Funcionamiento**: `python3 test_agent.py`
  *(Tiene una espera de 5 segundos para que te dé tiempo de minimizar las ventanas y probar una pantalla "real").*
- **Agente en Segundo Plano**: `python3 main.py`
- **Modo Offline (Plan B)**: Si no hay internet o falla la API, el sistema incluye un `ocr_client.py` que permite detectar palabras clave localmente.

## Notas de Desarrollo (Handover)
- **Modelo Utilizado**: Se validó que para este entorno y clave de API, el modelo funcional es `gemini-2.5-flash`.
- **Falsos Positivos**: El paso de OCR simple a Gemini fue crucial para evitar alertas incorrectas (ej: confundir "Perro Adulto" con contenido prohibido).
- **Logs**: Revisa `logs/agent.log` para depuración de largo plazo.
