#!/usr/bin/env python3
"""Write a code-only repository dump to context.md.

The dump is intentionally limited to the six thesis-relevant project areas:

- data_understanding
- evaluation
- macro-graphRAG-fedlex
- macro-vRAG-fedlex
- micro-graphRAG-fedlex
- micro-vRAG-fedlex

To keep the resulting Markdown usable, the script skips virtual environments,
cache folders, dependency trees, generated data/result directories, and
non-code artefacts such as Markdown, CSV, XML, and media files.
"""

from __future__ import annotations

import argparse
import os
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT = ROOT / "context.md"
DEFAULT_MAX_FILE_SIZE_BYTES = 2 * 1024 * 1024

TARGET_DIRS = [
    "data_understanding",
    "evaluation",
    "macro-graphRAG-fedlex",
    "macro-vRAG-fedlex",
    "micro-graphRAG-fedlex",
    "micro-vRAG-fedlex",
]

EXCLUDED_DIR_NAMES = {
    "__pycache__",
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    ".vite",
    "build",
    "chroma_db",
    "dist",
    "node_modules",
    "vector_db",
    "venv",
}

EXCLUDED_TREE_ROOTS = [
    ROOT / "evaluation" / "results",
    ROOT / "macro-graphRAG-fedlex" / "data",
    ROOT / "macro-vRAG-fedlex" / "data",
    ROOT / "micro-graphRAG-fedlex" / "data",
    ROOT / "micro-vRAG-fedlex" / "data",
]

EXCLUDED_FILE_NAMES = {
    ".DS_Store",
    ".env",
    "Thumbs.db",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
}

CODE_EXTENSIONS = {
    ".cfg",
    ".css",
    ".html",
    ".ini",
    ".js",
    ".py",
    ".sh",
    ".sql",
    ".toml",
    ".ts",
    ".tsx",
    ".yaml",
    ".yml",
}

INCLUDED_FILE_NAMES = {
    "Dockerfile",
    "Makefile",
    "requirements.txt",
}

BINARY_EXTENSIONS = {
    ".bin",
    ".db",
    ".dylib",
    ".eot",
    ".gif",
    ".gz",
    ".ico",
    ".jpeg",
    ".jpg",
    ".node",
    ".pdf",
    ".pickle",
    ".pkl",
    ".png",
    ".pyc",
    ".pyo",
    ".so",
    ".sqlite3",
    ".svg",
    ".tar",
    ".ttf",
    ".webp",
    ".woff",
    ".woff2",
    ".zip",
}

LANGUAGE_BY_EXTENSION = {
    ".cfg": "ini",
    ".css": "css",
    ".html": "html",
    ".ini": "ini",
    ".js": "javascript",
    ".py": "python",
    ".sh": "bash",
    ".sql": "sql",
    ".toml": "toml",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".yaml": "yaml",
    ".yml": "yaml",
}


def relative_path(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def human_bytes(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size:.1f} TB"


def is_inside_excluded_tree(path: Path) -> bool:
    return any(path == root or root in path.parents for root in EXCLUDED_TREE_ROOTS)


def is_code_file(path: Path) -> bool:
    if path.name in INCLUDED_FILE_NAMES:
        return True
    suffix = path.suffix.lower()
    if suffix in BINARY_EXTENSIONS:
        return False
    return suffix in CODE_EXTENSIONS


def should_skip_file(path: Path, max_file_size_bytes: int) -> str | None:
    if is_inside_excluded_tree(path):
        return "excluded generated tree"

    if path.name in EXCLUDED_FILE_NAMES:
        return "excluded file name"

    if not path.is_file():
        return "not a file"

    suffix = path.suffix.lower()
    if suffix in BINARY_EXTENSIONS:
        return "binary or media file"

    if not is_code_file(path):
        return "non-code file"

    if path.stat().st_size > max_file_size_bytes:
        return f"larger than {human_bytes(max_file_size_bytes)}"

    return None


def collect_files(max_file_size_bytes: int) -> tuple[list[tuple[str, Path]], Counter[str], dict[str, list[str]]]:
    files: list[tuple[str, Path]] = []
    skipped = Counter()
    examples: dict[str, list[str]] = defaultdict(list)

    for directory_name in TARGET_DIRS:
        root_dir = ROOT / directory_name
        if not root_dir.exists():
            skipped["missing target directory"] += 1
            if len(examples["missing target directory"]) < 3:
                examples["missing target directory"].append(directory_name)
            continue

        for dirpath, dirnames, filenames in os.walk(root_dir):
            current_dir = Path(dirpath)

            filtered_dirnames = []
            for dirname in sorted(dirnames):
                candidate = current_dir / dirname
                if dirname in EXCLUDED_DIR_NAMES:
                    reason = f"excluded directory: {dirname}"
                    skipped[reason] += 1
                    if len(examples[reason]) < 3:
                        examples[reason].append(relative_path(candidate))
                    continue
                if is_inside_excluded_tree(candidate):
                    skipped["excluded generated tree"] += 1
                    if len(examples["excluded generated tree"]) < 3:
                        examples["excluded generated tree"].append(relative_path(candidate))
                    continue
                filtered_dirnames.append(dirname)
            dirnames[:] = filtered_dirnames

            for filename in sorted(filenames):
                file_path = current_dir / filename
                skip_reason = should_skip_file(file_path, max_file_size_bytes)
                if skip_reason:
                    skipped[skip_reason] += 1
                    if len(examples[skip_reason]) < 3:
                        examples[skip_reason].append(relative_path(file_path))
                    continue
                files.append((relative_path(file_path), file_path))

    files.sort(key=lambda item: item[0])
    return files, skipped, examples


def build_tree(files: list[tuple[str, Path]]) -> str:
    tree: dict[str, dict] = {}
    for relative, _ in files:
        node = tree
        for part in relative.split("/"):
            node = node.setdefault(part, {})

    lines: list[str] = []

    def render(node: dict[str, dict], prefix: str = "") -> None:
        items = sorted(node.items(), key=lambda item: (not item[1], item[0]))
        for index, (name, children) in enumerate(items):
            is_last = index == len(items) - 1
            connector = "└── " if is_last else "├── "
            lines.append(f"{prefix}{connector}{name}")
            if children:
                extension = "    " if is_last else "│   "
                render(children, prefix + extension)

    render(tree)
    return "\n".join(lines)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace").rstrip()


def format_output(
    files: list[tuple[str, Path]],
    skipped: Counter[str],
    examples: dict[str, list[str]],
    max_file_size_bytes: int,
) -> str:
    parts = [
        "# Code-Kontext: Fedlex-RAG-Evaluation",
        "",
        f"Zielordner: {', '.join(TARGET_DIRS)}",
        "",
        "## Dateistruktur",
        "",
        "```text",
        build_tree(files),
        "```",
        "",
        "## Dateiinhalte",
        "",
    ]

    for relative, path in files:
        suffix = path.suffix.lower()
        language = LANGUAGE_BY_EXTENSION.get(suffix, "text")
        content = read_text(path)
        parts.extend([
            f"### {relative}",
            "",
            f"```{language}",
            content,
            "```",
            "",
        ])

    parts.extend([
        "---",
        f"*Ende Code-Kontext – {len(files)} Dateien, max. {human_bytes(max_file_size_bytes)} pro Datei*",
    ])
    return "\n".join(parts)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Schreibt einen fokussierten Projekt-Dump nach context.md",
    )
    parser.add_argument(
        "--output",
        "-o",
        default=str(DEFAULT_OUTPUT),
        help="Zieldatei (default: context.md im Projektroot)",
    )
    parser.add_argument(
        "--max-file-size-mb",
        type=float,
        default=DEFAULT_MAX_FILE_SIZE_BYTES / (1024 * 1024),
        help="Maximale Dateigrösse pro eingebettetem File in MB (default: 2)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    max_file_size_bytes = int(args.max_file_size_mb * 1024 * 1024)
    files, skipped, examples = collect_files(max_file_size_bytes)

    if not files:
        raise SystemExit("Keine passenden Dateien gefunden.")

    output = format_output(files, skipped, examples, max_file_size_bytes)
    output_path = Path(args.output)
    output_path.write_text(output + "\n", encoding="utf-8")

    print(f"Kontext geschrieben: {output_path}")
    print(f"Enthaltene Dateien: {len(files)}")
    print(f"Übersprungene Einträge: {sum(skipped.values())}")


if __name__ == "__main__":
    main()
