<div align="center">

<a href="https://vamp9-studio.vercel.app/">
  <img src="docs/images/hero-banner.webp" alt="vamp9 Studio &amp; Discografía — Banner Principal" width="100%" />
</a>

<br /><br />

[![Python](https://img.shields.io/badge/Python-3.12%2B-1E293B?style=for-the-badge&logo=python&logoColor=93C5FD)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2%20LTS-312E81?style=for-the-badge&logo=django&logoColor=FFFFFF)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/DRF-3.18-4F46E5?style=for-the-badge&logo=django&logoColor=FFFFFF)](https://www.django-rest-framework.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon%20Cloud-2563EB?style=for-the-badge&logo=postgresql&logoColor=FFFFFF)](https://neon.tech/)
[![Vercel](https://img.shields.io/badge/Vercel-Fluid%20Compute-0F172A?style=for-the-badge&logo=vercel&logoColor=FFFFFF)](https://vercel.com/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-6D28D9?style=for-the-badge&logo=bootstrap&logoColor=FFFFFF)](https://getbootstrap.com/)
[![Tests](https://img.shields.io/badge/Tests-9%2F9%20Passing-059669?style=for-the-badge&logo=checkmarx&logoColor=FFFFFF)](#pruebas-automatizadas)
[![License](https://img.shields.io/badge/License-All%20Rights%20Reserved-1E1B4B?style=for-the-badge)](LICENSE)

<br />

**[Abrir Sitio en Producción](https://vamp9-studio.vercel.app/)** &nbsp;·&nbsp;
**[API RESTful (DRF)](https://vamp9-studio.vercel.app/api/)** &nbsp;·&nbsp;
**[Galería Visual](#galería-visual)** &nbsp;·&nbsp;
**[Estructura](#estructura-del-proyecto)** &nbsp;·&nbsp;
**[Instalación y .env](#instalación-variables-de-entorno-y-ejecución-local)**

</div>

---

## Galería Visual

Interfaz con estética inspirada en **Apple Music / iTunes**: encabezado minimalista, **Modo Claro por defecto** con cambio instantáneo a **Modo Oscuro**, identidad morado/azul de **`vamp9`**, iconos vectoriales **`.svg`**, precios **100% en CLP** y reproductor flotante de *previews* de 30 segundos.

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/showcase-home-light.webp" alt="Home en Modo Claro" width="100%" />
      <br />
      <sub><strong>Home — Modo Claro por Defecto</strong> · Hero minimalista y lanzamientos oficiales</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/showcase-catalog-dark.webp" alt="Catálogo en Modo Oscuro" width="100%" />
      <br />
      <sub><strong>Modo Oscuro Instantáneo</strong> · Exclusivos de <code>vamp9</code> + <em>Capturado en Estudio</em></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/showcase-dashboard-admin.webp" alt="Panel de Administración y Chart.js" width="100%" />
      <br />
      <sub><strong>Panel de Administración</strong> · KPIs desde Neon PostgreSQL + gráficos Chart.js</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/showcase-login-1click.webp" alt="Login con autocompletado en 1 clic" width="100%" />
      <br />
      <sub><strong>Acceso Demo en 1 Clic</strong> · Autocompletado instantáneo para los 3 roles del sistema</sub>
    </td>
  </tr>
</table>

<div align="center">
  <img src="docs/images/showcase-pedido-qr.webp" alt="Comprobante Oficial y Pase Digital QR" width="88%" />
  <br />
  <sub><strong>Comprobante Oficial &amp; Pase Digital QR</strong> · Flujo de 5 estados controlados y QR generado en memoria (Base64)</sub>
</div>

<br />

### Lanzamientos Exclusivos de `vamp9`

<table>
  <tr>
    <td width="50%" align="center">
      <img src="static/img/covers/four-lesson.webp" alt="Four lesson — vamp9" width="210" />
      <br />
      <strong>Four lesson</strong> — <code>vamp9</code><br />
      <sub>Vinilo LP 180g · Dark Synth / Experimental · 2026 · <strong>$34.990 CLP</strong></sub>
    </td>
    <td width="50%" align="center">
      <img src="static/img/covers/tehom.webp" alt="tehom — vamp9" width="210" />
      <br />
      <strong>tehom</strong> — <code>vamp9</code><br />
      <sub>Boxset Edición Deluxe (Preventa) · Dark Ambient / Electronic · 2026 · <strong>$54.990 CLP</strong></sub>
    </td>
  </tr>
</table>

---

## Descripción y Funcionalidades

**vamp9 Studio & Discografía** es una plataforma web Full-Stack desarrollada en **Django 5.2**, **Django REST Framework**, **Bootstrap 5.3** y **PostgreSQL (Neon)** que centraliza la operación de un estudio de grabación y sello musical:

- **Estudio de Grabación & Salas:** catálogo de 5 salas con equipamiento y reservas por bloques de 2 horas con validación **anti-solapamiento**, control de aforo máximo y bloqueo automático de salas en mantenimiento.
- **Discografía Oficial y Preventas (CLP):** 2 lanzamientos exclusivos de `vamp9` (*Four lesson* y *tehom*) junto a 6 discos clásicos (*Capturado en Estudio*) con *previews* de audio de 30s, compras directas, preventas y descuento/devolución atómica de stock (`transaction.atomic`).
- **Showcases en Vivo:** cartelera programada en **Rauco, Curicó y Tel Aviv** con pronóstico climático real vía **Open-Meteo API**.
- **Roles, Seguridad y Auditoría:** control de acceso basado en 3 roles (`ADMIN`, `PRODUCTOR`, `CLIENTE`) con bloqueo real en backend (`403 Forbidden`), gestión de perfil/contraseña y bitácora automática de operaciones (`/historial/`).
- **Dashboard, Reportes y Pases QR:** paneles por rol con KPIs y **Chart.js**, búsqueda multi-campo con filtros y paginación persistente, exportación exacta 1:1 a **CSV**, **Excel (`.xlsx`)** y **PDF (`ReportLab`)**, y comprobantes imprimibles con **código QR en memoria**.

---

## Arquitectura del Sistema

```mermaid
flowchart LR
    U["Navegador / Postman"] --> V["Vercel Fluid Compute (Python 3.12)"]
    V --> D["Django 5.2 + DRF (WSGI)"]
    D --> W["WhiteNoise (CSS / JS / SVG / WebP)"]
    D --> DB[("Neon PostgreSQL Cloud")]
    D --> QR["Generador QR (en memoria)"]
    D -.-> IT["iTunes Search API (Previews 30s)"]
    D -.-> DZ["Deezer Proxy Dinámico (Preview gnb)"]
    D -.-> OM["Open-Meteo API (Rauco · Curicó · Tel Aviv)"]
    D -.-> MI["mindicador.cl (Indicadores)"]
```

---

## Estructura del Proyecto

```text
vamp9_studio/
├── accounts/                 # Autenticación, perfiles, decoradores de rol (403) y usuarios
├── api/                      # Endpoints RESTful DRF, serializers y proxies de APIs externas
├── studio/                   # Modelos del dominio, servicios de negocio, vistas, reportes y tests
│   ├── management/commands/  # Comando seed_data para inicializar datos de demostración
│   └── templatetags/         # Filtros de formato CLP y helpers de plantilla
├── templates/                # Plantillas HTML modulares (Bootstrap 5.3 + tema claro/oscuro)
├── static/                   # CSS personalizado, JS (player 30s + tema), iconos SVG y portadas WebP
├── docs/images/              # Banner y capturas visuales para documentación
├── vamp9_studio/             # Configuración Django, seguridad, URLs raíz y entrypoint WSGI/ASGI
├── .env.example              # Plantilla segura de variables de entorno (sin credenciales)
├── pyproject.toml            # Dependencias Python para Vercel Fluid Compute
├── requirements.txt          # Dependencias para instalación local con pip
└── vercel.json               # Enrutamiento de despliegue en Vercel
```

---

## Usuarios de Prueba (3 Roles)

Precargados en producción (`https://vamp9-studio.vercel.app/accounts/login/`) con **autocompletado en 1 clic** y regenerables con `python manage.py seed_data`:

| Rol | Nombre | Usuario | Contraseña | Permisos principales |
| --- | --- | --- | --- | --- |
| **Administrador** | `vamp9 Administrador` | `admin_vamp9` | `Vamp9Admin2026!` | Control total: Salas, Discos, Showcases, Pedidos, Reservas, Usuarios/Roles, Reportes e Historial. |
| **Productor / Staff** | `Matias Aravena` | `productor_vamp9` | `Vamp9Prod2026!` | Gestiona Discos, Showcases, Pedidos/Reservas (estados), Reportes y auditoría operativa (`403` en Usuarios y creación de Salas). |
| **Cliente / Artista** | `Pia Duran` | `cliente_vamp9` | `Vamp9Cliente2026!` | Compra/reserva discos, agenda sesiones, consulta sus QR y edita su perfil (`403` en Reportes, Historial, Usuarios y gestión administrativa). |

> También se pueden registrar cuentas nuevas con rol **Cliente / Artista** desde `/accounts/register/`.

---

## Documentación de la API RESTful (DRF)

- **Producción:** `https://vamp9-studio.vercel.app/api/`
- **Local:** `http://127.0.0.1:8000/api/`

Todas las rutas responden en **JSON**, comparten la misma base de datos PostgreSQL del sistema web y funcionan desde **Postman / Insomnia** o la **DRF Browsable API**.

| Endpoint | Métodos | Descripción |
| --- | --- | --- |
| `/api/` | `GET` | Índice JSON con todos los endpoints propios y externos disponibles. |
| `/api/discos/` | `GET`, `POST` | Lista el catálogo o registra un nuevo disco (visible de inmediato en `/discos/`). |
| `/api/salas/` | `GET`, `POST` | Lista las salas del estudio o registra una nueva sala. |
| `/api/pedidos/` | `GET`, `POST` | Lista compras/preventas o crea un nuevo pedido validando y descontando stock. |
| `/api/reservas/` | `GET`, `POST` | Lista sesiones o agenda una nueva reserva validando anti-solapamiento y capacidad. |
| `/api/eventos/` | `GET` | Cartelera de showcases programados. |
| `/api/token/` | `POST` | Obtención de Token DRF (`{"username": "...", "password": "..."}`). |
| `/api/externa/itunes/?q=radiohead` | `GET` | Proxy a iTunes Search API (previews de 30s y portadas HD). |
| `/api/externa/deezer-track/810382142/` | `GET` | Redirección dinámica a preview MP3 fresco de Deezer API. |
| `/api/externa/indicadores/` | `GET` | Proxy a `mindicador.cl`. |

### Ejemplos de Payload JSON

<details>
<summary><strong>1. POST /api/discos/ — Registrar un nuevo disco</strong></summary>

```json
{
  "sku": "V9-LP-099",
  "titulo": "Crimson Echoes (Single)",
  "artista": "vamp9",
  "formato": "VINILO",
  "genero": "Dark Synthwave",
  "anio_lanzamiento": 2026,
  "precio_clp": 27990,
  "stock_disponible": 12,
  "es_preventa": false,
  "track_destacado": "Crimson Echoes",
  "descripcion": "Edición registrada vía API RESTful."
}
```
Respuesta esperada (`201 Created`): disco creado con `id` y `creado_en`, reflejado al instante en `/discos/` y en `/historial/`.
</details>

<details>
<summary><strong>2. POST /api/salas/ — Registrar una nueva sala de estudio</strong></summary>

```json
{
  "codigo": "SALA-D4",
  "nombre": "Sala D — Velvet Analog",
  "tipo": "GRABACION",
  "capacidad_personas": 5,
  "equipamiento_destacado": "Interfaz Apollo x8, Preamp Neve 1073, Shure SM7B",
  "tarifa_bloque_clp": 40000,
  "estado": "DISPONIBLE",
  "descripcion": "Sala creada vía API RESTful."
}
```
</details>

<details>
<summary><strong>3. POST /api/pedidos/ — Comprar o reservar un disco</strong></summary>

```json
{
  "disco": 1,
  "tipo_solicitud": "COMPRA",
  "cantidad": 1,
  "tipo_entrega": "RETIRO_ESTUDIO",
  "notas": "Pedido generado desde Postman"
}
```
Respuesta esperada (`201 Created`): pedido creado con `codigo_pedido`, `total_clp` calculado y stock del disco descontado.
</details>

<details>
<summary><strong>4. POST /api/reservas/ — Agendar sesión de estudio</strong></summary>

```json
{
  "sala": 1,
  "fecha": "2026-12-20",
  "bloque_horario": "16:00-18:00",
  "tipo_servicio": "GRABACION",
  "cantidad_asistentes": 3,
  "referencia_musical": "when you sleep — my bloody valentine",
  "notas": "Reserva creada desde Postman"
}
```
Respuesta esperada (`201 Created`): reserva generada con `codigo_reserva` y `total_clp` calculado (si el bloque está ocupado, responde `400 Bad Request`).
</details>

---

## Instalación, Variables de Entorno y Ejecución Local

### Seguridad y configuración de `.env`

Este repositorio **no incluye archivos `.env` ni credenciales reales** (`.env` y `.env.*` están excluidos en `.gitignore`). En producción, Django exige `DJANGO_SECRET_KEY` por entorno y activa cookies `Secure`/`HttpOnly`, `HSTS`, `X-Frame-Options: DENY` y `X-Content-Type-Options: nosniff`.

Para configurar tu entorno local, copia `.env.example` a `.env`:

```bash
cp .env.example .env
```

Variables disponibles:
- `DJANGO_SECRET_KEY`: clave criptográfica única de Django (obligatoria cuando `DEBUG=False`).
- `DEBUG`: `True` en desarrollo local, `False` en producción.
- `ALLOWED_HOSTS`: lista separada por comas de dominios permitidos.
- `CSRF_TRUSTED_ORIGINS`: orígenes confiables HTTPS para protección CSRF.
- `DATABASE_URL`: cadena de conexión PostgreSQL (por ejemplo, Neon Postgres). Si se deja vacía en local, Django utiliza automáticamente `db.sqlite3`.

### Pasos para instalar y ejecutar

```bash
# 1. Clonar el repositorio
git clone https://github.com/lordvamp9/vamp9-studio.git
cd vamp9-studio

# 2. Crear y activar entorno virtual
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Aplicar migraciones y poblar datos iniciales
python manage.py migrate
python manage.py seed_data

# 5. Iniciar el servidor de desarrollo
python manage.py runserver
```

Acceder en el navegador a `http://127.0.0.1:8000/`.

### Pruebas Automatizadas

```bash
python manage.py test studio -v 2
```

La suite ejecuta **9 pruebas end-to-end** que validan: protección de rutas y redirección al login, bloqueo `403` por URL directa en los 3 roles, gestión de perfil, descuento y devolución atómica de stock, regla de preventa, anti-solapamiento y mantenimiento de salas, dashboard y paginación, exportación CSV/Excel/PDF, endpoints DRF `GET`/`POST` y carga del entrypoint WSGI para Vercel.

---

## Despliegue en Vercel + Neon PostgreSQL

1. Repositorio `lordvamp9/vamp9-studio` conectado a **Vercel Fluid Compute** (Python 3.12) mediante `pyproject.toml` y `vercel.json`.
2. Base de datos **Neon PostgreSQL** aprovisionada desde **Vercel Marketplace** con `DATABASE_URL` inyectada por entorno.
3. Variables de entorno configuradas en Vercel: `DJANGO_SECRET_KEY` y `DEBUG=False`.
4. Migraciones y datos precargados aplicados sobre Neon con `python manage.py migrate` y `python manage.py seed_data`.

---

## Declaración de Uso de Herramientas de IA

Durante el desarrollo de **vamp9 Studio & Discografía** se utilizó **Antigravity CLI** como herramienta de asistencia puntual en la generación de estructura base Django/DRF, configuración de despliegue en Vercel con Neon PostgreSQL y elaboración inicial de pruebas automatizadas.

La definición del concepto, alcance funcional, curaduría del catálogo musical, creación del icono oficial y portadas exclusivas (*Four lesson* y *tehom*), dirección estética de la interfaz, gestión de GitHub/Vercel y validación técnica integral corresponden al trabajo propio de **vamp9**.

---

## Licencia

**Todos los derechos reservados (`All Rights Reserved`) — Copyright © 2026 `vamp9` (`@lordvamp9`).**

Este repositorio es de **solo lectura** para fines de evaluación académica y revisión técnica. Queda estrictamente prohibida su copia, plagio, modificación, redistribución, despliegue o uso total o parcial (incluyendo código, marca `vamp9`, icono oficial y portadas exclusivas) sin autorización previa y expresa por escrito del autor. Ver términos completos en [LICENSE](LICENSE).

---

<div align="center">
  <img src="static/img/brand/vamp9-icon.webp" alt="vamp9" width="28" />
  <br />
  <sub>© 2026 <strong>vamp9</strong> (<a href="https://github.com/lordvamp9">@lordvamp9</a>) &nbsp;·&nbsp; Todos los derechos reservados &nbsp;·&nbsp; Programación Back-End (TI3041)</sub>
</div>
