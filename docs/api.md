# API REST

Base : `/api/v1/` · Format : JSON · Auth : JWT (`Authorization: Bearer <access>`)
· Pagination : `?page=&page_size=` (20 par défaut).

Documentation interactive : **`/api/schema/swagger-ui/`** · Schéma : `/api/schema/`.

## Disponible (Sprint 0)

| Méthode | Endpoint | Auth | Description |
|---------|----------|------|-------------|
| POST | `/api/v1/auth/login/` | — | Obtient `{access, refresh}` |
| POST | `/api/v1/auth/refresh/` | — | Renouvelle l'access token |
| POST | `/api/v1/auth/logout/` | ✓ | Invalide le refresh token |
| GET | `/api/v1/auth/me/` | ✓ | Profil de l'utilisateur connecté |
| GET | `/api/health/` | — | Santé du service (API + DB) |
| POST | `/api/v1/feedbacks/` | — | Soumission publique (web). Body JSON ou **multipart** (champ `attachment` : image/PDF ≤ 5 Mo). → `{tracking_code}` |
| POST | `/api/v1/feedbacks/agent/` | ✓ AGENT+ | Saisie agent terrain (channel AGENT, created_by) |
| GET | `/api/v1/feedbacks/track/{tracking_code}/` | — | Suivi public d'un feedback |
| GET | `/api/v1/public/programs/` | — | Programmes actifs (formulaire) |
| GET | `/api/v1/public/locations/` | — | Localisations actives |
| POST | `/api/v1/sms/simulate/` | — | Simule un SMS entrant. Body : `{sender, body, language?}` |
| POST | `/api/v1/webhooks/sms/` | — | Webhook SMS (format Twilio `From`/`Body`) |

> Org publique résolue via `?org_slug=` / en-tête `X-Org-Slug`, sinon org par défaut.
> Règles : consentement obligatoire si contact fourni ; détection sensible →
> `is_sensitive=true` + priorité CRITICAL + alerte PSEA neutre.

### Sprint 2 — Traitement des cas (auth, cas NON sensibles)

| Méthode | Endpoint | Rôles | Description |
|---------|----------|-------|-------------|
| GET | `/api/v1/admin/feedbacks/` | GEST., SUPER., ADMIN | Liste paginée + filtres `status, feedback_type, priority, program, assigned_to, date_from, date_to, search` (sensibles exclus) |
| GET | `/api/v1/admin/feedbacks/{id}/` | idem | Détail + historique + réponse + auteur (contact selon rôle) |
| PATCH | `/api/v1/admin/feedbacks/{id}/` | idem | (Re)classification (`feedback_type, category, priority`) — journalisée |
| POST | `.../{id}/transition/` | idem | `{status, note?}` — validé par la machine à états |
| POST | `.../{id}/assign/` | SUPER., ADMIN | `{user_id}` → passe en ASSIGNE + notifie |
| POST | `.../{id}/respond/` | idem | `{content}` — enregistre une réponse |
| POST | `.../{id}/close/` | idem | `{response_content}` — **bloqué si vide ou si non TRAITE** ; notifie l'auteur |
| POST | `.../{id}/refer/` | idem | Référencement externe. Body : `{service_name, contact?, notes?, consent_documented?}` |
| POST | `.../{id}/reopen/` | SUPER., ADMIN | Réouvre un cas clôturé |
| GET | `.../{id}/actions/` | idem | Audit trail du cas |
| GET | `.../{id}/attachments/{att}/download/` | idem | Téléchargement contrôlé d'une pièce jointe (cas non sensibles) |
| GET | `.../assignees/` | idem | Personnel assignable |
| GET | `/api/v1/response-templates/` | connecté | Modèles de réponse actifs (insertion dans la réponse) |
| GET | `/api/v1/feedbacks/psea/{id}/attachments/{att}/download/` | PSEA, ADMIN | Téléchargement d'une pièce jointe d'un cas sensible |

**Tâches planifiées (Celery beat) :** `check_sla_overdue` (toutes les heures — alerte neutre aux responsables des cas en retard) et `purge_expired_data` (quotidienne — suppression au-delà de `DATA_RETENTION_MONTHS`).

**Notifications :** `NOTIFICATIONS_MODE=SIMULATED` (défaut) ou `REAL` (envoi email réel via le backend SMTP Django ; SMS réel hors V1). Les pièces jointes ne sont jamais exposées par URL média : leur téléchargement passe par un endpoint contrôlé (RBAC + isolation PSEA).

### Module PSEA — cas sensibles (isolé)

| Méthode | Endpoint | Rôles | Description |
|---------|----------|-------|-------------|
| GET | `/api/v1/feedbacks/psea/` | PSEA, ADMIN | Liste des cas sensibles (isolée) |
| GET | `/api/v1/feedbacks/psea/{id}/` | PSEA, ADMIN | Détail confidentiel |
| POST | `.../{id}/confirm/` | PSEA | Confirme le cas sensible |
| POST | `.../{id}/reclassify/` | PSEA | Faux positif → flux standard |
| POST | `.../{id}/note/` | PSEA | Note interne confidentielle |
| POST | `.../{id}/close/` | PSEA | Clôture sécurisée (message neutre imposé) |

> ADMIN = lecture/audit seule sur PSEA (les mutations sont réservées au point focal).

### Sprint 3 — Reporting & administration

| Méthode | Endpoint | Rôles | Description |
|---------|----------|-------|-------------|
| GET | `/api/v1/dashboard/summary/` | SUPER., ADMIN | KPI (total, SLA, clôture, retard, délai moyen, par type/canal/statut ; `sensitive_count` ADMIN) |
| GET | `/api/v1/dashboard/trends/` | SUPER., ADMIN | Tendance hebdomadaire (8 semaines) |
| GET | `/api/v1/dashboard/by-type/` · `by-program/` · `sla/` | SUPER., ADMIN | Répartitions & SLA |
| GET | `/api/v1/exports/feedbacks.csv` | SUPER., ADMIN | Export CSV (sensibles exclus ; `?include_personal=true` ADMIN) |
| GET | `/api/v1/exports/feedbacks.pdf` | SUPER., ADMIN | Rapport PDF (KPI) |
| GET/POST/PATCH/DELETE | `/api/v1/admin/users/` | ADMIN | DELETE = désactivation ; mot de passe haché |
| GET/POST/PATCH/DELETE | `/api/v1/admin/programs/` · `locations/` · `sla/` · `response-templates/` | ADMIN | Configuration ONG |
| GET/POST/PATCH/DELETE | `/api/v1/admin/sensitive-keywords/` | ADMIN | Mots-clés de classification / sensibles |

Tous les endpoints d'administration sont cloisonnés par organisation.

## Règles d'accès (RBAC)

| Endpoint | Rôles autorisés |
|----------|-----------------|
| `/feedbacks/` (admin) | GESTIONNAIRE, SUPERVISEUR, ADMIN |
| `/feedbacks/psea/` | PSEA_FOCAL_POINT, ADMIN |
| `/admin/users`, `/settings/*` | ADMIN |
| Soumission publique | aucune (anonyme) |

Le contrôle est appliqué côté serveur par les classes de permission
(`backend/apps/core/permissions.py`) **et** le filtrage de queryset.
