import os
import json
import urllib.request
import urllib.parse
import urllib.error
import xml.etree.ElementTree as ET
from html import unescape

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

ARCHIVO_HISTORIAL = "enviadas.json"
MAX_RESULTADOS = 10
PRESUPUESTO = 1000000

BUSQUEDAS = [
    "viajes baratos para dos personas Argentina enero 2027",
    "paquetes para dos personas Brasil febrero 2027",
    "vuelos y hotel para dos personas Buenos Aires Brasil",
    "viajes económicos para dos personas Chile 2027",
    "ofertas vacaciones dos personas enero febrero 2027",
    "escapadas económicas fin de semana largo 2027",
    "ofertas Carnaval 2027 Brasil",
    "hoteles económicos Argentina verano 2027",
    "promociones viajes pareja verano 2027",
    "paquetes turísticos económicos Brasil 2027"
]

PALABRAS_CLAVE = [
    "oferta",
    "descuento",
    "promo",
    "promoción",
    "barato",
    "económico",
    "rebaja",
    "liquidación",
    "último momento",
    "paquete"
]


def enviar_telegram(mensaje):

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    while mensaje:

        parte = mensaje[:3500]

        if len(mensaje) > 3500:
            corte = parte.rfind("\n")
            if corte > 0:
                parte = parte[:corte]

        mensaje = mensaje[len(parte):].lstrip()

        datos = urllib.parse.urlencode({
            "chat_id": CHAT_ID,
            "text": parte,
            "disable_web_page_preview": True
        }).encode("utf-8")

        solicitud = urllib.request.Request(
            url,
            data=datos
        )

        with urllib.request.urlopen(
            solicitud, timeout=30
        ) as respuesta:
            print(respuesta.read().decode("utf-8"))


def cargar_historial():

    try:
        with open(ARCHIVO_HISTORIAL, "r", encoding="utf-8") as archivo:
            return set(json.load(archivo))

    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def guardar_historial(historial):

    with open(ARCHIVO_HISTORIAL, "w", encoding="utf-8") as archivo:
        json.dump(
            sorted(historial),
            archivo,
            ensure_ascii=False,
            indent=2
        )


def buscar_ofertas(consulta):

    parametros = urllib.parse.urlencode({
        "q": consulta,
        "hl": "es-419",
        "gl": "AR",
        "ceid": "AR:es-419"
    })

    url = "https://news.google.com/rss/search?" + parametros

    solicitud = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(
        solicitud, timeout=30
    ) as respuesta:
        contenido = respuesta.read()

    raiz = ET.fromstring(contenido)
    resultados = []

    for item in raiz.findall(".//item")[:5]:

        titulo = unescape(
            item.findtext("title", "Sin título")
        )

        enlace = item.findtext("link", "")

        if enlace:
            resultados.append({
                "titulo": titulo,
                "enlace": enlace
            })

    return resultados


def puntuar_oferta(titulo):

    texto = titulo.lower()
    puntos = 0

    for palabra in PALABRAS_CLAVE:
        if palabra in texto:
            puntos += 2

    if "dos personas" in texto:
        puntos += 3

    if "brasil" in texto or "chile" in texto:
        puntos += 1

    if "enero" in texto or "febrero" in texto:
        puntos += 2

    if "fin de semana largo" in texto:
        puntos += 3

    return puntos


def main():

    historial = cargar_historial()
    nuevas = []
    errores = 0

    for consulta in BUSQUEDAS:

        try:
            resultados = buscar_ofertas(consulta)

            for oferta in resultados:

                enlace = oferta["enlace"]

                if enlace not in historial:

                    oferta["puntos"] = puntuar_oferta(
                        oferta["titulo"]
                    )

                    nuevas.append(oferta)
                    historial.add(enlace)

        except Exception as error:
            print("Error:", consulta, error)
            errores += 1

    nuevas.sort(
        key=lambda oferta: oferta["puntos"],
        reverse=True
    )

    seleccionadas = nuevas[:MAX_RESULTADOS]

    if seleccionadas:

        mensaje = (
            "✈️ OFERTAS VIAJERAS\n\n"
            "👥 Para dos personas\n"
            "💰 Presupuesto objetivo: $1.000.000 ARS\n"
            "🏨 Transporte + alojamiento\n"
            "🇦🇷 Argentina | 🇧🇷 Brasil | 🇨🇱 Chile\n"
            "📅 Enero y febrero 2027\n\n"
            "🔥 NUEVAS PUBLICACIONES:\n\n"
        )

        for numero, oferta in enumerate(
            seleccionadas, start=1
        ):

            mensaje += (
                f"{numero}. {oferta['titulo']}\n"
                f"⭐ Relevancia: {oferta['puntos']} puntos\n"
                f"🔗 {oferta['enlace']}\n\n"
            )

        mensaje += (
            "ℹ️ Son publicaciones ordenadas por relevancia. "
            "Los precios y la disponibilidad deben verificarse."
        )

        enviar_telegram(mensaje)

    else:

        enviar_telegram(
            "✈️ OFERTAS VIAJERAS\n\n"
            "No encontramos publicaciones nuevas.\n"
            "Seguiremos buscando oportunidades."
        )

    guardar_historial(historial)

    print("Nuevas publicaciones:", len(nuevas))
    print("Historial guardado:", len(historial))
    print("Errores de búsqueda:", errores)


if __name__ == "__main__":
    main()
