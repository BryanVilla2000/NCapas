from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView
from django.contrib import messages
from django.urls import reverse_lazy
from django.core.exceptions import ValidationError
from .models import Deporte, Evento, Participante
from .forms import DeporteForm, EventoForm, ParticipanteForm
from .services import DeporteService, EventoService, ParticipanteService


# ==================== VISTAS PARA DEPORTES ====================

class DeporteListView(ListView):
    """Vista para listar todos los deportes"""
    model = Deporte
    template_name = 'eventos/lista_deportes.html'
    context_object_name = 'deportes'

    def get_queryset(self):
        return DeporteService.obtener_todos()


class DeporteCreateView(CreateView):
    """Vista para crear un nuevo deporte"""
    model = Deporte
    form_class = DeporteForm
    template_name = 'eventos/crear_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def form_valid(self, form):
        try:
            nombre = form.cleaned_data['nombre']
            descripcion = form.cleaned_data.get('descripcion', '')
            DeporteService.crear(nombre=nombre, descripcion=descripcion)
            messages.success(self.request, f'Deporte "{nombre}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class DeporteDetailView(DetailView):
    """Vista para ver los detalles de un deporte"""
    model = Deporte
    template_name = 'eventos/detalle_deporte.html'
    context_object_name = 'deporte'

    def get_object(self):
        deporte_id = self.kwargs.get('pk')
        deporte = DeporteService.obtener_por_id(deporte_id)
        if not deporte:
            messages.error(self.request, 'Deporte no encontrado.')
            return None
        return deporte

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['eventos'] = EventoService.obtener_por_deporte(self.object.id)
        return context


class DeporteUpdateView(UpdateView):
    """Vista para actualizar un deporte"""
    model = Deporte
    form_class = DeporteForm
    template_name = 'eventos/crear_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def form_valid(self, form):
        try:
            deporte_id = self.kwargs.get('pk')
            nombre = form.cleaned_data.get('nombre')
            descripcion = form.cleaned_data.get('descripcion')
            DeporteService.actualizar(deporte_id, nombre=nombre, descripcion=descripcion)
            messages.success(self.request, 'Deporte actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class DeporteDeleteView(DeleteView):
    """Vista para eliminar un deporte"""
    model = Deporte
    template_name = 'eventos/eliminar_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def delete(self, request, *args, **kwargs):
        try:
            deporte_id = self.kwargs.get('pk')
            DeporteService.eliminar(deporte_id)
            messages.success(self.request, 'Deporte eliminado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return redirect(self.success_url)


# ==================== VISTAS PARA PARTICIPANTES ====================

class ParticipanteListView(ListView):
    """Vista para listar todos los participantes"""
    model = Participante
    template_name = 'eventos/lista_participantes.html'
    context_object_name = 'participantes'

    def get_queryset(self):
        return ParticipanteService.obtener_todos()


class ParticipanteCreateView(CreateView):
    """Vista para crear un nuevo participante"""
    model = Participante
    form_class = ParticipanteForm
    template_name = 'eventos/crear_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def form_valid(self, form):
        try:
            nombre = form.cleaned_data['nombre']
            apellido = form.cleaned_data['apellido']
            email = form.cleaned_data['email']
            telefono = form.cleaned_data.get('telefono', '')
            ParticipanteService.crear(
                nombre=nombre,
                apellido=apellido,
                email=email,
                telefono=telefono
            )
            messages.success(self.request, f'Participante "{nombre} {apellido}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class ParticipanteDetailView(DetailView):
    """Vista para ver los detalles de un participante"""
    model = Participante
    template_name = 'eventos/detalle_participante.html'
    context_object_name = 'participante'

    def get_object(self):
        participante_id = self.kwargs.get('pk')
        participante = ParticipanteService.obtener_por_id(participante_id)
        if not participante:
            messages.error(self.request, 'Participante no encontrado.')
            return None
        return participante

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['eventos'] = self.object.eventos.all()
        return context


class ParticipanteUpdateView(UpdateView):
    """Vista para actualizar un participante"""
    model = Participante
    form_class = ParticipanteForm
    template_name = 'eventos/crear_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def form_valid(self, form):
        try:
            participante_id = self.kwargs.get('pk')
            nombre = form.cleaned_data.get('nombre')
            apellido = form.cleaned_data.get('apellido')
            email = form.cleaned_data.get('email')
            telefono = form.cleaned_data.get('telefono')
            ParticipanteService.actualizar(
                participante_id,
                nombre=nombre,
                apellido=apellido,
                email=email,
                telefono=telefono
            )
            messages.success(self.request, 'Participante actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class ParticipanteDeleteView(DeleteView):
    """Vista para eliminar un participante"""
    model = Participante
    template_name = 'eventos/eliminar_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def delete(self, request, *args, **kwargs):
        try:
            participante_id = self.kwargs.get('pk')
            ParticipanteService.eliminar(participante_id)
            messages.success(self.request, 'Participante eliminado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return redirect(self.success_url)


# ==================== VISTAS PARA EVENTOS ====================

class EventoListView(ListView):
    """Vista para listar todos los eventos"""
    model = Evento
    template_name = 'eventos/lista_eventos.html'
    context_object_name = 'eventos'

    def get_queryset(self):
        return EventoService.obtener_todos()


class EventoCreateView(CreateView):
    """Vista para crear un nuevo evento"""
    model = Evento
    form_class = EventoForm
    template_name = 'eventos/crear_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def form_valid(self, form):
        try:
            nombre = form.cleaned_data['nombre']
            deporte_id = form.cleaned_data['deporte'].id
            fecha = form.cleaned_data['fecha']
            lugar = form.cleaned_data['lugar']
            descripcion = form.cleaned_data.get('descripcion', '')
            EventoService.crear(
                nombre=nombre,
                deporte_id=deporte_id,
                fecha=fecha,
                lugar=lugar,
                descripcion=descripcion
            )
            messages.success(self.request, f'Evento "{nombre}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class EventoDetailView(DetailView):
    """Vista para ver los detalles de un evento"""
    model = Evento
    template_name = 'eventos/detalle_evento.html'
    context_object_name = 'evento'

    def get_object(self):
        evento_id = self.kwargs.get('pk')
        evento = EventoService.obtener_por_id(evento_id)
        if not evento:
            messages.error(self.request, 'Evento no encontrado.')
            return None
        return evento

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['participantes'] = self.object.participantes.all()
            context['todos_participantes'] = ParticipanteService.obtener_todos()
        return context


class EventoUpdateView(UpdateView):
    """Vista para actualizar un evento"""
    model = Evento
    form_class = EventoForm
    template_name = 'eventos/crear_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def form_valid(self, form):
        try:
            evento_id = self.kwargs.get('pk')
            nombre = form.cleaned_data.get('nombre')
            deporte_id = form.cleaned_data.get('deporte').id if form.cleaned_data.get('deporte') else None
            fecha = form.cleaned_data.get('fecha')
            lugar = form.cleaned_data.get('lugar')
            descripcion = form.cleaned_data.get('descripcion')
            EventoService.actualizar(
                evento_id,
                nombre=nombre,
                deporte_id=deporte_id,
                fecha=fecha,
                lugar=lugar,
                descripcion=descripcion
            )
            messages.success(self.request, 'Evento actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class EventoDeleteView(DeleteView):
    """Vista para eliminar un evento"""
    model = Evento
    template_name = 'eventos/eliminar_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def delete(self, request, *args, **kwargs):
        try:
            evento_id = self.kwargs.get('pk')
            EventoService.eliminar(evento_id)
            messages.success(self.request, 'Evento eliminado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return redirect(self.success_url)


# ==================== VISTA PRINCIPAL ====================

def home(request):
    """Vista principal del sistema"""
    context = {
        'total_deportes': DeporteService.obtener_todos().count(),
        'total_eventos': EventoService.obtener_todos().count(),
        'total_participantes': ParticipanteService.obtener_todos().count(),
        'eventos_futuros': EventoService.obtener_futuros()[:5],
    }
    return render(request, 'eventos/home.html', context)


# ==================== VISTAS PARA EQUIPOS (Nodo 1 -> Nodo 2) ====================
# Estas vistas NO usan modelos ni servicios directamente: piden todo al nodo de
# negocio mediante NegocioApiClient.

from functools import wraps  # noqa: E402

from .clients import NegocioApiClient, RecursoNoEncontrado, ServicioNoDisponible  # noqa: E402
from .forms import EquipoForm  # noqa: E402


def con_nodo_negocio(vista):
    """Muestra una página de error si el Nodo 2 no responde o el recurso no existe"""
    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        try:
            return vista(request, *args, **kwargs)
        except ServicioNoDisponible as e:
            return render(request, 'eventos/error_nodo.html', {'mensaje': str(e)}, status=503)
        except RecursoNoEncontrado as e:
            messages.error(request, str(e))
            return redirect('eventos:lista_equipos')
    return envoltura


@con_nodo_negocio
def lista_equipos(request):
    equipos = NegocioApiClient.listar_equipos()
    return render(request, 'eventos/lista_equipos.html', {'equipos': equipos})


@con_nodo_negocio
def crear_equipo(request):
    form = EquipoForm(request.POST or None, deportes=NegocioApiClient.listar_deportes())
    if request.method == 'POST' and form.is_valid():
        try:
            equipo = NegocioApiClient.crear_equipo(form.a_json())
            messages.success(request, f'Equipo "{equipo["nombre"]}" creado exitosamente.')
            return redirect('eventos:detalle_equipo', pk=equipo['id'])
        except ValidationError as e:
            messages.error(request, ' '.join(e.messages))
    return render(request, 'eventos/crear_equipo.html', {'form': form})


@con_nodo_negocio
def editar_equipo(request, pk):
    equipo = NegocioApiClient.obtener_equipo(pk)
    inicial = {
        'nombre': equipo['nombre'],
        'deporte': equipo['deporte']['id'],
        'ciudad': equipo['ciudad'],
        'entrenador': equipo['entrenador'],
        'fecha_fundacion': equipo['fecha_fundacion'],
        'max_jugadores': equipo['max_jugadores'],
    }
    form = EquipoForm(request.POST or None, initial=inicial, deportes=NegocioApiClient.listar_deportes())
    if request.method == 'POST' and form.is_valid():
        try:
            NegocioApiClient.actualizar_equipo(pk, form.a_json())
            messages.success(request, 'Equipo actualizado exitosamente.')
            return redirect('eventos:detalle_equipo', pk=pk)
        except ValidationError as e:
            messages.error(request, ' '.join(e.messages))
    return render(request, 'eventos/crear_equipo.html', {'form': form, 'equipo': equipo})


@con_nodo_negocio
def detalle_equipo(request, pk):
    equipo = NegocioApiClient.obtener_equipo(pk)
    if request.method == 'POST':
        seleccion = [int(i) for i in request.POST.getlist('jugadores') if i.isdigit()]
        try:
            equipo = NegocioApiClient.asignar_jugadores(pk, seleccion)
            messages.success(request, f'Plantilla actualizada: {equipo["total_jugadores"]} jugador(es).')
            return redirect('eventos:detalle_equipo', pk=pk)
        except ValidationError as e:
            messages.error(request, ' '.join(e.messages))
    contexto = {
        'equipo': equipo,
        'participantes': NegocioApiClient.listar_participantes(),
        'ids_jugadores': {j['id'] for j in equipo['jugadores']},
    }
    return render(request, 'eventos/detalle_equipo.html', contexto)


@con_nodo_negocio
def eliminar_equipo(request, pk):
    equipo = NegocioApiClient.obtener_equipo(pk)
    if request.method == 'POST':
        try:
            NegocioApiClient.eliminar_equipo(pk)
            messages.success(request, f'Equipo "{equipo["nombre"]}" eliminado.')
            return redirect('eventos:lista_equipos')
        except ValidationError as e:
            messages.error(request, ' '.join(e.messages))
    return render(request, 'eventos/eliminar_equipo.html', {'equipo': equipo})
