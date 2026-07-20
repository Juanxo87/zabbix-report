import requests
from config import ZABBIX_URL, ZABBIX_TOKEN, TIMEOUT


def llamar_api(metodo, parametros=None):
    if parametros is None:
        parametros = {}

    payload = {
        "jsonrpc": "2.0",
        "method": metodo,
        "params": parametros,
        "id": 1
    }

    headers = {
        "Content-Type": "application/json-rpc"
    }

    # apiinfo.version no utiliza autenticación
    if metodo != "apiinfo.version":
        headers["Authorization"] = f"Bearer {ZABBIX_TOKEN}"

    respuesta = requests.post(
        ZABBIX_URL,
        headers=headers,
        json=payload,
        timeout=TIMEOUT
    )

    respuesta.raise_for_status()

    datos = respuesta.json()

    if "error" in datos:
        raise Exception(datos["error"])

    return datos["result"]
