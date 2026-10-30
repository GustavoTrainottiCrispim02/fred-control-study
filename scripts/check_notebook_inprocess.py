"""Execute notebook 00 in a fresh in-process IPython kernel, without OS sockets.

Run as a new Python process. This checks notebook cells, not a VS Code frontend
or the usual ZeroMQ notebook transport. See reports/VERIFICATION.md.
"""
import base64
import json
import os
from pathlib import Path
from time import perf_counter

import nbformat
from ipykernel.inprocess.manager import InProcessKernelManager
from IPython.utils.capture import capture_output

from fred_control.environment import project_root, verify_project_environment


def main():
    root = verify_project_environment()
    nb = nbformat.read(root / 'notebooks/00_environment_and_scope.ipynb', as_version=4)
    nbformat.validate(nb)
    os.chdir(root / 'notebooks')
    start = perf_counter()
    manager = InProcessKernelManager()
    manager.start_kernel()
    shell = manager.kernel.shell
    shell.enable_matplotlib('inline')
    messages = []
    plots = []
    count = 0
    try:
        for cell in nb.cells:
            if cell.cell_type != 'code':
                continue
            count += 1
            with capture_output() as captured:
                result = shell.run_cell(cell.source, store_history=True)
            if result.error_before_exec or result.error_in_exec:
                raise RuntimeError(f'Notebook cell {count} failed') from (
                    result.error_before_exec or result.error_in_exec
                )
            cell.execution_count = count
            cell.outputs = []
            for name, value in [('stdout', captured.stdout), ('stderr', captured.stderr)]:
                if value:
                    cell.outputs.append(nbformat.v4.new_output('stream', name=name, text=value))
                    messages.append(value)
            for item in captured.outputs:
                cell.outputs.append(nbformat.v4.new_output(
                    'display_data', data=item.data, metadata=item.metadata,
                ))
                if 'image/png' in item.data:
                    plots.append(item.data['image/png'])
        assert len(plots) == 1, f'Expected one plot; received {len(plots)}'
        assert any('ENVIRONMENT CHECK PASSED' in x for x in messages)
        out = root / 'reports/verification'
        out.mkdir(parents=True, exist_ok=True)
        platform_tag = 'linux' if os.sys.platform.startswith('linux') else 'local'
        nbformat.validate(nb)
        nbformat.write(nb, out / f'00_environment_and_scope_inprocess_{platform_tag}.ipynb')
        (out / f'environment_smoke_{platform_tag}.png').write_bytes(base64.b64decode(plots[0]))
        record = {
            'execution_mode': 'fresh in-process IPython kernel in a new Python process',
            'standard_zmq_kernel_checked': False,
            'code_cells_executed': count,
            'plot_count': len(plots),
            'notebook_runtime_seconds': perf_counter() - start,
            'notebook_errors': 0,
            'purpose': 'environment only; no fiber-control experiments',
        }
        (out / f'execution_{platform_tag}.json').write_text(json.dumps(record, indent=2) + '\n')
        print(json.dumps(record, indent=2))
        print('\n'.join(x for x in messages if 'discrepancy' in x or 'PASSED' in x))
    finally:
        manager.shutdown_kernel()


if __name__ == '__main__':
    main()
