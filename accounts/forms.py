from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm
from django.contrib.auth.models import User
from .models import PerfilUsuario


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Usuario",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Tu nombre de usuario"}),
    )
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "••••••••"}),
    )


class RegistroClienteForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=80,
        required=True,
        label="Nombre",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Camila"}),
    )
    last_name = forms.CharField(
        max_length=80,
        required=True,
        label="Apellido",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Rojas"}),
    )
    email = forms.EmailField(
        required=True,
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "correo@ejemplo.cl"}),
    )
    nombre_artistico = forms.CharField(
        max_length=100,
        required=False,
        label="Nombre artístico / Banda (opcional)",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Neon Echo"}),
    )
    telefono = forms.CharField(
        max_length=30,
        required=False,
        label="Teléfono",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "+56 9 1234 5678"}),
    )
    ciudad = forms.CharField(
        max_length=80,
        required=False,
        initial="Curicó",
        label="Ciudad",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Curicó"}),
    )

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("username", "password1", "password2"):
            self.fields[name].widget.attrs["class"] = "form-control"
        self.fields["username"].widget.attrs["placeholder"] = "Ej. fan_vamp9"
        self.fields["password1"].widget.attrs["placeholder"] = "Mínimo 8 caracteres"
        self.fields["password2"].widget.attrs["placeholder"] = "Repite la contraseña"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Ya existe una cuenta registrada con este correo electrónico.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data["first_name"].strip()
        user.last_name = self.cleaned_data["last_name"].strip()
        user.email = self.cleaned_data["email"].strip().lower()
        if commit:
            user.save()
            perfil, _ = PerfilUsuario.objects.get_or_create(user=user)
            perfil.rol = PerfilUsuario.ROL_CLIENTE
            perfil.nombre_artistico = self.cleaned_data.get("nombre_artistico", "").strip()
            perfil.telefono = self.cleaned_data.get("telefono", "").strip()
            perfil.ciudad = self.cleaned_data.get("ciudad", "").strip() or "Curicó"
            perfil.save()
        return user


class PerfilUsuarioForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=80,
        required=True,
        label="Nombre",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    last_name = forms.CharField(
        max_length=80,
        required=True,
        label="Apellido",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        required=True,
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = PerfilUsuario
        fields = ("nombre_artistico", "telefono", "ciudad", "biografia")
        widgets = {
            "nombre_artistico": forms.TextInput(attrs={"class": "form-control"}),
            "telefono": forms.TextInput(attrs={"class": "form-control"}),
            "ciudad": forms.TextInput(attrs={"class": "form-control"}),
            "biografia": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user")
        super().__init__(*args, **kwargs)
        self.fields["first_name"].initial = self.user.first_name
        self.fields["last_name"].initial = self.user.last_name
        self.fields["email"].initial = self.user.email

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.user.pk).exists():
            raise forms.ValidationError("Este correo ya está siendo utilizado por otro usuario.")
        return email

    def save(self, commit=True):
        perfil = super().save(commit=False)
        self.user.first_name = self.cleaned_data["first_name"].strip()
        self.user.last_name = self.cleaned_data["last_name"].strip()
        self.user.email = self.cleaned_data["email"].strip().lower()
        if commit:
            self.user.save()
            perfil.save()
        return perfil


class CambiarPasswordStyledForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class AsignarRolForm(forms.ModelForm):
    class Meta:
        model = PerfilUsuario
        fields = ("rol",)
        widgets = {
            "rol": forms.Select(attrs={"class": "form-select form-select-sm"}),
        }
