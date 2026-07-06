# FCRM Humanitarian Feedback Platform

Plateforme numérique **multicanal de feedback communautaire** open-source (licence MIT),
destinée aux **ONG humanitaires à budget limité**. Elle permet de collecter, classifier,
traiter, suivre, clôturer et analyser les feedbacks, plaintes, questions, suggestions et
appréciations des communautés affectées — dans le respect des principes de **redevabilité
humanitaire (AAP / CHS / IASC)**.

> Prototype développé dans le cadre d'un mémoire de M2 (OUSMANE Souleymane, 2025-2026).
> **Sprint 0 livré** : socle technique complet, déployable en une commande. Les
> fonctionnalités métier sont ajoutées aux Sprints 1 à 4.

---

## Sommaire

- [Fonctionnalités (cible MVP)](#fonctionnalités-cible-mvp)
- [Architecture & stack](#architecture--stack)
- [Démarrage rapide (5 étapes)](#démarrage-rapide-5-étapes)
- [Comptes de démonstration](#comptes-de-démonstration)
- [URLs utiles](#urls-utiles)
- [Mode développement (hot-reload)](#mode-développement-hot-reload)
- [Commandes courantes](#commandes-courantes)
- [Tests](#tests)
- [Sécurité & protection des données](#sécurité--protection-des-données)
- [Documentation](#documentation)
- [Avancement par sprint](#avancement-par-sprint)

---

## Fonctionnalités (cible MVP)

- Formulaire public multilingue (FR/EN, + Hausa), soumission **anonyme** possible
- Identifiant de suivi unique + page de suivi publique sans compte
- Collecte multicanal : web, saisie agent terrain, **SMS simulé** (prêt Twilio/Africa's Talking)
- Classification semi-automatique par règles + **détection des cas sensibles**
- **Module PSEA isolé** (cas sensibles invisibles hors rôles autorisés)
- Workflow de traitement à 5 statuts + clôture **impossible sans réponse**
- Notifications d'accusé de réception et de clôture (simulées en V1)
- Tableau de bord KPI, exports CSV/PDF
- Gestion des rôles, programmes, localisations, SLA, mots-clés
- Déploiement **Docker en une commande**

## Architecture & stack

Architecture 3-tiers : **React SPA** (présentation) → **Django REST API** (logique) →
**PostgreSQL** (données), avec **Redis + Celery** pour l'asynchrone.

| Couche | Technologies |
|--------|--------------|
| Frontend | React 18, TypeScript, Vite, React Router, Axios, React Hook Form, i18next |
| Backend | Python 3.12, Django 5, DRF, SimpleJWT, drf-spectacular |
| Données | PostgreSQL 16, Redis 7 |
| Asynchrone | Celery 5 (+ beat) |
| Infra | Docker Compose, Nginx, Gunicorn, WhiteNoise |

Voir [`docs/architecture.md`](docs/architecture.md) pour le détail.

## Démarrage rapide (5 étapes)

Prérequis : **Docker** + **Docker Compose** installés.

```bash
# 1. Récupérer le projet et s'y placer
cd CFRM

# 2. Créer le fichier d'environnement à partir de l'exemple
cp .env.example .env        # (Windows PowerShell : Copy-Item .env.example .env)

# 3. (Recommandé) générer des secrets uniques et les coller dans .env
#    - DJANGO_SECRET_KEY :
python -c "import secrets;print(secrets.token_urlsafe(50))"
#    - FIELD_ENCRYPTION_KEY :
python -c "from cryptography.fernet import Fernet;print(Fernet.generate_key().decode())"

# 4. Construire et démarrer toute la stack
docker compose up --build

# 5. Ouvrir l'application
#    Frontend : http://localhost
#    API docs : http://localhost/api/schema/swagger-ui/
```

Au premier démarrage, le service `backend` applique automatiquement les migrations,
collecte les fichiers statiques et charge les **données de démonstration**
(si `SEED_ENABLED=True` dans `.env`).

> Sous Windows, lancez ces commandes dans **Git Bash** ou **PowerShell** (la copie de
> fichier diffère, voir le commentaire à l'étape 2).

## Comptes de démonstration

> ⚠️ **Environnement local uniquement.** Ces comptes ont des mots de passe connus ;
> ne jamais les utiliser en production.

| Rôle | Identifiant | Mot de passe |
|------|-------------|--------------|
| Administrateur | `admin` | `Admin12345!` |
| Superviseur | `superviseur` | `Demo12345!` |
| Gestionnaire | `gestionnaire` | `Demo12345!` |
| Agent terrain | `agent` | `Demo12345!` |
| Point focal PSEA | `psea` | `Demo12345!` |

(Modifiables dans `.env`.) Connexion via **http://localhost/admin/login**.

## URLs utiles

| Ressource | URL |
|-----------|-----|
| Application (SPA) | http://localhost |
| Formulaire public | http://localhost/feedback/new |
| Suivi public | http://localhost/feedback/track |
| Connexion admin | http://localhost/admin/login |
| Documentation API (Swagger) | http://localhost/api/schema/swagger-ui/ |
| Schéma OpenAPI | http://localhost/api/schema/ |
| Admin Django | http://localhost/django-admin/ |
| Santé du service | http://localhost/api/health/ |

## Mode développement (hot-reload)

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

- Backend Django en `runserver` (auto-reload), accessible sur http://localhost:8000
- Frontend Vite avec HMR sur http://localhost:5173

## Commandes courantes

Avec `make` (Git Bash / WSL) ou en copiant les commandes `docker compose` équivalentes :

```bash
make up              # démarre la stack
make dev             # démarre en mode dev
make seed            # recharge les données de démo
make test            # lance les tests backend
make migrate         # applique les migrations
make down            # arrête les conteneurs
make clean           # arrête + supprime les volumes (DONNÉES PERDUES)
```

## Tests

```bash
docker compose run --rm backend pytest -q
```

**49 tests** (collecte, classification, workflow, RBAC, isolation PSEA, clôture,
dashboard, exports, administration, intégration) — **couverture backend ≈ 90 %**
(objectif BNF-M01 ≥ 70 % dépassé).

## Sécurité & protection des données

- Authentification **JWT** ; mots de passe hachés (PBKDF2/Django).
- **RBAC vérifié côté serveur** sur chaque endpoint (jamais uniquement côté frontend).
- **Découplage identité / contenu** : données personnelles dans une table `Submitter`
  séparée, avec champs `name`/`phone`/`email` **chiffrés** (Fernet).
- **Isolation PSEA** : les cas `is_sensitive=True` sont exclus des querysets standard et
  réservés aux rôles `PSEA_FOCAL_POINT` et `ADMIN`.
- Consentement explicite requis si des données personnelles sont fournies.
- Conservation des données configurable (`DATA_RETENTION_MONTHS`).

Détails dans [`docs/security.md`](docs/security.md).

## Documentation

| Document | Contenu |
|----------|---------|
| [`docs/architecture.md`](docs/architecture.md) | Architecture 3-tiers, modèle de données, modules |
| [`docs/api.md`](docs/api.md) | Endpoints REST par sprint |
| [`docs/deployment.md`](docs/deployment.md) | Déploiement, variables, sauvegardes, HTTPS |
| [`docs/user-guide.md`](docs/user-guide.md) | Guide par rôle utilisateur |
| [`docs/security.md`](docs/security.md) | RBAC, PSEA, chiffrement, RGPD, revue de sécurité |
| [`docs/conformity.md`](docs/conformity.md) | Checklist conformité AAP/CHS/IASC + couverture MVP |
| [`docs/demo.md`](docs/demo.md) | Scénario de démonstration pas-à-pas |

## Avancement par sprint

- [x] **Sprint 0 — Initialisation** : structure, Docker, modèles + migrations, RBAC, seed, login.
- [x] **Sprint 1 — Collecte & classification** : formulaire public multilingue, soumission anonyme, tracking code + page de suivi, saisie agent, classification par règles + détection sensible, SMS simulé, accusés de réception simulés.
- [x] **Sprint 2 — Traitement, PSEA, clôture** : liste/détail admin (exclusion PSEA), workflow de statuts, assignation, réponse, **clôture bloquée sans réponse**, module PSEA isolé (confirm/reclassify/note/close neutre), réouverture, notifications de clôture simulées, audit trail.
- [x] **Sprint 3 — Reporting & administration** : tableau de bord KPI (volume, SLA, clôture, retard, délai moyen, par type/programme, tendance 8 sem.), exports CSV/PDF (sensibles exclus), administration users/programmes/localisations/SLA/mots-clés (cloisonnée par organisation).
- [x] **Sprint 4 — Tests, sécurité, documentation** : couverture ≈ 90 % (49 tests), revue de sécurité, checklist de conformité AAP/CHS/IASC, guide de démo, documentation finalisée.

**Prototype V1 complet.**

---

Licence : **MIT**.
