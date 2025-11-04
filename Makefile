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

# Entrenar modelo (ejemplo)
train:
	docker compose exec backend python -c "import requests; import json; print(json.dumps(requests.post('http://localhost:8000/api/train', json={'epochs': 50, 'batch_size': 8, 'learning_rate': 0.0001}).json(), indent=2))"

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
	@echo "  make train       - Entrenar modelo (ejemplo)"

