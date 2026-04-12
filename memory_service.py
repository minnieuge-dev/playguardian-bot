import json
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

HISTORY_FILE = "logs/analysis_history.json"
MAX_ENTRIES = 1000  # ~3 days of data at 5-min intervals

def save_to_history(analysis_result):
    """
    Saves the analysis result to a JSON file.
    """
    history = load_history()
    
    # Add timestamp and new entry
    analysis_result['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history.append(analysis_result)
    
    # Keep only the last MAX_ENTRIES
    if len(history) > MAX_ENTRIES:
        history = history[-MAX_ENTRIES:]
        
    try:
        # Ensure logs dir exists
        os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Error saving history: {e}")

def load_history():
    """
    Loads the analysis history from the JSON file.
    """
    if not os.path.exists(HISTORY_FILE):
        return []
    
    try:
        with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading history: {e}")
        return []

def get_formatted_history(limit=5):
    """
    Returns a string representation of the last N history entries for AI context.
    """
    history = load_history()
    if not history:
        return "No hay antecedentes recientes."
    
    recent = history[-limit:]
    formatted = []
    for entry in recent:
        time = entry.get('timestamp', 'N/A').split(" ")[1] # Only time
        actividad = entry.get('actividad', 'N/A')
        riesgo = entry.get('riesgo', 'N/A')
        formatted.append(f"[{time}] Actividad: {actividad} | Riesgo: {riesgo}")
        
    return "\n".join(formatted)

def clear_history():
    """
    Deletes the history file.
    """
    if os.path.exists(HISTORY_FILE):
        os.remove(HISTORY_FILE)
