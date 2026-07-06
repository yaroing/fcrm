# Déploiement

## Prérequis

- Serveur Linux (VPS) avec Docker + Docker Compose.
- Nom de domaine (pour HTTPS en production).

## Étapes

1. Cloner le dépôt sur le serveur.
2. `cp .env.example .env` puis **renseigner des secrets uniques** :
   - `DJANGO_SECRET_KEY`
   - `FIELD_ENCRYPTION_KEY` (clé Fernet — voir README)
   - `POSTGRES_PASSWORD`
   - `DJANGO_SETTINGS_MODULE=config.settings.production`
   - `DJANGO_ALLOWED_HOSTS=votre-domaine.org`
   - `CORS_ALLOWED_ORIGINS=https://votre-domaine.org`
   - `SEED_ENABLED=False` (en production)
3. `docker compose up --build -d`
4. Créer un administrateur réel : `docker compose run --rm backend python manage.py createsuperuser`

## Variables d'environnement clés

Voir `.env.example` (toutes commentées). Les plus sensibles :
`DJANGO_SECRET_KEY`, `FIELD_ENCRYPTION_KEY`, `POSTGRES_PASSWORD`.

> ⚠️ Si `FIELD_ENCRYPTION_KEY` change après que des données chiffrées existent,
> ces données deviennent illisibles. Sauvegardez cette clé précieusement.

## HTTPS / TLS

En production, placez un reverse proxy TLS (Let's Encrypt via certbot, ou Caddy /
Traefik) devant le service `web`, ou ajoutez la gestion des certificats à Nginx.
Les settings de production activent HSTS, cookies sécurisés et redirection HTTPS.

## Sauvegardes

```bash
# Sauvegarde
docker compose exec db pg_dump -U $POSTGRES_USER $POSTGRES_DB > backup_$(date +%F).sql
# Restauration
cat backup.sql | docker compose exec -T db psql -U $POSTGRES_USER $POSTGRES_DB
```

Des scripts `scripts/backup.sh` et `scripts/restore.sh` sont fournis.

## Mise à l'échelle

Cible : ~1 000 feedbacks/jour. Index PostgreSQL sur `tracking_code`, `status`,
`is_sensitive`, `received_at`, `program`, `assigned_to`. Augmenter les workers
Gunicorn (`--workers`) et Celery selon la charge.
