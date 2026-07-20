import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

GMAIL_USER = os.getenv("GMAIL_USER", "").strip()
GMAIL_APP_PASSWORD = (
    os.getenv("GMAIL_APP_PASSWORD", "")
    .replace(" ", "")
    .strip()
)
CORREO_DESTINO = os.getenv("CORREO_DESTINO", "").strip()


def validar_configuracion() -> None:
    faltantes = []

    if not GMAIL_USER:
        faltantes.append("GMAIL_USER")

    if not GMAIL_APP_PASSWORD:
        faltantes.append("GMAIL_APP_PASSWORD")

    if not CORREO_DESTINO:
        faltantes.append("CORREO_DESTINO")

    if faltantes:
        raise RuntimeError(
            "Faltan variables en .env: " + ", ".join(faltantes)
        )


def enviar_reporte(ruta_pdf: str | Path) -> None:
    validar_configuracion()

    archivo_pdf = Path(ruta_pdf)

    if not archivo_pdf.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo PDF: {archivo_pdf}"
        )

    mensaje = EmailMessage()

    mensaje["Subject"] = "Reporte de infraestructura Zabbix"
    mensaje["From"] = GMAIL_USER
    mensaje["To"] = CORREO_DESTINO

    mensaje.set_content(
        "Hola:\n\n"
        "Se adjunta el reporte de infraestructura generado "
        "automáticamente desde Zabbix.\n\n"
        "Saludos."
    )

    with archivo_pdf.open("rb") as archivo:
        mensaje.add_attachment(
            archivo.read(),
            maintype="application",
            subtype="pdf",
            filename=archivo_pdf.name,
        )

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        timeout=30,
    ) as servidor:
        servidor.login(
            GMAIL_USER,
            GMAIL_APP_PASSWORD,
        )
        servidor.send_message(mensaje)

    print(
        f"Correo enviado correctamente a {CORREO_DESTINO}"
    )
