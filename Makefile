# Makefile para facilitar el uso de Docker Compose

.PHONY: up down build rebuild logs clean help

# Iniciar todos los servicios
up:
	docker compose up -d

# Detener todos los servicios
down:
	docker compose down

# Construir imágenes
build:
	docker compose build

# Reconstruir imágenes sin caché
rebuild:
	docker compose build --no-cache

# Ver logs
logs:
	docker compose logs -f

# Ver logs de un servicio específico
logs-backend:
	docker compose logs -f backend

logs-frontend:
	docker compose logs -f frontend

# Detener y eliminar contenedores, volúmenes e imágenes
clean:
	docker compose down -v --rmi all

# Reiniciar servicios
restart:
	docker compose restart

# Ver estado de servicios
status:
	docker compose ps

# Ejecutar comando en backend
backend-exec:
	docker compose exec backend bash

# Entrenar modelo (ejemplo rápido)
train:
	@echo "Entrenando modelo con 10 épocas (prueba rápida)..."
	@curl -X POST "http://localhost:8000/api/train" \
	  -H "Content-Type: application/json" \
	  -d '{"epochs": 10, "batch_size": 4, "learning_rate": 0.0001}' | python3 -m json.tool || echo "Error en entrenamiento"

# Entrenar modelo completo (300 épocas)
train-full:
	@echo "Entrenando modelo completo (300 épocas)..."
	@curl -X POST "http://localhost:8000/api/train" \
	  -H "Content-Type: application/json" \
	  -d '{"epochs": 300, "batch_size": 16, "learning_rate": 0.0001}' | python3 -m json.tool || echo "Error en entrenamiento"

# Verificar sistema
verify:
	@./verify_setup.sh

# Probar entrenamiento
test:
	@./test_training.sh

# Ayuda
help:
	@echo "Comandos disponibles:"
	@echo "  make up          - Iniciar todos los servicios"
	@echo "  make down        - Detener todos los servicios"
	@echo "  make build       - Construir imágenes"
	@echo "  make rebuild     - Reconstruir imágenes sin caché"
	@echo "  make logs        - Ver logs de todos los servicios"
	@echo "  make logs-backend - Ver logs del backend"
	@echo "  make logs-frontend - Ver logs del frontend"
	@echo "  make clean       - Limpiar todo (contenedores, volúmenes, imágenes)"
	@echo "  make restart     - Reiniciar servicios"
	@echo "  make status      - Ver estado de servicios"
	@echo "  make backend-exec - Abrir shell en backend"
	@echo "  make train       - Entrenar modelo (10 épocas - prueba rápida)"
	@echo "  make train-full  - Entrenar modelo completo (300 épocas)"
	@echo "  make verify      - Verificar sistema completo"
	@echo "  make test        - Probar entrenamiento y generación"

