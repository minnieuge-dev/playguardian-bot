import psutil
import win32gui
import win32process
import win32api
import win32con
import ctypes
import logging

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
#  Activity classification dictionary
# ─────────────────────────────────────────────

# Maps keyword fragments (lowercase) to a (category, friendly label) pair
ACTIVITY_HINTS = {
    # Gaming
    "minecraft": ("gaming", "🎮 Jugando Minecraft"),
    "roblox":    ("gaming", "🎮 Jugando Roblox"),
    "fortnite":  ("gaming", "🎮 Jugando Fortnite"),
    "steam":     ("gaming", "🎮 Usando Steam (plataforma de juegos)"),
    "league of legends": ("gaming", "🎮 Jugando League of Legends"),
    "valorant":  ("gaming", "🎮 Jugando Valorant"),
    "gta":       ("gaming", "🎮 Jugando Grand Theft Auto"),
    "counter-strike": ("gaming", "🎮 Jugando Counter-Strike"),
    "overwatch": ("gaming", "🎮 Jugando Overwatch"),
    "epic games": ("gaming", "🎮 Usando Epic Games Launcher"),
    # Music / Streaming
    "spotify":   ("music", "🎵 Escuchando música en Spotify"),
    "youtube music": ("music", "🎵 Escuchando YouTube Music"),
    "soundcloud": ("music", "🎵 Escuchando SoundCloud"),
    "deezer":    ("music", "🎵 Escuchando música en Deezer"),
    # Video
    "youtube":   ("video", "▶️ Viendo videos en YouTube"),
    "netflix":   ("video", "🎬 Viendo Netflix"),
    "twitch":    ("video", "📺 Viendo streams en Twitch"),
    "disney":    ("video", "🎬 Viendo Disney+"),
    "prime":     ("video", "🎬 Viendo Amazon Prime Video"),
    "hbo":       ("video", "🎬 Viendo HBO/Max"),
    # Education
    "duolingo":  ("education", "📚 Practicando idiomas en Duolingo"),
    "khan academy": ("education", "📚 Estudiando en Khan Academy"),
    "coursera":  ("education", "📚 Tomando un curso en Coursera"),
    "classroom": ("education", "📚 En Google Classroom"),
    "wikipedia": ("education", "📚 Consultando Wikipedia"),
    # Coding / Productivity
    "visual studio code": ("coding", "💻 Programando en VS Code"),
    "antigravity":        ("coding", "🛠️ Usando Herramientas AI (Antigravity)"),
    "cursor":             ("coding", "💻 Programando en Cursor (IDE)"),
    "playguardai":        ("coding", "🛡️ Desarrollando el proyecto PlayGuardIAn"),
    "github desktop": ("coding", "💻 Usando GitHub Desktop (gestión de código)"),
    "github":    ("coding", "💻 Usando GitHub"),
    "android studio": ("coding", "💻 Desarrollando en Android Studio"),
    "pycharm":   ("coding", "💻 Programando en PyCharm"),
    "intellij":  ("coding", "💻 Programando en IntelliJ"),
    # File extensions → coding activity
    ".py":       ("coding", "💻 Editando código Python"),
    ".js":       ("coding", "💻 Editando código JavaScript"),
    ".ts":       ("coding", "💻 Editando código TypeScript"),
    ".html":     ("coding", "💻 Editando HTML"),
    ".css":      ("coding", "💻 Editando CSS"),
    ".env":      ("coding", "💻 Editando archivo de configuración"),
    ".json":     ("coding", "💻 Editando archivo JSON"),
    # AI Tools
    "ollama":    ("ai_tools", "🤖 Usando Ollama (IA local)"),
    "chatgpt":   ("ai_tools", "🤖 Usando ChatGPT"),
    "copilot":   ("ai_tools", "🤖 Usando GitHub Copilot"),
    # Productivity
    "word":      ("productivity", "📝 Trabajando en Microsoft Word"),
    "excel":     ("productivity", "📊 Usando Microsoft Excel"),
    "powerpoint": ("productivity", "📊 Preparando una presentación en PowerPoint"),
    "docs":      ("productivity", "📝 Trabajando en Google Docs"),
    "notion":    ("productivity", "📝 Usando Notion"),
    # Social
    "whatsapp":  ("social", "💬 Usando WhatsApp"),
    "instagram": ("social", "📱 Navegando Instagram"),
    "tiktok":    ("social", "📱 Viendo TikTok"),
    "facebook":  ("social", "💬 Usando Facebook"),
    "discord":   ("social", "🎧 En Discord (chat/voz con amigos)"),
    "twitter":   ("social", "💬 Usando X / Twitter"),
    "telegram":  ("social", "💬 Usando Telegram"),
    # Browsers (generic fallback)
    "chrome":    ("browser", "🌐 Navegando en Chrome"),
    "firefox":   ("browser", "🌐 Navegando en Firefox"),
    "edge":      ("browser", "🌐 Navegando en Edge"),
    "opera":     ("browser", "🌐 Navegando en Opera"),
    # Suspicious
    "incognito": ("suspicious", "⚠️ Navegación privada/incógnito activa"),
    "inprivate": ("suspicious", "⚠️ Navegación privada (InPrivate) activa"),
    "porn":      ("suspicious", "🔴 Contenido para adultos detectado"),
    "casino":    ("suspicious", "🔴 Sitio de apuestas detectado"),
    "poker":     ("suspicious", "🔴 Sitio de apuestas detectado"),
}

# Mapping of known game/launcher process names
GAME_PROCESS_NAMES = {
    "steam.exe",
    "steamwebhelper.exe",
    "epicgameslauncher.exe",
    "riotclientux.exe",
    "riotclientui.exe",
    "riotvanguard.exe",
    "vgc.exe",
    "vgtray.exe",
    "origin.exe",
    "eadesktop.exe",
    "eabackgroundservice.exe",
    "minecraft.exe",
    "robloxplayerbeta.exe",
    "fortniteclient-win64-shipping.exe",
    "leagueclient.exe",
    "valorant-win64-shipping.exe",
    "gta5.exe",
    "csgo.exe",
    "cs2.exe",
    "overwatch.exe",
    "battlenet.exe"
}

# Windows that are system noise and should not be shown to parents
SYSTEM_NOISE_WORDS = {
    "program manager",
    "nvidia geforce overlay",
    "experiencia de entrada de windows",
    "windows input experience",
    "microsoft text input application",
    "settingssynchostwait",
    "applicationframehost",
    "msedgewebview",
    "shell_traywnd",
    "hidden",
    "cortana",
    "search",
    "start",
    "task switching",
    "alt-tab",
}

def get_active_window_title():
    """
    Returns the title of the currently active window.
    """
    try:
        hwnd = win32gui.GetForegroundWindow()
        return win32gui.GetWindowText(hwnd)
    except Exception as e:
        logger.error(f"Error getting active window title: {e}")
        return "Desconocido"

def get_visible_window_titles():
    """
    Returns a filtered list of visible window titles, excluding system noise.
    """
    titles = []
    def callback(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title and title.strip():
                lower = title.lower()
                # Skip known system/noise windows
                if not any(noise in lower for noise in SYSTEM_NOISE_WORDS):
                    titles.append(title)

    try:
        win32gui.EnumWindows(callback, None)
    except Exception as e:
        logger.error(f"Error enumerating windows: {e}")

    return titles

def get_running_processes():
    """
    Returns a list of names for all currently running processes.
    """
    processes = set()
    for proc in psutil.process_iter(['name']):
        try:
            processes.add(proc.info['name'])
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return sorted(list(processes))

def kill_game_processes() -> list[str]:
    """
    Forcefully terminates known background gaming services and launchers.
    Returns a list of terminated process names.
    """
    killed = []
    for proc in psutil.process_iter(['name']):
        try:
            name = proc.info.get('name')
            if name and name.lower() in GAME_PROCESS_NAMES:
                proc.kill()
                killed.append(name)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return killed

def classify_windows(window_titles: list[str]) -> list[tuple[str, str]]:
    """
    Tries to match each window title against known activity keywords.
    Returns a list of (window_title, friendly_label) tuples for matched windows.
    """
    matches = []
    seen_categories = set()
    for title in window_titles:
        lower = title.lower()
        for keyword, (category, label) in ACTIVITY_HINTS.items():
            if keyword in lower and category not in seen_categories:
                matches.append((title, label))
                seen_categories.add(category)
                break
    return matches


def get_game_windows() -> list[str]:
    """
    Returns a list of titles for visible windows that are classified as 'gaming'.
    """
    visible_titles = get_visible_window_titles()
    matches = []
    for title in visible_titles:
        lower = title.lower()
        for keyword, (category, _) in ACTIVITY_HINTS.items():
            if keyword in lower and category == "gaming":
                matches.append(title)
                break
    return matches


def generate_activity_summary(active_window: str, window_titles: list[str]) -> str:
    """
    Produces a plain-language paragraph describing what the child appears to be doing,
    intended for a parent reading a Telegram message.
    """
    # Prioritize active window but scan all for secondary activities
    all_titles = [active_window] + [t for t in window_titles if t != active_window]
    classified = classify_windows(all_titles)

    if not classified:
        return (
            "En este momento no detecté aplicaciones reconocidas. "
            "El equipo puede estar en reposo o ejecutando software no catalogado."
        )

    # Split into primary (matches active window) and secondary
    primary_label = classified[0][1]
    secondary_labels = [label for _, label in classified[1:4]]  # up to 3 more

    lines = [f"• {primary_label} <i>(en primer plano)</i>"]
    for label in secondary_labels:
        lines.append(f"• {label}")

    return "\n".join(lines)


def get_audit_context():
    """
    Formats the process and window information into a single string for AI context.
    """
    active_window = get_active_window_title()
    visible_windows = get_visible_window_titles()
    processes = get_running_processes()

    context = (
        f"--- AUDITORÍA DE SISTEMA ---\n"
        f"VENTANA ACTIVA (Pestaña del Navegador si aplica): {active_window}\n\n"
        f"VENTANAS VISIBLES:\n- " + "\n- ".join(visible_windows[:15])
        + ("\n... [más]" if len(visible_windows) > 15 else "") + "\n\n"
        f"PROCESOS EN EJECUCIÓN:\n" + ", ".join(processes)
    )
    return context


def close_active_window() -> str:
    """
    Sends WM_CLOSE to the currently active (foreground) window.
    Returns the window title that was closed, or raises an Exception on failure.
    """
    hwnd = win32gui.GetForegroundWindow()
    title = win32gui.GetWindowText(hwnd)
    if not title:
        raise ValueError("No hay una ventana activa con título identificable.")
    win32api.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
    return title


def close_window_by_title(target_title: str) -> bool:
    hwnd = win32gui.FindWindow(None, target_title)
    if hwnd:
        win32api.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
        return True
    return False

def lock_workstation():
    """
    Locks the Windows workstation (equivalent to Win+L).
    """
    ctypes.windll.user32.LockWorkStation()
