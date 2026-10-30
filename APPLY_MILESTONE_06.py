"""Apply milestone 06 to an existing checkout after checking for local edits.

Run this script from the separately extracted download, not from the target.
Only listed payload files are updated. Existing notebooks 00–05, .venv, Git state,
credentials, local manifests and unrelated files are never update targets.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import sys


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_path(root, relative):
    parts = PurePosixPath(relative).parts
    if not parts or relative.startswith("/") or ".." in parts:
        raise ValueError(f"Invalid relative path: {relative}")
    forbidden = {".venv", ".git", ".env", "__pycache__"}
    if forbidden.intersection(parts) or relative in {"notebooks/00_environment_and_scope.ipynb", "notebooks/01_physics_and_operating_point.ipynb", "notebooks/02_simulator_and_verification.ipynb", "notebooks/03_baseline_feedback_control.ipynb", "notebooks/04_noise_delay_and_dropouts.ipynb", "notebooks/05_frozen_robustness_evaluation.ipynb"}:
        raise ValueError(f"Protected update path: {relative}")
    current = root
    for part in parts:
        current = current / part
        if current.is_symlink():
            raise ValueError(f"Symlink update path refused: {relative}")
    if not current.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Path outside project refused: {relative}")
    return current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    source = Path(__file__).resolve().parent
    target = args.target.expanduser().resolve()
    if target == source:
        parser.error("Extract the download separately; --target must be your existing project.")
    if not (target / "pyproject.toml").is_file() or not (target / "src/fred_control").is_dir():
        parser.error("Target must be the existing fred-control-study project root.")
    manifest = json.loads((source / "MILESTONE_06_UPDATE.json").read_text())
    pending, conflicts = [], []
    for entry in manifest["files"]:
        relative = entry["path"]
        src = checked_path(source, relative)
        dst = checked_path(target, relative)
        if not src.is_file() or digest(src) != entry["new_sha256"]:
            raise RuntimeError(f"Downloaded payload failed its hash check: {relative}")
        if dst.exists():
            if not dst.is_file():
                conflicts.append(relative)
                continue
            actual = digest(dst)
            if actual == entry["new_sha256"]:
                continue
            if entry["old_sha256"] is None or actual != entry["old_sha256"]:
                conflicts.append(relative)
                continue
        elif entry["old_sha256"] is not None:
            conflicts.append(relative)
            continue
        pending.append((relative, src, dst))
    if conflicts:
        print("Local edits or unexpected files found; no files changed:")
        print("\n".join(f"  {name}" for name in conflicts))
        print("Keep your files and share this list so the changes can be merged.")
        return 2
    if args.check_only:
        print(f"Update preflight passed: {len(pending)} files would change.")
        return 0
    if not pending:
        print("Milestone 06 is already applied; no files changed.")
        return 0
    # All content conflicts are checked above. Back up changed existing files first.
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = target / "reports" / "local_update_backups" / f"milestone06_{stamp}"
    backup.mkdir(parents=True, exist_ok=False)
    backed_up = []
    added = []
    for relative, src, dst in pending:
        if dst.exists():
            previous = backup / relative
            previous.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dst, previous)
            backed_up.append(relative)
        else:
            added.append(relative)
    try:
        for relative, src, dst in pending:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    except Exception:
        for relative in backed_up:
            shutil.copy2(backup / relative, target / relative)
        for relative in added:
            (target / relative).unlink(missing_ok=True)
        raise
    (backup / "update_record.json").write_text(json.dumps({
        "milestone": "06", "existing_files_backed_up": backed_up,
        "new_files_added": added, "payload_manifest": manifest,
    }, indent=2) + "\n")
    print(f"Milestone 06 applied: {len(pending)} files updated/added.")
    print(f"Previous changed files backed up at: {backup}")
    print("Existing .venv, notebooks 00–05, local outputs and Git state were preserved.")
    print("Next: activate the existing .venv, run python -m pytest -q, then notebook 06.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
