import logging
import threading
import os

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AVATAR_PATH = os.path.join(BASE_DIR, "avatar.jpg")


def _show_toast(title: str, message: str, duration: int = 6):
    """
    Displays a native Windows Toast notification using winotify.
    Runs in a separate thread to avoid blocking the async event loop.
    Falls back to a simple log if winotify is not available.
    """
    try:
        from winotify import Notification, audio

        icon_abs = AVATAR_PATH if os.path.exists(AVATAR_PATH) else None

        toast = Notification(
            app_id="PlayGuardAI",
            title=title,
            msg=message,
            duration="short",  # "short" (~5s) or "long" (~25s)
            icon=icon_abs
        )
        toast.set_audio(audio.Default, loop=False)
        toast.show()
    except ImportError:
        logger.warning(
            "winotify not installed. Run: pip install winotify — "
            "Falling back to console notification."
        )
        logger.info(f"[NOTIFICACIÓN AL MENOR] {title}: {message}")
    except Exception as e:
        logger.error(f"Error showing notification: {e}")


def notify_child_capture():
    """
    Notifies the child that a screenshot was just taken.
    Non-blocking: runs in a background thread.
    """
    thread = threading.Thread(
        target=_show_toast,
        args=(
            "🛡️ PlayGuard está activo",
            "Tu pantalla fue capturada para protección familiar. "
            "Esto es parte del acuerdo de uso seguro del equipo.",
        ),
        daemon=True,
    )
    thread.start()


def notify_child_startup():
    """
    Notifies the child that monitoring has just started.
    """
    thread = threading.Thread(
        target=_show_toast,
        args=(
            "🛡️ PlayGuard iniciado",
            "El sistema de protección familiar está activo en este equipo. "
            "Tu actividad puede ser revisada por tus padres.",
        ),
        daemon=True,
    )
    thread.start()


def notify_child_custom(message: str):
    """
    Shows a custom message from the parent to the child.
    """
    thread = threading.Thread(
        target=_show_toast,
        args=(
            "✉️ Mensaje de tus padres",
            message,
        ),
        daemon=True,
    )
    thread.start()


def notify_child_game_blocked(app_name: str):
    """
    Notifies the child that a game/app was blocked by Study Mode.
    """
    friendly_name = app_name.replace(".exe", "").capitalize()
    thread = threading.Thread(
        target=_show_toast,
        args=(
            "📚 Modo Estudio",
            f"Se ha cerrado {friendly_name} para ayudarte a concentrarte.",
        ),
        daemon=True,
    )
    thread.start()
