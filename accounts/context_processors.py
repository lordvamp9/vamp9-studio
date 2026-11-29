from .decorators import obtener_perfil


def perfil_context(request):
    return {
        "perfil_usuario": obtener_perfil(request.user) if request.user.is_authenticated else None,
    }
