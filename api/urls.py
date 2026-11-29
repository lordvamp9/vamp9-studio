from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token
from . import views

app_name = "api"

urlpatterns = [
    path("", views.api_root_view, name="root"),
    path("discos/", views.DiscoListCreateAPIView.as_view(), name="discos"),
    path("salas/", views.SalaEstudioListCreateAPIView.as_view(), name="salas"),
    path("pedidos/", views.PedidoDiscoListCreateAPIView.as_view(), name="pedidos"),
    path("reservas/", views.ReservaSesionListCreateAPIView.as_view(), name="reservas"),
    path("eventos/", views.EventoShowcaseListAPIView.as_view(), name="eventos"),
    path("token/", obtain_auth_token, name="token"),
    path("externa/itunes/", views.itunes_search_proxy_view, name="itunes_search"),
    path("externa/deezer-track/<int:track_id>/", views.deezer_track_preview_redirect_view, name="deezer_preview"),
    path("externa/indicadores/", views.indicadores_chile_proxy_view, name="indicadores"),
]
