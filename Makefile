# Raccourcis de développement. Sous Windows, utilisez Git Bash ou `make` via WSL,
# ou copiez directement les commandes `docker compose ...`.

COMPOSE      = docker compose
COMPOSE_DEV  = docker compose -f docker-compose.yml -f docker-compose.dev.yml

.PHONY: up dev build down logs seed migrate makemigrations test lint shell psql createsuperuser

up:                ## Démarre toute la stack (production-like)
	$(COMPOSE) up --build

dev:               ## Démarre la stack en mode dev (hot-reload)
	$(COMPOSE_DEV) up --build

down:              ## Arrête et supprime les conteneurs
	$(COMPOSE) down

clean:             ## Arrête + supprime les volumes (DONNÉES PERDUES)
	$(COMPOSE) down -v

logs:              ## Suit les logs
	$(COMPOSE) logs -f

migrate:           ## Applique les migrations
	$(COMPOSE) run --rm backend python manage.py migrate

makemigrations:    ## Génère les migrations
	$(COMPOSE) run --rm backend python manage.py makemigrations

seed:              ## (Re)charge les données de démonstration
	$(COMPOSE) run --rm backend python manage.py seed_demo

createsuperuser:   ## Crée un super-utilisateur Django
	$(COMPOSE) run --rm backend python manage.py createsuperuser

test:              ## Lance la suite de tests backend
	$(COMPOSE) run --rm backend pytest -q

lint:              ## Vérifie le style (ruff)
	$(COMPOSE) run --rm backend ruff check .

shell:             ## Shell Django
	$(COMPOSE) run --rm backend python manage.py shell

psql:              ## Console PostgreSQL
	$(COMPOSE) exec db psql -U $${POSTGRES_USER} -d $${POSTGRES_DB}
