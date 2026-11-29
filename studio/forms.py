from django import forms
from django.utils import timezone
from .models import Disco, EventoShowcase, PedidoDisco, ReservaSesion, SalaEstudio


class SalaEstudioForm(forms.ModelForm):
    class Meta:
        model = SalaEstudio
        fields = (
            "codigo",
            "nombre",
            "tipo",
            "capacidad_personas",
            "tarifa_bloque_clp",
            "estado",
            "equipamiento_destacado",
            "imagen_url",
            "descripcion",
        )
        widgets = {
            "codigo": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. SALA-D4"}),
            "nombre": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Estudio D — Velvet Room"}),
            "tipo": forms.Select(attrs={"class": "form-select"}),
            "capacidad_personas": forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 500}),
            "tarifa_bloque_clp": forms.NumberInput(attrs={"class": "form-control", "min": 1000, "step": 500}),
            "estado": forms.Select(attrs={"class": "form-select"}),
            "equipamiento_destacado": forms.TextInput(attrs={"class": "form-control", "placeholder": "Consola, micrófonos, amplificadores..."}),
            "imagen_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://... (opcional)"}),
            "descripcion": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class DiscoForm(forms.ModelForm):
    class Meta:
        model = Disco
        fields = (
            "sku",
            "titulo",
            "artista",
            "formato",
            "genero",
            "anio_lanzamiento",
            "precio_clp",
            "stock_disponible",
            "es_preventa",
            "activo",
            "track_destacado",
            "portada_url",
            "preview_audio_url",
            "descripcion",
        )
        widgets = {
            "sku": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. V9-LP-009"}),
            "titulo": forms.TextInput(attrs={"class": "form-control", "placeholder": "Título del álbum o EP"}),
            "artista": forms.TextInput(attrs={"class": "form-control"}),
            "formato": forms.Select(attrs={"class": "form-select"}),
            "genero": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Dark Synthwave"}),
            "anio_lanzamiento": forms.NumberInput(attrs={"class": "form-control", "min": 1950, "max": 2035}),
            "precio_clp": forms.NumberInput(attrs={"class": "form-control", "min": 1000, "step": 100}),
            "stock_disponible": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "es_preventa": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "track_destacado": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre del single principal"}),
            "portada_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://... (puedes autocompletar con iTunes)"}),
            "preview_audio_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "URL MP3/M4A 30s (autocompletable con iTunes)"}),
            "descripcion": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class ReservaSesionForm(forms.ModelForm):
    class Meta:
        model = ReservaSesion
        fields = (
            "sala",
            "fecha",
            "bloque_horario",
            "tipo_servicio",
            "cantidad_asistentes",
            "referencia_musical",
            "referencia_preview_url",
            "referencia_portada_url",
            "notas",
        )
        widgets = {
            "sala": forms.Select(attrs={"class": "form-select"}),
            "fecha": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "bloque_horario": forms.Select(attrs={"class": "form-select"}),
            "tipo_servicio": forms.Select(attrs={"class": "form-select"}),
            "cantidad_asistentes": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "referencia_musical": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Busca abajo con iTunes API o escribe artista - canción"}
            ),
            "referencia_preview_url": forms.HiddenInput(),
            "referencia_portada_url": forms.HiddenInput(),
            "notas": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Instrumentos, afinación o requerimientos técnicos..."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["fecha"].widget.attrs["min"] = timezone.localdate().isoformat()
        if not self.instance.pk and not self.initial.get("fecha"):
            self.initial["fecha"] = timezone.localdate().isoformat()


class PedidoDiscoForm(forms.ModelForm):
    class Meta:
        model = PedidoDisco
        fields = (
            "disco",
            "tipo_solicitud",
            "cantidad",
            "tipo_entrega",
            "direccion_entrega",
            "notas",
        )
        widgets = {
            "disco": forms.Select(attrs={"class": "form-select"}),
            "tipo_solicitud": forms.Select(attrs={"class": "form-select"}),
            "cantidad": forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}),
            "tipo_entrega": forms.Select(attrs={"class": "form-select"}),
            "direccion_entrega": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Obligatoria si eliges despacho a domicilio"}
            ),
            "notas": forms.Textarea(
                attrs={"class": "form-control", "rows": 2, "placeholder": "Ej. Dedicatoria firmada, horario preferido de retiro..."}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields["disco"].queryset = Disco.objects.filter(activo=True).order_by("-anio_lanzamiento", "titulo")


class EventoShowcaseForm(forms.ModelForm):
    class Meta:
        model = EventoShowcase
        fields = (
            "codigo",
            "titulo",
            "disco_destacado",
            "sala",
            "fecha_hora",
            "ciudad",
            "latitud",
            "longitud",
            "aforo_maximo",
            "precio_entrada_clp",
            "estado",
            "descripcion",
        )
        widgets = {
            "codigo": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. EV-CUR-04"}),
            "titulo": forms.TextInput(attrs={"class": "form-control"}),
            "disco_destacado": forms.Select(attrs={"class": "form-select"}),
            "sala": forms.Select(attrs={"class": "form-select"}),
            "fecha_hora": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "ciudad": forms.TextInput(attrs={"class": "form-control"}),
            "latitud": forms.NumberInput(attrs={"class": "form-control", "step": "0.0001"}),
            "longitud": forms.NumberInput(attrs={"class": "form-control", "step": "0.0001"}),
            "aforo_maximo": forms.NumberInput(attrs={"class": "form-control", "min": 5}),
            "precio_entrada_clp": forms.NumberInput(attrs={"class": "form-control", "min": 0, "step": 500}),
            "estado": forms.Select(attrs={"class": "form-select"}),
            "descripcion": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["fecha_hora"].input_formats = ["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M"]
