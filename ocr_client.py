import pytesseract
import logging
import json
import re
import os
from PIL import Image

logger = logging.getLogger(__name__)

# Diccionario de palabras clave para el análisis
KEYWORDS = {
    "Violencia/Gore": ["sangre", "muerte", "arma", "pelea", "kill", "death", "blood", "firearm", "violence"],
    "Contenido Inapropiado": ["adulto", "porn", "xxx", "sex", "casino", "apuestas", "bet", "gambling"],
    "Ciberbullying": ["idiota", "tonto", "estúpido", "morite", "hate", "bullying", "loser"],
    "Privacidad": ["contraseña", "password", "dni", "tarjeta", "visa", "mastercard", "teléfono", "direccion"],
}

def analyze_ocr(image_path):
    """
    Realiza OCR sobre la imagen y detecta riesgos basados en palabras clave.
    """
    try:
        # 1. Extraer texto
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img, lang='spa+eng').lower()
        
        # 2. Buscar coincidencias
        riesgos_detectados = []
        palabras_encontradas = []
        
        for categoria, palabras in KEYWORDS.items():
            for p in palabras:
                if re.search(rf"\b{p}\b", text):
                    riesgos_detectados.append(categoria)
                    palabras_encontradas.append(p)
        
        # 3. Determinar nivel de riesgo
        if not riesgos_detectados:
            return {
                "riesgo": "Ninguno",
                "actividad": "Uso normal detectado vía OCR",
                "motivo": "No se detectaron palabras clave de riesgo",
                "palabras_detectadas": [],
                "alerta": False
            }
        
        nivel = "Medio" if len(set(riesgos_detectados)) == 1 else "Alto"
        
        return {
            "riesgo": nivel,
            "actividad": f"Posible {', '.join(set(riesgos_detectados))}",
            "motivo": f"Se detectaron términos sensibles: {', '.join(set(palabras_encontradas))}",
            "palabras_detectadas": list(set(palabras_encontradas)),
            "alerta": True
        }
        
    except Exception as e:
        logger.error(f"Error en OCR: {e}")
        return {
            "riesgo": "Error",
            "actividad": "Error técnico en OCR",
            "motivo": str(e),
            "alerta": True
        }
