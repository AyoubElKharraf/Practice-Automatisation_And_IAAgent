# TP 6 : Réponses Complètes, Vérification des Concepts & Exemples Exécutables

**Module :** Master (S3) : M2I – AI&DB Automation & Agentic AI  
**Professeur :** Prof. Imane Lahbari  
**PDF de référence :** `TP 6 premier Agen AI.pdf`  
**Objectif du TP :** Apprendre à configurer un LLM, ajouter des Tools et une mémoire, et créer un agent capable d’agir sur des instructions.

---

## 1. Matrice de vérification des concepts du PDF dans le projet

| Partie & Question du PDF | Concept demandé dans le PDF                                            | Fichier / Symbole dans le projet                                                                                             |   Statut   |
| :----------------------- | :--------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------- | :--------: |
| **Partie 1 — Q1**        | Environnement virtuel Python créé et activé                            | `TP6 - Agentic AI/venv/` (Python 3.14)                                                                                       | ✅ Existe  |
| **Partie 1 — Q2**        | Bibliothèques `langchain`, `openai`, `python-dotenv`                   | [requirements.txt](requirements.txt) + `venv` (`langchain`, `langchain-openai`, `langchain-groq`, `openai`, `python-dotenv`) | ✅ Existe  |
| **Partie 1 — Q3**        | Fichier `.env` avec `OPENAI_API_KEY`                                   | [.env](.env) & [.env.example](.env.example) (`COARENA_API_KEY`, `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `GROQ_API_KEY`)         | ✅ Existe  |
| **Partie 1 — Q4**        | Script Python chargeant et affichant la clé via `os.getenv()`          | [partie1_env.py](partie1_env.py) (`check_api_key()`)                                                                         | ✅ Vérifié |
| **Partie 2 — Q5**        | Instancier un LLM avec `ChatOpenAI` de LangChain                       | [llm_factory.py](llm_factory.py) (`get_llm()` avec `ChatOpenAI`)                                                             | ✅ Vérifié |
| **Partie 2 — Q6**        | Température à `0.2` vs variation (`1.0`) et comparaison                | [partie2_llm.py](partie2_llm.py) (`run_partie2()`)                                                                           | ✅ Vérifié |
| **Partie 2 — Q7**        | Question simple « Écris une phrase motivante pour moi »                | [partie2_llm.py](partie2_llm.py)                                                                                             | ✅ Vérifié |
| **Partie 3 — Q8**        | Tool Python `addition` (somme de deux nombres)                         | [partie3_tools.py](partie3_tools.py) & [partie5_6_agent.py](partie5_6_agent.py) (`@tool def addition`)                       | ✅ Vérifié |
| **Partie 3 — Q9**        | Test séparé du Tool `addition`                                         | [partie3_tools.py](partie3_tools.py) (`addition.invoke(...)`)                                                                | ✅ Vérifié |
| **Partie 3 — Q10**       | Second Tool `celsius_to_fahrenheit`                                    | [partie3_tools.py](partie3_tools.py) & [partie5_6_agent.py](partie5_6_agent.py) (`@tool def celsius_to_fahrenheit`)          | ✅ Vérifié |
| **Partie 3 — Q11**       | Description claire sur chaque Tool (`docstring`)                       | Docstrings sur `@tool` dans `partie3_tools.py` et `partie5_6_agent.py`                                                       | ✅ Vérifié |
| **Partie 4 — Q12**       | `ConversationBufferMemory` pour conserver le contexte                  | [partie4_memory.py](partie4_memory.py) (`ConversationBufferMemory`)                                                          | ✅ Vérifié |
| **Partie 4 — Q13**       | Test avec 2 questions successives et observation du contexte           | [partie4_memory.py](partie4_memory.py) (`ConversationChain`)                                                                 | ✅ Vérifié |
| **Partie 5 — Q14**       | Agent ReAct / Tool-Calling associant LLM + Tools + Memory              | [partie5_6_agent.py](partie5_6_agent.py) (`create_agent_react()`)                                                            | ✅ Vérifié |
| **Partie 5 — Q15**       | `AgentExecutor` pour orchestrer les actions de l'agent                 | [partie5_6_agent.py](partie5_6_agent.py) (`AgentExecutor(..., verbose=True)`)                                                | ✅ Vérifié |
| **Partie 5 — Q16**       | Commande simple : « Calcule 12 + 8 »                                   | [partie5_6_agent.py](partie5_6_agent.py) (`q16`)                                                                             | ✅ Vérifié |
| **Partie 5 — Q17**       | Question nécessitant la mémoire : « Rappelle-moi le calcul précédent » | [partie5_6_agent.py](partie5_6_agent.py) (`q17`)                                                                             | ✅ Vérifié |
| **Partie 6 — Q18**       | Convertir 25°C en Fahrenheit                                           | [partie5_6_agent.py](partie5_6_agent.py) (`q18`)                                                                             | ✅ Vérifié |
| **Partie 6 — Q19**       | Série de 3 questions liées pour vérifier la mémoire                    | [partie5_6_agent.py](partie5_6_agent.py) (`q19_1`, `q19_2`, `q19_3`)                                                         | ✅ Vérifié |
| **Partie 6 — Q20**       | Combiner plusieurs Tools (« Calcule 5 + 7 puis convertis... »)         | [partie5_6_agent.py](partie5_6_agent.py) (`q20`)                                                                             | ✅ Vérifié |
| **Bonus Interface**      | Console web & graphique de test et conversation                        | [web_interface.py](web_interface.py) & [interface_tp6.py](interface_tp6.py)                                                  | ✅ Vérifié |

---

## 2. Réponses détaillées aux questions avec commandes d'exécution et sorties observées

### Partie 1 : Préparation de l’environnement (Q1 – Q4)

- **Q1 à Q3 :** L'environnement virtuel `venv/` est configuré avec les paquets `langchain`, `langchain-openai`, `openai`, `python-dotenv`, et le fichier `.env` contient `OPENAI_API_KEY` (avec `OPENAI_BASE_URL="https://coarena.ai/api/v1"` et `COARENA_API_KEY`).
- **Q4 — Commande d'exécution :**
  ```powershell
  & "TP6 - Agentic AI\venv\Scripts\python.exe" "TP6 - Agentic AI\partie1_env.py"
  ```
- **Sortie observée :**
  ```text
  ==================================================
  Vérification des clés API (Partie 1)
  ==================================================
  [SUCCÈS] COARENA_API_KEY détectée : coa_2574...cea4
  [INFO] OPENAI_API_KEY détectée : coa_2574...cea4
  [SUCCÈS] GROQ_API_KEY valide : gsk_UwTn...A849
  ```

---

### Partie 2 : Configuration du LLM (Q5 – Q7)

- **Q5 :** Le LLM est instancié dans `llm_factory.py` via `langchain_openai.ChatOpenAI` (modèle `gpt-6-luna` via Coarena).
- **Q6 (Explication de la température) :**
  - **Température = `0.2` :** Réduit l'aléa lors de l'échantillonnage des tokens. Les réponses sont **plus précises, cohérentes et déterministes** (recommandé pour les agents qui appellent des outils).
  - **Température = `1.0` :** Augmente la diversité lexicale et la créativité des formulations.
- **Q7 — Commande d'exécution :**
  ```powershell
  & "TP6 - Agentic AI\venv\Scripts\python.exe" "TP6 - Agentic AI\partie2_llm.py"
  ```
- **Sortie observée :**

  ```text
  ============================================================
  Partie 2 : Configuration et test du LLM
  ============================================================

  Prompt test : 'Écris une phrase motivante pour moi'

  --- Test avec température = 0.2 (Précis, stable) ---
  Réponse : Même les petits pas d’aujourd’hui te rapprochent de la personne que tu veux devenir.

  --- Test avec température = 1.0 (Plus créatif, varié) ---
  Réponse : Tu as déjà en toi la force nécessaire pour avancer : fais confiance à tes efforts, un pas après l’autre.
  ```

---

### Partie 3 : Création de Tools (Q8 – Q11)

- **Q8 à Q11 :** Les deux outils `addition` et `celsius_to_fahrenheit` sont décorés avec `@tool` et dotés de docstrings explicites afin que le LLM sache exactement quand les appeler et quels arguments transmettre.
- **Commande d'exécution :**
  ```powershell
  & "TP6 - Agentic AI\venv\Scripts\python.exe" "TP6 - Agentic AI\partie3_tools.py"
  ```
- **Sortie observée :**

  ```text
  ============================================================
  Partie 3 : Test séparé des Tools
  ============================================================

  --- Test 1 : Tool addition ---
  Tool name: addition
  Tool description: Calcule la somme de deux nombres a et b. Utile pour faire des additions arithmétiques.
  Addition(12.5, 7.5) = 20.0

  --- Test 2 : Tool celsius_to_fahrenheit ---
  Tool name: celsius_to_fahrenheit
  Tool description: Convertit une température exprimée en degrés Celsius (°C) vers Fahrenheit (°F).
  Formule utilisée : (celsius * 9/5) + 32.
  celsius_to_fahrenheit(25.0°C) = 77.0°F

  [SUCCÈS] Tous les tests de Tools ont réussi avec succès !
  ```

---

### Partie 4 : Ajout d’une Memory (Q12 – Q13)

- **Q12 & Q13 :** Une `ConversationBufferMemory` est associée à une `ConversationChain`. Le contexte de la première phrase (_« Alice »_, _« Paris »_) est réinjecté automatiquement dans le prompt de la seconde question.
- **Commande d'exécution :**
  ```powershell
  & "TP6 - Agentic AI\venv\Scripts\python.exe" "TP6 - Agentic AI\partie4_memory.py"
  ```
- **Sortie observée :**

  ```text
  Utilisateur: Bonjour, je m'appelle Alice et j'habite à Paris.
  Agent: Bonjour Alice, enchanté ! Paris est une belle ville. Comment se passe votre journée ?

  Utilisateur: Quel est mon prénom et où est-ce que j'habite ?
  Agent: Vous vous appelez Alice et vous habitez à Paris.
  ```

---

### Parties 5 & 6 : Création de l’Agent et Tests pratiques (Q14 – Q20)

- **Q14 & Q15 :** `create_agent_react()` assemble `get_llm(temperature=0.0)` + `[addition, celsius_to_fahrenheit]` + `ConversationBufferMemory(memory_key="chat_history", return_messages=True)` via `create_tool_calling_agent` et `AgentExecutor(..., verbose=True)`.
- **Commande d'exécution :**
  ```powershell
  & "TP6 - Agentic AI\venv\Scripts\python.exe" "TP6 - Agentic AI\partie5_6_agent.py"
  ```
- **Sorties observées pour Q16 à Q20 :**
  - **Q16 (« Calcule 12 + 8 ») :** Appelle `addition({'expression': '12 + 8'})` $\rightarrow$ `12 + 8 = 20.`
  - **Q17 (« Rappelle-moi le calcul précédent ») :** Sans appel d'outil inutile, consulte la mémoire $\rightarrow$ `Le calcul précédent était 12 + 8, et le résultat est 20.`
  - **Q18 (« Convertis 25°C en Fahrenheit ») :** Appelle `celsius_to_fahrenheit({'celsius': '25'})` $\rightarrow$ `25 °C = 77 °F.`
  - **Q19 (Série de 3 questions liées sur le projet RoboPulse) :**
    1. _« J'ai un projet de recherche en robotique qui s'appelle RoboPulse. »_ $\rightarrow$ Enregistré.
    2. _« Ce projet a débuté il y a 3 ans et a une équipe de 4 ingénieurs. »_ $\rightarrow$ Enregistré.
    3. _« Résume-moi les informations de mon projet... »_ $\rightarrow$ `**RoboPulse** est un projet de recherche en robotique lancé il y a 3 ans. Son équipe compte 4 ingénieurs.`
  - **Q20 (« Calcule 5 + 7 puis convertis le résultat en Fahrenheit... ») :** Chaîne automatiquement les deux outils :
    1. `addition({'expression': '5 + 7'})` $\rightarrow$ `12`
    2. `celsius_to_fahrenheit({'celsius': '12'})` $\rightarrow$ `53.6°F`
    3. Réponse finale : `5 + 7 = 12. Si 12 était une température en Celsius, cela ferait **53,6 °F**.`

---

## 3. Exemple d'utilisation interactive en Web UI

Pour tester manuellement de nouvelles questions et vérifier la mémoire en direct :

```powershell
& "TP6 - Agentic AI\venv\Scripts\python.exe" "TP6 - Agentic AI\web_interface.py" --port 8765
```

Ouvrir `http://127.0.0.1:8765` dans le navigateur.
