import os
import json
import urllib.request
import urllib.parse
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
TRAVELPAYOUTS_TOKEN = os.environ["TRAVELPAYOUTS_TOKEN"]

ARCHIVO_HISTORIAL = "enviadas.json"
ARCHIVO_OFERTAS = "ofertas_guardadas.json"
ARCHIVO_RESUMEN = "estado_resumen.json"

PRESUPUESTO_ARS = 1600000
MAX_VUELOS_POR_DESTINO = 3
MAX_HOTELES_POR_DESTINO = 5

ZONA_HORARIA = ZoneInfo("America/Argentina/Buenos_Aires")

DESTINOS = [
    {"nombre": "Santiago de Chile", "bandera": "🇨🇱", "iata": "SCL", "location_key": "g294305"},
    {"nombre": "Florianópolis", "bandera": "🇧🇷", "iata": "FLN", "location_key": "g303576"},
    {"nombre": "Bariloche", "bandera": "🇦🇷", "iata": "BRC", "location_key": "g312848"},
    {"nombre": "Puerto Iguazú", "bandera": "🇦🇷", "iata": "IGR", "location_key": "g312806"},
    {"nombre": "Río de Janeiro", "bandera": "🇧🇷", "iata": "GIG", "location_key": "g303506"},
    {"nombre": "Mendoza", "bandera": "🇦🇷", "iata": "MDZ", "location_key": "g312781"},
    {"nombre": "Córdoba", "bandera": "🇦🇷", "iata": "COR", "location_key": "g312768"},
    {"nombre": "Foz do Iguaçu", "bandera": "🇧🇷", "iata": "IGU", "location_key": "g303444"},
    {"nombre": "Puerto Montt", "bandera": "🇨🇱", "iata": "PMC", "location_key": "g294298"}
]


def consultar_json(url, headers=None):
    solicitud = urllib.request.Request(
        url,
        headers=headers or {"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
        return json.loads(respuesta.read().decode("utf-8"))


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

        solicitud = urllib.request.Request(url, data=datos)

        with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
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


def cargar_ofertas_guardadas():
    try:
        with open(ARCHIVO_OFERTAS, "r", encoding="utf-8") as archivo:
            return json.load(archivo)

    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def guardar_ofertas_guardadas(ofertas):
    with open(ARCHIVO_OFERTAS, "w", encoding="utf-8") as archivo:
        json.dump(
            ofertas,
            archivo,
            ensure_ascii=False,
            indent=2
        )


def cargar_estado_resumen():
    try:
        with open(ARCHIVO_RESUMEN, "r", encoding="utf-8") as archivo:
            return json.load(archivo)

    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def guardar_estado_resumen(estado):
    with open(ARCHIVO_RESUMEN, "w", encoding="utf-8") as archivo:
        json.dump(
            estado,
            archivo,
            ensure_ascii=False,
            indent=2
        )


def obtener_dolar_tarjeta():
    url = "https://dolarapi.com/v1/dolares/tarjeta"
    datos = consultar_json(url)

    cotizacion = float(datos["venta"])

    if cotizacion <= 0:
        raise ValueError("Cotización del dólar tarjeta inválida")

    return cotizacion, datos.get("fechaActualizacion", "Sin fecha")


def buscar_vuelos(destino):
    parametros = urllib.parse.urlencode({
        "currency": "usd",
        "period_type": "year",
        "page": 1,
        "limit": 100,
        "origin": "BUE",
        "destination": destino["iata"],
        "show_to_affiliates": "true",
        "sorting": "price",
        "trip_class": 0
    })

    url = "https://api.travelpayouts.com/v2/prices/latest?" + parametros

    headers = {
        "X-Access-Token": TRAVELPAYOUTS_TOKEN,
        "Accept": "application/json"
    }

    datos = consultar_json(url, headers)
    resultados = datos.get("data") or []

    vuelos_validos = []

    for vuelo in resultados:
        try:
            if vuelo.get("actual") is not True:
                continue

            salida = date.fromisoformat(vuelo["depart_date"])
            regreso = date.fromisoformat(vuelo["return_date"])

            if salida.year != 2027:
                continue

            if salida.month not in (1, 2):
                continue

            noches = (regreso - salida).days

            if not (5 <= noches <= 7):
                continue

            precio = float(vuelo["value"])

            if precio <= 0:
                continue

            vuelo["noches"] = noches
            vuelo["precio_usd"] = precio

            vuelos_validos.append(vuelo)

        except (KeyError, ValueError, TypeError):
            continue

    vuelos_validos.sort(key=lambda x: x["precio_usd"])

    unicos = {}

    for vuelo in vuelos_validos:
        clave = (
            vuelo["depart_date"],
            vuelo["return_date"]
        )

        if clave not in unicos:
            unicos[clave] = vuelo

    return list(unicos.values())[:MAX_VUELOS_POR_DESTINO]


def buscar_hoteles(destino):
    parametros = urllib.parse.urlencode({
        "location_key": destino["location_key"],
        "limit": 10
    })

    url = "https://data.xotelo.com/api/list?" + parametros
    datos = consultar_json(url)

    resultado = datos.get("result") or {}
    hoteles = resultado.get("list") or []

    return hoteles[:MAX_HOTELES_POR_DESTINO]


def consultar_tarifa_hotel(hotel, salida, regreso):
    parametros = urllib.parse.urlencode({
        "hotel_key": hotel["key"],
        "chk_in": salida,
        "chk_out": regreso,
        "adults": 2,
        "rooms": 1,
        "currency": "USD"
    })

    url = "https://data.xotelo.com/api/rates?" + parametros
    datos = consultar_json(url)

    resultado = datos.get("result") or {}
    tarifas = resultado.get("rates") or []

    tarifas_validas = []

    for tarifa in tarifas:
        try:
            precio = float(tarifa["rate"])

            if precio > 0:
                tarifas_validas.append({
                    "proveedor": tarifa.get("name", "Proveedor"),
                    "precio_noche": precio
                })

        except (KeyError, ValueError, TypeError):
            continue

    if not tarifas_validas:
        return None

    return min(
        tarifas_validas,
        key=lambda x: x["precio_noche"]
    )


def calcular_ofertas(destino, vuelos, hoteles, dolar):
    ofertas = []

    for vuelo in vuelos:
        salida = vuelo["depart_date"]
        regreso = vuelo["return_date"]
        noches = vuelo["noches"]

        vuelos_dos_personas = vuelo["precio_usd"] * 2

        for hotel in hoteles:
            try:
                tarifa = consultar_tarifa_hotel(
                    hotel,
                    salida,
                    regreso
                )

                if tarifa is None:
                    continue

                alojamiento = tarifa["precio_noche"] * noches

                total_usd = vuelos_dos_personas + alojamiento
                total_ars = total_usd * dolar

                if total_ars > PRESUPUESTO_ARS:
                    continue

                ofertas.append({
                    "destino": destino["nombre"],
                    "bandera": destino["bandera"],
                    "salida": salida,
                    "regreso": regreso,
                    "noches": noches,
                    "hotel": hotel["name"],
                    "hotel_url": hotel.get("url", ""),
                    "proveedor": tarifa["proveedor"],
                    "vuelo_usd": vuelos_dos_personas,
                    "hotel_usd": alojamiento,
                    "total_usd": total_usd,
                    "total_ars": total_ars
                })

            except Exception as error:
                print(
                    "Error consultando hotel:",
                    hotel.get("name", "Sin nombre"),
                    error
                )

    ofertas.sort(key=lambda x: x["total_ars"])

    return ofertas


def generar_identificador(oferta):
    return "|".join([
        oferta["destino"],
        oferta["salida"],
        oferta["regreso"],
        oferta["hotel"],
        str(round(oferta["total_usd"], 2))
    ])


def actualizar_ofertas_guardadas(ofertas_nuevas, ofertas_guardadas, ahora):
    fecha_actual = ahora.isoformat()

    for oferta in ofertas_nuevas:
        identificador = generar_identificador(oferta)

        oferta["id"] = identificador
        oferta["fecha_busqueda"] = fecha_actual

        ofertas_guardadas[identificador] = oferta

    limite = ahora - timedelta(hours=36)

    ofertas_actualizadas = {}

    for identificador, oferta in ofertas_guardadas.items():
        try:
            fecha_oferta = datetime.fromisoformat(
                oferta["fecha_busqueda"]
            )

            if fecha_oferta >= limite:
                ofertas_actualizadas[identificador] = oferta

        except (KeyError, ValueError, TypeError):
            continue

    mejores = sorted(
        ofertas_actualizadas.values(),
        key=lambda x: x["total_ars"]
    )[:100]

    return {
        oferta["id"]: oferta
        for oferta in mejores
    }


def enviar_resumen_diario(ofertas_guardadas, dolar, fecha_dolar):
    ahora = datetime.now(ZONA_HORARIA)
    hoy = ahora.date().isoformat()

    estado = cargar_estado_resumen()

    if estado.get("ultima_fecha") == hoy:
        print("El resumen diario ya fue enviado hoy.")
        return

    ofertas = sorted(
        ofertas_guardadas.values(),
        key=lambda x: x["total_ars"]
    )[:5]

    mensaje = (
        "📊 RESUMEN DIARIO - OFERTAS VIAJERAS\n\n"
        "🏆 LAS 5 MEJORES OPORTUNIDADES\n\n"
        "👥 2 adultos\n"
        "💰 Presupuesto máximo: $1.600.000 ARS\n"
        "💳 Conversión: dólar tarjeta\n"
        f"💵 Cotización utilizada: ${dolar:,.2f}\n"
        f"📅 Actualización dólar: {fecha_dolar}\n\n"
    )

    if not ofertas:
        mensaje += (
            "Por el momento no encontramos ofertas verificables "
            "dentro del presupuesto.\n\n"
            "Seguiremos buscando nuevas oportunidades."
        )

    else:
        for numero, oferta in enumerate(ofertas, start=1):
            mensaje += (
                f"{numero}. {oferta['bandera']} {oferta['destino']}\n"
                f"📅 {oferta['salida']} al {oferta['regreso']}\n"
                f"🌙 {oferta['noches']} noches\n"
                f"🏨 {oferta['hotel']}\n"
                f"✈️ Vuelos para dos: USD {oferta['vuelo_usd']:.2f}\n"
                f"🛏️ Estadía completa: USD {oferta['hotel_usd']:.2f}\n"
                f"🇦🇷 Alojamiento aprox. en pesos: ${oferta['hotel_usd'] * dolar:,.0f}\n"
                f"💵 Total estimado del viaje: USD {oferta['total_usd']:.2f}\n"
                f"🇦🇷 Total estimado en pesos: ${oferta['total_ars']:,.0f}\n"
            )

            if oferta.get("hotel_url"):
                mensaje += f"🔗 Hotel: {oferta['hotel_url']}\n"

            mensaje += "\n"

        mensaje += (
            "ℹ️ Estas son las mejores ofertas registradas "
            "en las últimas 36 horas.\n"
            "Los precios son orientativos y deben verificarse "
            "al momento de reservar."
        )

    enviar_telegram(mensaje)

    estado["ultima_fecha"] = hoy
    guardar_estado_resumen(estado)

    print("Resumen diario enviado:", hoy)


def main():
    historial = cargar_historial()
    ofertas_guardadas = cargar_ofertas_guardadas()

    errores = 0
    ofertas_nuevas = []
    todas_las_ofertas = []

    ahora = datetime.now(ZONA_HORARIA)

    try:
        dolar, fecha_dolar = obtener_dolar_tarjeta()

        print("Dólar tarjeta:", dolar)
        print("Fecha cotización:", fecha_dolar)

    except Exception as error:
        print("No se pudo consultar el dólar tarjeta:", error)

        enviar_telegram(
            "⚠️ OFERTAS VIAJERAS\n\n"
            "No pudimos actualizar el dólar tarjeta. "
            "Se cancela esta búsqueda para evitar cálculos incorrectos."
        )

        return

    for destino in DESTINOS:
        try:
            vuelos = buscar_vuelos(destino)
            hoteles = buscar_hoteles(destino)

            print(
                destino["nombre"],
                "- vuelos:",
                len(vuelos),
                "- hoteles:",
                len(hoteles)
            )

            ofertas = calcular_ofertas(
                destino,
                vuelos,
                hoteles,
                dolar
            )

            for oferta in ofertas:
                identificador = generar_identificador(oferta)
                oferta["id"] = identificador

                todas_las_ofertas.append(oferta)

                if identificador not in historial:
                    ofertas_nuevas.append(oferta)

        except Exception as error:
            print(
                "Error en destino:",
                destino["nombre"],
                error
            )

            errores += 1

    ofertas_guardadas = actualizar_ofertas_guardadas(
        todas_las_ofertas,
        ofertas_guardadas,
        ahora
    )

    guardar_ofertas_guardadas(ofertas_guardadas)

    ofertas_nuevas.sort(key=lambda x: x["total_ars"])

    seleccionadas = ofertas_nuevas[:10]

    if seleccionadas:
        mensaje = (
            "✈️ OFERTAS VIAJERAS\n\n"
            "👥 2 adultos\n"
            "💰 Presupuesto máximo: $1.600.000 ARS\n"
            "💳 Conversión: dólar tarjeta\n"
            f"💵 Cotización utilizada: ${dolar:,.2f}\n"
            f"📅 Actualización dólar: {fecha_dolar}\n"
            "🏨 Vuelo + alojamiento\n\n"
            "🔥 OPORTUNIDADES ENCONTRADAS:\n\n"
        )

        for numero, oferta in enumerate(seleccionadas, start=1):
            mensaje += (
                f"{numero}. {oferta['bandera']} {oferta['destino']}\n"
                f"📅 {oferta['salida']} al {oferta['regreso']}\n"
                f"🌙 {oferta['noches']} noches\n"
                f"🏨 {oferta['hotel']}\n"
                f"✈️ Vuelos para dos: USD {oferta['vuelo_usd']:.2f}\n"
                f"🛏️ Estadía completa: USD {oferta['hotel_usd']:.2f}\n"
                f"🇦🇷 Alojamiento aprox. en pesos: ${oferta['hotel_usd'] * dolar:,.0f}\n"
                f"💵 Total estimado del viaje: USD {oferta['total_usd']:.2f}\n"
                f"🇦🇷 Total estimado en pesos: ${oferta['total_ars']:,.0f}\n"
                f"🔎 Proveedor hotel: {oferta['proveedor']}\n"
            )

            if oferta["hotel_url"]:
                mensaje += f"🔗 Hotel: {oferta['hotel_url']}\n"

            mensaje += "\n"

        mensaje += (
            "ℹ️ Precios orientativos, sujetos a disponibilidad, "
            "impuestos y confirmación al reservar."
        )

        enviar_telegram(mensaje)

        for oferta in seleccionadas:
            historial.add(oferta["id"])

    else:
        enviar_telegram(
            "✈️ OFERTAS VIAJERAS\n\n"
            "No encontramos nuevas combinaciones verificables "
            "dentro del presupuesto de $1.600.000 ARS.\n\n"
            "Seguiremos buscando."
        )

    guardar_historial(historial)

    # Resumen diario: se envía desde las 9:00 de Argentina.
    ahora = datetime.now(ZONA_HORARIA)

    if ahora.hour >= 9:
        enviar_resumen_diario(
            ofertas_guardadas,
            dolar,
            fecha_dolar
        )

    print("Ofertas nuevas:", len(ofertas_nuevas))
    print("Ofertas guardadas:", len(ofertas_guardadas))
    print("Ofertas seleccionadas:", len(seleccionadas))
    print("Historial guardado:", len(historial))
    print("Errores:", errores)


if __name__ == "__main__":
    main()
