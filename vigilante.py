import time
import psutil
import subprocess
import sys
import os
import logging

# Configure minimal logging for the watchdog
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "logs", "vigilante.log")

if not os.path.exists(os.path.dirname(LOG_FILE)):
    os.makedirs(os.path.dirname(LOG_FILE))

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - VIGILANTE - %(message)s"
)
logger = logging.getLogger(__name__)

def is_main_running():
    for proc in psutil.process_iter(['cmdline']):
        try:
            cmd = proc.info.get('cmdline')
            if cmd and any("main.py" in arg for arg in cmd):
                return True
        except:
            continue
    return False

def main():
    logger.info("Vigilante service started. Monitoring main.py...")
    while True:
        try:
            if not is_main_running():
                logger.warning("Main agent not found! Restarting PlayGuardAI...")
                # use pythonw.exe to keep it invisible
                python_exe = sys.executable.replace("python.exe", "pythonw.exe")
                subprocess.Popen([python_exe, "main.py"], 
                                 cwd=BASE_DIR,
                                 creationflags=0x08000000) # CREATE_NO_WINDOW
        except Exception as e:
            logger.error(f"Error in watchdog loop: {e}")
        
        time.sleep(15) # Check every 15 seconds

if __name__ == "__main__":
    main()
