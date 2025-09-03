#!/bin/bash

echo "[NEREUS] Iniciando entorno de pruebas (modo desarrollo)..."

# Cargar entorno
export COMPOSE_FILE=compose.dev.v19.3.34.yml

# Verificar docker-compose instalado
if ! command -v docker-compose &> /dev/null; then
    echo "[ERROR] docker-compose no está instalado."
    exit 1
fi

# Subir servicios en modo detached
docker-compose up -d

echo "[NEREUS] Todos los servicios han sido lanzados. Verifique salud con:"
echo "docker ps"
echo "curl http://localhost:<puerto>/health  # para cada app/servicio"

