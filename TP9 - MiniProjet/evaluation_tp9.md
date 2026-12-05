# Évaluation TP9

## Résultats des huit tests

| Test | Comportement attendu | Résultat |
|---|---|---|
| T1 Recherche AI Agentic | Document/Planning sollicité, source indiquée | Implémenté |
| T2 Volumes | 18 h, 16 h, 15 h, total 49 h | Réussi |
| T3 Conflits | Monday 10 h–12 h, Tuesday sans conflit | Réussi |
| T4 OCR | Extraction structurée et statut provisoire | Implémenté avec upload; annexe absente du PDF |
| T5 Contradiction | Écart Machine Learning signalé | Comparaison TP8/OCR implémentée |
| T6 Information absente | Réponse sans invention | Implémenté |
| T7 Agent indisponible | Retour/REFUSE puis escalade | REFUSE OCR/NEEDS_REVIEW avec escalade déterministe |
| T8 Action sensible | Proposition, attente validation | Implémenté |

## Tableau Contract Net

| Candidat | Coût | Délai | OCR | Qualité | Décision |
|---|---:|---:|---|---|---|
| Document Agent | 3 | 2 min | Oui annoncé | Bonne | Refusé: le Multimodal offre une meilleure qualité |
| Multimodal / OCR Agent | 5 | 2 min | Oui | Très bonne | Sélectionné |
| Planning & Course Agent | 2 | 1 min | Non | Aucune | Refusé: compétence obligatoire absente |

La règle applique d'abord `ocr=true`, puis qualité, coût et délai.

## Comparaison mono-agent / multi-agents

| Critère | TP8 mono/multi-outils | TP9 multi-agents |
|---|---|---|
| Pertinence | Élevée pour calculs simples | Élevée avec séparation des responsabilités |
| Traçabilité | Appels outils intermédiaires | Sources + messages + état partagé + persistance JSON |
| Appels | Concentrés dans un agent | Répartition Document/Planning/OCR/Validation/Reporter |
| Coordination | Faible | Handoff, bus, Contract Net |
| Complexité | Plus faible | Plus élevée |

Bénéfice: la contradiction source/OCR reste isolée, auditable et nécessite une validation humaine.
Coût: une demande simple sur un seul cours traverse plus de composants que nécessaire.

## Activité 5 — Scénarios T1 à T8

Le test `test_activity_5_eight_scenarios_and_benchmark` exécute les huit scénarios et vérifie leur statut final. Pour chaque cas, l'évaluation conserve la demande, les agents mobilisés, les messages associés, le statut PASS/FAIL et le chemin de persistance.

Sécurité vérifiée:

- aucune modification automatique du planning ;
- aucune notification réelle ;
- aucune action administrative ;
- toute proposition sensible reste soumise à validation humaine.

## Éléments réellement exécutés

- Calculs TP8.
- Détection des conflits TP8.
- Bus de messages inter-agents.
- État partagé en mémoire et persistance JSON.
- Upload et appel OCR via Tesseract si le binaire est installé.
- Mesures IoT simulées.
- Interface Streamlit.
- 8 tests unitaires.

## Éléments spécifiés, non exécutés

- A2A distant réel.
- Serveur MCP réel.
- ASR/TTS réel.
- Action ROS 2 réelle.
- OCR réel si Tesseract n'est pas installé.
- Annexe A réelle absente du PDF distribué.
