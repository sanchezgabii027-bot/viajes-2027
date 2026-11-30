import os
import json
import urllib.request
import urllib.parse

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def enviar_mensaje(texto):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    datos = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": texto
    }).encode()

    solicitud = urllib.request.Request(url, data=datos)

    with urllib.request.urlopen(solicitud) as respuesta:
        return json.loads(respuesta.read())

def main():
    mensaje = """
✈️ OFERTAS VIAJERAS

¡El bot está funcionando!

🌎 Destinos:
🇦🇷 Argentina
🇧🇷 Brasil
🇨🇱 Chile

🔎 Próximamente recibirás ofertas
de vuelos, hoteles y paquetes turísticos.
"""
    enviar_mensaje(mensaje)

if __name__ == "__main__":
    main()
