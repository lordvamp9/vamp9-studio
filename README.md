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
[![Evaluación](https://img.shields.io/badge/INACAP%20TI3041-EV--4%20%C2%B7%2090%2F90-5B3DF5?style=for-the-badge)](#cumplimiento-de-requisitos-9090-puntos)

<br />

**[Abrir Sitio en Producción](https://vamp9-studio.vercel.app/)** &nbsp;·&nbsp;
**[API RESTful (DRF)](https://vamp9-studio.vercel.app/api/)** &nbsp;·&nbsp;
**[Galería Visual](#galería-visual)** &nbsp;·&nbsp;
**[Credenciales Demo](#usuarios-de-prueba-3-roles)** &nbsp;·&nbsp;
**[Instalación Local](#instalación-base-de-datos-y-ejecución-local)**

</div>

---

## Galería Visual

Interfaz diseñada con estética limpia estilo **Apple Music / iTunes**: encabezado minimalista, **Modo Claro por defecto** con cambio instantáneo a **Modo Oscuro**, identidad visual morado/azul de **`vamp9`**, iconos vectoriales **`.svg`** (cero emojis), precios **100% en CLP** y reproductor flotante de *previews* de 30 segundos.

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
      <sub><strong>Panel de Administración</strong> · 4 KPIs desde Neon PostgreSQL + 2 gráficos Chart.js</sub>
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

## Descripción del Proyecto

**vamp9 Studio & Discografía** es una aplicación web desarrollada con **Django 5.2**, **Django REST Framework**, **Bootstrap 5.3** y **PostgreSQL (Neon en Vercel Marketplace)** para la **Evaluación Sumativa N°4 — Programación Back-End (`TI3041`, INACAP Sede Curicó)**.

El sistema unifica tres procesos clave sobre una misma base de datos relacional en la nube:
- **Estudio de Grabación & Salas de Ensayo:** catálogo de 5 salas con equipamiento detallado y agendamiento por bloques de 2 horas con validación automática **anti-solapamiento**, control de capacidad máxima y bloqueo de salas en mantenimiento.
- **Discografía Exclusiva de `vamp9` + Capturado en Estudio:** 2 lanzamientos propios (*Four lesson* y *tehom*, con portadas optimizadas en `static/img/covers/`) junto a 6 discos clásicos (*loveless*, *Silent Hill 2 OST*, *gnb*, *Crystal Castles*, *Visions* e *In Rainbows*) con *previews* de audio de 30s, compra directa, preventas y descuento/devolución atómica de stock en CLP.
- **Showcases en Vivo (Rauco, Curicó y Tel Aviv):** cartelera de presentaciones vinculada a salas y lanzamientos, integrando clima real por ciudad vía **Open-Meteo API**.
- **Comprobantes y Pases Digitales QR:** generación en memoria de códigos QR imprimibles para cada pedido de disco y cada sesión agendada.

---

## Arquitectura del Sistema

```mermaid
flowchart LR
    U["Navegador / Postman"] --> V["Vercel Fluid Compute (Python 3.12)"]
    V --> D["Django 5.2 + DRF (WSGI)"]
    D --> W["WhiteNoise (CSS / JS / SVG / WebP)"]
    D --> DB[("Neon PostgreSQL Cloud")]
    D --> QR["Generador QR (en memoria)"]
    D -. "RF15" .-> IT["iTunes Search API (Previews 30s)"]
    D -. "RF15" .-> DZ["Deezer Proxy Dinámico (Preview gnb)"]
    D -. "RF15" .-> OM["Open-Meteo API (Rauco · Curicó · Tel Aviv)"]
    D -. "API" .-> MI["mindicador.cl (Endpoint Indicadores)"]
```

---

## Cumplimiento de Requisitos (90/90 Puntos)

| N.º | Requisito | Pts | Implementación en `vamp9 Studio` |
| :-: | --- | :-: | --- |
| 1 | **RF01** Django + Bootstrap | 6 | 3 apps desacopladas (`accounts`, `studio`, `api`), plantillas responsivas con Bootstrap 5.3, modo claro/oscuro, identidad visual morado/azul e iconos 100% `.svg`. |
| 2 | **RF02** Modelos y relaciones | 6 | **7 modelos propios** (sin contar `User`): `PerfilUsuario`, `SalaEstudio`, `Disco`, `ReservaSesion`, `PedidoDisco`, `EventoShowcase` y `HistorialOperacion`, con claves PK/FK. |
| 3 | **RF03** Operaciones CRUD | 6 | CRUD completo con confirmaciones y mensajes flash en Discografía, Salas, Pedidos/Preventas, Reservas de Estudio y Showcases. |
| 4 | **RF04** Validaciones y reglas | 6 | Anti-solapamiento por sala/fecha/bloque, bloqueo de fechas pasadas/mantenimiento/capacidad, descuento y devolución atómica de stock, validación Preventa vs Compra e inmutabilidad de estados finales. |
| 5 | **RF05** Autenticación y sesiones | 6 | Login con autocompletado demo en 1 clic, registro público de clientes, logout por `POST`, identificación de usuario/rol y protección `@login_required`. |
| 6 | **RF06 + RF07** Roles y Perfil | 6 | **3 roles** (`ADMIN`, `PRODUCTOR`, `CLIENTE`), administración de roles, bloqueo real en servidor (`403 Forbidden` incluso por URL directa), edición de perfil y cambio de contraseña manteniendo la sesión activa. |
| 7 | **RF08** Dashboard dinámico | 6 | Dashboards adaptados por rol con 4 KPIs desde Neon PostgreSQL, 2 gráficos dinámicos **Chart.js** reactivos al tema claro/oscuro y actividad reciente. |
| 8 | **RF09** Búsqueda, filtros y paginación | 6 | Buscador multi-campo (`Q`), filtros combinados (colección, formato, modalidad, estado, sala), ordenamiento y paginación preservando los parámetros GET. |
| 9 | **RF10** Estados y procesos | 6 | Flujos de 5 estados y transiciones controladas en **Pedidos de Discos** (`Pendiente -> Confirmado -> En Preparación -> Entregado / Cancelado`) y **Reservas de Estudio** (`Pendiente -> Confirmada -> En Sesión -> Finalizada / Cancelada`). |
| 10 | **RF11** Reportes y exportación | 6 | Vista `/reportes/` filtrable por módulo, estado y rango de fechas con descarga exacta 1:1 a **CSV**, **Excel (`.xlsx`)** y **PDF (`ReportLab`)**. |
| 11 | **RF12** Historial de operaciones | 6 | Auditoría automática con usuario, operación, entidad y fecha/hora (incluyendo `API_POST`), consultable en `/historial/`. |
| 12 | **RF13** API RESTful (DRF) | 6 | Endpoints JSON `GET` y `POST` con Django REST Framework conectados a la misma BD PostgreSQL y reflejados al instante en la web. |
| 13 | **RF14** Despliegue en hosting | 6 | Desplegado en producción en **Vercel (Fluid Compute)** conectado a **Neon PostgreSQL**. |
| 14 | **RF15** Funcionalidad adicional | 6 | APIs externas gratuitas sin API key (`iTunes Search API`, `Deezer API`, `Open-Meteo`, `mindicador.cl`) + **Pases Digitales QR** imprimibles en memoria. |
| 15 | **Criterio 15** Usabilidad y entregables | 6 | Interfaz responsiva, datos precargados (`seed_data`), 9 pruebas automatizadas, documentación visual completa y declaración de uso de IA. |

---

## Usuarios de Prueba (3 Roles)

Precargados en producción (`https://vamp9-studio.vercel.app/accounts/login/`) con **autocompletado en 1 clic** y regenerables con `python manage.py seed_data`:

| Rol | Nombre | Usuario | Contraseña | Capacidades y restricciones |
| --- | --- | --- | --- | --- |
| **Administrador** | `vamp9 Administrador` | `admin_vamp9` | `Vamp9Admin2026!` | Control total: Salas, Discos, Showcases, Pedidos, Reservas, Usuarios/Roles, Reportes e Historial completo. |
| **Productor / Staff** | `Matias Aravena` | `productor_vamp9` | `Vamp9Prod2026!` | Gestiona Discos, Showcases, Pedidos/Reservas (cambios de estado), Reportes y auditoría operativa. Recibe `403` en `/accounts/usuarios/` y `/salas/nueva/`. |
| **Cliente / Artista** | `Pia Duran` | `cliente_vamp9` | `Vamp9Cliente2026!` | Explora discografía y salas, compra o reserva en preventa, agenda estudio, consulta sus QR y edita su perfil. Recibe `403` en `/reportes/`, `/historial/`, `/discos/nuevo/`, `/salas/nueva/` y `/accounts/usuarios/`. |

> Nota: también es posible registrar cuentas nuevas con rol **Cliente / Artista** desde `/accounts/register/`.

---

## Documentación de la API RESTful (DRF)

- **Producción:** `https://vamp9-studio.vercel.app/api/`
- **Local:** `http://127.0.0.1:8000/api/`

Todas las rutas responden en **JSON**, comparten la misma base de datos PostgreSQL del sistema web y funcionan tanto desde **Postman / Insomnia** como desde la **DRF Browsable API**.

| Endpoint | Métodos | Descripción |
| --- | --- | --- |
| `/api/` | `GET` | Índice JSON con todos los endpoints propios y externos disponibles. |
| `/api/discos/` | `GET`, `POST` | Lista el catálogo o registra un nuevo disco (visible de inmediato en `/discos/`). |
| `/api/salas/` | `GET`, `POST` | Lista las salas del estudio o registra una nueva sala. |
| `/api/pedidos/` | `GET`, `POST` | Lista compras/preventas o crea un nuevo pedido validando y descontando stock real. |
| `/api/reservas/` | `GET`, `POST` | Lista sesiones o agenda una nueva reserva validando anti-solapamiento, fechas y capacidad. |
| `/api/eventos/` | `GET` | Cartelera de showcases programados (Rauco, Curicó y Tel Aviv). |
| `/api/token/` | `POST` | Obtención opcional de Token DRF (`{"username": "...", "password": "..."}`). |
| `/api/externa/itunes/?q=radiohead` | `GET` | Proxy a iTunes Search API (previews MP3/M4A de 30s y portadas HD). |
| `/api/externa/deezer-track/810382142/` | `GET` | Redirección dinámica a preview MP3 fresco de Deezer API (evita expiración de enlaces). |
| `/api/externa/indicadores/` | `GET` | Proxy a `mindicador.cl` (indicadores económicos actualizados en Chile). |

### Ejemplos de Payload JSON para Postman / Insomnia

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
Respuesta esperada (`201 Created`): objeto JSON del disco creado con `id` y `creado_en`, reflejado al instante en `/discos/` y registrado en el Historial (`API_POST`).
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
Respuesta esperada (`201 Created`): pedido creado con `codigo_pedido`, `total_clp` calculado y stock del disco descontado en BD.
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
Respuesta esperada (`201 Created`): reserva generada con `codigo_reserva` y `total_clp` calculado (si el bloque ya está ocupado, responde `400 Bad Request` por regla anti-solapamiento).
</details>

---

## Instalación, Base de Datos y Ejecución Local

### Requisitos previos
- Python `3.12` o superior
- `pip` y `git`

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

# 3. Instalar dependencias desde requirements.txt
pip install -r requirements.txt

# 4. Configurar base de datos (opcional)
# Si se define DATABASE_URL en .env.local (ver .env.example), se conecta a PostgreSQL (Neon).
# Si no se define DATABASE_URL, Django utiliza automáticamente SQLite en local.

# 5. Generar tablas (migraciones) y poblar datos de prueba
python manage.py migrate
python manage.py seed_data

# 6. Iniciar el servidor local
python manage.py runserver
```

Acceder en el navegador a `http://127.0.0.1:8000/`.

### Pruebas Automatizadas

```bash
python manage.py test studio -v 2
```

La suite ejecuta **9 pruebas end-to-end** que validan: redirección a login en rutas privadas, bloqueo `403` por URL directa en los 3 roles, edición de perfil, descuento atómico y devolución de stock, regla de preventa, anti-solapamiento y mantenimiento de salas, dashboard y paginación, exportación CSV/Excel/PDF, endpoints DRF `GET`/`POST` y carga del entrypoint WSGI para Vercel.

---

## Despliegue en Vercel + Neon PostgreSQL

El proyecto se encuentra desplegado y conectado en modo continuo (CI/CD) desde GitHub hacia Vercel:
1. Repositorio privado `lordvamp9/vamp9-studio` conectado al proyecto `vamp9-studio` en Vercel (detección nativa de Django 5.2 sobre Python 3.12 Fluid Compute vía `pyproject.toml` y `vercel.json`).
2. Integración **Neon Postgres** aprovisionada desde **Vercel Marketplace** (`DATABASE_URL` inyectada automáticamente en Production, Preview y Development).
3. Variables configuradas en Vercel (*Settings -> Environment Variables*): `DJANGO_SECRET_KEY` y `DEBUG=False`.
4. Esquema y datos de demostración aplicados en Neon mediante `python manage.py migrate` y `python manage.py seed_data`.

---

## Declaración sobre el Uso de Herramientas de Inteligencia Artificial

En cumplimiento con lo solicitado en la **Evaluación Sumativa N°4 (Sección 6)**, se declara el uso de **Antigravity CLI** como herramienta de asistencia puntual durante el desarrollo de **vamp9 Studio & Discografía**.

- **Apoyo asistido con Antigravity CLI:** aceleración en la generación de estructura base de vistas/plantillas Django y DRF, apoyo en la configuración de despliegue en Vercel con Neon PostgreSQL y elaboración inicial de la suite de pruebas automatizadas.
- **Trabajo manual, decisiones y autoría propia (`vamp9`):** definición del concepto y alcance del proyecto (estudio de grabación combinado con tienda/preventas de discografía), elección y curaduría de los 6 álbumes del catálogo y los 2 lanzamientos propios (*Four lesson* y *tehom*), creación y preparación del icono oficial y las portadas personalizadas de los discos exclusivos, dirección estética del rediseño visual, gestión del repositorio privado en GitHub, habilitación e integración del complemento de Neon en Vercel, revisión visual y funcional tanto en entorno local como en producción, y validación integral del código para su defensa técnica.

---

<div align="center">
  <img src="static/img/brand/vamp9-icon.webp" alt="vamp9" width="28" />
  <br />
  <sub>Desarrollado por <strong>vamp9</strong> (<a href="https://github.com/lordvamp9">@lordvamp9</a>) &nbsp;·&nbsp; Programación Back-End (TI3041) &nbsp;·&nbsp; INACAP Curicó 2026</sub>
</div>
