"""
analytics_service.py
Processes the session history to produce time-per-category statistics
for the daily summary report.
"""
import logging
from datetime import datetime, date
from collections import defaultdict
from memory_service import load_history
from process_service import ACTIVITY_HINTS
from app_state import state

logger = logging.getLogger(__name__)

# Map each ACTIVITY_HINTS category to a display group used in the report
CATEGORY_GROUPS = {
    "gaming":       ("🎮 Juegos",            "gaming"),
    "video":        ("🎬 Video / Streaming",   "leisure"),
    "music":        ("🎵 Música",              "leisure"),
    "social":       ("💬 Redes Sociales",      "social"),
    "education":    ("📚 Educación",           "study"),
    "coding":       ("💻 Programación",        "study"),
    "productivity": ("📝 Productividad",       "study"),
    "ai_tools":     ("🤖 Herramientas IA",     "study"),
    "browser":      ("🌐 Navegación Web",      "browser"),
    "suspicious":   ("⚠️ Contenido Dudoso",    "suspicious"),
}

UNKNOWN_GROUP = ("❓ Otra Actividad", "other")


def _classify_entry(actividad_text: str) -> str:
    """
    Tries to match the actividad field text against ACTIVITY_HINTS keywords.
    Returns the category key (e.g. 'gaming') or 'unknown'.
    """
    lower = actividad_text.lower()
    for keyword, (category, _) in ACTIVITY_HINTS.items():
        if keyword in lower:
            return category
    return "unknown"


def get_today_stats() -> dict:
    """
    Reads the full history and aggregates entries from TODAY only.
    Returns a dict with per-category minutes and a sorted list for display.

    Structure:
    {
        "total_entries": int,
        "interval_minutes": int,
        "categories": {
            "gaming": {"label": "🎮 Juegos", "minutes": 45, "apps": ["Roblox", "Steam"]},
            ...
        },
        "first_seen": "09:15",
        "last_seen": "21:30",
    }
    """
    history = load_history()
    today_str = date.today().strftime("%Y-%m-%d")
    interval = state.get("interval_minutes", 5)

    today_entries = [
        e for e in history
        if e.get("timestamp", "").startswith(today_str)
    ]

    if not today_entries:
        return {
            "total_entries": 0,
            "interval_minutes": interval,
            "categories": {},
            "first_seen": None,
            "last_seen": None,
        }

    # Group by category
    cat_minutes: dict[str, int] = defaultdict(int)
    cat_apps: dict[str, set] = defaultdict(set)

    for entry in today_entries:
        actividad = entry.get("actividad", "")
        cat = _classify_entry(actividad)
        cat_minutes[cat] += interval
        # Extract a short app label from the actividad text (first 40 chars)
        short = actividad.split(".")[0].strip()[:40]
        if short:
            cat_apps[cat].add(short)

    # Build display structure
    categories = {}
    for cat, minutes in sorted(cat_minutes.items(), key=lambda x: -x[1]):
        label, group = CATEGORY_GROUPS.get(cat, UNKNOWN_GROUP)
        categories[cat] = {
            "label": label,
            "group": group,
            "minutes": minutes,
            "apps": sorted(list(cat_apps[cat]))[:5],  # max 5 apps per category
        }

    timestamps = [e["timestamp"] for e in today_entries if "timestamp" in e]
    timestamps.sort()

    return {
        "total_entries": len(today_entries),
        "interval_minutes": interval,
        "categories": categories,
        "first_seen": timestamps[0].split(" ")[1][:5] if timestamps else None,
        "last_seen": timestamps[-1].split(" ")[1][:5] if timestamps else None,
    }


def format_stats_for_ai(stats: dict) -> str:
    """
    Converts the stats dict into a clean text block to send to Gemini.
    """
    if stats["total_entries"] == 0:
        return "No hay datos registrados para hoy."

    lines = [
        f"Período: {stats['first_seen']} — {stats['last_seen']}",
        f"Muestras totales: {stats['total_entries']} (cada {stats['interval_minutes']} min)",
        "",
        "TIEMPO POR CATEGORÍA:",
    ]
    for cat, info in stats["categories"].items():
        h = info["minutes"] // 60
        m = info["minutes"] % 60
        time_str = f"{h}h {m}min" if h else f"{m}min"
        apps_str = ", ".join(info["apps"]) if info["apps"] else "No especificado"
        lines.append(f"  {info['label']}: {time_str} → Apps: {apps_str}")

    return "\n".join(lines)


def format_stats_for_telegram(stats: dict) -> str:
    """
    Renders the time-per-category block as an HTML string for Telegram.
    """
    if not stats["categories"]:
        return "No hay actividad registrada para el día de hoy."

    lines = []
    for info in stats["categories"].values():
        h = info["minutes"] // 60
        m = info["minutes"] % 60
        time_str = f"{h}h {m}min" if h else f"{m}min"
        apps_str = ", ".join(info["apps"][:3]) if info["apps"] else "—"
        lines.append(
            f"  {info['label']}: <b>{time_str}</b>\n"
            f"  <i>({apps_str})</i>"
        )
    return "\n".join(lines)
