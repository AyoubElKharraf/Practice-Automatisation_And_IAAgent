# TP 10 — Mise en pratique avancée de l'assistant pédagogique multi-agents

**Module :** Master IADS / M2I — Automation & Agentic AI  
**Professeur :** Prof. Imane Lahbari  
**Étudiant / Groupe :** ELKharraft  
**Continuité :** Basé sur l'application multi-agents du **TP 9** (`TP9 - MiniProjet/`), réutilisant les briques du **TP 7** (recherche documentaire) et du **TP 8** (`Course_Search`, `Calculator`, `Schedule_Checker`, `Report_Generator`).

---

## Structure du dossier

```text
TP10_Groupe_ELKharraft/
├── README.md
├── rapport_tp10.md
├── rapport_tp10.pdf
├── Partie_1_Chapitre_11/
│   ├── 1_1_trace_initiale_tp9.json
│   ├── 1_1_rapport_initial_tp9.md
│   ├── 1_2_workflow_Bilan_Pedagogique_TP10.json
│   ├── 1_2_workflow_visuel_tp10.png
│   ├── 1_3_machine_etats_checkpoint.json
│   ├── 1_3_historique_etats.png
│   ├── 1_4_contrats_permissions_agents.json
│   ├── 1_5_patterns_orchestration_trace.json
│   ├── 1_6_tests_fiabilite_incidents.json
│   └── 1_7_mcp_outil_externe_trace.json
├── Partie_2_Chapitre_12/
│   ├── 2_1_couches_memoire_acl.json
│   ├── 2_2_chunking_comparaison.json
│   ├── 2_3_index_vectoriel_stats.json
│   ├── 2_4_recherche_hybride_reranking.json
│   ├── 2_5_pipeline_rag_3_cas.json
│   ├── 2_6_agentic_rag_trace.json
│   ├── 2_7_knowledge_graph.json
│   ├── 2_7_knowledge_graph.png
│   └── 2_8_feedback_correction_expiration.json
└── Partie_3_Chapitre_13/
    ├── 3_1_simulation_mdp.xlsx
    ├── 3_1_mdp_recompenses.png
    ├── 3_2_qlearning_calcul.xlsx
    ├── 3_3_comparaison_rl.json
    ├── 3_3_comparaison_rl.png
    ├── 3_4_simulation_marl.json
    ├── 3_4_simulation_marl.png
    ├── 3_5_benchmark_T1_T10.json
    ├── 3_6_comparaison_performances.xlsx
    ├── 3_6_comparaison_performances.png
    ├── 3_7_document_injection_test.txt
    ├── 3_7_document_injection_test.pdf
    ├── 3_7_securite_prompt_injection_acl.json
    ├── 3_8_observabilite_traces_logs.json
    └── 3_9_deploiement_controle.json
```

---

## Données de référence vérifiées (continuité TP 9)

- **AI Agentic :** 18 h
- **Machine Learning :** 16 h
- **Deep Learning :** 15 h
- **Total des trois cours :** 49 h
- **Conflit du lundi :** AI Agentic (9h–12h) et Machine Learning (10h–12h) se chevauchent de 10 h à 12 h.
- **Mardi :** Aucun chevauchement dans les données structurées.
- **Divergence documentaire :** Le planning provisoire OCR (Annexe A) indique Machine Learning le lundi de 14h–16h au lieu de 10h–12h.
