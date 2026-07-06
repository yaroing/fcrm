#!/usr/bin/env bash
# Sauvegarde de la base PostgreSQL.
set -euo pipefail
cd "$(dirname "$0")/.."

# Charge les variables (.env) pour POSTGRES_USER / POSTGRES_DB
set -a; [ -f .env ] && . ./.env; set +a

OUT="backup_$(date +%Y%m%d_%H%M%S).sql"
echo "→ Sauvegarde vers ${OUT}"
docker compose exec -T db pg_dump -U "${POSTGRES_USER}" "${POSTGRES_DB}" > "${OUT}"
echo "→ OK : ${OUT}"
