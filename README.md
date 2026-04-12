# PlayGuardAI - Agente de Seguridad Parental (Pro)

Sistema de monitoreo de seguridad para menores que utiliza **Inteligencia Artificial Multimodal** para analizar el contexto digital, cruzando capturas de pantalla con auditoría de procesos del sistema en tiempo real.

## 🚀 Características Principales

- **Análisis Híbrido (Visión + Auditoría)**: El sistema detecta no solo lo que se ve en pantalla, sino también la ventana activa y los procesos en ejecución (ej: detecta una búsqueda de "casinos" incluso si la ventana está minimizada).
- **Dualidad de IA (Cloud & Local)**:
  - **Cloud**: Integración con **Gemini 2.5 Flash** (SDK `google-genai`) para máxima potencia.
  - **Local (Privacidad Total)**: Soporte para **Llama 3.2 Vision** (11B) vía **Ollama**, aprovechando la aceleración por GPU (optimizado para RTX 3060 12GB).
- **Memoria de Sesión**: Almacena un historial descriptivo de los últimos 30 minutos de actividad para detectar patrones complejos como sarcasmo, ironía o ciberbullying.
- **Almacenamiento Estructurado**: Las capturas se organizan automáticamente en carpetas por fecha (`screenshots/YYYY-MM-DD/`) con una política de retención de 7 días.
- **Alertas en Tiempo Real**: Notificaciones inteligentes vía Telegram con nivel de riesgo, actividad detectada y motivo técnico.

## 🛠️ Requisitos del Sistema

### General
- Python 3.10+
- Tesseract OCR (para fallback offline)

### Para Modo Local (Recomendado)
- **Ollama** instalado y corriendo.
- Modelo descargado: `ollama pull llama3.2-vision`.
- GPU con 8GB+ de VRAM (Probado en RTX 3060 12GB).

## 📦 Instalación y Configuración

1. **Clonar el proyecto** y entrar a la carpeta.
2. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Configurar Credenciales**:
   Crea un archivo `.env` basado en `.env.example`:
   ```env
   GEMINI_API_KEY=tu_clave_gemini
   TELEGRAM_BOT_TOKEN=token_de_tu_bot
   TELEGRAM_CHAT_ID=tu_id_de_chat
   AI_PROVIDER=ollama  # O "gemini"
   ```

## 🎮 Uso del Sistema

### Modo de Prueba (Recomendado para verificar IA)
```bash
python test_agent.py
```
*Captura una sola imagen, realiza el análisis de auditoría y muestra el JSON resultante en consola.*

### Ejecución del Agente (Segundo Plano)
```bash
python main.py
```
*Inicia el ciclo de monitoreo continuo según el intervalo definido en `config.py`.*

## 🏗️ Arquitectura de Seguridad

El agente sigue una **"Jerarquía de Verdad"**:
1. **Verdad Técnica**: Se obtiene el título de la Ventana Activa y se analiza por palabras clave (ej: "incógnito", "adultos").
2. **Verdad Visual**: La IA analiza la imagen para confirmar la actividad o detectar riesgos visuales (armas, gore, apuestas).
3. **Contexto Temporal**: Se revisan los antecedentes recientes para detectar cambios bruscos de comportamiento.

---
**Desarrollado como sistema de protección activa para entornos digitales seguros.**
