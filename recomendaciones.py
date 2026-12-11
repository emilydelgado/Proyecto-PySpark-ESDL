import json
from pathlib import Path

CARPETA_DATOS = Path("datos")


def obtener_palabras_representativas(libro, cantidad):
    ruta = CARPETA_DATOS / "vectores_peso.json"

    if not ruta.exists():
        return None

    with open(ruta, "r", encoding="utf-8") as archivo:
        vectores = json.load(archivo)

    if libro not in vectores:
        return None

    palabras = vectores[libro]

    palabras_ordenadas = sorted(
        palabras.items(),
        key=lambda dato: dato[1],
        reverse=True
    )

    return palabras_ordenadas[:cantidad]

#boton4

def recomendar_libros(libro, cantidad):
    import pandas as pd

    ruta = Path("resultados/matriz_similitudes.csv")

    if not ruta.exists():
        return None

    matriz = pd.read_csv(ruta, index_col=0)

    matriz.index = matriz.index.astype(str)
    matriz.columns = matriz.columns.astype(str)

    libro = str(libro)

    if libro not in matriz.index:
        return None

    similitudes = matriz.loc[libro]

    recomendaciones = similitudes.drop(
        labels=[libro],
        errors="ignore"
    )

    recomendaciones = recomendaciones.sort_values(
        ascending=False,
        kind="stable"
    )

    return [
        (str(id_libro), float(similitud))
        for id_libro, similitud in recomendaciones.head(cantidad).items()
    ]
