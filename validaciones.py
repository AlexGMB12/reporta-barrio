"""Revisión de los datos que envía el usuario."""
import io
import secrets
import warnings

from PIL import Image, ImageOps

from config import MAX_FOTO_MB, TIPOS_PROBLEMA

FORMATOS_PERMITIDOS = ("JPEG", "PNG", "WEBP")
MAX_PIXELES = 40_000_000
# Sin letras que se confunden (O/0, I/1/L)
ALFABETO = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def limpiar_texto(texto):
    """Quita caracteres nulos, unifica saltos de línea y recorta espacios."""
    return (texto or "").replace("\x00", "").replace("\r\n", "\n").strip()


def validar_reporte(formulario):
    """Devuelve (datos limpios, errores)."""
    datos = {
        "tipo": limpiar_texto(formulario.get("tipo")),
        "descripcion": limpiar_texto(formulario.get("descripcion")),
        "ubicacion": limpiar_texto(formulario.get("ubicacion")),
    }
    errores = {}
    if datos["tipo"] not in TIPOS_PROBLEMA:
        errores["tipo"] = "Selecciona un tipo de problema de la lista."
    if not 10 <= len(datos["descripcion"]) <= 1000:
        errores["descripcion"] = "La descripción debe tener entre 10 y 1000 caracteres."
    if not 5 <= len(datos["ubicacion"]) <= 200:
        errores["ubicacion"] = "La ubicación debe tener entre 5 y 200 caracteres."
    return datos, errores


def procesar_foto(archivo):
    """Valida y optimiza la foto. Devuelve (bytes o None, mensaje de error o None).

    La imagen se vuelve a crear como JPEG: así pesa menos y se eliminan
    datos ocultos (por ejemplo, las coordenadas GPS del teléfono).
    """
    if archivo is None or not archivo.filename:
        return None, None  # la foto es opcional

    contenido = archivo.read(MAX_FOTO_MB * 1024 * 1024 + 1)
    if len(contenido) > MAX_FOTO_MB * 1024 * 1024:
        return None, f"La foto no puede pesar más de {MAX_FOTO_MB} MB."

    mensaje = "El archivo no es una foto válida. Usa una imagen JPG, PNG o WEBP."
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            imagen = Image.open(io.BytesIO(contenido), formats=FORMATOS_PERMITIDOS)
            if imagen.width * imagen.height > MAX_PIXELES:
                return None, "La foto tiene una resolución demasiado grande."
            imagen = ImageOps.exif_transpose(imagen)  # respeta la orientación
            imagen.thumbnail((1280, 1280))
            imagen = imagen.convert("RGBA")
            fondo = Image.new("RGB", imagen.size, "white")
            fondo.paste(imagen, mask=imagen.getchannel("A"))
            salida = io.BytesIO()
            fondo.save(salida, format="JPEG", quality=80, optimize=True)
    except Exception:  # archivo dañado o que no es una imagen
        return None, mensaje
    return salida.getvalue(), None


def generar_codigo():
    """Código de seguimiento aleatorio, difícil de adivinar. Ej: RB-7K3M9QXT"""
    return "RB-" + "".join(secrets.choice(ALFABETO) for _ in range(8))


def normalizar_codigo(texto):
    """Acepta el código en minúsculas, con espacios o sin guion."""
    limpio = "".join(c for c in (texto or "").upper() if c.isascii() and c.isalnum())
    if limpio.startswith("RB") and len(limpio) == 10:
        return "RB-" + limpio[2:]
    return None
