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
[![Tests](https://img.shields.io/badge/Tests-9%2F9%20Passing-059669?style=for-the-badge&logo=checkmarx&logoColor=FFFFFF)](#arquitectura-y-seguridad)
[![License](https://img.shields.io/badge/License-All%20Rights%20Reserved-1E1B4B?style=for-the-badge)](LICENSE)

<br />

**[Abrir Sitio en Producción](https://vamp9-studio.vercel.app/)** &nbsp;·&nbsp;
**[API RESTful (DRF)](https://vamp9-studio.vercel.app/api/)** &nbsp;·&nbsp;
**[Galería Visual](#galería-visual)** &nbsp;·&nbsp;
**[Arquitectura](#arquitectura-y-seguridad)** &nbsp;·&nbsp;
**[Licencia](#licencia)**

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

## Acerca del Proyecto

**vamp9 Studio & Discografía** es una plataforma web Full-Stack diseñada y desarrollada por **vamp9** sobre **Django 5.2**, **Django REST Framework**, **Bootstrap 5.3** y **PostgreSQL (Neon)** que centraliza la operación de un estudio de grabación y sello musical independiente:

- **Estudio de Grabación & Salas:** catálogo de 5 salas con equipamiento y reservas por bloques de 2 horas con validación **anti-solapamiento**, control de aforo máximo y bloqueo automático de salas en mantenimiento.
- **Discografía Oficial y Preventas (CLP):** 2 lanzamientos exclusivos de `vamp9` (*Four lesson* y *tehom*) junto a 6 discos clásicos (*Capturado en Estudio*) con *previews* de audio de 30s, compras directas, preventas y descuento/devolución atómica de stock (`transaction.atomic`).
- **Showcases en Vivo:** cartelera programada en **Rauco, Curicó y Tel Aviv** con pronóstico climático real vía **Open-Meteo API**.
- **Roles, Seguridad y Auditoría:** control de acceso basado en 3 roles (`ADMIN`, `PRODUCTOR`, `CLIENTE`) con bloqueo real en backend (`403 Forbidden`), gestión de perfil/contraseña y bitácora automática de operaciones (`/historial/`).
- **Dashboard, Reportes y Pases QR:** paneles por rol con KPIs y **Chart.js**, búsqueda multi-campo con filtros y paginación persistente, exportación exacta 1:1 a **CSV**, **Excel (`.xlsx`)** y **PDF (`ReportLab`)**, y comprobantes imprimibles con **código QR en memoria**.

---

## Arquitectura y Seguridad

```mermaid
flowchart LR
    U["Navegador / Cliente API"] --> V["Vercel Fluid Compute (Python 3.12)"]
    V --> D["Django 5.2 + DRF (WSGI)"]
    D --> W["WhiteNoise (CSS / JS / SVG / WebP)"]
    D --> DB[("Neon PostgreSQL Cloud")]
    D --> QR["Generador QR (en memoria)"]
    D -.-> IT["iTunes Search API (Previews 30s)"]
    D -.-> DZ["Deezer Proxy Dinámico (Preview gnb)"]
    D -.-> OM["Open-Meteo API (Rauco · Curicó · Tel Aviv)"]
    D -.-> MI["mindicador.cl (Indicadores)"]
```

- **Infraestructura Cloud:** Desplegado en **Vercel Fluid Compute** conectado a **Neon PostgreSQL** con gestión estricta de secretos por variables de entorno (`DJANGO_SECRET_KEY`, `DATABASE_URL`).
- **Endurecimiento en Producción:** Cookies `Secure`/`HttpOnly`, `SameSite=Lax`, `HSTS`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff` y protección CSRF.
- **Calidad Verificada:** Suite automatizada de **9 pruebas end-to-end** cubriendo autenticación, bloqueo `403`, reglas de negocio, reportes y API REST.

### Estructura del Código

```text
vamp9_studio/
├── accounts/                 # Autenticación, perfiles, decoradores de rol (403) y usuarios
├── api/                      # Endpoints RESTful DRF, serializers y proxies de APIs externas
├── studio/                   # Modelos del dominio, servicios de negocio, vistas, reportes y tests
├── templates/                # Plantillas HTML modulares (Bootstrap 5.3 + tema claro/oscuro)
├── static/                   # CSS personalizado, JS (player 30s + tema), iconos SVG y portadas WebP
├── docs/images/              # Banner y capturas visuales
├── vamp9_studio/             # Configuración Django, seguridad, URLs raíz y entrypoint WSGI/ASGI
└── LICENSE                   # Licencia propietaria (Todos los derechos reservados)
```

---

## Cuentas de Demostración en Vivo

Disponibles directamente en [`https://vamp9-studio.vercel.app/accounts/login/`](https://vamp9-studio.vercel.app/accounts/login/) con **autocompletado en 1 clic**:

| Rol | Nombre | Usuario | Contraseña | Permisos principales |
| --- | --- | --- | --- | --- |
| **Administrador** | `vamp9 Administrador` | `admin_vamp9` | `Vamp9Admin2026!` | Control total: Salas, Discos, Showcases, Pedidos, Reservas, Usuarios/Roles, Reportes e Historial. |
| **Productor / Staff** | `Matias Aravena` | `productor_vamp9` | `Vamp9Prod2026!` | Gestiona Discos, Showcases, Pedidos/Reservas, Reportes y auditoría operativa (`403` en Usuarios y creación de Salas). |
| **Cliente / Artista** | `Pia Duran` | `cliente_vamp9` | `Vamp9Cliente2026!` | Compra/reserva discos, agenda sesiones, consulta sus QR y edita su perfil (`403` en gestión administrativa). |

---

## API RESTful (DRF)

- **Endpoint base en producción:** `https://vamp9-studio.vercel.app/api/`

| Endpoint | Métodos | Descripción |
| --- | --- | --- |
| `/api/` | `GET` | Índice JSON con todos los endpoints disponibles. |
| `/api/discos/` | `GET`, `POST` | Lista el catálogo o registra un nuevo disco. |
| `/api/salas/` | `GET`, `POST` | Lista las salas del estudio o registra una nueva sala. |
| `/api/pedidos/` | `GET`, `POST` | Lista compras/preventas o crea un pedido con control atómico de stock. |
| `/api/reservas/` | `GET`, `POST` | Lista sesiones o agenda una reserva con control anti-solapamiento. |
| `/api/eventos/` | `GET` | Cartelera de showcases programados. |
| `/api/token/` | `POST` | Obtención de Token DRF. |
| `/api/externa/itunes/?q=radiohead` | `GET` | Proxy a iTunes Search API (previews de 30s y portadas HD). |
| `/api/externa/deezer-track/810382142/` | `GET` | Redirección dinámica a preview MP3 fresco de Deezer API. |
| `/api/externa/indicadores/` | `GET` | Proxy a `mindicador.cl`. |

<details>
<summary><strong>Ejemplo de Payload JSON (Raw data) — POST /api/discos/</strong></summary>

```json
{
  "sku": "V9-LIVE-001",
  "titulo": "Demo En Vivo API",
  "artista": "vamp9",
  "formato": "VINILO",
  "genero": "Dark Synth",
  "anio_lanzamiento": 2026,
  "precio_clp": 29990,
  "stock_disponible": 10,
  "es_preventa": false,
  "track_destacado": "Demo En Vivo API",
  "descripcion": "Disco registrado en vivo desde la API REST."
}
```
</details>

---

## Licencia

**Todos los derechos reservados (`All Rights Reserved`) — Copyright © 2026 `vamp9` (`@lordvamp9`).**

Este repositorio es propiedad exclusiva de **vamp9** y se publica estrictamente en modo **solo lectura** como muestra de portafolio y revisión técnica autorizada. Queda estrictamente prohibida su copia, plagio, clonación para reutilización, modificación, redistribución, despliegue o uso total o parcial (incluyendo código fuente, diseño, marca `vamp9`, icono oficial y portadas exclusivas) sin autorización previa y expresa por escrito del autor. Ver términos completos en [LICENSE](LICENSE).

---

<div align="center">
  <img src="static/img/brand/vamp9-icon.webp" alt="vamp9" width="28" />
  <br />
  <sub>© 2026 <strong>vamp9</strong> (<a href="https://github.com/lordvamp9">@lordvamp9</a>) &nbsp;·&nbsp; Todos los derechos reservados</sub>
</div>
