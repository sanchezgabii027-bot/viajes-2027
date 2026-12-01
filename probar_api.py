import os
import json
import urllib.request
import urllib.parse

TOKEN = os.environ["TRAVELPAYOUTS_TOKEN"]

DESTINOS = {
    "AR": "ARGENTINA",
    "BR": "BRASIL",
    "CL": "CHILE"
}

for codigo, pais in DESTINOS.items():

    print("\nPAIS:", pais)

    parametros = urllib.parse.urlencode({
        "currency": "usd",
        "period_type": "year",
        "page": 1,
        "limit": 100,
        "origin": "BUE",
        "destination": codigo,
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

        print("API EXITOSA:", datos.get("success"))

        for vuelo in datos.get("data", []):

            ida = vuelo.get("depart_date", "")
            vuelta = vuelo.get("return_date", "")

            if ida.startswith(("2027-01", "2027-02")):

                if vuelo.get("actual") is True:

                    print(
                        vuelo.get("origin"),
                        "->",
                        vuelo.get("destination"),
                        "PRECIO USD:",
                        vuelo.get("value"),
                        "IDA:",
                        ida,
                        "VUELTA:",
                        vuelta
                    )

    except Exception as error:
        print("ERROR:", pais, error)
