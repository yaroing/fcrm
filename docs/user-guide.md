# Guide utilisateur

## Pour les communautés (public, sans compte)

- **Donner un avis** : http://localhost/feedback/new — choisir le type de message,
  le programme, écrire le message. Possibilité de rester **anonyme**. Un **code de
  suivi** est affiché après l'envoi : à conserver.
- **Suivre un message** : http://localhost/feedback/track — saisir le code de suivi
  pour voir le statut et la réponse de l'équipe.

> (Formulaire et suivi pleinement fonctionnels à partir du Sprint 1.)

## Pour le personnel (avec compte)

Connexion : http://localhost/admin/login

| Rôle | Ce que vous pouvez faire |
|------|--------------------------|
| **Agent terrain** | Saisir des feedbacks reçus en personne ; consulter vos propres cas. |
| **Gestionnaire** | Consulter, classifier, traiter et répondre aux cas non sensibles ; clôturer (réponse obligatoire). |
| **Superviseur** | Superviser les délais/SLA, assigner, exporter. |
| **Point focal PSEA** | Accéder au module PSEA isolé ; traiter les cas sensibles. |
| **Administrateur** | Gérer utilisateurs, rôles, programmes, localisations, SLA, mots-clés. |

## Règles métier importantes

- Un cas ne peut pas être **clôturé sans réponse** enregistrée.
- Les **cas sensibles** n'apparaissent jamais dans les listes standard : ils sont
  réservés au point focal PSEA (et à l'admin en lecture).
- Chaque action (changement de statut, assignation, réponse) est **tracée**.

## Connexion (Sprint 0)

Le Sprint 0 fournit déjà la **connexion** et la navigation par rôle. Les écrans de
traitement, le tableau de bord et le module PSEA s'activent aux sprints suivants
(les pages affichent un message « à venir » en attendant).
