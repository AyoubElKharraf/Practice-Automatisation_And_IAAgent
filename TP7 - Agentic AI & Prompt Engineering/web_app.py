"""Interface web locale de l'Assistant pédagogique — Master IA."""

from __future__ import annotations

import argparse
import base64
import io
import json
import sys
import zipfile
import xml.etree.ElementTree as ET
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
VENV_LIB = ROOT.parent / "TP6 - Agentic AI" / "venv" / "Lib" / "site-packages"
if VENV_LIB.exists() and str(VENV_LIB) not in sys.path:
    sys.path.insert(0, str(VENV_LIB))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent_local import LocalAgent
from coarena_agent import CoarenaAgent
from env_loader import load_dotenv
from groq_agent import GroqAgent


def extract_text_from_file(name: str, file_bytes: bytes) -> str:
    """Extrait le texte de n'importe quel format de fichier (.pdf, .docx, .txt, .md, .csv, .json, etc.)."""
    extension = Path(name).suffix.lower()

    # 1. Format PDF
    if extension == ".pdf":
        try:
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            pages = []
            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                if text.strip():
                    pages.append(f"## Page {i + 1}\n{text.strip()}")
            return "\n\n".join(pages)
        except Exception as e:
            raise ValueError(f"Erreur d'extraction PDF ({name}) : {e}")

    # 2. Format Word DOCX (utilisant zipfile + XML natif, sans dépendance externe bloquante)
    if extension in {".docx", ".doc"}:
        try:
            with zipfile.ZipFile(io.BytesIO(file_bytes)) as z:
                xml_content = z.read("word/document.xml")
                tree = ET.fromstring(xml_content)
                paragraphs = []
                for p in tree.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"):
                    text = "".join(
                        t.text for t in p.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t") if t.text
                    ).strip()
                    if text:
                        paragraphs.append(text)
                return "\n\n".join(paragraphs)
        except Exception as e:
            raise ValueError(f"Erreur d'extraction DOCX ({name}) : {e}")

    # 3. Formats textes (.md, .txt, .json, .csv, .html, .py, code source, etc.)
    for enc in ("utf-8", "latin-1", "cp1252", "utf-16"):
        try:
            return file_bytes.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue

    # 4. Fallback binaire textuel
    return file_bytes.decode("utf-8", errors="replace")
EXAMPLES = [
    "Quels thèmes sont abordés dans le module ?",
    "Explique-moi ce qu'est un agent IA.",
    "Quel est le numéro de salle ?",
    "La séance de démonstration est-elle maintenue ?",
    "Je n'arrive pas à accéder au support et je ne sais pas si la séance est maintenue.",
    "Quelle est la date de l'examen final ?",
    "Présentez-vous.",
]


def _page() -> str:
    examples = json.dumps(EXAMPLES, ensure_ascii=False)
    return """<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Assistant pédagogique — Master IA</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #ffffff;
      --text: #0d0d0d;
      --muted: #676767;
      --line: #e5e5e5;
      --pill-bg: #f4f4f4;
      --pill-hover: #ececec;
      --primary-blue: #10a37f; /* Teinte moderne ou bleu */
      --btn-blue: #0f62fe;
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
    /* Top bar */
    .top-nav {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 14px 28px;
      font-size: 14px;
      color: var(--muted);
      border-bottom: 1px solid #f0f0f0;
    }
    .top-nav-left {
      display: flex;
      align-items: center;
      gap: 12px;
      font-weight: 600;
      color: var(--text);
    }
    .top-nav-right {
      display: flex;
      align-items: center;
      gap: 16px;
    }
    .badge-engine {
      display: flex;
      align-items: center;
      gap: 6px;
      background: #f0fdf4;
      color: #15803d;
      border: 1px solid #bbf7d0;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 500;
    }
    .badge-engine select {
      border: 0;
      background: transparent;
      color: inherit;
      font: inherit;
      font-weight: 600;
      cursor: pointer;
      outline: none;
    }

    /* Main container */
    main {
      flex: 1;
      max-width: 840px;
      width: 100%;
      margin: 0 auto;
      padding: 20px 20px 40px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }

    /* Messages container */
    .chat-container {
      flex: 1;
      overflow-y: auto;
      padding: 20px 0;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }

    /* Hero welcome */
    .hero {
      text-align: center;
      margin: 40px 0 24px;
    }
    .hero h1 {
      font-size: clamp(26px, 4.5vw, 36px);
      font-weight: 600;
      margin: 0 0 10px;
      color: #171717;
      letter-spacing: -0.02em;
    }
    .hero p {
      color: var(--muted);
      font-size: 15px;
      margin: 0;
    }

    /* Pill bar like image */
    .prompt-bar-wrapper {
      position: relative;
      margin-top: auto;
      padding-top: 16px;
    }
    .prompt-bar {
      display: flex;
      align-items: center;
      gap: 10px;
      background: #f4f4f4;
      border: 1px solid #e0e0e0;
      border-radius: 9999px;
      padding: 8px 14px 8px 16px;
      box-shadow: 0 2px 12px rgba(0,0,0,0.04);
      transition: box-shadow 0.2s, border-color 0.2s, background 0.2s;
    }
    .prompt-bar:focus-within {
      background: #ffffff;
      border-color: #bbbbbb;
      box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    }
    .btn-attach {
      background: none;
      border: none;
      font-size: 20px;
      color: #555;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      width: 32px;
      height: 32px;
      border-radius: 50%;
      transition: background 0.15s;
      flex-shrink: 0;
    }
    .btn-attach:hover {
      background: #e5e5e5;
      color: #111;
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
    .prompt-input::placeholder {
      color: #8e8e8e;
    }
    .actions-right {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .action-tag {
      display: flex;
      align-items: center;
      gap: 5px;
      font-size: 13.5px;
      color: #4b5563;
      padding: 6px 11px;
      border-radius: 999px;
      background: #ffffff;
      border: 1px solid #e5e7eb;
      cursor: pointer;
      user-select: none;
    }
    .btn-submit {
      width: 38px;
      height: 38px;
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
      background: #d1d5db;
      cursor: wait;
      transform: none;
    }

    /* Upload pill indicator */
    .file-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: #eef2ff;
      border: 1px solid #c7d2fe;
      color: #3730a3;
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 13px;
      margin-bottom: 12px;
    }
    .file-pill button {
      background: none;
      border: none;
      color: inherit;
      cursor: pointer;
      font-weight: bold;
    }

    /* Quick action chips below bar (like image) */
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
      padding: 8px 12px;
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
      color: #666;
      width: 20px;
      text-align: center;
    }

    /* Message bubbles */
    .message {
      padding: 16px 20px;
      border-radius: 18px;
      max-width: 90%;
      line-height: 1.6;
      font-size: 15px;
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
      box-shadow: 0 2px 8px rgba(0,0,0,0.03);
      border-bottom-left-radius: 4px;
    }
    .meta-box {
      margin-top: 10px;
      padding: 10px 14px;
      background: #f9fafb;
      border-left: 3px solid #0f62fe;
      border-radius: 6px;
      font-size: 13px;
      color: #4b5563;
    }
    .meta-box strong { color: #111827; }
  </style>
</head>
<body>

  <!-- Top bar -->
  <header class="top-nav">
    <div class="top-nav-left">
      <span>Assistant pédagogique — Master IA</span>
    </div>
    <div class="top-nav-right">
      <div class="badge-engine">
        <span>Moteur :</span>
        <select id="backend">
          <option value="coarena">Coarena (Gratuit)</option>
          <option value="local">Local (sans API)</option>
          <option value="groq">Groq</option>
        </select>
      </div>
      <select id="format" style="border: 1px solid #e0e0e0; background: #fff; padding: 4px 8px; border-radius: 6px; font-size: 12px; outline: none; cursor: pointer;">
        <option value="normal">Réponse pédagogique</option>
        <option value="json">JSON structuré</option>
      </select>
    </div>
  </header>

  <main>
    <!-- Zone de conversation -->
    <div id="messages" class="chat-container">
      <div id="empty" class="hero">
        <h1>Assistant pédagogique — Master IA</h1>
        <p>Recherche documentaire, classification et assistance personnalisée pour vos cours et TPs.</p>
      </div>
    </div>

    <!-- Barre d'entrée style ChatGPT -->
    <div class="prompt-bar-wrapper">
      <div id="uploaded-pill-container"></div>

      <!-- Input file caché -->
      <input id="file" type="file" style="display:none;" accept=".pdf,.docx,.doc,.md,.txt,.json,.csv,.rtf,text/*,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document">

      <form id="form" class="prompt-bar" onsubmit="handleSend(event)">
        <!-- Bouton + pour fichiers -->
        <button type="button" class="btn-attach" title="Ajouter un document (.pdf, .docx, .txt, etc.)" onclick="document.querySelector('#file').click()">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
        </button>

        <!-- Champ texte -->
        <input id="question" class="prompt-input" autocomplete="off" placeholder="Demander à l’assistant pédagogique…" required />

        <!-- Actions droite -->
        <div class="actions-right">
          <div class="action-tag" title="Analyse documentaire">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
            <span>RAG</span>
          </div>

          <!-- Bouton envoyer bleu -->
          <button id="send-btn" class="btn-submit" type="submit" title="Envoyer">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="19" x2="12" y2="5"></line><polyline points="5 12 12 5 19 12"></polyline></svg>
          </button>
        </div>
      </form>

      <!-- Liste de suggestions style image -->
      <div id="suggestions-box" class="suggestions">
        <div class="suggestion-item" onclick="setQuery('Quels thèmes sont abordés dans le module ?')">
          <span class="suggestion-icon">📚</span>
          <span>Quels thèmes sont abordés dans le module ?</span>
        </div>
        <div class="suggestion-item" onclick="setQuery('extraire l\'objectif de fichier')">
          <span class="suggestion-icon">🎯</span>
          <span>Extraire l’objectif du document importé</span>
        </div>
        <div class="suggestion-item" onclick="setQuery('Explique-moi ce qu\'est un agent IA.')">
          <span class="suggestion-icon">🤖</span>
          <span>Explique-moi ce qu’est un agent IA</span>
        </div>
        <div class="suggestion-item" onclick="setQuery('La séance de démonstration est-elle maintenue ?')">
          <span class="suggestion-icon">📅</span>
          <span>La séance de démonstration est-elle maintenue ?</span>
        </div>
      </div>
    </div>
  </main>

  <script>
    const messages = document.querySelector('#messages');
    const empty = document.querySelector('#empty');
    const question = document.querySelector('#question');
    const form = document.querySelector('#form');
    const sendBtn = document.querySelector('#send-btn');
    const file = document.querySelector('#file');
    const pillContainer = document.querySelector('#uploaded-pill-container');
    const suggestionsBox = document.querySelector('#suggestions-box');

    function setQuery(text) {
      question.value = text;
      question.focus();
    }

    file.onchange = async () => {
      const selected = file.files[0];
      if (!selected) return;
      if (selected.size > 30 * 1024 * 1024) {
        alert('Fichier trop volumineux (maximum : 30 Mo).');
        file.value = ''; return;
      }
      pillContainer.innerHTML = `<div class="file-pill"><span>⏳ Analyse de ${selected.name}...</span></div>`;
      try {
        const reader = new FileReader();
        const base64Data = await new Promise((resolve, reject) => {
          reader.onload = () => resolve(reader.result.split(',')[1]);
          reader.onerror = reject;
          reader.readAsDataURL(selected);
        });
        const response = await fetch('/api/upload', {
          method:'POST', headers:{'Content-Type':'application/json'},
          body:JSON.stringify({name:selected.name, data:base64Data})
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'Import impossible');
        pillContainer.innerHTML = `<div class="file-pill">
          <span>📄 ${data.name} (${data.sections} section(s) indexée(s))</span>
          <button type="button" onclick="pillContainer.innerHTML=''; file.value='';" title="Retirer">×</button>
        </div>`;
      } catch (error) {
        pillContainer.innerHTML = `<div class="file-pill" style="background:#fee2e2; border-color:#fca5a5; color:#991b1b;">
          <span>Erreur : ${error.message}</span>
        </div>`;
      }
    };

    function addMessage(text, kind, meta = null) {
      if (empty) empty.style.display = 'none';
      if (suggestionsBox) suggestionsBox.style.display = 'none';
      const item = document.createElement('div');
      item.className = `message ${kind}`;
      item.textContent = text;
      if (meta) {
        const metaDiv = document.createElement('div');
        metaDiv.className = 'meta-box';
        metaDiv.innerHTML = `<strong>Catégorie :</strong> ${meta.category} &nbsp;•&nbsp; 
          <strong>Source :</strong> ${meta.source || 'Aucune source documentaire'} &nbsp;•&nbsp; 
          <strong>Escalade :</strong> ${meta.escalation ? 'Oui' : 'Non'}`;
        item.appendChild(metaDiv);
      }
      messages.appendChild(item);
      messages.scrollTop = messages.scrollHeight;
    }

    async function handleSend(event) {
      event.preventDefault();
      const text = question.value.trim();
      if (!text) return;
      addMessage(text, 'user');
      question.value = '';
      sendBtn.disabled = true;

      try {
        const response = await fetch('/api/respond', {
          method:'POST', headers:{'Content-Type':'application/json'},
          body:JSON.stringify({
            question: text,
            backend: document.querySelector('#backend').value,
            json_output: document.querySelector('#format').value === 'json'
          })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'Erreur du serveur');
        addMessage(data.display, 'assistant', {
          category: data.category,
          source: data.source,
          escalation: data.escalation
        });
      } catch (error) {
        addMessage(`Erreur : ${error.message}`, 'assistant');
      } finally {
        sendBtn.disabled = false;
        question.focus();
      }
    }
  </script>
</body>
</html>"""


class AgentHandler(BaseHTTPRequestHandler):
    agent_local: LocalAgent
    agent_groq: GroqAgent | None
    agent_coarena: CoarenaAgent | None

    def _send(self, status: HTTPStatus, body: str, content_type: str) -> None:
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
            self._send(HTTPStatus.NOT_FOUND, "Page introuvable", "text/plain")

    def do_POST(self) -> None:
        route = urlparse(self.path).path
        if route == "/api/upload":
            self._upload()
            return
        if route != "/api/respond":
            self._send(HTTPStatus.NOT_FOUND, "Route introuvable", "text/plain")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            question = str(data.get("question", "")).strip()
            backend = data.get("backend", "local")
            json_output = bool(data.get("json_output", False))
            if not question:
                raise ValueError("La question ne peut pas être vide.")
            if backend == "coarena":
                if self.agent_coarena is None:
                    raise RuntimeError(
                        "Le backend Coarena n’est pas configuré. "
                        "Vérifiez COARENA_API_KEY dans votre fichier .env."
                    )
                result = self.agent_coarena.respond(question, json_output=json_output)
            elif backend == "groq":
                if self.agent_groq is None:
                    raise RuntimeError(
                        "Le backend Groq n’est pas activé. "
                        "Relancez l’interface avec : python web_app.py --groq --port 8765"
                    )
                result = self.agent_groq.respond(question, json_output=json_output)
            else:
                result = self.agent_local.respond(question, json_output=json_output)
            if isinstance(result, str):
                display = result
                category = "JSON"
                source = ""
                escalation = False
            else:
                display = result["reponse"]
                category = str(result["categorie"])
                source = result.get("source", "")
                escalation = result.get("escalade", False)
            self._send(HTTPStatus.OK, json.dumps({
                "display": display,
                "category": category,
                "source": source,
                "escalation": escalation,
            }, ensure_ascii=False), "application/json")
        except Exception as error:
            self._send(HTTPStatus.BAD_REQUEST, json.dumps({"error": str(error)}, ensure_ascii=False), "application/json")

    def _upload(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 30 * 1024 * 1024:
                raise ValueError("Le fichier dépasse la limite de 30 Mo.")
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            name = Path(str(payload.get("name", ""))).name
            raw_b64 = payload.get("data")
            raw_text = payload.get("content")

            if not name:
                raise ValueError("Le nom du fichier est absent.")

            text_content = ""
            if raw_b64:
                file_bytes = base64.b64decode(raw_b64)
                text_content = extract_text_from_file(name, file_bytes)
            elif raw_text:
                text_content = str(raw_text)

            if not text_content or not text_content.strip():
                raise ValueError(f"Aucun texte extractible trouvé dans {name}.")

            # Formatage avec en-tête de document
            doc_body = f"# Document : {name}\n\n{text_content.strip()}"

            self.agent_local.store.add_text(name, doc_body)
            if self.agent_coarena is not None:
                self.agent_coarena.local.store.add_text(name, doc_body)
            if self.agent_groq is not None:
                self.agent_groq.local.store.add_text(name, doc_body)

            sections = len(self.agent_local.store._documents[-1][2])
            self._send(HTTPStatus.OK, json.dumps({
                "name": name, "sections": sections,
            }, ensure_ascii=False), "application/json")
        except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as error:
            self._send(HTTPStatus.BAD_REQUEST, json.dumps({"error": str(error)}, ensure_ascii=False), "application/json")

    def log_message(self, format: str, *args: object) -> None:
        return


def run() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Interface web de l'Assistant pédagogique")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--local", action="store_true", help="Utiliser le moteur local")
    parser.add_argument("--coarena", action="store_true", help="Activer le backend Coarena")
    parser.add_argument("--groq", action="store_true", help="Activer le backend Groq")
    args = parser.parse_args()
    AgentHandler.agent_local = LocalAgent(ROOT / "knowledge_base")
    try:
        AgentHandler.agent_coarena = CoarenaAgent(ROOT / "knowledge_base")
    except Exception:
        AgentHandler.agent_coarena = None
    AgentHandler.agent_groq = GroqAgent(ROOT / "knowledge_base") if args.groq else None
    try:
        server = ThreadingHTTPServer((args.host, args.port), AgentHandler)
    except PermissionError:
        print(
            f"Le port {args.port} est déjà utilisé ou interdit. "
            f"Essayez : python web_app.py --local --port 8765"
        )
        return
    except OSError as error:
        print(f"Impossible d'ouvrir le port {args.port} : {error}")
        return
    print(f"Interface disponible sur http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run()
