"""
Script exécutable de vérification complète du TP 8 (Exercices 1 à 5).
Vérifie les 4 outils, les cas d'erreur, le catalogue, l'agent en mode LLM Coarena et mode Expert.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import course_search, calculator, schedule_checker, report_generator
from tool_catalog import CATALOG
from agent import MultiToolAgent


def main() -> None:
    print("=" * 70)
    print("EXERCICE 1 — Tests indépendants des 4 outils et cas limites")
    print("=" * 70)
    print("1. Course_Search('AI Agentic'):", course_search("AI Agentic"))
    print("2. Course_Search('Inconnu'):", course_search("Inconnu"))
    print("3. Calculator('addition', 18, 16):", calculator("addition", 18, 16))
    print("4. Calculator('multiplication', 6, 3):", calculator("multiplication", 6, 3))
    print("5. Calculator('division', 18, 3):", calculator("division", 18, 3))
    print("6. Calculator('division', 10, 0):", calculator("division", 10, 0))
    print("7. Calculator('modulo', 10, 3):", calculator("modulo", 10, 3))
    print("8. Schedule_Checker('Monday'):", schedule_checker("Monday"))
    print("9. Schedule_Checker('Tuesday'):", schedule_checker("Tuesday"))
    print("10. Report_Generator():\n" + report_generator()["report"])

    print("\n" + "=" * 70)
    print("EXERCICE 2 — Catalogue des outils")
    print("=" * 70)
    print(CATALOG.get_prompt_description())

    print("\n" + "=" * 70)
    print("EXERCICES 3, 4 & 5 — Exécution de l'Agent Multi-Outils (Coarena ReAct)")
    print("=" * 70)
    agent = MultiToolAgent(use_llm=True, max_iterations=8)
    queries = [
        "Combien d’heures comporte le cours AI Agentic ?",
        "Quel est le volume horaire total des trois cours (AI Agentic, Machine Learning, Deep Learning) ?",
        "Existe-t-il des conflits dans l’emploi du temps du lundi ?",
        "Génère un rapport global présentant le volume horaire des cours et les éventuels conflits.",
        "Combien d'heures comporte le cours Blockchain ?",
    ]
    for q in queries:
        print(f"\n>>> Requête : {q}")
        res = agent.run(q)
        print(f"Mode : {res.get('mode')} | Itérations : {res.get('iterations_count')} | Succès : {res.get('success')}")
        for step in res.get("intermediate_steps", []):
            print(f"  - Étape {step['iteration']}: {step['tool']}({step['args']}) -> success={step['result'].get('success')}")
        print(f"Réponse finale :\n{res['final_answer']}")


if __name__ == "__main__":
    main()
