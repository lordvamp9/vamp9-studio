import uuid
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


def _generar_codigo(prefijo):
    return f"{prefijo}-{uuid.uuid4().hex[:6].upper()}"


class SalaEstudio(models.Model):
    TIPO_GRABACION = "GRABACION"
    TIPO_ENSAYO = "ENSAYO"
    TIPO_MEZCLA = "MEZCLA"
    TIPO_SHOWCASE = "SHOWCASE"

    TIPOS = [
        (TIPO_GRABACION, "Sala de Grabación"),
        (TIPO_ENSAYO, "Sala de Ensayo"),
        (TIPO_MEZCLA, "Suite de Mezcla y Mastering"),
        (TIPO_SHOWCASE, "Escenario Showcase en Vivo"),
    ]

    ESTADO_DISPONIBLE = "DISPONIBLE"
    ESTADO_MANTENIMIENTO = "MANTENIMIENTO"

    ESTADOS = [
        (ESTADO_DISPONIBLE, "Disponible"),
        (ESTADO_MANTENIMIENTO, "En Mantenimiento"),
    ]

    codigo = models.CharField(max_length=20, unique=True, verbose_name="Código")
    nombre = models.CharField(max_length=120, verbose_name="Nombre de la sala")
    tipo = models.CharField(max_length=20, choices=TIPOS, default=TIPO_GRABACION)
    capacidad_personas = models.PositiveIntegerField(
        default=4,
        validators=[MinValueValidator(1), MaxValueValidator(500)],
        verbose_name="Capacidad máxima (personas)",
    )
    equipamiento_destacado = models.CharField(
        max_length=255, verbose_name="Equipamiento destacado"
    )
    tarifa_bloque_clp = models.PositiveIntegerField(
        validators=[MinValueValidator(1000)],
        verbose_name="Tarifa por bloque de 2h (CLP)",
    )
    estado = models.CharField(max_length=20, choices=ESTADOS, default=ESTADO_DISPONIBLE)
    imagen_url = models.URLField(blank=True, verbose_name="URL de imagen (opcional)")
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Sala de Estudio"
        verbose_name_plural = "Salas de Estudio"
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.codigo})"

    def clean(self):
        if self.codigo:
            self.codigo = self.codigo.strip().upper()

    @property
    def esta_disponible(self):
        return self.estado == self.ESTADO_DISPONIBLE


class Disco(models.Model):
    FORMATO_VINILO = "VINILO"
    FORMATO_CD = "CD"
    FORMATO_CASETE = "CASETE"
    FORMATO_DELUXE = "EDICION_DELUXE"

    FORMATOS = [
        (FORMATO_VINILO, "Vinilo LP 180g"),
        (FORMATO_CD, "CD Digipack"),
        (FORMATO_CASETE, "Casete Edición Retro"),
        (FORMATO_DELUXE, "Boxset Edición Deluxe"),
    ]

    sku = models.CharField(max_length=30, unique=True, verbose_name="SKU / Catálogo")
    titulo = models.CharField(max_length=150, verbose_name="Título del disco")
    artista = models.CharField(max_length=100, default="vamp9", verbose_name="Artista")
    formato = models.CharField(max_length=20, choices=FORMATOS, default=FORMATO_VINILO)
    genero = models.CharField(max_length=80, verbose_name="Género musical")
    anio_lanzamiento = models.PositiveIntegerField(
        default=2026,
        validators=[MinValueValidator(1950), MaxValueValidator(2035)],
        verbose_name="Año de lanzamiento",
    )
    precio_clp = models.PositiveIntegerField(
        validators=[MinValueValidator(1000)],
        verbose_name="Precio (CLP)",
    )
    stock_disponible = models.PositiveIntegerField(
        default=10, verbose_name="Stock / Cupos disponibles"
    )
    es_preventa = models.BooleanField(
        default=False,
        verbose_name="Disponible en modalidad Preventa / Reserva",
    )
    portada_url = models.CharField(
        max_length=500, blank=True, verbose_name="URL o ruta de portada"
    )
    preview_audio_url = models.URLField(
        blank=True, verbose_name="URL preview de audio (30s)"
    )
    track_destacado = models.CharField(
        max_length=150, blank=True, verbose_name="Track destacado"
    )
    descripcion = models.TextField(blank=True, verbose_name="Reseña / Tracklist")
    activo = models.BooleanField(default=True, verbose_name="Visible en catálogo")
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Disco (Discografía vamp9)"
        verbose_name_plural = "Discografía vamp9"
        ordering = ["-anio_lanzamiento", "titulo"]

    def __str__(self):
        return f"{self.titulo} — {self.artista} ({self.get_formato_display()})"

    def clean(self):
        if self.sku:
            self.sku = self.sku.strip().upper()
        if self.precio_clp is not None and self.precio_clp < 1000:
            raise ValidationError({"precio_clp": "El precio mínimo debe ser de $1.000 CLP."})


class ReservaSesion(models.Model):
    BLOQUES = [
        ("09:00-11:00", "09:00 a 11:00 hrs"),
        ("11:00-13:00", "11:00 a 13:00 hrs"),
        ("14:00-16:00", "14:00 a 16:00 hrs"),
        ("16:00-18:00", "16:00 a 18:00 hrs"),
        ("18:00-20:00", "18:00 a 20:00 hrs"),
        ("20:00-22:00", "20:00 a 22:00 hrs"),
    ]

    SERVICIO_ENSAYO = "ENSAYO"
    SERVICIO_GRABACION = "GRABACION"
    SERVICIO_MEZCLA = "MEZCLA_MASTER"
    SERVICIO_SHOWCASE = "SHOWCASE_VIP"

    SERVICIOS = [
        (SERVICIO_ENSAYO, "Ensayo de banda (Tarifa base)"),
        (SERVICIO_GRABACION, "Grabación con ingeniero (+$10.000)"),
        (SERVICIO_MEZCLA, "Mezcla y Mastering (+$15.000)"),
        (SERVICIO_SHOWCASE, "Sesión Showcase / Live (+$20.000)"),
    ]

    RECARGO_SERVICIO = {
        SERVICIO_ENSAYO: 0,
        SERVICIO_GRABACION: 10000,
        SERVICIO_MEZCLA: 15000,
        SERVICIO_SHOWCASE: 20000,
    }

    ESTADO_PENDIENTE = "PENDIENTE"
    ESTADO_CONFIRMADA = "CONFIRMADA"
    ESTADO_EN_SESION = "EN_SESION"
    ESTADO_FINALIZADA = "FINALIZADA"
    ESTADO_CANCELADA = "CANCELADA"

    ESTADOS = [
        (ESTADO_PENDIENTE, "Pendiente"),
        (ESTADO_CONFIRMADA, "Confirmada"),
        (ESTADO_EN_SESION, "En Sesión"),
        (ESTADO_FINALIZADA, "Finalizada"),
        (ESTADO_CANCELADA, "Cancelada"),
    ]

    TRANSICIONES_VALIDAS = {
        ESTADO_PENDIENTE: [ESTADO_CONFIRMADA, ESTADO_CANCELADA],
        ESTADO_CONFIRMADA: [ESTADO_EN_SESION, ESTADO_CANCELADA],
        ESTADO_EN_SESION: [ESTADO_FINALIZADA],
        ESTADO_FINALIZADA: [],
        ESTADO_CANCELADA: [],
    }

    codigo_reserva = models.CharField(max_length=25, unique=True, editable=False)
    usuario = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="reservas_estudio"
    )
    sala = models.ForeignKey(
        SalaEstudio, on_delete=models.PROTECT, related_name="reservas"
    )
    fecha = models.DateField(verbose_name="Fecha de la sesión")
    bloque_horario = models.CharField(
        max_length=20, choices=BLOQUES, verbose_name="Bloque horario"
    )
    tipo_servicio = models.CharField(
        max_length=20, choices=SERVICIOS, default=SERVICIO_GRABACION, verbose_name="Servicio"
    )
    cantidad_asistentes = models.PositiveIntegerField(
        default=2,
        validators=[MinValueValidator(1)],
        verbose_name="Cantidad de asistentes",
    )
    referencia_musical = models.CharField(
        max_length=180,
        blank=True,
        verbose_name="Canción de referencia sonora (iTunes API)",
    )
    referencia_preview_url = models.URLField(blank=True)
    referencia_portada_url = models.URLField(blank=True)
    total_clp = models.PositiveIntegerField(default=0, verbose_name="Total estimado (CLP)")
    estado = models.CharField(max_length=20, choices=ESTADOS, default=ESTADO_PENDIENTE)
    notas = models.TextField(blank=True, verbose_name="Notas técnicas / requerimientos")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Reserva de Estudio"
        verbose_name_plural = "Reservas de Estudio"
        ordering = ["-fecha", "bloque_horario"]

    def __str__(self):
        return f"{self.codigo_reserva} — {self.sala.nombre} ({self.fecha} {self.bloque_horario})"

    def calcular_total(self):
        base = self.sala.tarifa_bloque_clp if self.sala_id else 0
        return base + self.RECARGO_SERVICIO.get(self.tipo_servicio, 0)

    def clean(self):
        errores = {}
        hoy = timezone.localdate()

        # Regla de negocio 1: No reservar en fechas pasadas (para reservas activas/nuevas)
        if self.fecha and self.fecha < hoy and self.estado not in (
            self.ESTADO_FINALIZADA,
            self.ESTADO_CANCELADA,
        ):
            if not self.pk:
                errores["fecha"] = "No se pueden agendar sesiones en fechas pasadas."

        if self.sala_id:
            # Regla de negocio 2: No reservar en salas en mantenimiento
            if (
                self.sala.estado == SalaEstudio.ESTADO_MANTENIMIENTO
                and self.estado not in (self.ESTADO_FINALIZADA, self.ESTADO_CANCELADA)
            ):
                errores["sala"] = (
                    f"La sala '{self.sala.nombre}' se encuentra en mantenimiento y no acepta reservas."
                )

            # Regla de negocio 3: No superar la capacidad máxima de la sala
            if (
                self.cantidad_asistentes
                and self.cantidad_asistentes > self.sala.capacidad_personas
            ):
                errores["cantidad_asistentes"] = (
                    f"La sala admite un máximo de {self.sala.capacidad_personas} personas."
                )

            # Regla de negocio 4: Evitar solapamiento en la misma sala, fecha y bloque horario
            if self.fecha and self.bloque_horario and self.estado != self.ESTADO_CANCELADA:
                conflicto = ReservaSesion.objects.filter(
                    sala=self.sala,
                    fecha=self.fecha,
                    bloque_horario=self.bloque_horario,
                ).exclude(estado=self.ESTADO_CANCELADA)
                if self.pk:
                    conflicto = conflicto.exclude(pk=self.pk)
                if conflicto.exists():
                    errores["bloque_horario"] = (
                        f"Horario ocupado: '{self.sala.nombre}' ya tiene una reserva activa "
                        f"el {self.fecha.strftime('%d/%m/%Y')} en el bloque {self.bloque_horario}."
                    )

        if errores:
            raise ValidationError(errores)

    def save(self, *args, **kwargs):
        if not self.codigo_reserva:
            self.codigo_reserva = _generar_codigo("V9-RES")
        if self.sala_id:
            self.total_clp = self.calcular_total()
        super().save(*args, **kwargs)

    @property
    def es_editable(self):
        return self.estado not in (self.ESTADO_FINALIZADA, self.ESTADO_CANCELADA)

    @property
    def siguientes_estados(self):
        return [
            (code, dict(self.ESTADOS)[code])
            for code in self.TRANSICIONES_VALIDAS.get(self.estado, [])
        ]

    @property
    def badge_class(self):
        return {
            self.ESTADO_PENDIENTE: "bg-warning text-dark",
            self.ESTADO_CONFIRMADA: "bg-info text-dark",
            self.ESTADO_EN_SESION: "bg-primary",
            self.ESTADO_FINALIZADA: "bg-success",
            self.ESTADO_CANCELADA: "bg-secondary",
        }.get(self.estado, "bg-secondary")


class PedidoDisco(models.Model):
    TIPO_COMPRA = "COMPRA"
    TIPO_RESERVA = "RESERVA_PREVENTA"

    TIPOS_SOLICITUD = [
        (TIPO_COMPRA, "Compra directa"),
        (TIPO_RESERVA, "Reserva / Pre-orden"),
    ]

    ENTREGA_RETIRO = "RETIRO_ESTUDIO"
    ENTREGA_DESPACHO = "DESPACHO_DOMICILIO"

    ENTREGAS = [
        (ENTREGA_RETIRO, "Retiro en vamp9 Studio"),
        (ENTREGA_DESPACHO, "Despacho a domicilio"),
    ]

    ESTADO_PENDIENTE = "PENDIENTE"
    ESTADO_CONFIRMADO = "CONFIRMADO"
    ESTADO_PREPARACION = "EN_PREPARACION"
    ESTADO_ENTREGADO = "ENTREGADO"
    ESTADO_CANCELADO = "CANCELADO"

    ESTADOS = [
        (ESTADO_PENDIENTE, "Pendiente"),
        (ESTADO_CONFIRMADO, "Confirmado"),
        (ESTADO_PREPARACION, "En Preparación"),
        (ESTADO_ENTREGADO, "Entregado"),
        (ESTADO_CANCELADO, "Cancelado"),
    ]

    TRANSICIONES_VALIDAS = {
        ESTADO_PENDIENTE: [ESTADO_CONFIRMADO, ESTADO_CANCELADO],
        ESTADO_CONFIRMADO: [ESTADO_PREPARACION, ESTADO_CANCELADO],
        ESTADO_PREPARACION: [ESTADO_ENTREGADO, ESTADO_CANCELADO],
        ESTADO_ENTREGADO: [],
        ESTADO_CANCELADO: [],
    }

    codigo_pedido = models.CharField(max_length=25, unique=True, editable=False)
    usuario = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="pedidos_discos"
    )
    disco = models.ForeignKey(Disco, on_delete=models.PROTECT, related_name="pedidos")
    tipo_solicitud = models.CharField(
        max_length=20,
        choices=TIPOS_SOLICITUD,
        default=TIPO_COMPRA,
        verbose_name="Modalidad",
    )
    cantidad = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Cantidad (máx. 5)",
    )
    precio_unitario_clp = models.PositiveIntegerField(default=0)
    total_clp = models.PositiveIntegerField(default=0)
    tipo_entrega = models.CharField(
        max_length=25,
        choices=ENTREGAS,
        default=ENTREGA_RETIRO,
        verbose_name="Forma de entrega",
    )
    direccion_entrega = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Dirección de despacho",
    )
    estado = models.CharField(max_length=20, choices=ESTADOS, default=ESTADO_PENDIENTE)
    notas = models.TextField(blank=True, verbose_name="Dedicatoria / Notas del pedido")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Pedido / Reserva de Disco"
        verbose_name_plural = "Pedidos y Reservas de Discos"
        ordering = ["-creado_en"]

    def __str__(self):
        return f"{self.codigo_pedido} — {self.disco.titulo} x{self.cantidad}"

    def clean(self):
        errores = {}
        if self.tipo_entrega == self.ENTREGA_DESPACHO and not self.direccion_entrega.strip():
            errores["direccion_entrega"] = (
                "Debes indicar una dirección cuando seleccionas despacho a domicilio."
            )

        if self.disco_id:
            if not self.disco.activo and not self.pk:
                errores["disco"] = "Este disco no se encuentra disponible en el catálogo."

            # Regla de negocio: coherencia entre Preventa y Compra directa
            if self.tipo_solicitud == self.TIPO_COMPRA and self.disco.es_preventa:
                errores["tipo_solicitud"] = (
                    f"'{self.disco.titulo}' está en preventa; selecciona 'Reserva / Pre-orden'."
                )

            if not self.pk and self.cantidad and self.cantidad > self.disco.stock_disponible:
                errores["cantidad"] = (
                    f"Stock insuficiente: solo quedan {self.disco.stock_disponible} unidad(es) "
                    f"disponibles de '{self.disco.titulo}'."
                )

        if errores:
            raise ValidationError(errores)

    def save(self, *args, **kwargs):
        if not self.codigo_pedido:
            self.codigo_pedido = _generar_codigo("V9-DSC")
        if self.disco_id and not self.precio_unitario_clp:
            self.precio_unitario_clp = self.disco.precio_clp
        self.total_clp = self.precio_unitario_clp * self.cantidad
        super().save(*args, **kwargs)

    @property
    def es_editable(self):
        return self.estado not in (self.ESTADO_ENTREGADO, self.ESTADO_CANCELADO)

    @property
    def siguientes_estados(self):
        return [
            (code, dict(self.ESTADOS)[code])
            for code in self.TRANSICIONES_VALIDAS.get(self.estado, [])
        ]

    @property
    def badge_class(self):
        return {
            self.ESTADO_PENDIENTE: "bg-warning text-dark",
            self.ESTADO_CONFIRMADO: "bg-info text-dark",
            self.ESTADO_PREPARACION: "bg-primary",
            self.ESTADO_ENTREGADO: "bg-success",
            self.ESTADO_CANCELADO: "bg-secondary",
        }.get(self.estado, "bg-secondary")


class EventoShowcase(models.Model):
    ESTADO_PROGRAMADO = "PROGRAMADO"
    ESTADO_EN_CURSO = "EN_CURSO"
    ESTADO_FINALIZADO = "FINALIZADO"
    ESTADO_CANCELADO = "CANCELADO"

    ESTADOS = [
        (ESTADO_PROGRAMADO, "Programado"),
        (ESTADO_EN_CURSO, "En Curso"),
        (ESTADO_FINALIZADO, "Finalizado"),
        (ESTADO_CANCELADO, "Cancelado"),
    ]

    codigo = models.CharField(max_length=20, unique=True, verbose_name="Código")
    titulo = models.CharField(max_length=160, verbose_name="Título del evento / showcase")
    disco_destacado = models.ForeignKey(
        Disco,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="eventos",
        verbose_name="Disco presentado",
    )
    sala = models.ForeignKey(
        SalaEstudio,
        on_delete=models.PROTECT,
        related_name="eventos",
        verbose_name="Sala / Escenario",
    )
    fecha_hora = models.DateTimeField(verbose_name="Fecha y hora")
    ciudad = models.CharField(max_length=80, default="Curicó")
    latitud = models.FloatField(default=-34.9828)
    longitud = models.FloatField(default=-71.2394)
    aforo_maximo = models.PositiveIntegerField(
        default=40,
        validators=[MinValueValidator(5), MaxValueValidator(2000)],
        verbose_name="Aforo máximo",
    )
    precio_entrada_clp = models.PositiveIntegerField(
        default=5000, verbose_name="Entrada general (CLP)"
    )
    estado = models.CharField(max_length=20, choices=ESTADOS, default=ESTADO_PROGRAMADO)
    descripcion = models.TextField(blank=True, verbose_name="Detalle del evento")
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Evento Showcase"
        verbose_name_plural = "Eventos Showcase"
        ordering = ["fecha_hora"]

    def __str__(self):
        return f"{self.titulo} ({self.ciudad})"

    def clean(self):
        if self.codigo:
            self.codigo = self.codigo.strip().upper()


class HistorialOperacion(models.Model):
    ACCION_CREAR = "CREAR"
    ACCION_EDITAR = "EDITAR"
    ACCION_ELIMINAR = "ELIMINAR"
    ACCION_ESTADO = "CAMBIO_ESTADO"
    ACCION_API = "API_POST"

    ACCIONES = [
        (ACCION_CREAR, "Creación"),
        (ACCION_EDITAR, "Modificación"),
        (ACCION_ELIMINAR, "Eliminación"),
        (ACCION_ESTADO, "Cambio de Estado"),
        (ACCION_API, "Registro vía API REST"),
    ]

    usuario = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="operaciones"
    )
    accion = models.CharField(max_length=20, choices=ACCIONES)
    entidad = models.CharField(max_length=60)
    referencia_id = models.CharField(max_length=50, blank=True)
    detalle = models.TextField()
    fecha_hora = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Historial de Operación"
        verbose_name_plural = "Historial de Operaciones"
        ordering = ["-fecha_hora"]

    def __str__(self):
        autor = self.usuario.username if self.usuario else "API/Sistema"
        return f"[{self.fecha_hora:%d/%m/%Y %H:%M}] {autor} - {self.accion} {self.entidad}"

    @property
    def badge_class(self):
        return {
            self.ACCION_CREAR: "bg-success",
            self.ACCION_EDITAR: "bg-info text-dark",
            self.ACCION_ELIMINAR: "bg-danger",
            self.ACCION_ESTADO: "bg-warning text-dark",
            self.ACCION_API: "bg-primary",
        }.get(self.accion, "bg-secondary")
