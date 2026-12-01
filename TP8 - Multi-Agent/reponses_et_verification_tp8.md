# TP 8 : Réponses Complètes, Vérification des Concepts & Exemples Exécutables

**Module :** Masters (S3) : M2I – AI&DB Automation & Agentic AI  
**Professeur :** Prof. Imane Lahbari  
**PDF de référence :** `TP_8_muti_tools_decision_making.pdf`  
**Objectif du TP :** Concevoir un assistant pédagogique intelligent multi-outils destiné à aider un responsable de formation à analyser les cours d’un Master, calculer les volumes horaires, détecter les conflits dans un emploi du temps et produire un rapport synthétique en enchaînant plusieurs appels d’outils de façon autonome.

---

## 1. Matrice de vérification des concepts du PDF dans le projet

| Exercice & Question du PDF | Concept demandé dans le PDF | Fichier / Symbole dans le projet | Statut |
| :--- | :--- | :--- | :---: |
| **Données de base** | `courses` (`AI Agentic`, `Machine Learning`, `Deep Learning`) et `schedule` (`Monday`, `Tuesday`) | [tools.py](tools.py) (`COURSES_DB`, `SCHEDULE_DB`) | ✅ Vérifié |
| **Ex 1 — Q1** | Implémenter en Python les 4 outils (`Course_Search`, `Calculator`, `Schedule_Checker`, `Report_Generator`) | [tools.py](tools.py) (`course_search()`, `calculator()`, `schedule_checker()`, `report_generator()`) | ✅ Vérifié |
| **Ex 1 — Q2** | Tester chaque outil indépendamment avec plusieurs exemples | [test_tp8.py](test_tp8.py) & [verifier_tp8_complet.py](verifier_tp8_complet.py) | ✅ Vérifié |
| **Ex 1 — Q3** | Gérer le cas d’un cours inexistant dans `Course_Search` | [tools.py](tools.py) (`course_search()` -> `success: False`, `available_courses`) | ✅ Vérifié |
| **Ex 1 — Q4** | Tester `Calculator` avec une division par zéro et une opération non prise en charge | [tools.py](tools.py) (`calculator("division", 10, 0)`, `calculator("modulo", 10, 3)`) | ✅ Vérifié |
| **Ex 1 — Q5** | Détecter correctement les chevauchements horaires (`Monday` vs `Tuesday`) | [tools.py](tools.py) (`schedule_checker()`, intervalle semi-ouvert `max(s1,s2) < min(e1,e2)`) | ✅ Vérifié |
| **Ex 2 — Q6 à Q8** | Catalogue des 4 outils (nom, description, paramètres, types, type retour) consultable par l’agent | [tool_catalog.py](tool_catalog.py) (`ToolCatalog`, `CATALOG`, `get_prompt_description()`, `execute()`) | ✅ Vérifié |
| **Ex 3 — Q9 à Q13** | Analyse de la demande, routage vers outil(s), volume d’un cours, conflits d’une journée, rapport global multi-outils | [agent.py](agent.py) (`MultiToolAgent._deterministic_plan_and_solve()`, prompt ReAct) | ✅ Vérifié |
| **Ex 4 — Q14 à Q19** | Fonction principale, sélection dynamique, exécution, résultats intermédiaires, enchaînement multi-appels, limite d’itérations | [agent.py](agent.py) (`MultiToolAgent.run()`, `intermediate_steps`, `conversation_scratchpad`, `max_iterations`) | ✅ Vérifié |
| **Ex 5 — Tests 1 à 4** | Exécuter et évaluer les 4 requêtes cibles du PDF | [test_tp8.py](test_tp8.py) (11/11 OK) & [verifier_tp8_complet.py](verifier_tp8_complet.py) (Coarena `llm_react`) | ✅ Vérifié |
| **Ex 6 — Q20 à Q25** | Analyse critique du comportement, erreurs, optimisation et validation humaine | Section 4 ci-dessous & [rapport_tp8.md](rapport_tp8.md) | ✅ Vérifié |
| **Bonus Interface** | Interface web interactive avec trace d’exécution des outils | [web_app.py](web_app.py) (`ThreadingHTTPServer` sur `http://127.0.0.1:8008`) | ✅ Existe |

---

## 2. Commandes d'exécution pour tout tester

```powershell
# 1. Tests unitaires complets des 4 outils, du catalogue et du moteur expert (11 tests)
python "TP8 - Multi-Agent\test_tp8.py"

# 2. Script complet de vérification (Exercices 1 à 5 avec l'API Coarena en mode ReAct)
python "TP8 - Multi-Agent\verifier_tp8_complet.py"

# 3. Interface web interactive TP 8
python "TP8 - Multi-Agent\web_app.py" --port 8008
```

---

## 3. Vérification détaillée par Exercice et Sorties Observées

### Exercice 1 — Implémentation et test des outils (Q1 – Q5)

Les quatre outils sont implémentés dans [tools.py](tools.py) à partir des bases exactes du sujet (`COURSES_DB` et `SCHEDULE_DB`).

* **Q1 & Q2 — Les 4 outils :**
  * `course_search(course_name)` : recherche insensible à la casse (exacte ou partielle), retourne `sessions`, `hours_per_session`, `level` et `total_hours`.
  * `calculator(operation, a, b)` : accepte `addition` (`+`, `add`, `somme`), `multiplication` (`*`, `x`, `fois`), `division` (`/`, `div`).
  * `schedule_checker(day)` : normalise français/anglais (`lundi` -> `Monday`) et détecte tout chevauchement entre deux créneaux `[start1, end1[` et `[start2, end2[` via `max(start1, start2) < min(end1, end2)`.
  * `report_generator(courses_data=None, schedule_data=None)` : agrège les volumes horaires et l’état des conflits pour produire le rapport synthétique.
* **Q3 — Cours inexistant :** `course_search("Inconnu")` retourne `success: False`, un message d’erreur clair et la liste `available_courses`.
* **Q4 — Cas d’erreur `Calculator` :**
  * `calculator("division", 10, 0)` -> `{'success': False, 'error': 'Division par zéro impossible.', 'result': None}`
  * `calculator("modulo", 10, 3)` -> `{'success': False, 'error': "Opération 'modulo' non prise en charge. Opérations valides : addition, multiplication, division.", 'result': None}`
* **Q5 — Chevauchement horaire :** le lundi (`Monday`), `AI Agentic` (9h–12h) et `Machine Learning` (10h–12h) se chevauchent sur `[10h-12h]` (`overlap_duration = 2` heures). Le mardi (`Tuesday`), `Deep Learning` (14h–17h) est sans conflit.

**Sortie observée via `python "TP8 - Multi-Agent\verifier_tp8_complet.py"` :**

```text
======================================================================
EXERCICE 1 — Tests indépendants des 4 outils et cas limites
======================================================================
1. Course_Search('AI Agentic'): {'success': True, 'course': 'AI Agentic', 'sessions': 6, 'hours_per_session': 3, 'level': 'Master', 'total_hours': 18, 'data': {'sessions': 6, 'hours_per_session': 3, 'level': 'Master'}}
2. Course_Search('Inconnu'): {'success': False, 'error': "Le cours 'Inconnu' n'existe pas dans la base de données.", 'available_courses': ['AI Agentic', 'Machine Learning', 'Deep Learning'], 'data': None}
3. Calculator('addition', 18, 16): {'success': True, 'operation': 'addition', 'a': 18.0, 'b': 16.0, 'result': 34}
4. Calculator('multiplication', 6, 3): {'success': True, 'operation': 'multiplication', 'a': 6.0, 'b': 3.0, 'result': 18}
5. Calculator('division', 18, 3): {'success': True, 'operation': 'division', 'a': 18.0, 'b': 3.0, 'result': 6}
6. Calculator('division', 10, 0): {'success': False, 'error': 'Division par zéro impossible.', 'result': None}
7. Calculator('modulo', 10, 3): {'success': False, 'error': "Opération 'modulo' non prise en charge. Opérations valides : addition, multiplication, division.", 'result': None}
8. Schedule_Checker('Monday'): {'success': True, 'day': 'Monday', 'courses_count': 2, 'courses': ['AI Agentic (9h-12h)', 'Machine Learning (10h-12h)'], 'has_conflict': True, 'conflicts_count': 1, 'conflicts': [{'course1': 'AI Agentic', 'course2': 'Machine Learning', 'time_course1': '9h-12h', 'time_course2': '10h-12h', 'conflict_interval': '10h-12h', 'overlap_duration': 2}]}
9. Schedule_Checker('Tuesday'): {'success': True, 'day': 'Tuesday', 'courses_count': 1, 'courses': ['Deep Learning (14h-17h)'], 'has_conflict': False, 'conflicts_count': 0, 'conflicts': []}
10. Report_Generator():
============================================================
 RAPPORT SYNTHÉTIQUE — GESTION DE FORMATION MASTER
============================================================

1. ANALYSE DES COURS & VOLUMES HORAIRES :
------------------------------------------------------------
  • AI Agentic         : 6 séances × 3h = 18h (Niveau: Master)
  • Machine Learning   : 8 séances × 2h = 16h (Niveau: Master)
  • Deep Learning      : 5 séances × 3h = 15h (Niveau: Master)
------------------------------------------------------------
  ► VOLUME HORAIRE TOTAL DES COURS : 49 heures

2. ANALYSE DE L'EMPLOI DU TEMPS & DÉTECTION DES CONFLITS :
------------------------------------------------------------
  ⚠️ Conflit détecté le Monday :
     - AI Agentic (9h-12h) chevauche Machine Learning (10h-12h) sur le créneau [10h-12h]
  ✅ Tuesday   : Aucun conflit détecté (Deep Learning (14h-17h))
------------------------------------------------------------
  ► CONCLUSION : Des réaménagements d'emploi du temps sont requis.
============================================================
```

**Sortie observée via `python "TP8 - Multi-Agent\test_tp8.py"` :**
```text
...........
----------------------------------------------------------------------
Ran 11 tests in 0.001s

OK
```

---

### Exercice 2 — Construction du catalogue d’outils (Q6 – Q8)

Dans [tool_catalog.py](tool_catalog.py), la classe `ToolCatalog` (instanciée en `CATALOG`) stocke pour chaque outil : `name`, `description`, `parameters` (avec `type`, `description`, `required`), `returns` (`type`, `description`) et le pointeur de fonction `func`.
* `get_tool(name)` permet une recherche tolérante à la casse et aux underscores.
* `get_prompt_description()` formate automatiquement le catalogue dans le prompt système du LLM.
* `execute(tool_name, **kwargs)` encapsule l’appel dans un bloc `try/except` afin de renvoyer une erreur structurée en cas d’outil inconnu ou d’exception d’exécution.

**Sortie observée (`CATALOG.get_prompt_description()`) :**
```text
- **Course_Search(course_name: str)** : Recherche les informations détaillées d'un cours à partir de son nom (nombre de séances, heures par séance, niveau Master, volume horaire calculé).
- **Calculator(operation: str, a: float, b: float)** : Effectue des opérations arithmétiques de base : addition (+), multiplication (*), division (/).Sécurisé contre les divisions par zéro et les opérations inconnues.
- **Schedule_Checker(day: str)** : Vérifie l'emploi du temps pour une journée donnée et détecte les éventuels chevauchements (conflits horaires) entre deux ou plusieurs cours.
- **Report_Generator(courses_data: list[dict] | None, schedule_data: list[dict] | None)** : Génère un rapport synthétique complet et structuré récapitulant les volumes horaires de tous les cours ainsi que l'état des conflits dans l'emploi du temps.
```

---

### Exercices 3, 4 & 5 — Prise de décision, Agent Multi-Outils & Tests fonctionnels (Q9 – Q19 & Ex 5)

L’agent `MultiToolAgent` dans [agent.py](agent.py) implémente :
1. **Q9–Q13 (Prise de décision) :** Deux niveaux complémentaires :
   * **Moteur ReAct autonome (API Coarena `gpt-6-luna`) :** le LLM lit la demande et le catalogue, émet `ACTION: Nom_Outil {...}`, reçoit le résultat JSON dans `conversation_scratchpad`, décide s’il faut enchaîner un autre outil, puis conclut par `REPONSE_FINALE: ...`.
   * **Fallback déterministe (`_deterministic_plan_and_solve`) :** garantit la résolution même hors-ligne pour les demandes sur un cours (recherche puis multiplication), le total des cours (recherches puis additions en chaîne), la vérification d’une journée (`Schedule_Checker`) et le rapport global (`Report_Generator`).
2. **Q14–Q19 (Boucle agent) :**
   * `run(user_request)` orchestre la boucle bornée par `for iteration in range(1, self.max_iterations + 1)` (`max_iterations = 6` par défaut, `8` dans le script de vérification), ce qui empêche toute boucle infinie.
   * `intermediate_steps` conserve chaque appel (`iteration`, `tool`, `args`, `result`) et `conversation_scratchpad` les réinjecte à l’itération suivante.

**Sortie observée (Exercice 5 — exécution réelle avec Coarena ReAct dans `verifier_tp8_complet.py`) :**

```text
>>> Requête : Combien d’heures comporte le cours AI Agentic ?
Mode : llm_react | Itérations : 2 | Succès : True
  - Étape 1: Course_Search({'course_name': 'AI Agentic'}) -> success=True
Réponse finale :
Le cours AI Agentic comporte **18 heures** au total (6 séances de 3 heures).

>>> Requête : Quel est le volume horaire total des trois cours (AI Agentic, Machine Learning, Deep Learning) ?
Mode : llm_react | Itérations : 4 | Succès : True
  - Étape 1: Course_Search({'course_name': 'AI Agentic'}) -> success=True
  - Étape 2: Course_Search({'course_name': 'Machine Learning'}) -> success=True
  - Étape 3: Course_Search({'course_name': 'Deep Learning'}) -> success=True
Réponse finale :
Le volume horaire total est de **49 heures** (18 + 16 + 15).

>>> Requête : Existe-t-il des conflits dans l’emploi du temps du lundi ?
Mode : llm_react | Itérations : 2 | Succès : True
  - Étape 1: Schedule_Checker({'day': 'Lundi'}) -> success=True
Réponse finale :
Oui. Le lundi, **AI Agentic (9 h–12 h)** et **Machine Learning (10 h–12 h)** se chevauchent de **10 h à 12 h**, soit **2 heures de conflit**.

>>> Requête : Génère un rapport global présentant le volume horaire des cours et les éventuels conflits.
Mode : llm_react | Itérations : 2 | Succès : True
  - Étape 1: Report_Generator({}) -> success=True
Réponse finale :
**Rapport global — Gestion de formation Master**

- **AI Agentic** : 6 séances × 3 h = **18 h**
- **Machine Learning** : 8 séances × 2 h = **16 h**
- **Deep Learning** : 5 séances × 3 h = **15 h**

**Volume horaire total : 49 heures** pour 3 cours.

**Emploi du temps :**
- **Lundi** : conflit entre AI Agentic (9 h–12 h) et Machine Learning (10 h–12 h), avec un chevauchement de **10 h à 12 h**.
- **Mardi** : aucun conflit détecté ; Deep Learning est prévu de 14 h à 17 h.

**Conclusion :** un réaménagement des horaires du lundi est nécessaire.

>>> Requête : Combien d'heures comporte le cours Blockchain ?
Mode : llm_react | Itérations : 2 | Succès : True
  - Étape 1: Course_Search({'course_name': 'Blockchain'}) -> success=False
Réponse finale :
Le cours « Blockchain » n’existe pas dans la base de données ; je ne peux donc pas en indiquer le volume horaire. Les cours disponibles sont AI Agentic, Machine Learning et Deep Learning.
```

---

## 4. Exercice 6 — Analyse du comportement de l’agent (Q20 – Q25)

* **Q20 — L’agent a-t-il sélectionné les outils appropriés pour chaque demande ? Justifier.**  
  Oui : dans les 4 tests fonctionnels du sujet (plus le test d’erreur `Blockchain`), l’agent a sélectionné exactement l’outil pertinent dès la première itération (`Course_Search` pour les requêtes sur les cours, `Schedule_Checker` pour le lundi, `Report_Generator` pour le rapport global), et en mode déterministe (`test_tp8.py`) il enchaîne également `Calculator` pour chaque calcul intermédiaire.

* **Q21 — A-t-il correctement enchaîné plusieurs outils pour produire le rapport global ?**  
  Selon le mode :
  * En **mode déterministe** (`use_llm=False`, testé dans `test_tp8.py`), l’agent enchaîne 8 étapes (`3× Course_Search` + `2× Calculator` + `2× Schedule_Checker` + `Report_Generator`), en transmettant les résultats intermédiaires à `Report_Generator`.
  * En **mode Coarena ReAct** (`use_llm=True`), l’agent optimise en appelant directement `Report_Generator({})` en 2 itérations car cet outil agrège nativement tous les cours et tous les jours lorsque ses paramètres optionnels sont omis.

* **Q22 — Comment l’agent réagit-il lorsqu’un cours demandé n’existe pas ?**  
  Testé avec « Blockchain » : `Course_Search({'course_name': 'Blockchain'})` renvoie `success=False` avec la liste `available_courses`. L’agent en tient compte et répond sans hallucination que le cours est absent tout en proposant les trois cours disponibles (`AI Agentic`, `Machine Learning`, `Deep Learning`).

* **Q23 — Comment doit-il réagir lorsqu’un outil renvoie une erreur ou un résultat inattendu ?**  
  1. Ne jamais masquer l’erreur ni inventer une valeur de substitution.
  2. Inspecter le champ `error` retourné par `ToolCatalog.execute()` : soit corriger ses paramètres (ex. orthographe du jour ou nom d’opération valide dans `Calculator`) si l’erreur vient d’un mauvais argument, soit informer explicitement l’utilisateur de la limite technique ou de la donnée manquante et stopper l’enchaînement avant d’atteindre `max_iterations`.

* **Q24 — Quelles améliorations pourraient réduire le nombre d’appels inutiles aux outils ?**  
  1. **Mise en cache (memoization)** des résultats d’outils identiques dans `MultiToolAgent` (éviter d’appeler deux fois `Course_Search("AI Agentic")` dans une même requête ou session).
  2. **Outils batch / agrégés** (ex. `Course_Search` acceptant une liste de cours, ou `Report_Generator({})` qui évite 7 appels séparés).
  3. **Pré-validation des arguments** dans `ToolCatalog` avant exécution et injection de la liste exacte des valeurs valides dans la description du catalogue.
  4. **Planification parallèle / multi-actions** (permettre au LLM d’émettre plusieurs `ACTION:` indépendantes en un seul tour ReAct pour réduire à la fois les appels d’outils redondants et la latence LLM).

* **Q25 — Dans quelles situations une validation humaine serait-elle nécessaire avant l’exécution d’une action ?**  
  Une validation humaine (*Human-in-the-Loop*) devient indispensable dès qu’un outil quitte la simple consultation/calcul pour effectuer une **action à impact réel ou irréversible** :
  1. **Modification de l’emploi du temps** ou suppression/déplacement d’un créneau pour résoudre le conflit du lundi (impact sur enseignants, salles et étudiants).
  2. **Envoi automatique de communications officielles** (e-mails aux étudiants ou convocations).
  3. **Modification de la base de données des cours** (ajout, suppression ou changement du volume horaire officiel d’un Master).
  4. **Situation d’ambiguïté ou d’échec critique d’un outil** nécessitant un arbitrage pédagogique ou administratif.
