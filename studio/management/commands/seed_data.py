from datetime import timedelta
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import PerfilUsuario
from studio.models import (
    Disco,
    EventoShowcase,
    HistorialOperacion,
    PedidoDisco,
    ReservaSesion,
    SalaEstudio,
)


class Command(BaseCommand):
    help = "Carga datos de prueba completos e idempotentes para vamp9 Studio & Discografía."

    def handle(self, *args, **options):
        self.stdout.write("Iniciando carga de datos de prueba para vamp9 Studio & Discografía...")

        # 1. Usuarios de prueba para los 3 roles (RF06 + Sección 6)
        usuarios_cfg = [
            (
                "admin_vamp9",
                "Vamp9Admin2026!",
                "vamp9",
                "Administrador",
                "admin@vamp9.cl",
                PerfilUsuario.ROL_ADMIN,
                "vamp9 Official",
                True,
                True,
            ),
            (
                "productor_vamp9",
                "Vamp9Prod2026!",
                "Matías",
                "Araya",
                "productor@vamp9.cl",
                PerfilUsuario.ROL_PRODUCTOR,
                "Mati Beats / Ingeniero",
                True,
                False,
            ),
            (
                "cliente_vamp9",
                "Vamp9Cliente2026!",
                "Sofía",
                "Muñoz",
                "cliente@vamp9.cl",
                PerfilUsuario.ROL_CLIENTE,
                "Luna Nocturna",
                False,
                False,
            ),
        ]

        users_map = {}
        for username, pwd, fn, ln, email, rol, artistico, is_staff, is_super in usuarios_cfg:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": fn,
                    "last_name": ln,
                    "email": email,
                    "is_staff": is_staff,
                    "is_superuser": is_super,
                },
            )
            if created:
                user.set_password(pwd)
                user.save()
            perfil, _ = PerfilUsuario.objects.get_or_create(user=user)
            perfil.rol = rol
            perfil.nombre_artistico = artistico
            perfil.ciudad = "Curicó"
            perfil.telefono = "+56 9 8765 4321"
            perfil.biografia = f"Cuenta oficial de demostración ({perfil.get_rol_display()}) en vamp9 Studio."
            perfil.save()
            users_map[username] = user

        # 2. Salas de Estudio (RF02 + Opción 1)
        salas_data = [
            {
                "codigo": "SALA-A1",
                "nombre": "Estudio A — Crimson Vault",
                "tipo": SalaEstudio.TIPO_GRABACION,
                "capacidad_personas": 6,
                "equipamiento_destacado": "Consola SSL BiG SiX, Neumann U87, Pro Tools HD, Cabina acústica tratada",
                "tarifa_bloque_clp": 45000,
                "estado": SalaEstudio.ESTADO_DISPONIBLE,
                "descripcion": "Sala principal de grabación vocal e instrumental de vamp9 Studio con acústica flotante.",
            },
            {
                "codigo": "SALA-B2",
                "nombre": "Sala B — Neon Rehearsal",
                "tipo": SalaEstudio.TIPO_ENSAYO,
                "capacidad_personas": 8,
                "equipamiento_destacado": "Batería Pearl Export, Marshall JCM800, Ampeg SVT, PA 2000W",
                "tarifa_bloque_clp": 25000,
                "estado": SalaEstudio.ESTADO_DISPONIBLE,
                "descripcion": "Sala amplia para ensayos de bandas completas, pre-producción y pruebas de sonido.",
            },
            {
                "codigo": "SUITE-M1",
                "nombre": "Mastering Suite — Obsidian Lab",
                "tipo": SalaEstudio.TIPO_MEZCLA,
                "capacidad_personas": 3,
                "equipamiento_destacado": "Monitores Genelec 8351B, Outboards analógicos API y Pultec, Dolby Atmos Ready",
                "tarifa_bloque_clp": 55000,
                "estado": SalaEstudio.ESTADO_DISPONIBLE,
                "descripcion": "Entorno calibrado para mezcla crítica y masterización de vinilo y streaming.",
            },
            {
                "codigo": "STAGE-V9",
                "nombre": "Escenario Showcase — vamp9 Live Room",
                "tipo": SalaEstudio.TIPO_SHOWCASE,
                "capacidad_personas": 80,
                "equipamiento_destacado": "Iluminación DMX, consola Behringer Wing, captura multicámara 4K",
                "tarifa_bloque_clp": 90000,
                "estado": SalaEstudio.ESTADO_DISPONIBLE,
                "descripcion": "Espacio íntimo para lanzamientos de discos, sesiones en vivo y firmas de autógrafos.",
            },
            {
                "codigo": "SALA-C3",
                "nombre": "Cabina Analog Tape (Calibración)",
                "tipo": SalaEstudio.TIPO_GRABACION,
                "capacidad_personas": 4,
                "equipamiento_destacado": "Grabadora de cinta Studer A800, sintetizadores Moog y Roland Juno",
                "tarifa_bloque_clp": 60000,
                "estado": SalaEstudio.ESTADO_MANTENIMIENTO,
                "descripcion": "En calibración técnica periódica (ideal para demostrar validación de mantenimiento).",
            },
        ]
        salas_map = {}
        for item in salas_data:
            sala, _ = SalaEstudio.objects.update_or_create(codigo=item["codigo"], defaults=item)
            salas_map[sala.codigo] = sala

        # 3. Discografía oficial de vamp9 (Vinilos, CDs, Casetes y Preventas)
        discos_data = [
            {
                "sku": "V9-LP-001",
                "titulo": "Midnight Velvet (Edición Vinilo Carmesí)",
                "artista": "vamp9",
                "formato": Disco.FORMATO_VINILO,
                "genero": "Dark Synthwave",
                "anio_lanzamiento": 2026,
                "precio_clp": 34990,
                "stock_disponible": 18,
                "es_preventa": False,
                "track_destacado": "Velvet Shadows (Intro)",
                "descripcion": "LP doble 180g gatefold con arte exclusivo de vamp9, póster interior y código de descarga digital.",
            },
            {
                "sku": "V9-DEL-002",
                "titulo": "Nocturne Sessions Vol. II (Preventa Exclusiva)",
                "artista": "vamp9",
                "formato": Disco.FORMATO_DELUXE,
                "genero": "Dark Pop / Electrónica",
                "anio_lanzamiento": 2026,
                "precio_clp": 54990,
                "stock_disponible": 12,
                "es_preventa": True,
                "track_destacado": "Eclipse 03:00 AM",
                "descripcion": "Boxset numerado en pre-orden: Vinilo splatter + CD bonus en vivo + libreto firmado por vamp9.",
            },
            {
                "sku": "V9-CD-003",
                "titulo": "Neon Pulse: Live at Curicó",
                "artista": "vamp9",
                "formato": Disco.FORMATO_CD,
                "genero": "Rock Alternativo",
                "anio_lanzamiento": 2025,
                "precio_clp": 16990,
                "stock_disponible": 25,
                "es_preventa": False,
                "track_destacado": "Static Heartbeat (Live)",
                "descripcion": "Registro oficial en vivo grabado en vamp9 Live Room con 12 pistas masterizadas.",
            },
            {
                "sku": "V9-CAS-004",
                "titulo": "Lo-Fi Afterhours Tape",
                "artista": "vamp9",
                "formato": Disco.FORMATO_CASETE,
                "genero": "Lo-Fi / Ambient",
                "anio_lanzamiento": 2025,
                "precio_clp": 12990,
                "stock_disponible": 14,
                "es_preventa": False,
                "track_destacado": "Rain Over Analog",
                "descripcion": "Casete cromado edición limitada con grabación analógica directa en cinta.",
            },
            {
                "sku": "V9-LP-005",
                "titulo": "Blood Moon Overtones",
                "artista": "vamp9",
                "formato": Disco.FORMATO_VINILO,
                "genero": "Post-Punk / Synth",
                "anio_lanzamiento": 2024,
                "precio_clp": 31990,
                "stock_disponible": 9,
                "es_preventa": False,
                "track_destacado": "Crimson Horizon",
                "descripcion": "Segundo álbum de estudio de vamp9 prensado en vinilo negro audiófilo.",
            },
            {
                "sku": "V9-PRE-006",
                "titulo": "Vamp9 Anthology 2022–2026 (Preventa Coleccionista)",
                "artista": "vamp9",
                "formato": Disco.FORMATO_DELUXE,
                "genero": "Dark Synthwave",
                "anio_lanzamiento": 2026,
                "precio_clp": 64990,
                "stock_disponible": 8,
                "es_preventa": True,
                "track_destacado": "Origins (Remastered)",
                "descripcion": "Recopilatorio de 4 años de trayectoria con demos inéditos y pase prioritario al showcase.",
            },
            {
                "sku": "V9-CD-007",
                "titulo": "Echoes of Glass",
                "artista": "vamp9",
                "formato": Disco.FORMATO_CD,
                "genero": "Indie Electrónica",
                "anio_lanzamiento": 2024,
                "precio_clp": 14990,
                "stock_disponible": 20,
                "es_preventa": False,
                "track_destacado": "Mirror Signal",
                "descripcion": "EP extendido en CD Digipack con 8 tracks y remixes del equipo de producción.",
            },
            {
                "sku": "V9-LP-008",
                "titulo": "Digital Phantoms",
                "artista": "vamp9",
                "formato": Disco.FORMATO_VINILO,
                "genero": "Electrónica",
                "anio_lanzamiento": 2023,
                "precio_clp": 29990,
                "stock_disponible": 6,
                "es_preventa": False,
                "track_destacado": "Ghost in the Synth",
                "descripcion": "Álbum debut de vamp9 en edición aniversario remasterizada.",
            },
        ]
        discos_map = {}
        for item in discos_data:
            disco, _ = Disco.objects.update_or_create(sku=item["sku"], defaults=item)
            discos_map[disco.sku] = disco

        hoy = timezone.localdate()

        # 4. Reservas de Estudio de ejemplo (varios estados para Dashboard y pruebas)
        if not ReservaSesion.objects.exists():
            reservas_seed = [
                (
                    users_map["cliente_vamp9"],
                    salas_map["SALA-A1"],
                    hoy + timedelta(days=2),
                    "14:00-16:00",
                    ReservaSesion.SERVICIO_GRABACION,
                    3,
                    "Blinding Lights — The Weeknd",
                    ReservaSesion.ESTADO_CONFIRMADA,
                    "Grabación de voces principales con micrófono Neumann.",
                ),
                (
                    users_map["cliente_vamp9"],
                    salas_map["SALA-B2"],
                    hoy + timedelta(days=4),
                    "18:00-20:00",
                    ReservaSesion.SERVICIO_ENSAYO,
                    5,
                    "Instant Crush — Daft Punk",
                    ReservaSesion.ESTADO_PENDIENTE,
                    "Ensayo previo al showcase de diciembre.",
                ),
                (
                    users_map["productor_vamp9"],
                    salas_map["SUITE-M1"],
                    hoy + timedelta(days=1),
                    "11:00-13:00",
                    ReservaSesion.SERVICIO_MEZCLA,
                    2,
                    "After Hours — The Weeknd",
                    ReservaSesion.ESTADO_EN_SESION,
                    "Masterización final para prensaje de vinilo.",
                ),
                (
                    users_map["cliente_vamp9"],
                    salas_map["SALA-A1"],
                    hoy - timedelta(days=3),
                    "16:00-18:00",
                    ReservaSesion.SERVICIO_GRABACION,
                    4,
                    "Nightcall — Kavinsky",
                    ReservaSesion.ESTADO_FINALIZADA,
                    "Sesión cerrada satisfactoriamente, stems exportados.",
                ),
                (
                    users_map["admin_vamp9"],
                    salas_map["STAGE-V9"],
                    hoy + timedelta(days=6),
                    "20:00-22:00",
                    ReservaSesion.SERVICIO_SHOWCASE,
                    25,
                    "Midnight City — M83",
                    ReservaSesion.ESTADO_CONFIRMADA,
                    "Prueba de sonido e iluminación para lanzamiento.",
                ),
                (
                    users_map["cliente_vamp9"],
                    salas_map["SALA-B2"],
                    hoy + timedelta(days=5),
                    "09:00-11:00",
                    ReservaSesion.SERVICIO_ENSAYO,
                    4,
                    "",
                    ReservaSesion.ESTADO_CANCELADA,
                    "Reagendada por el artista.",
                ),
            ]
            for usr, sala, fecha, bloque, serv, asist, ref, est, notas in reservas_seed:
                ReservaSesion.objects.create(
                    usuario=usr,
                    sala=sala,
                    fecha=fecha,
                    bloque_horario=bloque,
                    tipo_servicio=serv,
                    cantidad_asistentes=asist,
                    referencia_musical=ref,
                    estado=est,
                    notas=notas,
                )

        # 5. Pedidos / Reservas de Discos de la discografía de vamp9
        if not PedidoDisco.objects.exists():
            pedidos_seed = [
                (
                    users_map["cliente_vamp9"],
                    discos_map["V9-LP-001"],
                    PedidoDisco.TIPO_COMPRA,
                    1,
                    PedidoDisco.ENTREGA_RETIRO,
                    "",
                    PedidoDisco.ESTADO_CONFIRMADO,
                    "Retiro en estudio el viernes por la tarde.",
                ),
                (
                    users_map["cliente_vamp9"],
                    discos_map["V9-DEL-002"],
                    PedidoDisco.TIPO_RESERVA,
                    1,
                    PedidoDisco.ENTREGA_DESPACHO,
                    "Av. Manso de Velasco 450, Curicó",
                    PedidoDisco.ESTADO_PENDIENTE,
                    "Reserva de preventa con dedicatoria para Sofía.",
                ),
                (
                    users_map["cliente_vamp9"],
                    discos_map["V9-CD-003"],
                    PedidoDisco.TIPO_COMPRA,
                    2,
                    PedidoDisco.ENTREGA_DESPACHO,
                    "Calle Merced 210, Curicó",
                    PedidoDisco.ESTADO_ENTREGADO,
                    "Entregado conforme con comprobante QR.",
                ),
                (
                    users_map["productor_vamp9"],
                    discos_map["V9-PRE-006"],
                    PedidoDisco.TIPO_RESERVA,
                    1,
                    PedidoDisco.ENTREGA_RETIRO,
                    "",
                    PedidoDisco.ESTADO_PREPARACION,
                    "Edición coleccionista separada en bodega.",
                ),
                (
                    users_map["admin_vamp9"],
                    discos_map["V9-CAS-004"],
                    PedidoDisco.TIPO_COMPRA,
                    2,
                    PedidoDisco.ENTREGA_RETIRO,
                    "",
                    PedidoDisco.ESTADO_ENTREGADO,
                    "Copias promocionales de archivo.",
                ),
                (
                    users_map["cliente_vamp9"],
                    discos_map["V9-LP-005"],
                    PedidoDisco.TIPO_COMPRA,
                    1,
                    PedidoDisco.ENTREGA_DESPACHO,
                    "Av. Providencia 1240, Santiago",
                    PedidoDisco.ESTADO_PREPARACION,
                    "Embalaje reforzado para vinilo.",
                ),
                (
                    users_map["cliente_vamp9"],
                    discos_map["V9-CD-007"],
                    PedidoDisco.TIPO_COMPRA,
                    1,
                    PedidoDisco.ENTREGA_RETIRO,
                    "",
                    PedidoDisco.ESTADO_CANCELADO,
                    "Cliente cambió por edición vinilo.",
                ),
            ]
            for usr, disco, tipo_sol, cant, entrega, dir_ent, est, notas in pedidos_seed:
                PedidoDisco.objects.create(
                    usuario=usr,
                    disco=disco,
                    tipo_solicitud=tipo_sol,
                    cantidad=cant,
                    precio_unitario_clp=disco.precio_clp,
                    tipo_entrega=entrega,
                    direccion_entrega=dir_ent,
                    estado=est,
                    notas=notas,
                )

        # 6. Eventos Showcase (Puente con Opción 4 + Open-Meteo clima en vivo)
        ahora = timezone.now()
        eventos_data = [
            {
                "codigo": "EV-CUR-01",
                "titulo": "Lanzamiento Oficial: Midnight Velvet Live",
                "disco_destacado": discos_map["V9-LP-001"],
                "sala": salas_map["STAGE-V9"],
                "fecha_hora": ahora + timedelta(days=7),
                "ciudad": "Curicó",
                "latitud": -34.9828,
                "longitud": -71.2394,
                "aforo_maximo": 80,
                "precio_entrada_clp": 8000,
                "estado": EventoShowcase.ESTADO_PROGRAMADO,
                "descripcion": "Showcase acústico y electrónico + firma de vinilos en vamp9 Live Room.",
            },
            {
                "codigo": "EV-STG-02",
                "titulo": "Listening Party: Nocturne Sessions Vol. II",
                "disco_destacado": discos_map["V9-DEL-002"],
                "sala": salas_map["SUITE-M1"],
                "fecha_hora": ahora + timedelta(days=14),
                "ciudad": "Santiago",
                "latitud": -33.4489,
                "longitud": -70.6693,
                "aforo_maximo": 35,
                "precio_entrada_clp": 12000,
                "estado": EventoShowcase.ESTADO_PROGRAMADO,
                "descripcion": "Escucha exclusiva en alta fidelidad para quienes reservaron la preventa Deluxe.",
            },
            {
                "codigo": "EV-VAL-03",
                "titulo": "vamp9 Analog Night — Sesión Especial",
                "disco_destacado": discos_map["V9-CAS-004"],
                "sala": salas_map["STAGE-V9"],
                "fecha_hora": ahora + timedelta(days=21),
                "ciudad": "Valparaíso",
                "latitud": -33.0472,
                "longitud": -71.6127,
                "aforo_maximo": 60,
                "precio_entrada_clp": 10000,
                "estado": EventoShowcase.ESTADO_PROGRAMADO,
                "descripcion": "Set en vivo con sintetizadores analógicos y venta de ediciones en casete y vinilo.",
            },
        ]
        for ev in eventos_data:
            EventoShowcase.objects.update_or_create(codigo=ev["codigo"], defaults=ev)

        # 7. Historial inicial de auditoría (RF12)
        if not HistorialOperacion.objects.exists():
            HistorialOperacion.objects.bulk_create(
                [
                    HistorialOperacion(
                        usuario=users_map["admin_vamp9"],
                        accion=HistorialOperacion.ACCION_CREAR,
                        entidad="Disco",
                        referencia_id="V9-LP-001",
                        detalle="Publicó 'Midnight Velvet (Edición Vinilo Carmesí)' en la discografía oficial de vamp9.",
                    ),
                    HistorialOperacion(
                        usuario=users_map["cliente_vamp9"],
                        accion=HistorialOperacion.ACCION_CREAR,
                        entidad="PedidoDisco",
                        referencia_id="SEED-01",
                        detalle="Solicitó Reserva / Pre-orden de 'Nocturne Sessions Vol. II (Preventa Exclusiva)'.",
                    ),
                    HistorialOperacion(
                        usuario=users_map["productor_vamp9"],
                        accion=HistorialOperacion.ACCION_ESTADO,
                        entidad="ReservaSesion",
                        referencia_id="SEED-02",
                        detalle="Confirmó sesión de grabación en Estudio A — Crimson Vault.",
                    ),
                    HistorialOperacion(
                        usuario=users_map["admin_vamp9"],
                        accion=HistorialOperacion.ACCION_CREAR,
                        entidad="EventoShowcase",
                        referencia_id="EV-CUR-01",
                        detalle="Programó evento 'Lanzamiento Oficial: Midnight Velvet Live' en Curicó.",
                    ),
                ]
            )

        self.stdout.write(self.style.SUCCESS("Datos de prueba cargados correctamente."))
        self.stdout.write("Usuarios de prueba:")
        self.stdout.write("  - ADMIN:     admin_vamp9     / Vamp9Admin2026!")
        self.stdout.write("  - PRODUCTOR: productor_vamp9 / Vamp9Prod2026!")
        self.stdout.write("  - CLIENTE:   cliente_vamp9   / Vamp9Cliente2026!")
