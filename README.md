# NL2SQL Clinical System

Sistema completo de conversión de lenguaje natural a SQL (NL2SQL) enfocado en el dominio clínico (EHR/ICU), implementado desde cero usando **PyTorch** y **NumPy** como únicas librerías externas para el modelo.

## 🎯 Características Principales

- ✅ Modelo Transformer encoder-decoder implementado desde cero (tipo BART)
- ✅ Soporte para información tabular al estilo TaBERT
- ✅ Manejo de consultas largas, complejas y con errores ortográficos
- ✅ Soporte para múltiples tablas CSV simultáneamente
- ✅ Generación de SQL complejo con JOINs, GROUP BY, WHERE, etc.
- ✅ Entrenamiento configurable (por defecto 300 épocas)
- ✅ Código completamente documentado con comentarios explicativos

## 📁 Estructura del Proyecto

```
nl2sql_app/
├── backend/
│   ├── main.py                 # Punto de entrada del servidor
│   ├── app.py                  # Aplicación FastAPI principal
│   ├── model/                  # Modelo Transformer
│   │   ├── clinic_nl2sql.py    # Modelo principal NL2SQL
│   │   ├── transformer_block.py # Bloques encoder-decoder
│   │   ├── positional_encoding.py # Encoding posicional
│   │   ├── noise_augmentation.py # Aumentación de datos
│   │   └── utils.py            # Utilidades (tokenización, CSV, etc.)
│   ├── routes/                 # Endpoints de la API
│   │   ├── train.py            # Entrenamiento del modelo
│   │   ├── generate_sql.py     # Generación de SQL
│   │   └── verify_model.py     # Verificación y evaluación
│   ├── training/               # Datos de entrenamiento
│   │   ├── training_data/      # Pares (query, SQL)
│   │   └── vocab/              # Archivos de vocabulario
│   ├── checkpoints/            # Modelos guardados
│   └── verify/                 # Datos de prueba
└── frontend/                   # Aplicación React
    ├── src/
    │   ├── components/         # Componentes React
    │   ├── pages/              # Páginas
    │   └── styles/             # Estilos
    └── package.json
```

## 🚀 Instalación

### Opción 1: Docker (Recomendado)

```bash
# Construir e iniciar todos los servicios
docker compose up -d

# Ver logs
docker compose logs -f
```

**¡Listo!** La aplicación estará disponible en:
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`

Ver [DOCKER.md](DOCKER.md) para más detalles.

### Opción 2: Instalación Manual

#### Backend

```bash
cd backend
pip install -r ../requirements.txt
```

#### Frontend

```bash
cd frontend
npm install
```

## 📖 Uso

### Con Docker

```bash
# Iniciar servicios
docker compose up -d

# Entrenar modelo (desde el host)
curl -X POST "http://localhost:8000/api/train" \
  -H "Content-Type: application/json" \
  -d '{"epochs": 50, "batch_size": 8, "learning_rate": 0.0001}'

# O usar Make
make train
```

### Sin Docker

### 1. Entrenar el Modelo

```bash
# Desde el directorio backend
python -m uvicorn app:app --reload

# O usar el script main.py
python main.py
```

Luego, hacer una petición POST a `/api/train`:

```bash
curl -X POST "http://localhost:8000/api/train" \
  -H "Content-Type: application/json" \
  -d '{
    "epochs": 300,
    "batch_size": 16,
    "learning_rate": 0.0001
  }'
```

### 2. Generar SQL

```bash
curl -X POST "http://localhost:8000/api/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "input_text": "show female patients with high lactate and troponin values",
    "csv_files": ["patients.csv", "admissions.csv", "lab_results.csv"]
  }'
```

### 3. Verificar el Modelo

```bash
curl "http://localhost:8000/api/verify"
```

### 4. Frontend

```bash
cd frontend
npm run dev
```

Abrir `http://localhost:3000` en el navegador.

## 🔧 Configuración

### Parámetros de Entrenamiento

- `epochs`: Número de épocas (default: 300)
- `batch_size`: Tamaño del batch (default: 16)
- `learning_rate`: Tasa de aprendizaje (default: 0.0001)
- `device`: Dispositivo ("cpu" o "cuda")

### Límites del Sistema

- Máximo 8 tablas simultáneas
- Máximo 50 MB por archivo CSV
- Máximo 200 columnas por tabla
- Longitud máxima de secuencia: 512 tokens

## 📝 Formato de Datos

### Datos de Entrenamiento

CSV con columnas: `natural_query`, `sql_query`

```csv
natural_query,sql_query
"Show patients with high lactate","SELECT p.patient_id, l.lactate FROM patients p JOIN lab_results l ON p.patient_id=l.patient_id WHERE l.lactate>2;"
```

### Archivos CSV de Tablas

Los CSV deben tener encabezados en la primera fila. El sistema detecta automáticamente relaciones basándose en columnas que terminan en `_id`.

## 🧠 Arquitectura del Modelo

El modelo implementa:

1. **Encoder**: Procesa consultas en lenguaje natural
2. **Decoder**: Genera SQL token por token
3. **Multi-Head Attention**: Mecanismo de atención
4. **Positional Encoding**: Encoding posicional sinusoidal
5. **Table-Aware Embeddings**: Enriquecimiento con información de tablas

## 📚 Documentación

Todo el código está documentado con comentarios explicativos que cubren:

- Arquitectura del modelo
- Proceso de entrenamiento
- Sistema de tokenización
- Generación de SQL
- Manejo de múltiples tablas
- Detección de relaciones

## 🎓 Características Técnicas

- **Sin librerías de NLP**: Todo implementado desde cero
- **Teacher Forcing**: Durante entrenamiento para eficiencia
- **Beam Search**: Para generación (configurable)
- **Robustez**: Maneja errores ortográficos mediante aumentación de datos
- **Multitabla**: Detecta relaciones automáticamente

## 📄 Licencia

Este proyecto es de uso educativo/académico.

## 🤝 Contribuciones

Este es un proyecto de demostración. Las mejoras y sugerencias son bienvenidas.
