import os
import sys
import subprocess
import glob
from pathlib import Path
from collections import defaultdict

# --- KONFIGURATION ---
PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
DOCS_DIR = PROJECT_ROOT / "fedlex-jolux" / "doc"
CODE_DIR = PROJECT_ROOT / "src" / "data_crisp"
OUTPUT_FILE = PROJECT_ROOT / "src" / "context" / "llm_fedlex_context.md"

# Ordner und Dateien, die im Tree ausgeblendet werden sollen
IGNORE_LIST = {".git", "venv", "__pycache__", ".idea", ".vscode", "node_modules", ".DS_Store"}

def generate_tree(dir_path, prefix=""):
    """Generiert einen ASCII-Dateibaum (Tree) des Verzeichnisses."""
    tree_str = ""
    try:
        entries = list(dir_path.iterdir())
    except PermissionError:
        return ""

    entries = [e for e in entries if e.name not in IGNORE_LIST]
    entries.sort(key=lambda x: (not x.is_dir(), x.name.lower()))

    count = len(entries)
    for i, entry in enumerate(entries):
        is_last = (i == count - 1)
        connector = "└── " if is_last else "├── "
        tree_str += f"{prefix}{connector}{entry.name}\n"

        if entry.is_dir():
            extension = "    " if is_last else "│   "
            tree_str += generate_tree(entry, prefix + extension)

    return tree_str

def build_context():
    print(f"🚀 Starte den Bau des LLM-Kontexts...\n")
    
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        out.write("# ansV Fedlex-JOLux Projekt: LLM Kontext-Datei\n\n")
        out.write("Dieses Dokument enthält die Projektstruktur, die offizielle Dokumentation der JOLux-Ontologie sowie den aktuellen Code des Projekts und dessen Ausgaben.\n\n")
        
        # -------------------------------------------------------------------
        # TEIL 0: PROJECT TREE
        # -------------------------------------------------------------------
        out.write("## TEIL 0: PROJEKTSTRUKTUR (TREE)\n\n")
        print("🌲 Generiere Dateibaum (ohne venv)...")
        out.write("```text\n")
        out.write(f"{PROJECT_ROOT.name}/\n")
        out.write(generate_tree(PROJECT_ROOT))
        out.write("```\n\n---\n\n")

        # -------------------------------------------------------------------
        # TEIL 1: FEDLEX-JOLUX DOKUMENTATION
        # -------------------------------------------------------------------
        out.write("## TEIL 1: OFFIZIELLE FEDLEX-JOLUX DOKUMENTATION\n\n")
        print("📖 Lese JOLux Dokumentation...")
        
        if DOCS_DIR.exists():
            md_files = glob.glob(str(DOCS_DIR / "*.md"))
            index_file = str(DOCS_DIR / "index.md")
            if index_file in md_files:
                md_files.insert(0, md_files.pop(md_files.index(index_file)))
                
            for file_path in md_files:
                file_name = Path(file_path).name
                out.write(f"### Dokument: `{file_name}`\n\n")
                with open(file_path, "r", encoding="utf-8") as f:
                    out.write(f.read() + "\n\n---\n\n")
                print(f"  + Hinzugefügt: {file_name}")
        else:
            out.write(f"Ordner {DOCS_DIR} nicht gefunden.\n\n")
            print(f"  ❌ Ordner {DOCS_DIR} nicht gefunden.")

        # -------------------------------------------------------------------
        # TEIL 2: CODE & AUSGABEN
        # -------------------------------------------------------------------
        out.write("## TEIL 2: PROJECT CODE & OUTPUTS\n\n")
        print("\n⚙️ Lese und führe Python-Skripte aus...")
        
        if CODE_DIR.exists():
            py_files = list(CODE_DIR.rglob("*.py"))
            python_executable = sys.executable 
            
            # Gruppiere die Dateien nach dem Verzeichnis, in dem sie liegen
            grouped_files = defaultdict(list)
            for file_path in py_files:
                if file_path.name == "__init__.py":
                    continue
                
                # Der relative Ordner-Pfad ab PROJECT_ROOT (z.B. "src/data_crisp/xml/explore")
                folder_path = str(file_path.parent.relative_to(PROJECT_ROOT))
                grouped_files[folder_path].append(file_path)

            # Iteriere über die sortierten Ordnernamen
            for folder in sorted(grouped_files.keys()):
                out.write(f"### Ordner: `{folder}/`\n\n")
                print(f"\n📂 Ordner: {folder}/")
                
                # Sortiere die Dateien im aktuellen Ordner alphabetisch
                files_in_folder = sorted(grouped_files[folder], key=lambda f: f.name)
                
                for file_path in files_in_folder:
                    file_name = file_path.name
                    out.write(f"#### Skript: `{file_name}`\n\n")
                    
                    out.write("##### Code:\n")
                    out.write("```python\n")
                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            out.write(f.read())
                    except Exception as e:
                        out.write(f"# Fehler beim Lesen: {e}\n")
                    out.write("\n```\n\n")
                    
                    print(f"  ▶️ Führe aus: {file_name} ... ", end="", flush=True)
                    out.write("##### Terminal Ausgabe (Output):\n")
                    out.write("```text\n")
                    
                    try:
                        result = subprocess.run(
                            [python_executable, str(file_path)],
                            cwd=PROJECT_ROOT,
                            capture_output=True,
                            text=True,
                            timeout=30 
                        )
                        
                        if result.stdout:
                            out.write(result.stdout)
                        if result.stderr:
                            out.write(f"\n[STDERR]\n{result.stderr}")
                        if not result.stdout and not result.stderr:
                            out.write("[Keine Ausgabe / Stille Ausführung]")
                            
                        print("✅")
                    except subprocess.TimeoutExpired:
                        out.write("[TIMEOUT] Das Skript brauchte länger als 30 Sekunden und wurde abgebrochen.")
                        print("⏱️ (Timeout)")
                    except Exception as e:
                        out.write(f"[FEHLER BEIM AUSFÜHREN]\n{e}")
                        print("❌ (Fehler)")
                    
                    out.write("\n```\n\n---\n\n")
        else:
            out.write(f"Ordner {CODE_DIR} nicht gefunden.\n\n")
            print(f"  ❌ Ordner {CODE_DIR} nicht gefunden.")

    print(f"\n🎉 Fertig! Die Kontext-Datei wurde erfolgreich erstellt: {OUTPUT_FILE}")

if __name__ == "__main__":
    build_context()