from django.urls import path
from . import views

app_name = "studio"

urlpatterns = [
    path("", views.home_view, name="home"),
    path("dashboard/", views.dashboard_view, name="dashboard"),

    # Discografía vamp9
    path("discos/", views.disco_lista_view, name="disco_lista"),
    path("discos/nuevo/", views.disco_crear_view, name="disco_crear"),
    path("discos/<int:pk>/", views.disco_detalle_view, name="disco_detalle"),
    path("discos/<int:pk>/editar/", views.disco_editar_view, name="disco_editar"),
    path("discos/<int:pk>/eliminar/", views.disco_eliminar_view, name="disco_eliminar"),

    # Salas de Estudio
    path("salas/", views.sala_lista_view, name="sala_lista"),
    path("salas/nueva/", views.sala_crear_view, name="sala_crear"),
    path("salas/<int:pk>/editar/", views.sala_editar_view, name="sala_editar"),
    path("salas/<int:pk>/eliminar/", views.sala_eliminar_view, name="sala_eliminar"),

    # Pedidos / Reservas de Discos
    path("pedidos/", views.pedido_lista_view, name="pedido_lista"),
    path("pedidos/nuevo/", views.pedido_crear_view, name="pedido_crear"),
    path("pedidos/<int:pk>/", views.pedido_detalle_view, name="pedido_detalle"),
    path("pedidos/<int:pk>/editar/", views.pedido_editar_view, name="pedido_editar"),
    path("pedidos/<int:pk>/estado/", views.pedido_cambiar_estado_view, name="pedido_estado"),
    path("pedidos/<int:pk>/eliminar/", views.pedido_eliminar_view, name="pedido_eliminar"),

    # Reservas de Estudio
    path("reservas/", views.reserva_lista_view, name="reserva_lista"),
    path("reservas/nueva/", views.reserva_crear_view, name="reserva_crear"),
    path("reservas/<int:pk>/", views.reserva_detalle_view, name="reserva_detalle"),
    path("reservas/<int:pk>/editar/", views.reserva_editar_view, name="reserva_editar"),
    path("reservas/<int:pk>/estado/", views.reserva_cambiar_estado_view, name="reserva_estado"),
    path("reservas/<int:pk>/eliminar/", views.reserva_eliminar_view, name="reserva_eliminar"),

    # Eventos Showcase
    path("eventos/", views.evento_lista_view, name="evento_lista"),
    path("eventos/nuevo/", views.evento_crear_view, name="evento_crear"),
    path("eventos/<int:pk>/editar/", views.evento_editar_view, name="evento_editar"),
    path("eventos/<int:pk>/eliminar/", views.evento_eliminar_view, name="evento_eliminar"),

    # Reportes e Historial
    path("reportes/", views.reportes_view, name="reportes"),
    path("historial/", views.historial_lista_view, name="historial"),
]
