import os
import json
import urllib.request
import urllib.parse

TOKEN = os.environ["TRAVELPAYOUTS_TOKEN"]

DESTINOS = {
    "COR": "Cordoba",
    "MDZ": "Mendoza",
    "SLA": "Salta",
    "BRC": "Bariloche",
    "IGR": "Iguazu",
    "FLN": "Florianopolis",
    "GIG": "Rio de Janeiro",
    "GRU": "Sao Paulo",
    "SCL": "Santiago de Chile",
    "PMC": "Puerto Montt",
    "CJC": "Calama"
}

for codigo, nombre in DESTINOS.items():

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
        headers={"X-Access-Token": TOKEN}
    )

    try:
        with urllib.request.urlopen(
            solicitud, timeout=30
        ) as respuesta:

            datos = json.loads(
                respuesta.read().decode("utf-8")
            )

        print("\nDESTINO:", nombre)

        for vuelo in datos.get("data", []):

            ida = vuelo.get("depart_date", "")
            vuelta = vuelo.get("return_date", "")

            if (
                ida.startswith(("2027-01", "2027-02"))
                and vuelo.get("actual") is True
                and vuelta
            ):
                print(
                    "PRECIO USD:", vuelo.get("value"),
                    "| IDA:", ida,
                    "| VUELTA:", vuelta
                )

    except Exception as error:
        print("ERROR:", nombre, error)
