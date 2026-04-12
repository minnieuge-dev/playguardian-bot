# Shared mutable application state.
# Imported by both main.py and telegram_service.py so the bot
# can modify runtime settings without restarting the process.

state = {
    "interval_minutes": 5,   # Monitoring interval in minutes (default)
}
