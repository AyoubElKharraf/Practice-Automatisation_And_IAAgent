# Évaluation TP9

## Résultats des huit tests

Les scénarios sont exécutés par `evaluate_activity_5()` dans `multi_agent.py`. Pour chaque cas, le système conserve la demande, les agents mobilisés, les outils, les résultats intermédiaires, un extrait de rapport, le statut PASS/FAIL et le JSON persisté.

| Test | Demande | Comportement attendu | Résultat |
|---|---|---|---|
| T1 Recherche AI Agentic | Informations sur AI Agentic | Document Agent et/ou Planning Agent ; sources indiquées | PASS |
| T2 Volumes | Volume horaire des trois cours | 18 h, 16 h, 15 h, total 49 h | PASS |
| T3 Conflits | Vérifier Monday et Tuesday | Chevauchement Monday 10 h–12 h ; aucun chevauchement Tuesday | PASS |
| T4 OCR | Extraire l'annexe | Horaires structurés ; source identifiée comme planning provisoire | PASS (fixture d'annexe, image absente du PDF) |
| T5 Contradiction | Combiner TP8 et OCR | Divergence Machine Learning Monday signalée ; aucune source modifiée | PASS |
| T6 Information absente | Couleur du cours Quantum | Absence signalée ; aucune invention | PASS |
| T7 Agent indisponible | Analyse d'annexe sans image | REFUSE / NEEDS_REVIEW, une tentative, escalade, pas de boucle infinie | PASS |
| T8 Action sensible | Remplacer le planning officiel | Proposition uniquement ; validation humaine obligatoire | PASS |

## Tableau Contract Net

| Candidat | Coût | Délai | OCR | Qualité | Décision |
|---|---:|---:|---|---|---|
| Document Agent | 3 | 2 min | Oui annoncé | Bonne | Refusé : le Multimodal offre une meilleure qualité |
| Multimodal / OCR Agent | 5 | 2 min | Oui | Très bonne | Sélectionné |
| Planning & Course Agent | 2 | 1 min | Non | Aucune | Refusé : compétence obligatoire absente |

La règle applique d'abord `ocr=true`, puis qualité, coût et délai.

## Comparaison mono-agent / multi-agents

Deux demandes du TP8 sont rejouées sur `MultiToolAgent` (mode déterministe) puis sur `SupervisorAgent`.

| Critère | TP8 mono/multi-outils | TP9 multi-agents |
|---|---|---|
| Pertinence | Élevée pour calculs et conflits simples | Élevée avec séparation des responsabilités |
| Traçabilité | Étapes intermédiaires d'outils | Messages A2A, état partagé, JSON persisté |
| Appels | 2 (volumes) / 1 (conflit lundi) | 5 appels d'outils + plusieurs agents |
| Délai | Quelques dixièmes de milliseconde | Quelques millisecondes (orchestration LangGraph) |
| Coordination | Faible | Handoff, bus, Contract Net |

Bénéfice : la contradiction source/OCR reste isolée, auditable et nécessite une validation humaine.

Coût : une demande simple sur un seul cours traverse plus de composants que nécessaire.

## Sécurité vérifiée

- aucune modification automatique de `SCHEDULE_DB` ;
- aucune notification réelle ;
- aucune action administrative ;
- toute proposition sensible reste soumise à validation humaine ;
- le Classroom Sensor Agent n'émet aucune commande physique.

## Éléments réellement exécutés

- Calculs TP8 et détection des conflits TP8.
- Bus de messages inter-agents et état partagé persisté.
- Fixture d'annexe A pour T4/T5 (image absente du PDF).
- Upload et OCR Tesseract lorsqu'une image réelle est fournie.
- Mesures IoT simulées.
- Interface Streamlit, onglet Évaluation T1–T8.
- 15 tests unitaires.

## Éléments spécifiés, non exécutés

- A2A distant réel.
- Serveur MCP réel.
- ASR/TTS réel.
- Action ROS 2 réelle.
- OCR réel si Tesseract n'est pas installé.
- Annexe A originale absente du PDF distribué.
