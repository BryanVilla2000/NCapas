"""
URL configuration for eventos_deportivos project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

from django.conf import settings

# Cada nodo publica solo las rutas de su capa.
if settings.NODE_ROLE == 'negocio':
    # Nodo 2: API JSON de la capa de lógica de negocio
    urlpatterns = [
        path('api/', include('eventos.api_urls')),
    ]
elif settings.NODE_ROLE == 'presentacion':
    # Nodo 1: páginas HTML (capa de presentación)
    urlpatterns = [
        path('admin/', admin.site.urls),
        path('', include('eventos.urls')),
    ]
else:
    # Modo monolito (desarrollo local / tests): todo en un solo proceso
    urlpatterns = [
        path('admin/', admin.site.urls),
        path('api/', include('eventos.api_urls')),
        path('', include('eventos.urls')),
    ]
