#!/bin/bash

# Script para iniciar el frontend

cd frontend

# Verificar si node_modules existe
if [ ! -d "node_modules" ]; then
    echo "Instalando dependencias..."
    npm install
fi

# Iniciar servidor de desarrollo
echo "Iniciando servidor frontend en http://localhost:3000"
npm run dev

