"""Execute each implemented notebook in a fresh process/in-process kernel.

This mode verifies cells and rich outputs without OS socket transport. It does
not exercise VS Code or standard ZeroMQ transport. This is implementation verification, not physical validation.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

import nbformat
from ipykernel.inprocess.manager import InProcessKernelManager
from IPython.utils.capture import capture_output

from fred_control.environment import verify_project_environment

IMPLEMENTED = {
    "00_environment_and_scope.ipynb": (6, 1, "ENVIRONMENT CHECK PASSED"),
    "01_physics_and_operating_point.ipynb": (11, 3, "PHYSICS CHECK PASSED"),
    "02_simulator_and_verification.ipynb": (9, 4, "SIMULATOR CHECK PASSED"),
    "03_baseline_feedback_control.ipynb": (8, 4, "BASELINE CHECK PASSED"),
    "04_noise_delay_and_dropouts.ipynb": (8, 5, "SENSING CHECK PASSED"),
    "05_frozen_robustness_evaluation.ipynb": (8, 5, "ROBUSTNESS CHECK PASSED"),
    "06_virtual_sensor_optional.ipynb": (8, 5, "VIRTUAL SENSOR CHECK PASSED"),
}


def worker(name):
    root = verify_project_environment()
    source = root / "notebooks" / name
    nb = nbformat.read(source, as_version=4)
    nbformat.validate(nb)
    os.chdir(root / "notebooks")
    expected_cells, expected_plots, marker = IMPLEMENTED[name]
    start = perf_counter()
    manager = InProcessKernelManager()
    manager.start_kernel()
    shell = manager.kernel.shell
    shell.enable_matplotlib("inline")
    messages, plots = [], []
    count = 0
    try:
        for cell in nb.cells:
            if cell.cell_type != "code":
                continue
            count += 1
            with capture_output() as captured:
                result = shell.run_cell(cell.source, store_history=True)
            if result.error_before_exec or result.error_in_exec:
                raise RuntimeError(f"{name}: cell {count} failed") from (
                    result.error_before_exec or result.error_in_exec
                )
            cell.execution_count, cell.outputs = count, []
            for stream_name, value in (("stdout", captured.stdout), ("stderr", captured.stderr)):
                if value:
                    cell.outputs.append(nbformat.v4.new_output("stream", name=stream_name, text=value))
                    messages.append(value)
            for item in captured.outputs:
                cell.outputs.append(nbformat.v4.new_output("display_data", data=item.data, metadata=item.metadata))
                if "image/png" in item.data:
                    plots.append(item.data["image/png"])
        assert count == expected_cells
        assert len(plots) == expected_plots, (name, len(plots))
        assert any(marker in value for value in messages)
        out = root / "reports" / "verification"
        out.mkdir(parents=True, exist_ok=True)
        platform_tag = "linux" if sys.platform.startswith("linux") else "local"
        stem = source.stem
        nbformat.validate(nb)
        nbformat.write(nb, out / f"{stem}_inprocess_{platform_tag}.ipynb")
        for index, png in enumerate(plots, 1):
            (out / f"{stem}_figure_{index}_{platform_tag}.png").write_bytes(base64.b64decode(png))
        record = {
            "notebook": name,
            "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "execution_mode": "new process and fresh in-process ipykernel",
            "standard_zmq_kernel_checked": False,
            "code_cells_executed": count,
            "plot_count": len(plots),
            "notebook_runtime_seconds": perf_counter() - start,
            "notebook_errors": 0,
            "scope": ("optional fixed-design synthetic virtual sensor; no learned fit or physical validation" if name.startswith("06_") else "frozen independent synthetic robustness evaluation; no physical validation" if name.startswith("05_")
                      else "environment/equilibrium/simulator verification or development comparison; no physical validation"),
        }
        (out / f"{stem}_execution_{platform_tag}.json").write_text(json.dumps(record, indent=2) + "\n")
        print(json.dumps(record, indent=2))
        print("\n".join(value for value in messages if marker in value or "Q0 =" in value))
    finally:
        manager.shutdown_kernel()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebooks", nargs="*", choices=list(IMPLEMENTED))
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    selected = args.notebooks or list(IMPLEMENTED)
    if args.worker:
        if len(selected) != 1:
            parser.error("worker requires exactly one notebook")
        worker(selected[0])
    else:
        for name in selected:
            subprocess.run([sys.executable, str(Path(__file__).resolve()), "--worker", name], check=True)


if __name__ == "__main__":
    main()
