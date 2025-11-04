#!/bin/bash

# Script para entrenar el modelo y verificar que funciona

echo "🚀 Entrenando modelo NL2SQL..."
echo ""

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Verificar que el backend está corriendo
echo "1️⃣ Verificando que el backend está corriendo..."
if ! curl -s http://localhost:8000/api/health > /dev/null; then
    echo -e "${RED}❌ Backend no está corriendo${NC}"
    echo "Ejecuta: docker compose up -d"
    exit 1
fi
echo -e "${GREEN}✅ Backend está corriendo${NC}"
echo ""

# Entrenar con pocas épocas para prueba rápida
echo "2️⃣ Iniciando entrenamiento de prueba (10 épocas)..."
echo "   Esto tomará unos minutos..."
echo ""

TRAIN_RESPONSE=$(curl -s -X POST "http://localhost:8000/api/train" \
  -H "Content-Type: application/json" \
  -d '{
    "epochs": 10,
    "batch_size": 4,
    "learning_rate": 0.0001
  }')

if echo "$TRAIN_RESPONSE" | grep -q "success"; then
    echo -e "${GREEN}✅ Entrenamiento completado exitosamente${NC}"
    echo ""
    echo "Respuesta del servidor:"
    echo "$TRAIN_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$TRAIN_RESPONSE"
else
    echo -e "${RED}❌ Error en el entrenamiento${NC}"
    echo "Respuesta: $TRAIN_RESPONSE"
    echo ""
    echo "Verifica los logs: docker compose logs backend"
    exit 1
fi
echo ""

# Verificar que se creó el vocabulario
echo "3️⃣ Verificando archivos generados..."
if [ -f "backend/checkpoints/vocab_map.pth" ]; then
    echo -e "${GREEN}✅ Vocabulario guardado${NC}"
else
    echo -e "${YELLOW}⚠️  Vocabulario no encontrado${NC}"
fi

# Buscar el checkpoint más reciente
LATEST_CHECKPOINT=$(find backend/checkpoints -name "model_epoch*.pth" -type f | sort -V | tail -1)
if [ -n "$LATEST_CHECKPOINT" ]; then
    echo -e "${GREEN}✅ Modelo guardado: $(basename $LATEST_CHECKPOINT)${NC}"
else
    echo -e "${YELLOW}⚠️  Modelo no encontrado${NC}"
fi
echo ""

# Probar generación de SQL
echo "4️⃣ Probando generación de SQL..."
echo "   Consulta: 'show patients with high lactate'"
echo ""

GENERATE_RESPONSE=$(curl -s -X POST "http://localhost:8000/api/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "input_text": "show patients with high lactate",
    "csv_files": []
  }')

if echo "$GENERATE_RESPONSE" | grep -q "generated_sql"; then
    echo -e "${GREEN}✅ Generación de SQL exitosa${NC}"
    echo ""
    echo "SQL generado:"
    echo "$GENERATE_RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('generated_sql', 'N/A'))" 2>/dev/null || echo "Ver respuesta completa abajo"
    echo ""
    echo "Respuesta completa:"
    echo "$GENERATE_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$GENERATE_RESPONSE"
else
    echo -e "${YELLOW}⚠️  La generación podría no haber funcionado correctamente${NC}"
    echo "Respuesta: $GENERATE_RESPONSE"
    echo ""
    echo "Nota: El modelo podría necesitar más entrenamiento para generar SQL válido"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}✅ Prueba completada${NC}"
echo ""
echo "📝 Próximos pasos:"
echo "   • Para entrenamiento completo (300 épocas), ejecuta:"
echo "     curl -X POST http://localhost:8000/api/train -H 'Content-Type: application/json' -d '{\"epochs\": 300}'"
echo ""
echo "   • Abre el frontend: http://localhost:3000"
echo "   • Ver logs en tiempo real: docker compose logs -f backend"
echo ""

