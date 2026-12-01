import os
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from html import unescape

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

BUSQUEDAS = [
    "viajes baratos para dos personas Argentina enero 2027",
    "paquetes para dos personas Brasil febrero 2027",
    "vuelos y hotel para dos personas Buenos Aires Brasil",
    "viajes económicos para dos personas Chile 2027",
    "paquetes turísticos dos personas menos de 1000000 pesos",
    "ofertas vacaciones dos personas enero febrero 2027",
    "escapadas económicas dos personas fin de semana largo 2027",
    "ofertas Carnaval 2027 dos personas Brasil",
    "hotel y transporte para dos personas Argentina 2027",
    "promociones viajes pareja verano 2027"
]

MAX_RESULTADOS = 15


def enviar_telegram(mensaje):

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    limite = 3500

    partes = []

    while len(mensaje) > limite:

        corte = mensaje.rfind("\n", 0, limite)

        if corte == -1:
            corte = limite

        partes.append(mensaje[:corte])
        mensaje = mensaje[corte:].lstrip()

    if mensaje:
        partes.append(mensaje)

    for parte in partes:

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
            solicitud,
            timeout=30
        ) as respuesta:

            print("Mensaje enviado correctamente")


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

    with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
        contenido = respuesta.read()

    raiz = ET.fromstring(contenido)

    resultados = []

    for item in raiz.findall(".//item")[:3]:
        titulo = item.findtext("title", "Sin titulo")
        enlace = item.findtext("link", "")

        resultados.append({
            "titulo": unescape(titulo),
            "enlace": enlace
        })

    return resultados


def main():
    ofertas = []
    enlaces_vistos = set()
    errores = 0

    for consulta in BUSQUEDAS:
        try:
            resultados = buscar_ofertas(consulta)

            for oferta in resultados:
                enlace = oferta["enlace"]

                if enlace and enlace not in enlaces_vistos:
                    enlaces_vistos.add(enlace)
                    ofertas.append(oferta)

        except Exception as error:
            print("Error:", consulta, error)
            errores += 1

   mensaje = (
    "✈️ OFERTAS VIAJERAS\n"
    "👥 Viajes para 2 personas\n"
    "💰 Presupuesto máximo: $1.000.000 ARS TOTAL\n"
    "🏨 Transporte + alojamiento\n"
    "🇦🇷 Argentina | 🇧🇷 Brasil | 🇨🇱 Chile\n"
    "📅 Enero y febrero 2027\n"
    "🏖️ Fines de semana largos\n\n"
)

    if ofertas:
        mensaje += "🔎 PUBLICACIONES ENCONTRADAS:\n\n"

        for numero, oferta in enumerate(
            ofertas[:MAX_RESULTADOS], start=1
        ):
            mensaje += (
                f"{numero}. {oferta['titulo']}\n"
                f"🔗 {oferta['enlace']}\n\n"
            )
    else:
        mensaje += "No se encontraron publicaciones.\n\n"

    mensaje += (
        f"📊 Total de publicaciones: {len(ofertas)}\n"
        f"⚠️ Búsquedas con error: {errores}\n\n"
        "ℹ️ Publicaciones para consultar. "
        "Los precios deben verificarse antes de reservar."
    )

    enviar_telegram(mensaje)


if __name__ == "__main__":
    main()
