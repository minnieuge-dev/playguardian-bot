import os
import sys
import winreg
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

def add_to_startup():
    """Adds PlayGuardAI to the Windows Registry for automatic start at login."""
    try:
        # Get path to the vbs launcher
        base_dir = os.path.dirname(os.path.abspath(__file__))
        vbs_path = os.path.join(base_dir, "launch_invisible.vbs")
        
        if not os.path.exists(vbs_path):
            logger.error(f"Launcher not found at {vbs_path}. Please create it first.")
            return False

        # Command to run: wscript.exe "C:\path\to\launch_invisible.vbs"
        cmd = f'wscript.exe "{vbs_path}"'
        
        # Open the Registry Key (CurrentUser \ Run)
        key = winreg.HKEY_CURRENT_USER
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        
        with winreg.OpenKey(key, key_path, 0, winreg.KEY_SET_VALUE) as registry_key:
            winreg.SetValueEx(registry_key, "PlayGuardAI_Vigilante", 0, winreg.REG_SZ, cmd)
            
        logger.info("✅ SUCCESS: PlayGuardAI added to Windows Startup (Registry).")
        logger.info(f"Command configured: {cmd}")
        return True
        
    except Exception as e:
        logger.error(f"FAILED to add to startup: {e}")
        logger.info("Tip: Try running this terminal as Administrator.")
        return False

def show_instructions():
    print("\n" + "="*50)
    print("🛡️  CONFIGURACIÓN DE ALTA SEGURIDAD - PlayGuardAI")
    print("="*50)
    print("Este script configurará el sistema para ser invisible y persistente.")
    print("\nLo que hará:")
    print("1. El sistema arrancará solo cada vez que se inicie Windows.")
    print("2. NO aparecerá ninguna ventana negra (CMD) en la pantalla.")
    print("3. Se activará el vigilante mutuo (Watchdog).")
    print("\n¿Deseas proceder? (s/n)")

if __name__ == "__main__":
    # In a real scenario we'd ask input, but here we execute as part of the setup
    # If interactive is needed, I'd ask the user, but for now I follow instruction "incorporalo"
    if add_to_startup():
        print("\n[!] El sistema de vigilancia está LISTO.")
        print("[!] La próxima vez que inicies sesión, PlayGuardAI arrancará invisible.")
        print("[!] Para probarlo ahora mismo sin reiniciar, ejecuta: wscript.exe launch_invisible.vbs")
