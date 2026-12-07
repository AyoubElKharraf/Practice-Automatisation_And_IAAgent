"""Adaptateur Coarena (OpenAI compatible) pour l'Assistant pédagogique."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from agent_local import LocalAgent


class CoarenaAgent:
    def __init__(
        self,
        knowledge_base: str | Path,
        model: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.local = LocalAgent(knowledge_base)
        self.api_key = os.environ.get("COARENA_API_KEY") or os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise RuntimeError(
                "COARENA_API_KEY est absente. Configurez-la dans .env avant d'utiliser Coarena."
            )
        base = base_url or os.environ.get("COARENA_BASE_URL", "https://coarena.ai/api/v1")
        self.endpoint = f"{base.rstrip('/')}/chat/completions"
        self.model = model or os.environ.get("COARENA_MODEL", "gpt-6-luna")
        prompts_dir = Path(__file__).parent / "prompts"
        self.system_prompt = (prompts_dir / "prompt_systeme.md").read_text(encoding="utf-8")
        self.zero_shot_prompt = (prompts_dir / "classification_zero_shot.md").read_text(encoding="utf-8")
        self.few_shot_prompt = (prompts_dir / "classification_few_shot.md").read_text(encoding="utf-8")
        self.workflow_prompt = (prompts_dir / "workflow.md").read_text(encoding="utf-8")
        self.history: list[dict[str, str]] = []

    def _chat(self, messages: list[dict[str, str]], temperature: float = 0.1) -> str:
        payload = json.dumps({
            "model": self.model,
            "temperature": temperature,
            "messages": messages,
        }).encode("utf-8")
        request_data = urllib.request.Request(
            self.endpoint,
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request_data, timeout=60) as response:
                    body = json.loads(response.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as error:
                detail = ""
                try:
                    error_body = json.loads(error.read().decode("utf-8"))
                    detail = error_body.get("error", {}).get("message", "")
                except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
                    pass
                if error.code == 429 and attempt < 3:
                    time.sleep(15 * (attempt + 1))
                    continue
                suffix = f" Détail Coarena : {detail}" if detail else ""
                raise RuntimeError(
                    f"Coarena a refusé la requête ({error.code}).{suffix}"
                ) from error
            except urllib.error.URLError as error:
                raise RuntimeError(f"Impossible de joindre Coarena : {error.reason}") from error
            except TimeoutError as error:
                if attempt < 3:
                    time.sleep(2 ** attempt)
                    continue
                raise RuntimeError("Coarena n'a pas répondu dans le délai imparti.") from error

        try:
            choice = body["choices"][0]["message"]
            content = choice.get("content") or ""
        except (KeyError, IndexError, TypeError) as error:
            raise RuntimeError("Réponse Coarena invalide : contenu absent.") from error

        clean_content = content.strip()
        if clean_content.startswith("```json"):
            clean_content = clean_content[7:]
        if clean_content.startswith("```"):
            clean_content = clean_content[3:]
        if clean_content.endswith("```"):
            clean_content = clean_content[:-3]
        return clean_content.strip()

    def reset_memory(self) -> None:
        """Réinitialise l'historique de session (Exercice 5 — Q22)."""
        self.history.clear()

    def classify(self, request: str, mode: str = "few-shot") -> dict[str, Any]:
        """Classe une demande en mode Zero-Shot ou Few-Shot (Exercice 3 — Q11-Q13)."""
        instruction = self.zero_shot_prompt if mode == "zero-shot" else self.few_shot_prompt
        prompt = (
            f"{instruction}\n\n"
            f"Demande étudiante : {request}\n\n"
            "Retourne uniquement un objet JSON valide avec les clés exactes : "
            "categorie (chaîne ou liste), intention (chaîne), priorite (basse/normale/haute)."
        )
        raw = self._chat([
            {"role": "system", "content": "Tu es un classificateur précis de demandes étudiantes."},
            {"role": "user", "content": prompt},
        ])
        parsed = json.loads(raw)
        parsed["mode"] = mode
        return parsed

    def prompt_chain(self, request: str) -> dict[str, Any]:
        """Exécute le workflow en 4 prompts successifs (Prompt Chaining — Exercice 4 — Q16)."""
        steps: list[dict[str, Any]] = []

        # Étape 1 : Analyser et classer
        p1 = (
            "Étape 1 — Analyser : Extrais chaque intention distincte, la catégorie "
            "(pédagogique, scolarité, technique, examens, autre), les précisions manquantes et la priorité.\n"
            f"Demande : {request}"
        )
        r1 = self._chat([{"role": "system", "content": self.system_prompt}, {"role": "user", "content": p1}])
        steps.append({"etape": "1. Analyser", "prompt": p1, "resultat": r1})

        # Étape 2 : Rechercher dans la base documentaire (outil RAG local)
        _, passages = self.local.retrieve(request)
        passages_txt = "\n\n".join(f"[{p.source}]\n{p.text}" for p in passages[:5]) or "Aucun passage pertinent."
        p2 = (
            "Étape 2 — Rechercher : Voici les passages récupérés de la base documentaire pour l'analyse ci-dessous.\n"
            f"Analyse :\n{r1}\n\nPassages :\n{passages_txt}\n\n"
            "Liste uniquement les extraits utiles avec leur document/section, ou indique si rien ne correspond."
        )
        r2 = self._chat([{"role": "system", "content": self.system_prompt}, {"role": "user", "content": p2}])
        steps.append({"etape": "2. Rechercher", "prompt": p2, "resultat": r2})

        # Étape 3 : Vérifier pertinence, versions, contradictions et ambiguïtés
        p3 = (
            "Étape 3 — Vérifier : Vérifie que les extraits ci-dessous répondent réellement à la demande. "
            "Compare les versions/dates, signale toute contradiction, absence ou ambiguïté.\n"
            f"Demande : {request}\n\nPassages sélectionnés :\n{r2}"
        )
        r3 = self._chat([{"role": "system", "content": self.system_prompt}, {"role": "user", "content": p3}])
        steps.append({"etape": "3. Vérifier", "prompt": p3, "resultat": r3})

        # Étape 4 : Formuler la réponse finale + escalade si nécessaire
        p4 = (
            "Étape 4 — Répondre : À partir uniquement des éléments vérifiés ci-dessous, rédige la réponse finale "
            "avec les 4 rubriques (Réponse directe, Explication / étapes, Source documentaire, Information manquante / suite) "
            "et applique la règle d'escalade si l'information manque ou est administrative.\n"
            f"Demande : {request}\n\nVérification :\n{r3}"
        )
        r4 = self._chat([{"role": "system", "content": self.system_prompt}, {"role": "user", "content": p4}])
        steps.append({"etape": "4. Répondre", "prompt": p4, "resultat": r4})

        return {
            "request": request,
            "steps": steps,
            "final_response": r4,
            "sources": [p.source for p in passages[:5]],
        }

    def summarize_session(self, max_items: int = 5) -> str:
        """Produit un résumé de session limité à max_items éléments (Exercice 5 — Q21)."""
        if not self.history:
            return "Aucun échange en mémoire."
        transcript = "\n".join(f"{m['role']}: {m['content']}" for m in self.history)
        prompt = (
            f"Produis un résumé de session structuré limité au maximum à {max_items} éléments utiles "
            "pour poursuivre le travail dans une nouvelle conversation, sans détails personnels inutiles.\n\n"
            f"Historique :\n{transcript}"
        )
        return self._chat([{"role": "system", "content": self.system_prompt}, {"role": "user", "content": prompt}])

    def respond(self, request: str, json_output: bool = False) -> dict[str, Any] | str:
        classification, passages = self.local.retrieve(request)
        has_session_context = bool(self.history) or "résumé" in request.lower() or "resume" in request.lower()
        context = "\n\n".join(
            f"[{passage.source}]\n{passage.text}" for passage in passages[:5]
        )
        if not context:
            context = (
                "Aucun passage documentaire du module pertinent."
                if has_session_context
                else "Aucun passage pertinent. Tu dois indiquer que l'information est absente et ne rien inventer."
            )
        memory_note = (
            "\n\nRègle mémoire de session : si la question porte sur le groupe, le projet ou des éléments "
            "donnés par l'utilisateur dans l'historique de conversation ou dans un résumé de session fourni dans la requête, "
            "réponds à partir de cet historique/résumé sans prétendre que l'information est absente, et indique "
            "« Mémoire de session / résumé fourni » dans la rubrique Source documentaire."
            if has_session_context
            else ""
        )
        output_instruction = (
            "Retourne uniquement un objet JSON valide avec exactement les clés "
            "categorie, intention, priorite, reponse et source."
            if json_output
            else "Réponds avec les rubriques Réponse directe, Explication / étapes, "
            "Source documentaire et Information manquante / suite."
        )
        user_msg = (
            f"Question étudiante : {request}\n\n"
            f"Passages récupérés et validés :\n{context}"
            f"{memory_note}\n\n"
            f"{output_instruction}"
        )
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.history[-8:])
        messages.append({"role": "user", "content": user_msg})

        clean_content = self._chat(messages)

        if not json_output:
            self.history.append({"role": "user", "content": request})
            self.history.append({"role": "assistant", "content": clean_content})
            return {
                "categorie": classification["categorie"],
                "intention": request,
                "priorite": classification["priorite"],
                "reponse": clean_content,
                "source": "; ".join(passage.source for passage in passages[:5]),
                "escalade": bool(classification.get("escalade", False) or not passages),
                "information_manquante": (
                    "Aucune."
                    if self.local.is_identity_request(request)
                    or request.strip().lower() in {"salut", "bonjour", "hello"}
                    else "Vérifier les sources citées et demander une précision si nécessaire."
                ),
            }

        try:
            result = json.loads(clean_content)
        except json.JSONDecodeError as error:
            raise RuntimeError(f"Coarena n'a pas retourné un JSON valide : {clean_content}") from error

        required = {"categorie", "intention", "priorite", "reponse", "source"}
        if set(result) != required:
            raise RuntimeError("Le JSON Coarena ne contient pas exactement les cinq clés requises.")
        return clean_content
