# Start here: macOS and VS Code

These commands are for **your Mac**. Checks recorded in `reports/VERIFICATION.md` ran in an isolated Linux workspace; they do not prove your Mac or VS Code kernel is ready. This starter does not alter the materials-ai project.

## 1. Inspect before creating or extracting anything

Open Terminal, or a new terminal in VS Code. Run:

```bash
pwd
python3 --version
git --version
command -v python3
command -v code
command -v gh
ls -ld "$HOME/Projects/fred-control-study"
```

The final `ls` reporting “No such file or directory” is expected for a new project. Missing `code` or `gh` is fine; alternatives are below. If Git is unavailable or macOS offers to install its command-line tools, complete that setup before the Git step. Do not assume Homebrew or administrator access.

Python 3.12 is the version family tested here; Python 3.11+ is permitted by the starter, but other versions/platforms are not yet verified. If `python3` is absent, older than 3.11, or reports an unexpected environment, share the version/path checkpoint before creating `.venv`. If you already have `python3.12`, you can use it instead of `python3` when creating the environment. Do not change or upgrade Python inside the alloy environment.

If the target folder already exists, stop extraction and inspect it. Do not merge, replace or delete it. Pick a new unused destination or resume its verified existing project as appropriate. The package comes with the scaffold, so extraction creates the new folder; a separate `mkdir fred-control-study` would be redundant.

## 2. Extract the starter into a new folder

Save the supplied archive to Downloads with the exact name `fred-control-study-starter.zip`. Then run the following. It refuses to overwrite an existing project. If you chose another parent folder or download location, edit the two paths first.

```bash
python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile

archive = Path.home() / 'Downloads' / 'fred-control-study-starter.zip'
parent = Path.home() / 'Projects'
target = parent / 'fred-control-study'
if target.exists():
    raise SystemExit(f'Folder already exists; nothing extracted: {target}')
if not archive.is_file():
    raise SystemExit(f'Archive not found: {archive}; check the download name/location.')
with ZipFile(archive) as bundle:
    for name in bundle.namelist():
        parts = Path(name).parts
        if not parts or parts[0] != 'fred-control-study' or '..' in parts:
            raise SystemExit(f'Unexpected archive path: {name}')
    parent.mkdir(parents=True, exist_ok=True)
    bundle.extractall(parent)
print(f'Created {target}')
PY
```

## 3. Create this project's environment and install the package

Run in a terminal that is not activated into the alloy environment. If that environment is active, open a new Terminal window and check `command -v python3` first.

```bash
cd "$HOME/Projects/fred-control-study"
pwd
python3 --version
```

Confirm the directory is this new project and `.venv` does not already exist. For a fresh extraction:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m pip check
python -m fred_control.environment
```

The quotes around `'.[dev]'` matter in macOS's default zsh. `-e` installs the project in editable mode: imports use this checkout's `src/fred_control/` code, so future edits do not need manual path changes. `[dev]` adds notebooks and development tools. No global installs or `sudo` are needed.

Expected: `pip check` reports no broken requirements, environment verification succeeds, and `executable`/`prefix` refer to this project's `.venv`. Version numbers should be recorded as observed; they need not initially match the Linux snapshot. If the project is already set up, activate its existing `.venv` and verify it before installing anything. If `.venv` is broken, diagnose the error before replacing it.

## 4. Open VS Code and select the interpreter AND notebook kernel

Use `code .` if available. Otherwise use **VS Code > File > Open Folder** and select `Projects/fred-control-study`. Open the project root, not just `notebooks/`.

In Extensions, install Microsoft's **Python** (`ms-python.python`) and **Jupyter** (`ms-toolsai.jupyter`).

1. Press **Cmd+Shift+P**, run **Python: Select Interpreter**, and select this project's `.venv/bin/python`. If absent, choose **Enter interpreter path** and browse to that file.
2. Open `notebooks/00_environment_and_scope.ipynb`.
3. Use the notebook's top-right **Select Kernel** picker, choose **Python Environments** if shown, and select the same `.venv/bin/python`.
4. Restart the kernel, then **Run All**. Selecting the Python interpreter alone is not sufficient evidence of the notebook's kernel.

The first code cell prints `sys.executable`, `sys.prefix` and the loaded package path. The next cell checks that `sys.prefix` is exactly the checkout's `.venv`. Executable symlinks can resolve to the base Python; the notebook therefore checks the environment prefix as well as displaying the executable.

Expected outputs: package versions; imports; a numerical smoke check; a labeled dimensionless illustrative curve; source/assumption ledgers; `ENVIRONMENT CHECK PASSED — no fiber-control experiment has run.` This curve tests plotting and math libraries, not the fiber process.

### If the kernel is missing or wrong

- Wrong executable or a `ModuleNotFoundError`: first correct the notebook kernel. Do not install into a different environment to conceal the problem.
- A correct `.venv` with missing packages: from the project terminal run `source .venv/bin/activate`, then `python -m pip install -e '.[dev]'`, and restart the kernel.
- If VS Code still cannot discover this kernel, register it **inside this environment**:

```bash
python -m ipykernel install --prefix "$VIRTUAL_ENV" --name fred-control-study --display-name "Python (fred-control-study)"
```

Reopen the kernel picker. A useful fallback is `python -m jupyterlab` from the activated project terminal; use only its local URL. Do not send its token to anyone. Stop it with Ctrl+C afterward.

## 5. Record the locally tested environment

After notebook 00 passes on your Mac:

```bash
python -m fred_control.environment --snapshot-tag macos
```

This creates `reports/environment_macos.json` and `requirements-macos.txt` with actual local metadata and resolved versions. It leaves the Linux reference snapshot intact. Review metadata before sharing; it includes your local project path, but no full environment-variable dump.

`requirements-lock.txt` is the tested Linux dependency snapshot and excludes this editable package. It is not a universal, hash-verified lockfile. To reproduce a recorded platform's environment later, create a fresh compatible environment, install that snapshot with `python -m pip install -r requirements-macos.txt` (or the Linux snapshot on Linux), then install `python -m pip install -e '.[dev]'`, run `pip check` and rerun notebook 00. A snapshot is evidence of one tested resolution, not a guarantee that packages stay available forever.

## 6. Initialize local Git after reviewing contents

No repository or remote has been created for you. From this project root:

```bash
git rev-parse --show-toplevel
```

For a new standalone checkout this should say it is not a Git repository. If it instead shows a parent directory's repository, stop before `git add`; move this project outside that repository or inspect the situation so the alloy work stays separate.

For a new standalone project:

```bash
git init -b main
git status --short
git check-ignore .venv/pyvenv.cfg
git add .
git diff --cached --stat
git diff --cached --name-only
git diff --cached
```

Review all staged files. `.venv`, credentials, caches, private data and large outputs must be absent. The small host verification notebook/plot/manifests are intentional reference outputs. No simulator tests exist yet; do not present an empty test directory as passed tests.

When contents are correct:

```bash
git commit -m "Initialize FrED control study environment and scope"
```

If Git requests identity, configure the identity you want **locally** with `git config user.name 'YOUR NAME'` and `git config user.email 'YOUR EMAIL'`, then retry. Do not copy someone else's identity or choose a license by default.

## 7. Optional: create a new PRIVATE GitHub repository

Local setup does not require GitHub. If you choose to back it up there, verify your intended account. With the GitHub CLI available:

```bash
gh auth status
gh repo create fred-control-study --private --source=. --remote=origin --push
```

Authenticate through `gh auth login` if needed; do not paste credentials into this chat. If the remote name or GitHub repository already exists, inspect it instead of reusing or overwriting it.

Browser alternative: create a **new private** repository at https://github.com/new under your intended account. Leave README, .gitignore and license initialization unchecked because this checkout already has files. Copy that new repository's exact URL, then run the commands below, replacing the example URL:

```bash
git remote add origin https://github.com/YOUR_ACCOUNT/fred-control-study.git
git push -u origin main
```

No public publishing or researcher contact is part of this step.

## Checkpoint and what to understand

Send the Python/Git version, intended folder and notebook's interpreter/prefix/package output, or just the first error. This is the important local checkpoint before notebook 01.

You should be able to explain: why this environment is separate; why a notebook kernel may differ from a terminal's Python; how editable imports work; what the source ledger establishes; and why a passed numerical/plot check is not evidence about fiber regulation. Next comes conservation and the operating-point derivation, not a control-performance claim.

Official references: [VS Code environments](https://code.visualstudio.com/docs/python/environments), [VS Code notebooks](https://code.visualstudio.com/docs/datascience/jupyter-notebooks), [Python venv](https://docs.python.org/3/library/venv.html), [PyPA package definition](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/).
