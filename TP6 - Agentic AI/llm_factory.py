"""
Module d'initialisation du LLM pour le TP6.
Supporte automatiquement :
1. Coarena (clé fournie avec base_url https://coarena.ai/api/v1) ou OpenAI avec base_url personnalisable.
2. OpenAI standard.
3. Groq (gratuit).
"""

import os
import sys
from pathlib import Path

# Assure un affichage correct des caractères UTF-8 sous Windows PowerShell
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).with_name(".env"), override=True)

def get_llm(temperature: float = 0.2):
    coarena_api_key = os.getenv("COARENA_API_KEY")
    openai_api_key = os.getenv("OPENAI_API_KEY")
    groq_api_key = os.getenv("GROQ_API_KEY")

    # 1. Coarena ou OpenAI (priorité à Coarena si configuré)
    if coarena_api_key and coarena_api_key.strip():
        from langchain_openai import ChatOpenAI
        base_url = os.getenv("COARENA_BASE_URL", "https://coarena.ai/api/v1")
        model = os.getenv("COARENA_MODEL", "gpt-6-luna")
        return ChatOpenAI(
            model=model,
            temperature=temperature,
            max_tokens=int(os.getenv("COARENA_MAX_TOKENS", "512")),
            api_key=coarena_api_key,
            base_url=base_url,
            max_retries=6,
            request_timeout=60,
        )

    if openai_api_key and openai_api_key.strip():
        from langchain_openai import ChatOpenAI
        base_url = os.getenv("OPENAI_BASE_URL")
        model = os.getenv("OPENAI_MODEL", "gpt-6-luna" if (base_url and "coarena" in base_url) else "gpt-4o-mini")
        kwargs = {
            "model": model,
            "temperature": temperature,
            "max_tokens": 512,
            "api_key": openai_api_key
        }
        if base_url:
            kwargs["base_url"] = base_url
        return ChatOpenAI(**kwargs)

    # 2. Groq si disponible
    if groq_api_key and groq_api_key.strip():
        from langchain_groq import ChatGroq
        return ChatGroq(
            model_name=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
            temperature=temperature,
            max_tokens=int(os.getenv("GROQ_MAX_TOKENS", "512")),
            api_key=groq_api_key
        )

    raise ValueError(
        "Aucune clé API trouvée. Veuillez renseigner COARENA_API_KEY, OPENAI_API_KEY "
        "ou GROQ_API_KEY dans votre fichier TP6 - Agentic AI/.env"
    )

