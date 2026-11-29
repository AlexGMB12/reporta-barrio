"""Panel de administración (protegido con usuario y contraseña)."""
from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, session, url_for, make_response)

from config import ESTADOS, REPORTES_POR_PAGINA, TIPOS_PROBLEMA
from db import obtener_conexion
from seguridad import (MINUTOS_BLOQUEO, contrasena_correcta, esta_bloqueado,
                       iniciar_sesion, limpiar_fallos, registrar_fallo, solo_admin)
from validaciones import limpiar_texto

admin = Blueprint("admin", __name__, url_prefix="/admin")


@admin.after_request
def no_guardar_en_cache(respuesta):
    # Evita que se vean datos privados con el botón "Atrás" tras cerrar sesión.
    respuesta.headers["Cache-Control"] = "no-store"
    return respuesta


@admin.route("/login", methods=["GET", "POST"])
def login():
    error, usuario = None, ""
    if request.method == "POST":
        usuario = limpiar_texto(request.form.get("usuario")).lower()[:30]
        contrasena = request.form.get("contrasena", "")[:128]
        clave = f"{request.remote_addr}|{usuario}"
        if esta_bloqueado(clave):
            error = f"Demasiados intentos fallidos. Espera {MINUTOS_BLOQUEO} minutos."
        else:
            cuenta = obtener_conexion().execute(
                "SELECT id, usuario, contrasena_hash FROM administradores WHERE usuario = %s",
                (usuario,),
            ).fetchone()
            if contrasena_correcta(cuenta["contrasena_hash"] if cuenta else None, contrasena):
                limpiar_fallos(clave)
                iniciar_sesion(cuenta)
                return redirect(url_for("admin.panel"))
            registrar_fallo(clave)
            error = "Usuario o contraseña incorrectos."
    return render_template("admin/login.html", error=error, usuario=usuario), (401 if error else 200)


@admin.route("/salir", methods=["POST"])
@solo_admin
def salir():
    session.clear()
    flash("Cerraste la sesión.", "ok")
    return redirect(url_for("admin.login"))


@admin.route("/")
@solo_admin
def panel():
    conexion = obtener_conexion()

    # Resumen general (no depende de los filtros)
    resumen = {estado: 0 for estado in ESTADOS}
    for fila in conexion.execute(
        "SELECT estado, COUNT(*) AS total FROM reportes GROUP BY estado"
    ).fetchall():
        resumen[fila["estado"]] = fila["total"]

    filtros = {
        "buscar": limpiar_texto(request.args.get("buscar"))[:100],
        "tipo": request.args.get("tipo", ""),
        "estado": request.args.get("estado", ""),
    }
    # Los valores del usuario SIEMPRE viajan como parámetros (%s),
    # nunca pegados dentro del SQL. Así se evita la inyección SQL.
    condiciones, valores = [], []
    if filtros["buscar"]:
        texto = filtros["buscar"].replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        patron = f"%{texto}%"
        condiciones.append("(codigo ILIKE %s OR descripcion ILIKE %s OR ubicacion ILIKE %s)")
        valores += [patron, patron, patron]
    if filtros["tipo"] in TIPOS_PROBLEMA:
        condiciones.append("tipo = %s")
        valores.append(filtros["tipo"])
    if filtros["estado"] in ESTADOS:
        condiciones.append("estado = %s")
        valores.append(filtros["estado"])
    donde = ("WHERE " + " AND ".join(condiciones)) if condiciones else ""

    encontrados = conexion.execute(
        f"SELECT COUNT(*) AS total FROM reportes {donde}", valores
    ).fetchone()["total"]
    paginas = max(1, -(-encontrados // REPORTES_POR_PAGINA))
    pagina = min(max(request.args.get("pagina", 1, type=int), 1), paginas)

    reportes = conexion.execute(
        "SELECT r.*, EXISTS(SELECT 1 FROM fotos f WHERE f.reporte_id = r.id) AS tiene_foto "
        f"FROM reportes r {donde} ORDER BY r.creado_en DESC, r.id DESC LIMIT %s OFFSET %s",
        valores + [REPORTES_POR_PAGINA, (pagina - 1) * REPORTES_POR_PAGINA],
    ).fetchall()

    return render_template(
        "admin/panel.html", reportes=reportes, resumen=resumen,
        total=sum(resumen.values()), encontrados=encontrados, filtros=filtros,
        tipos=TIPOS_PROBLEMA, estados=ESTADOS, pagina=pagina, paginas=paginas,
    )


def buscar_reporte(reporte_id, bloquear=False):
    sql = "SELECT * FROM reportes WHERE id = %s" + (" FOR UPDATE" if bloquear else "")
    reporte = obtener_conexion().execute(sql, (reporte_id,)).fetchone()
    if reporte is None:
        abort(404)
    return reporte


@admin.route("/reportes/<int(max=2147483647):reporte_id>")
@solo_admin
def detalle(reporte_id):
    reporte = buscar_reporte(reporte_id)
    conexion = obtener_conexion()
    tiene_foto = conexion.execute(
        "SELECT 1 AS hay FROM fotos WHERE reporte_id = %s", (reporte_id,)
    ).fetchone() is not None
    historial = conexion.execute(
        "SELECT estado, nota, fecha FROM historial WHERE reporte_id = %s ORDER BY id DESC",
        (reporte_id,),
    ).fetchall()
    return render_template(
        "admin/detalle.html", reporte=reporte, tiene_foto=tiene_foto,
        historial=historial, estados=ESTADOS,
    )


@admin.route("/reportes/<int(max=2147483647):reporte_id>/foto")
@solo_admin
def foto(reporte_id):
    fila = obtener_conexion().execute(
        "SELECT imagen FROM fotos WHERE reporte_id = %s", (reporte_id,)
    ).fetchone()
    if fila is None:
        abort(404)
    respuesta = make_response(bytes(fila["imagen"]))
    respuesta.headers["Content-Type"] = "image/jpeg"
    return respuesta


@admin.route("/reportes/<int(max=2147483647):reporte_id>/estado", methods=["POST"])
@solo_admin
def cambiar_estado(reporte_id):
    reporte = buscar_reporte(reporte_id, bloquear=True)
    estado = request.form.get("estado", "")
    nota = limpiar_texto(request.form.get("nota"))
    if estado not in ESTADOS:
        flash("Selecciona un estado válido.", "error")
    elif len(nota) > 300:
        flash("La nota no puede superar los 300 caracteres.", "error")
    elif estado == reporte["estado"] and not nota:
        flash("No hay cambios: elige otro estado o escribe una nota.", "error")
    else:
        conexion = obtener_conexion()
        conexion.execute(
            "UPDATE reportes SET estado = %s, actualizado_en = NOW() WHERE id = %s",
            (estado, reporte_id),
        )
        conexion.execute(
            "INSERT INTO historial (reporte_id, estado, nota) VALUES (%s, %s, %s)",
            (reporte_id, estado, nota),
        )
        conexion.commit()
        flash("Seguimiento guardado correctamente.", "ok")
    return redirect(url_for("admin.detalle", reporte_id=reporte_id))


@admin.route("/reportes/<int(max=2147483647):reporte_id>/eliminar", methods=["POST"])
@solo_admin
def eliminar(reporte_id):
    reporte = buscar_reporte(reporte_id)
    if request.form.get("confirmar") != "si":
        flash("Marca la casilla de confirmación para eliminar.", "error")
        return redirect(url_for("admin.detalle", reporte_id=reporte_id))
    conexion = obtener_conexion()
    # La foto y el historial se borran solos (ON DELETE CASCADE).
    conexion.execute("DELETE FROM reportes WHERE id = %s", (reporte_id,))
    conexion.commit()
    flash(f"El reporte {reporte['codigo']} fue eliminado.", "ok")
    return redirect(url_for("admin.panel"))
