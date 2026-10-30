# Existing private GitHub repository

**Created and populated on October 30, 2026:** https://github.com/GustavoTrainottiCrispim02/fred-control-study

Owner: GustavoTrainottiCrispim02. Visibility: PRIVATE. Branch: main. Complete prepared snapshot commit: `00c5cb16fa978e4caf9b3c0d01b7598439032306`. Its 321-file tree matched local Git tree `f034016bb318fcbed54a1d08d4ccb4fcaf3920aa` exactly, including notebooks 00–06, code/tests/configs, frozen protocols, reports and explicit synthetic reference outputs. These publication notes are a subsequent documentation update. No license, Pages or public release is selected.

The user authorized creation/upload and browser fallback, and signed in through the secure authentication flow. The repository was created in the browser; the complete file tree/commit was published through the connected GitHub tools. No password or token was read by the assistant or included in source.

## Keep your working Mac project intact

The remote contains the prepared HOST snapshot, not unreported Mac notebook outputs/edits or your .venv. Existing Mac files/history have not been inspected or changed by this publication. Apply the guarded 06 updater to the working Mac folder if notebook 06 is missing, then restart/run it locally. GitHub notebook 06 is at notebooks/06_virtual_sensor_optional.ipynb.

Do NOT run `gh repo create` again. Do NOT force-push an unrelated local history over this repository. To join an existing Mac checkout to this remote, first inspect its actual status, remotes and history; preserve any local changes before choosing a merge/synchronization path. The prepared portable bundle represents an earlier local root history, which differs from the GitHub API initialization history even though its file tree matched the published snapshot.

## Optional fresh clone into a NEW separate folder

If you prefer a clean copy of the published history, keep the current working folder and clone to a new path:

```bash
git clone https://github.com/GustavoTrainottiCrispim02/fred-control-study.git \
  "$HOME/Projects/fred-control-study-github"
```

The destination must not already contain a project. Authenticate through your own configured GitHub mechanism. For this separate clone, follow MACOS_SETUP.md to create its own environment rather than copying .venv between folders. This is optional; no need to discard your existing working notebook project.

Before future commits, use `git status --short`, review staged paths and `git diff --cached --stat`. .gitignore excludes environments, credentials, caches and local backups. Preserve your configured Git identity and existing history. Scientific freeze guards still apply: changes to frozen scientific files need an explicit new protocol/version, not an overwritten freeze.

Official local import guidance (read during preparation): https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github
