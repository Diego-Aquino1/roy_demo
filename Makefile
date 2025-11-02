.PHONY: help build up down logs clean dev

help: ## Muestra esta ayuda
	@echo "Comandos disponibles:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

build: ## Construye las imágenes Docker
	docker-compose build

up: ## Inicia los contenedores en modo producción
	docker-compose up -d

dev: ## Inicia los contenedores en modo desarrollo
	docker-compose -f docker-compose.dev.yml up

down: ## Detiene los contenedores
	docker-compose down

logs: ## Muestra los logs de los contenedores
	docker-compose logs -f

clean: ## Limpia contenedores, volúmenes e imágenes
	docker-compose down -v
	docker system prune -f

restart: ## Reinicia los contenedores
	docker-compose restart

