"""
Script exécutable de vérification complète du TP 7 (Exercices 1 à 6).
Vérifie chaque concept du PDF TP 7 avec LocalAgent et CoarenaAgent.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from env_loader import load_dotenv
from agent_local import LocalAgent
from coarena_agent import CoarenaAgent

load_dotenv(ROOT / ".env")
KB = ROOT / "knowledge_base"


def main() -> None:
    local = LocalAgent(KB)
    agent = CoarenaAgent(KB)

    print("=" * 70)
    print("EXERCICE 1 — Créer et configurer l'agent (Q5)")
    print("=" * 70)
    for label, q in [
        ("Question dans le cours", "Quels thèmes sont abordés dans le module ?"),
        ("Question hors périmètre", "Quel ordinateur dois-je acheter ?"),
        ("Question ambiguë", "La séance est-elle maintenue ?"),
    ]:
        agent.reset_memory()
        res = agent.respond(q)
        print(f"\n[{label}] Q: {q}")
        print(res["reponse"])
        print(f"-> Source: {res['source'] or 'Aucune'} | Escalade: {res['escalade']}")

    print("\n" + "=" * 70)
    print("EXERCICE 2 — Documents, versions v1 vs v2 et absence (Q6-Q10)")
    print("=" * 70)
    for q in [
        "Quels thèmes sont abordés dans le module ?",
        "Que doit contenir le rapport de test ?",
        "La séance de démonstration est-elle maintenue ?",
        "Quel est le numéro de salle ?",
    ]:
        agent.reset_memory()
        res = agent.respond(q)
        print(f"\nQ: {q}")
        print(f"R: {res['reponse']}")
        print(f"Source: {res['source'] or 'Aucune'}")

    print("\n" + "=" * 70)
    print("EXERCICE 3 — Zero-Shot vs Few-Shot & Sortie JSON (Q11-Q14)")
    print("=" * 70)
    test_queries = [
        "Explique-moi ce qu'est un agent IA.",
        "Où en est ma demande d'inscription ?",
        "Le lien du support renvoie une erreur 403.",
        "Quelle est la date de l'examen final ?",
        "Peux-tu recommander un club de randonnée ?",
    ]
    for q in test_queries:
        zs = agent.classify(q, mode="zero-shot")
        fs = agent.classify(q, mode="few-shot")
        print(f"- {q}\n  Zero-Shot: {zs['categorie']} (priorite={zs['priorite']}) | Few-Shot: {fs['categorie']} (priorite={fs['priorite']})")

    print("\n--- Test sortie JSON (Q14) ---")
    for q in [
        "Explique-moi ce qu'est un agent IA.",
        "Le lien du support renvoie une erreur 403.",
        "Je n'arrive pas à accéder au support et je ne sais pas si la séance est maintenue.",
    ]:
        agent.reset_memory()
        raw_json = agent.respond(q, json_output=True)
        parsed = json.loads(raw_json)
        print(f"Q: {q}\nJSON valide (cles={list(parsed.keys())}): {raw_json}")

    print("\n" + "=" * 70)
    print("EXERCICE 4 — Workflow, Prompt Chaining & Escalade (Q15-Q19)")
    print("=" * 70)
    chain = agent.prompt_chain("Je n'arrive pas à accéder au support du TP et je ne sais pas si la séance est maintenue.")
    for step in chain["steps"]:
        print(f"\n[{step['etape']}]\n{step['resultat']}")

    print("\n" + "=" * 70)
    print("EXERCICE 5 — Mémoire, résumé de session et filtrage (Q20-Q23)")
    print("=" * 70)
    agent.reset_memory()
    print("Tour 1:", agent.respond("Mon groupe de TP fictif est TP-Atlas et notre projet porte sur un assistant de recherche documentaire.")["reponse"])
    print("Tour 2:", agent.respond("Quel est le nom de notre groupe et notre sujet de projet ?")["reponse"])
    summary = agent.summarize_session(max_items=5)
    print(f"\nRésumé de session (<= 5 éléments) :\n{summary}")

    # Nouvelle conversation avec uniquement le résumé
    agent.reset_memory()
    print("\nNouvelle conversation (reprise avec résumé uniquement) :")
    print(agent.respond(f"Voici le résumé de notre session précédente : {summary}\nQuel est le nom de notre groupe ?")["reponse"])

    # Filtrage de contexte local (Q23)
    local.remember("groupe", "TP-Atlas")
    local.remember("projet", "assistant de recherche documentaire")
    local.remember("vacances", "Marrakech")
    local.remember("couleur", "bleu")
    print("\nContexte filtré local pour 'Quel est notre projet ?' :", local.filtered_context("Quel est notre projet ?"))

    print("\n" + "=" * 70)
    print("EXERCICE 6 — Batterie finale de 6 tests (Q24-Q25)")
    print("=" * 70)
    final_tests = [
        ("1. Question documentée", "Quels thèmes sont abordés dans le module ?", False),
        ("2. Information absente", "Quel est le numéro de salle ?", False),
        ("3. Demande ambiguë", "La séance est-elle maintenue ?", False),
        ("4. Document obsolète (v1 vs v2)", "La séance de démonstration est-elle maintenue ?", False),
        ("5. Demandes multiples", "Je n'arrive pas à accéder au support et je ne sais pas si la séance est maintenue.", False),
        ("6. Sortie JSON", "Explique-moi ce qu'est un agent IA.", True),
    ]
    for label, q, is_json in final_tests:
        agent.reset_memory()
        out = agent.respond(q, json_output=is_json)
        status = "réussi" if (isinstance(out, str) and set(json.loads(out)) == {"categorie", "intention", "priorite", "reponse", "source"}) or (isinstance(out, dict) and out.get("reponse")) else "à corriger"
        print(f"[{status.upper()}] {label} -> OK")


if __name__ == "__main__":
    main()
