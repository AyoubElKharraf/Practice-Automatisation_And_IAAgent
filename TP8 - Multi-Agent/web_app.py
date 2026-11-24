"""
Interface web moderne et interactive pour le TP 8 — Multi-Agent
Agent intelligent multi-outils avec raisonnement et prise de décision autonome.
Design épuré style ChatGPT / Coarena avec visualisation des étapes de raisonnement et outils appelés.
"""

from __future__ import annotations

import argparse
import json
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent import MultiToolAgent
from env_loader import load_dotenv

load_dotenv(ROOT / ".env")

EXAMPLES = [
    "Combien d’heures comporte le cours AI Agentic ?",
    "Quel est le volume horaire total des trois cours ?",
    "Existe-t-il des conflits dans l’emploi du temps du lundi ?",
    "Génère un rapport global présentant le volume horaire des cours et les éventuels conflits.",
    "Combien d'heures comporte le cours Deep Learning ?",
    "Existe-t-il des conflits le mardi ?"
]


def _page() -> str:
    examples = json.dumps(EXAMPLES, ensure_ascii=False)
    return r"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>TP 8 • Agent Intelligent Multi-Outils — Master IA</title>
  <style>
    :root {
      --bg: #ffffff;
      --text: #0d0d0d;
      --muted: #676767;
      --line: #e5e5e5;
      --pill-bg: #f4f4f4;
      --primary-blue: #0f62fe;
      --panel: #fcfcfd;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      color: var(--text);
      background: var(--bg);
      font: 16px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }
    header.top-nav {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 14px 28px;
      font-size: 14px;
      border-bottom: 1px solid var(--line);
      background: #fff;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 700;
      color: #111;
    }
    .brand span.tag {
      background: #eff6ff;
      color: #1d4ed8;
      border: 1px solid #dbeafe;
      font-size: 11px;
      padding: 2px 8px;
      border-radius: 999px;
      font-weight: 600;
    }
    .engine-badge {
      display: flex;
      align-items: center;
      gap: 8px;
      background: #f0fdf4;
      color: #15803d;
      border: 1px solid #bbf7d0;
      padding: 4px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 500;
    }
    .engine-badge select {
      border: 0;
      background: transparent;
      color: inherit;
      font: inherit;
      font-weight: 600;
      outline: none;
      cursor: pointer;
    }

    main {
      flex: 1;
      max-width: 880px;
      width: 100%;
      margin: 0 auto;
      padding: 24px 20px 40px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .chat-container {
      flex: 1;
      overflow-y: auto;
      padding: 10px 0 30px;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }
    .hero {
      text-align: center;
      margin: 40px 0 20px;
    }
    .hero h1 {
      font-size: clamp(26px, 4vw, 36px);
      font-weight: 700;
      margin: 0 0 10px;
      color: #171717;
      letter-spacing: -0.02em;
    }
    .hero p {
      color: var(--muted);
      font-size: 15px;
      margin: 0 auto;
      max-width: 620px;
    }

    /* Message card */
    .message {
      padding: 18px 22px;
      border-radius: 20px;
      max-width: 92%;
      line-height: 1.6;
      font-size: 15.5px;
      white-space: pre-wrap;
      word-break: break-word;
    }
    .message.user {
      align-self: flex-end;
      background: #f4f4f4;
      color: #111;
      border-bottom-right-radius: 4px;
    }
    .message.assistant {
      align-self: flex-start;
      background: #ffffff;
      border: 1px solid #e5e7eb;
      box-shadow: 0 3px 12px rgba(0,0,0,0.04);
      border-bottom-left-radius: 4px;
    }
    pre {
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 12px;
      padding: 14px 16px;
      font: 13px/1.55 "Cascadia Code", Consolas, monospace;
      overflow-x: auto;
      color: #0f172a;
    }

    /* Trace d'exécution des outils */
    .steps-trace {
      margin-top: 14px;
      border-top: 1px solid #f1f5f9;
      padding-top: 12px;
      font-size: 13px;
    }
    .steps-title {
      font-weight: 700;
      color: #475569;
      margin-bottom: 8px;
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .step-item {
      display: flex;
      align-items: flex-start;
      gap: 8px;
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      padding: 8px 12px;
      margin-bottom: 6px;
      font-family: ui-monospace, monospace;
    }
    .step-badge {
      background: #0f62fe;
      color: white;
      font-size: 11px;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 4px;
      flex-shrink: 0;
    }

    /* Prompt bar */
    .prompt-bar-wrapper {
      position: relative;
      margin-top: auto;
      padding-top: 14px;
    }
    .prompt-bar {
      display: flex;
      align-items: center;
      gap: 12px;
      background: #f4f4f4;
      border: 1px solid #e0e0e0;
      border-radius: 9999px;
      padding: 8px 14px 8px 18px;
      box-shadow: 0 2px 10px rgba(0,0,0,0.03);
      transition: all 0.2s;
    }
    .prompt-bar:focus-within {
      background: #ffffff;
      border-color: #aaa;
      box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    }
    .prompt-input {
      flex: 1;
      border: none;
      outline: none;
      background: transparent;
      font-size: 16px;
      color: #111;
      min-width: 0;
    }
    .prompt-input::placeholder { color: #888; }

    .btn-submit {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      border: none;
      background: #0f62fe;
      color: white;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: transform 0.15s, background 0.15s;
      flex-shrink: 0;
    }
    .btn-submit:hover {
      background: #0043ce;
      transform: scale(1.05);
    }
    .btn-submit:disabled {
      background: #cbd5e1;
      cursor: wait;
      transform: none;
    }

    /* Suggestions */
    .suggestions {
      display: flex;
      flex-direction: column;
      gap: 6px;
      margin-top: 18px;
    }
    .suggestion-item {
      display: flex;
      align-items: center;
      gap: 12px;
      color: #444;
      font-size: 14px;
      padding: 9px 14px;
      border-radius: 10px;
      cursor: pointer;
      transition: background 0.15s;
    }
    .suggestion-item:hover {
      background: #f5f5f5;
      color: #000;
    }
    .suggestion-icon {
      font-size: 16px;
      width: 20px;
      text-align: center;
    }
  </style>
</head>
<body>

  <header class="top-nav">
    <div class="brand">
      <span>Agent Intelligent Multi-Outils</span>
      <span class="tag">TP 8 • Master IA</span>
    </div>
    <div class="engine-badge">
      <span>Mode :</span>
      <select id="mode">
        <option value="auto">Coarena + Raisonnement Autonome</option>
        <option value="expert">Déterministe & Expert</option>
      </select>
    </div>
  </header>

  <main>
    <div id="messages" class="chat-container">
      <div id="empty" class="hero">
        <h1>Conception d’un agent intelligent multi-outils</h1>
        <p>Analyse des cours de Master, calculs des volumes horaires, détection des conflits dans l'emploi du temps et génération de rapports synthétiques.</p>
      </div>
    </div>

    <div class="prompt-bar-wrapper">
      <form id="form" class="prompt-bar" onsubmit="handleSend(event)">
        <input id="question" class="prompt-input" autocomplete="off" placeholder="Posez une question sur les cours, l'emploi du temps ou demandez un rapport..." required />

        <button id="send-btn" class="btn-submit" type="submit" title="Envoyer">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="19" x2="12" y2="5"></line><polyline points="5 12 12 5 19 12"></polyline></svg>
        </button>
      </form>

      <div id="suggestions-box" class="suggestions">
        <div class="suggestion-item" onclick="setQuery('Combien d’heures comporte le cours AI Agentic ?')">
          <span class="suggestion-icon">⏱️</span>
          <span>Combien d’heures comporte le cours AI Agentic ?</span>
        </div>
        <div class="suggestion-item" onclick="setQuery('Quel est le volume horaire total des trois cours ?')">
          <span class="suggestion-icon">📊</span>
          <span>Quel est le volume horaire total des trois cours ?</span>
        </div>
        <div class="suggestion-item" onclick="setQuery('Existe-t-il des conflits dans l’emploi du temps du lundi ?')">
          <span class="suggestion-icon">⚠️</span>
          <span>Existe-t-il des conflits dans l’emploi du temps du lundi ?</span>
        </div>
        <div class="suggestion-item" onclick="setQuery('Génère un rapport global présentant le volume horaire des cours et les éventuels conflits.')">
          <span class="suggestion-icon">📑</span>
          <span>Génère un rapport global présentant le volume horaire des cours et les éventuels conflits.</span>
        </div>
      </div>
    </div>
  </main>

  <script>
    const messages = document.querySelector('#messages');
    const empty = document.querySelector('#empty');
    const question = document.querySelector('#question');
    const sendBtn = document.querySelector('#send-btn');
    const suggestionsBox = document.querySelector('#suggestions-box');

    function setQuery(text) {
      question.value = text;
      question.focus();
    }

    function addMessage(text, kind, steps = []) {
      if (empty) empty.style.display = 'none';
      if (suggestionsBox) suggestionsBox.style.display = 'none';
      const item = document.createElement('div');
      item.className = `message ${kind}`;

      // Rendu propre Markdown / text
      item.innerHTML = formatText(text);

      // Affichage visuel des outils appelés par l'agent
      if (steps && steps.length > 0) {
        const trace = document.createElement('div');
        trace.className = 'steps-trace';
        trace.innerHTML = `<div class="steps-title">🛠️ Outils exécutés par l'agent (${steps.length}) :</div>`;
        steps.forEach(s => {
          const stepDiv = document.createElement('div');
          stepDiv.className = 'step-item';
          const args = JSON.stringify(s.args || {});
          stepDiv.innerHTML = `<span class="step-badge">${s.tool}</span> <span>${args}</span>`;
          trace.appendChild(stepDiv);
        });
        item.appendChild(trace);
      }

      messages.appendChild(item);
      messages.scrollTop = messages.scrollHeight;
    }

    function formatText(txt) {
      return txt
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/```text\n([\s\S]*?)\n```/g, '<pre>$1</pre>')
        .replace(/```([\s\S]*?)```/g, '<pre>$1</pre>')
        .replace(/\n/g, '<br>');
    }

    async function handleSend(e) {
      e.preventDefault();
      const text = question.value.trim();
      if (!text) return;
      addMessage(text, 'user');
      question.value = '';
      sendBtn.disabled = true;

      try {
        const resp = await fetch('/api/chat', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({
            question: text,
            mode: document.querySelector('#mode').value
          })
        });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.error || 'Erreur serveur');
        addMessage(data.final_answer, 'assistant', data.intermediate_steps);
      } catch (err) {
        addMessage(`Erreur : ${err.message}`, 'assistant');
      } finally {
        sendBtn.disabled = false;
        question.focus();
      }
    }
  </script>
</body>
</html>"""


class TP8WebHandler(BaseHTTPRequestHandler):
    agent_auto = MultiToolAgent(use_llm=True)
    agent_expert = MultiToolAgent(use_llm=False)

    def _send(self, status: HTTPStatus, body: str, content_type: str = "application/json") -> None:
        encoded = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self) -> None:
        if urlparse(self.path).path == "/":
            self._send(HTTPStatus.OK, _page(), "text/html")
        else:
            self._send(HTTPStatus.NOT_FOUND, "Not found", "text/plain")

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/chat":
            self._send(HTTPStatus.NOT_FOUND, json.dumps({"error": "Route introuvable"}))
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            q = str(data.get("question", "")).strip()
            mode = str(data.get("mode", "auto"))

            if not q:
                raise ValueError("La question ne peut pas être vide.")

            agent = self.agent_expert if mode == "expert" else self.agent_auto
            result = agent.run(q)

            self._send(HTTPStatus.OK, json.dumps(result, ensure_ascii=False))
        except Exception as e:
            self._send(HTTPStatus.BAD_REQUEST, json.dumps({"error": str(e)}, ensure_ascii=False))

    def log_message(self, format: str, *args: object) -> None:
        return


def run_server(port: int = 8767, host: str = "127.0.0.1") -> None:
    server = ThreadingHTTPServer((host, port), TP8WebHandler)
    print(f"Interface web TP 8 disponible sur http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur web TP8.")
    finally:
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Serveur web TP 8")
    parser.add_argument("--port", type=int, default=8767)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    run_server(port=args.port, host=args.host)
