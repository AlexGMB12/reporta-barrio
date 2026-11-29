"""Funciones de seguridad: contraseñas, sesiones y protección de formularios."""
import hmac
import secrets
from functools import wraps

from flask import abort, flash, g, redirect, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import obtener_conexion

MAX_INTENTOS = 5
MINUTOS_BLOQUEO = 15


def cifrar_contrasena(contrasena):
    """Convierte la contraseña en un 'hash' que no se puede revertir."""
    return generate_password_hash(contrasena, method="pbkdf2:sha256:600000")


# Se usa cuando el usuario no existe, para que la respuesta tarde lo mismo.
HASH_FALSO = cifrar_contrasena(secrets.token_hex(16))


def contrasena_correcta(hash_guardado, contrasena):
    return check_password_hash(hash_guardado or HASH_FALSO, contrasena) and bool(hash_guardado)


# ---------- Protección CSRF ----------
# Cada formulario lleva un código secreto. Así otra página web no puede
# enviar formularios haciéndose pasar por el usuario.

def token_csrf():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


def verificar_csrf():
    if request.method == "POST":
        enviado = request.form.get("csrf_token", "")
        guardado = session.get("csrf", "")
        if not guardado or not hmac.compare_digest(enviado.encode(), guardado.encode()):
            abort(400, description="El formulario caducó. Vuelve atrás, recarga la página e inténtalo otra vez.")


# ---------- Sesión del administrador ----------

def iniciar_sesion(admin):
    session.clear()
    session.permanent = True
    session["admin_id"] = admin["id"]
    # Si la contraseña cambia, las sesiones anteriores dejan de valer.
    session["marca"] = admin["contrasena_hash"][-16:]


def solo_admin(vista):
    """Decorador: solo deja entrar si hay un administrador autenticado."""
    @wraps(vista)
    def protegida(*args, **kwargs):
        admin = None
        if "admin_id" in session:
            admin = obtener_conexion().execute(
                "SELECT id, usuario, contrasena_hash FROM administradores WHERE id = %s",
                (session["admin_id"],),
            ).fetchone()
        if admin is None or session.get("marca") != admin["contrasena_hash"][-16:]:
            session.pop("admin_id", None)
            flash("Inicia sesión para acceder al panel.", "error")
            return redirect(url_for("admin.login"))
        g.admin = admin
        return vista(*args, **kwargs)
    return protegida


# ---------- Límite de intentos de inicio de sesión ----------

def esta_bloqueado(clave):
    fila = obtener_conexion().execute(
        "SELECT COUNT(*) AS total FROM intentos_login "
        "WHERE clave = %s AND fecha > NOW() - make_interval(mins => %s)",
        (clave, MINUTOS_BLOQUEO),
    ).fetchone()
    return fila["total"] >= MAX_INTENTOS


def registrar_fallo(clave):
    conexion = obtener_conexion()
    conexion.execute("DELETE FROM intentos_login WHERE fecha < NOW() - INTERVAL '1 day'")
    conexion.execute("INSERT INTO intentos_login (clave) VALUES (%s)", (clave,))
    conexion.commit()


def limpiar_fallos(clave):
    conexion = obtener_conexion()
    conexion.execute("DELETE FROM intentos_login WHERE clave = %s", (clave,))
    conexion.commit()
