#!/usr/bin/env python3
"""
Demo pública de cálculo GBS.

La implementación del motor debe permanecer en un módulo privado/autorizado.
Este archivo solo presenta entradas, resultados y estado de ejecución.
"""

from __future__ import annotations

import csv
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np


# Conecta aquí el motor autorizado sin exponer su implementación en esta demo.
# Ejemplo:
# from modulo_privado_autorizado import mrei_hafniano
try:
    from modulo_privado_autorizado import mrei_hafniano  # type: ignore
except ImportError:
    mrei_hafniano = None


TAMANOS_PRUEBA = (20, 30, 40, 50, 60, 70)
SEMILLA = 42
SALIDA_CSV = Path("resultados/gbs_mrei_publico.csv")


def generar_entrada(n: int, seed: int = SEMILLA) -> np.ndarray:
    """Genera una entrada reproducible para la demo, sin mostrar el procedimiento interno."""
    rng = np.random.default_rng(seed)
    matriz = rng.standard_normal((n, n))
    return matriz @ matriz.T + np.eye(n) * 0.1


def formatear_tiempo(segundos: float) -> str:
    if segundos < 1e-3:
        return f"{segundos * 1e6:.2f} µs"
    if segundos < 1:
        return f"{segundos * 1e3:.2f} ms"
    if segundos < 60:
        return f"{segundos:.2f} s"
    if segundos < 3600:
        return f"{segundos / 60:.2f} min"
    if segundos < 86400:
        return f"{segundos / 3600:.2f} h"
    return f"{segundos / 86400:.2f} días"


def ejecutar_prueba(
    n: int,
    motor: Callable[[np.ndarray], Any],
    seed: int = SEMILLA,
) -> dict[str, Any]:
    """Ejecuta una prueba y devuelve únicamente datos de entrada y salida."""
    entrada = generar_entrada(n, seed)
    inicio = time.perf_counter()
    salida = motor(entrada)
    tiempo = time.perf_counter() - inicio

    # Acepta motores que devuelvan solo el valor o (valor, información interna).
    # La información interna nunca se imprime ni se almacena en la salida pública.
    resultado = salida[0] if isinstance(salida, tuple) else salida
    valor = float(np.asarray(resultado).reshape(-1)[0])

    return {
        "tamano_entrada": n,
        "semilla": seed,
        "resultado": valor,
        "tiempo_segundos": tiempo,
        "estado": "completado",
    }


def guardar_resultados(resultados: list[dict[str, Any]], destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    campos = ["tamano_entrada", "semilla", "resultado", "tiempo_segundos", "estado"]
    with destino.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(resultados)


def main() -> None:
    print("=" * 60)
    print("DEMO PÚBLICA GBS — RESULTADOS")
    print("Instituto Doughel · UNEG")
    print("=" * 60)

    if mrei_hafniano is None:
        print("Estado: motor autorizado no configurado")
        print("Salida: no se ejecutó ningún cálculo")
        return

    resultados: list[dict[str, Any]] = []
    for n in TAMANOS_PRUEBA:
        try:
            fila = ejecutar_prueba(n, mrei_hafniano)
            resultados.append(fila)
            print(f"\nEntrada: tamaño {fila['tamano_entrada']} × {fila['tamano_entrada']}")
            print(f"Resultado: {fila['resultado']:.6f}")
            print(f"Tiempo medido: {formatear_tiempo(fila['tiempo_segundos'])}")
            print(f"Estado: {fila['estado']}")
        except Exception:
            # No se imprimen trazas ni detalles del procedimiento interno.
            print(f"\nEntrada: tamaño {n} × {n}")
            print("Resultado: no disponible")
            print("Estado: ejecución no completada")

    if resultados:
        guardar_resultados(resultados, SALIDA_CSV)
        print(f"\nResultados públicos guardados en: {SALIDA_CSV}")


if __name__ == "__main__":
    main()
