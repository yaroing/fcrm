#!/bin/sh
set -e

# Entrypoint commun à l'image backend (utilisé par backend, celery, celery-beat).
# Les migrations / collectstatic / seed ne tournent QUE si RUN_MIGRATIONS=1,
# pour éviter que plusieurs conteneurs migrent simultanément au démarrage.

if [ "${RUN_MIGRATIONS:-0}" = "1" ]; then
  echo "[entrypoint] Génération et application des migrations…"
  python manage.py makemigrations --no-input
  python manage.py migrate --no-input

  echo "[entrypoint] Collecte des fichiers statiques…"
  python manage.py collectstatic --no-input --clear

  if [ "${SEED_ENABLED:-False}" = "True" ]; then
    echo "[entrypoint] Chargement des données de démonstration…"
    python manage.py seed_demo || echo "[entrypoint] seed_demo a échoué (peut-être déjà chargé) — on continue."
  fi
else
  echo "[entrypoint] RUN_MIGRATIONS!=1 : démarrage sans migration (worker/beat)."
fi

echo "[entrypoint] Lancement : $*"
exec "$@"
