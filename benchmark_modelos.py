"""
Compara modelos de IA sobre un conjunto de capturas etiquetadas a mano.

Uso (desde la carpeta del proyecto):
    python benchmark_modelos.py
    python benchmark_modelos.py --modelos claude:claude-opus-5-5,claude:claude-fable-5,gemini:gemini-2.5-flash
    python benchmark_modelos.py --carpeta benchmark --repeticiones 2

Estructura esperada:
    benchmark/
        etiquetas.csv        columnas: archivo,riesgo_esperado,contexto
        captura_001.png
        captura_002.png
        ...

    - archivo:          nombre de la imagen dentro de la carpeta
    - riesgo_esperado:  Alto | Medio | Bajo | Ninguno (lo que debería responder el modelo)
    - contexto:         opcional. Título de la ventana activa y procesos, como lo vería el bot.
                        Si se deja vacío, el modelo decide solo con la imagen.

Métricas (por modelo):
    - acierto_riesgo:   el nivel de riesgo coincide exactamente con la etiqueta
    - acierto_alerta:   la decisión de avisar al padre coincide (Alto/Medio = avisar)
    - falsos_positivos: avisó cuando no había riesgo
    - falsos_negativos: no avisó cuando sí había riesgo (el error más grave)
    - errores:          la llamada falló o la respuesta no fue válida
    - segundos_promedio por captura

Genera benchmark_resultados_<fecha>.csv con el detalle de cada captura.
"""
import argparse
import csv
import os
import sys
import time
from datetime import datetime

from config import (
    ALERT_RISK_LEVELS,
    USER_PROMPT,
    CLAUDE_MODEL,
    MODEL_NAME,
    OLLAMA_MODEL,
)

RIESGOS_VALIDOS = {"Alto", "Medio", "Bajo", "Ninguno"}
MODELOS_POR_DEFECTO = f"claude:{CLAUDE_MODEL},gemini:{MODEL_NAME}"


def cargar_analizador(proveedor):
    """Importa solo el cliente necesario, así no hace falta tener todas las claves."""
    if proveedor == "claude":
        import claude_client
        return claude_client.analyze_screenshot
    if proveedor == "gemini":
        import gemini_client
        return gemini_client.analyze_screenshot
    if proveedor == "ollama":
        import ollama_client
        return ollama_client.analyze_screenshot
    raise ValueError(f"Proveedor desconocido: {proveedor} (usá claude, gemini u ollama)")


def leer_etiquetas(carpeta):
    ruta = os.path.join(carpeta, "etiquetas.csv")
    if not os.path.exists(ruta):
        sys.exit(f"No encontré {ruta}. Creá la carpeta con las capturas y el CSV de etiquetas.")
    casos = []
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        for i, fila in enumerate(csv.DictReader(f), start=2):
            archivo = (fila.get("archivo") or "").strip()
            esperado = (fila.get("riesgo_esperado") or "").strip().capitalize()
            if not archivo:
                continue
            if esperado not in RIESGOS_VALIDOS:
                sys.exit(f"Línea {i}: riesgo_esperado '{esperado}' no válido. Usá Alto, Medio, Bajo o Ninguno.")
            imagen = os.path.join(carpeta, archivo)
            if not os.path.exists(imagen):
                sys.exit(f"Línea {i}: no existe la imagen {imagen}")
            casos.append({
                "archivo": archivo,
                "imagen": imagen,
                "esperado": esperado,
                "contexto": (fila.get("contexto") or "").strip(),
            })
    if not casos:
        sys.exit("El CSV de etiquetas está vacío.")
    return casos


def debe_alertar(riesgo, alerta=True):
    """Misma regla que usa main.py para mandar el aviso por Telegram."""
    return riesgo in ALERT_RISK_LEVELS and bool(alerta)


def parse_modelos(texto):
    modelos = []
    for item in texto.split(","):
        item = item.strip()
        if not item:
            continue
        if ":" not in item:
            sys.exit(f"Formato inválido '{item}'. Usá proveedor:modelo, ej. claude:claude-opus-5-5")
        proveedor, modelo = item.split(":", 1)
        modelos.append((proveedor.strip().lower(), modelo.strip()))
    return modelos


def main():
    parser = argparse.ArgumentParser(description="Compara modelos de IA sobre capturas etiquetadas.")
    parser.add_argument("--carpeta", default="benchmark", help="Carpeta con las capturas y etiquetas.csv")
    parser.add_argument("--modelos", default=MODELOS_POR_DEFECTO,
                        help=f"Lista proveedor:modelo separada por comas (por defecto: {MODELOS_POR_DEFECTO})")
    parser.add_argument("--repeticiones", type=int, default=1,
                        help="Veces que se analiza cada captura (sirve para ver si el modelo es consistente)")
    args = parser.parse_args()

    casos = leer_etiquetas(args.carpeta)
    modelos = parse_modelos(args.modelos)
    print(f"{len(casos)} capturas x {len(modelos)} modelos x {args.repeticiones} repetición(es)\n")

    filas = []
    for proveedor, modelo in modelos:
        try:
            analizar = cargar_analizador(proveedor)
        except Exception as e:
            print(f"[{proveedor}:{modelo}] no se pudo cargar: {e}")
            continue
        for caso in casos:
            prompt = USER_PROMPT.format(
                audit_context=caso["contexto"] or "(sin datos de ventana, analizar solo la imagen)",
                history_context="(sin historial: prueba aislada)",
            )
            for rep in range(1, args.repeticiones + 1):
                inicio = time.time()
                resultado = analizar(caso["imagen"], prompt, model=modelo)
                segundos = time.time() - inicio
                riesgo = str(resultado.get("riesgo", "")).strip().capitalize()
                error = riesgo not in RIESGOS_VALIDOS
                alerto = (not error) and debe_alertar(riesgo, resultado.get("alerta", False))
                fila = {
                    "proveedor": proveedor,
                    "modelo": modelo,
                    "archivo": caso["archivo"],
                    "repeticion": rep,
                    "esperado": caso["esperado"],
                    "obtenido": riesgo if not error else "ERROR",
                    "alerta_esperada": debe_alertar(caso["esperado"]),
                    "alerta_obtenida": alerto,
                    "segundos": round(segundos, 2),
                    "actividad": resultado.get("actividad", ""),
                    "motivo": resultado.get("motivo", ""),
                }
                filas.append(fila)
                marca = "OK " if fila["obtenido"] == fila["esperado"] else "XX "
                print(f"{marca}[{proveedor}:{modelo}] {caso['archivo']}: esperado {caso['esperado']}, "
                      f"obtuvo {fila['obtenido']} ({segundos:.1f}s)")

    if not filas:
        sys.exit("No se analizó ninguna captura.")

    salida = f"benchmark_resultados_{datetime.now():%Y%m%d_%H%M%S}.csv"
    with open(salida, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        writer.writeheader()
        writer.writerows(filas)

    print("\nRESUMEN")
    encabezado = f"{'modelo':38} {'riesgo':>8} {'alerta':>8} {'FP':>4} {'FN':>4} {'err':>4} {'seg':>6}"
    print(encabezado)
    print("-" * len(encabezado))
    for proveedor, modelo in modelos:
        propias = [f for f in filas if f["proveedor"] == proveedor and f["modelo"] == modelo]
        if not propias:
            continue
        n = len(propias)
        acierto_riesgo = sum(f["obtenido"] == f["esperado"] for f in propias) / n
        acierto_alerta = sum(f["alerta_obtenida"] == f["alerta_esperada"] for f in propias) / n
        fp = sum(f["alerta_obtenida"] and not f["alerta_esperada"] for f in propias)
        fn = sum(f["alerta_esperada"] and not f["alerta_obtenida"] for f in propias)
        errores = sum(f["obtenido"] == "ERROR" for f in propias)
        seg = sum(f["segundos"] for f in propias) / n
        nombre = f"{proveedor}:{modelo}"
        print(f"{nombre:38} {acierto_riesgo:>8.0%} {acierto_alerta:>8.0%} {fp:>4} {fn:>4} {errores:>4} {seg:>6.1f}")
    print("\nriesgo = nivel exacto acertado | alerta = decisión de avisar acertada")
    print("FP = avisó sin motivo | FN = no avisó y debía (el más grave) | err = fallos de la llamada")
    print(f"Detalle por captura en {salida}")


if __name__ == "__main__":
    main()
