"""
ansV Fedlex – Stop Script
==========================
Beendet Backend (uvicorn) und Frontend (vite) Prozesse.
Einfach auf ▶ Play drücken in VS Code.
"""

import subprocess
import sys


def kill(name, pattern):
    result = subprocess.run(
        ["pkill", "-f", pattern],
        capture_output=True,
    )
    if result.returncode == 0:
        print(f"🛑 {name} beendet")
    else:
        print(f"⚪ {name} lief nicht")


def main():
    kill("Backend (uvicorn)", "uvicorn src.backend.main:app")
    kill("Frontend (vite)", "vite.*src/frontend")
    print("\n✅ Alles gestoppt.")


if __name__ == "__main__":
    main()
