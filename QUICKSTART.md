# Guía de Inicio Rápido

## 🐳 Opción 1: Docker (Más Fácil)

```bash
# Construir e iniciar servicios
docker compose up -d

# Entrenar modelo
curl -X POST "http://localhost:8000/api/train" \
  -H "Content-Type: application/json" \
  -d '{"epochs": 50, "batch_size": 8, "learning_rate": 0.0001}'

# Abrir navegador en http://localhost:3000
```

Ver [DOCKER.md](DOCKER.md) para más detalles.

## 🚀 Opción 2: Instalación Manual

### Configuración Inicial

### 1. Instalar Dependencias

**Backend:**
```bash
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

### 2. Verificar Estructura

Asegúrate de que existan los siguientes archivos:
- `backend/training/training_data/train_pairs.csv`
- `backend/training/vocab/*.txt`
- `backend/verify/test_pairs.csv`

## 🎓 Entrenar el Modelo

### Opción 1: Usando curl

1. Iniciar el servidor:
```bash
cd backend
python main.py
```

2. En otra terminal, entrenar el modelo:
```bash
curl -X POST "http://localhost:8000/api/train" \
  -H "Content-Type: application/json" \
  -d '{
    "epochs": 50,
    "batch_size": 8,
    "learning_rate": 0.0001
  }'
```

**Nota:** Para entrenamiento completo, usar 300 épocas (puede tardar varias horas).

### Opción 2: Script Python

Crear `train_script.py`:
```python
import requests
import json

response = requests.post(
    "http://localhost:8000/api/train",
    json={
        "epochs": 50,
        "batch_size": 8,
        "learning_rate": 0.0001
    }
)
print(json.dumps(response.json(), indent=2))
```

## 🔍 Generar SQL

### Usando curl:
```bash
curl -X POST "http://localhost:8000/api/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "input_text": "show female patients with high lactate values",
    "csv_files": []
  }'
```

### Usando Python:
```python
import requests

response = requests.post(
    "http://localhost:8000/api/generate",
    json={
        "input_text": "show female patients with high lactate values",
        "csv_files": []
    }
)
print(response.json()["generated_sql"])
```

## ✅ Verificar el Modelo

```bash
curl "http://localhost:8000/api/verify"
```

## 🖥️ Usar el Frontend

1. Iniciar backend:
```bash
cd backend
python main.py
```

2. Iniciar frontend (en otra terminal):
```bash
cd frontend
npm run dev
```

3. Abrir navegador en `http://localhost:3000`

## 📝 Notas Importantes

- **Primera vez:** El modelo debe entrenarse antes de generar SQL
- **Tiempo de entrenamiento:** 300 épocas pueden tardar varias horas en CPU
- **Datos:** Los archivos CSV de ejemplo están en `backend/training/training_data/`
- **Checkpoints:** Los modelos entrenados se guardan en `backend/checkpoints/`

## 🐛 Solución de Problemas

### Error: "Modelo no encontrado"
- Entrenar el modelo primero con `/api/train`

### Error: "Vocabulario no encontrado"
- Asegúrate de que existan los archivos en `backend/training/vocab/`

### Error: "No se encontraron datos"
- Verifica que `train_pairs.csv` exista y tenga datos

### El modelo no genera SQL correcto
- Aumentar épocas de entrenamiento
- Verificar que los datos de entrenamiento sean adecuados
- Revisar que el vocabulario contenga los tokens necesarios

