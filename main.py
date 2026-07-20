from inventario import obtener_inventario
from pdf import generar_pdf
from recursos import obtener_hosts, obtener_recursos
from correo import enviar_reporte

def convertir_porcentaje(valor):
    if valor in (None, ""):
        return None

    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def main():
    servidores = []
    hosts = obtener_hosts()

    print(f"Hosts encontrados: {len(hosts)}")

    for host in hosts:
        print(f"Leyendo: {host['name']}")

        cpu, memoria, discos = obtener_recursos(host["hostid"])
        inventario = obtener_inventario(host["hostid"])

        cpu = convertir_porcentaje(cpu)
        memoria = convertir_porcentaje(memoria)

        discos_validos = []

        for disco in discos:
            uso = convertir_porcentaje(disco.get("uso"))

            if uso is None:
                continue

            discos_validos.append(
                {
                    "unidad": disco.get("unidad", ""),
                    "uso": uso,
                }
            )

        # Omitir hosts sin información útil.
        if cpu is None and memoria is None and not discos_validos:
            continue

        servidor = {
            "nombre": host["name"],
            "ip": inventario.get("ip"),
            "cpu": cpu,
            "memoria": memoria,
            "discos": discos_validos,
            "modelo": inventario.get("modelo"),
            "fabricante": inventario.get("fabricante"),
            "serie": inventario.get("serie"),
            "sistema_operativo": inventario.get(
                "sistema_operativo"
            ),
        }

        servidores.append(servidor)

    print(f"Servidores procesados: {len(servidores)}")

    if not servidores:
        print("No se encontraron servidores con información disponible.")
        return

    ruta_pdf = generar_pdf(servidores)
    print(f"Reporte creado: {ruta_pdf}")

    enviar_reporte(ruta_pdf)

    print("Reporte enviado correctamente.")


if __name__ == "__main__":
    main()
