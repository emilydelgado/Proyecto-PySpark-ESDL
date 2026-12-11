
from flask import Flask, render_template, request
from pathlib import Path
from recomendaciones import obtener_palabras_representativas
from recomendaciones import obtener_palabras_representativas, recomendar_libros
from descargar_libros import obtener_libros, descargar_libro
from procesamiento import procesar_libros 
app = Flask(__name__)
CARPETA_LIBROS = Path(__file__).resolve().parent / "libros"


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/boton1")
def boton1():
    libros = obtener_libros(100)
    return render_template("boton1.html", libros=libros)



@app.route("/descargar", methods=["POST"])
def descargar():
    seleccionados = request.form.getlist("libros")

    print("Libros seleccionados:", seleccionados)

    libros = obtener_libros(100)

    if not seleccionados:
        print("No seleccionaste ningun libro")
        return render_template("boton1.html", libros=libros)

    for libro in libros:
        if libro["url"] in seleccionados:
            descargar_libro(libro)

    return render_template("boton1.html", libros=libros)


@app.route("/boton2")
def boton2():
    return render_template("boton2.html")

@app.route("/procesar", methods=["POST"])
def procesar():
    resultados = procesar_libros()

    if resultados is None:
        return render_template("boton2.html", mensaje="No hay libros descargados.")

    return render_template("boton2.html", **resultados)


@app.route("/boton3")
def boton3():
    archivos = list(Path("libros").glob("*.txt"))

    titulos = {
        "84": "Frankenstein",
        "1342": "Pride and Prejudice",
        "2701": "Moby Dick",
        "11": "Alice's Adventures in Wonderland",
        "1661": "The Adventures of Sherlock Holmes"
    }

    libros = [
        {
            "id": archivo.stem,
            "titulo": titulos.get(archivo.stem, archivo.stem)
        }
        for archivo in archivos
    ]

    return render_template("boton3.html", libros=libros)


@app.route("/obtener_palabras", methods=["POST"])
def obtener_palabras():
    archivos = list(Path("libros").glob("*.txt"))

    titulos = {
        "84": "Frankenstein",
        "1342": "Pride and Prejudice",
        "2701": "Moby Dick",
        "11": "Alice's Adventures in Wonderland",
        "1661": "The Adventures of Sherlock Holmes"
    }

    libros = [
        {
            "id": archivo.stem,
            "titulo": titulos.get(archivo.stem, archivo.stem)
        }
        for archivo in archivos
    ]

    libro = request.form.get("libro")
    cantidad = request.form.get("cantidad")

    if not libros:
        return render_template(
            "boton3.html",
            libros=libros,
            mensaje="Primero descarga libros desde el botón 1."
        )

    if libro not in [archivo["id"] for archivo in libros]:
        return render_template(
            "boton3.html",
            libros=libros,
            mensaje="Selecciona un libro válido."
        )

    try:
        cantidad = int(cantidad)
        if cantidad < 1:
            raise ValueError
    except (ValueError, TypeError):
        return render_template(
            "boton3.html",
            libros=libros,
            mensaje="Ingresa una cantidad entera mayor que cero.",
            libro_seleccionado=libro
        )

    if not Path("datos/vectores_peso.json").exists():
        return render_template(
            "boton3.html",
            libros=libros,
            mensaje="Primero ejecuta el botón 2 para generar los vectores TF-IDF.",
            libro_seleccionado=libro,
            cantidad=cantidad
        )

    palabras = obtener_palabras_representativas(libro, cantidad)

    if palabras is None:
        return render_template(
            "boton3.html",
            libros=libros,
            mensaje="No se encontraron los vectores de este libro. Ejecuta nuevamente el botón 2.",
            libro_seleccionado=libro,
            cantidad=cantidad
        )

    return render_template(
        "boton3.html",
        libros=libros,
        libro_seleccionado=libro,
        cantidad=cantidad,
        palabras=palabras
    )

@app.route("/boton4")
def boton4():
    archivos = list(CARPETA_LIBROS.glob("*.txt"))
    titulos = {
        "84": "Frankenstein",
        "1342": "Pride and Prejudice",
        "2701": "Moby Dick",
        "11": "Alice's Adventures in Wonderland",
        "1661": "The Adventures of Sherlock Holmes"
    }

    libros = [
        {
            "id": archivo.stem,
            "titulo": titulos.get(archivo.stem, archivo.stem)
        }
        for archivo in archivos
    ]

    return render_template("boton4.html", libros=libros)


@app.route("/recomendar", methods=["POST"])
def recomendar():
    archivos = list(CARPETA_LIBROS.glob("*.txt"))

    titulos = {
        "84": "Frankenstein",
        "1342": "Pride and Prejudice",
        "2701": "Moby Dick",
        "11": "Alice's Adventures in Wonderland",
        "1661": "The Adventures of Sherlock Holmes"
    }

    libros = [
        {
            "id": archivo.stem,
            "titulo": titulos.get(archivo.stem, archivo.stem)
        }
        for archivo in archivos
    ]

    libro = request.form.get("libro")
    cantidad = request.form.get("cantidad")

    if not libros:
        return render_template(
            "boton4.html",
            libros=libros,
            mensaje="Primero descarga libros desde el botón 1."
        )

    if libro not in [archivo["id"] for archivo in libros]:
        return render_template(
            "boton4.html",
            libros=libros,
            mensaje="Selecciona un libro válido."
        )

    try:
        cantidad = int(cantidad)
        if cantidad < 1:
            raise ValueError
    except (ValueError, TypeError):
        return render_template(
            "boton4.html",
            libros=libros,
            mensaje="Ingresa una cantidad entera mayor que cero.",
            libro_seleccionado=libro
        )

    if not Path("resultados/matriz_similitudes.csv").exists():
        return render_template(
            "boton4.html",
            libros=libros,
            mensaje="Primero ejecuta el botón 2 para generar la matriz de similitudes.",
            libro_seleccionado=libro,
            cantidad=cantidad
        )

    recomendaciones = recomendar_libros(libro, cantidad)

    if recomendaciones is None:
        return render_template(
            "boton4.html",
            libros=libros,
            mensaje="No se encontraron datos de similitud para este libro. Ejecuta nuevamente el botón 2.",
            libro_seleccionado=libro,
            cantidad=cantidad
        )

    return render_template(
        "boton4.html",
        libros=libros,
        libro_seleccionado=libro,
        cantidad=cantidad,
        recomendaciones=recomendaciones,
        titulos=titulos
    )


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)