#!/bin/bash

# ========================================
# LISER - SCRIPT DE INSTALACIÓN PASO 1
# ========================================
# Este script configura el entorno de desarrollo
# con las mejoras de seguridad y autenticación
# ========================================

echo "🚀 Iniciando configuración de Liser - Paso 1: Seguridad y Autenticación"
echo ""

# Colores para output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# ========================================
# 1. VERIFICAR ENTORNO VIRTUAL
# ========================================
echo "📦 Paso 1: Verificando entorno virtual..."

if [ ! -d "venv" ]; then
    echo "${YELLOW}⚠️  No se encontró entorno virtual. Creando...${NC}"
    python3 -m venv venv
    echo "${GREEN}✅ Entorno virtual creado${NC}"
else
    echo "${GREEN}✅ Entorno virtual encontrado${NC}"
fi

# Activar entorno virtual
source venv/bin/activate

# ========================================
# 2. INSTALAR DEPENDENCIAS
# ========================================
echo ""
echo "📚 Paso 2: Instalando dependencias..."

pip install --upgrade pip
pip install -r requirements.txt

echo "${GREEN}✅ Dependencias instaladas${NC}"

# ========================================
# 3. VERIFICAR ARCHIVO .env
# ========================================
echo ""
echo "🔐 Paso 3: Configurando variables de entorno..."

if [ ! -f ".env" ]; then
    echo "${YELLOW}⚠️  No se encontró archivo .env${NC}"
    echo "Copiando desde .env.example..."
    cp .env.example .env
    
    # Generar SECRET_KEY aleatorio
    echo ""
    echo "${YELLOW}Generando SECRET_KEY aleatorio...${NC}"
    SECRET_KEY=$(python3 -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
    
    # Reemplazar en .env
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' "s|SECRET_KEY=.*|SECRET_KEY=$SECRET_KEY|" .env
    else
        # Linux
        sed -i "s|SECRET_KEY=.*|SECRET_KEY=$SECRET_KEY|" .env
    fi
    
    echo "${GREEN}✅ Archivo .env creado con SECRET_KEY aleatorio${NC}"
    echo "${RED}⚠️  IMPORTANTE: Edita .env y configura tu base de datos${NC}"
else
    echo "${GREEN}✅ Archivo .env encontrado${NC}"
fi

# ========================================
# 4. CREAR DIRECTORIO DE LOGS
# ========================================
echo ""
echo "📝 Paso 4: Creando directorios necesarios..."

mkdir -p logs
mkdir -p media
mkdir -p static
mkdir -p staticfiles

echo "${GREEN}✅ Directorios creados${NC}"

# ========================================
# 5. MIGRACIONES
# ========================================
echo ""
echo "🗄️  Paso 5: Aplicando migraciones..."

python manage.py makemigrations
python manage.py migrate

echo "${GREEN}✅ Migraciones aplicadas${NC}"

# ========================================
# 6. CREAR SITIO PARA ALLAUTH
# ========================================
echo ""
echo "🌐 Paso 6: Configurando sitio para django-allauth..."

python manage.py shell << EOF
from django.contrib.sites.models import Site
site = Site.objects.get_current()
site.domain = 'localhost:8000'
site.name = 'Liser'
site.save()
print("✅ Sitio configurado: localhost:8000")
EOF

# ========================================
# 7. CREAR SUPERUSUARIO
# ========================================
echo ""
echo "👤 Paso 7: Crear superusuario (admin)"
echo "${YELLOW}Si ya existe un superusuario, puedes saltarte este paso${NC}"
echo ""

python manage.py createsuperuser

# ========================================
# 8. VERIFICACIÓN FINAL
# ========================================
echo ""
echo "🔍 Paso 8: Verificando instalación..."

python manage.py check

# ========================================
# 9. RESUMEN
# ========================================
echo ""
echo "${GREEN}════════════════════════════════════════${NC}"
echo "${GREEN}✅ INSTALACIÓN COMPLETADA - PASO 1${NC}"
echo "${GREEN}════════════════════════════════════════${NC}"
echo ""
echo "📋 Próximos pasos:"
echo ""
echo "1. ${YELLOW}Edita el archivo .env${NC} con tu configuración:"
echo "   - Configura tu base de datos MySQL (o usa SQLite para desarrollo)"
echo "   - Configura el email (opcional, usa console backend por defecto)"
echo ""
echo "2. ${YELLOW}Copiar los templates de autenticación:${NC}"
echo "   - Copia account_login.html a templates/account/"
echo "   - Copia account_signup.html a templates/account/"
echo "   - Copia account_logout.html a templates/account/"
echo ""
echo "3. ${YELLOW}Actualizar archivos existentes:${NC}"
echo "   - Reemplaza liser2/settings.py con el nuevo settings.py"
echo "   - Reemplaza liser2/urls.py con el nuevo urls.py"
echo "   - Reemplaza lists/views_htmx.py con el nuevo views_htmx.py"
echo "   - Reemplaza templates/partials/header.html con el nuevo header.html"
echo ""
echo "4. ${YELLOW}Iniciar el servidor:${NC}"
echo "   python manage.py runserver"
echo ""
echo "5. ${YELLOW}Acceder a:${NC}"
echo "   - Admin: http://localhost:8000/admin/"
echo "   - Login: http://localhost:8000/accounts/login/"
echo "   - Registro: http://localhost:8000/accounts/signup/"
echo "   - Editor: http://localhost:8000/editor/"
echo ""
echo "${GREEN}════════════════════════════════════════${NC}"
echo ""
echo "${YELLOW}⚠️  IMPORTANTE - SEGURIDAD:${NC}"
echo "1. Añade .env a tu .gitignore (ya está en el nuevo .gitignore)"
echo "2. NUNCA subas .env al repositorio"
echo "3. En producción, cambia DEBUG=False en .env"
echo "4. En producción, configura ALLOWED_HOSTS correctamente"
echo ""
echo "${GREEN}¡Listo! 🎉${NC}"
