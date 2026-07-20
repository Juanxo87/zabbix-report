from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


# ---------------------------------------------------------
# CONFIGURACIÓN
# ---------------------------------------------------------

AZUL_OSCURO = colors.HexColor("#255B88")
AZUL_CLARO = colors.HexColor("#D9EAF7")
GRIS_FILA = colors.HexColor("#EFEFEF")
GRIS_BORDE = colors.HexColor("#A6A6A6")

VERDE = colors.HexColor("#B7DFCF")
AMARILLO = colors.HexColor("#FFE49A")
ROJO = colors.HexColor("#F4C7C7")

BLANCO = colors.white
NEGRO = colors.HexColor("#202020")

RUTA_LOGO = Path("logo.png")
CARPETA_SALIDA = Path("output")


def color_porcentaje(valor):
    """
    Verde: menor a 70 %
    Amarillo: desde 70 % hasta menos de 85 %
    Rojo: 85 % o más
    """
    if valor < 70:
        return VERDE

    if valor < 85:
        return AMARILLO

    return ROJO


def formatear_unidad(unidad):
    unidad = str(unidad).strip()

    if not unidad:
        return ""

    if unidad.endswith(":"):
        return unidad

    return f"{unidad}:"


def agregar_encabezado_pie(canvas, documento):
    canvas.saveState()

    ancho, alto = landscape(A4)

    canvas.setStrokeColor(AZUL_OSCURO)
    canvas.setLineWidth(0.6)

    canvas.line(
        1.2 * cm,
        alto - 1.1 * cm,
        ancho - 1.2 * cm,
        alto - 1.1 * cm,
    )

    canvas.setFillColor(AZUL_OSCURO)
    canvas.setFont("Helvetica-Bold", 8)

    canvas.drawString(
        1.2 * cm,
        alto - 0.8 * cm,
        "Reporte de recursos Zabbix",
    )

    canvas.setStrokeColor(AZUL_OSCURO)

    canvas.line(
        1.2 * cm,
        1.1 * cm,
        ancho - 1.2 * cm,
        1.1 * cm,
    )

    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.setFont("Helvetica", 8)

    canvas.drawString(
        1.2 * cm,
        0.7 * cm,
        "Generado automáticamente desde la API de Zabbix",
    )

    canvas.drawRightString(
        ancho - 1.2 * cm,
        0.7 * cm,
        f"Página {documento.page}",
    )

    canvas.restoreState()


def crear_portada(contenido, servidores, estilos):
    contenido.append(Spacer(1, 1.5 * cm))

    if RUTA_LOGO.exists():
        logo = Image(str(RUTA_LOGO))
        logo.drawHeight = 2.4 * cm
        logo.drawWidth = 5.5 * cm
        logo.hAlign = "CENTER"

        contenido.append(logo)
        contenido.append(Spacer(1, 0.8 * cm))

    contenido.append(
        Paragraph(
            "REPORTE DE RECURSOS ZABBIX",
            estilos["titulo"],
        )
    )

    contenido.append(
        Paragraph(
            "Estado de CPU, memoria y unidades de disco",
            estilos["subtitulo"],
        )
    )

    contenido.append(Spacer(1, 1.2 * cm))

    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")

    datos = [
        ["Fecha de generación", fecha],
        ["Servidores incluidos", str(len(servidores))],
        ["Origen de información", "API de Zabbix"],
        ["Indicadores", "CPU, memoria y uso de discos"],
    ]

    tabla = Table(
        datos,
        colWidths=[6 * cm, 11 * cm],
    )

    tabla.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), AZUL_OSCURO),
                ("TEXTCOLOR", (0, 0), (0, -1), BLANCO),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),

                ("BACKGROUND", (1, 0), (1, -1), colors.HexColor("#F4F6F8")),
                ("TEXTCOLOR", (1, 0), (1, -1), NEGRO),

                ("GRID", (0, 0), (-1, -1), 0.5, GRIS_BORDE),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )

    contenido.append(tabla)
    contenido.append(PageBreak())


def crear_tabla_recursos(servidores):
    filas = [
        [
            "Host",
            "IP",
            "CPU",
            "Memoria",
            "Unidad",
            "Uso disco",
        ]
    ]

    grupos = []

    for servidor in servidores:
        discos = servidor.get("discos", [])

        # Si por alguna razón no existen discos, se mantiene una fila
        # con CPU y memoria.
        cantidad_filas = max(len(discos), 1)
        fila_inicial = len(filas)

        for indice in range(cantidad_filas):
            disco = discos[indice] if indice < len(discos) else None

            if indice == 0:
                nombre = servidor.get("nombre", "")
                ip = servidor.get("ip") or ""

                cpu = servidor.get("cpu")
                memoria = servidor.get("memoria")

                texto_cpu = (
                    f"{cpu:.2f} %"
                    if cpu is not None
                    else ""
                )

                texto_memoria = (
                    f"{memoria:.2f} %"
                    if memoria is not None
                    else ""
                )
            else:
                nombre = ""
                ip = ""
                texto_cpu = ""
                texto_memoria = ""

            if disco:
                unidad = formatear_unidad(disco.get("unidad", ""))
                uso = disco.get("uso")
                texto_uso = (
                    f"{uso:.2f} %"
                    if uso is not None
                    else ""
                )
            else:
                unidad = ""
                texto_uso = ""

            filas.append(
                [
                    nombre,
                    ip,
                    texto_cpu,
                    texto_memoria,
                    unidad,
                    texto_uso,
                ]
            )

        fila_final = len(filas) - 1

        grupos.append(
            {
                "inicio": fila_inicial,
                "fin": fila_final,
                "servidor": servidor,
            }
        )

    tabla = Table(
        filas,
        repeatRows=1,
        colWidths=[
            5.8 * cm,
            3.3 * cm,
            2.5 * cm,
            2.8 * cm,
            2 * cm,
            2.8 * cm,
        ],
        hAlign="CENTER",
    )

    estilo = [
        # Encabezado
        ("BACKGROUND", (0, 0), (-1, 0), AZUL_OSCURO),
        ("TEXTCOLOR", (0, 0), (-1, 0), BLANCO),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),

        # Tabla general
        ("TEXTCOLOR", (0, 1), (-1, -1), NEGRO),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 8.5),

        ("GRID", (0, 0), (-1, -1), 0.45, GRIS_BORDE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

        ("ALIGN", (2, 1), (-1, -1), "CENTER"),

        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]

    for numero_grupo, grupo in enumerate(grupos):
        inicio = grupo["inicio"]
        fin = grupo["fin"]
        servidor = grupo["servidor"]

        fondo = BLANCO if numero_grupo % 2 == 0 else GRIS_FILA

        estilo.append(
            ("BACKGROUND", (0, inicio), (-1, fin), fondo)
        )

        # CPU
        cpu = servidor.get("cpu")

        if cpu is not None:
            estilo.append(
                (
                    "BACKGROUND",
                    (2, inicio),
                    (2, inicio),
                    color_porcentaje(cpu),
                )
            )

        # Memoria
        memoria = servidor.get("memoria")

        if memoria is not None:
            estilo.append(
                (
                    "BACKGROUND",
                    (3, inicio),
                    (3, inicio),
                    color_porcentaje(memoria),
                )
            )

        # Discos
        discos = servidor.get("discos", [])

        for posicion, disco in enumerate(discos):
            fila_disco = inicio + posicion
            uso = disco.get("uso")

            if uso is None:
                continue

            estilo.append(
                (
                    "BACKGROUND",
                    (5, fila_disco),
                    (5, fila_disco),
                    color_porcentaje(uso),
                )
            )

        # Línea más marcada al finalizar cada servidor
        estilo.append(
            (
                "LINEBELOW",
                (0, fin),
                (-1, fin),
                0.9,
                colors.HexColor("#808080"),
            )
        )

    tabla.setStyle(TableStyle(estilo))

    return tabla


def generar_pdf(servidores):
    CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)

    fecha_archivo = datetime.now().strftime("%Y%m%d_%H%M%S")

    ruta_salida = CARPETA_SALIDA / (
        f"reporte_recursos_{fecha_archivo}.pdf"
    )

    documento = SimpleDocTemplate(
        str(ruta_salida),
        pagesize=landscape(A4),
        rightMargin=1.2 * cm,
        leftMargin=1.2 * cm,
        topMargin=1.4 * cm,
        bottomMargin=1.5 * cm,
        title="Reporte de recursos Zabbix",
        author="Zabbix Report",
    )

    estilos_base = getSampleStyleSheet()

    estilos = {
        "titulo": ParagraphStyle(
            name="Titulo",
            parent=estilos_base["Title"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=30,
            textColor=AZUL_OSCURO,
            alignment=TA_CENTER,
            spaceAfter=12,
        ),
        "subtitulo": ParagraphStyle(
            name="Subtitulo",
            parent=estilos_base["Normal"],
            fontName="Helvetica",
            fontSize=13,
            leading=18,
            textColor=colors.HexColor("#4A4A4A"),
            alignment=TA_CENTER,
        ),
    }

    contenido = []

    crear_portada(
        contenido,
        servidores,
        estilos,
    )

    contenido.append(
        Paragraph(
            "Detalle consolidado de recursos",
            ParagraphStyle(
                name="TituloTabla",
                parent=estilos_base["Heading1"],
                fontName="Helvetica-Bold",
                fontSize=15,
                leading=19,
                textColor=AZUL_OSCURO,
                spaceAfter=10,
            ),
        )
    )

    contenido.append(
        crear_tabla_recursos(servidores)
    )

    documento.build(
        contenido,
        onFirstPage=agregar_encabezado_pie,
        onLaterPages=agregar_encabezado_pie,
    )

    print(f"PDF generado correctamente: {ruta_salida}")
    return ruta_salida
