"""
Partie 2 : Configuration du LLM
Questions 5, 6, 7 :
- Instancier ChatOpenAI
- Comparer l'impact de la température (0.0 / 0.2 vs 1.0)
- Poser une question test ("Écris une phrase motivante pour moi")
"""

import os
import time
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from llm_factory import get_llm
from partie5_6_agent import format_agent_output

load_dotenv()

def invoke_with_retry(llm, prompt_text: str, max_retries: int = 5):
    for attempt in range(max_retries):
        try:
            return llm.invoke([HumanMessage(content=prompt_text)])
        except Exception as error:
            lowered = str(error).lower()
            if ("429" in lowered or "rate" in lowered or "limit" in lowered) and attempt < max_retries - 1:
                wait_s = 2.0 * (attempt + 1)
                time.sleep(wait_s)
                continue
            raise

def run_partie2():
    print("=" * 60)
    print("Partie 2 : Configuration et test du LLM")
    print("=" * 60)

    # 5. Instanciation du LLM avec température = 0.2
    llm_low_temp = get_llm(temperature=0.2)

    # Question test (Question 7)
    prompt = "Écris une phrase motivante pour moi"
    print(f"\nPrompt test : '{prompt}'")

    print("\n--- Test avec température = 0.2 (Précis, stable) ---")
    response_low = invoke_with_retry(llm_low_temp, prompt)
    print(f"Réponse : {format_agent_output(response_low.content)}")

    time.sleep(1.0)

    # Question 6 : Essayer de changer la température et comparer
    print("\n--- Test avec température = 1.0 (Plus créatif, varié) ---")
    llm_high_temp = get_llm(temperature=1.0)
    response_high = invoke_with_retry(llm_high_temp, prompt)
    print(f"Réponse : {format_agent_output(response_high.content)}")

if __name__ == "__main__":
    run_partie2()

