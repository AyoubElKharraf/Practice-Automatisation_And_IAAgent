# Rapport pédagogique — Mini Projet TP9

## 0. Résumé de la demande et agents mobilisés
- Session: `138ba188-8f29-47d3-800c-a6be7b55dcf6`
- Demande: Préparez un bilan pédagogique complet : supports TP7, volumes horaires, conflits Monday/Tuesday, analyse OCR de l'annexe, mesures de salle et validation.
- Organisation: superviseur centralisé hiérarchique (`Supervisor Agent`), workers parallèles
- Agents mobilisés: Document Agent, Planning & Course Agent, Multimodal / OCR Agent, Classroom Sensor Agent, Validation Agent, Reporter Agent
- Outil TP8 appelé par le Reporter: `Report_Generator`

## Preuves documentaires TP7
- **DEMO_calendrier_v1.md** (v1) : La séance de démonstration est indiquée comme maintenue le jeudi.
- **DEMO_descriptif_module.md** (v1) : Prompting, utilisation d’outils, mémoire conversationnelle, récupération documentaire et évaluation d’un agent.
- **DEMO_calendrier_v2.md** (v2) : Cette version v2 remplace explicitement la fixture v1. La séance de démonstration est indiquée comme reportée. Aucune date de remplacement n’est fournie.

## 1. Volumes horaires (TP8)
- AI Agentic: 6 séances × 3 h = 18 h
- Machine Learning: 8 séances × 2 h = 16 h
- Deep Learning: 5 séances × 3 h = 15 h
- **Total: 49 h**

## 2. Conflits dans la source structurée TP8
- Monday: [{'course1': 'AI Agentic', 'course2': 'Machine Learning', 'time_course1': '9h-12h', 'time_course2': '10h-12h', 'conflict_interval': '10h-12h', 'overlap_duration': 2}]
- Tuesday: aucun conflit

### Sortie brute `Report_Generator` (outil TP8)
```text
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

## 3. Planning provisoire OCR
- Source: planning provisoire (annexe A simulée — image absente du PDF)
- Statut OCR: DONE
- Texte brut: AI Agentic Monday 9h-12h
Machine Learning Monday 14h-16h
Deep Learning Tuesday 14h-17h
- Structuré: [{'course': 'Ai Agentic', 'day': 'Monday', 'start': 9.0, 'end': 12.0, 'confidence': 'unknown', 'source': 'OCR'}, {'course': 'Machine Learning', 'day': 'Monday', 'start': 14.0, 'end': 16.0, 'confidence': 'unknown', 'source': 'OCR'}, {'course': 'Deep Learning', 'day': 'Tuesday', 'start': 14.0, 'end': 17.0, 'confidence': 'unknown', 'source': 'OCR'}]

## 4. Divergences entre les sources, provenance et validation
- Machine Learning - Monday: TP8={'start': 10, 'end': 12, 'source': 'TP8 SCHEDULE_DB'} / OCR={'start': 14.0, 'end': 16.0, 'source': 'planning provisoire (annexe A simulée — image absente du PDF)'} | Provenance: TP8 SCHEDULE_DB vs planning provisoire (annexe A simulée — image absente du PDF) | Statut: [VALIDATION_HUMAIN_REQUISE]
- Stratégie de fusion: Intermediate Fusion | Statut global: EN_ATTENTE_VALIDATION_RESPONSABLE

## 5. Mesures de salle (IoT simulé)
- Constats: ['Surcharge: 34 personnes pour une capacité de 30', 'CO2 élevé: 1250 ppm (seuil 1000 ppm)']
- Horodatage/source: 2026-12-07T18:14:21+00:00 / Simulated classroom sensor
- Proposition: ["Réduire l'effectif ou déplacer le cours", 'Ventiler la salle', 'Abaisser le niveau sonore', "Allumer le projecteur si l'activité le nécessite"]
- Aucune commande physique exécutée.

## 6. Erreurs éventuelles, tâches non terminées et décisions en attente
- Erreurs / escalades: Aucune erreur critique
- Tâches non terminées: Aucune
- Validation humaine obligatoire avant toute modification du planning officiel.
- Notification réelle et action administrative désactivées dans ce prototype.

## 7. Preuves et traçabilité
- Messages inter-agents: 15
- Outils appelés (6): ['Course_Search', 'Course_Search', 'Course_Search', 'Schedule_Checker', 'Schedule_Checker', 'Report_Generator']
- Provenance: TP8 SCHEDULE_DB, TP7 knowledge_base, image/fixture OCR provisoire.
