"""Install the Boothwise skill for one or more AI agents.

  python3 install.py                  Claude Code and the shared ~/.agents/skills folder
  python3 install.py --agent codex gemini cursor
  python3 install.py --agent all
  python3 install.py --project DIR    into a project's .agents/skills and .claude/skills folders
  python3 install.py --list           show where each agent looks

Copies files (no symlinks, which some agents do not follow). Safe to run again to update.
"""
import argparse
import shutil
import sys
from pathlib import Path

HOME = Path.home()
SRC = Path(__file__).resolve().parent / "skills" / "boothwise"

# User-level folders each agent reads skills from.
AGENTS = {
    "claude": ("Claude Code", HOME / ".claude" / "skills"),
    "agents": ("Shared folder: OpenAI Codex, Gemini CLI, GitHub Copilot and other Agent Skills tools", HOME / ".agents" / "skills"),
    "codex": ("OpenAI Codex (older versions)", HOME / ".codex" / "skills"),
    "gemini": ("Gemini CLI", HOME / ".gemini" / "skills"),
    "cursor": ("Cursor", HOME / ".cursor" / "skills"),
    "copilot": ("GitHub Copilot", HOME / ".copilot" / "skills"),
}
DEFAULT = ["claude", "agents"]


def copy(dest_root: Path) -> Path:
    dest = dest_root / "boothwise"
    if dest.resolve() == SRC.resolve():
        return dest
    dest_root.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(SRC, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--agent", nargs="+", choices=[*AGENTS, "all"], help="which agents (default: claude agents)")
    ap.add_argument("--project", type=Path, help="install into this project folder instead of your home folder")
    ap.add_argument("--list", action="store_true", help="show where each agent looks, and install nothing")
    a = ap.parse_args()

    if not (SRC / "SKILL.md").is_file():
        sys.exit(f"Cannot find the skill at {SRC}. Run this from the cloned repository.")
    if a.list:
        for k, (name, path) in AGENTS.items():
            print(f"{k:<8} {path / 'boothwise'}  ({name})")
        return

    if a.project:
        targets = [("Project, shared", a.project / ".agents" / "skills"), ("Project, Claude Code", a.project / ".claude" / "skills")]
    else:
        keys = list(AGENTS) if a.agent and "all" in a.agent else (a.agent or DEFAULT)
        targets = [AGENTS[k] for k in keys]

    for name, root in targets:
        print(f"Installed: {copy(root)}  ({name})")
    if sys.version_info < (3, 10):
        print("Note: the skill's scripts need Python 3.10 or later.")
    try:
        import pypdf  # noqa: F401
    except ImportError:
        print("Optional: pip install pypdf  (needed only for PDF CVs)")
    print("Restart your agent, then ask it to plan a job fair visit, for example:\n"
          "  Plan my visit to https://example.com/career-fair/exhibitors as an AI engineer. My CV is cv.pdf")


if __name__ == "__main__":
    main()
