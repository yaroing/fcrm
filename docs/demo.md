# Guide de démonstration

Scénario complet pour présenter le prototype (≈ 10 min). Prérequis : la stack
tourne (`docker compose up --build`) et le seed est chargé.

Comptes (local uniquement) : `admin`/`Admin12345!`, et `superviseur`,
`gestionnaire`, `agent`, `psea` / `Demo12345!`.

## 1. Collecte publique (communauté)

1. Ouvrir **http://localhost/feedback/new**.
2. Choisir « Plainte », un programme, écrire un message, rester **anonyme**, envoyer.
3. Noter le **code de suivi** affiché (ex. `ONG-2026-0628-XXXX`).
4. Tester la règle de consentement : choisir « partager mes contacts », renseigner un
   téléphone, **décocher** le consentement → l'envoi est refusé avec un message clair.

## 2. Suivi public

1. Aller sur **http://localhost/feedback/track/** et saisir le code de suivi.
2. Le statut s'affiche (stepper) ; la réponse apparaîtra après clôture.

## 3. Détection automatique d'un cas sensible

1. Soumettre un nouveau feedback dont le message contient un mot-clé sensible
   (ex. « abus »).
2. Ce cas est **automatiquement isolé** : il n'apparaîtra pas dans la file standard.

## 4. Traitement d'un cas standard (gestionnaire)

1. Se connecter sur **http://localhost/admin/login** avec `gestionnaire`.
2. **Feedbacks** : filtrer, ouvrir le cas créé à l'étape 1.
3. Changer le statut (En analyse → … → Traité).
4. Tenter de **clôturer sans réponse** → bloqué. Saisir une réponse puis clôturer.
5. Le module PSEA n'est pas visible pour ce rôle.

## 5. Assignation & supervision (superviseur)

1. Se connecter avec `superviseur`.
2. Ouvrir un cas, **assigner** à un gestionnaire (le statut passe à Assigné).
3. Consulter le **tableau de bord** (KPI, tendance, par programme).

## 6. Module PSEA (point focal)

1. Se connecter avec `psea`.
2. **Module PSEA** : ouvrir le cas sensible de l'étape 3.
3. **Confirmer**, ajouter une note interne, puis **clôturer** : le message envoyé est
   neutre (« …conformément à nos procédures »), sans détail du traitement.
4. Démontrer le **reclassement** d'un faux positif (le cas repart vers le flux standard).

## 7. Administration (admin)

1. Se connecter avec `admin`.
2. **Paramètres** → créer un programme, un mot-clé sensible, configurer un SLA, créer
   un utilisateur (mot de passe haché), désactiver un compte.
3. **Tableau de bord** → **Export CSV** et **Export PDF** (les cas sensibles sont exclus).
4. Sur le module PSEA, l'admin a un accès **lecture seule** (audit).

## Points clés à souligner

- Boucle de retour **obligatoire** (pas de clôture sans réponse).
- **Isolation PSEA** de bout en bout (collecte → traitement → clôture → notification).
- **Anonymat** et **consentement** respectés ; données perso chiffrées et découplées.
- **Traçabilité** complète (audit trail) et **multi-tenant** cloisonné.
- Déploiement **une commande**, **90 % de couverture de tests**.
