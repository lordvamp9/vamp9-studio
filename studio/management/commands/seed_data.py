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
                "Matias",
                "Aravena",
                "productor@vamp9.cl",
                PerfilUsuario.ROL_PRODUCTOR,
                "Matias Aravena / Productor",
                True,
                False,
            ),
            (
                "cliente_vamp9",
                "Vamp9Cliente2026!",
                "Pia",
                "Duran",
                "cliente@vamp9.cl",
                PerfilUsuario.ROL_CLIENTE,
                "Pia Duran",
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
            else:
                if user.first_name != fn or user.last_name != ln:
                    user.first_name = fn
                    user.last_name = ln
                    user.save(update_fields=["first_name", "last_name"])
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

        # 3. Discografía oficial de vamp9 (2 exclusivos propios) + Catálogo Curado (6 álbumes reales)
        discos_data = [
            {
                "sku": "V9-LP-001",
                "titulo": "Four lesson",
                "artista": "vamp9",
                "formato": Disco.FORMATO_VINILO,
                "genero": "Dark Synth / Experimental",
                "anio_lanzamiento": 2026,
                "precio_clp": 34990,
                "stock_disponible": 18,
                "es_preventa": False,
                "portada_url": "/static/img/covers/four-lesson.webp",
                "preview_audio_url": "",
                "track_destacado": "Lesson IV (Original Mix)",
                "descripcion": "Lanzamiento exclusivo original de vamp9 en vinilo LP 180g con arte oficial de colección.",
            },
            {
                "sku": "V9-DEL-002",
                "titulo": "tehom",
                "artista": "vamp9",
                "formato": Disco.FORMATO_DELUXE,
                "genero": "Dark Ambient / Electronic",
                "anio_lanzamiento": 2026,
                "precio_clp": 54990,
                "stock_disponible": 12,
                "es_preventa": True,
                "portada_url": "/static/img/covers/tehom.webp",
                "preview_audio_url": "",
                "track_destacado": "Abyssal Prelude",
                "descripcion": "Edición Deluxe exclusiva de vamp9 en modalidad Preventa / Reserva: boxset numerado, arte oficial y libreto firmado.",
            },
            {
                "sku": "V9-CD-003",
                "titulo": "loveless",
                "artista": "my bloody valentine",
                "formato": Disco.FORMATO_VINILO,
                "genero": "Shoegaze / Alternative",
                "anio_lanzamiento": 1991,
                "precio_clp": 36990,
                "stock_disponible": 14,
                "es_preventa": False,
                "portada_url": "https://is1-ssl.mzstatic.com/image/thumb/Music221/v4/4c/e1/51/4ce15131-7ac5-daf5-bf62-0202f27d691d/887830015998.png/600x600bb.jpg",
                "preview_audio_url": "https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview211/v4/cb/67/63/cb67632b-5adc-5c1e-6185-2522001b3bbb/mzaf_10054848248885518951.plus.aac.p.m4a",
                "track_destacado": "when you sleep",
                "descripcion": "Obra maestra del shoegaze de my bloody valentine en vinilo remasterizado analógico.",
            },
            {
                "sku": "V9-CAS-004",
                "titulo": "Silent Hill 2 (Original Soundtrack)",
                "artista": "Akira Yamaoka",
                "formato": Disco.FORMATO_VINILO,
                "genero": "Soundtrack / Dark Ambient",
                "anio_lanzamiento": 2001,
                "precio_clp": 42990,
                "stock_disponible": 10,
                "es_preventa": False,
                "portada_url": "https://is1-ssl.mzstatic.com/image/thumb/Music115/v4/50/33/a8/5033a864-661b-5ad8-2a2c-246a4c10a1c9/mzi.footaats.jpg/600x600bb.jpg",
                "preview_audio_url": "https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview211/v4/d3/86/38/d3863827-dfe1-cc43-240d-b6dbf37bcefe/mzaf_8050517728315376649.plus.aac.p.m4a",
                "track_destacado": "Theme of Laura",
                "descripcion": "Banda sonora de culto compuesta por Akira Yamaoka: atmósferas industriales, trip-hop y melancolía.",
            },
            {
                "sku": "V9-LP-005",
                "titulo": "gnb",
                "artista": "Goreshit",
                "formato": Disco.FORMATO_CASETE,
                "genero": "Breakcore / Electronic",
                "anio_lanzamiento": 2011,
                "precio_clp": 18990,
                "stock_disponible": 9,
                "es_preventa": False,
                "portada_url": "https://cdn-images.dzcdn.net/images/cover/e8114759d2d7ce2dfe36d1415bdf7473/1000x1000-000000-80-0-0.jpg",
                "preview_audio_url": "https://vamp9-studio.vercel.app/api/externa/deezer-track/810382142/",
                "track_destacado": "Fine Night",
                "descripcion": "Clásico underground de breakcore y drum & bass melódico de Goreshit en edición física especial.",
            },
            {
                "sku": "V9-PRE-006",
                "titulo": "Crystal Castles",
                "artista": "Crystal Castles",
                "formato": Disco.FORMATO_VINILO,
                "genero": "Electronic / Electroclash",
                "anio_lanzamiento": 2008,
                "precio_clp": 38990,
                "stock_disponible": 8,
                "es_preventa": True,
                "portada_url": "https://is1-ssl.mzstatic.com/image/thumb/Music221/v4/0c/81/ee/0c81ee06-cab6-07ee-e925-a35c6027ad5a/2964.jpg/600x600bb.jpg",
                "preview_audio_url": "https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview211/v4/17/4d/ef/174defdc-b332-b5b5-6d6f-4ce40c496aca/mzaf_8171272525185567998.plus.aac.p.m4a",
                "track_destacado": "Crimewave",
                "descripcion": "Reedición limitada en Preventa del álbum debut homónimo de Crystal Castles (LP 180g).",
            },
            {
                "sku": "V9-CD-007",
                "titulo": "Visions",
                "artista": "Grimes",
                "formato": Disco.FORMATO_CD,
                "genero": "Synth-Pop / Electronic",
                "anio_lanzamiento": 2012,
                "precio_clp": 19990,
                "stock_disponible": 16,
                "es_preventa": False,
                "portada_url": "https://is1-ssl.mzstatic.com/image/thumb/Music116/v4/5e/07/53/5e0753c1-f3fb-e464-908f-8efc0a249b9b/652637320886.png/600x600bb.jpg",
                "preview_audio_url": "https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview211/v4/c4/c3/ef/c4c3ef1f-532d-d5db-21df-8ac5af81a993/mzaf_11908992876567282921.plus.aac.p.m4a",
                "track_destacado": "Genesis",
                "descripcion": "Tercer álbum de estudio de Grimes, referente del synth-pop etéreo y la producción DIY.",
            },
            {
                "sku": "V9-LP-008",
                "titulo": "In Rainbows",
                "artista": "Radiohead",
                "formato": Disco.FORMATO_VINILO,
                "genero": "Alternative / Art Rock",
                "anio_lanzamiento": 2007,
                "precio_clp": 34990,
                "stock_disponible": 11,
                "es_preventa": False,
                "portada_url": "https://is1-ssl.mzstatic.com/image/thumb/Music126/v4/dd/50/c7/dd50c790-99ac-d3d0-5ab8-e3891fb8fd52/634904032463.png/600x600bb.jpg",
                "preview_audio_url": "https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview221/v4/d9/84/2b/d9842b3d-350e-3c36-3681-df31588ab202/mzaf_1179366535087719219.plus.aac.p.m4a",
                "track_destacado": "Reckoner",
                "descripcion": "Séptimo álbum de Radiohead en vinilo audiófilo: producción orgánica, polirritmias y arreglos de cuerdas.",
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
                    "Reserva de preventa con dedicatoria para Pia.",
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
                "titulo": "Lanzamiento Oficial: Four lesson Live",
                "disco_destacado": discos_map["V9-LP-001"],
                "sala": salas_map["STAGE-V9"],
                "fecha_hora": ahora + timedelta(days=7),
                "ciudad": "Rauco",
                "latitud": -34.9261,
                "longitud": -71.3172,
                "aforo_maximo": 80,
                "precio_entrada_clp": 8000,
                "estado": EventoShowcase.ESTADO_PROGRAMADO,
                "descripcion": "Showcase oficial del álbum 'Four lesson' de vamp9 + firma de vinilos en Rauco.",
            },
            {
                "codigo": "EV-STG-02",
                "titulo": "Listening Party: tehom (Preventa Deluxe)",
                "disco_destacado": discos_map["V9-DEL-002"],
                "sala": salas_map["SUITE-M1"],
                "fecha_hora": ahora + timedelta(days=14),
                "ciudad": "Curicó",
                "latitud": -34.9828,
                "longitud": -71.2394,
                "aforo_maximo": 35,
                "precio_entrada_clp": 12000,
                "estado": EventoShowcase.ESTADO_PROGRAMADO,
                "descripcion": "Escucha exclusiva en alta fidelidad de 'tehom' en Curicó para quienes reservaron la edición Deluxe.",
            },
            {
                "codigo": "EV-VAL-03",
                "titulo": "vamp9 Vinyl Night: Shoegaze & Dark Ambient",
                "disco_destacado": discos_map["V9-CD-003"],
                "sala": salas_map["STAGE-V9"],
                "fecha_hora": ahora + timedelta(days=21),
                "ciudad": "Tel Aviv",
                "latitud": 32.0853,
                "longitud": 34.7818,
                "aforo_maximo": 60,
                "precio_entrada_clp": 10000,
                "estado": EventoShowcase.ESTADO_PROGRAMADO,
                "descripcion": "Sesión internacional en Tel Aviv dedicada a loveless, Silent Hill 2 y electrónica underground.",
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
                        detalle="Publicó 'Four lesson' en la discografía exclusiva de vamp9.",
                    ),
                    HistorialOperacion(
                        usuario=users_map["cliente_vamp9"],
                        accion=HistorialOperacion.ACCION_CREAR,
                        entidad="PedidoDisco",
                        referencia_id="SEED-01",
                        detalle="Solicitó Reserva / Pre-orden de 'tehom' (Edición Deluxe vamp9).",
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
                        detalle="Programó evento 'Lanzamiento Oficial: Four lesson Live' en Curicó.",
                    ),
                ]
            )

        self.stdout.write(self.style.SUCCESS("Datos de prueba cargados correctamente."))
        self.stdout.write("Usuarios de prueba:")
        self.stdout.write("  - ADMIN:     admin_vamp9     / Vamp9Admin2026!")
        self.stdout.write("  - PRODUCTOR: productor_vamp9 / Vamp9Prod2026!")
        self.stdout.write("  - CLIENTE:   cliente_vamp9   / Vamp9Cliente2026!")
