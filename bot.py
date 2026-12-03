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
                print("Error consultando hotel:", hotel.get("name", "Sin nombre"), error)

    ofertas.sort(key=lambda x: x["total_ars"])
    return ofertas


def main():
    historial = cargar_historial()
    errores = 0
    ofertas_nuevas = []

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

            ofertas = calcular_ofertas(destino, vuelos, hoteles, dolar)

            for oferta in ofertas:
                identificador = "|".join([
                    oferta["destino"],
                    oferta["salida"],
                    oferta["regreso"],
                    oferta["hotel"],
                    str(round(oferta["total_usd"], 2))
                ])
                if identificador not in historial:
                    oferta["id"] = identificador
                    ofertas_nuevas.append(oferta)

        except Exception as error:
            print("Error en destino:", destino["nombre"], error)
            errores += 1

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
                f"🛏️ Hotel: USD {oferta['hotel_usd']:.2f}\n"
                f"💵 Total estimado: USD {oferta['total_usd']:.2f}\n"
                f"🇦🇷 Total en pesos: ${oferta['total_ars']:,.0f}\n"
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
    print("Ofertas nuevas:", len(ofertas_nuevas))
    print("Ofertas seleccionadas:", len(seleccionadas))
    print("Historial guardado:", len(historial))
    print("Errores:", errores)


if __name__ == "__main__":
    main()
