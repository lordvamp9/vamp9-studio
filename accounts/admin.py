from django.contrib import admin
from .models import PerfilUsuario


@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ("user", "rol", "nombre_artistico", "ciudad", "actualizado_en")
    list_filter = ("rol", "ciudad")
    search_fields = ("user__username", "user__email", "nombre_artistico")
