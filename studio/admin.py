from django.contrib import admin
from .models import (
    Disco,
    EventoShowcase,
    HistorialOperacion,
    PedidoDisco,
    ReservaSesion,
    SalaEstudio,
)


@admin.register(SalaEstudio)
class SalaEstudioAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "tipo", "capacidad_personas", "tarifa_bloque_clp", "estado")
    list_filter = ("tipo", "estado")
    search_fields = ("codigo", "nombre", "equipamiento_destacado")


@admin.register(Disco)
class DiscoAdmin(admin.ModelAdmin):
    list_display = ("sku", "titulo", "artista", "formato", "precio_clp", "stock_disponible", "es_preventa", "activo")
    list_filter = ("formato", "genero", "es_preventa", "activo")
    search_fields = ("sku", "titulo", "artista", "genero")


@admin.register(ReservaSesion)
class ReservaSesionAdmin(admin.ModelAdmin):
    list_display = ("codigo_reserva", "usuario", "sala", "fecha", "bloque_horario", "estado", "total_clp")
    list_filter = ("estado", "sala", "tipo_servicio")
    search_fields = ("codigo_reserva", "usuario__username", "sala__nombre", "referencia_musical")


@admin.register(PedidoDisco)
class PedidoDiscoAdmin(admin.ModelAdmin):
    list_display = ("codigo_pedido", "usuario", "disco", "tipo_solicitud", "cantidad", "total_clp", "estado", "creado_en")
    list_filter = ("estado", "tipo_solicitud", "tipo_entrega")
    search_fields = ("codigo_pedido", "usuario__username", "disco__titulo")


@admin.register(EventoShowcase)
class EventoShowcaseAdmin(admin.ModelAdmin):
    list_display = ("codigo", "titulo", "sala", "ciudad", "fecha_hora", "aforo_maximo", "estado")
    list_filter = ("estado", "ciudad")
    search_fields = ("codigo", "titulo", "ciudad")


@admin.register(HistorialOperacion)
class HistorialOperacionAdmin(admin.ModelAdmin):
    list_display = ("fecha_hora", "usuario", "accion", "entidad", "referencia_id")
    list_filter = ("accion", "entidad")
    search_fields = ("detalle", "referencia_id", "usuario__username")
