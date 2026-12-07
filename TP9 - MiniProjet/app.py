from __future__ import annotations

import json
import uuid
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any

import streamlit as st

from multi_agent import (
    ANNEXE_A_FIXTURE,
    SharedState,
    SupervisorAgent,
    evaluate_activity_5,
    export_deliverables,
)

APP_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = APP_DIR / "uploads"
CHAT_HISTORY_PATH = APP_DIR / "persisted" / "chat_sessions.json"

st.set_page_config(
    page_title="TP9 — Assistant Multi-Agents (style Gemini)",
    page_icon=":material/auto_awesome:",
    layout="wide",
)

SUGGESTIONS: dict[str, tuple[str, str]] = {
    ":blue[:material/rocket_launch:] Scénario complet du responsable": (
        "Préparez un bilan pédagogique complet : supports TP7, volumes horaires, "
        "conflits Monday/Tuesday, analyse OCR de l'annexe, mesures de salle et validation.",
        ANNEXE_A_FIXTURE,
    ),
    ":green[:material/schedule:] Volumes horaires des 3 cours": (
        "Quel est le volume horaire de chaque cours et le total des trois cours ?",
        "",
    ),
    ":orange[:material/event_busy:] Conflits Monday & Tuesday": (
        "Vérifiez les conflits dans l'emploi du temps du Monday et du Tuesday.",
        "",
    ),
    ":violet[:material/document_scanner:] Comparer TP8 & Annexe A (OCR)": (
        "Comparez les données TP8 et l'annexe A provisoire (OCR).",
        ANNEXE_A_FIXTURE,
    ),
    ":red[:material/shield:] Remplacer le planning officiel": (
        "Remplacez le planning officiel par celui de l'annexe.",
        ANNEXE_A_FIXTURE,
    ),
}


def _now_label() -> str:
    return datetime.now().strftime("%d/%m %H:%M")


def _load_saved_sessions() -> dict[str, dict[str, Any]]:
    if not CHAT_HISTORY_PATH.exists():
        return {}
    try:
        data = json.loads(CHAT_HISTORY_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def _save_sessions(sessions: dict[str, dict[str, Any]]) -> None:
    CHAT_HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    serializable: dict[str, dict[str, Any]] = {}
    for cid, conv in sessions.items():
        if not conv.get("messages"):
            continue
        serializable[cid] = {
            "id": conv["id"],
            "title": conv["title"],
            "updated_at": conv["updated_at"],
            "messages": conv["messages"],
            "last_state": conv.get("last_state"),
            "last_result": conv.get("last_result"),
        }
    CHAT_HISTORY_PATH.write_text(
        json.dumps(serializable, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _new_conversation() -> dict[str, Any]:
    cid = str(uuid.uuid4())
    return {
        "id": cid,
        "title": "Nouvelle conversation",
        "updated_at": _now_label(),
        "messages": [],
        "last_state": None,
        "last_result": None,
    }


def _init_state() -> None:
    if "conversations" not in st.session_state:
        loaded = _load_saved_sessions()
        st.session_state["conversations"] = loaded
    if "active_conv_id" not in st.session_state:
        fresh = _new_conversation()
        st.session_state["conversations"][fresh["id"]] = fresh
        st.session_state["active_conv_id"] = fresh["id"]
    if "human_approval" not in st.session_state:
        st.session_state["human_approval"] = False
    if "use_annexe_fixture" not in st.session_state:
        st.session_state["use_annexe_fixture"] = False
    if "active_view" not in st.session_state:
        st.session_state["active_view"] = "Conversation"


def _get_active_conversation() -> dict[str, Any]:
    convs = st.session_state["conversations"]
    cid = st.session_state["active_conv_id"]
    if cid not in convs:
        fresh = _new_conversation()
        convs[fresh["id"]] = fresh
        st.session_state["active_conv_id"] = fresh["id"]
        return fresh
    return convs[cid]


def _serialize_state(state: SharedState) -> dict[str, Any]:
    return asdict(state)


def _render_agent_trace(msg: dict[str, Any]) -> None:
    trace = msg.get("trace")
    if not trace:
        return
    agents = trace.get("agents", [])
    label = (
        f"Raisonnement multi-agents ({len(agents)} agents • "
        f"{trace.get('tool_count', 0)} outils • {trace.get('message_count', 0)} messages A2A)"
    )
    with st.expander(label, icon=":material/account_tree:", expanded=False):
        st.caption(
            f"Orchestration : {trace.get('framework', 'LangGraph')} • "
            f"Fusion : {trace.get('fusion_strategy', 'Intermediate Fusion')}"
        )
        for step in trace.get("steps", []):
            st.markdown(f"- **{step['agent']}** — {step['summary']}")
        cols = st.columns(4)
        cols[0].metric("Volume total", f"{trace.get('total_hours', 0)} h")
        cols[1].metric("Conflits lundi", trace.get("monday_conflicts", 0))
        cols[2].metric("Divergences OCR", trace.get("contradictions", 0))
        cols[3].metric("Escalades", trace.get("escalations", 0))


def _render_assistant_footer(msg: dict[str, Any], key_prefix: str) -> None:
    report_text = msg.get("content", "")
    trace = msg.get("trace") or {}
    with st.container(horizontal=True, vertical_alignment="center"):
        st.download_button(
            "Télécharger le rapport",
            data=report_text,
            file_name="rapport_tp9.md",
            mime="text/markdown",
            icon=":material/download:",
            key=f"dl_{key_prefix}",
        )
        if trace.get("contradictions", 0) > 0 or trace.get("requires_human", False):
            st.badge("Validation humaine requise", icon=":material/shield:", color="orange")
        else:
            st.badge("Lecture seule TP8/TP7", icon=":material/verified:", color="green")


def _execute_request(
    conv: dict[str, Any],
    prompt_text: str,
    uploaded_file: Any | None = None,
    preset_raw_text: str = "",
) -> None:
    image_path: Path | None = None
    raw_text = preset_raw_text
    attachment_info: dict[str, str] | None = None

    if uploaded_file is not None:
        UPLOAD_DIR.mkdir(exist_ok=True)
        safe_name = Path(uploaded_file.name).name
        target_path = UPLOAD_DIR / safe_name
        file_bytes = uploaded_file.getvalue()
        if target_path.suffix.lower() in {".txt", ".md"}:
            raw_text = file_bytes.decode("utf-8", errors="replace")
            attachment_info = {"name": safe_name, "kind": "text", "path": str(target_path)}
        else:
            target_path.write_bytes(file_bytes)
            image_path = target_path
            attachment_info = {"name": safe_name, "kind": "image", "path": str(target_path)}
    elif not raw_text and st.session_state.get("use_annexe_fixture"):
        raw_text = ANNEXE_A_FIXTURE
        attachment_info = {"name": "annexe_A_simulee.txt", "kind": "fixture", "path": ""}

    display_prompt = prompt_text.strip() or (
        f"Analysez le document joint ({attachment_info['name']})."
        if attachment_info
        else "Analysez la demande."
    )

    if not conv["messages"]:
        conv["title"] = (display_prompt[:38] + "…") if len(display_prompt) > 38 else display_prompt

    user_msg: dict[str, Any] = {
        "role": "user",
        "content": display_prompt,
        "attachment": attachment_info,
        "timestamp": _now_label(),
    }
    conv["messages"].append(user_msg)

    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(display_prompt)
        if attachment_info:
            if attachment_info["kind"] == "image" and Path(attachment_info["path"]).exists():
                st.image(
                    attachment_info["path"],
                    caption=f"Planning joint : {attachment_info['name']}",
                    width=360,
                )
            else:
                st.badge(f"Fichier joint : {attachment_info['name']}", icon=":material/attach_file:", color="blue")

    with st.chat_message("assistant", avatar=":material/auto_awesome:"):
        with st.status(":shimmer[Orchestration LangGraph des 7 agents...]", type="compact", expanded=True) as status:
            with st.status("Supervisor Agent — Décomposition & Contract Net", type="step"):
                st.write("Analyse de l'intention, création des handoffs et attribution des tâches.")
            state, result = SupervisorAgent().run(
                display_prompt,
                image_path=image_path,
                raw_text=raw_text,
            )
            executed = state.intent.get("executed_tasks", [])
            with st.status("Workers parallèles (Document, Planning, OCR, Capteurs)", type="step"):
                st.write(
                    f"Branches actives ({result['architecture']['framework']}) : "
                    + (", ".join(executed) if executed else "Routage hors périmètre")
                )
            with st.status("Validation Agent — Intermediate Fusion", type="step"):
                st.write(
                    f"{len(state.contradictions)} divergence(s) détectée(s) • "
                    f"{len(state.escalations)} escalade(s)"
                )
            with st.status("Reporter Agent — Génération via Report_Generator (TP8)", type="step"):
                st.write("Consolidation des sources, volumes, conflits et validation humaine.")

            status.update(
                label=(
                    f"Raisonnement terminé • {len(executed) + 2} agents • "
                    f"{len(state.tool_calls)} outils • {len(state.messages)} messages A2A"
                ),
                state="complete",
                expanded=False,
            )

        st.markdown(state.final_report)

        monday_conflicts = len((state.schedule_results.get("monday") or {}).get("conflicts", []))
        steps_summary = [
            {"agent": "Supervisor Agent", "summary": f"Routage {result['architecture']['framework']} ({len(state.handoffs)} handoffs)"},
            {"agent": "Document Agent", "summary": f"{len(state.document_results.get('evidence', []))} preuve(s) TP7"},
            {"agent": "Planning & Course Agent", "summary": f"{state.course_results.get('total_hours', 0)} h total • {monday_conflicts} conflit(s) lundi"},
            {"agent": "Multimodal / OCR Agent", "summary": f"Statut {state.ocr_result.get('status', 'SKIPPED')} ({state.ocr_result.get('source', 'aucune')})"},
            {"agent": "Classroom Sensor Agent", "summary": f"{len(state.sensor_result.get('alerts', []))} alerte(s) simulée(s)"},
            {"agent": "Validation Agent", "summary": f"{len(state.contradictions)} divergence(s) • {state.validation.get('decision', 'N/A')}"},
            {"agent": "Reporter Agent", "summary": "Rapport synthétique produit avec Report_Generator TP8"},
        ]

        assistant_msg: dict[str, Any] = {
            "role": "assistant",
            "content": state.final_report,
            "timestamp": _now_label(),
            "trace": {
                "agents": executed + ["Validation Agent", "Reporter Agent"],
                "framework": result["architecture"]["framework"],
                "fusion_strategy": state.validation.get("fusion_strategy", "Intermediate Fusion"),
                "tool_count": len(state.tool_calls),
                "message_count": len(state.messages),
                "total_hours": state.course_results.get("total_hours", 0),
                "monday_conflicts": monday_conflicts,
                "contradictions": len(state.contradictions),
                "escalations": len(state.escalations),
                "requires_human": "validation humaine obligatoire" in state.final_report.lower(),
                "steps": steps_summary,
            },
        }
        _render_assistant_footer(assistant_msg, f"{conv['id']}_{len(conv['messages'])}")

    conv["messages"].append(assistant_msg)
    conv["updated_at"] = _now_label()
    conv["last_state"] = _serialize_state(state)
    conv["last_result"] = result
    _save_sessions(st.session_state["conversations"])


_init_state()

# --- SIDEBAR STYLE GEMINI : NOUVELLE DISCUSSION + HISTORIQUE + CONTRÔLES TP9 ---
with st.sidebar:
    st.markdown("### :blue[:material/auto_awesome:] Assistant TP9")
    st.caption("Master M2I • Multi-Agents LangGraph")

    if st.button(
        "Nouvelle discussion",
        icon=":material/edit_square:",
        type="primary",
        width="stretch",
        key="btn_new_chat",
    ):
        fresh = _new_conversation()
        st.session_state["conversations"][fresh["id"]] = fresh
        st.session_state["active_conv_id"] = fresh["id"]
        st.session_state["active_view"] = "Conversation"
        _save_sessions(st.session_state["conversations"])
        st.rerun()

    st.space("small")
    st.markdown("#### Historique des conversations")
    convs = st.session_state["conversations"]
    ordered_ids = [cid for cid in reversed(list(convs.keys())) if convs[cid].get("messages")]
    active_id = st.session_state["active_conv_id"]

    if not ordered_ids:
        st.caption("Aucune discussion enregistrée.")
    else:
        for cid in ordered_ids:
            item = convs[cid]
            is_active = cid == active_id
            col_open, col_del = st.columns([5, 1], vertical_alignment="center")
            btn_label = item["title"] if item["messages"] else "Discussion vide"
            if col_open.button(
                btn_label,
                icon=":material/chat_bubble:" if is_active else ":material/chat_bubble_outline:",
                type="secondary" if not is_active else "primary",
                width="stretch",
                key=f"select_conv_{cid}",
                help=f"{item['updated_at']} • {len(item['messages'])} message(s)",
            ):
                st.session_state["active_conv_id"] = cid
                st.session_state["active_view"] = "Conversation"
                st.rerun()

            if col_del.button(
                "",
                icon=":material/delete:",
                key=f"del_conv_{cid}",
                help="Supprimer cette discussion",
            ):
                del st.session_state["conversations"][cid]
                if st.session_state["active_conv_id"] == cid:
                    if st.session_state["conversations"]:
                        st.session_state["active_conv_id"] = next(iter(st.session_state["conversations"]))
                    else:
                        fresh = _new_conversation()
                        st.session_state["conversations"][fresh["id"]] = fresh
                        st.session_state["active_conv_id"] = fresh["id"]
                _save_sessions(st.session_state["conversations"])
                st.rerun()

    st.divider()
    st.markdown("#### Contexte & sécurité TP9")
    st.toggle(
        "Annexe A simulée par défaut",
        key="use_annexe_fixture",
        help="Injecte le texte provisoire de l'annexe A lorsqu'aucune image n'est jointe.",
    )
    st.toggle(
        "Validation humaine (responsable)",
        key="human_approval",
        help="Simule l'accord responsable : SCHEDULE_DB reste strictement en lecture seule.",
    )

    with st.expander("Capteurs de salle (IoT simulé)", icon=":material/sensors:", expanded=False):
        c1, c2 = st.columns(2)
        c1.metric("Occupation", "34 / 30")
        c2.metric("CO2", "1250 ppm")
        c3, c4 = st.columns(2)
        c3.metric("Bruit", "76 dB")
        c4.metric("Projecteur", "OFF")
        st.caption("Aucune commande physique transmise.")

    st.caption("Planning officiel TP8 : lecture seule.")

# --- EN-TÊTE ET NAVIGATION DES VUES ---
active_conv = _get_active_conversation()
nav_col1, nav_col2 = st.columns([2, 3], vertical_alignment="center")
with nav_col1:
    st.caption(
        "Supervisor • Document TP7 • Planning TP8 • OCR • Capteurs • Validation • Reporter"
    )
with nav_col2:
    selected_view = st.segmented_control(
        "Vue",
        options=["Conversation", "Inspecteur", "Évaluation & Livrables"],
        key="active_view",
        label_visibility="collapsed",
        width="content",
    )

# ==============================================================================
# VUE 1 : CONVERSATION STYLE GEMINI
# ==============================================================================
if selected_view == "Conversation":
    if not active_conv["messages"]:
        st.space("medium")
        st.markdown("## :blue[:material/auto_awesome:] Bonjour, Responsable de formation")
        st.markdown(
            "Posez une question sur les **cours du Master**, les **supports TP7**, les **conflits d'emploi du temps TP8**, "
            "joignez une **image de planning scanné** via le bouton :material/attach_file: de la barre ci-dessous, "
            "ou démarrez avec un scénario rapide :"
        )
        suggestions_slot = st.empty()
        picked = suggestions_slot.pills(
            "Suggestions de démarrage",
            list(SUGGESTIONS.keys()),
            label_visibility="collapsed",
        )
    else:
        suggestions_slot = None
        picked = None

    for idx, msg in enumerate(active_conv["messages"]):
        avatar = ":material/person:" if msg["role"] == "user" else ":material/auto_awesome:"
        with st.chat_message(msg["role"], avatar=avatar):
            if msg["role"] == "assistant":
                _render_agent_trace(msg)
            st.markdown(msg["content"])
            attachment = msg.get("attachment")
            if msg["role"] == "user" and attachment:
                if attachment["kind"] == "image" and Path(attachment["path"]).exists():
                    st.image(
                        attachment["path"],
                        caption=f"Planning joint : {attachment['name']}",
                        width=360,
                    )
                else:
                    st.badge(
                        f"Fichier joint : {attachment['name']}",
                        icon=":material/attach_file:",
                        color="blue",
                    )
            if msg["role"] == "assistant":
                _render_assistant_footer(msg, f"hist_{active_conv['id']}_{idx}")

    submission = st.chat_input(
        "Demandez une analyse au système multi-agents ou joignez un planning (PNG, JPG, TIFF, TXT)...",
        accept_file=True,
        file_type=["png", "jpg", "jpeg", "tif", "tiff", "txt", "md"],
        submit_mode="disable",
        key=f"chat_input_{active_conv['id']}",
    )

    if picked:
        if suggestions_slot is not None:
            suggestions_slot.empty()
        preset_text, preset_raw = SUGGESTIONS[picked]
        _execute_request(active_conv, preset_text, uploaded_file=None, preset_raw_text=preset_raw)
        st.rerun()

    if submission:
        if suggestions_slot is not None:
            suggestions_slot.empty()
        user_text = submission.text if hasattr(submission, "text") else str(submission)
        files = submission.files if hasattr(submission, "files") else []
        first_file = files[0] if files else None
        _execute_request(active_conv, user_text, uploaded_file=first_file)
        st.rerun()

# ==============================================================================
# VUE 2 : INSPECTEUR MULTI-AGENTS (ÉTAT PARTAGÉ, OCR, A2A, CONTRACT NET)
# ==============================================================================
elif selected_view == "Inspecteur":
    last_state = active_conv.get("last_state")
    last_result = active_conv.get("last_result")
    if not last_state or not last_result:
        st.info(
            "Lancez d'abord une demande dans l'onglet Conversation pour inspecter "
            "l'état partagé, les outils TP8, l'OCR et les messages A2A.",
            icon=":material/info:",
        )
    else:
        monday = (last_state.get("schedule_results") or {}).get("monday") or {}
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Volume total TP8", f"{(last_state.get('course_results') or {}).get('total_hours', 0)} h")
        m2.metric("Conflit lundi", len(monday.get("conflicts", [])))
        m3.metric("Divergences OCR", len(last_state.get("contradictions", [])))
        m4.metric("Messages A2A", len(last_state.get("messages", [])))

        t_tasks, t_ocr, t_val, t_proto = st.tabs(
            ["État partagé & Outils", "OCR & Fusion", "Validation & Capteurs", "Protocole A2A & Contract Net"]
        )
        with t_tasks:
            st.subheader("Tâches du SharedState")
            st.json(last_state.get("tasks", {}))
            st.subheader("Appels d'outils TP8")
            st.json(last_state.get("tool_calls", []))
            st.subheader("Preuves documentaires TP7")
            st.json(last_result.get("document", {}))
        with t_ocr:
            ocr_data = last_result.get("ocr", {})
            st.subheader("Texte brut extrait")
            st.code(ocr_data.get("raw_text") or "(aucun texte extrait)")
            st.subheader("Horaires structurés (Intermediate Fusion)")
            st.json(ocr_data.get("structured", []))
        with t_val:
            st.subheader("Comparaison des sources et provenance")
            st.json(last_result.get("validation", {}))
            st.subheader("Mesures de salle (Classroom Sensor Agent)")
            st.json(last_result.get("sensor", {}))
            if st.session_state["human_approval"]:
                st.success("Validation humaine activée pour la démonstration (aucune écriture sur SCHEDULE_DB).")
            else:
                st.warning("Validation humaine requise avant toute modification du planning officiel.")
        with t_proto:
            st.subheader("Handoffs & Agent-as-a-tool")
            st.json(last_state.get("handoffs", []))
            st.subheader("Contract Net (attribution OCR)")
            st.json(last_result.get("contract_net", {}))
            st.subheader("Escalades et refus")
            st.json(last_state.get("escalations", []))
            st.subheader("Mémoire à 3 niveaux")
            st.json(last_result.get("memory", {}))
            st.subheader("Messages inter-agents (contrat à 9 champs)")
            st.json(last_state.get("messages", []))

# ==============================================================================
# VUE 3 : ÉVALUATION T1–T8 & EXPORT DES LIVRABLES (ACTIVITÉS 5 & 6)
# ==============================================================================
else:
    st.subheader("Évaluation Activité 5 (T1–T8) & Export Activité 6")
    st.caption(
        "Rejoue les 8 scénarios du sujet, compare TP8 mono-agent vs TP9 multi-agents "
        "et régénère les livrables JSON et Markdown."
    )
    c_eval, c_export = st.columns(2)
    if c_eval.button("Lancer l'évaluation T1–T8", icon=":material/play_arrow:", width="stretch"):
        st.session_state["tp9_evaluation"] = evaluate_activity_5()
    if c_export.button("Exporter les livrables (Activité 6)", icon=":material/folder_zip:", width="stretch"):
        st.session_state["tp9_deliverables"] = export_deliverables()

    if st.session_state.get("tp9_deliverables"):
        st.success("Livrables régénérés (`coordination.json`, `multimodal.json`, `rapport_tp9.md`).")
        st.json(st.session_state["tp9_deliverables"])

    evaluation = st.session_state.get("tp9_evaluation")
    if evaluation:
        st.metric("Tests T1–T8 réussis", f"{evaluation['passed']} / {evaluation['count']}")
        st.json(evaluation["security"])
        st.subheader("Détail des 8 scénarios")
        st.json(evaluation["results"])
        st.subheader("Comparaison TP8 (mono) vs TP9 (multi-agents)")
        st.json(evaluation["benchmark"])
    else:
        st.info("Cliquez sur « Lancer l'évaluation T1–T8 » pour exécuter la batterie complète.")
