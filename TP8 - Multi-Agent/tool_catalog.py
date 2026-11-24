"""
TP 8 : Exercice 2 — Construction du catalogue d’outils

Questions 6, 7 & 8 :
- Créer un catalogue regroupant les quatre outils disponibles.
- Préciser nom, description, paramètres, types et valeur retournée.
- Définir une structure permettant à l'agent de consulter ce catalogue pour choisir l'outil adapté.
"""

from __future__ import annotations
from typing import Any, Callable
from tools import course_search, calculator, schedule_checker, report_generator


class ToolCatalog:
    """Structure de catalogue introspectable permettant à l'agent de sélectionner et exécuter les outils."""

    def __init__(self) -> None:
        self._tools: dict[str, dict[str, Any]] = {
            "Course_Search": {
                "name": "Course_Search",
                "description": (
                    "Recherche les informations détaillées d'un cours à partir de son nom "
                    "(nombre de séances, heures par séance, niveau Master, volume horaire calculé)."
                ),
                "parameters": {
                    "course_name": {
                        "type": "str",
                        "description": "Le nom du cours (ex: 'AI Agentic', 'Machine Learning', 'Deep Learning')",
                        "required": True
                    }
                },
                "returns": {
                    "type": "dict",
                    "description": "{'success': bool, 'course': str, 'sessions': int, 'hours_per_session': int, 'level': str, 'total_hours': int}"
                },
                "func": course_search
            },
            "Calculator": {
                "name": "Calculator",
                "description": (
                    "Effectue des opérations arithmétiques de base : addition (+), multiplication (*), division (/)."
                    "Sécurisé contre les divisions par zéro et les opérations inconnues."
                ),
                "parameters": {
                    "operation": {
                        "type": "str",
                        "description": "L'opération à exécuter : 'addition', 'multiplication', ou 'division'",
                        "required": True
                    },
                    "a": {
                        "type": "float",
                        "description": "Le premier opérande numérique",
                        "required": True
                    },
                    "b": {
                        "type": "float",
                        "description": "Le deuxième opérande numérique",
                        "required": True
                    }
                },
                "returns": {
                    "type": "dict",
                    "description": "{'success': bool, 'operation': str, 'a': float, 'b': float, 'result': float | int}"
                },
                "func": calculator
            },
            "Schedule_Checker": {
                "name": "Schedule_Checker",
                "description": (
                    "Vérifie l'emploi du temps pour une journée donnée et détecte les éventuels chevauchements "
                    "(conflits horaires) entre deux ou plusieurs cours."
                ),
                "parameters": {
                    "day": {
                        "type": "str",
                        "description": "Le jour de la semaine à analyser en français ou en anglais (ex: 'Monday', 'Lundi', 'Tuesday')",
                        "required": True
                    }
                },
                "returns": {
                    "type": "dict",
                    "description": "{'success': bool, 'day': str, 'courses': list, 'has_conflict': bool, 'conflicts': list}"
                },
                "func": schedule_checker
            },
            "Report_Generator": {
                "name": "Report_Generator",
                "description": (
                    "Génère un rapport synthétique complet et structuré récapitulant les volumes horaires de tous "
                    "les cours ainsi que l'état des conflits dans l'emploi du temps."
                ),
                "parameters": {
                    "courses_data": {
                        "type": "list[dict] | None",
                        "description": "Optionnel. Données préalablement extraites des cours. Si omis, utilise la base globale.",
                        "required": False
                    },
                    "schedule_data": {
                        "type": "list[dict] | None",
                        "description": "Optionnel. Données d'emploi du temps préalablement vérifiées. Si omis, vérifie tous les jours.",
                        "required": False
                    }
                },
                "returns": {
                    "type": "dict",
                    "description": "{'success': bool, 'total_hours': int, 'has_conflicts': bool, 'report': str}"
                },
                "func": report_generator
            }
        }

    def list_tools(self) -> list[str]:
        """Retourne la liste des noms des outils enregistrés."""
        return list(self._tools.keys())

    def get_tool(self, name: str) -> dict[str, Any] | None:
        """Retourne les métadonnées et la fonction d'un outil donné."""
        # Recherche tolérante (insensible à la casse et aux underscores)
        clean = name.strip().lower().replace("_", "")
        for t_name, data in self._tools.items():
            if t_name.lower().replace("_", "") == clean:
                return data
        return None

    def get_prompt_description(self) -> str:
        """
        Génère une description claire et formatée du catalogue
        destinée à être injectée dans le prompt système du LLM.
        """
        lines = []
        for name, tool in self._tools.items():
            params = ", ".join(
                f"{p}: {d['type']}" for p, d in tool["parameters"].items()
            )
            lines.append(f"- **{name}({params})** : {tool['description']}")
        return "\n".join(lines)

    def execute(self, tool_name: str, **kwargs: Any) -> dict[str, Any]:
        """Exécute un outil du catalogue avec gestion des exceptions."""
        tool = self.get_tool(tool_name)
        if not tool:
            return {
                "success": False,
                "error": f"Outil '{tool_name}' inconnu dans le catalogue.",
                "available_tools": self.list_tools()
            }
        try:
            func: Callable = tool["func"]
            return func(**kwargs)
        except Exception as e:
            return {
                "success": False,
                "error": f"Erreur lors de l'exécution de l'outil '{tool_name}' : {e}",
                "exception": str(type(e).__name__)
            }


# Instance partagée du catalogue
CATALOG = ToolCatalog()
