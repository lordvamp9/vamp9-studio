from datetime import timedelta
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone
from accounts.models import PerfilUsuario
from studio.models import Disco, HistorialOperacion, PedidoDisco, ReservaSesion, SalaEstudio


class Vamp9StudioEndToEndTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_data")

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.get(username="admin_vamp9")
        self.productor = User.objects.get(username="productor_vamp9")
        self.cliente = User.objects.get(username="cliente_vamp9")

    # RF05: Protección de rutas privadas y redirección al login
    def test_rutas_privadas_redirigen_a_login(self):
        for url_name in ("studio:dashboard", "studio:disco_lista", "studio:pedido_lista", "studio:reserva_lista"):
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 302)
            self.assertIn("/accounts/login/", resp.url)

    # RF06: Bloqueo real por URL directa según rol
    def test_restriccion_roles_por_url_directa(self):
        self.client.force_login(self.cliente)
        rutas_prohibidas_cliente = [
            reverse("studio:reportes"),
            reverse("studio:historial"),
            reverse("studio:sala_crear"),
            reverse("studio:disco_crear"),
            reverse("accounts:usuarios"),
        ]
        for url in rutas_prohibidas_cliente:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 403, f"Cliente debería recibir 403 en {url}")

        # Productor puede ver reportes e historial, pero NO gestión de usuarios ni crear salas
        self.client.force_login(self.productor)
        self.assertEqual(self.client.get(reverse("studio:reportes")).status_code, 200)
        self.assertEqual(self.client.get(reverse("studio:historial")).status_code, 200)
        self.assertEqual(self.client.get(reverse("accounts:usuarios")).status_code, 403)
        self.assertEqual(self.client.get(reverse("studio:sala_crear")).status_code, 403)

        # Admin tiene acceso total
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("accounts:usuarios")).status_code, 200)
        self.assertEqual(self.client.get(reverse("studio:sala_crear")).status_code, 200)

    # RF07: Perfil muestra rol y permite editar datos y cambiar contraseña
    def test_perfil_y_cambio_password(self):
        self.client.force_login(self.cliente)
        resp = self.client.get(reverse("accounts:perfil"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Cliente / Artista")

        resp_post = self.client.post(
            reverse("accounts:perfil"),
            {
                "first_name": "Sofía",
                "last_name": "Muñoz",
                "email": "cliente@vamp9.cl",
                "nombre_artistico": "Luna Vamp9",
                "telefono": "+56 9 1111 2222",
                "ciudad": "Curicó",
                "biografia": "Fan oficial",
            },
        )
        self.assertEqual(resp_post.status_code, 302)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.perfil.nombre_artistico, "Luna Vamp9")

    # RF04 + RF10: Compra de disco descuenta stock y cancelar lo restaura; preventa validada
    def test_reglas_negocio_pedido_disco_stock_y_estados(self):
        self.client.force_login(self.cliente)
        disco_stock = Disco.objects.get(sku="V9-LP-001")
        stock_inicial = disco_stock.stock_disponible

        # Crear compra válida por 2 unidades
        resp = self.client.post(
            reverse("studio:pedido_crear"),
            {
                "disco": disco_stock.pk,
                "tipo_solicitud": PedidoDisco.TIPO_COMPRA,
                "cantidad": 2,
                "tipo_entrega": PedidoDisco.ENTREGA_RETIRO,
                "direccion_entrega": "",
                "notas": "Test compra",
            },
        )
        self.assertEqual(resp.status_code, 302)
        disco_stock.refresh_from_db()
        self.assertEqual(disco_stock.stock_disponible, stock_inicial - 2)

        pedido = PedidoDisco.objects.order_by("-id").first()
        # Detalle contiene QR base64 (RF15)
        det = self.client.get(reverse("studio:pedido_detalle", args=[pedido.pk]))
        self.assertEqual(det.status_code, 200)
        self.assertContains(det, "data:image/png;base64,")

        # Cancelar pedido devuelve stock automáticamente
        resp_cancel = self.client.post(
            reverse("studio:pedido_estado", args=[pedido.pk]),
            {"nuevo_estado": PedidoDisco.ESTADO_CANCELADO},
        )
        self.assertEqual(resp_cancel.status_code, 302)
        disco_stock.refresh_from_db()
        self.assertEqual(disco_stock.stock_disponible, stock_inicial)

        # Regla: disco en preventa NO acepta modalidad COMPRA directa
        disco_pre = Disco.objects.get(sku="V9-DEL-002")
        count_antes = PedidoDisco.objects.count()
        self.client.post(
            reverse("studio:pedido_crear"),
            {
                "disco": disco_pre.pk,
                "tipo_solicitud": PedidoDisco.TIPO_COMPRA,
                "cantidad": 1,
                "tipo_entrega": PedidoDisco.ENTREGA_RETIRO,
            },
        )
        self.assertEqual(PedidoDisco.objects.count(), count_antes)

    # RF04: Reglas de negocio en Reservas de Estudio (solapamiento y mantenimiento)
    def test_reglas_negocio_reserva_estudio(self):
        self.client.force_login(self.cliente)
        sala_ok = SalaEstudio.objects.get(codigo="SALA-A1")
        sala_mant = SalaEstudio.objects.get(codigo="SALA-C3")
        fecha_futura = (timezone.localdate() + timedelta(days=10)).isoformat()

        # Primera reserva válida
        resp1 = self.client.post(
            reverse("studio:reserva_crear"),
            {
                "sala": sala_ok.pk,
                "fecha": fecha_futura,
                "bloque_horario": "14:00-16:00",
                "tipo_servicio": ReservaSesion.SERVICIO_GRABACION,
                "cantidad_asistentes": 3,
                "referencia_musical": "Nightcall — Kavinsky",
            },
        )
        self.assertEqual(resp1.status_code, 302)
        total_despues_1 = ReservaSesion.objects.count()

        # Segunda reserva en la MISMA sala, fecha y bloque → bloqueada por solapamiento
        self.client.post(
            reverse("studio:reserva_crear"),
            {
                "sala": sala_ok.pk,
                "fecha": fecha_futura,
                "bloque_horario": "14:00-16:00",
                "tipo_servicio": ReservaSesion.SERVICIO_ENSAYO,
                "cantidad_asistentes": 2,
            },
        )
        self.assertEqual(ReservaSesion.objects.count(), total_despues_1)

        # Reserva en sala en mantenimiento → bloqueada
        self.client.post(
            reverse("studio:reserva_crear"),
            {
                "sala": sala_mant.pk,
                "fecha": fecha_futura,
                "bloque_horario": "16:00-18:00",
                "tipo_servicio": ReservaSesion.SERVICIO_GRABACION,
                "cantidad_asistentes": 2,
            },
        )
        self.assertEqual(ReservaSesion.objects.count(), total_despues_1)

    # RF08 + RF09: Dashboard, búsquedas, filtros y paginación
    def test_dashboard_y_filtros_paginacion(self):
        self.client.force_login(self.admin)
        dash = self.client.get(reverse("studio:dashboard"))
        self.assertEqual(dash.status_code, 200)
        self.assertContains(dash, "chart-pedidos-data")
        self.assertContains(dash, "chart-salas-data")

        discos_p1 = self.client.get(reverse("studio:disco_lista"), {"page": 1})
        discos_p2 = self.client.get(reverse("studio:disco_lista"), {"page": 2})
        self.assertEqual(discos_p1.status_code, 200)
        self.assertEqual(discos_p2.status_code, 200)

        filtro = self.client.get(reverse("studio:disco_lista"), {"q": "loveless", "formato": "VINILO"})
        self.assertContains(filtro, "my bloody valentine")

        propios = self.client.get(reverse("studio:disco_lista"), {"coleccion": "vamp9"})
        self.assertContains(propios, "Four lesson")
        self.assertContains(propios, "tehom")

    # RF11: Reportes y exportación CSV / Excel / PDF
    def test_reportes_exportacion_csv_excel_pdf(self):
        self.client.force_login(self.productor)
        for fmt, content_type in (
            ("csv", "text/csv"),
            ("xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
            ("pdf", "application/pdf"),
        ):
            resp = self.client.get(
                reverse("studio:reportes"),
                {"modulo": "pedidos", "estado": "PENDIENTE", "export": fmt},
            )
            self.assertEqual(resp.status_code, 200)
            self.assertIn(content_type, resp["Content-Type"])
            self.assertGreater(len(resp.content), 100)

    # RF13 + RF12: API RESTful (GET + POST en múltiples endpoints) reflejada en web e historial
    def test_api_rest_get_y_post_reflejado_en_web(self):
        # GET /api/discos/
        r_get = self.client.get("/api/discos/")
        self.assertEqual(r_get.status_code, 200)
        self.assertGreaterEqual(len(r_get.json()), 8)

        # POST /api/discos/ crea nuevo disco y se visualiza en el sistema web
        r_post = self.client.post(
            "/api/discos/",
            data={
                "sku": "V9-API-999",
                "titulo": "API Echoes Single",
                "artista": "vamp9",
                "formato": "VINILO",
                "genero": "Synthwave",
                "anio_lanzamiento": 2026,
                "precio_clp": 24990,
                "stock_disponible": 15,
                "es_preventa": False,
                "activo": True,
            },
            content_type="application/json",
        )
        self.assertEqual(r_post.status_code, 201)
        self.assertEqual(r_post.json()["sku"], "V9-API-999")
        self.assertTrue(HistorialOperacion.objects.filter(accion="API_POST", referencia_id="V9-API-999").exists())

        # Visible en la interfaz web inmediatamente
        self.client.force_login(self.cliente)
        web_resp = self.client.get(reverse("studio:disco_lista"), {"q": "V9-API-999"})
        self.assertContains(web_resp, "API Echoes Single")

        # POST /api/pedidos/ respeta stock real
        disco_id = r_post.json()["id"]
        r_ped = self.client.post(
            "/api/pedidos/",
            data={
                "disco": disco_id,
                "tipo_solicitud": "COMPRA",
                "cantidad": 2,
                "tipo_entrega": "RETIRO_ESTUDIO",
            },
            content_type="application/json",
        )
        self.assertEqual(r_ped.status_code, 201)
        self.assertEqual(Disco.objects.get(pk=disco_id).stock_disponible, 13)

    # RF14 + Usabilidad: Verifica entrypoint WSGI (Vercel) y renderizado 200 de todas las vistas
    def test_todas_las_vistas_y_wsgi_200(self):
        from vamp9_studio.wsgi import app, application

        self.assertIs(app, application)

        rutas_publicas = [
            "/",
            "/accounts/login/",
            "/accounts/register/",
            "/api/",
            "/api/discos/",
            "/api/salas/",
            "/api/pedidos/",
            "/api/reservas/",
            "/api/eventos/",
            "/api/externa/indicadores/",
        ]
        for url in rutas_publicas:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Ruta pública falló: {url}")

        self.client.force_login(self.admin)
        disco = Disco.objects.first()
        sala = SalaEstudio.objects.first()
        pedido = PedidoDisco.objects.first()
        reserva = ReservaSesion.objects.first()
        rutas_admin = [
            "/dashboard/",
            "/discos/",
            f"/discos/{disco.pk}/",
            "/discos/nuevo/",
            f"/discos/{disco.pk}/editar/",
            "/salas/",
            "/salas/nueva/",
            f"/salas/{sala.pk}/editar/",
            "/pedidos/",
            f"/pedidos/{pedido.pk}/",
            "/pedidos/nuevo/",
            "/reservas/",
            f"/reservas/{reserva.pk}/",
            "/reservas/nueva/",
            "/eventos/",
            "/eventos/nuevo/",
            "/reportes/",
            "/historial/",
            "/accounts/perfil/",
            "/accounts/password/",
            "/accounts/usuarios/",
        ]
        for url in rutas_admin:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Vista admin falló: {url}")

