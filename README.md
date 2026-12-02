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
# Proveedor de IA: "gemini", "ollama" o "claude"
AI_PROVIDER=gemini

# Credenciales de IA
GEMINI_API_KEY=tu_clave_aqui

# Modelos (opcional, estos son los valores por defecto)
# GEMINI_MODEL=gemini-2.5-flash
# OLLAMA_MODEL=llama3.2-vision
# OLLAMA_BASE_URL=http://localhost:11434

# Claude (solo con AI_PROVIDER=claude)
# ANTHROPIC_API_KEY=tu_clave_aqui
# CLAUDE_MODEL=claude-opus-5-5
# CLAUDE_EFFORT=medium

# Configuración de Telegram
TELEGRAM_BOT_TOKEN=tu_token_aqui
TELEGRAM_CHAT_ID=tu_id_aqui
```

---

## 🧪 Comparar modelos de IA

`benchmark_modelos.py` analiza un conjunto de capturas etiquetadas con varios modelos y muestra aciertos, falsos positivos y falsos negativos.

1. Creá la carpeta `benchmark/` con tus capturas (PNG) y un `etiquetas.csv` (ver `benchmark/etiquetas.ejemplo.csv`).
2. Configurá en el `.env` las claves de los proveedores que quieras probar.
3. Corré:
```bash
python benchmark_modelos.py --modelos claude:claude-opus-5-5,claude:claude-fable-5,gemini:gemini-2.5-flash
```
Las capturas y los resultados quedan fuera de git (son privados).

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

3.  **Procesamiento Asíncrono**: Utiliza `asyncio` para mantener el bot de Telegram receptivo mientras la IA procesa las imágenes en hilos secundarios.

---

## 🛡️ Seguridad y Resistencia (Modo Vigilancia)

Para evitar que el sistema sea desactivado por el menor, PlayGuardAI incluye un sistema de alta persistencia:

1.  **Ejecución Invisible**: El sistema no abre ventanas de comando. Corre en segundo plano absoluto.
2.  **Watchdog Dual**: Un proceso "Vigilante" monitorea al Agente principal. Si uno es cerrado, el otro lo reinicia inmediatamente.
3.  **Auto-Inicio**: El sistema se configura en el Registro de Windows para arrancar solo al iniciar sesión.
4.  **Alerta de Pánico**: Si el sistema es forzado a cerrarse, el padre recibe una alerta inmediata en Telegram.

### Cómo activar la Alta Seguridad:
1. Asegúrate de que el bot ya funciona normalmente con `python main.py`.
2. Ejecuta el configurador de resistencia:
   ```bash
   python configurar_resistencia.py
   ```
3. Reinicia la sesión o ejecuta: `wscript.exe launch_invisible.vbs`.

---

---
**Desarrollado para la protección activa en entornos digitales seguros.**
