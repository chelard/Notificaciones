#!/bin/bash

# Script de despliegue para Yape Receipt Validator API

echo "================================================"
echo "Yape Receipt Validator - Deploy Script"
echo "================================================"
echo ""

# Colores para output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Verificar si Python está instalado
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 no está instalado${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python encontrado: $(python3 --version)${NC}"

# Verificar si existe el archivo .env
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠ Archivo .env no encontrado${NC}"
    echo "Copiando .env.example a .env..."
    cp .env.example .env
    echo -e "${YELLOW}⚠ Por favor, edita .env y agrega tu GEMINI_API_KEY${NC}"
    echo "  Obtén tu API key en: https://aistudio.google.com/app/apikey"
    echo ""
    read -p "¿Has configurado tu API key en .env? (s/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Ss]$ ]]; then
        echo -e "${RED}✗ Por favor, configura tu API key primero${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}✓ Archivo .env encontrado${NC}"

# Crear entorno virtual si no existe
if [ ! -d "venv" ]; then
    echo "Creando entorno virtual..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Entorno virtual creado${NC}"
else
    echo -e "${GREEN}✓ Entorno virtual ya existe${NC}"
fi

# Activar entorno virtual
echo "Activando entorno virtual..."
source venv/bin/activate

# Instalar dependencias
echo "Instalando dependencias..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencias instaladas correctamente${NC}"
else
    echo -e "${RED}✗ Error al instalar dependencias${NC}"
    exit 1
fi

# Crear directorio de uploads si no existe
mkdir -p uploads
echo -e "${GREEN}✓ Directorio de uploads verificado${NC}"

echo ""
echo "================================================"
echo "Instalación completada"
echo "================================================"
echo ""
echo "Para iniciar el servidor ejecuta:"
echo "  source venv/bin/activate"
echo "  python run.py"
echo ""
echo "O simplemente:"
echo "  ./start.sh"
echo ""
echo "Documentación disponible en:"
echo "  http://localhost:8000/docs"
echo ""
