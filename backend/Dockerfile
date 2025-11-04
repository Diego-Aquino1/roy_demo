# Dockerfile para el backend NL2SQL
# Basado en Python 3.10 con soporte para PyTorch

FROM python:3.10-slim

# Instalar dependencias del sistema necesarias para PyTorch, NumPy y curl (para healthcheck)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Establecer directorio de trabajo
WORKDIR /app

# Copiar archivos de requisitos
COPY requirements.txt .

# Instalar dependencias Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código del backend
COPY backend/ ./backend/

# Crear directorios necesarios
RUN mkdir -p backend/checkpoints backend/verify/results

# Cambiar al directorio backend para imports relativos
WORKDIR /app/backend

# Exponer puerto
EXPOSE 8000

# Comando por defecto (ejecutar desde backend/)
CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]

