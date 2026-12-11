
import requests
from bs4 import BeautifulSoup
from pathlib import Path

URL_TOP_100 = "https://www.gutenberg.org/browse/scores/top.html"
CARPETA_LIBROS = Path("libros")


def obtener_lista_libros():
    try:
        respuesta = requests.get(URL_TOP_100, timeout=30)
        respuesta.raise_for_status()

        sopa = BeautifulSoup(respuesta.text, "html.parser")

        print("Conexion exitosa con Project Gutenberg")

        return sopa

    except requests.RequestException as error:
        print("Error al conectar:", error)
        return None



def obtener_libros(cantidad):
    sopa = obtener_lista_libros()

    if sopa is None:
        return []

    libros = []

    encabezados = sopa.find_all("h2")

    for encabezado in encabezados:
        if "Top 100 EBooks" in encabezado.get_text():
            lista = encabezado.find_next("ol")
            break
    else:
        print("No se encontro la lista de libros")
        return []

    for enlace in lista.find_all("a", href=True)[:cantidad]:
        titulo = enlace.get_text(strip=True)
        url = "https://www.gutenberg.org" + enlace["href"]

        libros.append({
            "titulo": titulo,
            "url": url
        })

    return libros



def descargar_libro(libro):
    try:
        respuesta = requests.get(libro["url"], timeout=30)
        respuesta.raise_for_status()

        sopa = BeautifulSoup(respuesta.text, "html.parser")

        enlace_txt = sopa.find("a", href=lambda href: href and ".txt" in href.lower())

        if enlace_txt is None:
            print("No se encontro el TXT:", libro["titulo"])
            return

        url_txt = "https://www.gutenberg.org" + enlace_txt["href"]

        CARPETA_LIBROS.mkdir(exist_ok=True)

        nombre = libro["url"].split("/")[-1] + ".txt"
        ruta = CARPETA_LIBROS / nombre

        if ruta.exists():
            print("El libro ya existe:", nombre)
            return

        archivo = requests.get(url_txt, timeout=60)
        archivo.raise_for_status()

        ruta.write_bytes(archivo.content)

        print("Libro descargado:", nombre)

    except requests.RequestException as error:
        print("Error al descargar:", error)



def descargar_libros(cantidad):
    if cantidad < 1 or cantidad > 100:
        print("Ingresa una cantidad entre 1 y 100")
        return

    libros = obtener_libros(cantidad)

    if not libros:
        return

    for libro in libros:
        descargar_libro(libro)

    print("Proceso de descarga terminado")
