from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Deporte, Evento, Participante


class DeporteForm(forms.ModelForm):
    """Formulario para crear y editar Deportes"""

    class Meta:
        model = Deporte
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre del deporte'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ingrese una descripción del deporte (opcional)'
            })
        }
        labels = {
            'nombre': 'Nombre del Deporte',
            'descripcion': 'Descripción'
        }

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if nombre:
            nombre = nombre.strip()
            if not nombre:
                raise ValidationError("El nombre no puede estar vacío")
        return nombre


class ParticipanteForm(forms.ModelForm):
    """Formulario para crear y editar Participantes"""

    class Meta:
        model = Participante
        fields = ['nombre', 'apellido', 'email', 'telefono']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre'
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el apellido'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'ejemplo@correo.com'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el teléfono (opcional)'
            })
        }
        labels = {
            'nombre': 'Nombre',
            'apellido': 'Apellido',
            'email': 'Email',
            'telefono': 'Teléfono'
        }

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if nombre:
            nombre = nombre.strip()
            if not nombre:
                raise ValidationError("El nombre no puede estar vacío")
        return nombre

    def clean_apellido(self):
        apellido = self.cleaned_data.get('apellido')
        if apellido:
            apellido = apellido.strip()
            if not apellido:
                raise ValidationError("El apellido no puede estar vacío")
        return apellido

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            email = email.strip().lower()
        return email


class EventoForm(forms.ModelForm):
    """Formulario para crear y editar Eventos"""

    class Meta:
        model = Evento
        fields = ['nombre', 'deporte', 'fecha', 'lugar', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre del evento'
            }),
            'deporte': forms.Select(attrs={
                'class': 'form-control'
            }),
            'fecha': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'lugar': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el lugar del evento'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ingrese una descripción del evento (opcional)'
            })
        }
        labels = {
            'nombre': 'Nombre del Evento',
            'deporte': 'Deporte',
            'fecha': 'Fecha y Hora',
            'lugar': 'Lugar',
            'descripcion': 'Descripción'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].queryset = Deporte.objects.all().order_by('nombre')

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if nombre:
            nombre = nombre.strip()
            if not nombre:
                raise ValidationError("El nombre no puede estar vacío")
        return nombre

    def clean_lugar(self):
        lugar = self.cleaned_data.get('lugar')
        if lugar:
            lugar = lugar.strip()
            if not lugar:
                raise ValidationError("El lugar no puede estar vacío")
        return lugar

    def clean_fecha(self):
        fecha = self.cleaned_data.get('fecha')
        if fecha:
            # Validar que la fecha no sea en el pasado
            if fecha < timezone.now():
                raise ValidationError("No se pueden crear eventos en el pasado")
        return fecha


class EquipoForm(forms.Form):
    """
    Formulario de Equipo para el Nodo 1 (presentación).
    No es un ModelForm: la presentación no conoce el modelo; las opciones
    de deporte llegan desde el Nodo 2.
    """
    nombre = forms.CharField(
        max_length=100, label='Nombre del Equipo / Club',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Leones FC'})
    )
    deporte = forms.TypedChoiceField(
        coerce=int, label='Deporte',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    ciudad = forms.CharField(
        max_length=100, label='Ciudad',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Quito'})
    )
    entrenador = forms.CharField(
        max_length=150, required=False, label='Entrenador',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Opcional'})
    )
    fecha_fundacion = forms.DateField(
        required=False, label='Fecha de Fundación',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d')
    )
    max_jugadores = forms.IntegerField(
        min_value=1, initial=20, label='Máximo de Jugadores',
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, deportes=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].choices = [('', 'Seleccione un deporte')] + [
            (d['id'], d['nombre']) for d in deportes
        ]

    def a_json(self) -> dict:
        """Datos listos para enviar al Nodo 2"""
        datos = self.cleaned_data
        return {
            'nombre': datos['nombre'],
            'deporte_id': datos['deporte'],
            'ciudad': datos['ciudad'],
            'entrenador': datos.get('entrenador') or '',
            'fecha_fundacion': datos['fecha_fundacion'].isoformat() if datos.get('fecha_fundacion') else '',
            'max_jugadores': datos['max_jugadores'],
        }
