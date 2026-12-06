# Livrables TP9

Index des sept livrables demandés par le sujet. Ils sont régénérés par `export_deliverables()` (bouton dans l'onglet Évaluation, ou `python -c "from multi_agent import export_deliverables; export_deliverables()"`).

## 1. Architecture

- Fichier : `README.md`
- Organisation : **centralisée hiérarchique** (Supervisor / Manager–Workers)
- Framework : **LangGraph** (ThreadPoolExecutor en secours)
- Schéma Mermaid et fiches d'agents (entrées, sorties, outils, limites, critère DONE)

## 2. Prototype

```powershell
cd "TP9 - MiniProjet"
python -m streamlit run app.py
```

Bouton **Scénario complet du responsable** : documents TP7, volumes, conflits lundi/mardi, OCR d'annexe, capteurs simulés, validation, rapport. Aucune modification du planning sans validation humaine.

## 3. Coordination

- Fichier : `livrables/coordination.json`
- Contenu : handoffs, Contract Net, messages A2A (9 champs), état partagé (`tasks`, `intent`, session)

## 4. Interopérabilité

- Fichier : `mcp_a2a_spec.md`
- Exécuté : bus local structuré (A2A-similaire)
- Spécifié seulement : A2A distant, serveur MCP `tp8-tools-mcp`, ROS 2 Topic/Service/Action

## 5. Multimodalité

- Fichier : `livrables/multimodal.json`
- Annexe A absente du PDF → fixture texte du planning provisoire
- OCR structuré, Intermediate Fusion, divergences TP8/OCR, alertes de salle simulées

## 6. Évaluation

- Fichiers : `evaluation_tp9.md`, `test_tp9.py`
- Huit scénarios T1–T8 et comparaison de deux demandes TP8 sur mono-agent puis multi-agents

## 7. Rapport final

- Fichier : `rapport_tp9.md`
- Produit par **Reporter Agent** en appelant l'outil TP8 **`Report_Generator`**
- Contient : résumé et agents, volumes, conflits, OCR, divergences et provenance, erreurs / tâches ouvertes, actions en attente de validation humaine

## Limites à signaler

- Annexe A originale absente du PDF
- OCR réel dépendant de Tesseract
- Capteurs simulés, aucune commande physique
- A2A distant, MCP et ROS 2 non déployés
