# Architecture

## Vue d'ensemble (3-tiers)

```
┌──────────────────────────────────────────────────────────┐
│ PRÉSENTATION — React SPA (TypeScript, Vite)               │
│   Formulaire public · Suivi · Admin · Dashboard · PSEA    │
│   Servi par Nginx (build statique) ; proxie /api → backend│
├──────────────────────────────────────────────────────────┤
│ LOGIQUE — Django REST Framework (Gunicorn)                │
│   Auth JWT · RBAC · classification · workflow · KPI       │
│   Tâches async : Celery + Redis (SMS/email, SLA, purge)   │
├──────────────────────────────────────────────────────────┤
│ DONNÉES — PostgreSQL 16                                    │
│   Découplage identité (Submitter chiffré) / contenu       │
└──────────────────────────────────────────────────────────┘
```

## Services Docker

| Service | Rôle |
|---------|------|
| `db` | PostgreSQL 16 (volume `pgdata`) |
| `redis` | Broker Celery |
| `backend` | API Django + Gunicorn ; exécute migrations/seed (RUN_MIGRATIONS=1) |
| `celery` | Worker tâches asynchrones |
| `celery-beat` | Planificateur (SLA horaire, purge) |
| `web` | Image multi-stage : build React → Nginx (SPA + reverse proxy) |

## Découpage des apps Django

| App | Responsabilité |
|-----|----------------|
| `core` | BaseModel (UUID + timestamps), enums FR, pagination, permissions RBAC, mixins multi-tenant & isolation PSEA, seed |
| `accounts` | `Organization` (multi-tenant), `User` custom (rôle), auth JWT (`/login`, `/refresh`, `/logout`, `/me`) |
| `programs` | `Program`, `Location`, `SLAConfig`, `ResponseTemplate` |
| `classification` | `Keyword` (sensible + catégorie), moteur de règles |
| `feedbacks` | `Feedback`, `Submitter`, `CaseAction`, `Response`, `Referral`, `Attachment`, machine à états |
| `notifications` | `Notification`, tâches Celery (simulées en V1) |
| `psea` | ViewSet isolé des cas sensibles (Sprint 2) |
| `dashboard` | KPI / agrégations (Sprint 3) |
| `reporting` | Exports CSV/PDF (Sprint 3) |
| `webhooks` | Webhook SMS simulé / prêt Twilio (Sprint 1) |

## Décisions d'architecture

1. **Codes enum en français** (`RECU`, `EN_ANALYSE`, …) stockés en base ; libellés
   traduits côté frontend via i18n.
2. **Multi-tenant** : table `Organization` ; tous les modèles métier portent un FK
   `organization`. Le `OrganizationScopedQuerysetMixin` filtre chaque queryset sur
   l'organisation de l'utilisateur connecté.
3. **Isolation PSEA** par double barrière : permission DRF (`IsPSEAOrAdmin`) **et**
   filtrage de queryset (`ExcludeSensitiveMixin` exclut `is_sensitive=True` partout
   sauf dans le ViewSet PSEA).
4. **Classification rule-based** (pas de ML) : transparence + maintenance par des
   équipes non spécialistes.

## Modèle de données (entités clés)

`Organization 1—N User/Program/Location/Feedback/Keyword/SLAConfig`
`Feedback 1—1 Submitter (chiffré)` · `Feedback 1—N CaseAction (audit immuable)` ·
`Feedback 1—1 Response` · `Feedback 1—N Referral/Attachment/Notification`.

Voir les modèles dans `backend/apps/*/models.py`.
