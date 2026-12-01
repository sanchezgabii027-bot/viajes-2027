import os
import json
import urllib.request
import urllib.parse
import urllib.error

TOKEN = os.environ["TRAVELPAYOUTS_TOKEN"]

parametros = urllib.parse.urlencode({
    "currency": "usd",
    "period_type": "year",
    "page": 1,
    "limit": 30,
    "origin": "BUE",
    "show_to_affiliates": "true",
    "sorting": "price",
    "trip_class": 0
})

url = (
    "https://api.travelpayouts.com/v2/prices/latest?"
    + parametros
)

solicitud = urllib.request.Request(
    url,
    headers={
        "X-Access-Token": TOKEN,
        "Accept": "application/json"
    }
)

try:
    with urllib.request.urlopen(
        solicitud, timeout=30
    ) as respuesta:

        datos = json.loads(
            respuesta.read().decode("utf-8")
        )

    print("RESPUESTA DE TRAVELPAYOUTS")
    print("Éxito:", datos.get("success"))
    print("--------------------------------")

    for vuelo in datos.get("data", []):

        vigente = vuelo.get("actual")

        if vigente is True:
            estado = "VIGENTE"
        elif vigente is False:
            estado = "NO VIGENTE"
        else:
            estado = "SIN INFORMACION"

        print("ORIGEN:", vuelo.get("origin"))
        print("DESTINO:", vuelo.get("destination"))
        print("PRECIO USD:", vuelo.get("value"))
        print("IDA:", vuelo.get("depart_date"))
        print("VUELTA:", vuelo.get("return_date"))
        print("ENCONTRADO:", vuelo.get("found_at"))
        print("ESTADO:", estado)
        print("--------------------------------")

except urllib.error.HTTPError as error:
    print("ERROR HTTP:", error.code)
    print(error.read().decode("utf-8"))
    raise

except Exception as error:
    print("ERROR:", str(error))
    raise
