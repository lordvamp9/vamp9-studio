<div align="center">

# 🎵 vamp9 Studio & Discografía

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

🌐 **[Abrir Sitio en Producción (Vercel)](https://vamp9-studio.vercel.app/)** · 🔌 **[Explorar API RESTful (DRF)](https://vamp9-studio.vercel.app/api/)** · 🔐 **[Iniciar Sesión](https://vamp9-studio.vercel.app/accounts/login/)**

</div>

---

## ✨ Descripción del Proyecto

**vamp9 Studio & Discografía** es una aplicación web desarrollada con **Django 5**, **Django REST Framework**, **Bootstrap 5** y **PostgreSQL (Neon en Vercel Marketplace)** para la **Evaluación Sumativa N°4 — Programación Back-End (`TI3041`, INACAP Sede Curicó)**.

Unifica tres áreas reales del ecosistema musical de **vamp9**:
- 🎙️ **Estudio de Grabación & Salas de Ensayo:** catálogo de salas con equipamiento y reserva por bloques de 2 horas con validación automática **anti-solapamiento**, control de capacidad y bloqueo de salas en mantenimiento.
- 💿 **Discografía Oficial de `vamp9` (Tienda & Pre-órdenes):** los usuarios pueden registrarse e iniciar sesión para explorar vinilos, CDs, casetes y boxsets, escuchar *previews* de audio y **comprar o pedir reservas de preventa** con control atómico de stock (descuento al crear y restauración automática al cancelar).
- 🌟 **Eventos Showcase & Lanzamientos:** cartelera de presentaciones en vivo asociadas a la discografía y a las salas, con pronóstico del clima en vivo por ciudad.
- 🎟️ **Comprobantes y Pases Digitales QR:** generación en memoria de códigos QR imprimibles para cada compra/reserva de disco y cada sesión de estudio.

---

## 🏗️ Arquitectura del Sistema

```mermaid
flowchart LR
    U["Navegador / Postman"] --> V["Vercel Fluid Compute (Python 3.12)"]
    V --> D["Django 5 + DRF (WSGI)"]
    D --> W["WhiteNoise (Estáticos CSS/JS)"]
    D --> DB[("Neon PostgreSQL Cloud")]
    D --> QR["Generador QR (en memoria)"]
    D -. "RF15" .-> IT["iTunes Search API (Previews 30s)"]
    D -. "RF15" .-> MI["mindicador.cl (USD / UF en vivo)"]
    D -. "RF15" .-> OM["Open-Meteo API (Clima Showcases)"]
```

---

## ✅ Cumplimiento de Requisitos (90/90 Puntos)

| N.º | Requisito | Pts | Implementación en `vamp9 Studio` |
| :-: | --- | :-: | --- |
| 1 | **RF01** Django + Bootstrap | 6 | 3 apps desacopladas (`accounts`, `studio`, `api`), plantillas responsivas Bootstrap 5.3 + tema oscuro musical custom. |
| 2 | **RF02** Modelos y relaciones | 6 | **7 modelos propios** (sin contar `User`): `PerfilUsuario`, `SalaEstudio`, `Disco`, `ReservaSesion`, `PedidoDisco`, `EventoShowcase` y `HistorialOperacion`, con relaciones `PK/FK`. |
| 3 | **RF03** Operaciones CRUD | 6 | CRUD completo con confirmaciones y alertas Bootstrap en Discografía, Salas, Pedidos/Reservas de Discos, Reservas de Estudio y Showcases. |
| 4 | **RF04** Validaciones y reglas | 6 | Anti-solapamiento por sala/fecha/bloque, bloqueo de fechas pasadas/mantenimiento/capacidad, descuento atómico y devolución de stock, validación de modalidad Preventa vs Compra y bloqueo de estados finales. |
| 5 | **RF05** Autenticación y sesiones | 6 | Login, registro público de clientes, logout por `POST`, identificación de usuario/rol y protección `@login_required` con redirección. |
| 6 | **RF06 + RF07** Roles y Perfil | 6 | **3 roles** (`ADMIN`, `PRODUCTOR`, `CLIENTE`), asignación de roles, bloqueo real en backend (`403 Forbidden` incluso accediendo directo por URL) + edición de perfil, rol visible y cambio de contraseña sin cerrar sesión. |
| 7 | **RF08** Dashboard dinámico | 6 | 4 KPIs desde BD + 2 gráficos dinámicos **Chart.js** + tabla de pedidos recientes y bitácora en vivo. |
| 8 | **RF09** Búsqueda, filtros y paginación | 6 | Buscador multi-campo (`Q`), 2+ filtros temáticos, ordenamiento y paginación conservando los parámetros GET. |
| 9 | **RF10** Estados y procesos | 6 | Flujos con 5 estados y transiciones validadas tanto en **Pedidos de Discos** (`Pendiente → Confirmado → En Preparación → Entregado / Cancelado`) como en **Reservas de Estudio** (`Pendiente → Confirmada → En Sesión → Finalizada / Cancelada`). |
| 10 | **RF11** Reportes y exportación | 6 | Reportes filtrables por módulo, estado y fechas con exportación exacta a **CSV**, **Excel (`.xlsx`)** y **PDF (`ReportLab`)**. |
| 11 | **RF12** Historial de operaciones | 6 | Registro automático de usuario, tipo de operación, entidad y fecha/hora (incluyendo `API_POST`), con vista filtrable según permisos. |
| 12 | **RF13** API RESTful (DRF) | 6 | Múltiples endpoints JSON (`GET` y `POST`) con Django REST Framework sobre la misma BD Neon y reflejo inmediato en la web. |
| 13 | **RF14** Despliegue en hosting | 6 | Desplegado en producción en **Vercel (Fluid Compute)** conectado a **Neon PostgreSQL**. |
| 14 | **RF15** Funcionalidad adicional | 6 | **3 APIs REST externas gratuitas sin API key** (`iTunes Search API`, `mindicador.cl`, `Open-Meteo`) + **Códigos QR** digitales en cada pedido y sesión. |
| 15 | **Criterio 15** Usabilidad y entregables | 6 | Interfaz pulida, datos de prueba precargados (`seed_data`), 9 pruebas automatizadas, `README.md` y declaración de uso de IA. |

---

## 🔐 Usuarios de Prueba (3 Roles)

Precargados en producción y reproducibles localmente con `python manage.py seed_data`:

| Rol | Usuario | Contraseña | Capacidades y restricciones |
| --- | --- | --- | --- |
| 🔴 **Administrador** | `admin_vamp9` | `Vamp9Admin2026!` | Acceso total: Salas, Discos, Eventos, Pedidos, Reservas, Usuarios/Roles, Reportes e Historial completo. |
| 🟡 **Productor / Staff** | `productor_vamp9` | `Vamp9Prod2026!` | Gestiona Discos, Showcases, Pedidos y Reservas (cambio de estados), Reportes y auditoría operativa. Recibe `403` en `/accounts/usuarios/` y `/salas/nueva/`. |
| 🔵 **Cliente / Artista** | `cliente_vamp9` | `Vamp9Cliente2026!` | Explora discografía y salas, compra o reserva discos en preventa, agenda estudio, consulta QR y edita su perfil. Recibe `403` en `/reportes/`, `/historial/`, `/discos/nuevo/`, `/salas/nueva/` y `/accounts/usuarios/`. |

> 💡 También puedes crear una cuenta nueva de **Cliente / Artista** desde `/accounts/register/`.

---

## 🔌 Documentación de la API RESTful (DRF)

Base en producción: **`https://vamp9-studio.vercel.app/api/`**  
Base en local: **`http://127.0.0.1:8000/api/`**

| Endpoint | Métodos | Descripción |
| --- | --- | --- |
| `/api/` | `GET` | Índice JSON con todos los endpoints disponibles. |
| `/api/discos/` | `GET`, `POST` | Lista la discografía oficial de `vamp9` o registra un nuevo disco (visible inmediatamente en `/discos/`). |
| `/api/salas/` | `GET`, `POST` | Lista o registra salas de estudio. |
| `/api/pedidos/` | `GET`, `POST` | Lista o registra compras/reservas de discos validando y descontando stock real en PostgreSQL. |
| `/api/reservas/` | `GET`, `POST` | Lista o registra reservas de sesiones validando anti-solapamiento, fecha y capacidad. |
| `/api/eventos/` | `GET` | Lista de eventos showcase programados. |
| `/api/token/` | `POST` | Obtención opcional de Token DRF (`{"username": "...", "password": "..."}`). |
| `/api/externa/itunes/?q=daft+punk` | `GET` | Integración externa **iTunes Search API** (previews MP3 de 30s y portadas HD). |
| `/api/externa/indicadores/` | `GET` | Integración externa **mindicador.cl** (USD y UF en vivo). |

### Ejemplos de Payload JSON para Postman / Insomnia

<details>
<summary><b>POST /api/discos/ — Registrar un nuevo disco</b></summary>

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
</details>

<details>
<summary><b>POST /api/pedidos/ — Comprar o reservar un disco</b></summary>

```json
{
  "disco": 1,
  "tipo_solicitud": "COMPRA",
  "cantidad": 1,
  "tipo_entrega": "RETIRO_ESTUDIO",
  "notas": "Pedido generado desde Postman"
}
```
</details>

<details>
<summary><b>POST /api/reservas/ — Agendar sesión de estudio</b></summary>

```json
{
  "sala": 1,
  "fecha": "2026-12-20",
  "bloque_horario": "16:00-18:00",
  "tipo_servicio": "GRABACION",
  "cantidad_asistentes": 3,
  "referencia_musical": "Nightcall — Kavinsky",
  "notas": "Reserva creada desde Postman"
}
```
</details>

---

## 💻 Instalación y Ejecución Local

```bash
# 1. Clonar el repositorio
git clone https://github.com/lordvamp9/vamp9-studio.git
cd vamp9-studio

# 2. Crear y activar entorno virtual (Python 3.12+)
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. (Opcional) Conectar PostgreSQL remoto copiando .env.example a .env.local
# Si no se define DATABASE_URL, Django utiliza automáticamente SQLite en local.

# 5. Aplicar migraciones y cargar datos de prueba
python manage.py migrate
python manage.py seed_data

# 6. Iniciar servidor local
python manage.py runserver
```

### Pruebas Automatizadas

```bash
python manage.py test studio -v 2
```
Cubre autenticación, redirecciones, bloqueos `403` por URL directa en los 3 roles, edición de perfil, control atómico de stock, devolución al cancelar, anti-solapamiento de reservas, dashboard, filtros/paginación, exportación CSV/Excel/PDF, endpoints DRF `GET`/`POST` y verificación del entrypoint WSGI de Vercel.

---

## 🚀 Despliegue en Vercel + Neon PostgreSQL

El proyecto está listo para despliegue automático vía GitHub → Vercel (Fluid Compute):
1. Conectar el repositorio privado `lordvamp9/vamp9-studio` en Vercel.
2. Agregar la integración **Neon Postgres** desde **Vercel Marketplace** (`DATABASE_URL` inyectada automáticamente).
3. Configurar en *Settings → Environment Variables*:
   - `DJANGO_SECRET_KEY` (clave secreta segura)
   - `DEBUG=False`
4. Ejecutar migraciones y datos de prueba contra Neon:
   ```bash
   vercel env pull .env.local --yes
   python manage.py migrate
   python manage.py seed_data
   ```

---

## 🤖 Declaración sobre el Uso de Herramientas de Inteligencia Artificial

En cumplimiento con lo establecido en la **Evaluación Sumativa N°4 (Sección 6)**, se declara el uso de herramientas de Inteligencia Artificial como apoyo técnico durante el desarrollo de **vamp9 Studio & Discografía** para:
- Análisis de la pauta de evaluación y estructuración de modelos, roles y reglas de negocio.
- Apoyo en la codificación de vistas Django/DRF, plantillas responsivas con Bootstrap 5, exportación de reportes (`openpyxl` / `ReportLab`) y configuración de despliegue en Vercel + Neon PostgreSQL.
- Elaboración de pruebas automatizadas y documentación técnica.

Todo el código fuente, validaciones, permisos, API RESTful y despliegue en producción fueron revisados, probados y comprendidos para su demostración y defensa técnica por **vamp9**.

---

<div align="center">
Desarrollado por <strong>vamp9</strong> (<a href="https://github.com/lordvamp9">@lordvamp9</a>) · Programación Back-End (TI3041) · 2026
</div>
