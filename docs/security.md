# Sécurité & protection des données

## Authentification & autorisation

- **JWT** (djangorestframework-simplejwt) : access (30 min) + refresh (1 j, rotation).
- Mots de passe hachés (PBKDF2 par défaut Django) ; validateurs de robustesse actifs.
- **RBAC strict côté serveur** : chaque endpoint protégé par une classe de permission
  (`apps/core/permissions.py`). Le frontend ne fait que masquer l'UI — il ne constitue
  jamais la barrière de sécurité.

## Cinq rôles

| Rôle | Cas standard | Cas sensibles (PSEA) | Admin |
|------|--------------|----------------------|-------|
| ADMIN | complet | lecture/audit | configuration complète |
| SUPERVISEUR | lecture/modif/clôture | aucun | rapports, SLA |
| GESTIONNAIRE | traitement des cas assignés | aucun | aucun |
| AGENT_TERRAIN | création + ses propres cas | aucun | aucun |
| PSEA_FOCAL_POINT | — | complet | aucun |

## Isolation PSEA (double barrière)

1. **Permission** : endpoints `/feedbacks/psea/` réservés à `IsPSEAOrAdmin`.
2. **Queryset** : `ExcludeSensitiveMixin` exclut `is_sensitive=True` de TOUTES les vues
   standard ; seul le ViewSet PSEA accède aux cas sensibles.
3. **Notifications** : aucun contenu de plainte sensible n'est inclus dans les
   notifications (message neutre uniquement).
4. **Exports** : les exports standards excluent `is_sensitive=True` par défaut.
5. **Clôture PSEA** : message neutre imposé
   (« Votre signalement a été reçu et traité conformément à nos procédures. »).

## Protection des données personnelles

- **Découplage identité / contenu** : `Submitter` (table séparée) porte
  `name`/`phone`/`email`, **chiffrés** au repos (Fernet, `django-encrypted-model-fields`).
- **Soumission anonyme** possible ; aucune identification du bénéficiaire imposée.
- **Consentement** explicite requis si des données personnelles sont fournies.
- **Conservation** configurable (`DATA_RETENTION_MONTHS`, défaut 24) ; tâche de purge
  planifiée (Celery beat) à activer.

## Transport & en-têtes

- HTTPS/TLS recommandé en production (HSTS, cookies `Secure`, redirection activés dans
  `settings/production.py`).
- CORS restreint aux origines déclarées (`CORS_ALLOWED_ORIGINS`).
- Validation stricte des entrées (serializers DRF) ; pagination obligatoire.

## Journalisation

Les actions sensibles passent par le logger `fcrm.audit`. Le modèle `CaseAction`
constitue un **audit trail immuable** (aucune modification/suppression via l'API).

## À durcir avant production

- Générer `DJANGO_SECRET_KEY` et `FIELD_ENCRYPTION_KEY` uniques.
- `SEED_ENABLED=False`, supprimer les comptes de démo.
- Activer 2FA admin (TOTP) — prévu post-V1.
- Revue de pénétration basique des accès non autorisés par rôle.

## Revue de sécurité (Sprint 4)

Revue manuelle réalisée sur l'ensemble du périmètre V1. Synthèse :

| Domaine | Contrôle | État |
|---------|----------|------|
| Authentification | JWT (access 30 min, refresh 1 j rotation) ; mots de passe hachés (PBKDF2) | ✅ |
| Autorisation | Permissions DRF par endpoint **+** filtrage queryset par rôle/org | ✅ (49 tests, dont RBAC & PSEA) |
| Isolation PSEA | Double barrière ; notifications neutres ; exports excluent les sensibles | ✅ testé |
| Multi-tenant | Tous les querysets filtrés par `organization` ; accès cross-org → 404 | ✅ testé |
| Données perso | Table `Submitter` séparée ; `name/phone/email` chiffrés (Fernet) | ✅ |
| Injection SQL | ORM Django exclusivement ; aucune requête brute | ✅ |
| Mass assignment | Serializers à champs explicites ; PATCH limité à type/catégorie/priorité | ✅ |
| Validation entrées | Serializers ; **longueur des messages bornée (5000)** ; pagination obligatoire | ✅ |
| Anti-abus | Throttle anonyme 60/min (public) **+ 10/min sur le login (anti-force brute)** ; upload limité (Nginx 8 Mo + validation 5 Mo/type) | ✅ |
| Robustesse | Error Boundary React (pas d'écran blanc) ; healthchecks Docker `backend`/`web` ; rotation complète du refresh token | ✅ |
| Intégration continue | Workflow CI (pytest + couverture, build + tests frontend) | ✅ `.github/workflows/ci.yml` |
| Transport | HTTPS/HSTS/cookies sécurisés activés en `settings.production` | ✅ (à mettre derrière TLS) |
| CORS | Restreint aux origines déclarées | ✅ |

### Risques résiduels (documentés)

1. **Webhook SMS non signé** (`/webhooks/sms/`) : en V1 simulé, l'endpoint accepte les
   requêtes non signées (protégé seulement par le throttle). **Avant production** :
   activer la validation de signature (X-Twilio-Signature) — emplacement marqué `TODO`
   dans `apps/webhooks/views.py`.
2. **Révocation des access tokens** : la déconnexion invalide le refresh token (si
   `token_blacklist` installé) mais l'access token reste valide jusqu'à expiration
   (≤ 30 min). Acceptable pour le MVP.
3. **Clé de chiffrement** : la rotation de `FIELD_ENCRYPTION_KEY` rend les données
   chiffrées existantes illisibles — prévoir une procédure de rotation.
