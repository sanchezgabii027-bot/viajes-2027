```python
import os
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
import json

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

BUSQUEDAS = [
    "vuelos baratos Buenos Aires enero febrero 2027",
    "ofertas viajes Argentina verano 2027",
    "ofertas vuelos Brasil Buenos Aires 2027",
    "ofertas vuelos Chile Buenos Aires 2027",
    "paquetes turisticos Brasil verano 2027",
    "hoteles ofertas Argentina verano 2027",
    "promociones micros vacaciones Argentina",
    "ofertas viajes fin de semana largo Argentina",
    "ofertas turismo Carnaval 2027 Brasil"
]


def enviar_telegram(mensaje):

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    datos = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": mensaje,
        "disable_web_page_preview": True
    }).encode()

    solicitud = urllib.request.Request(url, data=datos)

    with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
        return respuesta.read()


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

    for item in raiz.findall(".//item")[:5]:

        titulo = item.findtext("title", "Sin título")
        enlace = item.findtext("link", "")

        resultados.append({
            "titulo": titulo,
            "enlace": enlace
        })

    return resultados


def main():

    enviar_telegram(
        "✈️ OFERTAS VIAJERAS\n"
        "Iniciando búsqueda de promociones.\n"
        "🇦🇷 Argentina | 🇧🇷 Brasil | 🇨🇱 Chile"
    )

    total = 0

    for consulta in BUSQUEDAS:

        try:
            ofertas = buscar_ofertas(consulta)

            for oferta in ofertas:

                mensaje = (
                    "🌎 POSIBLE OFERTA DE VIAJE\n\n"
                    + oferta["titulo"]
                    + "\n\n🔗 Consultar publicación:\n"
                    + oferta["enlace"]
                )

                enviar_telegram(mensaje)
                total += 1

        except Exception as error:
            print("Error en búsqueda:", consulta, error)

    enviar_telegram(
        f"✅ Búsqueda finalizada.\n"
        f"Publicaciones encontradas: {total}\n"
        f"Próxima búsqueda según programación."
    )


if __name__ == "__main__":
    main()
```
