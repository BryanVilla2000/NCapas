"""Rutas de la API del Nodo 2 (Capa de Lógica de Negocio)"""
from django.urls import path
from . import api

app_name = 'api'

urlpatterns = [
    path('salud/', api.salud, name='salud'),
    path('deportes/', api.deportes, name='deportes'),
    path('participantes/', api.participantes, name='participantes'),
    path('equipos/', api.equipos, name='equipos'),
    path('equipos/<int:pk>/', api.equipo_detalle, name='equipo_detalle'),
    path('equipos/<int:pk>/jugadores/', api.equipo_jugadores, name='equipo_jugadores'),
]
