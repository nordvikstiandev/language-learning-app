# Shortcuts for common development commands. Run `make` to list them.

DC := docker compose
# Run as your own user, so files the container creates (like migrations) aren't owned by root
AS_ME := -u $(shell id -u):$(shell id -g)

.DEFAULT_GOAL := help
.PHONY: help up down build restart logs ps shell psql migrate migration downgrade db-status test frontend frontend-local install

help: ## Show this list of commands
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

# --- Docker ---

up: ## Start all services in the background
	$(DC) up -d

down: ## Stop all services
	$(DC) down

build: ## Rebuild images and start (after changing requirements.txt or package.json)
	$(DC) up -d --build

restart: ## Recreate the backend container (fixes an empty /app after Docker restarts)
	$(DC) up -d --force-recreate backend

logs: ## Follow logs: make logs, or one service: make logs s=backend
	$(DC) logs -f $(s)

ps: ## Show which services are running
	$(DC) ps

shell: ## Open a shell inside the backend container
	$(DC) exec backend bash

psql: ## Open a psql prompt in the dev database
	$(DC) exec db sh -c 'psql -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'

# --- Database (Alembic) ---

migrate: ## Apply all pending migrations
	$(DC) exec $(AS_ME) backend alembic upgrade head

migration: ## Generate a migration from model changes: make migration m="add settings table"
	@test -n "$(m)" || (echo 'Usage: make migration m="describe the change"' && exit 1)
	$(DC) exec $(AS_ME) backend alembic revision --autogenerate -m "$(m)"

downgrade: ## Undo the most recent migration
	$(DC) exec $(AS_ME) backend alembic downgrade -1

db-status: ## Show the current migration and the migration history
	$(DC) exec backend alembic current
	$(DC) exec backend alembic history

# --- Tests ---

test: ## Run backend tests. Extra pytest args: make test a="-k review -v"
	$(DC) exec $(AS_ME) backend pytest $(a)

# --- Frontend ---

frontend: ## Start the frontend in Docker at http://localhost:5173
	$(DC) up -d frontend
	@echo "Frontend running at http://localhost:5173"

frontend-local: ## Run the frontend with your local Node instead of Docker
	$(DC) stop frontend
	cd frontend && npm run dev

# --- Setup ---

install: ## Install dependencies locally, for VS Code (Python venv and npm)
	backend/venv/bin/pip install -r backend/requirements.txt
	cd frontend && npm install