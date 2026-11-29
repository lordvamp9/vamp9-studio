from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class PerfilUsuario(models.Model):
    ROL_ADMIN = "ADMIN"
    ROL_PRODUCTOR = "PRODUCTOR"
    ROL_CLIENTE = "CLIENTE"

    ROLES = [
        (ROL_ADMIN, "Administrador"),
        (ROL_PRODUCTOR, "Productor / Staff"),
        (ROL_CLIENTE, "Cliente / Artista"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="perfil")
    rol = models.CharField(max_length=20, choices=ROLES, default=ROL_CLIENTE)
    nombre_artistico = models.CharField(
        max_length=100, blank=True, verbose_name="Nombre artístico o banda"
    )
    telefono = models.CharField(max_length=30, blank=True, verbose_name="Teléfono")
    ciudad = models.CharField(max_length=80, blank=True, default="Curicó")
    biografia = models.TextField(blank=True, verbose_name="Biografía / Notas")
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuario"
        ordering = ["user__username"]

    def __str__(self):
        return f"{self.user.username} ({self.get_rol_display()})"

    @property
    def es_admin(self):
        return self.rol == self.ROL_ADMIN or self.user.is_superuser

    @property
    def es_productor(self):
        return self.rol == self.ROL_PRODUCTOR

    @property
    def es_staff_estudio(self):
        return self.es_admin or self.es_productor

    @property
    def es_cliente(self):
        return self.rol == self.ROL_CLIENTE and not self.user.is_superuser

    @property
    def badge_class(self):
        if self.es_admin:
            return "bg-danger"
        if self.es_productor:
            return "bg-warning text-dark"
        return "bg-info text-dark"


@receiver(post_save, sender=User)
def crear_o_actualizar_perfil(sender, instance, created, **kwargs):
    if created:
        rol_inicial = (
            PerfilUsuario.ROL_ADMIN if instance.is_superuser else PerfilUsuario.ROL_CLIENTE
        )
        PerfilUsuario.objects.get_or_create(user=instance, defaults={"rol": rol_inicial})
