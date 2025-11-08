#!/bin/bash

# Script para iniciar el servidor

echo "Iniciando Yape Receipt Validator API..."

# Verificar si existe el entorno virtual
if [ ! -d "venv" ]; then
    echo "Error: Entorno virtual no encontrado"
    echo "Ejecuta primero: ./deploy.sh"
    exit 1
fi

# Verificar si existe .env
if [ ! -f ".env" ]; then
    echo "Error: Archivo .env no encontrado"
    echo "Copia .env.example a .env y configura tu GEMINI_API_KEY"
    exit 1
fi

# Activar entorno virtual
source venv/bin/activate

# Iniciar servidor
python run.py
