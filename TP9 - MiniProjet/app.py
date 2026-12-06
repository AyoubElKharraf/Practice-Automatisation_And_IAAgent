from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from multi_agent import SupervisorAgent, evaluate_activity_5


st.set_page_config(page_title="TP9 - Système Multi-Agents", page_icon="MA", layout="wide")

st.markdown(
    """
    <style>
    .main-header {padding: 0.25rem 0 1rem 0;}
    .agent-card {
        border: 1px solid rgba(49,51,63,.16);
        border-radius: 12px;
        padding: 14px;
        min-height: 112px;
        background: rgba(255,255,255,.03);
    }
    .agent-name {font-weight: 700; margin-bottom: 4px;}
    .agent-role {font-size: 0.82rem; opacity: 0.75;}
    .status-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #22c55e;
        margin-right: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="main-header"><h1>Assistant pédagogique multi-agents</h1>'
    '<span>Objectif : bilan pédagogique, horaires, documents TP7, OCR et validation humaine</span></div>',
    unsafe_allow_html=True,
)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.sidebar:
    st.header("Centre de contrôle")
    st.caption("Session locale • aucune action physique")
    st.info(
        "Périmètre : cours du Master, supports TP7, outils TP8, planning scanné "
        "et alertes de salle simulées."
    )

    uploaded = st.file_uploader(
        "Planning provisoire scanné",
        type=["png", "jpg", "jpeg", "tif", "tiff"],
        help="Image temporaire soumise au Multimodal / OCR Agent.",
    )

    human_approval = st.toggle(
        "Validation humaine",
        value=False,
        help="Autorise uniquement la poursuite de la démonstration, pas la modification du planning.",
    )

    st.divider()
    st.subheader("Mesures de salle")
    sensor_cols = st.columns(2)
    sensor_cols[0].metric("Occupation", "34 / 30")
    sensor_cols[1].metric("CO2", "1250 ppm")
    sensor_cols = st.columns(2)
    sensor_cols[0].metric("Bruit", "76 dB")
    sensor_cols[1].metric("Projecteur", "OFF")

    st.warning("Aucune modification automatique du planning officiel.")

st.subheader("Équipe agentielle")
agent_cards = [
    ("Supervisor", "Planifie, attribue et consolide"),
    ("Document", "Recherche TP7"),
    ("Planning", "Volumes et horaires TP8"),
    ("OCR", "Analyse le planning scanné"),
    ("Validation", "Compare les preuves"),
    ("Reporter", "Produit le bilan"),
]
columns = st.columns(6)
for column, (name, role) in zip(columns, agent_cards):
    column.markdown(
        f'<div class="agent-card"><div class="agent-name">'
        f'<span class="status-dot"></span>{name}</div>'
        f'<div class="agent-role">{role}</div></div>',
        unsafe_allow_html=True,
    )

st.divider()

quick_prompts = [
    "Préparez un bilan pédagogique complet",
    "Calculez les volumes horaires",
    "Vérifiez les conflits Monday et Tuesday",
]
st.caption("Exemples de demandes")
prompt_columns = st.columns(3)
pending_request = None
for column, prompt in zip(prompt_columns, quick_prompts):
    if column.button(prompt, use_container_width=True):
        pending_request = prompt

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

request = st.chat_input("Demandez une analyse au système multi-agents...")
if pending_request:
    request = pending_request

if request:
    st.session_state.chat_history.append({"role": "user", "content": request})
    with st.chat_message("user"):
        st.markdown(request)

    image_path = None
    uploaded_image = None
    if "uploaded" in locals() and uploaded is not None:
        upload_dir = Path(__file__).resolve().parent / "uploads"
        upload_dir.mkdir(exist_ok=True)
        image_path = upload_dir / uploaded.name
        image_path.write_bytes(uploaded.getvalue())
        uploaded_image = uploaded

    with st.chat_message("assistant"):
        with st.status("Supervisor : orchestration de la demande...", expanded=True) as execution:
            st.write("Document, Planning et OCR démarrent en parallèle.")
            state, result = SupervisorAgent().run(request, image_path=image_path)
            st.write("Validation des sources terminée.")
            st.write("Reporter : génération du rapport final.")
            execution.update(
                label="Analyse terminée — rapport disponible",
                state="complete",
                expanded=False,
            )

        st.markdown(state.final_report)
        st.download_button(
            "Télécharger le rapport",
            data=state.final_report,
            file_name="rapport_tp9.md",
            mime="text/markdown",
            key=f"download-{state.session_id}",
        )

    st.session_state["tp9_state"] = state
    st.session_state["tp9_result"] = result
    st.session_state["tp9_approval"] = human_approval
    st.session_state["tp9_uploaded"] = uploaded_image
    st.session_state.chat_history.append(
        {"role": "assistant", "content": "Analyse terminée. Consultez le rapport et les preuves ci-dessous."}
    )
    st.rerun()

if "tp9_state" in st.session_state:
    state = st.session_state["tp9_state"]
    result = st.session_state["tp9_result"]
    uploaded_image = st.session_state.get("tp9_uploaded")

    monday = state.schedule_results.get("monday") or {}
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Volume total", f"{state.course_results.get('total_hours', 0)} h")
    col2.metric("Conflit lundi", len(monday.get("conflicts", [])))
    col3.metric("Contradictions OCR", len(state.contradictions))
    col4.metric("Messages A2A", len(state.messages))

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        ["Bilan", "Agents & tâches", "OCR multimodal", "Validation", "Protocole", "Évaluation T1–T8"]
    )
    with tab1:
        st.markdown(state.final_report)
        st.download_button(
            "Exporter le bilan Markdown",
            data=state.final_report,
            file_name="rapport_tp9.md",
            mime="text/markdown",
            key=f"export-{state.session_id}",
        )
    with tab2:
        st.subheader("État partagé")
        st.json(state.tasks)
        st.subheader("Outils TP8 appelés")
        st.json((result.get("planning") or {}).get("call_trace", []))
        st.subheader("Résultats documentaires")
        st.json(result["document"])
    with tab3:
        if uploaded_image:
            st.image(uploaded_image, caption="Planning provisoire transmis")
        st.subheader("Texte brut OCR")
        st.code(result["ocr"].get("raw_text", "(aucune image fournie)"))
        st.subheader("Données structurées")
        st.json(result["ocr"].get("structured", []))
        st.caption("Fusion intermédiaire : les données OCR sont normalisées puis comparées aux sources TP8.")
    with tab4:
        st.subheader("Comparaison des sources")
        st.json(result["validation"])
        st.subheader("Mesures de salle")
        st.json(result["sensor"])
        if st.session_state["tp9_approval"]:
            st.success("Validation humaine activée. Toute modification reste désactivée dans le prototype.")
        else:
            st.warning("La décision responsable est obligatoire avant toute mise à jour.")
    with tab5:
        st.subheader("Handoff et Manager–Workers")
        st.json(state.handoffs)
        st.subheader("Contract Net — extraction OCR")
        st.json(result["contract_net"])
        st.subheader("Escalades et refus")
        st.json(result["escalations"])
        st.subheader("Organisation de la mémoire")
        st.json(result["memory"])
        st.subheader("Contrat de communication")
        st.json({
            "required_fields": [
                "message_id", "sender", "receiver", "performative",
                "context_id", "correlation_id", "content", "timestamp", "status"
            ]
        })
        st.subheader("Messages inter-agents")
        st.json(state.messages)
        st.caption("La comparaison TP8 / TP9 et les scénarios T1–T8 sont dans l'onglet Évaluation.")
    with tab6:
        st.subheader("Scénarios d'évaluation")
        st.caption("Rejoue T1–T8, conserve les preuves et compare deux demandes TP8.")
        if st.button("Lancer l'évaluation T1–T8", use_container_width=True):
            st.session_state["tp9_evaluation"] = evaluate_activity_5()
        evaluation = st.session_state.get("tp9_evaluation")
        if evaluation:
            st.metric("Tests réussis", f"{evaluation['passed']} / {evaluation['count']}")
            st.json(evaluation["security"])
            st.subheader("Résultats T1–T8")
            st.json(evaluation["results"])
            st.subheader("Comparaison TP8 / TP9")
            st.json(evaluation["benchmark"])
        else:
            st.info("Cliquez pour exécuter les huit scénarios et le benchmark.")
