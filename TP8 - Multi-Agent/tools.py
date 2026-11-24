"""
TP 8 : Exercice 1 — Implémentation et test des outils

Données fournies :
1. Base de données des cours
2. Emploi du temps

Outils développés :
- Course_Search(course_name: str) -> dict
- Calculator(operation: str, a: float, b: float) -> dict
- Schedule_Checker(day: str) -> dict
- Report_Generator(courses_summary: list | dict, conflicts_summary: list | dict) -> str
"""

from __future__ import annotations
from typing import Any

# 1. Base de données des cours
COURSES_DB: dict[str, dict[str, Any]] = {
    "AI Agentic": {"sessions": 6, "hours_per_session": 3, "level": "Master"},
    "Machine Learning": {"sessions": 8, "hours_per_session": 2, "level": "Master"},
    "Deep Learning": {"sessions": 5, "hours_per_session": 3, "level": "Master"}
}

# 2. Emploi du temps
SCHEDULE_DB: list[dict[str, Any]] = [
    {"course": "AI Agentic", "day": "Monday", "start": 9, "end": 12},
    {"course": "Machine Learning", "day": "Monday", "start": 10, "end": 12},
    {"course": "Deep Learning", "day": "Tuesday", "start": 14, "end": 17}
]


# Outil 1 : Course_Search
def course_search(course_name: str) -> dict[str, Any]:
    """
    Recherche les informations d’un cours à partir de son nom.
    Gère la casse et les espaces superflus.
    """
    if not isinstance(course_name, str) or not course_name.strip():
        return {
            "success": False,
            "error": "Nom de cours invalide ou vide.",
            "data": None
        }

    clean_name = course_name.strip().lower()

    # Correspondance exacte ou partielle insensible à la casse
    for name, details in COURSES_DB.items():
        if name.lower() == clean_name:
            return {
                "success": True,
                "course": name,
                "sessions": details["sessions"],
                "hours_per_session": details["hours_per_session"],
                "level": details["level"],
                "total_hours": details["sessions"] * details["hours_per_session"],
                "data": details
            }

    # Recherche tolérante si le nom est contenu
    for name, details in COURSES_DB.items():
        if clean_name in name.lower() or name.lower() in clean_name:
            return {
                "success": True,
                "course": name,
                "sessions": details["sessions"],
                "hours_per_session": details["hours_per_session"],
                "level": details["level"],
                "total_hours": details["sessions"] * details["hours_per_session"],
                "data": details
            }

    # Question 3 : Comportement lorsqu'un cours demandé n'existe pas
    available = list(COURSES_DB.keys())
    return {
        "success": False,
        "error": f"Le cours '{course_name}' n'existe pas dans la base de données.",
        "available_courses": available,
        "data": None
    }


# Outil 2 : Calculator
def calculator(operation: str, a: float, b: float) -> dict[str, Any]:
    """
    Effectue des opérations arithmétiques : addition, multiplication et division.
    Gère la division par zéro et les opérations non supportées.
    """
    try:
        val_a = float(a)
        val_b = float(b)
    except (ValueError, TypeError) as e:
        return {
            "success": False,
            "error": f"Paramètres numériques invalides ({a}, {b}) : {e}",
            "result": None
        }

    op = str(operation).strip().lower()

    # Normalisation des opérations
    if op in {"addition", "add", "+", "plus", "somme"}:
        res = val_a + val_b
        return {
            "success": True,
            "operation": "addition",
            "a": val_a,
            "b": val_b,
            "result": int(res) if res.is_integer() else res
        }
    elif op in {"multiplication", "multiply", "*", "x", "fois", "produit"}:
        res = val_a * val_b
        return {
            "success": True,
            "operation": "multiplication",
            "a": val_a,
            "b": val_b,
            "result": int(res) if res.is_integer() else res
        }
    elif op in {"division", "divide", "/", "div"}:
        # Question 4 : Test Calculator avec une division par zéro
        if val_b == 0:
            return {
                "success": False,
                "error": "Division par zéro impossible.",
                "result": None
            }
        res = val_a / val_b
        return {
            "success": True,
            "operation": "division",
            "a": val_a,
            "b": val_b,
            "result": int(res) if res.is_integer() else res
        }
    else:
        # Question 4 : Test Calculator avec une opération non prise en charge
        return {
            "success": False,
            "error": f"Opération '{operation}' non prise en charge. Opérations valides : addition, multiplication, division.",
            "result": None
        }


# Outil 3 : Schedule_Checker
def schedule_checker(day: str) -> dict[str, Any]:
    """
    Détecte les chevauchements entre les cours d’une journée donnée.
    Supporte les noms en français et en anglais (ex: 'Lundi' ou 'Monday').
    """
    if not isinstance(day, str) or not day.strip():
        return {
            "success": False,
            "error": "Jour spécifié invalide ou vide.",
            "has_conflict": False,
            "conflicts": []
        }

    # Traduction / normalisation des jours
    day_mapping = {
        "lundi": "Monday",
        "monday": "Monday",
        "mardi": "Tuesday",
        "tuesday": "Tuesday",
        "mercredi": "Wednesday",
        "wednesday": "Wednesday",
        "jeudi": "Thursday",
        "thursday": "Thursday",
        "vendredi": "Friday",
        "friday": "Friday",
        "samedi": "Saturday",
        "saturday": "Saturday",
        "dimanche": "Sunday",
        "sunday": "Sunday"
    }

    norm_day = day_mapping.get(day.strip().lower(), day.strip().capitalize())

    # Filtrer les cours du jour
    day_courses = [item for item in SCHEDULE_DB if item["day"].lower() == norm_day.lower()]

    if not day_courses:
        return {
            "success": True,
            "day": norm_day,
            "courses_count": 0,
            "courses": [],
            "has_conflict": False,
            "conflicts": [],
            "message": f"Aucun cours programmé pour {norm_day}."
        }

    # Question 5 : Détection rigoureuse des chevauchements (intervalles semi-ouverts [start, end[)
    # Deux cours se chevauchent si max(start1, start2) < min(end1, end2)
    conflicts = []
    n = len(day_courses)
    for i in range(n):
        for j in range(i + 1, n):
            c1 = day_courses[i]
            c2 = day_courses[j]
            overlap_start = max(c1["start"], c2["start"])
            overlap_end = min(c1["end"], c2["end"])

            if overlap_start < overlap_end:
                conflicts.append({
                    "course1": c1["course"],
                    "course2": c2["course"],
                    "time_course1": f"{c1['start']}h-{c1['end']}h",
                    "time_course2": f"{c2['start']}h-{c2['end']}h",
                    "conflict_interval": f"{overlap_start}h-{overlap_end}h",
                    "overlap_duration": overlap_end - overlap_start
                })

    return {
        "success": True,
        "day": norm_day,
        "courses_count": len(day_courses),
        "courses": [f"{c['course']} ({c['start']}h-{c['end']}h)" for c in day_courses],
        "has_conflict": len(conflicts) > 0,
        "conflicts_count": len(conflicts),
        "conflicts": conflicts
    }


# Outil 4 : Report_Generator
def report_generator(
    courses_data: list[dict[str, Any]] | dict[str, Any] | None = None,
    schedule_data: list[dict[str, Any]] | dict[str, Any] | None = None
) -> dict[str, Any]:
    """
    Génère un rapport synthétique complet à partir des résultats obtenus :
    - Volumes horaires par cours et total
    - Analyse de l'emploi du temps et détection des conflits
    """
    # Si aucun argument n'est passé, générer le rapport global à partir des bases de données
    if courses_data is None:
        courses_summary = []
        total_hours = 0
        for name, d in COURSES_DB.items():
            h = d["sessions"] * d["hours_per_session"]
            total_hours += h
            courses_summary.append({
                "course": name,
                "sessions": d["sessions"],
                "hours_per_session": d["hours_per_session"],
                "total_hours": h,
                "level": d["level"]
            })
    else:
        courses_summary = courses_data if isinstance(courses_data, list) else [courses_data]
        total_hours = sum(c.get("total_hours", 0) for c in courses_summary)

    # Conflits d'emploi du temps
    if schedule_data is None:
        all_days = sorted(list({s["day"] for s in SCHEDULE_DB}))
        schedule_reports = [schedule_checker(day) for day in all_days]
    else:
        schedule_reports = schedule_data if isinstance(schedule_data, list) else [schedule_data]

    # Construction du texte du rapport synthétique
    lines = [
        "============================================================",
        " RAPPORT SYNTHÉTIQUE — GESTION DE FORMATION MASTER",
        "============================================================",
        "",
        "1. ANALYSE DES COURS & VOLUMES HORAIRES :",
        "------------------------------------------------------------"
    ]

    for c in courses_summary:
        name = c.get("course") or c.get("name", "Cours")
        sessions = c.get("sessions", "?")
        h_per_s = c.get("hours_per_session", "?")
        tot = c.get("total_hours", "?")
        lines.append(f"  • {name:<18} : {sessions} séances × {h_per_s}h = {tot}h (Niveau: {c.get('level', 'Master')})")

    lines.append("------------------------------------------------------------")
    lines.append(f"  ► VOLUME HORAIRE TOTAL DES COURS : {total_hours} heures")
    lines.append("")
    lines.append("2. ANALYSE DE L'EMPLOI DU TEMPS & DÉTECTION DES CONFLITS :")
    lines.append("------------------------------------------------------------")

    has_any_conflict = False
    for rep in schedule_reports:
        day = rep.get("day", "Jour")
        if rep.get("has_conflict"):
            has_any_conflict = True
            lines.append(f"  ⚠️ Conflit détecté le {day} :")
            for conf in rep.get("conflicts", []):
                lines.append(
                    f"     - {conf['course1']} ({conf['time_course1']}) chevauche "
                    f"{conf['course2']} ({conf['time_course2']}) sur le créneau [{conf['conflict_interval']}]"
                )
        else:
            courses_str = ", ".join(rep.get("courses", [])) or "Aucun cours"
            lines.append(f"  ✅ {day:<9} : Aucun conflit détecté ({courses_str})")

    lines.append("------------------------------------------------------------")
    if has_any_conflict:
        lines.append("  ► CONCLUSION : Des réaménagements d'emploi du temps sont requis.")
    else:
        lines.append("  ► CONCLUSION : Emploi du temps fluide et sans chevauchement.")
    lines.append("============================================================")

    report_text = "\n".join(lines)
    return {
        "success": True,
        "total_hours": total_hours,
        "courses_count": len(courses_summary),
        "has_conflicts": has_any_conflict,
        "report": report_text
    }
