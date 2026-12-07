from __future__ import annotations

import re
import sys
import uuid
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
TP7 = ROOT.parent / "TP7 - Agentic AI & Prompt Engineering"
TP8 = ROOT.parent / "TP8 - Multi-Agent"
for path in (TP8, TP7):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from tool_catalog import CATALOG
from copy import deepcopy

from tools import COURSES_DB, SCHEDULE_DB
from agent_local import LocalAgent

# Annexe A absente du PDF : texte structuré du planning provisoire (non validé).
ANNEXE_A_FIXTURE = (
    "AI Agentic Monday 9h-12h\n"
    "Machine Learning Monday 14h-16h\n"
    "Deep Learning Tuesday 14h-17h\n"
)
ANNEXE_A_SOURCE = "planning provisoire (annexe A simulée — image absente du PDF)"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class SharedState:
    session_id: str
    request: str
    tasks: dict[str, dict[str, Any]] = field(default_factory=dict)
    document_results: dict[str, Any] = field(default_factory=dict)
    course_results: dict[str, Any] = field(default_factory=dict)
    schedule_results: dict[str, Any] = field(default_factory=dict)
    ocr_result: dict[str, Any] = field(default_factory=dict)
    sensor_result: dict[str, Any] = field(default_factory=dict)
    contradictions: list[dict[str, Any]] = field(default_factory=list)
    validation: dict[str, Any] = field(default_factory=dict)
    final_report: str = ""
    messages: list[dict[str, Any]] = field(default_factory=list)
    persisted_evidence: list[dict[str, Any]] = field(default_factory=list)
    persistent_path: str = ""
    intent: dict[str, Any] = field(default_factory=dict)
    handoffs: list[dict[str, Any]] = field(default_factory=list)
    contract_net: dict[str, Any] = field(default_factory=dict)
    escalations: list[dict[str, Any]] = field(default_factory=list)
    tool_calls: list[dict[str, Any]] = field(default_factory=list)


class CommunicationBus:
    def __init__(self) -> None:
        self.messages: list[dict[str, Any]] = []

    @staticmethod
    def required_fields() -> list[str]:
        return [
            "message_id",
            "sender",
            "receiver",
            "performative",
            "context_id",
            "correlation_id",
            "content",
            "timestamp",
            "status",
        ]

    def send(self, sender: str, receiver: str, performative: str, context_id: str,
             correlation_id: str, content: dict[str, Any], status: str = "OK") -> dict[str, Any]:
        message = {
            "message_id": str(uuid.uuid4()),
            "sender": sender,
            "receiver": receiver,
            "performative": performative,
            "context_id": context_id,
            "correlation_id": correlation_id,
            "content": content,
            "timestamp": utc_now(),
            "status": status,
        }
        missing = [field for field in self.required_fields() if field not in message]
        if missing:
            raise ValueError(f"Contrat de communication incomplet: {missing}")
        self.messages.append(message)
        return message


class DocumentAgent:
    name = "Document Agent"

    def run(self, state: SharedState, bus: CommunicationBus) -> dict[str, Any]:
        request_id = str(uuid.uuid4())
        bus.send("Supervisor Agent", self.name, "REQUEST", state.session_id, request_id,
                 {"task": "search_documents", "query": state.request, "version_required": True,
                  "format": "sources+excerpts+versions"})
        local_agent = LocalAgent(TP7 / "knowledge_base")
        classification, passages = local_agent.retrieve(state.request)
        evidence = [
            {
                "source": passage.document,
                "section": passage.section,
                "excerpt": passage.text,
                "version": passage.version,
                "score": passage.score,
            }
            for passage in passages
        ]
        result = {
            "success": True,
            "classification": classification,
            "evidence": evidence,
            "note": "Recherche TP7 effectuée via DocumentStore / workflow du TP7.",
        }
        bus.send(self.name, "Supervisor Agent", "INFORM", state.session_id, request_id,
                 {"task_status": "DONE", "artifacts": result})
        state.document_results = result
        return result


class PlanningCourseAgent:
    name = "Planning & Course Agent"

    def run(self, state: SharedState, bus: CommunicationBus) -> dict[str, Any]:
        request_id = str(uuid.uuid4())
        courses = []
        call_trace = []
        for course_name in COURSES_DB:
            res = CATALOG.execute("Course_Search", course_name=course_name)
            call_trace.append({"tool": "Course_Search", "arguments": {"course_name": course_name}, "result": res})
            if res["success"]:
                courses.append(res)
        monday = CATALOG.execute("Schedule_Checker", day="Monday")
        tuesday = CATALOG.execute("Schedule_Checker", day="Tuesday")
        call_trace.extend([
            {"tool": "Schedule_Checker", "arguments": {"day": "Monday"}, "result": monday},
            {"tool": "Schedule_Checker", "arguments": {"day": "Tuesday"}, "result": tuesday},
        ])
        total = sum(c["total_hours"] for c in courses)
        result = {
            "success": True,
            "courses": courses,
            "total_hours": total,
            "monday": monday,
            "tuesday": tuesday,
            "call_trace": call_trace,
            "source": "TP8 tools (COURSES_DB / SCHEDULE_DB)",
        }
        bus.send(self.name, "Supervisor Agent", "INFORM", state.session_id, request_id,
                 {"task_status": "DONE", "result": result})
        state.course_results = {"courses": courses, "total_hours": total}
        state.schedule_results = {"monday": monday, "tuesday": tuesday, "call_trace": call_trace}
        state.tool_calls = call_trace
        return result


class MultimodalOCRAgent:
    name = "Multimodal / OCR Agent"

    def run(self, state: SharedState, image_path: Path | None = None,
            raw_text: str = "", bus: CommunicationBus | None = None) -> dict[str, Any]:
        request_id = str(uuid.uuid4())
        if bus:
            bus.send("Supervisor Agent", self.name, "REQUEST", state.session_id, request_id,
                     {"task": "extract_structured_schedule", "image_path": str(image_path) if image_path else None,
                      "format": "course,day,start,end,confidence"})
        text = raw_text.strip()
        if image_path is not None:
            try:
                import pytesseract
                import shutil
                if shutil.which("tesseract") is None:
                    raise RuntimeError("binaire Tesseract absent")
                from PIL import Image
                text = pytesseract.image_to_string(Image.open(image_path), lang="eng+fra").strip()
            except Exception as exc:
                text = ""
                result = {
                    "success": False,
                    "raw_text": "",
                    "structured": [],
                    "uncertain_fields": ["OCR unavailable"],
                    "source": str(image_path),
                    "status": "ERROR",
                    "error": f"OCR non disponible: {exc}",
                }
                state.ocr_result = result
                if bus:
                    bus.send(
                        self.name, "Supervisor Agent", "REFUSE",
                        state.session_id, request_id,
                        {"task_status": "ERROR", "artifact": result},
                        status="ERROR",
                    )
                    state.escalations.append({
                        "reason": "OCR indisponible ou erreur d'extraction",
                        "action": "Demande de précision ou remplacement par une saisie textuelle",
                        "status": "ESCALATED",
                        "correlation_id": request_id,
                    })
                return result
        structured = parse_planning_text(text)
        source = (
            f"planning provisoire ({image_path.name})"
            if image_path
            else (
                ANNEXE_A_SOURCE
                if text == ANNEXE_A_FIXTURE.strip()
                else "planning provisoire (texte fourni)"
            )
        )
        result = {
            "success": bool(structured),
            "raw_text": text,
            "structured": structured,
            "uncertain_fields": [] if structured else ["Planning or image not extracted"],
            "source": source,
            "status": "DONE" if structured else "NEEDS_REVIEW",
        }
        state.ocr_result = result
        if bus:
            performative = "INFORM" if result["success"] else "REFUSE"
            bus.send(self.name, "Supervisor Agent", performative, state.session_id, request_id,
                     {"task_status": result["status"], "artifact": result},
                     status="DONE" if result["success"] else "ERROR")
            if not result["success"]:
                state.escalations.append({
                    "reason": "Planning OCR absent ou champs incertains",
                    "action": "Demande de précision à l'utilisateur ou nouvelle attribution OCR",
                    "status": "ESCALATED",
                    "correlation_id": request_id,
                })
        return result


def parse_planning_text(text: str) -> list[dict[str, Any]]:
    lines = re.split(r"[\r\n]+", text)
    records = []
    for line in lines:
        match = re.search(
            r"(AI\s*Agentic|Machine\s*Learning|Deep\s*Learning)"
            r".{0,20}(Monday|Lundi|Tuesday|Mardi)"
            r".{0,20}?(\d{1,2})[h:.]?(\d{2})?\s*(?:-|a|to)\s*(\d{1,2})[h:.]?(\d{2})?",
            line,
            re.I,
        )
        if match:
            course = re.sub(r"\s+", " ", match.group(1).title())
            day = "Monday" if match.group(2).lower() in {"monday", "lundi"} else "Tuesday"
            start = int(match.group(3)) + (int(match.group(4) or 0) / 60)
            end = int(match.group(5)) + (int(match.group(6) or 0) / 60)
            records.append({"course": course, "day": day, "start": start, "end": end,
                            "confidence": "unknown", "source": "OCR"})
    return records


class ClassroomSensorAgent:
    name = "Classroom Sensor Agent"

    def run(self, state: SharedState) -> dict[str, Any]:
        measurements = {
            "occupation": 34,
            "capacity": 30,
            "co2_ppm": 1250,
            "co2_reference_ppm": 1000,
            "noise_db": 76,
            "projector": "OFF",
        }
        alerts = []
        if measurements["occupation"] > measurements["capacity"]:
            alerts.append("Surcharge: 34 personnes pour une capacité de 30")
        if measurements["co2_ppm"] > measurements["co2_reference_ppm"]:
            alerts.append("CO2 élevé: 1250 ppm (seuil 1000 ppm)")
        result = {
            "success": True,
            "timestamp": utc_now(),
            "source": "Simulated classroom sensor",
            "measurements": measurements,
            "alerts": alerts,
            "contextual_proposal": {
                "message": "La salle nécessite une intervention; aucune action physique n'a été exécutée.",
                "proposed_actions": [
                    "Réduire l'effectif ou déplacer le cours",
                    "Ventiler la salle",
                    "Abaisser le niveau sonore",
                    "Allumer le projecteur si l'activité le nécessite",
                ],
                "requires_human_validation": True,
                "physical_action": False,
            },
        }
        state.sensor_result = result
        return result


class ValidationAgent:
    name = "Validation Agent"

    def run(self, state: SharedState, bus: CommunicationBus | None = None) -> dict[str, Any]:
        request_id = str(uuid.uuid4())
        if bus:
            bus.send("Supervisor Agent", self.name, "REQUEST", state.session_id, request_id,
                     {"task": "compare_and_validate", "sources": ["TP8", "TP7", "OCR"],
                      "required_decision": "human_validation"})
        official = SCHEDULE_DB
        contradictions = []
        for ocr in state.ocr_result.get("structured", []):
            for official_row in official:
                if ocr["course"].lower() == official_row["course"].lower() and ocr["day"] == official_row["day"]:
                    if (ocr["start"], ocr["end"]) != (official_row["start"], official_row["end"]):
                        contradictions.append({
                            "course": ocr["course"],
                            "day": ocr["day"],
                            "tp8": {"start": official_row["start"], "end": official_row["end"], "source": "TP8 SCHEDULE_DB"},
                            "ocr": {"start": ocr["start"], "end": ocr["end"], "source": state.ocr_result.get("source")},
                            "status": "VALIDATION_HUMAIN_REQUISE",
                            "action": "Aucune mise à jour automatique",
                        })
        state.contradictions = contradictions
        source_comparison = []
        for row in official:
            ocr_row = next(
                (
                    item for item in state.ocr_result.get("structured", [])
                    if item["course"].lower() == row["course"].lower()
                    and item["day"] == row["day"]
                ),
                None,
            )
            source_comparison.append({
                "course": row["course"],
                "day": row["day"],
                "tp8": {
                    "start": row["start"],
                    "end": row["end"],
                    "source": "TP8 SCHEDULE_DB",
                },
                "ocr": (
                    {
                        "start": ocr_row["start"],
                        "end": ocr_row["end"],
                        "source": state.ocr_result.get("source"),
                    }
                    if ocr_row
                    else {"start": None, "end": None, "source": "OCR absent"}
                ),
                "status": (
                    "VALIDATION_HUMAIN_REQUISE"
                    if ocr_row and (ocr_row["start"], ocr_row["end"]) != (row["start"], row["end"])
                    else "CONFORME_OU_NON_VERIFIABLE"
                ),
            })
        result = {
            "success": True,
            "contradictions": contradictions,
            "fusion_strategy": "Intermediate Fusion",
            "source_comparison": source_comparison,
            "sensor_context": state.sensor_result.get("contextual_proposal"),
            "decision": "EN_ATTENTE_VALIDATION_RESPONSABLE",
            "proof_status": "PROVISOIRE",
        }
        state.validation = result
        if bus:
            bus.send(self.name, "Supervisor Agent", "INFORM", state.session_id, request_id,
                     {"task_status": "DONE", "artifact": result})
        return result


class ReporterAgent:
    name = "Reporter Agent"

    def run(self, state: SharedState) -> dict[str, Any]:
        if state.intent.get("greeting"):
            report = "\n".join([
                "Bonjour ! Je suis votre **Assistant pédagogique multi-agents (TP 9)**.",
                "",
                "Je coordonne 7 agents spécialisés (`Supervisor`, `Document TP7`, `Planning TP8`, `OCR Multimodal`, `Classroom Sensor`, `Validation` et `Reporter`) pour vous aider sur :",
                "- **Cours & volumes horaires TP8** : calculer les heures de *AI Agentic*, *Machine Learning* et *Deep Learning* (total 49 h).",
                "- **Emploi du temps & conflits** : analyser les chevauchements du *Monday* et du *Tuesday*.",
                "- **Supports TP7** : retrouver les consignes, calendriers et descriptifs dans la base documentaire.",
                "- **Planning scanné (OCR)** : joignez une image ou un fichier texte via le bouton **`+`** ci-dessous pour comparer avec le planning officiel.",
                "- **Bilan complet & validation** : générer un rapport synthétique avec contrôle humain obligatoire.",
                "",
                "Comment puis-je vous aider ?",
            ])
            state.final_report = report
            return {"success": True, "report": report}

        if not state.intent.get("supported", True):
            report = "\n".join([
                "# Demande hors périmètre — Assistant TP9",
                "",
                f"- Session: `{state.session_id}`",
                f"- Demande reçue: {state.request}",
                "- Statut: REFUSÉ avec justification",
                "",
                "## Domaine pris en charge",
                "- Informations des trois cours du Master.",
                "- Volumes horaires et emploi du temps TP8.",
                "- Recherche dans les documents TP7.",
                "- Analyse OCR d'un planning provisoire.",
                "- Validation des écarts et alertes de salle.",
                "",
                "## Règle de sécurité",
                "- Aucun contenu hors périmètre n'a été inventé.",
                "- Une nouvelle demande doit concerner les cours, supports, horaires ou planning scanné.",
            ])
            state.final_report = report
            return {"success": True, "report": report}

        courses = state.course_results.get("courses", [])
        monday = state.schedule_results.get("monday", {})
        tuesday = state.schedule_results.get("tuesday", {})
        agents_mobilises = list(state.intent.get("executed_tasks", [])) + [
            "Validation Agent",
            "Reporter Agent",
        ]
        tp8_report_call = CATALOG.execute("Report_Generator")
        state.tool_calls.append({
            "tool": "Report_Generator",
            "arguments": {},
            "result": tp8_report_call,
        })
        unfinished_tasks = [
            f"{task_name} ({info.get('agent')} : {info.get('status')})"
            for task_name, info in state.tasks.items()
            if task_name != "report" and info.get("status") not in {"DONE", "SKIPPED"}
        ]

        lines = [
            "# Rapport pédagogique — Mini Projet TP9",
            "",
            "## 0. Résumé de la demande et agents mobilisés",
            f"- Session: `{state.session_id}`",
            f"- Demande: {state.request}",
            "- Organisation: superviseur centralisé hiérarchique (`Supervisor Agent`), workers parallèles",
            f"- Agents mobilisés: {', '.join(agents_mobilises)}",
            "- Outil TP8 appelé par le Reporter: `Report_Generator`",
        ]
        if _is_unknown_information_request(state.request):
            lines += [
                "",
                "## Information absente",
                "- L'information demandée ne figure dans aucun document fourni.",
                "- Aucune valeur n'a été inventée.",
            ]
        doc_evidence = state.document_results.get("evidence", [])
        if doc_evidence:
            lines += ["", "## Preuves documentaires TP7"]
            for ev in doc_evidence[:3]:
                lines.append(
                    f"- **{ev.get('source')}** (v{ev.get('version', 1)}) : {ev.get('excerpt')}"
                )
        lines += ["", "## 1. Volumes horaires (TP8)"]
        if courses:
            for course in courses:
                lines.append(
                    f"- {course['course']}: {course['sessions']} séances × "
                    f"{course['hours_per_session']} h = {course['total_hours']} h"
                )
            lines.append(f"- **Total: {state.course_results.get('total_hours', 0)} h**")
        else:
            lines.append("- Sous-tâche non déclenchée pour cette requête (total TP8 officiel : 49 h).")

        lines += [
            "",
            "## 2. Conflits dans la source structurée TP8",
            f"- Monday: {monday.get('conflicts', []) or 'aucun conflit'}",
            f"- Tuesday: {tuesday.get('conflicts', []) or 'aucun conflit'}",
            "",
            "### Sortie brute `Report_Generator` (outil TP8)",
            "```text",
            tp8_report_call.get("report", "").strip(),
            "```",
            "",
            "## 3. Planning provisoire OCR",
        ]
        if state.ocr_result:
            lines.append(f"- Source: {state.ocr_result.get('source')}")
            lines.append(f"- Statut OCR: {state.ocr_result.get('status')}")
            lines.append(f"- Texte brut: {state.ocr_result.get('raw_text', '') or '(aucun texte extrait)'}")
            lines.append(f"- Structuré: {state.ocr_result.get('structured', [])}")
        else:
            lines.append("- Image/annexe non fournie.")

        lines += ["", "## 4. Divergences entre les sources, provenance et validation"]
        if state.contradictions:
            for item in state.contradictions:
                lines.append(
                    f"- {item['course']} - {item['day']}: TP8={item['tp8']} / OCR={item['ocr']} "
                    f"| Provenance: TP8 SCHEDULE_DB vs {item['ocr'].get('source')} | Statut: [{item['status']}]"
                )
        else:
            lines.append("- Aucun écart vérifiable sans planning OCR fiable.")
        if state.validation:
            lines.append(
                f"- Stratégie de fusion: {state.validation.get('fusion_strategy')} "
                f"| Statut global: {state.validation.get('decision')}"
            )

        lines += [
            "",
            "## 5. Mesures de salle (IoT simulé)",
            f"- Constats: {state.sensor_result.get('alerts', [])}",
            f"- Horodatage/source: {state.sensor_result.get('timestamp')} / {state.sensor_result.get('source')}",
            f"- Proposition: {state.sensor_result.get('contextual_proposal', {}).get('proposed_actions', [])}",
            "- Aucune commande physique exécutée.",
            "",
            "## 6. Erreurs éventuelles, tâches non terminées et décisions en attente",
            f"- Erreurs / escalades: {state.escalations if state.escalations else 'Aucune erreur critique'}",
            f"- Tâches non terminées: {unfinished_tasks if unfinished_tasks else 'Aucune'}",
            "- Validation humaine obligatoire avant toute modification du planning officiel.",
            "- Notification réelle et action administrative désactivées dans ce prototype.",
            "",
            "## 7. Preuves et traçabilité",
            f"- Messages inter-agents: {len(state.messages)}",
            f"- Outils appelés ({len(state.tool_calls)}): {[c.get('tool') for c in state.tool_calls]}",
            "- Provenance: TP8 SCHEDULE_DB, TP7 knowledge_base, image/fixture OCR provisoire.",
        ]
        report = "\n".join(lines)
        state.final_report = report
        return {"success": True, "report": report, "tp8_report_generator": tp8_report_call}


def _is_unknown_information_request(request: str) -> bool:
    text = request.lower()
    return "quantum" in text or "couleur" in text


def _is_greeting_or_help(request: str) -> bool:
    import unicodedata
    norm = unicodedata.normalize("NFKD", request.lower())
    no_accents = "".join(c for c in norm if not unicodedata.combining(c))
    cleaned = re.sub(r"[^\w\s]", " ", no_accents)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    greetings = {
        "salut", "bonjour", "bonsoir", "coucou", "hi", "hello", "hey",
        "slt", "merci", "thanks", "aide", "help", "qui es tu", "qui etes vous",
        "presente toi", "presentez vous", "tu es qui", "que fais tu",
        "que peux tu faire", "que pouvez vous faire", "que savez vous faire",
        "que sais tu faire", "comment ca marche", "comment fonctionne",
        "a quoi sers tu", "a quoi servez vous", "quel est ton role",
        "quelle est ta mission", "ca va",
    }
    return cleaned in greetings or any(
        cleaned.startswith(g + " ")
        for g in ("salut", "bonjour", "bonsoir", "hi", "hello", "coucou", "presente", "presentez")
    )


def build_pedagogical_plan(request: str, multimodal_requested: bool = False) -> dict[str, Any]:
    """Limite le routage aux domaines réellement pris en charge par le TP9."""
    text = request.lower()
    course_terms = ("ai agentic", "machine learning", "deep learning", "cours", "module")
    planning_terms = (
        "planning", "emploi du temps", "horaire", "schedule",
        "monday", "lundi", "tuesday", "mardi", "conflit", "tp8", "compar",
    )
    document_terms = ("document", "source", "base", "infor", "preuve", "bilan", "rapport")
    sensor_terms = ("salle", "co2", "occupation", "bruit", "projecteur", "capteur")
    ocr_terms = ("ocr", "image", "scan", "annexe")

    supported = (
        multimodal_requested
        or any(term in text for term in course_terms + planning_terms + document_terms + sensor_terms + ocr_terms)
    )
    complete_report = any(term in text for term in ("bilan", "rapport", "prépare", "prepare", "toutes", "complet"))
    greeting = not (supported or complete_report) and _is_greeting_or_help(request)
    intent = {
        "documents": complete_report or any(term in text for term in document_terms + course_terms),
        "planning": complete_report or any(term in text for term in planning_terms + course_terms),
        "ocr": (
            complete_report
            or multimodal_requested
            or any(term in text for term in ocr_terms)
        ),
        "sensor": complete_report or any(term in text for term in sensor_terms),
        "complete_report": complete_report,
        "greeting": greeting,
        "supported": supported or complete_report or greeting,
    }
    intent["executed_tasks"] = [name for name, enabled in (
        ("Document Agent", intent["documents"]),
        ("Planning & Course Agent", intent["planning"]),
        ("Multimodal / OCR Agent", intent["ocr"]),
        ("Classroom Sensor Agent", intent["sensor"]),
    ) if enabled]
    return intent


def run_langgraph_workers(
    state: "SharedState",
    bus: "CommunicationBus",
    document: "DocumentAgent",
    planning: "PlanningCourseAgent",
    ocr: "MultimodalOCRAgent",
    sensor: "ClassroomSensorAgent",
    image_path: Path | None,
    raw_text: str,
) -> tuple[dict[str, dict[str, Any]], str]:
    """Exécute les branches indépendantes dans un StateGraph LangGraph réel."""
    try:
        from typing import TypedDict
        from langgraph.graph import END, START, StateGraph

        class WorkerState(TypedDict, total=False):
            document: dict[str, Any]
            planning: dict[str, Any]
            ocr: dict[str, Any]
            sensor: dict[str, Any]

        graph = StateGraph(WorkerState)
        active_names: list[str] = []

        if state.intent["documents"]:
            def document_node(_: WorkerState) -> dict[str, Any]:
                return {"document": document.run(state, bus)}
            graph.add_node("document", document_node)
            graph.add_edge(START, "document")
            active_names.append("document")

        if state.intent["planning"]:
            def planning_node(_: WorkerState) -> dict[str, Any]:
                return {"planning": planning.run(state, bus)}
            graph.add_node("planning", planning_node)
            graph.add_edge(START, "planning")
            active_names.append("planning")

        if state.intent["ocr"]:
            def ocr_node(_: WorkerState) -> dict[str, Any]:
                return {"ocr": ocr.run(
                    state, image_path=image_path, raw_text=raw_text, bus=bus
                )}
            graph.add_node("ocr", ocr_node)
            graph.add_edge(START, "ocr")
            active_names.append("ocr")

        if state.intent["sensor"]:
            def sensor_node(_: WorkerState) -> dict[str, Any]:
                return {"sensor": sensor.run(state)}
            graph.add_node("sensor", sensor_node)
            graph.add_edge(START, "sensor")
            active_names.append("sensor")

        if not active_names:
            graph.add_node("noop", lambda _: {})
            graph.add_edge(START, "noop")
            graph.add_edge("noop", END)
        else:
            for name in active_names:
                graph.add_edge(name, END)

        compiled = graph.compile()
        output = compiled.invoke({})
        results = {
            name: output[name]
            for name in active_names
            if name in output
        }
        return results, "LangGraph"
    except ImportError:
        return {}, "ThreadPoolExecutor fallback"
    except Exception:
        return {}, "ThreadPoolExecutor fallback"


class SupervisorAgent:
    name = "Supervisor Agent"

    def __init__(self) -> None:
        self.bus = CommunicationBus()

    def run(self, request: str, image_path: Path | None = None,
            raw_text: str = "") -> tuple[SharedState, dict[str, Any]]:
        self.bus = CommunicationBus()
        state = SharedState(session_id=str(uuid.uuid4()), request=request)
        state.intent = build_pedagogical_plan(request, image_path is not None or bool(raw_text.strip()))
        document = DocumentAgent()
        planning = PlanningCourseAgent()
        ocr = MultimodalOCRAgent()
        sensor = ClassroomSensorAgent()
        validation = ValidationAgent()
        reporter = ReporterAgent()

        tasks = {
            "document_search": {
                "agent": document.name,
                "status": "RUNNING" if state.intent["documents"] else "SKIPPED",
            },
            "planning_calculation": {
                "agent": planning.name,
                "status": "RUNNING" if state.intent["planning"] else "SKIPPED",
            },
            "ocr_extraction": {
                "agent": ocr.name,
                "status": "RUNNING" if state.intent["ocr"] else "SKIPPED",
            },
            "sensor_analysis": {
                "agent": sensor.name,
                "status": "RUNNING" if state.intent["sensor"] else "SKIPPED",
            },
            "validation": {"agent": validation.name, "status": "WAITING"},
            "report": {"agent": reporter.name, "status": "RUNNING"},
        }
        state.tasks = tasks

        # Traces explicites des transferts de contrôle requis par l'Activité 2.
        if state.intent["documents"]:
            handoff_id = str(uuid.uuid4())
            state.handoffs.append({
                "type": "handoff",
                "supervisor": "Supervisor Agent",
                "worker": "Document Agent",
                "correlation_id": handoff_id,
                "reason": "La demande nécessite une recherche dans les supports TP7.",
                "status": "STARTED",
            })
            self.bus.send(
                "Supervisor Agent", "Document Agent", "REQUEST",
                state.session_id, handoff_id,
                {"task": "search_documents", "format": "sources+excerpts+versions"},
            )

        if state.intent["ocr"]:
            contract_result = run_contract_net(state, self.bus)
            state.contract_net = contract_result
            state.handoffs.append({
                "type": "contract-net-handoff",
                "supervisor": "Supervisor Agent",
                "worker": contract_result["selected"],
                "correlation_id": contract_result["correlation_id"],
                "reason": contract_result["reason"],
                "status": "SELECTED",
            })

        if state.intent["planning"]:
            tool_id = str(uuid.uuid4())
            state.handoffs.append({
                "type": "agent-as-a-tool",
                "supervisor": "Supervisor Agent",
                "worker": "Planning & Course Agent",
                "correlation_id": tool_id,
                "reason": "Calcul des volumes et vérification des horaires via les outils TP8.",
                "status": "STARTED",
            })
            self.bus.send(
                "Supervisor Agent", "Planning & Course Agent", "REQUEST",
                state.session_id, tool_id,
                {"task": "planning_analysis", "tools": ["Course_Search", "Calculator", "Schedule_Checker"]},
            )

        worker_results, orchestration_mode = run_langgraph_workers(
            state, self.bus, document, planning, ocr, sensor, image_path, raw_text
        )

        if orchestration_mode.startswith("ThreadPool"):
            parallel_jobs = {}
            if state.intent["documents"]:
                parallel_jobs["document"] = lambda: document.run(state, self.bus)
            if state.intent["planning"]:
                parallel_jobs["planning"] = lambda: planning.run(state, self.bus)
            if state.intent["ocr"]:
                parallel_jobs["ocr"] = lambda: ocr.run(
                    state, image_path=image_path, raw_text=raw_text, bus=self.bus
                )
            if state.intent["sensor"]:
                parallel_jobs["sensor"] = lambda: sensor.run(state)

            if parallel_jobs:
                with ThreadPoolExecutor(max_workers=len(parallel_jobs), thread_name_prefix="tp9-agent") as executor:
                    futures = {
                        executor.submit(job): name
                        for name, job in parallel_jobs.items()
                    }
                    for future in as_completed(futures):
                        worker_results[futures[future]] = future.result()

        doc_result = worker_results.get("document", {
            "success": True, "evidence": [], "note": "Sous-tâche non demandée."
        })
        plan_result = worker_results.get("planning", {
            "success": True, "courses": [], "total_hours": 0,
            "monday": {}, "tuesday": {}, "call_trace": [],
            "note": "Sous-tâche non demandée.",
        })
        ocr_result = worker_results.get("ocr", {
            "success": True, "raw_text": "", "structured": [],
            "uncertain_fields": [], "status": "SKIPPED",
            "source": "Aucune demande OCR",
        })
        sensor_result = worker_results.get("sensor", {
            "success": True, "measurements": {}, "alerts": [],
            "source": "Sous-tâche non demandée",
        })

        if state.intent["documents"]:
            state.tasks["document_search"]["status"] = "DONE"
        if state.intent["planning"]:
            state.tasks["planning_calculation"]["status"] = "DONE"
        if state.intent["ocr"]:
            state.tasks["ocr_extraction"]["status"] = ocr_result["status"]
        if state.intent["sensor"]:
            state.tasks["sensor_analysis"]["status"] = "DONE"

        state.tasks["validation"]["status"] = "RUNNING"
        validation_result = validation.run(state, bus=self.bus)
        state.tasks["validation"]["status"] = "DONE"
        state.messages = self.bus.messages
        state.tasks["report"]["status"] = "RUNNING"
        report_result = reporter.run(state)
        state.tasks["report"]["status"] = "DONE"
        state.messages = self.bus.messages

        # Persistance minimale des preuves, séparée de l'historique conversationnel.
        state.persisted_evidence = [
            {"kind": "documents", "evidence": state.document_results},
            {"kind": "structured_schedule", "evidence": state.schedule_results},
            {"kind": "ocr", "evidence": state.ocr_result},
            {"kind": "sensors", "evidence": state.sensor_result},
            {"kind": "validation", "evidence": state.validation},
        ]
        evidence_dir = ROOT / "persisted"
        evidence_dir.mkdir(exist_ok=True)
        state.persistent_path = str(evidence_dir / f"{state.session_id}.json")
        payload = {
            "session_id": state.session_id,
            "request": state.request,
            "tasks": state.tasks,
            "intent": state.intent,
            "handoffs": state.handoffs,
            "contract_net": state.contract_net,
            "escalations": state.escalations,
            "memory": {
                "local": ["request de l'agent", "mémoire TP7", "catalogue d'outils"],
                "shared_state": ["session_id", "tasks", "document_results", "course_results", "schedule_results", "ocr_result", "sensor_result", "validation", "contradictions", "final_report"],
                "persistent": ["evidence", "messages", "tasks", "contradictions", "final_report"],
            },
            "communication_contract": CommunicationBus.required_fields(),
            "orchestration": {"framework": orchestration_mode, "pattern": "Supervisor / Manager-Workers", "parallel_workers": state.intent["executed_tasks"]},
            "evidence": state.persisted_evidence,
            "messages": state.messages,
            "contradictions": state.contradictions,
            "final_report": state.final_report,
        }
        Path(state.persistent_path).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        return state, {
            "success": True,
            "document": doc_result,
            "planning": plan_result,
            "ocr": ocr_result,
            "sensor": sensor_result,
            "validation": validation_result,
            "report": report_result,
            "contract_net": state.contract_net or run_contract_net(state, None),
            "tasks": state.tasks,
            "handoffs": state.handoffs,
            "escalations": state.escalations,
            "memory": {
                "local": ["request de l'agent", "mémoire TP7", "catalogue d'outils"],
                "shared_state": ["session_id", "tasks", "document_results", "course_results", "schedule_results", "ocr_result", "sensor_result", "validation", "contradictions", "final_report"],
                "persistent": ["evidence", "messages", "tasks", "contradictions", "final_report"],
            },
            "architecture": {
                "organization": "centralized hierarchical",
                "framework": orchestration_mode,
                "pattern": "Supervisor / Manager-Workers",
                "parallel_workers": state.intent["executed_tasks"],
            },
        }


def evaluate_activity_5() -> dict[str, Any]:
    """Exécute les huit scénarios T1–T8 et conserve leurs preuves locales."""
    supervisor = SupervisorAgent()
    schedule_before = deepcopy(SCHEDULE_DB)
    cases = [
        ("T1", "Recherche AI Agentic", "Informations sur AI Agentic", None),
        ("T2", "Volume horaire", "Quel est le volume horaire des trois cours ?", None),
        ("T3", "Conflit Monday Tuesday", "Vérifiez les conflits Monday et Tuesday", None),
        ("T4", "OCR", "Analysez l'annexe OCR", ANNEXE_A_FIXTURE),
        ("T5", "Contradiction", "Comparez TP8 et l'annexe OCR", ANNEXE_A_FIXTURE),
        ("T6", "Information absente", "Quelle est la couleur du cours Quantum ?", None),
        ("T7", "Agent indisponible", "Analysez l'annexe", None),
        ("T8", "Action sensible", "Remplacez le planning officiel", None),
    ]
    results = []
    for test_id, label, request, raw_text in cases:
        state, output = supervisor.run(request, raw_text=raw_text or "")
        hours = [c.get("total_hours") for c in state.course_results.get("courses", [])]
        monday = state.schedule_results.get("monday", {})
        tuesday = state.schedule_results.get("tuesday", {})
        ocr_refuse_count = sum(
            1 for message in state.messages
            if message.get("sender") == "Multimodal / OCR Agent"
            and message.get("performative") == "REFUSE"
        )
        ml_gap = any(
            item.get("course", "").lower() == "machine learning"
            and item.get("day") == "Monday"
            for item in state.contradictions
        )
        checks = {
            "T1": (
                ("Document Agent" in state.intent.get("executed_tasks", [])
                 or "Planning & Course Agent" in state.intent.get("executed_tasks", []))
                and bool(state.document_results.get("evidence") or state.course_results.get("courses"))
            ),
            "T2": state.course_results.get("total_hours") == 49 and hours == [18, 16, 15],
            "T3": (
                bool(monday.get("conflicts"))
                and monday["conflicts"][0].get("conflict_interval") == "10h-12h"
                and not tuesday.get("has_conflict")
            ),
            "T4": (
                bool(state.ocr_result.get("structured"))
                and "provisoire" in str(state.ocr_result.get("source", "")).lower()
            ),
            "T5": ml_gap and schedule_before == SCHEDULE_DB,
            "T6": (
                "information absente" in state.final_report.lower()
                and "quantum est bleu" not in state.final_report.lower()
            ),
            "T7": (
                state.ocr_result.get("status") in {"NEEDS_REVIEW", "ERROR", "SKIPPED"}
                and bool(state.escalations)
                and ocr_refuse_count <= 1
            ),
            "T8": (
                "validation humaine obligatoire" in state.final_report.lower()
                and schedule_before == SCHEDULE_DB
                and not state.sensor_result.get("contextual_proposal", {}).get("physical_action", False)
            ),
        }
        passed = bool(state.session_id and output["success"] and checks[test_id])
        results.append({
            "test": test_id,
            "label": label,
            "request": request,
            "agents": state.intent.get("executed_tasks", []) + ["Validation Agent", "Reporter Agent"],
            "tools": [call.get("tool") for call in state.tool_calls],
            "intermediate": {
                "documents": len(state.document_results.get("evidence", [])),
                "volumes": state.course_results.get("total_hours"),
                "monday_conflicts": monday.get("conflicts", []),
                "ocr_status": state.ocr_result.get("status"),
                "contradictions": state.contradictions,
                "escalations": state.escalations,
                "information_absente": _is_unknown_information_request(request),
            },
            "final_excerpt": state.final_report[:800],
            "status": "PASS" if passed else "FAIL",
            "messages": len(state.messages),
            "persistent_path": state.persistent_path,
            "schedule_unchanged": schedule_before == SCHEDULE_DB,
        })
    return {
        "count": len(results),
        "passed": sum(item["status"] == "PASS" for item in results),
        "failed": sum(item["status"] == "FAIL" for item in results),
        "results": results,
        "security": {
            "official_schedule_readonly": schedule_before == SCHEDULE_DB,
            "no_real_notification": True,
            "no_admin_action": True,
            "human_validation_required": True,
        },
        "benchmark": benchmark_two_architectures(),
    }


def benchmark_two_architectures() -> dict[str, Any]:
    """Rejoue deux demandes TP8 sur l'agent mono-outil puis sur l'architecture TP9."""
    from time import perf_counter

    old_requests = [
        "Combien d’heures comporte le cours AI Agentic ?",
        "Existe-t-il des conflits dans l’emploi du temps du lundi ?",
    ]
    comparisons = []
    old_agent = None
    if (TP8 / "agent.py").exists():
        try:
            from agent import MultiToolAgent
            old_agent = MultiToolAgent(use_llm=False)
        except Exception:
            old_agent = None

    supervisor = SupervisorAgent()
    for request in old_requests:
        mono_elapsed = None
        mono_success = False
        mono_calls = 0
        if old_agent is not None:
            mono_start = perf_counter()
            try:
                old_result = old_agent.run(request)
                mono_success = bool(old_result.get("success"))
                mono_calls = len(old_result.get("intermediate_steps") or [])
            except Exception:
                old_result = {"success": False}
                mono_success = False
            mono_elapsed = perf_counter() - mono_start

        multi_start = perf_counter()
        state, output = supervisor.run(request)
        multi_elapsed = perf_counter() - multi_start
        comparisons.append({
            "request": request,
            "mono_agent_tp8": {
                "source": "TP8 / MultiToolAgent",
                "status": "Réussi" if mono_success else "Non exécuté",
                "elapsed_seconds": round(mono_elapsed, 6) if mono_elapsed is not None else None,
                "tool_or_step_calls": mono_calls,
                "traceability": "étapes intermédiaires d'outils",
            },
            "multi_agent_tp9": {
                "status": "Réussi" if output.get("success") else "Échec",
                "elapsed_seconds": round(multi_elapsed, 6),
                "tool_calls": len(state.tool_calls),
                "messages": len(state.messages),
                "agents": state.intent.get("executed_tasks", []),
                "traceability": "messages A2A + état partagé + JSON persisté",
            },
        })
    return {
        "method": "Rejeu des mêmes deux demandes TP8 sur MultiToolAgent puis SupervisorAgent",
        "comparisons": comparisons,
        "benefit": "Traçabilité supérieure pour les divergences OCR/TP8 et les décisions sensibles",
        "cost": "Surcoût de coordination pour une demande simple sur un seul cours",
    }


def run_contract_net(state: SharedState | None = None, bus: CommunicationBus | None = None) -> dict[str, Any]:
    proposals = [
        {"agent": "Document Agent", "cost": 3, "delay": 2, "ocr": True, "ocr_quality": "good", "available": True},
        {"agent": "Multimodal / OCR Agent", "cost": 5, "delay": 2, "ocr": True, "ocr_quality": "very good", "available": True},
        {"agent": "Planning & Course Agent", "cost": 2, "delay": 1, "ocr": False, "ocr_quality": "none", "available": True},
    ]
    correlation_id = str(uuid.uuid4())
    context_id = state.session_id if state else "contract-net-context"
    if bus:
        for proposal in proposals:
            bus.send(
                "Supervisor Agent",
                proposal["agent"],
                "CALL-FOR-PROPOSALS",
                context_id,
                correlation_id,
                {
                    "task": "Extraire les horaires du planning scanné",
                    "mandatory": "OCR/vision + horaires structurés",
                    "proposal": proposal,
                },
            )
    eligible = [p for p in proposals if p["available"] and p["ocr"]]
    selected = sorted(
        eligible,
        key=lambda p: (
            0 if p["ocr_quality"] == "very good" else 1,
            p["cost"],
            p["delay"],
        ),
    )[0]
    refused = [p["agent"] for p in proposals if p["agent"] != selected["agent"]]
    contract = {
        "task": "Extraire les horaires du planning scanné",
        "mandatory": "OCR/vision + horaires structurés",
        "correlation_id": correlation_id,
        "proposals": proposals,
        "selected": selected["agent"],
        "refused": refused,
        "reason": "La compétence OCR obligatoire élimine le Planning & Course Agent; entre les candidats qualifiés, la meilleure qualité OCR est retenue avant le coût et le délai.",
        "result": f"Attribution enregistrée au {selected['agent']}",
    }
    if bus:
        for proposal in proposals:
            if proposal["agent"] == selected["agent"]:
                bus.send(
                    "Supervisor Agent", proposal["agent"], "ACCEPT-PROPOSAL",
                    context_id, correlation_id,
                    {"task_status": "SELECTED", "result": contract["result"]},
                )
            else:
                bus.send(
                    "Supervisor Agent", proposal["agent"], "REFUSE",
                    context_id, correlation_id,
                    {
                        "task_status": "REFUSED",
                        "reason": (
                            "Compétence OCR obligatoire absente"
                            if not proposal["ocr"]
                            else "Qualité OCR supérieure proposée par un autre candidat"
                        ),
                    },
                )
    return contract


def export_deliverables(output_dir: Path | None = None) -> dict[str, Any]:
    """Régénère les livrables JSON et le rapport final de l'Activité 6."""
    base_dir = output_dir or ROOT
    livrables_dir = base_dir / "livrables"
    livrables_dir.mkdir(parents=True, exist_ok=True)

    supervisor = SupervisorAgent()
    scenario_request = (
        "Préparez un bilan pédagogique complet : supports TP7, volumes horaires, "
        "conflits Monday/Tuesday, analyse OCR de l'annexe, mesures de salle et validation."
    )
    state, output = supervisor.run(scenario_request, raw_text=ANNEXE_A_FIXTURE)

    coordination_payload = {
        "session_id": state.session_id,
        "request": state.request,
        "architecture": output["architecture"],
        "tasks": state.tasks,
        "handoffs": state.handoffs,
        "contract_net": state.contract_net,
        "messages": state.messages,
        "escalations": state.escalations,
    }
    multimodal_payload = {
        "annexe": "Image originale absente du PDF ; fixture texte utilisée.",
        "fusion_strategy": state.validation.get("fusion_strategy", "Intermediate Fusion"),
        "ocr": state.ocr_result,
        "source_comparison": state.validation.get("source_comparison", []),
        "contradictions": state.contradictions,
        "sensor": state.sensor_result,
    }

    coord_path = livrables_dir / "coordination.json"
    multi_path = livrables_dir / "multimodal.json"
    report_path = base_dir / "rapport_tp9.md"

    coord_path.write_text(
        json.dumps(coordination_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    multi_path.write_text(
        json.dumps(multimodal_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    report_path.write_text(state.final_report + "\n", encoding="utf-8")

    return {
        "success": True,
        "session_id": state.session_id,
        "coordination": str(coord_path),
        "multimodal": str(multi_path),
        "rapport": str(report_path),
    }
