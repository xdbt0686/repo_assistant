import os
import fnmatch
from pathlib import Path
from langchain_core.tools import tool

MAX_FILE_CHARS = 50_000
IGNORE_DIRS = {"node_modules", "__pycache__", ".venv", "venv", ".git", "dist", "build"}


@tool
def get_file_tree(repo_path: str, max_depth: int = 3) -> str:
    """Get the directory tree structure of a repository. Use this first to understand the layout."""
    lines = [Path(repo_path).name]

    def walk(path: Path, prefix: str, depth: int):
        if depth > max_depth:
            return
        try:
            entries = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))
        except PermissionError:
            return
        entries = [e for e in entries if e.name not in IGNORE_DIRS and not e.name.startswith(".")]
        for i, entry in enumerate(entries):
            connector = "└── " if i == len(entries) - 1 else "├── "
            lines.append(f"{prefix}{connector}{entry.name}")
            if entry.is_dir():
                ext = "    " if i == len(entries) - 1 else "│   "
                walk(entry, prefix + ext, depth + 1)

    walk(Path(repo_path), "", 0)
    return "\n".join(lines)


@tool
def list_files(repo_path: str, pattern: str = "*") -> str:
    """List files in the repository matching a glob pattern (e.g. '*.py', '*.js')."""
    matches = []
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")]
        for f in files:
            if fnmatch.fnmatch(f, pattern):
                rel = os.path.relpath(os.path.join(root, f), repo_path)
                matches.append(rel)
    if not matches:
        return f"No files found matching '{pattern}'"
    return "\n".join(sorted(matches))


@tool
def read_file(file_path: str) -> str:
    """Read the full content of a file. Provide an absolute path."""
    path = Path(file_path)
    if not path.exists():
        return f"File not found: {file_path}"
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return f"Error reading file: {e}"
    if len(content) > MAX_FILE_CHARS:
        content = content[:MAX_FILE_CHARS] + f"\n\n... [truncated — {len(content)} chars total]"
    return content


@tool
def search_code(repo_path: str, keyword: str, file_pattern: str = "*.py") -> str:
    """Search for a keyword across files in the repository. Returns file:line: content for each match."""
    results = []
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")]
        for f in files:
            if not fnmatch.fnmatch(f, file_pattern):
                continue
            full_path = os.path.join(root, f)
            rel = os.path.relpath(full_path, repo_path)
            try:
                lines = Path(full_path).read_text(encoding="utf-8", errors="replace").splitlines()
                for i, line in enumerate(lines, 1):
                    if keyword.lower() in line.lower():
                        results.append(f"{rel}:{i}: {line.strip()}")
            except Exception:
                pass
    if not results:
        return f"No matches for '{keyword}' in '{file_pattern}' files."
    if len(results) > 100:
        results = results[:100] + [f"... (first 100 shown)"]
    return "\n".join(results)
