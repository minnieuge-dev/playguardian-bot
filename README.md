# PlayGuardIAn - Agente de Seguridad Parental (Pro) 🛡️

Sistema de monitoreo de seguridad para menores que utiliza **Inteligencia Artificial Multimodal** para analizar el contexto digital, cruzando capturas de pantalla con auditoría de procesos del sistema en tiempo real. Ahora con **Bot de Telegram Interactivo** para control remoto total.

## 🚀 Características Principales

-   **Análisis Híbrido (Visión + Auditoría)**: Detecta la ventana activa y los procesos en ejecución, cruzándolos con el análisis visual de la IA.
-   **Dualidad de IA (Cloud & Local)**:
    -   **Cloud**: Integración con **Gemini 2.0 Flash** vía Google GenAI SDK.
    -   **Local**: Soporte para **Llama 3.2 Vision** vía **Ollama** (Optimizado para GPUs RTX).
-   **Bot de Telegram Interactivo**: Monitoreo bi-direccional. El bot no solo envía alertas, sino que responde a comandos remotos.
-   **Arquitectura Asíncrona**: El sistema de monitoreo y el bot de Telegram funcionan en paralelo sin bloquearse.
-   **Memoria de Sesión**: Historial descriptivo compartido para detectar patrones complejos.

---

## 🛠️ Instalación y Configuración (E2E)

### 1. Requisitos Previos
- **Python 3.10+** instalado.
- **Tesseract OCR** (opcional, para fallback offline).
- **Ollama** (si deseas ejecutar IA localmente).

### 2. Clonar e Instalar Dependencias
```bash
git clone https://github.com/tu-usuario/playguarddai.git
cd playguarddai
pip install -r requirements.txt
```

### 3. Configurar Telegram (Esencial)
Para recibir las alertas y controlar el bot remotamente:
1.  **Crea el Bot**: Busca a `@BotFather` en Telegram, envía `/newbot` y obtén tu **API Token**.
2.  **Obtén tu Chat ID**: Busca a `@userinfobot` en Telegram, dale a "Iniciar" y copia tu **ID numérico**.

### 4. Configurar Variables de Entorno
Crea un archivo `.env` en la raíz del proyecto:
```env
# Proveedor de IA: "gemini" o "ollama"
AI_PROVIDER=gemini

# Credenciales de IA
GEMINI_API_KEY=tu_clave_aqui

# Configuración de Telegram
TELEGRAM_BOT_TOKEN=tu_token_aqui
TELEGRAM_CHAT_ID=tu_id_aqui
```

---

## 🎮 Uso del Sistema

### Ejecución del Agente
Para iniciar el monitoreo continuo y el bot de Telegram:
```bash
python main.py
```

### Comandos de Telegram 🤖
Una vez que el agente esté corriendo, puedes enviar estos comandos a tu bot:

| Comando | Acción |
| :--- | :--- |
| `/start` | Verifica el estado del bot y muestra la ayuda. |
| `/obtener_captura` | Toma una captura de pantalla actual y la envía. |
| `/obtener_ultimas_capturas` | Envía las últimas 5 capturas del historial de hoy. |
| `/programas_abiertos` | Reporta la ventana activa y lista procesos visibles. |

---

## 🏗️ Arquitectura de Seguridad

El agente sigue una **"Jerarquía de Verdad"**:
1.  **Verdad Técnica**: Analiza el título de la Ventana Activa (ej: si detecta "incógnito" o "casino", el riesgo sube de inmediato).
2.  **Verdad Visual**: La IA analiza la imagen para confirmar el contenido (armas, gore, apuestas, etc.).
3.  **Procesamiento Asíncrono**: Utiliza `asyncio` para mantener el bot de Telegram receptivo mientras la IA procesa las imágenes en hilos secundarios.

---
**Desarrollado para la protección activa en entornos digitales seguros.**
