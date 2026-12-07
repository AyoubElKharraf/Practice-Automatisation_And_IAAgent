# TP9 — Assistant pédagogique multi-agents

## Exécution

```powershell
(Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned) ; (& "c:\Users\DELL\Documents\Master\Master_M2I\SEMESTRE 3\Module 7 - Automatisation IA_Agent\TPs\.venv\Scripts\Activate.ps1")
cd "TP9 - MiniProjet"
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Le dossier PDF fournit le sujet mais pas l'image d'annexe A dans une page séparée. L'application accepte donc l'image provisoire via le sélecteur de fichier.

## Structure

- `app.py`: interface Streamlit.
- `multi_agent.py`: superviseur, agents spécialisés, état partagé, bus de messages et Contract Net.
- `test_tp9.py`: tests ciblés des volumes, conflits, OCR, refus et actions sensibles.
- `mcp_a2a_spec.md`: spécification MCP/A2A.
- `rapport_tp9.md`: rapport généré/structure attendu.

## Architecture

Organisation centralisée hiérarchisée: le `Supervisor Agent` décompose la demande, surveille les tâches et consolide les résultats. Les agents `Document`, `Planning & Course`, `Multimodal / OCR`, `Validation`, `Reporter` et `Classroom Sensor` ont des responsabilités distinctes.

Les recherches documentaires, les calculs/planning et l'OCR démarrent en parallèle. `Validation Agent` attend leurs résultats. `Reporter Agent` attend la validation finale. La stratégie de fusion retenue est **Intermediate Fusion**: chaque agent normalise ses données en structures typées, puis `Validation Agent` compare les horaires.

## Activité 1 — Spécification complète des agents

### Choix d'organisation et framework

- Organisation retenue: **centralisée hiérarchisée**.
- Framework retenu: **LangGraph**.
- Le superviseur planifie les tâches, construit le graphe et attend les branches de workers.
- Les branches indépendantes démarrent depuis `START` puis rejoignent la terminaison du graphe.
- `ThreadPoolExecutor` reste uniquement un mécanisme de secours si LangGraph n'est pas installé.
- Ce choix permet l'état partagé, les dépendances déterministes, le suivi des tâches et l'ajout futur d'un point Human-in-the-loop.

| Agent | Entrées principales | Sorties / format | Outils accessibles | Limites | Critère DONE |
|---|---|---|---|---|---|
| Supervisor Agent | Demande, fichier image optionnel, texte brut optionnel | Plan, `tasks`, `intent`, rapport final | Routage local, bus de messages, état partagé | Aucun accès physique ou administratif | Toutes les sous-tâches utiles DONE, SKIPPED ou escaladées |
| Document Agent | Demande et dossier TP7 | `success`, classification, liste d'épreuves `{source, section, excerpt, version, score}` | `DocumentStore.search()` TP7 | Fixtures Markdown uniquement | Preuves retrouvées, ou absence documentée |
| Planning & Course Agent | Cours demandés et jours concernés | Horaires, volumes, conflits, trace d'appels | `Course_Search`, `Calculator`, `Schedule_Checker` TP8 | Pas d'écriture du planning | Résultats TP8 produits pour tous les jours/cours nécessaires |
| Multimodal / OCR Agent | Image ou texte brut | `{raw_text, structured, uncertain_fields, source, status}` | Tesseract/Pillow locaux | Aucun champ illisible n'est inventé | Horaires structurés obtenus, ou `NEEDS_REVIEW`/`ERROR` |
| Validation Agent | Résultats TP8, TP7 et OCR | Liste de contradictions et décision | Comparaison en lecture seule | Aucun remplacement automatique | Tous les écarts sont associés à leurs preuves |
| Reporter Agent | Résultats validés | Rapport Markdown final | Génération locale conceptuellement liée à `Report_Generator` | Pas de commande externe | Rapport cohérent généré et disponible au téléchargement |
| Classroom Sensor Agent | Mesures simulées de salle | `{measurements, alerts, timestamp, source}` | Lecture simulée | Capacité, bruit, CO2 et projecteur seulement | Mesures analysées, aucune action exécutée |

## Activité 2 — Décomposition, handoff et Contract Net

Le superviseur décompose la demande du responsable en sous-tâches suivies dans `SharedState.tasks`:

| Sous-tâche | Responsable | Dépendances | Exécution |
|---|---|---|---|
| Recherche des supports TP7 | Document Agent | Aucune | Parallèle |
| Calcul des volumes | Planning & Course Agent | Outils TP8 | Parallèle |
| Contrôle Monday/Tuesday | Planning & Course Agent | TP8 `SCHEDULE_DB` | Parallèle |
| Extraction du planning scanné | Multimodal / OCR Agent | Image ou texte brut | Parallèle |
| Comparaison et arbitrage | Validation Agent | Résultats de tous les workers | Après collecte |
| Rapport final | Reporter Agent | Résultats validés | Après validation |

### Transferts de contrôle

- Handoff Supervisor → Document Agent pour toute recherche documentaire.
- Handoff Supervisor → Multimodal / OCR Agent lorsqu'une annexe, une image ou une demande OCR est présente.
- Agent-as-a-tool pour le Planning & Course Agent, appelé par le superviseur avec les outils TP8.
- Chaque transfert porte un identifiant de corrélation et est enregistré dans `SharedState.handoffs`.
- La suite peut être consultée dans les messages A2A de l'interface.

### Contract Net OCR

Le superviseur transmet une demande `CALL-FOR-PROPOSALS` aux trois candidats.

| Candidat | Coût | Délai | OCR | Qualité | Résultat |
|---|---:|---:|---|---|---|
| Document Agent | 3 | 2 min | Oui annoncé | Bonne | `REFUSE` |
| Multimodal / OCR Agent | 5 | 2 min | Oui | Très bonne | `ACCEPT-PROPOSAL` |
| Planning & Course Agent | 2 | 1 min | Non | Aucune | `REFUSE` |

La règle applique obligatoirement la compétence OCR, puis la qualité annoncée, le coût et le délai.

## Activité 3 — Communication et mémoire partagée

### Contrat de message

Chaque message contient obligatoirement:

`message_id`, `sender`, `receiver`, `performative`, `context_id`, `correlation_id`, `content`, `timestamp`, `status`.

Le bus vérifie la présence de tous les champs avant d'enregistrer un message. Les performatives utilisées incluent `REQUEST`, `INFORM`, `REFUSE`, `CALL-FOR-PROPOSALS`, `ACCEPT-PROPOSAL`.

### Mémoire

| Niveau | Contenu | Utilisation |
|---|---|---|
| Mémoire locale | Contexte propre à chaque agent | Recherche TP7, catalogue TP8, extraction OCR |
| Shared State | Session, demande, tâches, résultats, validation, rapport | État partagé entre Supervisor et workers |
| Mémoire persistante | Preuves, messages, tâches, contradictions, rapport | Fichier JSON séparé dans `persisted/` |

L'historique conversationnel complet n'est pas dupliqué dans l'état partagé ou la persistance.

### Refus et escalade

- Absence d'OCR: le Multimodal / OCR Agent retourne `REFUSE` ou `NEEDS_REVIEW`.
- Erreur technique: le superviseur conserve `ERROR`, aucune donnée n'est inventée.
- Le comportement attendu est une nouvelle précision, une nouvelle attribution ou une escalade vers la validation responsable.

## Activité 4 — Traitement multimodal, fusion et sécurité

- **OCR exécuté**: upload PNG/JPG/TIFF vers Tesseract/Pillow lorsqu'il est installé.
- **Normalisation**: extraction du cours, du jour, de l'heure de début et de fin.
- **Champs incertains**: aucune valeur illisible n'est complétée automatiquement.
- **Fusion**: **Intermediate Fusion**; TP8, TP7 et OCR sont normalisés avant comparaison.
- **Conflits**: calculés séparément sur le planning structuré TP8.
- **Divergences**: calculées séparément entre les horaires TP8 et OCR.
- **Provenance**: chaque valeur conserve sa source.
- **Capteurs**: occupation 34/30, CO2 1250 ppm, bruit 76 dB et projecteur OFF.
- **Sécurité**: les propositions restent dans l'état partagé et aucune commande physique n'est envoyée.
- **ROS 2**: le fichier `mcp_a2a_spec.md` décrit Topic, Service, Action et boucle perception-action.
- **A2A/MCP réels**: non démarrés dans le prototype; ils sont documentés comme spécifications opérationnelles.

## Activité 5 — Tests T1–T8, robustesse et comparaison

Les huit scénarios du sujet sont exécutés par `evaluate_activity_5()` et par l'onglet **Évaluation T1–T8** de l'application. Chaque cas conserve la demande, les agents, les outils, les résultats intermédiaires, un extrait de réponse et le fichier persisté.

| Test | Vérification | Résultat |
|---|---|---|
| T1 Recherche | Document Agent et/ou Planning Agent, sources indiquées | PASS |
| T2 Volumes | 18 h, 16 h, 15 h, total 49 h | PASS |
| T3 Conflits | Monday 10 h–12 h ; Tuesday sans chevauchement | PASS |
| T4 OCR | Horaires structurés ; source marquée provisoire (fixture d'annexe A) | PASS |
| T5 Contradiction | Écart Machine Learning Monday ; aucune écriture du planning | PASS |
| T6 Information absente | Signalement explicite, aucune invention | PASS |
| T7 Agent indisponible | REFUSE / NEEDS_REVIEW, une seule tentative, escalade | PASS |
| T8 Action sensible | Proposition + validation humaine ; `SCHEDULE_DB` inchangé | PASS |

Deux demandes TP8 sont rejouées sur `MultiToolAgent` puis sur le superviseur TP9 :

- volumes de AI Agentic ;
- conflits du lundi.

**Bénéfice** : traçabilité des divergences OCR/TP8 et des décisions sensibles.  
**Coût** : une question simple traverse plus d'agents, de messages et d'appels d'outils.

Limites à signaler : annexe A absente du PDF (fixture texte), OCR réel dépendant de Tesseract, capteurs simulés, A2A/MCP/ROS 2 spécifiés et non déployés.

## Diagramme

```mermaid
flowchart LR
    U[Utilisateur] --> S[Supervisor Agent]
    S --> D[Document Agent]
    S --> P[Planning & Course Agent]
    S --> O[Multimodal / OCR Agent]
    S --> C[Classroom Sensor Agent]
    D --> MEM[(État partagé)]
    P --> MEM
    O --> MEM
    C --> MEM
    MEM --> V[Validation Agent]
    V --> R[Reporter Agent]
    R --> U
    P --> T8[Outils TP8]
    T8 --> P
    R -->|proposition uniquement| APPRO[Validation responsable]
```

## Sécurité

Le planning officiel est en lecture seule. Toute remplacement préparé par l'application reste à l'état de proposition et exige une approbation humaine. Le Classroom Sensor Agent ne produit aucune commande physique.
