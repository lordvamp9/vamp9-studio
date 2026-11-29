from django.contrib.auth.models import User
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from studio.models import Disco, EventoShowcase, PedidoDisco, ReservaSesion, SalaEstudio
from studio.services import crear_pedido_disco, crear_reserva_estudio, registrar_historial


def _usuario_api_por_defecto(request):
    if request and request.user and request.user.is_authenticated:
        return request.user
    return (
        User.objects.filter(username="cliente_vamp9").first()
        or User.objects.order_by("id").first()
    )


class DiscoSerializer(serializers.ModelSerializer):
    formato_display = serializers.CharField(source="get_formato_display", read_only=True)

    class Meta:
        model = Disco
        fields = [
            "id",
            "sku",
            "titulo",
            "artista",
            "formato",
            "formato_display",
            "genero",
            "anio_lanzamiento",
            "precio_clp",
            "stock_disponible",
            "es_preventa",
            "track_destacado",
            "portada_url",
            "preview_audio_url",
            "descripcion",
            "activo",
            "creado_en",
        ]
        read_only_fields = ["id", "creado_en"]

    def create(self, validated_data):
        disco = Disco.objects.create(**validated_data)
        request = self.context.get("request")
        usuario = request.user if (request and request.user.is_authenticated) else None
        registrar_historial(
            usuario,
            "API_POST",
            "Disco",
            disco.sku,
            f"Registró disco '{disco.titulo}' ({disco.sku}) vía API REST.",
        )
        return disco


class SalaEstudioSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source="get_tipo_display", read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)

    class Meta:
        model = SalaEstudio
        fields = [
            "id",
            "codigo",
            "nombre",
            "tipo",
            "tipo_display",
            "capacidad_personas",
            "equipamiento_destacado",
            "tarifa_bloque_clp",
            "estado",
            "estado_display",
            "descripcion",
            "creado_en",
        ]
        read_only_fields = ["id", "creado_en"]

    def create(self, validated_data):
        sala = SalaEstudio.objects.create(**validated_data)
        request = self.context.get("request")
        usuario = request.user if (request and request.user.is_authenticated) else None
        registrar_historial(
            usuario,
            "API_POST",
            "SalaEstudio",
            sala.codigo,
            f"Registró sala '{sala.nombre}' ({sala.codigo}) vía API REST.",
        )
        return sala


class PedidoDiscoSerializer(serializers.ModelSerializer):
    disco_titulo = serializers.CharField(source="disco.titulo", read_only=True)
    usuario_username = serializers.CharField(source="usuario.username", read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)
    tipo_solicitud_display = serializers.CharField(source="get_tipo_solicitud_display", read_only=True)

    class Meta:
        model = PedidoDisco
        fields = [
            "id",
            "codigo_pedido",
            "usuario_username",
            "disco",
            "disco_titulo",
            "tipo_solicitud",
            "tipo_solicitud_display",
            "cantidad",
            "precio_unitario_clp",
            "total_clp",
            "tipo_entrega",
            "direccion_entrega",
            "estado",
            "estado_display",
            "notas",
            "creado_en",
        ]
        read_only_fields = [
            "id",
            "codigo_pedido",
            "usuario_username",
            "precio_unitario_clp",
            "total_clp",
            "estado",
            "creado_en",
        ]

    def create(self, validated_data):
        request = self.context.get("request")
        usuario = _usuario_api_por_defecto(request)
        if not usuario:
            raise serializers.ValidationError("No hay usuarios registrados en el sistema para asociar el pedido.")
        pedido = PedidoDisco(**validated_data)
        try:
            return crear_pedido_disco(pedido, usuario, via_api=True)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                exc.message_dict if hasattr(exc, "message_dict") else exc.messages
            )


class ReservaSesionSerializer(serializers.ModelSerializer):
    sala_nombre = serializers.CharField(source="sala.nombre", read_only=True)
    usuario_username = serializers.CharField(source="usuario.username", read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)

    class Meta:
        model = ReservaSesion
        fields = [
            "id",
            "codigo_reserva",
            "usuario_username",
            "sala",
            "sala_nombre",
            "fecha",
            "bloque_horario",
            "tipo_servicio",
            "cantidad_asistentes",
            "referencia_musical",
            "total_clp",
            "estado",
            "estado_display",
            "notas",
            "creado_en",
        ]
        read_only_fields = [
            "id",
            "codigo_reserva",
            "usuario_username",
            "total_clp",
            "estado",
            "creado_en",
        ]

    def create(self, validated_data):
        request = self.context.get("request")
        usuario = _usuario_api_por_defecto(request)
        if not usuario:
            raise serializers.ValidationError("No hay usuarios registrados en el sistema para asociar la reserva.")
        reserva = ReservaSesion(**validated_data)
        try:
            return crear_reserva_estudio(reserva, usuario, via_api=True)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                exc.message_dict if hasattr(exc, "message_dict") else exc.messages
            )


class EventoShowcaseSerializer(serializers.ModelSerializer):
    sala_nombre = serializers.CharField(source="sala.nombre", read_only=True)
    disco_titulo = serializers.CharField(source="disco_destacado.titulo", read_only=True)

    class Meta:
        model = EventoShowcase
        fields = [
            "id",
            "codigo",
            "titulo",
            "disco_destacado",
            "disco_titulo",
            "sala",
            "sala_nombre",
            "fecha_hora",
            "ciudad",
            "aforo_maximo",
            "precio_entrada_clp",
            "estado",
        ]
