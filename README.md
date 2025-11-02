# NL2SQL - Sistema de Generación de Consultas SQL

Sistema completo de generación de consultas SQL a partir de lenguaje natural, utilizando modelos Transformer especializados (TaBERT + BART).

## 🎯 Características

- **Procesamiento de Lenguaje Natural**: Convierte consultas en texto natural a SQL estructurado
- **Análisis de CSV**: Procesa archivos CSV y extrae esquemas automáticamente
- **Modelos Avanzados**: Utiliza TaBERT para comprensión tabular y BART para generación de SQL
- **Interfaz Web Moderna**: UI limpia y profesional con React y TailwindCSS
- **API REST**: Backend robusto con FastAPI

## 📁 Estructura del Proyecto

```
roy_demo/
├── backend/                  # Backend FastAPI
│   ├── main.py              # API principal
│   ├── sql_generator.py     # Lógica de generación SQL
│   ├── requirements.txt     # Dependencias Python
│   ├── Dockerfile           # Docker para backend
│   └── .env.example         # Ejemplo de configuración
├── frontend/                # Frontend React + Vite
│   ├── src/
│   │   ├── App.jsx          # Componente principal
│   │   ├── main.jsx         # Punto de entrada
│   │   └── components/
│   │       └── SQLGenerator.jsx  # Componente de generación
│   ├── package.json         # Dependencias Node
│   ├── Dockerfile           # Docker para producción
│   ├── Dockerfile.dev       # Docker para desarrollo
│   ├── nginx.conf           # Configuración Nginx
│   └── vite.config.js       # Configuración Vite
├── docker-compose.yml       # Docker Compose (producción)
├── docker-compose.dev.yml   # Docker Compose (desarrollo)
└── README.md
```

## 🚀 Instalación y Configuración

### 🐳 Opción 1: Docker Compose (Recomendado)

La forma más sencilla de ejecutar la aplicación es usando Docker Compose:

#### Producción:
```bash
docker-compose up --build
```

#### Desarrollo (con hot-reload):
```bash
docker-compose -f docker-compose.dev.yml up --build
```

**Nota**: La primera vez que ejecutes, Docker descargará las imágenes y los modelos (puede tardar varios minutos y requerir varios GB de espacio).

La aplicación estará disponible en:
- **Frontend**: `http://localhost:3000`
- **Backend**: `http://localhost:8000`

Para detener los contenedores:
```bash
docker-compose down
```

Para ver los logs:
```bash
docker-compose logs -f
```

### 💻 Opción 2: Instalación Local

#### Backend

1. **Crear entorno virtual**:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

2. **Instalar dependencias**:
```bash
pip install -r requirements.txt
```

**Nota**: La primera vez que ejecutes la aplicación, los modelos TaBERT y BART se descargarán automáticamente (puede tardar varios minutos y requerir varios GB de espacio).

3. **Ejecutar el servidor**:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

El backend estará disponible en `http://localhost:8000`

#### Frontend

1. **Instalar dependencias**:
```bash
cd frontend
npm install
```

2. **Ejecutar el servidor de desarrollo**:
```bash
npm run dev
```

El frontend estará disponible en `http://localhost:3000`

## 💻 Uso

1. Abre el navegador en `http://localhost:3000`
2. Ingresa una consulta en lenguaje natural en el campo de texto
   - Ejemplo: "Muéstrame los pacientes mayores de 60 años que tuvieron fiebre alta y fueron dados de alta este mes"
3. Sube un archivo CSV con los datos estructurados
4. Haz clic en "Generar SQL"
5. El sistema procesará la consulta y mostrará el SQL generado

## 📊 Formato del CSV

El CSV debe tener columnas que representen los datos. Ejemplo:

```csv
nombre,edad,temperatura,fecha_alta,diagnostico
Juan Pérez,65,39.2,2024-01-15,Gripe
María González,58,37.8,2024-01-20,Resfriado
Carlos López,72,39.5,2024-01-18,Fiebre alta
```

## 🔧 Requisitos del Sistema

### Para Docker:
- **Docker**: 20.10 o superior
- **Docker Compose**: 2.0 o superior
- **RAM**: Mínimo 8GB (recomendado 16GB para modelos grandes)
- **Espacio en disco**: ~15GB (imágenes Docker + modelos)
- **GPU**: Opcional pero recomendada para procesamiento más rápido

### Para instalación local:
- **Python**: 3.8 o superior
- **Node.js**: 18 o superior
- **RAM**: Mínimo 8GB (recomendado 16GB para modelos grandes)
- **Espacio en disco**: ~10GB para modelos descargados
- **GPU**: Opcional pero recomendada para procesamiento más rápido

## 📝 Endpoints de la API

### POST /generate_sql

Genera una consulta SQL a partir de lenguaje natural y un CSV.

**Parámetros** (multipart/form-data):
- `nl_query` (string): Consulta en lenguaje natural
- `csv_file` (file): Archivo CSV

**Respuesta**:
```json
{
  "status": "success",
  "generated_sql": "SELECT nombre, edad, temperatura FROM csv_data WHERE edad > 60 AND temperatura > 38;"
}
```

## 🧠 Modelos Utilizados

- **TaBERT** (`facebook/tabert-base`): Comprensión semántica de estructuras tabulares
- **BART** (`facebook/bart-large` o `bart-base`): Generación de lenguaje estructurado (SQL)

## ⚠️ Notas Importantes

1. **Primera ejecución**: La descarga de modelos puede tardar varios minutos
2. **Memoria**: Los modelos requieren bastante RAM. Si tienes problemas, considera usar modelos más pequeños
3. **Precisión**: La generación de SQL es aproximada. Siempre revisa el SQL generado antes de ejecutarlo
4. **Fallback**: Si los modelos fallan, el sistema usa un generador basado en reglas simples

## 🐛 Solución de Problemas

### Error: "CUDA out of memory"
- Usa CPU en lugar de GPU: Los modelos se cargarán automáticamente en CPU si no hay GPU disponible
- Reduce el tamaño del CSV o procesa menos filas a la vez

### Error: "Model not found"
- Verifica tu conexión a internet para la descarga inicial
- Los modelos se guardan en `~/.cache/huggingface/`

### Frontend no se conecta al backend
- Verifica que el backend esté ejecutándose en el puerto 8000
- Revisa la configuración de CORS en `backend/main.py`
- En Docker, asegúrate de que ambos servicios estén en la misma red

### Problemas con Docker
- **Contenedores no inician**: Verifica que los puertos 3000 y 8000 estén libres
- **Modelos no se descargan**: Asegúrate de tener conexión a internet
- **Memoria insuficiente**: Aumenta la memoria asignada a Docker en la configuración
- **Permisos denegados**: En Linux, puede ser necesario agregar tu usuario al grupo docker

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.
