import google.generativeai as genai
import os
from dotenv import load_dotenv

def list_available_models():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("❌ Error: GEMINI_API_KEY no encontrado en el archivo .env")
        return
        
    genai.configure(api_key=api_key)
    
    print("🔍 Listando modelos disponibles para la clave configurada en .env...")
    
    try:
        models = genai.list_models()
        found_any = False
        for m in models:
            if 'generateContent' in m.supported_generation_methods:
                print(f"- {m.name} (Soporta generateContent)")
                found_any = True
            else:
                print(f"- {m.name} (MÉTODOS: {m.supported_generation_methods})")
        
        if not found_any:
            print("⚠️ No se encontraron modelos que soporten 'generateContent'.")
            
    except Exception as e:
        print(f"❌ Error al listar modelos: {e}")

if __name__ == "__main__":
    list_available_models()
