# Interopérabilité A2A et MCP

## État d'intégration

- A2A réel: non configuré dans cet environnement.
- Serveur MCP réel: non configuré dans cet environnement.
- Le code local implémente un bus A2A-similaire par messages structurés.

## Spécification opérationnelle A2A

| Élément | Valeur |
|---|---|
| Agent distant | Multimodal / OCR Agent |
| Capacité | OCR, vision, structuration |
| Tâche | Extraire les cours, jours, heures de début et de fin |
| Entrée | `{image_path, image_mime_type, language}` |
| Sortie | `{raw_text, structured, uncertain_fields, source, status}` |
| Exemple REQUEST | `sender=Supervisor Agent, receiver=Multimodal/OCR Agent, performative=REQUEST, context_id=session-id, correlation_id=task-id` |
| Exemple INFORM | `status=DONE, evidence=image_path, result=structured-list` |

## Spécification opérationnelle MCP

| Élément | Valeur |
|---|---|
| Serveur | `tp8-tools-mcp` |
| Outil exposé | `Schedule_Checker` |
| Paramètre | `day: string` |
| Résultat | Conflits, créneaux, indicateur `has_conflict` |
| Exemple | `{"day":"Monday"}` → conflit AI Agentic/Machine Learning de 10 h à 12 h |

Un serveur réel devrait exposer également `Course_Search`, `Calculator` et `Report_Generator` par le même catalogue, avec validation des paramètres et journalisation. Aucun outil MCP réel n'est démarré par le prototype.

## ROS 2 — spécification opérationnelle

- **Topic**: `/classroom/sensors` publie périodiquement les mesures (`occupancy`, `capacity`, `co2_ppm`, `noise_db`, `projector`).
- **Service**: `/classroom/read_once` retourne une mesure ponctuelle avec horodatage et source.
- **Action**: `/classroom/watch` peut démarrer une surveillance longue, publier le feedback, être suivie par le superviseur et annulée avec CancelGoal.
- Toute proposition issue des capteurs passe par le Supervisor puis le responsable humain. Aucun Topic/Service/Action physique n'est activé dans le prototype.

## Boucle perception–action

`Mesures simulées → état partagé → détection occupation/CO2/bruit → alerte contextualisée → proposition sans commande → nouvelle observation`.

## Multimodalité facultative

- ASR/TTS: non configuré; transcription, langue, horodatage et réponse TTS restent à spécifier avec le fournisseur disponible.
- Alternative vidéo: non utilisée. Le format attendu conserverait au moins deux horodatages, images clés et événements détectés avant transmission au superviseur.
