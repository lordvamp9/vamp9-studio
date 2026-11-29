from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from studio.services import registrar_historial
from .decorators import obtener_perfil, rol_requerido
from .forms import (
    AsignarRolForm,
    CambiarPasswordStyledForm,
    LoginForm,
    PerfilUsuarioForm,
    RegistroClienteForm,
)
from .models import PerfilUsuario


def login_view(request):
    if request.user.is_authenticated:
        return redirect("studio:dashboard")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        obtener_perfil(user)
        messages.success(request, f"¡Bienvenido de vuelta, {user.get_full_name() or user.username}!")
        next_url = request.POST.get("next") or request.GET.get("next")
        if next_url and next_url.startswith("/"):
            return redirect(next_url)
        return redirect("studio:dashboard")
    return render(request, "accounts/login.html", {"form": form, "next": request.GET.get("next", "")})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("studio:dashboard")
    form = RegistroClienteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        registrar_historial(
            user,
            "CREAR",
            "PerfilUsuario",
            user.pk,
            f"Registro de nuevo usuario cliente '{user.username}'.",
        )
        messages.success(
            request,
            "Cuenta creada correctamente con rol Cliente / Artista. ¡Ya puedes comprar/reservar discos de vamp9 y agendar sesiones!",
        )
        return redirect("studio:dashboard")
    return render(request, "accounts/register.html", {"form": form})


@login_required
@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "Has cerrado sesión correctamente.")
    return redirect("studio:home")


@login_required
def perfil_view(request):
    perfil = obtener_perfil(request.user)
    form = PerfilUsuarioForm(request.POST or None, instance=perfil, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        registrar_historial(
            request.user,
            "EDITAR",
            "PerfilUsuario",
            perfil.pk,
            f"Actualizó su información de perfil ({request.user.username}).",
        )
        messages.success(request, "Tus datos de perfil fueron actualizados correctamente.")
        return redirect("accounts:perfil")
    return render(request, "accounts/perfil.html", {"form": form, "perfil": perfil})


@login_required
def cambiar_password_view(request):
    perfil = obtener_perfil(request.user)
    form = CambiarPasswordStyledForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        registrar_historial(
            request.user,
            "EDITAR",
            "PerfilUsuario",
            perfil.pk,
            f"Cambió su contraseña de acceso ({request.user.username}).",
        )
        messages.success(request, "Tu contraseña ha sido actualizada sin cerrar tu sesión.")
        return redirect("accounts:perfil")
    return render(request, "accounts/cambiar_password.html", {"form": form, "perfil": perfil})


@rol_requerido(PerfilUsuario.ROL_ADMIN)
def lista_usuarios_view(request):
    usuarios = User.objects.select_related("perfil").order_by("username")
    for u in usuarios:
        obtener_perfil(u)
    return render(
        request,
        "accounts/usuarios.html",
        {
            "usuarios": usuarios,
            "roles": PerfilUsuario.ROLES,
        },
    )


@rol_requerido(PerfilUsuario.ROL_ADMIN)
@require_POST
def cambiar_rol_usuario_view(request, user_id):
    usuario_obj = get_object_or_404(User, pk=user_id)
    perfil_obj = obtener_perfil(usuario_obj)
    form = AsignarRolForm(request.POST, instance=perfil_obj)
    if form.is_valid():
        nuevo_rol = form.cleaned_data["rol"]
        if usuario_obj == request.user and nuevo_rol != PerfilUsuario.ROL_ADMIN:
            messages.error(request, "No puedes quitarte a ti mismo el rol de Administrador.")
        else:
            rol_anterior = perfil_obj.get_rol_display()
            form.save()
            registrar_historial(
                request.user,
                "CAMBIO_ESTADO",
                "PerfilUsuario",
                perfil_obj.pk,
                f"Cambió rol de '{usuario_obj.username}' de {rol_anterior} a {perfil_obj.get_rol_display()}.",
            )
            messages.success(
                request,
                f"Rol de {usuario_obj.username} actualizado a {perfil_obj.get_rol_display()}.",
            )
    else:
        messages.error(request, "No se pudo actualizar el rol seleccionado.")
    return redirect("accounts:usuarios")


def error_403_view(request, exception=None):
    return render(
        request,
        "errors/403.html",
        {"mensaje": str(exception) if exception else "No tienes permisos para acceder a esta página."},
        status=403,
    )
