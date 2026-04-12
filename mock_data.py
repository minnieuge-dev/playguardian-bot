import json
from memory_service import HISTORY_FILE
from datetime import datetime
import os

mock_data = []
basetime = datetime.now()
timestamp_date = basetime.strftime("%Y-%m-%d")

# Let's add 2 hours of Roblox (24 entries of 5 min)
for i in range(24):
    hr = 14 + (i // 12)
    mnt = (i * 5) % 60
    mock_data.append({
        "riesgo": "Ninguno",
        "actividad": "El usuario está jugando a roblox.",
        "timestamp": f"{timestamp_date} {hr:02d}:{mnt:02d}:00"
    })

# Add 1 hour of VS Code (12 entries)    
for i in range(12):
    hr = 16 + (i // 12)
    mnt = (i * 5) % 60
    mock_data.append({
        "riesgo": "Ninguno",
        "actividad": "Programando en visual studio code un frontend en react.",
        "timestamp": f"{timestamp_date} {hr:02d}:{mnt:02d}:00"
    })

# Add 30 mins youtube
for i in range(6):
    hr = 17 + (i // 12)
    mnt = (i * 5) % 60
    mock_data.append({
        "riesgo": "Ninguno",
        "actividad": "Viendo videos de youtube sobre gameplays.",
        "timestamp": f"{timestamp_date} {hr:02d}:{mnt:02d}:00"
    })

os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
with open(HISTORY_FILE, "w", encoding="utf-8") as f:
    json.dump(mock_data, f, indent=2, ensure_ascii=False)

print("Mock data generated with 42 entries.")
