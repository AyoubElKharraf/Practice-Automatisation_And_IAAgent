# TP 8 : Conception d’un agent intelligent multi-outils avec raisonnement et prise de décision autonome

**Module :** Master (S3) : M2I – AI&DB Automation & Agentic AI  
**Professeur :** Prof. Imane Lahbari  
**Étudiant :** Master M2I  
**Dossier :** `TP8 - Multi-Agent`

---

## 1. Présentation du TP 8

Ce projet implémente un **assistant pédagogique intelligent multi-outils** destiné à aider un responsable de formation de Master à analyser les cours, calculer les volumes horaires, détecter les conflits d’emploi du temps et produire des rapports synthétiques.

L'agent utilise l'architecture **ReAct (Reasoning + Acting)** avec prise de décision autonome :
1. Analyse de la requête utilisateur.
2. Consultation d'un **catalogue d'outils typé et introspectable**.
3. Sélection dynamique et **enchaînement séquentiel d'outils (Tool Chaining)**.
4. Mémorisation et exploitation des **résultats intermédiaires**.
5. Formulation d'une réponse claire, argumentée et vérifiable.

---

## 2. Structure du Dossier `TP8 - Multi-Agent`

```text
TP8 - Multi-Agent/
├── .env                                  # Configuration locale des clés API (Coarena / OpenAI)
├── .env.example                          # Modèle de configuration des variables d'environnement
├── env_loader.py                         # Chargeur léger de fichier .env
├── tools.py                              # Implémentation des 4 outils avec gestion d'erreurs (Ex. 1)
├── tool_catalog.py                       # Catalogue d'outils structuré et introspectable (Ex. 2)
├── agent.py                              # Cœur de l'agent décisionnel ReAct & fallback expert (Ex. 3 & 4)
├── test_tp8.py                           # Suite complète de 11 tests automatisés unitaires et fonctionnels (Ex. 5)
├── web_app.py                            # Interface Web interactive moderne style ChatGPT avec trace des outils
├── rapport_tp8.md                        # Rapport complet d'analyse et réponses aux questions 20 à 25 (Ex. 6)
└── TP_8_muti_tools_decision_making.pdf   # Sujet officiel du TP 8
```

---

## 3. Les 4 Outils Implémentés (`tools.py`)

1. **`Course_Search(course_name: str)`** :
   - Recherche les cours dans la base (`AI Agentic`, `Machine Learning`, `Deep Learning`).
   - Tolérance à la casse et recherche approchée.
   - Gère les cours inexistants en retournant la liste des cours valides disponibles.

2. **`Calculator(operation: str, a: float, b: float)`** :
   - Opérations : `addition`, `multiplication`, `division`.
   - Protection contre les divisions par zéro et rejet des opérations non prises en charge.

3. **`Schedule_Checker(day: str)`** :
   - Détection des chevauchements horaires selon la règle : $\max(start_1, start_2) < \min(end_1, end_2)$.
   - Détecte le conflit du lundi entre *AI Agentic (9h–12h)* et *Machine Learning (10h–12h)*.
   - Supporte les noms de jours en français et en anglais.

4. **`Report_Generator(courses_data, schedule_data)`** :
   - Génère un rapport managérial consolidé structuré avec volumes horaires et conclusions de planning.

---

## 4. Guide d'Exécution

### 4.1 Lancer l'interface Web interactive (Recommandé)

```powershell
python "TP8 - Multi-Agent\web_app.py" --port 8767
```

Ouvrez ensuite votre navigateur sur **`http://127.0.0.1:8767`** :
- Vous pouvez cliquer sur les requêtes d'exemples proposées ou poser vos propres questions.
- L'interface affiche sous chaque réponse la liste exacte des outils appelés par l'agent et leurs paramètres JSON.

### 4.2 Lancer les tests de validation automatisés

```powershell
python "TP8 - Multi-Agent\test_tp8.py"
```

**Résultat attendu :**
```text
Ran 11 tests in 0.002s
OK
```

---

## 5. Synthèse des Résultats Fonctionnels

| Demande testée | Outils appelés | Résultat validé |
| :--- | :--- | :--- |
| **Combien d’heures comporte le cours AI Agentic ?** | `Course_Search` + `Calculator` | **18 heures** (6 séances $\times$ 3h) |
| **Quel est le volume horaire total des trois cours ?** | 3 $\times$ `Course_Search` + 4 $\times$ `Calculator` | **49 heures** (18h + 16h + 15h) |
| **Existe-t-il des conflits dans l’emploi du temps du lundi ?** | `Schedule_Checker` | **Oui, 1 conflit** : AI Agentic et Machine Learning (10h–12h) |
| **Génère un rapport global présentant le volume horaire et les conflits** | `Report_Generator` | **Rapport synthétique complet généré** |

---

## 6. Rapport d'Analyse (Exercice 6)

Toutes les questions théoriques et analytiques (Q20 à Q25) sont rédigées en détail dans [rapport_tp8.md](rapport_tp8.md).
