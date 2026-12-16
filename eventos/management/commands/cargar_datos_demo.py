"""Carga datos de ejemplo (deportes y participantes) si la base está vacía."""
from django.core.management.base import BaseCommand

from eventos.models import Deporte, Participante

DEPORTES = [
    ('Fútbol', 'Deporte de equipo de 11 jugadores'),
    ('Baloncesto', 'Deporte de equipo de 5 jugadores'),
    ('Voleibol', 'Deporte de equipo de 6 jugadores'),
]

PARTICIPANTES = [
    ('Carlos', 'Mendoza', 'carlos.mendoza@demo.com'),
    ('Ana', 'Torres', 'ana.torres@demo.com'),
    ('Luis', 'Paredes', 'luis.paredes@demo.com'),
    ('María', 'Castillo', 'maria.castillo@demo.com'),
    ('Jorge', 'Salazar', 'jorge.salazar@demo.com'),
    ('Sofía', 'Vega', 'sofia.vega@demo.com'),
]


class Command(BaseCommand):
    help = 'Carga deportes y participantes de ejemplo para la demostración'

    def handle(self, *args, **options):
        for nombre, descripcion in DEPORTES:
            Deporte.objects.get_or_create(nombre=nombre, defaults={'descripcion': descripcion})
        for nombre, apellido, email in PARTICIPANTES:
            Participante.objects.get_or_create(email=email, defaults={'nombre': nombre, 'apellido': apellido})
        self.stdout.write(self.style.SUCCESS(
            f'Datos demo listos: {Deporte.objects.count()} deportes, '
            f'{Participante.objects.count()} participantes'
        ))
