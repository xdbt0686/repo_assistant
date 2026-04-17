import os
import sys
import subprocess
from pathlib import Path

SCAN_ROOTS = [
    Path("D:/LLM study"),
    Path("D:/XGB-Dual-Focal").parent,
    Path.home() / "Desktop",
    Path.home() / "Documents",
]

IGNORE_DIRS = {
    ".venv", "venv", ".git", "__pycache__", "node_modules",
    "dist", "build", ".tox", "repo_assistant",
}

# 这些路径片段出现在路径中就跳过
IGNORE_PATH_FRAGMENTS = {
    "$recycle", "baidu", "wechat", "xwechat", "mingw",
    "appdata", "qqmusic", "steam", "wegame", "thunder",
    "comfyui", "drivers", "program files", "qingfeng",
    "heybox", "overwolf", "qiyou",
}

PROJECT_MARKERS = {
    "requirements.txt", "setup.py", "pyproject.toml",
    "package.json", "main.py", "README.md", ".git",
}


def find_repos():
    repos = []
    seen = set()
    for root in SCAN_ROOTS:
        if not root.exists():
            continue
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")]
            p = Path(dirpath)

            # 跳过黑名单路径
            path_lower = str(p).lower()
            if any(frag in path_lower for frag in IGNORE_PATH_FRAGMENTS):
                dirs.clear()
                continue

            all_names = set(files) | {d for d in os.listdir(p) if (p / d).is_dir()}
            is_project = bool(PROJECT_MARKERS & all_names)

            if is_project and str(p) not in seen:
                seen.add(str(p))
                repos.append(p)
                dirs.clear()

    return sorted(repos, key=lambda p: p.name.lower())


def main():
    repos = find_repos()

    print("\n  ============================")
    print("    Repo Assistant")
    print("  ============================\n")

    if not repos:
        print("  No repositories found.")
    else:
        print("  Select a repository:\n")
        for i, r in enumerate(repos, 1):
            print(f"  [{i}] {r.name}  ({r})")

    print(f"  [{len(repos) + 1}] Enter path manually")
    print()

    choice = input("  Your choice: ").strip()

    try:
        idx = int(choice)
    except ValueError:
        print("Invalid choice.")
        sys.exit(1)

    if 1 <= idx <= len(repos):
        repo_path = str(repos[idx - 1])
    elif idx == len(repos) + 1:
        repo_path = input("  Enter repo path: ").strip()
    else:
        print("Invalid choice.")
        sys.exit(1)

    if not Path(repo_path).exists():
        print(f"  Path not found: {repo_path}")
        sys.exit(1)

    print(f"\n  Starting with: {repo_path}\n")
    subprocess.run([sys.executable, "main.py", repo_path])


if __name__ == "__main__":
    main()
