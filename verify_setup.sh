#!/bin/bash

# Script para verificar que el sistema NL2SQL está funcionando correctamente

echo "🔍 Verificando sistema NL2SQL..."
echo ""

# Colores para output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. Verificar que los contenedores están corriendo
echo "1️⃣ Verificando contenedores..."
if docker compose ps | grep -q "Up"; then
    echo -e "${GREEN}✅ Contenedores están corriendo${NC}"
    docker compose ps
else
    echo -e "${RED}❌ Contenedores no están corriendo${NC}"
    echo "Ejecuta: docker compose up -d"
    exit 1
fi
echo ""

# 2. Verificar salud del backend
echo "2️⃣ Verificando salud del backend..."
HEALTH_RESPONSE=$(curl -s http://localhost:8000/api/health 2>/dev/null)
if [ $? -eq 0 ] && echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    echo -e "${GREEN}✅ Backend está saludable${NC}"
    echo "Respuesta: $HEALTH_RESPONSE"
else
    echo -e "${RED}❌ Backend no responde${NC}"
    echo "Verifica los logs: docker compose logs backend"
    exit 1
fi
echo ""

# 3. Verificar que el frontend responde
echo "3️⃣ Verificando frontend..."
FRONTEND_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000 2>/dev/null)
if [ "$FRONTEND_RESPONSE" = "200" ]; then
    echo -e "${GREEN}✅ Frontend está respondiendo${NC}"
    echo "Abre http://localhost:3000 en tu navegador"
else
    echo -e "${YELLOW}⚠️  Frontend podría no estar listo (código: $FRONTEND_RESPONSE)${NC}"
fi
echo ""

# 4. Verificar que existen los datos de entrenamiento
echo "4️⃣ Verificando datos de entrenamiento..."
if [ -f "backend/training/training_data/train_pairs.csv" ]; then
    TRAIN_LINES=$(wc -l < backend/training/training_data/train_pairs.csv)
    echo -e "${GREEN}✅ Archivo de entrenamiento encontrado${NC}"
    echo "   Líneas: $TRAIN_LINES"
else
    echo -e "${RED}❌ Archivo de entrenamiento no encontrado${NC}"
    exit 1
fi
echo ""

# 5. Verificar vocabulario
echo "5️⃣ Verificando vocabularios..."
VOCAB_COUNT=$(find backend/training/vocab -name "*.txt" 2>/dev/null | wc -l)
if [ "$VOCAB_COUNT" -gt 0 ]; then
    echo -e "${GREEN}✅ Vocabularios encontrados ($VOCAB_COUNT archivos)${NC}"
else
    echo -e "${RED}❌ Vocabularios no encontrados${NC}"
    exit 1
fi
echo ""

# 6. Verificar si el modelo ya está entrenado
echo "6️⃣ Verificando modelos entrenados..."
if [ -f "backend/checkpoints/model_epoch300.pth" ] || [ -f "backend/checkpoints/vocab_map.pth" ]; then
    echo -e "${YELLOW}⚠️  Modelo existente encontrado${NC}"
    echo "   Si quieres reentrenar, elimina los archivos .pth en backend/checkpoints/"
else
    echo -e "${YELLOW}ℹ️  No hay modelo entrenado aún${NC}"
    echo "   Necesitas entrenar el modelo primero"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}✅ Verificación completada${NC}"
echo ""
echo "📝 Próximos pasos:"
echo "   1. Entrenar modelo: make train (o ver instrucciones abajo)"
echo "   2. Probar generación: curl -X POST http://localhost:8000/api/generate ..."
echo "   3. Abrir frontend: http://localhost:3000"
echo ""

