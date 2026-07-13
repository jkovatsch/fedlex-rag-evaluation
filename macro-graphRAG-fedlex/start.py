"""
ansV Fedlex – Start Script
===========================
Startet Backend + Frontend und öffnet den Browser.
Einfach auf ▶ Play drücken in VS Code.
"""

import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND_PORT = 8000
FRONTEND_PORT = 5173


def ensure_python_deps():
    print("📦 Python-Dependencies prüfen...")
    req = ROOT / "requirements.txt"
    if req.exists():
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", "-r", str(req)],
        )
    else:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q",
             "fastapi", "uvicorn", "requests", "google-genai", "python-dotenv", "pydantic"],
        )


def ensure_node_deps():
    frontend = ROOT / "src" / "frontend"
    if not (frontend / "node_modules").exists():
        print("📦 npm install (erstmalig)...")
        subprocess.check_call(["npm", "install"], cwd=frontend)


def start_backend():
    print(f"🚀 Backend starten (port {BACKEND_PORT})...")
    return subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "src.backend.main:app", "--reload", "--port", str(BACKEND_PORT)],
        cwd=ROOT,
    )


def start_frontend():
    print(f"🚀 Frontend starten (port {FRONTEND_PORT})...")
    return subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=ROOT / "src" / "frontend",
    )


def main():
    ensure_python_deps()
    ensure_node_deps()

    backend = start_backend()
    frontend = start_frontend()

    time.sleep(3)
    print(f"\n✅ Alles läuft!")
    print(f"   Frontend:  http://localhost:{FRONTEND_PORT}")
    print(f"   API Docs:  http://localhost:{BACKEND_PORT}/docs")
    print(f"\n   Ctrl+C zum Beenden\n")

    webbrowser.open(f"http://localhost:{FRONTEND_PORT}")

    try:
        backend.wait()
    except KeyboardInterrupt:
        print("\n🛑 Beende...")
        backend.terminate()
        frontend.terminate()
        backend.wait()
        frontend.wait()
        print("Bye!")


if __name__ == "__main__":
    main()
