"""Explicit interpreter checks and reproducibility metadata, without path hacks."""

import argparse
from datetime import datetime, timezone
from importlib import metadata
import json
from pathlib import Path
import platform
import subprocess
import sys

PACKAGES = (
    "fred-control-study", "numpy", "scipy", "pandas", "matplotlib",
    "jupyterlab", "ipykernel", "pytest", "nbclient", "nbformat",
)


def project_root():
    """Locate this editable src-layout checkout, independent of notebook cwd."""
    root = Path(__file__).resolve().parents[2]
    if not (root / "pyproject.toml").is_file():
        raise RuntimeError("Use the editable checkout: python -m pip install -e '.[dev]'")
    return root


def verify_project_environment():
    root = project_root()
    expected = root / ".venv"
    # sys.executable may be a symlink to the base Python. sys.prefix identifies venv.
    if sys.prefix == sys.base_prefix or Path(sys.prefix).resolve() != expected.resolve():
        raise RuntimeError(
            f"Wrong interpreter/kernel: {sys.executable}\n"
            f"Select {expected / 'bin/python'} as the VS Code notebook kernel. "
            "Do not install into the other environment to hide this error."
        )
    if sys.version_info < (3, 11):
        raise RuntimeError("This starter requires Python 3.11 or later; 3.12 was tested.")
    return root


def environment_report():
    root = verify_project_environment()
    try:
        git = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True
        )
        git_head = git.stdout.strip() if git.returncode == 0 else None
    except FileNotFoundError:
        git_head = None
    return {
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "environment verification only; no fiber-control experiment",
        "python": sys.version,
        "executable": sys.executable,
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "project_root": str(root),
        "git_head": git_head,
        "packages": {name: metadata.version(name) for name in PACKAGES},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-tag", choices=["linux", "macos", "local"])
    args = parser.parse_args()
    report = environment_report()
    if args.snapshot_tag:
        root = project_root()
        output = root / "reports" / f"environment_{args.snapshot_tag}.json"
        output.parent.mkdir(exist_ok=True)
        output.write_text(json.dumps(report, indent=2) + "\n")
        freeze = subprocess.run(
            [sys.executable, "-m", "pip", "freeze", "--all", "--exclude-editable"],
            check=True, capture_output=True, text=True,
        ).stdout
        requirements = root / f"requirements-{args.snapshot_tag}.txt"
        requirements.write_text(
            f"# Tested snapshot: {report['platform']}; Python {platform.python_version()}\n"
            "# Editable project excluded. Install this snapshot, then -e '.[dev]'.\n"
            "# Exact versions are evidence for this platform, not a universal lock.\n" + freeze
        )
        print(f"Wrote {output.name} and {requirements.name}")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
