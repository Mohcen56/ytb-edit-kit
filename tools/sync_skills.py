"""Copy .claude/skills (Claude Code) to .agents/skills (Codex, Antigravity).

Edit skills in .claude/skills, then run:  python tools/sync_skills.py
Real copies, not links, so they work on Windows and in ZIP downloads.
Add --check to only report differences (exit code 1 if out of sync).
"""
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / ".claude" / "skills"
DST = ROOT / ".agents" / "skills"


def out_of_sync():
    if not DST.exists():
        return ["(no .agents/skills folder)"]
    diffs = []
    stack = [filecmp.dircmp(SRC, DST)]
    while stack:
        d = stack.pop()
        diffs += [f"{d.left}/{n}" for n in d.left_only + d.diff_files]
        diffs += [f"{d.right}/{n} (extra)" for n in d.right_only]
        stack += d.subdirs.values()
    return diffs


if __name__ == "__main__":
    diffs = out_of_sync()
    if "--check" in sys.argv:
        print("\n".join(diffs) or "in sync")
        sys.exit(1 if diffs else 0)
    for skill in SRC.iterdir():
        if skill.is_dir():
            target = DST / skill.name
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(skill, target)
    print(f"synced {sum(1 for p in SRC.iterdir() if p.is_dir())} skills to .agents/skills")
