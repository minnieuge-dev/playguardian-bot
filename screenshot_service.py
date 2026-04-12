import os
import pyautogui
from datetime import datetime, timedelta
import logging
from config import SCREENSHOT_DIR

logger = logging.getLogger(__name__)

def get_today_dir():
    """
    Returns the path for today's screenshot directory.
    """
    today_str = datetime.now().strftime("%Y-%m-%d")
    path = os.path.join(SCREENSHOT_DIR, today_str)
    if not os.path.exists(path):
        os.makedirs(path)
    return path

def capture_screen():
    """
    Captures the current screen and saves it to a dated directory.
    Returns the path to the saved image.
    """
    today_dir = get_today_dir()
    timestamp = datetime.now().strftime("%H%M%S")
    filename = f"capture_{timestamp}.png"
    filepath = os.path.join(today_dir, filename)
    
    try:
        # Take screenshot
        screenshot = pyautogui.screenshot()
        screenshot.save(filepath)
        return filepath
    except Exception as e:
        logger.error(f"Error capturing screenshot: {e}")
        raise

def cleanup_old_screenshots(days_to_keep=7):
    """
    Deletes subdirectories and files older than 'days_to_keep' days.
    """
    if not os.path.exists(SCREENSHOT_DIR):
        return

    cutoff_date = datetime.now() - timedelta(days=days_to_keep)
    
    try:
        for entry in os.listdir(SCREENSHOT_DIR):
            entry_path = os.path.join(SCREENSHOT_DIR, entry)
            
            if os.path.isdir(entry_path):
                # Try to parse directory name as date (YYYY-MM-DD)
                try:
                    dir_date = datetime.strptime(entry, "%Y-%m-%d")
                    if dir_date < cutoff_date:
                        logger.info(f"Cleaning up old directory: {entry_path}")
                        import shutil
                        shutil.rmtree(entry_path)
                except ValueError:
                    # Not a dated folder, ignore or handle differently
                    pass
    except Exception as e:
        logger.error(f"Error during screenshot cleanup: {e}")

def get_recent_screenshots(limit=5):
    """
    Returns a list of paths for the most recent screenshots taken today.
    """
    today_dir = get_today_dir()
    if not os.path.exists(today_dir):
        return []
    
    files = [os.path.join(today_dir, f) for f in os.listdir(today_dir) if f.endswith('.png')]
    # Sort by creation time (descending)
    files.sort(key=os.path.getctime, reverse=True)
    
    return files[:limit]
