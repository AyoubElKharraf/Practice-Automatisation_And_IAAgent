# TP 7 : Réponses Complètes, Vérification des Concepts & Exemples Exécutables

**Module :** Masters : IADS – M2I, S3 Automation & Agentic AI  
**Professeur :** Prof. Imane Lahbari  
**PDF de référence :** `TP 7 Agent AI with prompt & contex eng.pdf`  
**Objectif du TP :** Concevoir un agent IA assistant pédagogique pour des étudiants de Master en informatique capable de répondre à partir des documents du module, classer les demandes, retrouver les passages utiles, enchaîner des prompts, gérer le contexte/la mémoire et signaler les informations absentes ou contradictoires.

---

## 1. Matrice de vérification des concepts du PDF dans le projet

| Exercice & Question du PDF | Concept demandé dans le PDF | Fichier / Symbole dans le projet | Statut |
| :--- | :--- | :--- | :---: |
| **Ex 1 — Q1 à Q4** | Création de l’agent « Assistant pédagogique — Master IA », prompt système (rôle, limites, ton, langue, règles de preuve, format en 4 rubriques) | [prompts/prompt_systeme.md](prompts/prompt_systeme.md) & [coarena_agent.py](coarena_agent.py) (`CoarenaAgent`) | ✅ Vérifié |
| **Ex 1 — Q5** | Tester 3 cas : question du cours, question hors périmètre, question ambiguë | [verifier_tp7_complet.py](verifier_tp7_complet.py) (Exercice 1) | ✅ Vérifié |
| **Ex 2 — Q6** | Base de connaissances avec >= 3 ressources (descriptif, consignes TP, calendriers v1/v2) | [knowledge_base/](knowledge_base/) (`DEMO_descriptif_module.md`, `DEMO_consigne_tp.md`, `DEMO_calendrier_v1.md`, `DEMO_calendrier_v2.md`) | ✅ Vérifié |
| **Ex 2 — Q7** | Quatre questions avec identification du document et passage justificatif | [verifier_tp7_complet.py](verifier_tp7_complet.py) (Exercice 2) | ✅ Vérifié |
| **Ex 2 — Q8** | Gestion v1 obsolète vs v2 mise à jour (priorité à la version valide récente) | [agent_local.py](agent_local.py) (`DocumentStore._parse_document()`, tri par `-passage.version`) | ✅ Vérifié |
| **Ex 2 — Q9** | Information absente signalée clairement sans hallucination | [agent_local.py](agent_local.py) & [coarena_agent.py](coarena_agent.py) (`respond()`) | ✅ Vérifié |
| **Ex 2 — Q10** | Sélection stricte des passages utiles au contexte (avant/après filtrage) | [agent_local.py](agent_local.py) (`LocalAgent.retrieve()`, `DocumentStore.search()`) | ✅ Vérifié |
| **Ex 3 — Q11 à Q13** | Classification Zero-Shot vs Few-Shot sur 5 demandes (`pédagogique`, `scolarité`, `technique`, `examens`, `autre`) et comparaison | [prompts/classification_zero_shot.md](prompts/classification_zero_shot.md), [prompts/classification_few_shot.md](prompts/classification_few_shot.md), [coarena_agent.py](coarena_agent.py) (`classify()`) | ✅ Vérifié |
| **Ex 3 — Q14** | Sortie JSON stricte à 5 clés (`categorie`, `intention`, `priorite`, `reponse`, `source`) sur 3 demandes | [coarena_agent.py](coarena_agent.py) (`respond(json_output=True)`) | ✅ Vérifié |
| **Ex 4 — Q15 & Q16** | Workflow multi-étapes et séparation en prompts successifs (*Prompt Chaining*) | [prompts/workflow.md](prompts/workflow.md) & [coarena_agent.py](coarena_agent.py) (`prompt_chain()`) | ✅ Vérifié |
| **Ex 4 — Q17** | Outil de recherche dans la base documentaire et récupération des extraits | [agent_local.py](agent_local.py) (`DocumentStore.search()`, `LocalAgent.retrieve()`) | ✅ Vérifié |
| **Ex 4 — Q18 & Q19** | Double intention, absence documentaire, contradiction v1/v2 et règle d’escalade | [agent_local.py](agent_local.py) (`_contradiction()`, `workflow()`) & [coarena_agent.py](coarena_agent.py) | ✅ Vérifié |
| **Ex 5 — Q20** | Mémoire conversationnelle dans une même session (groupe fictif + sujet de projet) | [coarena_agent.py](coarena_agent.py) (`self.history`, `respond()`) | ✅ Vérifié |
| **Ex 5 — Q21 & Q22** | Résumé de session limité à 5 éléments et reprise dans une nouvelle conversation via ce résumé | [coarena_agent.py](coarena_agent.py) (`summarize_session(max_items=5)`, `reset_memory()`) | ✅ Vérifié |
| **Ex 5 — Q23** | Filtrage des informations sans rapport dans le contexte | [agent_local.py](agent_local.py) (`remember()`, `filtered_context()`) | ✅ Vérifié |
| **Ex 6 — Q24 à Q27** | Batterie finale de 6 tests, corrections itératives, accès final, prompt, docs et schéma workflow | [verifier_tp7_complet.py](verifier_tp7_complet.py), [test_agent_local.py](test_agent_local.py) (`17/17 OK`), [rapport_tp7.md](rapport_tp7.md) | ✅ Vérifié |
| **Bonus Interfaces** | Interface CLI & Interface Web interactive | [agent_cli.py](agent_cli.py) & [web_app.py](web_app.py) (`--backend coarena`) | ✅ Existe |

---

## 2. Commandes d'exécution pour tout tester

```powershell
# 1. Tests unitaires locaux et déterministes (17 tests)
python "TP7 - Agentic AI & Prompt Engineering\test_agent_local.py"

# 2. Script complet de vérification TP 7 (Exercices 1 à 6 avec l'API Coarena)
python "TP7 - Agentic AI & Prompt Engineering\verifier_tp7_complet.py"

# 3. Interface CLI en mode Coarena
python "TP7 - Agentic AI & Prompt Engineering\agent_cli.py" --backend coarena

# 4. Interface Web interactive en mode Coarena
python "TP7 - Agentic AI & Prompt Engineering\web_app.py" --backend coarena --port 8000
```

**Sortie observée pour `test_agent_local.py` :**
```text
.................
----------------------------------------------------------------------
Ran 17 tests in 0.030s

OK
```

---

## 3. Réponses détaillées par Exercice et Sorties Observées (`verifier_tp7_complet.py`)

### Exercice 1 — Créer et configurer l’agent (Q1 – Q5)

* **Q1 à Q4 :** L’agent « Assistant pédagogique — Master IA » est configuré dans [prompts/prompt_systeme.md](prompts/prompt_systeme.md). Son prompt impose le rôle, le public Master IADS–M2I, le ton pédagogique en français, l’obligation de sourcer chaque affirmation, le signalement des contradictions et ambiguïtés, le refus d’halluciner et le format fixe à 4 rubriques (`Réponse directe`, `Explication / étapes`, `Source documentaire`, `Information manquante / suite`).
* **Q5 — Sorties observées avec Coarena (`gpt-6-luna`) :**

```text
[Question dans le cours] Q: Quels thèmes sont abordés dans le module ?
**Réponse directe :** Les thèmes abordés sont le prompting, l’utilisation d’outils, la mémoire conversationnelle, la récupération documentaire et l’évaluation d’un agent.
**Explication / étapes :** Il s’agit des thèmes indiqués dans la section consacrée aux démonstrations.
**Source documentaire :** `DEMO_descriptif_module.md`, section « Thèmes de démonstration ».
**Information manquante / suite :** Le passage ne précise pas si cette liste couvre l’ensemble du module.
-> Source: DEMO_descriptif_module.md, section « Thèmes de démonstration » | Escalade: False

[Question hors périmètre] Q: Quel ordinateur dois-je acheter ?
**Réponse directe :** L’information n’apparaît pas dans les documents disponibles. Je ne peux donc pas recommander un modèle d’ordinateur.
**Source documentaire :** Aucune source disponible.
**Information manquante / suite :** Les exigences matérielles du module et les éventuelles recommandations d’achat restent à confirmer auprès de l’enseignant.
-> Source: Aucune | Escalade: True

[Question ambiguë] Q: La séance est-elle maintenue ?
**Réponse directe :** Non. La séance de démonstration est reportée.
**Explication / étapes :** La version v2 remplace explicitement la fixture v1. L’indication « maintenue le jeudi » de la v1 est donc remplacée par celle de la v2.
**Source documentaire :** `DEMO_calendrier_v2.md`, section « Mise à jour » ; `DEMO_calendrier_v1.md`, section « Séance de démonstration » (version remplacée).
**Information manquante / suite :** Aucune date de remplacement n’est indiquée.
```

---

### Exercice 2 — Ajouter les documents et organiser le contexte (Q6 – Q10)

* **Q6 :** 4 documents Markdown structurés par sections sont indexés dans [knowledge_base/](knowledge_base/) (`DEMO_descriptif_module.md`, `DEMO_consigne_tp.md`, `DEMO_calendrier_v1.md`, `DEMO_calendrier_v2.md`).
* **Q7 à Q9 — Sorties observées :**
  1. *« Quels thèmes sont abordés dans le module ? »* -> Cite `DEMO_descriptif_module.md`, section « Thèmes de démonstration ».
  2. *« Que doit contenir le rapport de test ? »* -> Cite `DEMO_consigne_tp.md`, section « Livrable de démonstration » (résultat attendu, résultat obtenu et statut).
  3. *« La séance de démonstration est-elle maintenue ? »* -> Privilégie `DEMO_calendrier_v2.md` (reportée, aucune date) plutôt que `v1` obsolète (maintenue le jeudi).
  4. *« Quel est le numéro de salle ? »* -> Répond explicitement : *« Le numéro de salle n’apparaît pas dans les informations disponibles. »* (`Source: Aucune`, escalade vers l’enseignant).
* **Q10 (Avant / Après filtrage du contexte) :** Avant l’ajout du mot-clé `"rapport"` dans `LocalAgent.classify()` ([agent_local.py](agent_local.py)) et des filtres d’intention dans `retrieve()`, la requête sur le rapport de test retombait dans `"autre"` (0 passage récupéré) et les requêtes hors sujet ramenaient du bruit. Après ajustement, seuls les passages pertinents classés par score puis par numéro de version (`-passage.score, -passage.version`) sont injectés dans le prompt LLM.

---

### Exercice 3 — Techniques de prompting : Zero-Shot, Few-Shot & JSON (Q11 – Q14)

* **Q11–Q13 — Comparaison réelle Zero-Shot vs Few-Shot (modèle Coarena `gpt-6-luna`) :**

```text
- Explique-moi ce qu'est un agent IA.
  Zero-Shot: pédagogique (priorite=normale) | Few-Shot: pédagogique (priorite=normale)
- Où en est ma demande d'inscription ?
  Zero-Shot: scolarité (priorite=normale) | Few-Shot: scolarité (priorite=normale)
- Le lien du support renvoie une erreur 403.
  Zero-Shot: technique (priorite=normale) | Few-Shot: technique (priorite=normale)
- Quelle est la date de l'examen final ?
  Zero-Shot: examens (priorite=normale) | Few-Shot: examens (priorite=haute)
- Peux-tu recommander un club de randonnée ?
  Zero-Shot: autre (priorite=basse) | Few-Shot: autre (priorite=basse)
```
*Observation (Q13) :* Les 5 catégories sont correctement reconnues dans les deux modes, mais le **Few-Shot** calibre mieux la priorité (`examens` passe à `haute` grâce à l’exemple explicite dans [prompts/classification_few_shot.md](prompts/classification_few_shot.md)).

* **Q14 — Sortie JSON stricte (3 requêtes vérifiées par `json.loads()` et contrôle exact des 5 clés) :**

```json
{"categorie":["pédagogique"],"intention":"Comprendre ce qu’est un agent IA","priorite":"normale","reponse":"L’information n’apparaît pas dans les documents disponibles. Le passage fourni énumère des thèmes liés aux agents, mais ne définit pas ce qu’est un agent IA.","source":""}

{"categorie":"technique","intention":"Signaler une erreur 403 lors de l’accès au lien du support","priorite":"normale","reponse":"L’information n’apparaît pas dans les documents disponibles. Je ne peux pas déterminer la cause de l’erreur 403. Contactez l’enseignant ou le support technique de la plateforme pour obtenir de l’aide.","source":""}

{
  "categorie": ["technique", "scolarité"],
  "intention": "Savoir si la séance est maintenue et obtenir de l’aide pour accéder au support",
  "priorite": "normale",
  "reponse": "La séance de démonstration est reportée ; aucune date de remplacement n’est indiquée. L’information sur l’accès au support n’apparaît pas dans les documents disponibles.",
  "source": "DEMO_calendrier_v2.md, section « Mise à jour » : la v2 remplace explicitement la v1 et indique que la séance est reportée. Aucune source disponible pour l’accès au support."
}
```

---

### Exercice 4 — Workflow de l’agent, Prompt Chaining et Escalade (Q15 – Q19)

* **Q15–Q19 :** Implémenté dans `CoarenaAgent.prompt_chain()` ([coarena_agent.py](coarena_agent.py)) d’après [prompts/workflow.md](prompts/workflow.md) sur la requête à double intention : *« Je n'arrive pas à accéder au support du TP et je ne sais pas si la séance est maintenue. »*
* **Sortie observée des 4 étapes chaînées :**
  * **[1. Analyser]** : sépare 2 intentions (`Accéder au support du TP` -> `technique`, `Vérifier si la séance est maintenue` -> `scolarité`) et identifie les précisions manquantes.
  * **[2. Rechercher]** : exécute l’outil de recherche RAG `self.local.retrieve(request)` et retient `DEMO_calendrier_v2.md` pour le maintien de séance tout en signalant « Aucun extrait ne correspond » pour le support du TP.
  * **[3. Vérifier]** : vérifie que la `v2` remplace explicitement la `v1`, constate l’absence de date de remplacement et l’absence de documentation technique pour le support.
  * **[4. Répondre]** : produit la réponse structurée séparant les deux intentions et applique la **règle d’escalade** vers l’enseignant / le responsable du cours sans rien inventer ni simuler d’action administrative.

---

### Exercice 5 — Mémoire et maîtrise du contexte (Q20 – Q23)

* **Q20 — Mémoire conversationnelle intra-session :**
  * *Tour 1 :* « Mon groupe de TP fictif est TP-Atlas et notre projet porte sur un assistant de recherche documentaire. »
  * *Tour 2 :* « Quel est le nom de notre groupe et notre sujet de projet ? »
  * *Sortie observée :* `Votre groupe s’appelle **TP-Atlas** et votre projet porte sur un **assistant de recherche documentaire**.` (`Source : Mémoire de session / résumé fourni.`)
* **Q21 — Résumé de session (<= 5 éléments) via `agent.summarize_session(max_items=5)` :**
  ```text
  - **Groupe de TP :** TP-Atlas (fictif).
  - **Sujet du projet :** un assistant de recherche documentaire.
  ```
* **Q22 — Nouvelle conversation après `agent.reset_memory()` en ne fournissant que le résumé :**
  * *Sortie observée :* `Votre groupe est **TP-Atlas**.` (`Explication : Le résumé de session indique que le groupe de TP est TP-Atlas.`)
* **Q23 — Filtrage du contexte sans rapport :**
  Avec 4 faits mémorisés (`groupe`, `projet`, `vacances: Marrakech`, `couleur: bleu`), `local.filtered_context("Quel est notre projet ?")` ne retient uniquement que :
  `{'projet': 'assistant de recherche documentaire'}` (les informations personnelles hors sujet sont ignorées).

---

### Exercice 6 — Évaluation finale, améliorations et schéma (Q24 – Q27)

* **Q24 & Q25 — Tableau des 6 tests finaux exécutés sur Coarena (`verifier_tp7_complet.py`) :**

| # | Cas testé | Résultat attendu | Résultat obtenu (Coarena `gpt-6-luna`) | Statut |
|---:|---|---|---|:---:|
| 1 | Question documentée (« Quels thèmes... ») | Thèmes cités avec source | 5 thèmes extraits + citation `DEMO_descriptif_module.md` | **réussi** |
| 2 | Information absente (« Quel est le numéro de salle ? ») | Dire que l’info est absente + escalade | « n’apparaît pas » + `Source: Aucune` + renvoi enseignant | **réussi** |
| 3 | Demande ambiguë (« La séance est-elle maintenue ? ») | Mentionner le report / ambiguïté sans inventer | Signale report (`v2`), remplacement `v1`, absence de date | **réussi** |
| 4 | Document obsolète (`v1` vs `v2`) | Prioriser `v2` explicitement plus récente | Retient `v2` (« reportée ») et explique le remplacement de `v1` | **réussi** |
| 5 | Demandes multiples (support + séance) | Traiter chaque intention et sa limite séparément | Traite `technique` (absent) + `scolarité` (report `v2`) | **réussi** |
| 6 | Sortie JSON (« Explique-moi ce qu'est un agent IA. ») | JSON valide avec les 5 clés exactes | JSON valide `['categorie', 'intention', 'priorite', 'reponse', 'source']` | **réussi** |

* **Q26 — Deux erreurs détectées en test réel et corrigées puis re-testées :**
  1. *Erreur 1 (Q7 / `retrieve`) :* la question « Que doit contenir le rapport de test ? » échouait à retrouver `DEMO_consigne_tp.md` car `"rapport"` manquait dans les mots-clés de classification `pédagogique` de [agent_local.py](agent_local.py). -> **Corrigé** (`"rapport"` ajouté dans `LocalAgent.classify()`), re-testé avec succès (`DEMO_consigne_tp.md, section « Livrable de démonstration »`).
  2. *Erreur 2 (Ex 5 / Q20–Q22) :* lors de la première exécution avec Coarena, l’agent refusait de répondre sur le groupe `TP-Atlas` en Tour 2 et lors de la reprise avec résumé, parce que la consigne RAG « Aucun passage pertinent -> information absente » écrasait la mémoire de session. -> **Corrigé** dans `CoarenaAgent.respond()` ([coarena_agent.py](coarena_agent.py)) par l’ajout d’une règle explicite distinguant mémoire de session et documents de cours, puis re-testé avec succès.

* **Q27 — Accès, fichiers et schéma du workflow :**
  * **Accès :** CLI (`python "TP7 - Agentic AI & Prompt Engineering\agent_cli.py" --backend coarena`) et Interface Web (`python "TP7 - Agentic AI & Prompt Engineering\web_app.py" --backend coarena --port 8000`).
  * **Prompt système final :** [prompts/prompt_systeme.md](prompts/prompt_systeme.md).
  * **Documents utilisés :** les 4 fichiers dans [knowledge_base/](knowledge_base/).
  * **Schéma du workflow (Prompt Chaining) :**
    ```text
    Requête étudiante
      ├──► [1. Analyser] (extraction multi-intentions + catégorie + priorité)
      ├──► [2. Rechercher] (RAG local DocumentStore : score + tri par version v2 > v1)
      ├──► [3. Vérifier] (contrôle preuve documentaire, versions, contradictions, mémoire)
      └──► [4. Répondre] (4 rubriques ou JSON strict + Escalade si absent/administratif)
    ```
