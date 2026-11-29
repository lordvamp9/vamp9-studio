from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("perfil/", views.perfil_view, name="perfil"),
    path("password/", views.cambiar_password_view, name="cambiar_password"),
    path("usuarios/", views.lista_usuarios_view, name="usuarios"),
    path("usuarios/<int:user_id>/rol/", views.cambiar_rol_usuario_view, name="cambiar_rol"),
]
