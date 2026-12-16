"""
API JSON de la CAPA DE LÓGICA DE NEGOCIO (Nodo 2).

Es la puerta de entrada del nodo de negocio: recibe peticiones HTTP del
Nodo 1 (presentación), delega en los servicios (reglas de negocio) y estos
usan los repositorios que hablan con el Nodo 3 (PostgreSQL).
"""
import json
import logging

from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .services import DeporteService, EquipoService, ParticipanteService

logger = logging.getLogger('nodos')


# ==================== SERIALIZACIÓN ====================

def _participante_a_dict(participante):
    return {
        'id': participante.id,
        'nombre_completo': participante.nombre_completo,
        'email': participante.email,
    }


def _equipo_a_dict(equipo):
    jugadores = [_participante_a_dict(j) for j in equipo.jugadores.all()]
    return {
        'id': equipo.id,
        'nombre': equipo.nombre,
        'deporte': {'id': equipo.deporte.id, 'nombre': equipo.deporte.nombre},
        'ciudad': equipo.ciudad,
        'entrenador': equipo.entrenador,
        'fecha_fundacion': equipo.fecha_fundacion.isoformat() if equipo.fecha_fundacion else None,
        'max_jugadores': equipo.max_jugadores,
        'jugadores': jugadores,
        'total_jugadores': len(jugadores),
        'fecha_creacion': equipo.fecha_creacion.isoformat(),
    }


def _leer_json(request):
    try:
        return json.loads(request.body or b'{}')
    except json.JSONDecodeError:
        raise ValidationError("El cuerpo de la petición no es JSON válido")


def _error(mensaje, status):
    logger.warning("Respuesta %s: %s", status, mensaje)
    return JsonResponse({'error': mensaje}, status=status)


def _mensaje(error: ValidationError) -> str:
    return ' '.join(error.messages)


# ==================== ENDPOINTS ====================

@require_http_methods(['GET'])
def salud(request):
    """Permite comprobar que el nodo de negocio está vivo"""
    return JsonResponse({'nodo': settings.NODE_ROLE, 'estado': 'ok'})


@require_http_methods(['GET'])
def deportes(request):
    return JsonResponse([{'id': d.id, 'nombre': d.nombre} for d in DeporteService.obtener_todos()], safe=False)


@require_http_methods(['GET'])
def participantes(request):
    return JsonResponse([_participante_a_dict(p) for p in ParticipanteService.obtener_todos()], safe=False)


@csrf_exempt
@require_http_methods(['GET', 'POST'])
def equipos(request):
    if request.method == 'GET':
        return JsonResponse([_equipo_a_dict(e) for e in EquipoService.obtener_todos()], safe=False)

    try:
        datos = _leer_json(request)
        equipo = EquipoService.crear(
            nombre=datos.get('nombre'),
            deporte_id=datos.get('deporte_id'),
            ciudad=datos.get('ciudad'),
            entrenador=datos.get('entrenador'),
            fecha_fundacion=datos.get('fecha_fundacion'),
            max_jugadores=datos.get('max_jugadores', 20),
        )
    except ValidationError as e:
        return _error(_mensaje(e), 400)
    return JsonResponse(_equipo_a_dict(EquipoService.obtener_por_id(equipo.id)), status=201)


@csrf_exempt
@require_http_methods(['GET', 'PUT', 'DELETE'])
def equipo_detalle(request, pk):
    equipo = EquipoService.obtener_por_id(pk)
    if not equipo:
        return _error(f"No se encontró el equipo con ID {pk}", 404)

    if request.method == 'GET':
        return JsonResponse(_equipo_a_dict(equipo))

    try:
        if request.method == 'DELETE':
            EquipoService.eliminar(pk)
            return JsonResponse({'eliminado': True})

        datos = _leer_json(request)
        EquipoService.actualizar(
            pk,
            nombre=datos.get('nombre'),
            deporte_id=datos.get('deporte_id'),
            ciudad=datos.get('ciudad'),
            entrenador=datos.get('entrenador'),
            fecha_fundacion=datos.get('fecha_fundacion'),
            max_jugadores=datos.get('max_jugadores'),
        )
    except ValidationError as e:
        return _error(_mensaje(e), 400)
    return JsonResponse(_equipo_a_dict(EquipoService.obtener_por_id(pk)))


@csrf_exempt
@require_http_methods(['PUT'])
def equipo_jugadores(request, pk):
    if not EquipoService.obtener_por_id(pk):
        return _error(f"No se encontró el equipo con ID {pk}", 404)
    try:
        datos = _leer_json(request)
        equipo = EquipoService.asignar_jugadores(pk, datos.get('jugadores', []))
    except ValidationError as e:
        return _error(_mensaje(e), 400)
    return JsonResponse(_equipo_a_dict(equipo))
