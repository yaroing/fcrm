# Checklist de conformité (AAP / CHS / IASC) & couverture MVP

Ce document met en correspondance les exigences normatives et le cahier des charges
(Chapitres 2-3 du mémoire) avec leur implémentation et leur vérification.

## 1. Principes de redevabilité humanitaire (AAP)

| Principe | Standard | Implémentation | Statut |
|----------|----------|----------------|--------|
| Accessibilité des canaux | CHS Eng. 4, IASC FCRM Std | Formulaire web public sans compte, multilingue FR/EN, SMS simulé, saisie agent | ✅ |
| Confidentialité | Talk to Loop, RGPD | Découplage identité/contenu ; champs perso chiffrés ; isolation PSEA | ✅ |
| Consentement explicite | RGPD, IASC | Consentement obligatoire si contact fourni (validé serveur) | ✅ testé |
| Protection des données | IASC FCRM Std | Table `Submitter` séparée + Fernet ; conservation configurable | ✅ |
| Séparation des plaintes sensibles | AAP Task Force, PSEA | Module PSEA isolé (double barrière) ; sensibles exclus des listes/exports | ✅ testé |
| Traçabilité complète | UNICEF CFM | `tracking_code` unique + audit trail immuable (`CaseAction`) | ✅ testé |
| Traitement des plaintes | CHS Eng. 5 | Workflow 5 statuts + assignation + réponse | ✅ testé |
| Clôture de la boucle | IFRC Module 2 St.5, CHS 5.2 | **Clôture impossible sans réponse** + notification auteur | ✅ testé |
| Reporting / apprentissage | IASC Cadre AAP R3/R6 | Tableau de bord KPI + exports CSV/PDF | ✅ testé |
| Do No Harm | IASC, Talk to Loop | Clôture PSEA neutre ; notifications sans contenu sensible | ✅ testé |

## 2. User stories MUST (Chapitre 2)

| US | Intitulé | Statut |
|----|----------|--------|
| US-01 | Soumettre un feedback sans compte | ✅ |
| US-02 | Rester anonyme | ✅ |
| US-03 | Saisie rapide agent terrain | ✅ |
| US-04 | Voir les feedbacks par priorité (liste + filtres + SLA) | ✅ |
| US-05 | Assigner un cas + notification | ✅ |
| US-06 | Accès PSEA isolé | ✅ |
| US-07 | Répondre avant clôture | ✅ |
| US-08 | Tableau de bord KPI + export | ✅ |
| US-09 | Gérer les comptes/rôles | ✅ |
| US-10 | Configurer les SLA | ✅ |

## 3. Besoins non fonctionnels (extrait)

| Réf. | Exigence | Statut |
|------|----------|--------|
| BNF-S02 | Mots de passe hachés | ✅ PBKDF2 |
| BNF-S04 | RBAC vérifié côté serveur sur chaque endpoint | ✅ (permissions + queryset) |
| BNF-PD01 | Données perso séparées du contenu | ✅ table `Submitter` |
| BNF-PD03 | Consentement explicite | ✅ |
| BNF-PO01 | Déploiement en une commande | ✅ `docker compose up --build` |
| BNF-M01 | Couverture tests ≥ 70 % backend | ✅ **90 %** (49 tests) |
| BNF-P03 | Index PostgreSQL clés | ✅ tracking_code, status, is_sensitive, received_at, program, assigned_to |

## 4. Règles métier critiques (vérifiées par tests)

- `tracking_code` unique → `test_tracking_codes_are_unique`
- Statut initial RECU ; transitions contrôlées → `test_valid_transition`, `test_invalid_transition_rejected`
- Clôture exige une réponse → `test_close_blocked_without_response`
- Sensibles invisibles hors PSEA → `test_list_excludes_sensitive`, `test_sensitive_feedback_full_isolation_flow`
- Endpoints PSEA réservés PSEA/ADMIN → `test_non_psea_roles_forbidden`
- Exports excluent les sensibles → `test_csv_excludes_sensitive`
- Admin = lecture seule sur PSEA → `test_admin_read_only_cannot_close`

## 5. Hors périmètre V1 (rappel)

Mobile natif, WhatsApp Business API, chatbot IA, NLP/ML, analyse de sentiment,
cartographie avancée, reporting multi-ONG automatisé, SaaS géré. Conforme aux
exclusions du Chapitre 2.
