# 🐳 Guía de Docker

Esta guía explica cómo usar la aplicación NL2SQL con Docker Compose.

## 📋 Requisitos Previos

- Docker instalado (versión 20.10 o superior)
- Docker Compose instalado (versión 2.0 o superior)

Verificar instalación:
```bash
docker --version
docker compose version
```

## 🚀 Inicio Rápido

### 1. Construir e Iniciar Servicios

```bash
docker compose up -d
```

Esto construirá las imágenes y levantará ambos servicios:
- **Backend**: `http://localhost:8000`
- **Frontend**: `http://localhost:3000`

### 2. Ver Logs

```bash
# Todos los servicios
docker compose logs -f

# Solo backend
docker compose logs -f backend

# Solo frontend
docker compose logs -f frontend
```

### 3. Detener Servicios

```bash
docker compose down
```

## 🛠️ Comandos Útiles

### Usando Make (recomendado)

```bash
# Iniciar
make up

# Detener
make down

# Construir imágenes
make build

# Ver logs
make logs

# Limpiar todo
make clean

# Ver ayuda
make help
```

### Usando Docker Compose directamente

```bash
# Construir imágenes
docker compose build

# Iniciar servicios
docker compose up -d

# Detener servicios
docker compose down

# Ver estado
docker compose ps

# Reconstruir sin caché
docker compose build --no-cache

# Reiniciar servicios
docker compose restart
```

## 🎓 Entrenar el Modelo

### Opción 1: Desde el contenedor

```bash
# Entrar al contenedor del backend
docker compose exec backend bash

# Dentro del contenedor, usar curl o Python
python -c "
import requests
import json
response = requests.post('http://localhost:8000/api/train', json={
    'epochs': 50,
    'batch_size': 8,
    'learning_rate': 0.0001
})
print(json.dumps(response.json(), indent=2))
"
```

### Opción 2: Desde el host

```bash
curl -X POST "http://localhost:8000/api/train" \
  -H "Content-Type: application/json" \
  -d '{
    "epochs": 50,
    "batch_size": 8,
    "learning_rate": 0.0001
  }'
```

### Opción 3: Usando Make

```bash
make train
```

## 📁 Persistencia de Datos

Los siguientes directorios están montados como volúmenes para persistir datos:

- `./backend/checkpoints/` - Modelos entrenados (`.pth`)
- `./backend/training/` - Datos de entrenamiento
- `./backend/verify/` - Resultados de verificación

Esto significa que aunque elimines los contenedores, los modelos y datos se conservan.

## 🔧 Configuración

### Variables de Entorno

Puedes crear un archivo `.env` para configurar variables:

```env
# Backend
BACKEND_PORT=8000
PYTHONUNBUFFERED=1

# Frontend
FRONTEND_PORT=3000
```

### Cambiar Puertos

Edita `docker-compose.yml`:

```yaml
services:
  backend:
    ports:
      - "8001:8000"  # Cambiar puerto del host
  frontend:
    ports:
      - "3001:80"    # Cambiar puerto del host
```

## 🐛 Solución de Problemas

### Los servicios no inician

1. Verificar que los puertos estén libres:
```bash
lsof -i :8000
lsof -i :3000
```

2. Ver logs de errores:
```bash
docker compose logs
```

### El modelo no se encuentra

1. Verificar que el directorio de checkpoints existe:
```bash
ls -la backend/checkpoints/
```

2. Entrenar el modelo primero (ver sección "Entrenar el Modelo")

### Frontend no se conecta al backend

1. Verificar que ambos servicios estén corriendo:
```bash
docker compose ps
```

2. Verificar configuración de nginx:
```bash
docker compose exec frontend cat /etc/nginx/conf.d/default.conf
```

### Reconstruir desde cero

```bash
# Detener y eliminar todo
docker compose down -v

# Reconstruir sin caché
docker compose build --no-cache

# Iniciar
docker compose up -d
```

## 📊 Health Checks

Los servicios tienen health checks configurados:

- **Backend**: Verifica `/api/health` cada 30 segundos
- **Frontend**: Verifica que nginx responda

Ver estado de health:
```bash
docker compose ps
```

## 🔄 Actualizar Código

Si cambias el código:

1. **Solo backend o frontend**:
```bash
docker compose restart backend  # o frontend
```

2. **Cambios en dependencias**:
```bash
docker compose build backend  # o frontend
docker compose up -d
```

3. **Cambios estructurales importantes**:
```bash
docker compose down
docker compose build --no-cache
docker compose up -d
```

## 🧹 Limpieza

### Limpiar contenedores y volúmenes

```bash
docker compose down -v
```

### Limpiar todo (incluyendo imágenes)

```bash
docker compose down -v --rmi all
```

### Limpiar sistema Docker completo

```bash
docker system prune -a --volumes
```

⚠️ **Cuidado**: Esto eliminará todas las imágenes y volúmenes no utilizados del sistema.

## 📝 Notas

- Los checkpoints del modelo se guardan en `./backend/checkpoints/` y persisten entre reinicios
- El frontend se construye con un build multi-stage para optimizar tamaño
- Los health checks ayudan a Docker a saber cuándo los servicios están listos
- El frontend usa nginx para servir archivos estáticos y hacer proxy al backend

## 🎯 Próximos Pasos

1. Iniciar servicios: `docker compose up -d`
2. Entrenar modelo: Ver sección "Entrenar el Modelo"
3. Abrir frontend: `http://localhost:3000`
4. Generar SQL: Usar la interfaz web

