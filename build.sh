#!/usr/bin/env bash
# Script de build para Render.
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate

# Descomenta la siguiente línea la PRIMERA vez que despliegues si quieres
# cargar datos de ejemplo automáticamente (guías, especialistas, etc.):
# python manage.py demo_data
