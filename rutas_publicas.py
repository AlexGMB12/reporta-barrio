"""Páginas que puede usar cualquier ciudadano."""
from flask import Blueprint, redirect, render_template, request, session, url_for

from config import TIPOS_PROBLEMA
from db import obtener_conexion
from validaciones import generar_codigo, normalizar_codigo, procesar_foto, validar_reporte

publico = Blueprint("publico", __name__)


@publico.route("/")
def inicio():
    return render_template("inicio.html")


@publico.route("/registrar", methods=["GET", "POST"])
def registrar():
    datos, errores = {}, {}
    if request.method == "POST":
        # Campo trampa invisible: las personas no lo llenan, muchos robots sí.
        if request.form.get("sitio_web"):
            return redirect(url_for("publico.inicio"))

        datos, errores = validar_reporte(request.form)
        foto, error_foto = procesar_foto(request.files.get("foto"))
        if error_foto:
            errores["foto"] = error_foto

        if not errores:
            codigo = guardar_reporte(datos, foto)
            session["codigo_nuevo"] = codigo
            # Redirigir evita que al recargar se envíe el reporte dos veces.
            return redirect(url_for("publico.registrado"))

    return render_template(
        "registrar.html", tipos=TIPOS_PROBLEMA, datos=datos, errores=errores
    ), (400 if errores else 200)


def guardar_reporte(datos, foto):
    """Guarda reporte, historial y foto. O se guarda todo, o nada."""
    conexion = obtener_conexion()
    fila = None
    while fila is None:  # si el código ya existiera, se genera otro
        fila = conexion.execute(
            "INSERT INTO reportes (codigo, tipo, descripcion, ubicacion) "
            "VALUES (%s, %s, %s, %s) ON CONFLICT (codigo) DO NOTHING "
            "RETURNING id, codigo",
            (generar_codigo(), datos["tipo"], datos["descripcion"], datos["ubicacion"]),
        ).fetchone()
    conexion.execute(
        "INSERT INTO historial (reporte_id, estado, nota) VALUES (%s, %s, %s)",
        (fila["id"], "Pendiente", "Reporte recibido."),
    )
    if foto:
        conexion.execute(
            "INSERT INTO fotos (reporte_id, imagen) VALUES (%s, %s)", (fila["id"], foto)
        )
    conexion.commit()
    return fila["codigo"]


@publico.route("/registrado")
def registrado():
    codigo = session.get("codigo_nuevo")
    if not codigo:
        return redirect(url_for("publico.inicio"))
    return render_template("registrado.html", codigo=codigo)


@publico.route("/seguimiento")
def seguimiento():
    buscado = request.args.get("codigo", "").strip()
    reporte, historial, error = None, [], None
    if buscado:
        codigo = normalizar_codigo(buscado)
        if codigo:
            conexion = obtener_conexion()
            reporte = conexion.execute(
                "SELECT * FROM reportes WHERE codigo = %s", (codigo,)
            ).fetchone()
        if reporte:
            historial = conexion.execute(
                "SELECT estado, nota, fecha FROM historial "
                "WHERE reporte_id = %s ORDER BY id DESC",
                (reporte["id"],),
            ).fetchall()
        else:
            error = "No encontramos un reporte con ese código. Revisa que esté bien escrito."
    return render_template(
        "seguimiento.html", buscado=buscado, reporte=reporte,
        historial=historial, error=error,
    )
