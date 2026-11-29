<div align="center">

# vamp9 Studio & Discografía

**Plataforma Web Full-Stack para Estudio de Grabación, Discografía Oficial (Compras & Preventas) y Showcases en Vivo**

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2%20LTS-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/Django%20REST%20Framework-3.18-A30000?style=for-the-badge&logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon%20Cloud-00E599?style=for-the-badge&logo=postgresql&logoColor=0b0d14)](https://neon.tech/)
[![Vercel](https://img.shields.io/badge/Vercel-Fluid%20Compute-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://vercel.com/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)
[![Chart.js](https://img.shields.io/badge/Chart.js-4.4-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)](https://www.chartjs.org/)
[![Tests](https://img.shields.io/badge/Tests-9%2F9%20Passing-10B981?style=for-the-badge&logo=checkmarx&logoColor=white)](#pruebas-automatizadas)
[![Evaluación](https://img.shields.io/badge/INACAP%20TI3041-EV--4%20%C2%B7%2090%2F90-E11D48?style=for-the-badge)](#cumplimiento-de-requisitos-9090-puntos)

<br />

**[Abrir Sitio en Producción (Vercel)](https://vamp9-studio.vercel.app/)** | **[Explorar API RESTful (DRF)](https://vamp9-studio.vercel.app/api/)** | **[Iniciar Sesión](https://vamp9-studio.vercel.app/accounts/login/)**

</div>

---

## Descripción del Proyecto

**vamp9 Studio & Discografía** es una aplicación web desarrollada con **Django 5**, **Django REST Framework**, **Bootstrap 5** y **PostgreSQL (Neon en Vercel Marketplace)** para la **Evaluación Sumativa N°4 — Programación Back-End (`TI3041`, INACAP Sede Curicó)**.

El sistema integra las siguientes áreas funcionales:
- **Estudio de Grabación & Salas de Ensayo:** catálogo de salas con equipamiento y reserva por bloques de 2 horas con validación automática **anti-solapamiento**, control de capacidad máxima y bloqueo de salas en mantenimiento.
- **Discografía Exclusiva de `vamp9` y Catálogo Curado:** los usuarios se registran e inician sesión para explorar los **2 lanzamientos exclusivos de `vamp9`** (*Four lesson* y *tehom*, con portadas oficiales optimizadas en `static/img/covers/`) junto a **6 álbumes curados** (*loveless*, *Silent Hill 2 OST*, *gnb*, *Crystal Castles*, *Visions* e *In Rainbows*) con *previews* de audio de 30 segundos, permitiendo **comprar en stock o solicitar reservas de preventa** con control atómico de inventario.
- **Eventos Showcase & Lanzamientos:** cartelera de presentaciones en vivo asociadas a la discografía y salas, integrando pronóstico del clima en vivo por ciudad.
- **Comprobantes y Pases Digitales QR:** generación en memoria de códigos QR imprimibles para cada pedido/reserva de disco y cada sesión de estudio.

---

## Arquitectura del Sistema

```mermaid
flowchart LR
    U["Navegador / Postman"] --> V["Vercel Fluid Compute (Python 3.12)"]
    V --> D["Django 5 + DRF (WSGI)"]
    D --> W["WhiteNoise (Estáticos CSS/JS/WebP)"]
    D --> DB[("Neon PostgreSQL Cloud")]
    D --> QR["Generador QR (en memoria)"]
    D -. "RF15" .-> IT["iTunes Search API (Previews 30s)"]
    D -. "RF15" .-> DZ["Deezer Public API (Preview gnb)"]
    D -. "RF15" .-> MI["mindicador.cl (USD / UF en vivo)"]
    D -. "RF15" .-> OM["Open-Meteo API (Clima Showcases)"]
```

---

## Cumplimiento de Requisitos (90/90 Puntos)

| N.º | Requisito | Pts | Implementación en `vamp9 Studio` |
| :-: | --- | :-: | --- |
| 1 | **RF01** Django + Bootstrap | 6 | 3 apps desacopladas (`accounts`, `studio`, `api`), plantillas responsivas con Bootstrap 5.3 y hoja de estilos oscura personalizada. |
| 2 | **RF02** Modelos y relaciones | 6 | **7 modelos propios** (sin contar `User`): `PerfilUsuario`, `SalaEstudio`, `Disco`, `ReservaSesion`, `PedidoDisco`, `EventoShowcase` y `HistorialOperacion`, con claves PK/FK. |
| 3 | **RF03** Operaciones CRUD | 6 | CRUD completo con confirmaciones y mensajes flash Bootstrap en Discografía, Salas, Pedidos/Reservas de Discos, Reservas de Estudio y Showcases. |
| 4 | **RF04** Validaciones y reglas | 6 | Anti-solapamiento por sala/fecha/bloque, bloqueo de fechas pasadas/mantenimiento/capacidad, descuento atómico y devolución de stock, validación Preventa vs Compra directa e inmutabilidad de estados finales. |
| 5 | **RF05** Autenticación y sesiones | 6 | Login, registro público de clientes, logout por `POST`, identificación del usuario/rol en navbar y protección `@login_required` con redirección. |
| 6 | **RF06 + RF07** Roles y Perfil | 6 | **3 roles** (`ADMIN`, `PRODUCTOR`, `CLIENTE`), gestión de roles, bloqueo real en backend (`403 Forbidden` incluso accediendo directo por URL), edición de perfil, rol visible y cambio de contraseña manteniendo la sesión activa. |
| 7 | **RF08** Dashboard dinámico | 6 | 4 KPIs calculados desde BD + 2 gráficos dinámicos **Chart.js** + resumen de pedidos recientes y actividad en tiempo real. |
| 8 | **RF09** Búsqueda, filtros y paginación | 6 | Buscador multi-campo (`Q`), filtros temáticos (colección, formato, modalidad, estado, sala), ordenamiento y paginación preservando los parámetros GET. |
| 9 | **RF10** Estados y procesos | 6 | Flujos con 5 estados y transiciones controladas en **Pedidos de Discos** (`Pendiente -> Confirmado -> En Preparación -> Entregado / Cancelado`) y **Reservas de Estudio** (`Pendiente -> Confirmada -> En Sesión -> Finalizada / Cancelada`). |
| 10 | **RF11** Reportes y exportación | 6 | Vista `/reportes/` filtrable por módulo, estado y rango de fechas con exportación exacta a **CSV**, **Excel (`.xlsx`)** y **PDF (`ReportLab`)**. |
| 11 | **RF12** Historial de operaciones | 6 | Registro automático de usuario, tipo de operación, entidad y fecha/hora (incluyendo `API_POST`), consultable en `/historial/` según permisos. |
| 12 | **RF13** API RESTful (DRF) | 6 | Múltiples endpoints JSON (`GET` y `POST`) con Django REST Framework conectados a Neon PostgreSQL y reflejados al instante en la web. |
| 13 | **RF14** Despliegue en hosting | 6 | Desplegado en producción en **Vercel (Fluid Compute)** conectado a **Neon PostgreSQL**. |
| 14 | **RF15** Funcionalidad adicional | 6 | Integración con APIs REST externas gratuitas sin API key (`iTunes Search API`, `Deezer API`, `mindicador.cl`, `Open-Meteo`) + **Códigos QR** digitales imprimibles en cada pedido y sesión. |
| 15 | **Criterio 15** Usabilidad y entregables | 6 | Interfaz responsiva, datos de prueba precargados (`seed_data`), 9 pruebas automatizadas, documentación completa y declaración de uso de IA. |

---

## Usuarios de Prueba (3 Roles)

Se encuentran precargados en producción (`https://vamp9-studio.vercel.app/accounts/login/`) y pueden regenerarse en cualquier entorno con `python manage.py seed_data`:

| Rol | Usuario | Contraseña | Capacidades y restricciones |
| --- | --- | --- | --- |
| **Administrador** | `admin_vamp9` | `Vamp9Admin2026!` | Acceso total: Salas, Discos, Eventos, Pedidos, Reservas, Usuarios/Roles, Reportes e Historial completo. |
| **Productor / Staff** | `productor_vamp9` | `Vamp9Prod2026!` | Gestiona Discos, Showcases, Pedidos y Reservas (cambio de estados), Reportes y auditoría operativa. Recibe `403` en `/accounts/usuarios/` y `/salas/nueva/`. |
| **Cliente / Artista** | `cliente_vamp9` | `Vamp9Cliente2026!` | Explora discografía y salas, compra o reserva discos en preventa, agenda estudio, consulta sus QR y edita su perfil. Recibe `403` en `/reportes/`, `/historial/`, `/discos/nuevo/`, `/salas/nueva/` y `/accounts/usuarios/`. |

> Nota: también es posible registrar cuentas nuevas con rol **Cliente / Artista** desde `/accounts/register/`.

---

## Documentación de la API RESTful (DRF)

- **Base en producción:** `https://vamp9-studio.vercel.app/api/`
- **Base en local:** `http://127.0.0.1:8000/api/`

Todas las rutas devuelven **JSON**, comparten la misma base de datos PostgreSQL del sistema web y pueden probarse en **Postman**, **Insomnia** o mediante la **DRF Browsable API** en el navegador.

| Endpoint | Métodos | Descripción |
| --- | --- | --- |
| `/api/` | `GET` | Índice JSON con todos los endpoints propios y externos disponibles. |
| `/api/discos/` | `GET`, `POST` | Lista los discos del catálogo o registra un nuevo disco (visible de inmediato en `/discos/`). |
| `/api/salas/` | `GET`, `POST` | Lista las salas del estudio o registra una nueva sala. |
| `/api/pedidos/` | `GET`, `POST` | Lista compras/reservas de discos o crea una nueva solicitud validando y descontando stock real. |
| `/api/reservas/` | `GET`, `POST` | Lista reservas de estudio o agenda una nueva sesión validando anti-solapamiento, fechas y capacidad. |
| `/api/eventos/` | `GET` | Lista de eventos showcase programados. |
| `/api/token/` | `POST` | Obtención opcional de Token DRF (`{"username": "...", "password": "..."}`). |
| `/api/externa/itunes/?q=radiohead` | `GET` | Proxy a iTunes Search API (previews MP3/M4A de 30s y portadas HD). |
| `/api/externa/deezer-track/810382142/` | `GET` | Redirección dinámica a preview MP3 fresco de Deezer API (evita expiración de enlaces). |
| `/api/externa/indicadores/` | `GET` | Proxy a `mindicador.cl` (valor actualizado de USD y UF en Chile). |

### Ejemplos de Payload JSON para Postman / Insomnia

<details>
<summary><b>1. POST /api/discos/ — Registrar un nuevo disco</b></summary>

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
Respuesta esperada (`201 Created`): objeto JSON del disco creado con su `id` y `creado_en`, reflejado inmediatamente en `/discos/` y en el Historial (`API_POST`).
</details>

<details>
<summary><b>2. POST /api/salas/ — Registrar una nueva sala de estudio</b></summary>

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
<summary><b>3. POST /api/pedidos/ — Comprar o reservar un disco</b></summary>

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
<summary><b>4. POST /api/reservas/ — Agendar sesión de estudio</b></summary>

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
Respuesta esperada (`201 Created`): reserva generada con `codigo_reserva` y `total_clp` calculado (si el bloque ya está ocupado, devuelve `400 Bad Request` por regla anti-solapamiento).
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
- **Trabajo manual, decisiones y autoría propia (`vamp9`):** definición del concepto y alcance del proyecto (estudio de grabación combinado con tienda/preventas de discografía), elección y curaduría de los 6 álbumes del catálogo y los 2 lanzamientos propios (*Four lesson* y *tehom*), creación y preparación de las portadas personalizadas de los discos exclusivos, gestión del repositorio privado en GitHub, habilitación e integración del complemento de Neon en Vercel, revisión visual y funcional tanto en entorno local como en producción, y validación integral del código para su defensa técnica.

---

<div align="center">
Desarrollado por <strong>vamp9</strong> (<a href="https://github.com/lordvamp9">@lordvamp9</a>) | Programación Back-End (TI3041) | 2026
</div>
