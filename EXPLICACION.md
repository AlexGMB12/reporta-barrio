# Guía para entender y defender el proyecto

## 1. La idea en una frase
El navegador envía datos, **Flask** (Python) los revisa, **Neon** (PostgreSQL) los guarda y Flask devuelve una página HTML con el resultado.

```
Navegador  →  Flask (Python)  →  Neon (PostgreSQL)
HTML/CSS/JS   rutas y reglas     datos y fotos
```

El navegador nunca se conecta directamente con la base de datos; por eso la contraseña de Neon permanece en el servidor.

## 2. Qué hace cada parte
| Archivo | Función |
|---|---|
| `app.py` | Crea la aplicación, une las rutas, añade cabeceras de seguridad y muestra errores comprensibles. |
| `config.py` | Reúne el nombre, los tipos de problema, los estados y los límites. |
| `db.py` | Abre una conexión por visita y la cierra al terminar. |
| `schema.sql` | Define las tablas. |
| `crear_tablas.py` | Ejecuta `schema.sql` en Neon. |
| `crear_admin.py` | Registra al administrador guardando solo el hash de su contraseña. |
| `rutas_publicas.py` | Lo que usa el ciudadano. |
| `rutas_admin.py` | Lo que usa el administrador. |
| `seguridad.py` | Inicio de sesión, protección CSRF y límite de intentos. |
| `validaciones.py` | Revisa textos y fotos, y crea los códigos. |
| `templates/` | HTML con Jinja: `{{ dato }}` muestra un valor y `{% for %}` repite. `base.html` es la plantilla común. |
| `estilos.css` | Colores, tamaños y adaptación al celular (`@media`). |
| `app.js` | Vista previa de la foto, aviso de tamaño, evitar doble envío y copiar el código. |

## 3. Rutas
Una **ruta** relaciona una dirección con una función de Python. `GET` pide información y `POST` envía cambios.

| Dirección | Qué hace |
|---|---|
| `/` | Página principal |
| `/registrar` | Muestra y recibe el formulario |
| `/registrado` | Muestra el código nuevo |
| `/seguimiento` | Consulta por código |
| `/admin/login` | Inicio de sesión |
| `/admin/` | Resumen, búsqueda y filtros |
| `/admin/reportes/<id>` | Detalle |
| `/admin/reportes/<id>/foto` | Foto (solo administrador) |
| `/admin/reportes/<id>/estado` | Cambia el estado (POST) |
| `/admin/reportes/<id>/eliminar` | Elimina (POST) |
| `/admin/salir` | Cierra la sesión (POST) |

## 4. Base de datos
| Tabla | Guarda | Relación |
|---|---|---|
| `reportes` | Código, tipo, descripción, ubicación, estado y fechas | Tabla principal |
| `fotos` | La imagen en formato binario (`BYTEA`) | Máximo una por reporte |
| `historial` | Cada seguimiento con nota y fecha | Varios por reporte |
| `administradores` | Usuario y hash de la contraseña | Independiente |
| `intentos_login` | Intentos fallidos | Independiente |

- **Clave primaria:** identifica cada fila (`id`).
- **Clave foránea:** `reporte_id` conecta fotos e historial con su reporte.
- **ON DELETE CASCADE:** al borrar un reporte, se borran su foto e historial.
- **¿Por qué las fotos van en la base?** En el plan gratuito de Render los archivos guardados en el servidor se pierden al reiniciarse. Para un proyecto grande sería mejor un servicio de almacenamiento de archivos.

## 5. El recorrido de un reporte
1. El ciudadano llena el formulario.
2. `verificar_csrf` comprueba que el formulario sea legítimo.
3. `validar_reporte` revisa los textos y `procesar_foto` la imagen.
4. Si hay errores, se muestran y no se guarda nada.
5. `guardar_reporte` inserta el reporte, el historial y la foto, y ejecuta `commit()`. Es una **transacción**: se guarda todo o nada.
6. Se redirige a la página con el código (así, recargar no duplica el envío).

El `id` es el número interno. El **código** (`RB-` y 8 caracteres aleatorios) es el que usa el ciudadano: como no es consecutivo, es muy difícil adivinar el de otra persona.

## 6. Seguridad
| Riesgo | Protección |
|---|---|
| Robo de contraseñas | Se guarda un hash PBKDF2 con "sal", no la contraseña. |
| Inyección SQL | Consultas con parámetros `%s`. |
| Código malicioso en textos (XSS) | Jinja convierte los símbolos en texto inofensivo; además hay una política CSP. |
| Formularios falsos (CSRF) | Un código secreto en cada formulario POST. |
| Entrar al panel sin permiso | El decorador `@solo_admin` protege cada ruta privada. |
| Adivinar contraseñas | Bloqueo temporal tras 5 fallos (por dirección IP y usuario). |
| Archivos falsos o enormes | Se revisa tamaño y contenido, y la imagen se crea de nuevo. |
| Ubicación oculta en fotos | Al recrear la imagen se eliminan sus metadatos GPS. |
| Publicar credenciales | Variables de entorno y `.gitignore`. |

Ningún sistema es 100 % seguro; estas son protecciones básicas adecuadas para el alcance del proyecto.

## 7. Posibles preguntas del tribunal
**¿Por qué Flask?** Es pequeño y permite ver con claridad cómo funcionan las rutas, sin tantos componentes.

**¿Qué diferencia hay entre GitHub, Render y Neon?** GitHub guarda el código y sus versiones, Render ejecuta la aplicación y Neon guarda los datos.

**¿Por qué validar en Python si el HTML ya valida?** La validación del navegador se puede saltar; la del servidor es la que realmente protege.

**¿Qué pasa si se reinicia el servidor?** Los datos permanecen en Neon, que es independiente del servidor.

**¿Qué pasa si falla la base de datos?** Se muestra "Servicio no disponible" y el error queda en el registro del servidor.

**¿Qué mejorarías?** Mapa de ubicación, notificaciones, estadísticas, límite de envíos y varios tipos de usuario.

## 8. Para aprender practicando
1. Cambia `NOMBRE_SISTEMA` en `config.py`.
2. Cambia `--principal` en `estilos.css` para probar otro color.
3. Agrega un elemento a `TIPOS_PROBLEMA`.
4. Sigue en el código el recorrido del punto 5.

> Consulta con tu institución las normas sobre el uso de herramientas de inteligencia artificial y declara su uso si corresponde.
