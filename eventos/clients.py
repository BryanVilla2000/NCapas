"""
Cliente HTTP de la CAPA DE PRESENTACIÓN (Nodo 1).

El Nodo 1 no importa modelos, repositorios ni servicios de Equipo: todo lo que
necesita lo pide al Nodo 2 (lógica de negocio) a través de su API JSON.
"""
import json
import logging
import socket
import urllib.error
import urllib.request
from datetime import date, datetime

from django.conf import settings
from django.core.exceptions import ValidationError

logger = logging.getLogger('nodos')


class ServicioNoDisponible(Exception):
    """El Nodo 2 (negocio) no responde."""


class RecursoNoEncontrado(Exception):
    """El Nodo 2 respondió 404."""


def _preparar_equipo(equipo: dict) -> dict:
    """Convierte las fechas ISO del JSON en objetos date/datetime para los templates."""
    if equipo.get('fecha_fundacion'):
        equipo['fecha_fundacion'] = date.fromisoformat(equipo['fecha_fundacion'])
    if equipo.get('fecha_creacion'):
        equipo['fecha_creacion'] = datetime.fromisoformat(equipo['fecha_creacion'])
    return equipo


class NegocioApiClient:
    """Acceso a la API del Nodo 2"""

    @staticmethod
    def _peticion(metodo: str, ruta: str, datos=None):
        url = f"{settings.NEGOCIO_API_URL}{ruta}"
        cuerpo = json.dumps(datos).encode() if datos is not None else None
        peticion = urllib.request.Request(
            url, data=cuerpo, method=metodo, headers={'Content-Type': 'application/json'}
        )
        logger.info("-> %s %s  (llamando al Nodo 2: negocio)", metodo, url)
        try:
            with urllib.request.urlopen(peticion, timeout=settings.NEGOCIO_API_TIMEOUT) as respuesta:
                resultado = json.loads(respuesta.read() or b'null')
                logger.info("<- %s respuesta del Nodo 2", respuesta.status)
                return resultado
        except urllib.error.HTTPError as e:
            try:
                mensaje = json.loads(e.read() or b'{}').get('error', str(e))
            except ValueError:
                mensaje = str(e)
            logger.info("<- %s del Nodo 2: %s", e.code, mensaje)
            if e.code == 404:
                raise RecursoNoEncontrado(mensaje)
            if e.code == 400:
                raise ValidationError(mensaje)
            raise ServicioNoDisponible(f"El nodo de negocio respondió con error {e.code}")
        except (urllib.error.URLError, ConnectionError, socket.timeout, TimeoutError) as e:
            logger.error("XX El Nodo 2 (negocio) no está disponible: %s", e)
            raise ServicioNoDisponible(
                "El nodo de lógica de negocio no está disponible. Intente más tarde."
            )

    # ---------- catálogos ----------

    @classmethod
    def listar_deportes(cls):
        return cls._peticion('GET', '/deportes/')

    @classmethod
    def listar_participantes(cls):
        return cls._peticion('GET', '/participantes/')

    # ---------- equipos ----------

    @classmethod
    def listar_equipos(cls):
        return [_preparar_equipo(e) for e in cls._peticion('GET', '/equipos/')]

    @classmethod
    def obtener_equipo(cls, equipo_id: int):
        return _preparar_equipo(cls._peticion('GET', f'/equipos/{equipo_id}/'))

    @classmethod
    def crear_equipo(cls, datos: dict):
        return _preparar_equipo(cls._peticion('POST', '/equipos/', datos))

    @classmethod
    def actualizar_equipo(cls, equipo_id: int, datos: dict):
        return _preparar_equipo(cls._peticion('PUT', f'/equipos/{equipo_id}/', datos))

    @classmethod
    def asignar_jugadores(cls, equipo_id: int, jugadores_ids):
        return _preparar_equipo(
            cls._peticion('PUT', f'/equipos/{equipo_id}/jugadores/', {'jugadores': jugadores_ids})
        )

    @classmethod
    def eliminar_equipo(cls, equipo_id: int):
        return cls._peticion('DELETE', f'/equipos/{equipo_id}/')
