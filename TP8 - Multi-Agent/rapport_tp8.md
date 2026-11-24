# Rapport d'Analyse et d'Évaluation — TP 8
## Conception d’un agent intelligent multi-outils avec raisonnement et prise de décision autonome

**Module :** IADS — M2I, S3 Automation & Agentic AI  
**Enseignante :** Prof. Imane Lahbari  
**Étudiant :** Master M2I  
**Dossier :** `TP8 - Multi-Agent`  

---

## 1. Contexte et Objectifs du TP

Ce travail a pour objectif la conception et l'implémentation d'un **agent intelligent multi-outils** destiné à assister un responsable pédagogique dans l'analyse des cours de Master. L'agent ne se contente pas de générer du texte : il est capable de :
1. Comprendre l'intention de l'utilisateur (Recherche, Calcul, Détection de conflit, Rapport synthétique).
2. Consulter son **catalogue d'outils structuré** et sélectionner dynamiquement les fonctions adaptées.
3. Enchaîner plusieurs actions séquentielles en exploitant les **résultats intermédiaires** de chaque étape.
4. Gérer les erreurs (cours inexistant, division par zéro, opération non supportée).
5. Produire une réponse finale claire, argumentée et vérifiable.

---

## 2. Données et Outils Développés

### 2.1 Base de données des cours
```python
courses = {
    "AI Agentic": {"sessions": 6, "hours_per_session": 3, "level": "Master"},
    "Machine Learning": {"sessions": 8, "hours_per_session": 2, "level": "Master"},
    "Deep Learning": {"sessions": 5, "hours_per_session": 3, "level": "Master"}
}
```

### 2.2 Emploi du temps
```python
schedule = [
    {"course": "AI Agentic", "day": "Monday", "start": 9, "end": 12},
    {"course": "Machine Learning", "day": "Monday", "start": 10, "end": 12},
    {"course": "Deep Learning", "day": "Tuesday", "start": 14, "end": 17}
]
```

### 2.3 Catalogue des 4 Outils (Exercices 1 & 2)
1. **`Course_Search(course_name: str)`** : Recherche les détails d'un cours (séances, durée, niveau) et calcule son volume horaire. Gère la casse et signale les cours introuvables.
2. **`Calculator(operation: str, a: float, b: float)`** : Effectue les opérations arithmétiques fondamentales (`addition`, `multiplication`, `division`) avec blocage des divisions par zéro et rejet des opérations invalides.
3. **`Schedule_Checker(day: str)`** : Détecte les chevauchements horaires sur une journée selon la condition d'intersection d'intervalles $\max(start_1, start_2) < \min(end_1, end_2)$.
4. **`Report_Generator(courses_data, schedule_data)`** : Génère un rapport synthétique clair avec volumes horaires totaux et tableau des conflits.

---

## 3. Résultats des Tests Fonctionnels (Exercice 5)

La suite de tests automatisée `test_tp8.py` a validé **11/11 tests unitaires et fonctionnels avec succès**.

### Test 1 : « Combien d’heures comporte le cours AI Agentic ? »
* **Outils sélectionnés :** `Course_Search` puis `Calculator(multiplication)`
* **Résultat intermédiaire :** Sessions = 6, Heures/session = 3 $\rightarrow 6 \times 3 = 18$
* **Réponse finale de l'agent :** *Le cours AI Agentic comporte un volume horaire total de 18 heures (6 séances de 3 heures chacune au niveau Master).*
* **Exactitude :** **100% Conforme**.

### Test 2 : « Quel est le volume horaire total des trois cours ? »
* **Outils sélectionnés :** Enchaînement séquentiel de 3 $\times$ `Course_Search`, 3 $\times$ `Calculator(multiplication)`, puis 2 $\times$ `Calculator(addition)`.
* **Résultats intermédiaires :**
  * AI Agentic : $6 \times 3 = 18\text{h}$
  * Machine Learning : $8 \times 2 = 16\text{h}$
  * Deep Learning : $5 \times 3 = 15\text{h}$
  * Somme cumulative : $18 + 16 = 34\text{h}$, puis $34 + 15 = 49\text{h}$.
* **Réponse finale :** *Le volume horaire total des trois cours est de 49 heures (18h + 16h + 15h).*
* **Exactitude :** **100% Conforme**.

### Test 3 : « Existe-t-il des conflits dans l’emploi du temps du lundi ? »
* **Outils sélectionnés :** `Schedule_Checker(day="Monday")`
* **Résultat intermédiaire :** Conflit détecté entre *AI Agentic (9h-12h)* et *Machine Learning (10h-12h)* sur le créneau commun *10h-12h* (2 heures de chevauchement).
* **Réponse finale :** *Oui, il existe 1 conflit dans l'emploi du temps du lundi : AI Agentic et Machine Learning se chevauchent sur le créneau [10h-12h].*
* **Exactitude :** **100% Conforme**.

### Test 4 : « Génère un rapport global présentant le volume horaire des cours et les éventuels conflits. »
* **Outils sélectionnés :** `Report_Generator`
* **Réponse finale :** Rapport synthétique complet structuré affichant le total de 49h et la recommandation d'aménagement pour le lundi.
* **Exactitude :** **100% Conforme**.

---

## 4. Exercice 6 — Analyse Approfondie du Comportement de l'Agent

### Question 20 : L’agent a-t-il sélectionné les outils appropriés pour chaque demande ? Justifier.
**Réponse :**  
Oui, l'agent a sélectionné exactement les outils requis.  
- Pour une requête sur la durée d'un cours isolé, il a mobilisé `Course_Search` pour obtenir les données sources puis `Calculator` pour valider mathématiquement le calcul sans risque d'erreur d'arithmétique du modèle de langage.
- Pour l'emploi du temps, il a ciblé `Schedule_Checker` avec normalisation automatique du jour (ex: *lundi* $\rightarrow$ *Monday*).
- Pour le rapport consolidé, il a directement exploité `Report_Generator`.  
Cette sélection découle de la spécification explicite des capacités et paramètres dans le catalogue d'outils.

### Question 21 : A-t-il correctement enchaîné plusieurs outils pour produire le rapport global ?
**Réponse :**  
Oui. Pour les requêtes complexes comme le calcul total ou le rapport global, l'agent utilise un mécanisme séquentiel :
1. Recherche des entités cours.
2. Multiplication des séances et durées unitaires.
3. Cumul additif des résultats intermédiaires.
4. Analyse transversale des jours de cours pour l'emploi du temps.
Chaque résultat intermédiaire est stocké dans une mémoire de travail (`intermediate_steps`) et réinjecté dans l'étape suivante, évitant toute rupture de contexte.

### Question 22 : Comment l’agent réagit-il lorsqu’un cours demandé n’existe pas ?
**Réponse :**  
L'outil `Course_Search` intercepte l'absence du cours, renvoie un statut `success: false` explicite accompagné du message d'erreur et de la liste des cours effectivement disponibles (`available_courses`). L'agent ne génère aucune fausse information (pas d'hallucination) et informe l'utilisateur que le cours n'est pas répertorié tout en lui suggérant les cours valides.

### Question 23 : Comment doit-il réagir lorsqu’un outil renvoie une erreur ou un résultat inattendu ?
**Réponse :**  
L'agent doit adopter une stratégie de tolérance aux pannes :
1. **Interception propre :** Ne pas planter le programme (`try...except` encapsulé).
2. **Auto-correction ou repli :** Si les paramètres sont mal formés, reformuler l'appel à l'outil.
3. **Information transparente :** Si l'erreur est bloquante (ex: division par zéro), l'agent explique clairement la cause de l'échec à l'utilisateur au lieu de produire une valeur arbitraire.

### Question 24 : Quelles améliorations pourraient réduire le nombre d’appels inutiles aux outils ?
**Réponse :**  
Plusieurs optimisations d'ingénierie peuvent être mises en œuvre :
1. **Mise en cache (Caching / Memoization) :** Conserver en mémoire les résultats de `Course_Search` déjà effectués durant la session pour ne pas ré-interroger la base pour le même cours.
2. **Outils composites (Batch tools) :** Créer un outil `Total_Courses_Hours` effectuant la somme en un seul appel plutôt que d'enchaîner $N$ multiplications et $N-1$ additions.
3. **Planification préalable (Planning step) :** Demander au modèle de générer un plan d'exécution complet (DAG d'appels) avant de lancer les requêtes, réduisant ainsi les allers-retours exploratoires.

### Question 25 : Dans quelles situations une validation humaine serait-elle nécessaire avant l’exécution d’une action ?
**Réponse :**  
Une validation humaine (*Human-in-the-Loop*) est impérative dans les contextes suivants :
1. **Modification ou écriture de données :** Si l'agent avait le pouvoir de modifier l'emploi du temps, déplacer un cours ou annuler une séance en cas de conflit.
2. **Notification / Communication externe :** Envoi d'e-mails ou de messages aux étudiants ou aux professeurs concernant un changement d'horaire.
3. **Décisions académiques sensibles :** Attribution de notes, validation d'inscriptions ou dérogations d'assiduité. L'agent doit rester un outil d'aide à la décision et laisser la signature finale au responsable de formation.

---

## 5. Synthèse des Livrables Réalisés

| Fichier | Rôle dans le projet TP 8 | Statut |
| :--- | :--- | :---: |
| [tools.py](tools.py) | Implémentation complète des 4 outils avec validation et gestion des cas limites | ✅ Validé |
| [tool_catalog.py](tool_catalog.py) | Catalogue structuré, typé et introspectable pour l'agent | ✅ Validé |
| [agent.py](agent.py) | Agent intelligent multi-outils autonome (mode LLM Coarena + mode Expert déterministe) | ✅ Validé |
| [test_tp8.py](test_tp8.py) | Suite complète de 11 tests unitaires et fonctionnels (`Ran 11 tests ... OK`) | ✅ Validé |
| [web_app.py](web_app.py) | Interface web moderne style ChatGPT avec suivi des outils exécutés | ✅ Validé |
| [rapport_tp8.md](rapport_tp8.md) | Rapport de synthèse et réponses aux questions 20 à 25 | ✅ Validé |
