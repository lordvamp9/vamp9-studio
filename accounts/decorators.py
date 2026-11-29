from functools import wraps
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from .models import PerfilUsuario


def obtener_perfil(user):
    if not user or not user.is_authenticated:
        return None
    rol_default = PerfilUsuario.ROL_ADMIN if user.is_superuser else PerfilUsuario.ROL_CLIENTE
    perfil, _ = PerfilUsuario.objects.get_or_create(user=user, defaults={"rol": rol_default})
    return perfil


def rol_requerido(*roles_permitidos):
    """Decorador estricto en servidor: bloquea incluso acceso directo por URL con HTTP 403."""
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            perfil = obtener_perfil(request.user)
            if request.user.is_superuser or (perfil and perfil.rol in roles_permitidos):
                return view_func(request, *args, **kwargs)
            raise PermissionDenied(
                "Acceso denegado: tu rol actual no tiene permisos para ingresar a esta vista."
            )
        return _wrapped
    return decorator


class RolRequiredMixin(LoginRequiredMixin):
    roles_permitidos = ()

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        perfil = obtener_perfil(request.user)
        if request.user.is_superuser or (perfil and perfil.rol in self.roles_permitidos):
            return super().dispatch(request, *args, **kwargs)
        raise PermissionDenied(
            "Acceso denegado: tu rol actual no tiene permisos para ingresar a esta vista."
        )
