#!/usr/bin/env bash
# Installation automatisée : prépare .env et démarre la stack.
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  echo "→ Création de .env à partir de .env.example"
  cp .env.example .env
  echo "→ Pensez à générer des secrets uniques (DJANGO_SECRET_KEY, FIELD_ENCRYPTION_KEY)."
fi

echo "→ Construction et démarrage des conteneurs…"
docker compose up --build -d

echo "→ Terminé. Application : http://localhost"
echo "  API docs : http://localhost/api/schema/swagger-ui/"
