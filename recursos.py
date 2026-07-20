from api import llamar_api


def obtener_hosts():
    return llamar_api(
        "host.get",
        {
            "output": ["hostid", "host", "name"],
            "filter": {"status": 0},
            "sortfield": "name"
        }
    )


def obtener_recursos(hostid):
    items = llamar_api(
        "item.get",
        {
            "hostids": hostid,
            "output": [
                "itemid",
                "name",
                "key_",
                "lastvalue",
                "units"
            ],
            "filter": {
                "state": 0
            }
        }
    )

    cpu = None
    memoria = None
    discos = []

    for item in items:
        clave = item["key_"]
        valor = item["lastvalue"]

        if clave == "system.cpu.util":
            cpu = valor

        elif clave == "vm.memory.util":
            memoria = valor

        elif (
            clave.startswith("vfs.fs.dependent.size[")
            and ",pused]" in clave
            and valor
        ):
            unidad = clave.split("[", 1)[1].split(",", 1)[0]

            discos.append(
                {
                    "unidad": unidad,
                    "uso": valor
                }
            )

    return cpu, memoria, discos
