#!/bin/bash

# Script para iniciar el backend

cd backend

# Verificar si existe el entorno virtual
if [ ! -d "venv" ]; then
    echo "Creando entorno virtual..."
    python3 -m venv venv
fi

# Activar entorno virtual
source venv/bin/activate

# Instalar dependencias si no están instaladas
if [ ! -f ".deps_installed" ]; then
    echo "Instalando dependencias..."
    pip install -r requirements.txt
    touch .deps_installed
fi

# Iniciar servidor
echo "Iniciando servidor backend en http://localhost:8000"
uvicorn main:app --reload --host 0.0.0.0 --port 8000

