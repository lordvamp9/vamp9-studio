from django.http import HttpResponseNotFound, HttpResponseRedirect
from rest_framework import generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from studio.models import Disco, EventoShowcase, PedidoDisco, ReservaSesion, SalaEstudio
from studio.services import (
    buscar_itunes,
    obtener_indicadores_chile,
    obtener_preview_deezer_track,
)
from .serializers import (
    DiscoSerializer,
    EventoShowcaseSerializer,
    PedidoDiscoSerializer,
    ReservaSesionSerializer,
    SalaEstudioSerializer,
)


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def api_root_view(request):
    base = request.build_absolute_uri("/api/")
    return Response(
        {
            "proyecto": "vamp9 Studio & Discografía — API RESTful (DRF)",
            "version": "1.0",
            "endpoints_propios": {
                "discos_get_post": f"{base}discos/",
                "salas_get_post": f"{base}salas/",
                "pedidos_discos_get_post": f"{base}pedidos/",
                "reservas_estudio_get_post": f"{base}reservas/",
                "eventos_showcase_get": f"{base}eventos/",
            },
            "endpoints_apis_externas_rf15": {
                "itunes_search": f"{base}externa/itunes/?q=daft+punk",
                "deezer_preview": f"{base}externa/deezer-track/810382142/",
                "indicadores_chile": f"{base}externa/indicadores/",
            },
        }
    )


class DiscoListCreateAPIView(generics.ListCreateAPIView):
    queryset = Disco.objects.all().order_by("-anio_lanzamiento", "titulo")
    serializer_class = DiscoSerializer
    permission_classes = [permissions.AllowAny]


class SalaEstudioListCreateAPIView(generics.ListCreateAPIView):
    queryset = SalaEstudio.objects.all().order_by("nombre")
    serializer_class = SalaEstudioSerializer
    permission_classes = [permissions.AllowAny]


class PedidoDiscoListCreateAPIView(generics.ListCreateAPIView):
    queryset = PedidoDisco.objects.select_related("disco", "usuario").order_by("-creado_en")
    serializer_class = PedidoDiscoSerializer
    permission_classes = [permissions.AllowAny]


class ReservaSesionListCreateAPIView(generics.ListCreateAPIView):
    queryset = ReservaSesion.objects.select_related("sala", "usuario").order_by("-fecha", "bloque_horario")
    serializer_class = ReservaSesionSerializer
    permission_classes = [permissions.AllowAny]


class EventoShowcaseListAPIView(generics.ListAPIView):
    queryset = EventoShowcase.objects.select_related("sala", "disco_destacado").order_by("fecha_hora")
    serializer_class = EventoShowcaseSerializer
    permission_classes = [permissions.AllowAny]


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def itunes_search_proxy_view(request):
    q = request.GET.get("q", "").strip()
    limite = request.GET.get("limit", 6)
    return Response(buscar_itunes(q, limite=limite))


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def indicadores_chile_proxy_view(request):
    return Response(obtener_indicadores_chile())


def deezer_track_preview_redirect_view(request, track_id):
    """Redirige a una URL fresca de preview MP3 (30s) de Deezer sin que expire el token."""
    url = obtener_preview_deezer_track(track_id)
    if not url:
        return HttpResponseNotFound("Preview de audio no disponible temporalmente.")
    return HttpResponseRedirect(url)

