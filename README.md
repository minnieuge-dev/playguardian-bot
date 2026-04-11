# PlayGuardAI - Agente de Seguridad Parental

Sistema de monitoreo en segundo plano que utiliza la API de Gemini para analizar capturas de pantalla y detectar actividades de riesgo para menores.

## Características
- **Captura Automática**: Toma una captura de pantalla cada 5 minutos.
- **Análisis con IA**: Utiliza Gemini 1.5 Flash para identificar contexto, aplicaciones y riesgos.
- **Alertas Estructuradas**: Genera un JSON procesable y lo envía a Telegram (opcional).
- **Control de Almacenamiento**: Mantiene solo las últimas 10 capturas para ahorrar espacio.
- **Logging**: Registros detallados en la carpeta `/logs`.

## Requisitos del Sistema (Linux)
Para que el sistema capture pantalla y gestione el entorno:
```bash
sudo apt update && sudo apt install python3-venv scrot python3-tk
```

## Instalación
1. Clonar el repositorio.
2. Crear un entorno virtual e instalar dependencias:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Configurar el archivo `.env`:
   ```bash
   cp .env.example .env
   # Edita el archivo con tus API Keys
   ```

## Uso
- **Bucle principal**: `python main.py`
- **Prueba rápida**: `python test_agent.py`

## Estado Actual y Errores Documentados

### Error 404: Gemini Model Not Found
Al ejecutar el análisis, se ha detectado el siguiente error en algunas configuraciones:
`404 models/gemini-1.5-flash is not found for API version v1beta`

**Motivo:** Esto puede ocurrir por restricciones regionales del modelo `gemini-1.5-flash` o por una desincronización en la versión de la librería `google-generativeai`.

**Próximos pasos para solución:**
1. Listar modelos disponibles en la cuenta del usuario para confirmar el identificador exacto.
2. Probar con `gemini-1.5-flash-8b` o `gemini-1.5-pro`.
3. Actualizar el código para usar la nueva librería `google-genai` que reemplaza a la versión depreciada.
