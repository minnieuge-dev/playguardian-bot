import os
import pyautogui
from datetime import datetime
from config import SCREENSHOT_DIR

def capture_screen():
    """
    Captures the current screen and saves it to the screenshots directory.
    Returns the path to the saved image.
    """
    if not os.path.exists(SCREENSHOT_DIR):
        os.makedirs(SCREENSHOT_DIR)
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"capture_{timestamp}.png"
    filepath = os.path.join(SCREENSHOT_DIR, filename)
    
    # Take screenshot
    screenshot = pyautogui.screenshot()
    screenshot.save(filepath)
    
    return filepath

def cleanup_old_screenshots(keep_last=10):
    """
    Deletes old screenshots, keeping only the most recent 'keep_last' images.
    """
    files = [os.path.join(SCREENSHOT_DIR, f) for f in os.listdir(SCREENSHOT_DIR) if f.endswith(".png")]
    files.sort(key=os.path.getmtime, reverse=True)
    
    for file in files[keep_last:]:
        try:
            os.remove(file)
        except OSError:
            pass
