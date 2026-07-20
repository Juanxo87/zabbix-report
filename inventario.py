from api import llamar_api


def obtener_inventario(hostid):
    hosts = llamar_api(
        "host.get",
        {
            "hostids": hostid,
            "output": [
                "hostid",
                "host",
                "name"
            ],
            "selectInventory": [
                "type",
                "model",
                "serialno_a",
                "vendor",
                "os",
                "hardware"
            ],
            "selectInterfaces": [
                "ip",
                "dns",
                "main",
                "type"
            ]
        }
    )

    if not hosts:
        return {}

    host = hosts[0]

    inventario = host.get("inventory", {}) or {}
    interfaces = host.get("interfaces", []) or []

    ip_principal = None

    for interfaz in interfaces:
        if interfaz.get("main") == "1":
            ip_principal = interfaz.get("ip")
            break

    if not ip_principal and interfaces:
        ip_principal = interfaces[0].get("ip")

    datos = {
        "ip": ip_principal,
        "tipo": inventario.get("type"),
        "modelo": inventario.get("model"),
        "serie": inventario.get("serialno_a"),
        "fabricante": inventario.get("vendor"),
        "sistema_operativo": inventario.get("os"),
        "hardware": inventario.get("hardware")
    }

    return {
        clave: valor
        for clave, valor in datos.items()
        if valor not in (None, "", "N/D")
    }
