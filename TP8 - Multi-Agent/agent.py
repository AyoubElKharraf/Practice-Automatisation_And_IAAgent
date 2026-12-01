"""
TP 8 : Exercices 3 & 4 — Mécanisme de prise de décision et Agent Multi-Outils

Exercice 3 — Mécanisme de prise de décision :
- Q9 : Analyse de la demande et identification de l'opération
- Q10 : Association demande -> outil(s)
- Q11 : Volume horaire d'un cours (Course_Search puis calcul heures)
- Q12 : Conflits d'une journée (Schedule_Checker)
- Q13 : Demandes composites nécessitant plusieurs outils (Report_Generator)

Exercice 4 — Développement de l'agent multi-outils :
- Q14 : Fonction principale pour recevoir et analyser la demande
- Q15 : Sélection dynamique d'outils dans le catalogue
- Q16 : Exécution et récupération des résultats
- Q17 : Mémorisation des résultats intermédiaires
- Q18 : Enchaînement séquentiel d'appels d'outils
- Q19 : Limite d'itérations (max_iterations) pour éviter les boucles infinies
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.request
import urllib.error
from typing import Any
from pathlib import Path

from env_loader import load_dotenv
from tool_catalog import CATALOG, ToolCatalog
from tools import COURSES_DB, SCHEDULE_DB

# Chargement du fichier .env
load_dotenv(Path(__file__).parent / ".env")


class MultiToolAgent:
    """Agent intelligent autonome multi-outils avec raisonnement et prise de décision."""

    def __init__(
        self,
        catalog: ToolCatalog | None = None,
        max_iterations: int = 6,
        model: str | None = None,
        use_llm: bool = True
    ) -> None:
        self.catalog = catalog or CATALOG
        self.max_iterations = max_iterations
        self.use_llm = use_llm
        self.api_key = os.environ.get("COARENA_API_KEY") or os.environ.get("OPENAI_API_KEY")
        self.base_url = os.environ.get("COARENA_BASE_URL", "https://coarena.ai/api/v1")
        self.model = model or os.environ.get("COARENA_MODEL", "gpt-6-luna")

    def _call_llm(self, prompt: str, system_prompt: str) -> str:
        """Appel à l'API LLM Coarena / OpenAI."""
        if not self.api_key:
            raise RuntimeError("Clé API absente. Configurez COARENA_API_KEY dans votre fichier .env.")

        endpoint = f"{self.base_url.rstrip('/')}/chat/completions"
        payload = json.dumps({
            "model": self.model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        }).encode("utf-8")

        for attempt in range(4):
            req = urllib.request.Request(
                endpoint,
                data=payload,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    return data["choices"][0]["message"]["content"]
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 3:
                    time.sleep(15 * (attempt + 1))
                    continue
                raise

    def _deterministic_plan_and_solve(self, request: str) -> dict[str, Any] | None:
        """
        Moteur décisionnel expert déterministe (fallback et validation rapide).
        Résout directement les 4 cas clés du TP8 en respectant la boucle d'actions.
        """
        clean = request.strip().lower()
        intermediate_steps: list[dict[str, Any]] = []

        # Cas 1 : "Combien d’heures comporte le cours AI Agentic ?" (ou autre cours spécifique)
        match_hours = any(k in clean for k in ["combien d'heures", "combien d’heures", "volume horaire", "heures"])
        target_course = None
        for c in COURSES_DB.keys():
            if c.lower() in clean:
                target_course = c
                break

        # Si un cours spécifique est demandé avec son volume horaire
        if match_hours and target_course and not any(k in clean for k in ["tous", "trois", "3", "total"]):
            # Étape 1 : Course_Search
            step1 = self.catalog.execute("Course_Search", course_name=target_course)
            intermediate_steps.append({
                "iteration": 1,
                "tool": "Course_Search",
                "args": {"course_name": target_course},
                "result": step1
            })

            if not step1.get("success"):
                return {
                    "request": request,
                    "final_answer": f"Impossible de trouver le cours '{target_course}' : {step1.get('error')}",
                    "intermediate_steps": intermediate_steps,
                    "iterations_count": len(intermediate_steps),
                    "success": False
                }

            # Étape 2 : Calculator pour calculer sessions * hours_per_session
            s = step1["sessions"]
            h = step1["hours_per_session"]
            step2 = self.catalog.execute("Calculator", operation="multiplication", a=s, b=h)
            intermediate_steps.append({
                "iteration": 2,
                "tool": "Calculator",
                "args": {"operation": "multiplication", "a": s, "b": h},
                "result": step2
            })

            tot = step2["result"]
            answer = (
                f"Le cours **{target_course}** comporte un volume horaire total de **{tot} heures** "
                f"({s} séances de {h} heures chacune au niveau Master)."
            )
            return {
                "request": request,
                "final_answer": answer,
                "intermediate_steps": intermediate_steps,
                "iterations_count": len(intermediate_steps),
                "success": True
            }

        # Cas 2 : "Quel est le volume horaire total des trois cours ?"
        if any(k in clean for k in ["total", "trois cours", "3 cours", "l'ensemble des cours", "somme des cours"]):
            # Recherche de tous les cours
            course_hours = []
            it = 1
            for name in COURSES_DB.keys():
                s_res = self.catalog.execute("Course_Search", course_name=name)
                intermediate_steps.append({
                    "iteration": it,
                    "tool": "Course_Search",
                    "args": {"course_name": name},
                    "result": s_res
                })
                it += 1
                # Calcul de chaque cours
                calc_res = self.catalog.execute("Calculator", operation="multiplication", a=s_res["sessions"], b=s_res["hours_per_session"])
                intermediate_steps.append({
                    "iteration": it,
                    "tool": "Calculator",
                    "args": {"operation": "multiplication", "a": s_res["sessions"], "b": s_res["hours_per_session"]},
                    "result": calc_res
                })
                it += 1
                course_hours.append((name, calc_res["result"]))

            # Addition cumulative avec Calculator
            tot_val = course_hours[0][1]
            for i in range(1, len(course_hours)):
                add_res = self.catalog.execute("Calculator", operation="addition", a=tot_val, b=course_hours[i][1])
                intermediate_steps.append({
                    "iteration": it,
                    "tool": "Calculator",
                    "args": {"operation": "addition", "a": tot_val, "b": course_hours[i][1]},
                    "result": add_res
                })
                it += 1
                tot_val = add_res["result"]

            details_str = " + ".join([f"{name} ({h}h)" for name, h in course_hours])
            answer = (
                f"Le volume horaire total des trois cours est de **{tot_val} heures**.\n"
                f"Détail par cours : {details_str} = {tot_val}h."
            )
            return {
                "request": request,
                "final_answer": answer,
                "intermediate_steps": intermediate_steps,
                "iterations_count": len(intermediate_steps),
                "success": True
            }

        # Cas 3 : "Existe-t-il des conflits dans l’emploi du temps du lundi ?" (ou un autre jour)
        day_mapping = {
            "lundi": "Monday", "monday": "Monday",
            "mardi": "Tuesday", "tuesday": "Tuesday",
            "mercredi": "Wednesday", "wednesday": "Wednesday",
            "jeudi": "Thursday", "thursday": "Thursday",
            "vendredi": "Friday", "friday": "Friday"
        }
        detected_day = None
        for fr, en in day_mapping.items():
            if fr in clean:
                detected_day = en
                break

        if any(k in clean for k in ["conflit", "chevauchement", "emploi du temps"]) and detected_day and not any(k in clean for k in ["rapport", "global", "synthèse"]):
            step_sch = self.catalog.execute("Schedule_Checker", day=detected_day)
            intermediate_steps.append({
                "iteration": 1,
                "tool": "Schedule_Checker",
                "args": {"day": detected_day},
                "result": step_sch
            })

            day_fr = "lundi" if detected_day == "Monday" else detected_day
            if step_sch["has_conflict"]:
                conf_desc = []
                for c in step_sch["conflicts"]:
                    conf_desc.append(
                        f"• **{c['course1']}** ({c['time_course1']}) et **{c['course2']}** ({c['time_course2']}) "
                        f"se chevauchent sur le créneau **[{c['conflict_interval']}]** ({c['overlap_duration']}h de conflit)."
                    )
                answer = (
                    f"**Oui**, il existe {step_sch['conflicts_count']} conflit(s) dans l'emploi du temps du {day_fr} :\n"
                    + "\n".join(conf_desc)
                )
            else:
                answer = f"**Non**, aucun conflit d'emploi du temps n'a été détecté pour le {day_fr}."

            return {
                "request": request,
                "final_answer": answer,
                "intermediate_steps": intermediate_steps,
                "iterations_count": len(intermediate_steps),
                "success": True
            }

        # Cas 4 : "Génère un rapport global présentant le volume horaire des cours et les éventuels conflits."
        if any(k in clean for k in ["rapport", "global", "synthétique", "bilan"]):
            # Étape 1 : Report_Generator
            step_rep = self.catalog.execute("Report_Generator")
            intermediate_steps.append({
                "iteration": 1,
                "tool": "Report_Generator",
                "args": {},
                "result": step_rep
            })
            answer = (
                "Voici le rapport global généré pour le Master :\n\n"
                f"```text\n{step_rep['report']}\n```"
            )
            return {
                "request": request,
                "final_answer": answer,
                "intermediate_steps": intermediate_steps,
                "iterations_count": len(intermediate_steps),
                "success": True
            }

        # Demande portant sur un cours inconnu
        if any(k in clean for k in ["combien", "cours", "heure"]):
            # Extraire le nom probable en retirant la ponctuation finale
            match_cours = re.search(r"cours\s+([A-Za-z0-9À-ÿ _-]+)", request, re.IGNORECASE)
            if match_cours:
                cand = match_cours.group(1).strip(" ?!.,;:")
            else:
                words = [w.strip(" ?!.,;:") for w in request.split() if w.strip(" ?!.,;:")]
                cand = words[-1] if words else "Inconnu"
            res = self.catalog.execute("Course_Search", course_name=cand)
            intermediate_steps.append({
                "iteration": 1,
                "tool": "Course_Search",
                "args": {"course_name": cand},
                "result": res
            })
            return {
                "request": request,
                "final_answer": f"Erreur : {res.get('error')}",
                "intermediate_steps": intermediate_steps,
                "iterations_count": 1,
                "success": False
            }

        return None

    def run(self, user_request: str) -> dict[str, Any]:
        """
        Point d'entrée principal de l'agent.
        Analyse, planifie, exécute les outils et produit la réponse finale argumentée.
        """
        if not user_request or not user_request.strip():
            return {
                "request": user_request,
                "final_answer": "Veuillez poser une question ou formuler une demande.",
                "intermediate_steps": [],
                "iterations_count": 0,
                "success": False
            }

        # 1. Résolution autonome via le moteur de raisonnement ReAct
        # Tente l'exécution via LLM si activé et clé présente
        if self.use_llm and self.api_key:
            try:
                system_prompt = (
                    "Tu es un Agent Intelligent Multi-Outils pour la gestion d'un Master.\n"
                    "Tu as un accès direct à la base de données interne des cours du Master "
                    "(notamment AI Agentic, Machine Learning, Deep Learning) et à l'emploi du temps (Monday/Lundi, Tuesday/Mardi) via tes outils.\n"
                    "Tu disposes du catalogue d'outils suivant :\n"
                    f"{self.catalog.get_prompt_description()}\n\n"
                    "Règles d'action ReAct :\n"
                    "1. Analyse la demande et utilise tes outils avant de conclure. "
                    "Ne demande JAMAIS à l'utilisateur la liste des cours ou les jours pour un rapport global ou un calcul sur les cours du Master : "
                    "tu peux appeler directement ACTION: Report_Generator {} (sans arguments obligatoires) ou appeler Course_Search / Schedule_Checker.\n"
                    "2. Si tu dois appeler un outil, réponds UNIQUEMENT sous la forme :\n"
                    "ACTION: Nom_De_L_Outil {\"param\": \"valeur\"}\n"
                    "3. Si un cours demandé n'existe pas (Course_Search retourne success=false), explique clairement qu'il est introuvable sans inventer de données.\n"
                    "4. Dès que tu as les résultats d'outils nécessaires, formule ta réponse finale commençant par :\n"
                    "REPONSE_FINALE: <ta réponse synthétique, claire et précise en français>."
                )

                intermediate_steps: list[dict[str, Any]] = []
                conversation_scratchpad = f"Question utilisateur : {user_request}\n"

                for iteration in range(1, self.max_iterations + 1):
                    llm_output = self._call_llm(conversation_scratchpad, system_prompt)

                    # Si réponse finale obtenue
                    if "REPONSE_FINALE:" in llm_output:
                        final_text = llm_output.split("REPONSE_FINALE:", 1)[1].strip()
                        return {
                            "request": user_request,
                            "final_answer": final_text,
                            "intermediate_steps": intermediate_steps,
                            "iterations_count": iteration,
                            "success": True,
                            "mode": "llm_react"
                        }

                    # Détection d'action
                    action_match = re.search(r"ACTION:\s*([A-Za-z_]+)\s*(\{.*\})", llm_output, re.DOTALL)
                    if action_match:
                        tool_name = action_match.group(1).strip()
                        args_str = action_match.group(2).strip()
                        try:
                            args = json.loads(args_str)
                        except json.JSONDecodeError:
                            args = {}

                        tool_res = self.catalog.execute(tool_name, **args)
                        intermediate_steps.append({
                            "iteration": iteration,
                            "tool": tool_name,
                            "args": args,
                            "result": tool_res
                        })

                        conversation_scratchpad += (
                            f"\nÉtape {iteration} :\n"
                            f"Action choisie : {tool_name} avec {args}\n"
                            f"Résultat obtenu : {json.dumps(tool_res, ensure_ascii=False)}\n"
                        )
                    else:
                        # Si le LLM formule une réponse sans tag explicite
                        if len(intermediate_steps) > 0:
                            return {
                                "request": user_request,
                                "final_answer": llm_output.strip(),
                                "intermediate_steps": intermediate_steps,
                                "iterations_count": iteration,
                                "success": True,
                                "mode": "llm_react"
                            }
                        break

            except Exception:
                # En cas de problème de réseau ou timeout LLM, bascule automatique sur le moteur expert
                pass

        # 2. Fallback déterministe / mode hors-ligne garanti
        expert_res = self._deterministic_plan_and_solve(user_request)
        if expert_res:
            expert_res["mode"] = "deterministic_expert"
            return expert_res

        # Cas par défaut si aucune règle ou LLM n'a répondu
        return {
            "request": user_request,
            "final_answer": "Je n'ai pas pu déterminer les outils appropriés pour cette demande. Veuillez vérifier la formulation.",
            "intermediate_steps": [],
            "iterations_count": 0,
            "success": False,
            "mode": "fallback"
        }
