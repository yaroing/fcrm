#!/usr/bin/env bash
# Restauration de la base PostgreSQL depuis un dump.
# Usage : scripts/restore.sh backup_AAAAMMJJ_HHMMSS.sql
set -euo pipefail
cd "$(dirname "$0")/.."

if [ $# -lt 1 ]; then
  echo "Usage : $0 <fichier.sql>"; exit 1
fi
FILE="$1"
[ -f "$FILE" ] || { echo "Fichier introuvable : $FILE"; exit 1; }

set -a; [ -f .env ] && . ./.env; set +a

echo "→ Restauration de ${FILE}…"
docker compose exec -T db psql -U "${POSTGRES_USER}" "${POSTGRES_DB}" < "${FILE}"
echo "→ OK."
