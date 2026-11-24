"""
TP 8 : Exercice 5 — Tests fonctionnels et évaluation

Validation complète des 4 demandes cibles du sujet :
1. "Combien d’heures comporte le cours AI Agentic ?"
2. "Quel est le volume horaire total des trois cours ?"
3. "Existe-t-il des conflits dans l’emploi du temps du lundi ?"
4. "Génère un rapport global présentant le volume horaire des cours et les éventuels conflits."

+ Tests des cas limites :
- Cours inexistant
- Division par zéro
- Opération non supportée
- Journée sans conflit (Mardi)
"""

from __future__ import annotations
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent import MultiToolAgent
from tools import course_search, calculator, schedule_checker, report_generator
from tool_catalog import ToolCatalog


class TP8FunctionalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Initialisation de l'agent
        cls.agent = MultiToolAgent(use_llm=False)

    # --- Exercice 1 : Tests unitaires des 4 outils ---
    def test_course_search_existing(self):
        res = course_search("AI Agentic")
        self.assertTrue(res["success"])
        self.assertEqual(res["sessions"], 6)
        self.assertEqual(res["hours_per_session"], 3)
        self.assertEqual(res["total_hours"], 18)

    def test_course_search_non_existing(self):
        res = course_search("Cours Inexistant XYZ")
        self.assertFalse(res["success"])
        self.assertIn("n'existe pas", res["error"])
        self.assertIn("AI Agentic", res["available_courses"])

    def test_calculator_division_by_zero(self):
        res = calculator("division", 12, 0)
        self.assertFalse(res["success"])
        self.assertIn("Division par zéro impossible", res["error"])

    def test_calculator_unsupported_operation(self):
        res = calculator("modulo", 10, 3)
        self.assertFalse(res["success"])
        self.assertIn("non prise en charge", res["error"])

    def test_schedule_checker_monday_conflict(self):
        res = schedule_checker("Monday")
        self.assertTrue(res["success"])
        self.assertTrue(res["has_conflict"])
        self.assertEqual(res["conflicts_count"], 1)
        conflict = res["conflicts"][0]
        self.assertEqual(conflict["conflict_interval"], "10h-12h")
        self.assertEqual(conflict["overlap_duration"], 2)

    def test_schedule_checker_tuesday_no_conflict(self):
        res = schedule_checker("Tuesday")
        self.assertTrue(res["success"])
        self.assertFalse(res["has_conflict"])
        self.assertEqual(res["conflicts_count"], 0)

    # --- Exercice 2 : Catalogue d'outils ---
    def test_tool_catalog_structure(self):
        cat = ToolCatalog()
        tools = cat.list_tools()
        self.assertEqual(set(tools), {"Course_Search", "Calculator", "Schedule_Checker", "Report_Generator"})
        for name in tools:
            data = cat.get_tool(name)
            self.assertIn("description", data)
            self.assertIn("parameters", data)
            self.assertIn("returns", data)
            self.assertIn("func", data)

    # --- Exercice 5 : Les 4 tests fonctionnels du sujet ---
    def test_query_1_hours_ai_agentic(self):
        """Test 1: Combien d’heures comporte le cours AI Agentic ?"""
        q = "Combien d’heures comporte le cours AI Agentic ?"
        res = self.agent.run(q)
        self.assertTrue(res["success"])
        self.assertIn("18", res["final_answer"])
        self.assertTrue(any(step["tool"] == "Course_Search" for step in res["intermediate_steps"]))
        self.assertTrue(any(step["tool"] == "Calculator" for step in res["intermediate_steps"]))

    def test_query_2_total_hours_three_courses(self):
        """Test 2: Quel est le volume horaire total des trois cours ?"""
        q = "Quel est le volume horaire total des trois cours ?"
        res = self.agent.run(q)
        self.assertTrue(res["success"])
        # Total = 6*3 (18) + 8*2 (16) + 5*3 (15) = 49 heures
        self.assertIn("49", res["final_answer"])
        tools_called = [step["tool"] for step in res["intermediate_steps"]]
        self.assertIn("Course_Search", tools_called)
        self.assertIn("Calculator", tools_called)

    def test_query_3_monday_conflicts(self):
        """Test 3: Existe-t-il des conflits dans l’emploi du temps du lundi ?"""
        q = "Existe-t-il des conflits dans l’emploi du temps du lundi ?"
        res = self.agent.run(q)
        self.assertTrue(res["success"])
        self.assertIn("Oui", res["final_answer"])
        self.assertIn("10h-12h", res["final_answer"])
        tools_called = [step["tool"] for step in res["intermediate_steps"]]
        self.assertIn("Schedule_Checker", tools_called)

    def test_query_4_global_report(self):
        """Test 4: Génère un rapport global présentant le volume horaire des cours et les éventuels conflits."""
        q = "Génère un rapport global présentant le volume horaire des cours et les éventuels conflits."
        res = self.agent.run(q)
        self.assertTrue(res["success"])
        self.assertIn("RAPPORT SYNTHÉTIQUE", res["final_answer"])
        self.assertIn("49 heures", res["final_answer"])
        self.assertIn("Conflit détecté le Monday", res["final_answer"])
        tools_called = [step["tool"] for step in res["intermediate_steps"]]
        self.assertIn("Report_Generator", tools_called)


if __name__ == "__main__":
    unittest.main()
