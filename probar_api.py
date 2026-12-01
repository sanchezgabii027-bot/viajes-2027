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
    "limit": 10,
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
    with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
        datos = json.loads(respuesta.read().decode("utf-8"))

    print("RESPUESTA DE TRAVELPAYOUTS")
    print("Éxito:", datos.get("success"))

    for vuelo in datos.get("data", [])[:10]:
        print(
            vuelo.get("origin"),
            "->",
            vuelo.get("destination"),
            "Precio:",
            vuelo.get("value"),
            vuelo.get("depart_date"),
            vuelo.get("return_date")
        )

except urllib.error.HTTPError as error:
    print("ERROR HTTP:", error.code)
    print(error.read().decode("utf-8"))
    raise

except Exception as error:
    print("ERROR:", str(error))
    raise
