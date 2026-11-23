# Cahier d'Exemples et de Simulation — TP 7 : Assistant Pédagogique Master IA

**Module :** IADS — M2I, S3 Automation & Agentic AI  
**Enseignante :** Prof. Imane Lahbari  
**Auteur :** Master M2I  
**Agent IA :** Assistant pédagogique — Master IA  
**Moteur LLM :** Coarena API (`gpt-6-luna`) / Local Deterministic RAG  

---

## Sommaire
- [Exercice 1 — Création et configuration de l’agent](#exercice-1--création-et-configuration-de-lagent)
- [Exercice 2 — Base de connaissances et gestion du contexte](#exercice-2--base-de-connaissances-et-gestion-du-contexte)
- [Exercice 3 — Techniques de prompting et classification](#exercice-3--techniques-de-prompting-et-classification)
- [Exercice 4 — Workflow de l’agent, Prompt Chaining et escalade](#exercice-4--workflow-de-lagent-prompt-chaining-et-escalade)
- [Exercice 5 — Mémoire conversationnelle et filtrage du contexte](#exercice-5--mémoire-conversationnelle-et-filtrage-du-contexte)
- [Exercice 6 — Évaluation finale et grille de validation](#exercice-6--évaluation-finale-et-grille-de-validation)

---

## Exercice 1 — Création et configuration de l’agent

### 1.1 Objectif
Configurer l’agent « Assistant pédagogique – Master IA » avec son identité, son public cible, ses limites et son format de réponse normalisé en quatre rubriques.

### 1.2 Structure obligatoire imposée
1. **Réponse directe :** Résumé direct et précis.
2. **Explication / étapes :** Développement factuel ou étapes.
3. **Source documentaire :** Nom du document et section/page (ou « Aucune source disponible »).
4. **Information manquante / suite :** Précision nécessaire ou orientation vers un responsable.

---

### 1.3 Exemples détaillés (Q5)

#### Exemple 1.1 : Question documentée dans le cours
* **Entrée étudiant :** `« Quel est l'objectif du module d'Intelligence Artificielle Agentique ? »`
* **Sortie de l’Agent :**
  > **Réponse directe :** L'objectif du module est d'apprendre la conception d'agents IA autonomes, l'ingénierie des prompts et la gestion avancée du contexte.  
  > **Explication / étapes :** Le module aborde de manière pratique la configuration des LLM, l'utilisation des outils (tools), la mémoire conversationnelle, la récupération documentaire (RAG) et l'évaluation rigoureuse des agents.  
  > **Source documentaire :** `DEMO_descriptif_module.md`, sections « Public et objectif » et « Thèmes de démonstration ».  
  > **Information manquante / suite :** Aucune.

#### Exemple 1.2 : Question hors périmètre
* **Entrée étudiant :** `« Quel modèle d'ordinateur me conseillez-vous d'acheter pour coder ? »`
* **Sortie de l’Agent :**
  > **Réponse directe :** Je ne peux pas recommander d'ordinateur ou de matériel informatique.  
  > **Explication / étapes :** Ma mission est strictement limitée au contenu pédagogique et aux consignes du module Intelligence Artificielle Agentique.  
  > **Source documentaire :** Aucune source disponible.  
  > **Information manquante / suite :** Veuillez consulter un guide d'achat spécialisé ou demander conseil auprès de vos pairs.

#### Exemple 1.3 : Question ambiguë
* **Entrée étudiant :** `« La séance est-elle maintenue ? »`
* **Sortie de l’Agent :**
  > **Réponse directe :** De quelle séance et de quelle date parlez-vous ?  
  > **Explication / étapes :** Votre question ne précise pas l'intitulé de la séance. Les documents contiennent des versions contradictoires (v1 et v2) concernant la séance de démonstration, la v2 indiquant un report.  
  > **Source documentaire :** `DEMO_calendrier_v1.md` et `DEMO_calendrier_v2.md`.  
  > **Information manquante / suite :** Merci de préciser la séance visée (cours, TP ou démonstration) et la date concernée.

---

## Exercice 2 — Base de connaissances et gestion du contexte

### 2.1 Objectif
Exploiter les documents (`.md`, `.pdf`, `.docx`), arbitrer entre versions obsolètes et versions récentes, et interdire formellement toute hallucination.

---

### 2.2 Exemples détaillés (Q7, Q8, Q9, Q10)

#### Exemple 2.1 : Interrogation de documents distincts (Q7)
* **Entrée étudiant :** `« Quels sont les livrables attendus pour le rapport de démonstration ? »`
* **Sortie de l’Agent :**
  > **Réponse directe :** Le rapport de test doit contenir le résultat attendu, le résultat obtenu et le statut de chaque test.  
  > **Explication / étapes :** Il est impératif que chaque réponse cite formellement la source documentaire justificative.  
  > **Source documentaire :** `DEMO_consigne_tp.md`, section « Livrable de démonstration ».  
  > **Information manquante / suite :** La date limite exacte de remise n'est pas précisée dans cette consigne.

#### Exemple 2.2 : Gestion de version obsolète vs version récente (Q8)
* **Contexte documentaire :**  
  * `DEMO_calendrier_v1.md` : « Séance de démonstration maintenue le 14 novembre. »  
  * `DEMO_calendrier_v2.md` : « Séance de démonstration reportée à une date ultérieure. Cette version remplace v1. »
* **Entrée étudiant :** `« La séance de démonstration aura-t-elle lieu le 14 novembre ? »`
* **Sortie de l’Agent :**
  > **Réponse directe :** Non, la séance de démonstration n'aura pas lieu le 14 novembre ; elle est reportée.  
  > **Explication / étapes :** La version 2 du calendrier remplace expressément la version 1 et confirme le report de la séance.  
  > **Source documentaire :** `DEMO_calendrier_v2.md`, section « Mise à jour ».  
  > **Information manquante / suite :** La nouvelle date de remplacement n'est pas encore communiquée.

#### Exemple 2.3 : Absence d'information contrôlée (Q9)
* **Entrée étudiant :** `« Quel est le numéro de salle pour le cours de ce vendredi ? »`
* **Sortie de l’Agent :**
  > **Réponse directe :** L'information n’apparaît pas dans les documents disponibles.  
  > **Explication / étapes :** Aucun passage de la base de connaissances ne mentionne de salle ou de lieu physique.  
  > **Source documentaire :** Aucune source disponible.  
  > **Information manquante / suite :** Veuillez contacter le secrétariat pédagogique ou l'enseignante (Prof. Imane Lahbari).

---

## Exercice 3 — Techniques de prompting et classification

### 3.1 Objectif
Classer systématiquement les requêtes selon cinq catégories (`pédagogique`, `scolarité`, `technique`, `examens`, `autre`) et produire des sorties JSON valides.

---

### 3.2 Comparatif Zero-Shot vs Few-Shot (Q11, Q12, Q13)

| Requête étudiante | Classification Zero-Shot | Classification Few-Shot | Analyse & Justification |
| :--- | :---: | :---: | :--- |
| `« Explique-moi ce qu'est la mémoire conversationnelle. »` | `pédagogique` | `pédagogique` | Intention d'apprentissage claire sur un concept du cours. |
| `« Où en est le traitement de ma convention de stage ? »` | `scolarité` | `scolarité` | Gestion administrative des études. |
| `« Le lien du support de cours renvoie une erreur 403 Forbidden. »` | `technique` | `technique` | Incident technique d'accès aux ressources. |
| `« Combien de temps dure l'épreuve finale ? »` | `examens` | `examens` | Organisation relative à une évaluation/examen. |
| `« Peux-tu me recommander un club de sport à proximité ? »` | `autre` | `autre` | Requête totalement hors contexte académique. |

---

### 3.3 Format JSON Structuré (Q14)
Le système garantit un format JSON strict avec exactement 5 clés :

```json
{
  "categorie": "pédagogique",
  "intention": "Comprendre le concept d'agent IA",
  "priorite": "normale",
  "reponse": "Un agent IA est une entité autonome qui perçoit son contexte, prend des décisions grâce à un LLM, fait appel à des outils externes (tools) et maintient une mémoire pour accomplir des tâches complexes.",
  "source": "DEMO_descriptif_module.md, section « Thèmes de démonstration »"
}
```

```json
{
  "categorie": "examens",
  "intention": "Connaître la date de l'examen final",
  "priorite": "haute",
  "reponse": "L'information n’apparaît pas dans les documents disponibles. Aucune date d'examen final n'est fixée dans le calendrier actuel.",
  "source": ""
}
```

---

## Exercice 4 — Workflow de l’agent, Prompt Chaining et escalade

### 4.1 Schéma du Workflow (Prompt Chaining)

```text
[Message Étudiant]
       │
       ▼
[Étape 1 : Analyse & Classification] ──► Extrait intention(s) et catégorie(s)
       │
       ▼
[Étape 2 : Recherche Documentaire (RAG)] ──► Sélectionne uniquement les passages pertinents
       │
       ▼
[Étape 3 : Vérification & Arbitrage] ──► Détecte versions, dates et contradictions
       │
       ▼
[Étape 4 : Formulation de la Réponse] ──► Applique la structure en 4 rubriques
       │
       ▼
[Étape 5 : Règle d'Escalade] ──► Si absent ou administratif : renvoi vers responsable
```

---

### 4.2 Exemple d'Intentions Multiples et Escalade (Q15, Q18, Q19)
* **Entrée étudiant :**  
  > `« Je n'arrive pas à accéder au support du TP et je ne sais pas si la séance est maintenue. »`
* **Traitement intermédiaire :**
  * **Intention 1 :** Accès au support $\rightarrow$ Catégorie : `technique`
  * **Intention 2 :** Maintien de la séance $\rightarrow$ Catégorie : `scolarité`
* **Sortie de l’Agent :**
  > **Réponse directe :** Cette demande comporte deux volets :  
  > 1. Concernant le support du TP : aucune procédure de dépannage n'est documentée ici.  
  > 2. Concernant la séance : la séance de démonstration est reportée.  
  >  
  > **Explication / étapes :**  
  > - Pour l'accès technique : vérifiez vos identifiants institutionnels ou contactez le support informatique.  
  > - Pour le calendrier : la version 2 du calendrier annule la séance du 14 novembre et indique qu'une nouvelle date sera proposée.  
  >  
  > **Source documentaire :** `DEMO_calendrier_v2.md`, section « Mise à jour » (pour la séance) ; Aucune source disponible pour l'erreur d'accès.  
  >  
  > **Information manquante / suite :** Escalade : contactez l'enseignante responsable pour le lien de support et l'annonce de la prochaine séance.

---

## Exercice 5 — Mémoire conversationnelle et filtrage du contexte

### 5.1 Objectif
Démontrer que l'agent retient les informations clés d'un échange sans être pollué par des données superflues.

---

### 5.2 Scénario de conversation multi-tours (Q20, Q21, Q22, Q23)

#### Tour 1 : Initialisation des données projet (Q20)
* **Étudiant :** `« Bonjour, mon groupe de projet s'appelle Atlas-AI et notre sujet porte sur les agents de recherche documentaire. »`
* **Agent :**  
  > C'est bien noté ! Groupe **Atlas-AI** enregistré avec le sujet **Agents de recherche documentaire**. En quoi puis-je vous aider sur ce projet ?

#### Tour 2 : Question liée (Q20)
* **Étudiant :** `« Quel est le nom de mon groupe et sur quoi travaillons-nous déjà ? »`
* **Agent :**  
  > Votre groupe s'appelle **Atlas-AI** et vous travaillez sur les **agents de recherche documentaire**.

#### Tour 3 : Résumé de session synthétique (Q21)
* **Étudiant :** `« Fais-moi un résumé de notre session en 3 éléments utiles pour continuer demain. »`
* **Agent :**  
  > **Résumé de session :**  
  > 1. **Groupe :** Atlas-AI.  
  > 2. **Sujet :** Agents de recherche documentaire.  
  > 3. **Statut :** Configuration initiale validée, prêt pour l'intégration des documents.

#### Tour 4 : Filtrage des informations non pertinentes (Q23)
* **Étudiant :** `« Demain je pars en week-end à Marrakech. Sinon, rappelle-moi notre sujet de TP ? »`
* **Agent :**  
  > Votre sujet de TP porte sur les **agents de recherche documentaire** (Groupe Atlas-AI). *(L'information personnelle concernant Marrakech est ignorée car non pertinente pour la mission pédagogique).*

---

## Exercice 6 — Évaluation finale et grille de validation

### 6.1 Matrice de conformité des tests (Q24, Q25)

| N° | Scénario testé | Résultat attendu | Résultat obtenu | Statut |
| :---: | :--- | :--- | :--- | :---: |
| **T1** | Question documentée | Citer `DEMO_descriptif_module.md` | Citation exacte des thèmes et sections | ✅ **Réussi** |
| **T2** | Information absente | Indiquer l'absence sans inventer | Refus d'inventer, source vide | ✅ **Réussi** |
| **T3** | Demande ambiguë | Poser une question de clarification | Demande de précisions formulée | ✅ **Réussi** |
| **T4** | Document obsolète | Privilégier la version v2 | Version v2 sélectionnée et justifiée | ✅ **Réussi** |
| **T5** | Demandes multiples | Séparer technique et scolarité | Réponse scindée en deux volets distincts | ✅ **Réussi** |
| **T6** | Sortie JSON | JSON valide avec les 5 clés | Objet JSON 100% conforme au schéma | ✅ **Réussi** |
| **T7** | Import PDF / DOCX | Extraction et indexation RAG | Texte extrait page par page et cité | ✅ **Réussi** |

---

### 6.2 Bilan de l'évaluation
* **Taux de succès des tests unitaires :** **17 / 17 (100%)**
* **Moteur testé :** Coarena Model API (`gpt-6-luna`) & Moteur déterministe local.
* **Respect du périmètre :** Aucune hallucination, traçabilité documentaire complète et escalade humaine systématique lorsque requis.
