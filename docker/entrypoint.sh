#!/bin/sh
# Arranque de los nodos Django según NODE_ROLE.
set -e

case "$NODE_ROLE" in
  negocio)
    echo "[NODO 2 NEGOCIO] Aplicando migraciones en el Nodo 3 (PostgreSQL)..."
    python manage.py migrate --noinput
    python manage.py cargar_datos_demo
    if [ -n "$DJANGO_SUPERUSER_USERNAME" ]; then
      python manage.py createsuperuser --noinput 2>/dev/null || true
    fi
    echo "[NODO 2 NEGOCIO] API escuchando en :8001/api/"
    exec python manage.py runserver 0.0.0.0:8001
    ;;
  presentacion)
    echo "[NODO 1 PRESENTACION] Web escuchando en :8000 -> usa la API $NEGOCIO_API_URL"
    exec python manage.py runserver 0.0.0.0:8000
    ;;
  *)
    exec "$@"
    ;;
esac
