# Reporta Barrio

Sistema web para el **registro y seguimiento de incidencias** de calles y servicios públicos de una comunidad.
Proyecto de grado de Bachillerato en Informática (Ecuador).

**Tecnologías:** Python, Flask, PostgreSQL (Neon), HTML, CSS, JavaScript y GitHub.

## Funciones

- Página principal.
- Registro de incidencias con foto opcional (JPG, PNG o WEBP, máximo 5 MB).
- Seguimiento con un código único, con historial y notas del administrador.
- Panel protegido: resumen, búsqueda, filtros, fotos, cambio de estado y eliminación.

## Estructura del proyecto

```
reporta-barrio/
├── app.py              Inicia la aplicación y maneja los errores
├── config.py           Nombre del sistema, tipos, estados y límites
├── db.py               Conexión con Neon
├── schema.sql          Definición de las tablas
├── crear_tablas.py     Crea las tablas en Neon
├── crear_admin.py      Crea el administrador o cambia su contraseña
├── preparar.py         Prepara tablas y administrador al publicar
├── rutas_publicas.py   Inicio, registro y seguimiento
├── rutas_admin.py      Panel de administración
├── seguridad.py        Contraseñas, sesiones y protección
├── validaciones.py     Revisión de datos y fotos
├── templates/          Páginas HTML
│   ├── base.html, _partes.html, inicio.html, registrar.html
│   ├── registrado.html, seguimiento.html, error.html
│   └── admin/          login.html, panel.html, detalle.html
├── static/
│   ├── css/estilos.css Diseño
│   └── js/app.js       Comodidades del navegador
├── requirements.txt    Dependencias
├── .python-version     Versión de Python para el hosting
├── .env.example        Ejemplo de variables de entorno
├── .gitignore          Archivos que no se suben a GitHub
├── EXPLICACION.md      Guía para entender y defender el proyecto
└── README.md           Este archivo
```

---

## Publicación rápida (sin instalar nada)

Sube los archivos a GitHub desde la web y crea el servicio como indica el Paso 9, con estos cambios:

- **Build Command:** `pip install -r requirements.txt && python preparar.py`
- Añade también las variables `ADMIN_USUARIO` y `ADMIN_CONTRASENA` (mínimo 10 caracteres).

Las tablas y el primer administrador se crean solos. Cuando ya puedas iniciar sesión, cambia el Build Command a `pip install -r requirements.txt` y borra esas dos variables.

---

## Paso 1. Instalar los programas

1. **Python 3.13** desde https://www.python.org/downloads/ . En Windows, si el instalador muestra **"Add python.exe to PATH"**, márcalo.
2. **Git** desde https://git-scm.com/downloads
3. Un editor, por ejemplo **Visual Studio Code**.

Descomprime el ZIP y abre la carpeta `reporta-barrio` en VS Code. Luego abre **Terminal → New Terminal**.

> Las carpetas y archivos que empiezan con punto (`.env.example`, `.gitignore`) pueden estar ocultos en el explorador del sistema, pero VS Code sí los muestra.

## Paso 2. Instalar las dependencias

**Windows (PowerShell):**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si Windows bloquea la activación, ejecuta esto y vuelve a activar:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

**Mac o Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

Sabrás que el entorno está activo porque aparece `(venv)` al inicio de la línea. Actívalo cada vez que abras una terminal nueva.

## Paso 3. Conectar Neon

1. Entra en https://neon.com y crea una cuenta.
2. Crea un proyecto. Para usuarios en Ecuador conviene una región del este de Estados Unidos.
3. En el panel del proyecto, pulsa **Connect**.
4. Deja activada la opción de **Connection pooling** y copia la cadena de conexión completa (empieza con `postgresql://`). Asegúrate de copiar la contraseña real y no los asteriscos.

## Paso 4. Configurar las variables de entorno

1. Crea una copia de `.env.example` llamada exactamente `.env`.
   - Windows: `copy .env.example .env`
   - Mac o Linux: `cp .env.example .env`
2. Genera una clave secreta:
   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
3. Abre `.env` y reemplaza los valores de `DATABASE_URL` y `SECRET_KEY`.

**Nunca compartas ni subas el archivo `.env`.** Tampoco muestres su contenido en capturas.

## Paso 5. Crear las tablas

```
python crear_tablas.py
```

## Paso 6. Crear el usuario administrador

```
python crear_admin.py
```

Escribe un usuario y una contraseña de al menos 10 caracteres. Mientras escribes la contraseña no aparece nada: es normal.
Si olvidas la contraseña, ejecuta el mismo comando con el mismo usuario y elige cambiarla.

## Paso 7. Ejecutar en tu computadora

```
python app.py
```

Abre http://127.0.0.1:5000 en el navegador. Para detener el servidor presiona `Ctrl + C`.

### Lista de comprobación

- [ ] Registrar un reporte **con foto** y anotar el código.
- [ ] Registrar uno **sin foto**.
- [ ] Consultar el código en **Seguimiento**.
- [ ] Iniciar sesión como administrador y ver la foto.
- [ ] Buscar y filtrar.
- [ ] Cambiar el estado con una nota y verlo en Seguimiento.
- [ ] Eliminar un reporte de prueba.
- [ ] Detener el servidor, volver a iniciarlo y comprobar que los datos siguen ahí.
- [ ] En Neon, abrir **Tables** y revisar la tabla `reportes`.

## Paso 8. Subir el proyecto a GitHub

1. Crea una cuenta en https://github.com y un repositorio **nuevo y vacío** llamado `reporta-barrio` (sin README ni .gitignore).
2. Solo la primera vez, identifícate en Git:
   ```
   git config --global user.name "Tu Nombre"
   git config --global user.email "tu_correo@ejemplo.com"
   ```
   El correo queda visible en el historial. Si no quieres publicarlo, usa el correo `noreply` que aparece en GitHub, en Settings → Emails.
3. Dentro de la carpeta del proyecto:
   ```
   git init
   git add .
   git status
   ```
4. **Revisa la lista:** NO deben aparecer `.env` ni `venv/`. Sí debe aparecer `.env.example`.
5. Sube el código (cambia `TU_USUARIO`):
   ```
   git commit -m "Primera version del sistema de incidencias"
   git branch -M main
   git remote add origin https://github.com/TU_USUARIO/reporta-barrio.git
   git push -u origin main
   ```

Para guardar avances posteriores:

```
git add .
git commit -m "Describe aquí el cambio"
git push
```

> Si alguna vez publicas tu `.env` por error, borrarlo no basta porque queda en el historial: cambia de inmediato la contraseña de la base de datos en Neon y genera otra `SECRET_KEY`.

## Paso 9. Publicar en internet con Render

GitHub **guarda** el código, pero no ejecuta aplicaciones de Python. Para eso se usa un hosting, como Render.

1. Crea una cuenta en https://render.com y conéctala con GitHub.
2. Pulsa **New → Web Service** y elige tu repositorio.
3. Configura:

| Campo | Valor |
|---|---|
| Language | Python |
| Branch | main |
| Region | Una cercana a tu base de Neon |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app --workers 1 --threads 4 --timeout 60` |
| Plan | Free |

4. En **Environment Variables** añade:
   - `DATABASE_URL`: la misma cadena de Neon.
   - `SECRET_KEY`: una clave **nueva** (genérala como en el Paso 4).
5. Pulsa el botón para desplegar y espera a que el estado sea **Live**. Tu página tendrá una dirección terminada en `onrender.com`.

No necesitas volver a crear las tablas ni el administrador si usas la misma base de Neon. Ten en cuenta que, en ese caso, las pruebas hechas en tu computadora también aparecen en la web.

### Importante sobre el plan gratuito

Según la documentación consultada el 29/11/2026 ([Render](https://render.com/docs/free), [Neon](https://neon.com/pricing)):

- Render suspende la aplicación tras 15 minutos sin visitas. La siguiente visita puede tardar **alrededor de un minuto**.
- Render incluye 750 horas de instancia gratuitas al mes.
- Neon incluye 1 GB de almacenamiento por proyecto y también pausa la base cuando no se usa.

**El día de tu exposición, abre la página unos minutos antes** y ten capturas o un video de respaldo. Los planes pueden cambiar, así que revísalos antes de publicar.

---

## Problemas comunes

| Mensaje o problema | Solución |
|---|---|
| `Falta la variable de entorno ...` | Revisa que exista `.env` (no `.env.txt`) y que esté en la carpeta del proyecto. |
| `No module named flask` o `psycopg` | Activa el entorno (`venv`) y repite la instalación. |
| `password authentication failed` | Copia otra vez la cadena desde Neon. |
| "Servicio no disponible" | Revisa la conexión a internet, `DATABASE_URL` y que hayas ejecutado `crear_tablas.py`. |
| "El formulario caducó" | Recarga la página. En tu computadora usa la dirección `http://127.0.0.1:5000`. |
| "Demasiados intentos" | Espera 15 minutos o ejecuta `crear_admin.py` para cambiar la contraseña. |
| Falla una foto de iPhone | Conviértela a JPG (el formato HEIC no está admitido). |

Para ver errores detallados en la terminal, revisa los mensajes que aparecen donde ejecutaste `python app.py`. El modo `FLASK_DEBUG=1` es solo para tu computadora.

## Limitaciones (posibles mejoras futuras)

- El formulario público solo tiene una protección básica contra robots; no limita la cantidad de reportes.
- No se puede recuperar un código perdido desde la web. El administrador puede buscar el reporte por su ubicación.
- Quien tenga un código puede ver ese reporte (sin la foto).
- Hay un solo nivel de administrador y no se envían notificaciones.
- La ubicación se escribe como texto; no hay mapa.
