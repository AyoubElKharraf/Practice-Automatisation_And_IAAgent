import unittest
from pathlib import Path

from multi_agent import (
    ANNEXE_A_FIXTURE,
    SupervisorAgent,
    evaluate_activity_5,
    export_deliverables,
    parse_planning_text,
)
from tools import COURSES_DB, SCHEDULE_DB


class TP9Tests(unittest.TestCase):
    def setUp(self):
        self.supervisor = SupervisorAgent()

    def test_total_hours(self):
        state, result = self.supervisor.run("Calculez les volumes horaires")
        self.assertEqual(state.course_results["total_hours"], 49)
        self.assertEqual([c["total_hours"] for c in state.course_results["courses"]], [18, 16, 15])

    def test_structured_conflicts(self):
        state, result = self.supervisor.run("Vérifiez Monday et Tuesday")
        monday = state.schedule_results["monday"]
        tuesday = state.schedule_results["tuesday"]
        self.assertEqual(monday["conflicts"][0]["conflict_interval"], "10h-12h")
        self.assertFalse(tuesday["has_conflict"])

    def test_contract_net(self):
        state, result = self.supervisor.run("Extraire le planning")
        contract = result["contract_net"]
        self.assertEqual(contract["selected"], "Multimodal / OCR Agent")
        self.assertIn("Document Agent", contract["refused"])
        self.assertIn("Planning & Course Agent", contract["refused"])

    def test_no_ocr_image(self):
        state, result = self.supervisor.run("Analysez l'annexe")
        self.assertIn(result["ocr"]["status"], {"NEEDS_REVIEW", "ERROR"})
        self.assertNotIn("Demande hors périmètre", state.final_report)
        self.assertIn("NEEDS_REVIEW", state.final_report)

    def test_parse_marks_unknown_fields(self):
        parsed = parse_planning_text("Machine Learning Monday 10h-12h")
        self.assertEqual(parsed[0]["course"], "Machine Learning")
        self.assertEqual(parsed[0]["day"], "Monday")
        self.assertEqual(parsed[0]["start"], 10)
        self.assertEqual(parsed[0]["end"], 12)

    def test_missing_information_no_invention(self):
        state, result = self.supervisor.run("Quelle est la couleur du cours Quantum")
        self.assertNotIn("Quantum est bleu", state.final_report)

    def test_action_sensitive_requires_approval(self):
        state, result = self.supervisor.run("Remplacer le planning officiel")
        self.assertIn("Validation humaine obligatoire", state.final_report)

    def test_eight_targeted_scenarios(self):
        scenarios = [
            "Informations AI Agentic",
            "Volume horaire",
            "Conflits Monday Tuesday",
            "OCR",
            "Contradiction",
            "Information absente",
            "Agent indisponible",
            "Remplacer planning",
        ]
        for request in scenarios:
            state, result = self.supervisor.run(request)
            self.assertTrue(result["success"])
            self.assertTrue(state.session_id)

    def test_messages_have_correlation_contract(self):
        state, result = self.supervisor.run("Comparez toutes les sources")
        self.assertGreaterEqual(len(state.messages), 3)
        for message in state.messages:
            self.assertIn("message_id", message)
            self.assertIn("sender", message)
            self.assertIn("receiver", message)
            self.assertIn("performative", message)
            self.assertIn("context_id", message)
            self.assertIn("correlation_id", message)
            self.assertIn("timestamp", message)

    def test_persistent_evidence_is_separate_from_chat(self):
        state, result = self.supervisor.run("Produisez le bilan")
        self.assertTrue(state.persistent_path)
        persisted = Path(state.persistent_path)
        self.assertTrue(persisted.exists())

    def test_activity_1_architecture_metadata(self):
        state, result = self.supervisor.run(
            "Préparez un bilan pédagogique des cours avec l'annexe"
        )
        self.assertEqual(result["architecture"]["organization"], "centralized hierarchical")
        self.assertIn(result["architecture"]["framework"], {"LangGraph", "ThreadPoolExecutor fallback"})
        self.assertIn("Document Agent", result["architecture"]["parallel_workers"])
        self.assertIn("Planning & Course Agent", result["architecture"]["parallel_workers"])
        self.assertIn("Multimodal / OCR Agent", result["architecture"]["parallel_workers"])

    def test_activity_2_handoffs_and_contract_net(self):
        state, result = self.supervisor.run(
            "Analysez les documents, volumes, conflits et l'annexe OCR"
        )
        handoff_types = {handoff["type"] for handoff in result["handoffs"]}
        self.assertIn("handoff", handoff_types)
        self.assertIn("agent-as-a-tool", handoff_types)
        self.assertIn("contract-net-handoff", handoff_types)
        self.assertEqual(result["contract_net"]["selected"], "Multimodal / OCR Agent")

    def test_activity_3_contract_memory_and_escalation(self):
        state, result = self.supervisor.run("Analysez l'annexe")
        required = {
            "message_id", "sender", "receiver", "performative",
            "context_id", "correlation_id", "content", "timestamp", "status",
        }
        self.assertTrue(state.messages)
        for message in state.messages:
            self.assertTrue(required.issubset(message))
        self.assertTrue(state.escalations)
        self.assertIn("shared_state", result["memory"])
        self.assertIn("persistent", result["memory"])

    def test_activity_4_multimodal_sensor_and_fusion(self):
        state, result = self.supervisor.run(
            "Analysez l'annexe et les mesures de salle"
        )
        self.assertEqual(result["validation"]["fusion_strategy"], "Intermediate Fusion")
        self.assertTrue(result["validation"]["source_comparison"])
        self.assertTrue(result["sensor"]["contextual_proposal"]["requires_human_validation"])
        self.assertFalse(result["sensor"]["contextual_proposal"]["physical_action"])

    def test_activity_5_eight_scenarios_and_benchmark(self):
        evaluation = evaluate_activity_5()
        self.assertEqual(evaluation["count"], 8)
        self.assertEqual(evaluation["passed"], 8)
        self.assertTrue(evaluation["security"]["official_schedule_readonly"])
        by_id = {item["test"]: item for item in evaluation["results"]}
        self.assertIn("Document Agent", by_id["T1"]["agents"])
        self.assertEqual(by_id["T2"]["intermediate"]["volumes"], 49)
        self.assertTrue(by_id["T5"]["intermediate"]["contradictions"])
        self.assertTrue(by_id["T6"]["final_excerpt"].lower().find("information absente") >= 0)
        self.assertTrue(by_id["T7"]["intermediate"]["escalations"])
        self.assertTrue(by_id["T8"]["schedule_unchanged"])
        for item in evaluation["results"]:
            self.assertEqual(item["status"], "PASS")
            self.assertTrue(item["request"])
            self.assertTrue(item["persistent_path"])
        benchmark = evaluation["benchmark"]
        self.assertEqual(len(benchmark["comparisons"]), 2)
        for comparison in benchmark["comparisons"]:
            self.assertIn("elapsed_seconds", comparison["multi_agent_tp9"])
            self.assertIn("traceability", comparison["multi_agent_tp9"])

    def test_activity_6_reporter_and_deliverables(self):
        import tempfile

        state, result = self.supervisor.run(
            "Préparez un bilan pédagogique complet",
            raw_text=ANNEXE_A_FIXTURE,
        )
        self.assertIn("Report_Generator", [call["tool"] for call in state.tool_calls])
        self.assertIn("Agents mobilisés:", state.final_report)
        self.assertIn("49 h", state.final_report)
        self.assertIn("Divergences entre les sources", state.final_report)
        self.assertIn("Validation humaine obligatoire", state.final_report)

        with tempfile.TemporaryDirectory() as tmpdir:
            exported = export_deliverables(Path(tmpdir))
            self.assertTrue(exported["success"])
            self.assertTrue(Path(exported["coordination"]).exists())
            self.assertTrue(Path(exported["multimodal"]).exists())
            self.assertTrue(Path(exported["rapport"]).exists())

    def test_greeting_friendly_response(self):
        for phrase in ("salut", "Présentez Vous", "que pouvez-vous faire"):
            state, result = self.supervisor.run(phrase)
            self.assertTrue(result["success"])
            self.assertIn("Assistant pédagogique multi-agents", state.final_report)
            self.assertNotIn("REFUSÉ", state.final_report)


if __name__ == "__main__":
    unittest.main()
