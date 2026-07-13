from pathlib import Path
from collections import defaultdict

# --- KONFIGURATION ---
PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
OUTPUT_FILE = PROJECT_ROOT / "src" / "context" / "dev_stack_context.md"

# Ordner und Dateien, die im Tree und beim Sammeln übersprungen werden
IGNORE_DIRS = {".git", "venv", "__pycache__", ".idea", ".vscode",
               "node_modules", "node_modules 2", ".DS_Store", "data"}

# Dateien die nie gesammelt werden (generierte Outputs, Binaries)
IGNORE_FILES = {"dev_stack_context.md", "llm_fedlex_context.md",
                ".DS_Store", ".env", "package-lock.json"}

# Dateierweiterungen die ein LLM sehen soll
COLLECT_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".css",       # Code
    ".json", ".yml", ".yaml", ".toml", ".nix",         # Config
    ".md", ".txt", ".html",                            # Docs
}


def generate_tree(dir_path, prefix=""):
    """Generiert einen vollständigen ASCII-Dateibaum."""
    tree_str = ""
    try:
        entries = list(dir_path.iterdir())
    except PermissionError:
        return ""

    entries = [e for e in entries if e.name not in IGNORE_DIRS]
    entries.sort(key=lambda x: (not x.is_dir(), x.name.lower()))

    for i, entry in enumerate(entries):
        is_last = (i == len(entries) - 1)
        connector = "└── " if is_last else "├── "
        tree_str += f"{prefix}{connector}{entry.name}\n"

        if entry.is_dir():
            extension = "    " if is_last else "│   "
            tree_str += generate_tree(entry, prefix + extension)

    return tree_str


def read_file_safe(file_path):
    """Liest eine Datei komplett ein (kein Zeilenlimit)."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except (UnicodeDecodeError, PermissionError) as e:
        return f"[FEHLER beim Lesen: {e}]\n"


def collect_all_files(root_dir):
    """Sammelt rekursiv alle relevanten Dateien, gruppiert nach Ordner."""
    grouped = defaultdict(list)

    for file_path in sorted(root_dir.rglob("*")):
        if not file_path.is_file():
            continue
        if file_path.name in IGNORE_FILES:
            continue
        if file_path.suffix not in COLLECT_EXTENSIONS:
            continue
        # Ignorierte Verzeichnisse überspringen
        if any(part in IGNORE_DIRS for part in file_path.parts):
            continue

        rel = file_path.relative_to(root_dir)
        folder = str(rel.parent) if str(rel.parent) != "." else "(root)"
        grouped[folder].append((str(rel), file_path))

    return grouped


def lang_hint(filename):
    """Gibt den Sprach-Hint für Code-Fences zurück."""
    ext_map = {
        ".py": "python", ".js": "javascript", ".jsx": "jsx",
        ".ts": "typescript", ".tsx": "tsx", ".css": "css",
        ".json": "json", ".yml": "yaml", ".yaml": "yaml",
        ".toml": "toml", ".nix": "nix", ".html": "html",
        ".md": "markdown",
    }
    suffix = Path(filename).suffix
    return ext_map.get(suffix, "")


def build_context():
    print("🚀 Starte den Bau des Dev-Stack Kontexts...\n")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    file_count = 0

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        out.write("# ansV Fedlex – Vollständiger Projekt-Kontext\n\n")
        out.write("Dieses Dokument enthält den kompletten Quellcode, die Konfiguration\n")
        out.write("und die Dokumentation des ansV-Fedlex-Projekts.\n\n")

        # ─── TEIL 0: DATEIBAUM ───
        out.write("## Projektstruktur\n\n")
        print("🌲 Generiere Dateibaum...")
        out.write("```text\n")
        out.write(f"{PROJECT_ROOT.name}/\n")
        out.write(generate_tree(PROJECT_ROOT))
        out.write("```\n\n---\n\n")

        # ─── TEIL 1–N: ALLE DATEIEN ───
        grouped = collect_all_files(PROJECT_ROOT)

        # Sortierung: root zuerst, dann alphabetisch
        def sort_key(folder):
            if folder == "(root)":
                return ("", "")
            return tuple(folder.split("/"))

        for folder in sorted(grouped.keys(), key=sort_key):
            files = grouped[folder]
            label = folder if folder != "(root)" else "Projekt-Root"
            out.write(f"## {label}\n\n")
            print(f"📂 {label} ({len(files)} Dateien)")

            for rel_path, abs_path in files:
                content = read_file_safe(abs_path)
                hint = lang_hint(rel_path)
                out.write(f"### `{rel_path}`\n\n")
                out.write(f"```{hint}\n{content}\n```\n\n")
                file_count += 1
                print(f"  ✓ {rel_path}")

            out.write("---\n\n")

        # ─── ZUSAMMENFASSUNG ───
        out.write("## Zusammenfassung\n\n")
        out.write(f"- **{file_count} Dateien** in **{len(grouped)} Ordnern** erfasst\n")
        out.write(f"- Übersprungen: {', '.join(sorted(IGNORE_DIRS))}\n")

    size_kb = OUTPUT_FILE.stat().st_size / 1024
    print(f"\n✅ Kontext erstellt: {OUTPUT_FILE}")
    print(f"   {file_count} Dateien, {size_kb:.0f} KB")


if __name__ == "__main__":
    build_context()
