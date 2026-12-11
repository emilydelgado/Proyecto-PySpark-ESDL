
from pathlib import Path
import string
import math
import json
import pandas as pd

from pyspark.sql import SparkSession
from nltk.corpus import stopwords


CARPETA_LIBROS = Path("libros")
CARPETA_DATOS = Path("datos")
CARPETA_RESULTADOS = Path("resultados ")


def procesar_libros():

    spark = SparkSession.builder \
        .appName("ProcesamientoLibros") \
        .master("local[*]") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    palabras_comunes = set(stopwords.words("english"))

    documentos = []

    for archivo in CARPETA_LIBROS.glob("*.txt"):

        texto = archivo.read_text(encoding="utf-8", errors="ignore")
        texto = texto.lower()
        texto = texto.translate(str.maketrans("", "", string.punctuation))

        palabras = texto.split()
        palabras = [p for p in palabras if p not in palabras_comunes]

        documentos.append((archivo.stem, palabras))

    if not documentos:
        spark.stop()
        return None

    rdd = spark.sparkContext.parallelize(documentos)

    total_libros = len(documentos)

    frecuencias = rdd.flatMap(
        lambda libro: [((libro[0], palabra), 1) for palabra in libro[1]]
    ).reduceByKey(lambda a, b: a + b)

    frecuencia_documentos = rdd.flatMap(
        lambda libro: [(palabra, 1) for palabra in set(libro[1])]
    ).reduceByKey(lambda a, b: a + b).collectAsMap()

    longitudes = rdd.map(
        lambda libro: (libro[0], len(libro[1]))
    ).collectAsMap()

    pesos = frecuencias.map(
        lambda dato: (
            dato[0][0],
            dato[0][1],
            (dato[1] / longitudes[dato[0][0]]) *
            (math.log(
                (total_libros + 1) /
                (frecuencia_documentos[dato[0][1]] + 1)
            ) + 1)
        )
    ).collect()

    vectores = {}

    for libro, palabra, peso in pesos:
        if libro not in vectores:
            vectores[libro] = {}

        vectores[libro][palabra] = round(peso, 6)

    CARPETA_DATOS.mkdir(exist_ok=True)

    with open(CARPETA_DATOS / "vectores_peso.json", "w", encoding="utf-8") as archivo:
        json.dump(vectores, archivo, indent=4)

    filas = []

    for libro, palabras in vectores.items():
        for palabra, peso in sorted(
            palabras.items(), key=lambda x: x[1], reverse=True
        )[:10]:
            filas.append([libro, palabra, peso])

    tabla_pesos = pd.DataFrame(
        filas,
        columns=["Libro", "Palabra", "Peso TF-IDF"]
    )

    nombres = list(vectores.keys())
    pares = [(a, b) for a in nombres for b in nombres]

    def similitud(par):
        a, b = par

        vector_a = vectores[a]
        vector_b = vectores[b]

        producto = sum(
            valor * vector_b.get(palabra, 0)
            for palabra, valor in vector_a.items()
        )

        norma_a = math.sqrt(sum(v ** 2 for v in vector_a.values()))
        norma_b = math.sqrt(sum(v ** 2 for v in vector_b.values()))

        if norma_a == 0 or norma_b == 0:
            return a, b, 0

        return a, b, round(producto / (norma_a * norma_b), 4)

    resultados = spark.sparkContext.parallelize(pares).map(similitud).collect()

    matriz = {libro: {} for libro in nombres}

    for a, b, valor in resultados:
        matriz[a][b] = valor

    tabla_similitudes = pd.DataFrame.from_dict(matriz, orient="index")
    tabla_similitudes.index.name = "Libro"

    CARPETA_RESULTADOS.mkdir(exist_ok=True)
    tabla_similitudes.to_csv(CARPETA_RESULTADOS / "matriz_similitudes.csv")

    spark.stop()

    return {
        "tabla_pesos": tabla_pesos.to_html(index=False, classes="tabla-resultados", border=0),
        "tabla_similitudes": tabla_similitudes.to_html(classes="tabla-resultados", border=0)
    }
