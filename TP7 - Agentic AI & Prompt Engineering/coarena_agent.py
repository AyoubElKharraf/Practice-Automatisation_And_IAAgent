"""Adaptateur Coarena (OpenAI compatible) pour l'Assistant pédagogique."""

from __future__ import annotations

import json
import os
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
        self.system_prompt = (
            Path(__file__).parent / "prompts" / "prompt_systeme.md"
        ).read_text(encoding="utf-8")

    def respond(self, request: str, json_output: bool = False) -> dict[str, Any] | str:
        classification, passages = self.local.retrieve(request)
        context = "\n\n".join(
            f"[{passage.source}]\n{passage.text}" for passage in passages[:5]
        )
        context = context or (
            "Aucun passage pertinent. Tu dois indiquer que l'information est "
            "absente et ne rien inventer."
        )
        output_instruction = (
            "Retourne uniquement un objet JSON valide avec exactement les clés "
            "categorie, intention, priorite, reponse et source."
            if json_output
            else "Réponds avec les rubriques Réponse directe, Explication / étapes, "
            "Source documentaire et Information manquante / suite."
        )
        payload = json.dumps({
            "model": self.model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {
                    "role": "user",
                    "content": (
                        f"Question étudiante : {request}\n\n"
                        f"Passages récupérés et validés :\n{context}\n\n"
                        f"{output_instruction}"
                    ),
                },
            ],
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
        try:
            with urllib.request.urlopen(request_data, timeout=60) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            detail = ""
            try:
                error_body = json.loads(error.read().decode("utf-8"))
                detail = error_body.get("error", {}).get("message", "")
            except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
                pass
            suffix = f" Détail Coarena : {detail}" if detail else ""
            raise RuntimeError(
                f"Coarena a refusé la requête ({error.code}).{suffix}"
            ) from error
        except urllib.error.URLError as error:
            raise RuntimeError(f"Impossible de joindre Coarena : {error.reason}") from error
        except TimeoutError as error:
            raise RuntimeError("Coarena n'a pas répondu dans le délai imparti.") from error

        try:
            choice = body["choices"][0]["message"]
            content = choice.get("content") or ""
        except (KeyError, IndexError, TypeError) as error:
            raise RuntimeError("Réponse Coarena invalide : contenu absent.") from error

        # Nettoyage si le modèle renvoie du markdown json
        clean_content = content.strip()
        if clean_content.startswith("```json"):
            clean_content = clean_content[7:]
        if clean_content.startswith("```"):
            clean_content = clean_content[3:]
        if clean_content.endswith("```"):
            clean_content = clean_content[:-3]
        clean_content = clean_content.strip()

        if not json_output:
            return {
                "categorie": classification["categorie"],
                "intention": request,
                "priorite": classification["priorite"],
                "reponse": clean_content or content,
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
