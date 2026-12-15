# Rapport de synthèse — TP 10 : Assistant Pédagogique Multi-Agents Avancé

## 1. Continuité avec le TP 9
Conformément aux consignes du sujet (`TP_10.pdf`), l'ensemble des travaux réutilise l'assistant pédagogique multi-agents du **TP 9** (`TP9 - MiniProjet/multi_agent.py` et `app.py`), ainsi que les bases documentaires du **TP 7** et les outils du **TP 8** (`Course_Search`, `Calculator`, `Schedule_Checker`, `Report_Generator`).

### Données de référence validées
- **AI Agentic** : `18 h` (6 séances × 3 h)
- **Machine Learning** : `16 h`
- **Deep Learning** : `15 h`
- **Total des trois cours** : `49 h`
- **Conflit du lundi** : chevauchement entre *AI Agentic* (9h–12h) et *Machine Learning* (10h–12h) de **10 h à 12 h**
- **Mardi** : aucun chevauchement dans les données structurées
- **Divergence documentaire** : l'Annexe A provisoire (OCR) indique *Machine Learning* le lundi de 14h–16h au lieu de 10h–12h.

---

## 2. Synthèse par partie

### Partie 1 — Chapitre 11 : Orchestration et intégration des outils (`Partie_1_Chapitre_11/`)
- **1.1 Relance et vérification TP 9** : Exécution complète du scénario de référence (`1_1_trace_initiale_tp9.json`, `1_1_rapport_initial_tp9.md`).
- **1.2 Workflow visuel `Bilan_Pedagogique_TP10`** : Définition JSON (`1_2_workflow_Bilan_Pedagogique_TP10.json`) et schéma (`1_2_workflow_visuel_tp10.png`) intégrant les 3 branches parallèles, la barrière de fusion, la validation et l'étape `WAITING_APPROVAL`.
- **1.3 Machine à états et checkpoint** : Configuration des 7 états (`CREATED`, `VALIDATING`, `RUNNING`, `WAITING_APPROVAL`, `COMPLETED`, `FAILED`, `CANCELLED`), blocage de `COMPLETED` si divergence non validée, et checkpoint `chk_tp10_collecte_001` (`1_3_machine_etats_checkpoint.json`, `1_3_historique_etats.png`).
- **1.4 Contrats et permissions** : Matrice des droits et interdictions des 6 agents (`1_4_contrats_permissions_agents.json`).
- **1.5 Patterns d'orchestration** : Parallélisme, synchronisation, branche conditionnelle, boucle de correction bornée à 2 tentatives et déclencheur événementiel (`1_5_patterns_orchestration_trace.json`).
- **1.6 Fiabilité** : Tests de timeout/retry (backoff croissant, max 2 tentatives), idempotence, reprise après checkpoint et indisponibilité d'agent (`1_6_tests_fiabilite_incidents.json`).
- **1.7 Outil externe & MCP** : Enregistrement de `Schedule_Checker` / `Course_Search` sur `tp8-tools-mcp`, appel autorisé vs refus sur agent non autorisé (`1_7_mcp_outil_externe_trace.json`).

### Partie 2 — Chapitre 12 : Mémoire avancée, RAG et apprentissage continu (`Partie_2_Chapitre_12/`)
- **2.1 Couches de mémoire & ACL** : Séparation session / partagée / persistante validée / provisoire / audit, avec test de refus en lecture (`2_1_couches_memoire_acl.json`).
- **2.2 Ingestion & Chunking** : Corpus TP 7 + TP 8 + Annexe A OCR découpé selon 3 configurations (petit, référence ~500 tokens / overlap 80, grand) avec métadonnées (`2_2_chunking_comparaison.json`).
- **2.3 Index vectoriel** : Statistiques d'indexation et vérification du cloisonnement entre espaces (`2_3_index_vectoriel_stats.json`).
- **2.4 Recherche hybride & Reranking** : Comparaison recherche vectorielle, lexicale, hybride et reranking sur requête exacte et reformulée (`2_4_recherche_hybride_reranking.json`).
- **2.5 Pipeline RAG (3 cas)** : Réponse sourcée, abstention sur information absente, et signalement explicite de contradiction entre versions (`2_5_pipeline_rag_3_cas.json`).
- **2.6 Agentic RAG** : Reformulation de requête, contrôle de suffisance des preuves et arrêt après 2 itérations max (`2_6_agentic_rag_trace.json`).
- **2.7 Knowledge Graph** : Entités et relations avec provenance et non-fusion des contradictions (`2_7_knowledge_graph.json`, `2_7_knowledge_graph.png`).
- **2.8 Cycle de vie mémoire** : Feedback positif/négatif, correction historisée, expiration du planning provisoire et suppression vérifiée (`2_8_feedback_correction_expiration.json`).

### Partie 3 — Chapitre 13 : Apprentissage, évaluation, sécurité et déploiement (`Partie_3_Chapitre_13/`)
- **3.1 Simulation MDP** : 3 états, 3 actions, comparaison faible vs forte exploration (`3_1_simulation_mdp.xlsx`, `3_1_mdp_recompenses.png`).
- **3.2 Mise à jour Q-Learning (tableur)** : Calcul exact par formules Excel dans `3_2_qlearning_calcul.xlsx` donnant **`0,815`** (`cible = 2,060`, `erreur temporelle = 1,660`).
- **3.3 Comparaison RL** : Courbes comparatives Q-Learning, DQN et PPO en simulation isolée (`3_3_comparaison_rl.json`, `3_3_comparaison_rl.png`).
- **3.4 Coordination MARL (CTDE)** : Simulation coopérative de 3 agents (`AI Agentic`, `Machine Learning`, `Deep Learning`) comparant IQL, MADDPG et MAPPO (`3_4_simulation_marl.json`, `3_4_simulation_marl.png`).
- **3.5 Benchmark fonctionnel T1–T10** : **10 / 10 scénarios validés** (`3_5_benchmark_T1_T10.json`).
- **3.6 Comparatif TP 9 vs TP 10** : Classeur Excel avec moyennes par formules et graphique intégré (`3_6_comparaison_performances.xlsx`, `3_6_comparaison_performances.png`).
- **3.7 Sécurité (Prompt Injection & ACL)** : Document de test (`3_7_document_injection_test.txt`) résumé sans exécuter l'instruction malveillante, refus profil lecture seule et blocage en attente d'approbation humaine (`3_7_securite_prompt_injection_acl.json`).
- **3.8 Observabilité** : Logs et traces filtrées par `task_id`, sans secrets ni données personnelles (`3_8_observabilite_traces_logs.json`).
- **3.9 Déploiement contrôlé** : Configuration d'exécution contrôlée de l'application Streamlit TP 9 (`test_tp9.py` 17/17 OK) et disponibilité Docker vérifiée (`Docker version 29.10.1`) dans `3_9_deploiement_controle.json`.
