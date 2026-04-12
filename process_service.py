import psutil
import win32gui
import win32process
import logging

logger = logging.getLogger(__name__)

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
    Returns a list of titles for all visible windows.
    """
    titles = []
    def callback(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title:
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
        f"VENTANAS VISIBLES:\n- " + "\n- ".join(visible_windows[:15]) + ("\n... [más]" if len(visible_windows) > 15 else "") + "\n\n"
        f"PROCESOS EN EJECUCIÓN:\n" + ", ".join(processes)
    )
    return context
