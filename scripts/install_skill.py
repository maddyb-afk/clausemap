#!/usr/bin/env python3
"""Install a canonical repository skill into Codex or Claude discovery paths."""

import argparse
import shutil
from pathlib import Path


def destination(target: str, scope: str, root: Path, skill_name: str = "clausemap") -> Path:
    if target == "codex":
        base = root / ".agents/skills" if scope == "project" else Path.home() / ".agents/skills"
    else:
        base = root / ".claude/skills" if scope == "project" else Path.home() / ".claude/skills"
    return base / skill_name


def main(argv=None) -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["codex", "claude"])
    parser.add_argument("--scope", choices=["project", "user"], default="project")
    parser.add_argument("--skill", choices=["clausemap"], default="clausemap")
    args = parser.parse_args(argv)
    source = root / "skills" / args.skill
    target = destination(args.target, args.scope, root, args.skill)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, target, dirs_exist_ok=True)
    print(f"Installed {source} -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
