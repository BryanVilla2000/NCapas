import json
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from .models import Deporte, Participante
from .services import EquipoService


class EquipoServiceTests(TestCase):
    """Pruebas de la capa de lógica de negocio (Nodo 2)"""

    def setUp(self):
        self.futbol = Deporte.objects.create(nombre='Fútbol')
        self.basket = Deporte.objects.create(nombre='Baloncesto')
        self.j1 = Participante.objects.create(nombre='Ana', apellido='Torres', email='ana@x.com')
        self.j2 = Participante.objects.create(nombre='Luis', apellido='Paredes', email='luis@x.com')
        self.j3 = Participante.objects.create(nombre='Sofía', apellido='Vega', email='sofia@x.com')

    def crear(self, **kw):
        datos = {'nombre': 'Leones', 'deporte_id': self.futbol.id, 'ciudad': 'Quito'}
        datos.update(kw)
        return EquipoService.crear(**datos)

    def test_crear_equipo(self):
        equipo = self.crear(entrenador='  Pedro  ')
        self.assertEqual(equipo.nombre, 'Leones')
        self.assertEqual(equipo.entrenador, 'Pedro')

    def test_nombre_duplicado_sin_importar_mayusculas(self):
        self.crear()
        with self.assertRaisesMessage(ValidationError, 'Ya existe un equipo'):
            self.crear(nombre='LEONES')

    def test_campos_obligatorios_y_deporte_valido(self):
        with self.assertRaises(ValidationError):
            self.crear(ciudad='  ')
        with self.assertRaisesMessage(ValidationError, 'deporte válido'):
            self.crear(deporte_id=9999)

    def test_fecha_fundacion_futura(self):
        manana = (timezone.localdate() + timedelta(days=1)).isoformat()
        with self.assertRaisesMessage(ValidationError, 'futuro'):
            self.crear(fecha_fundacion=manana)

    def test_cupo_maximo_de_jugadores(self):
        equipo = self.crear(max_jugadores=2)
        with self.assertRaisesMessage(ValidationError, 'máximo 2 jugadores'):
            EquipoService.asignar_jugadores(equipo.id, [self.j1.id, self.j2.id, self.j3.id])
        equipo = EquipoService.asignar_jugadores(equipo.id, [self.j1.id, self.j2.id])
        self.assertEqual(equipo.jugadores.count(), 2)

    def test_jugador_en_un_solo_equipo_por_deporte(self):
        a = self.crear(nombre='A')
        b = self.crear(nombre='B')
        otro_deporte = self.crear(nombre='C', deporte_id=self.basket.id)
        EquipoService.asignar_jugadores(a.id, [self.j1.id])
        with self.assertRaisesMessage(ValidationError, 'ya juega en'):
            EquipoService.asignar_jugadores(b.id, [self.j1.id])
        # En otro deporte sí puede jugar
        EquipoService.asignar_jugadores(otro_deporte.id, [self.j1.id])

    def test_no_reducir_cupo_por_debajo_de_plantilla(self):
        equipo = self.crear()
        EquipoService.asignar_jugadores(equipo.id, [self.j1.id, self.j2.id])
        with self.assertRaisesMessage(ValidationError, 'no puede ser menor'):
            EquipoService.actualizar(equipo.id, max_jugadores=1)

    def test_no_cambiar_deporte_con_jugadores(self):
        equipo = self.crear()
        EquipoService.asignar_jugadores(equipo.id, [self.j1.id])
        with self.assertRaisesMessage(ValidationError, 'No se puede cambiar el deporte'):
            EquipoService.actualizar(equipo.id, deporte_id=self.basket.id)

    def test_eliminar(self):
        equipo = self.crear()
        self.assertTrue(EquipoService.eliminar(equipo.id))
        with self.assertRaises(ValidationError):
            EquipoService.eliminar(equipo.id)


class EquipoApiTests(TestCase):
    """Pruebas de la API JSON que expone el Nodo 2"""

    def setUp(self):
        self.futbol = Deporte.objects.create(nombre='Fútbol')
        self.jugador = Participante.objects.create(nombre='Ana', apellido='Torres', email='ana@x.com')

    def enviar(self, metodo, url, datos):
        return getattr(self.client, metodo)(url, data=json.dumps(datos), content_type='application/json')

    def test_flujo_crud(self):
        r = self.enviar('post', '/api/equipos/', {
            'nombre': 'Leones', 'deporte_id': self.futbol.id, 'ciudad': 'Quito', 'fecha_fundacion': '2001-05-10'
        })
        self.assertEqual(r.status_code, 201)
        equipo_id = r.json()['id']
        self.assertEqual(r.json()['deporte']['nombre'], 'Fútbol')

        r = self.enviar('put', f'/api/equipos/{equipo_id}/', {'ciudad': 'Guayaquil'})
        self.assertEqual(r.json()['ciudad'], 'Guayaquil')

        r = self.enviar('put', f'/api/equipos/{equipo_id}/jugadores/', {'jugadores': [self.jugador.id]})
        self.assertEqual(r.json()['total_jugadores'], 1)

        self.assertEqual(len(self.client.get('/api/equipos/').json()), 1)
        self.assertEqual(self.client.delete(f'/api/equipos/{equipo_id}/').status_code, 200)
        self.assertEqual(self.client.get(f'/api/equipos/{equipo_id}/').status_code, 404)

    def test_error_de_negocio_devuelve_400(self):
        r = self.enviar('post', '/api/equipos/', {'nombre': '', 'deporte_id': self.futbol.id, 'ciudad': 'Quito'})
        self.assertEqual(r.status_code, 400)
        self.assertIn('nombre', r.json()['error'])

    def test_salud(self):
        self.assertEqual(self.client.get('/api/salud/').json()['estado'], 'ok')


class EquipoPresentacionTests(TestCase):
    """Pruebas del Nodo 1: las vistas solo hablan con el cliente HTTP"""

    EQUIPO = {
        'id': 1, 'nombre': 'Leones', 'deporte': {'id': 1, 'nombre': 'Fútbol'}, 'ciudad': 'Quito',
        'entrenador': None, 'fecha_fundacion': '2001-05-10', 'max_jugadores': 20,
        'jugadores': [], 'total_jugadores': 0, 'fecha_creacion': '2026-01-01T10:00:00+00:00',
    }

    def test_lista_muestra_equipos_del_nodo_negocio(self):
        from unittest.mock import patch
        with patch('eventos.clients.NegocioApiClient._peticion', return_value=[dict(self.EQUIPO)]):
            r = self.client.get('/equipos/')
        self.assertContains(r, 'Leones')

    def test_nodo_negocio_caido_devuelve_503(self):
        import urllib.error
        from unittest.mock import patch
        with patch('urllib.request.urlopen', side_effect=urllib.error.URLError('conexión rechazada')):
            r = self.client.get('/equipos/')
        self.assertEqual(r.status_code, 503)
        self.assertContains(r, 'no disponible', status_code=503)

    def test_error_de_negocio_se_muestra_en_formulario(self):
        from unittest.mock import patch

        def falso(metodo, ruta, datos=None):
            if ruta == '/deportes/':
                return [{'id': 1, 'nombre': 'Fútbol'}]
            raise ValidationError("Ya existe un equipo con el nombre 'Leones'")

        with patch('eventos.clients.NegocioApiClient._peticion', side_effect=falso):
            r = self.client.post('/equipos/crear/', {
                'nombre': 'Leones', 'deporte': 1, 'ciudad': 'Quito', 'max_jugadores': 20
            })
        self.assertContains(r, 'Ya existe un equipo')
