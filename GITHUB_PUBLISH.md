# Commit and publish the complete project privately

Requested by Gustavo on October 30, 2026. The connected account resolves to `GustavoTrainottiCrispim02`. Suggested NEW repository: `fred-control-study`, private. No license is selected. The available GitHub connector can write existing repositories but does not expose repository creation; host GitHub CLI is unavailable. No remote repository or push is claimed until the URL/branch are verified.

Use your working Mac folder after applying milestone 06, so your own notebook outputs and any existing Git history remain yours. Do not create a second environment or copy .venv into Git. Review files before the commit; .gitignore excludes environments, credential filenames, caches and local update backups. Raw synthetic reference outputs are included intentionally. Source notebooks 00–06, scientific configs/freezes, code/tests, report/brief and explicitly simulated reference records belong in this checkpoint. Large future generated outputs should remain outside Git.

## 1. Inspect the project and existing Git state

```bash
cd "$HOME/Projects/fred-control-study"
git rev-parse --show-toplevel
git status --short
git remote -v
```

If Git says this is not a repository, initialize only this project:

```bash
git init -b main
```

If the top-level directory is a different project/parent, stop; do not stage that parent. If a remote already exists, inspect it instead of replacing it. Preserve any existing commits/branch; no force push or history reset is needed.

## 2. Review and commit

```bash
git config --get user.name
git config --get user.email
git add .
git diff --cached --stat
git status --short
```

Review the staged paths: no .venv, credential file, local update backup or unrelated project. Keep your chosen Git identity; if name/email are missing, set them LOCALLY (`git config user.name "YOUR NAME"` and `git config user.email "YOUR VERIFIED OR GITHUB NOREPLY EMAIL"`), using your GitHub account's actual settings. No need to change global Git configuration.

```bash
git commit -m "Complete fiber-control simulation study and causal virtual-sensor extension"
```

If everything was already committed, Git may say there is nothing to commit; inspect `git log -1 --oneline`. A local commit is not yet a GitHub upload.

## 3A. Create and push with GitHub CLI, if already installed

Check `command -v gh`. If available, authenticate using its browser flow (do not paste tokens into this chat):

```bash
gh auth login
gh repo create GustavoTrainottiCrispim02/fred-control-study \
  --private --source=. --remote=origin --push \
  --description "Reproducible synthetic fiber-diameter control study with causal sensing and model-mismatch analysis"
```

Run this only when the intended remote/repository does not already exist. It creates the private repository and pushes the current local commits; if a name/remote conflict is reported, inspect the existing state rather than rerun with force. Official command reference: https://cli.github.com/manual/gh_repo_create

## 3B. Without GitHub CLI

In VS Code open ONLY this project. Use Source Control > Publish Branch / Publish to GitHub, sign into the same account when asked, choose `fred-control-study` and **Publish to GitHub private repository**. Preserve the existing branch/history. Exact wording can vary by VS Code version.

Alternatively create an EMPTY private repository at https://github.com/new under GustavoTrainottiCrispim02, named fred-control-study. Do not initialize README, .gitignore or license because this project already has its own files. Follow its Quick Setup push commands. When no origin exists and your current branch is main:

```bash
git remote add origin https://github.com/GustavoTrainottiCrispim02/fred-control-study.git
git push -u origin main
```

Use your actual branch name if different; do not rename/reset existing history merely to match the example. Authentication must happen through your own configured GitHub mechanism. Official guide: https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github

## 4. Confirm success

```bash
git log -1 --oneline
git status --short
git remote -v
```

Open the resulting repository and confirm private visibility, the branch/commit and notebooks/06_virtual_sensor_optional.ipynb. No Actions/deployment or public Pages is configured. The original notebook-05 failure result and pre-run freeze remain part of the history. If a push/authentication conflict occurs, preserve the checkout and share the non-secret terminal error; do not force-push, remove history or expose credentials.

## Optional portable host Git snapshot

The download also includes git-transfer/fred-control-study-history.bundle outside the project folder. It carries the prepared host commit on main, without .venv, credentials or your unreported Mac changes. Keep the existing Mac working project. If you want a separate copy of the prepared history for publishing, clone it into a NEW path:

```bash
git clone "$HOME/Downloads/fred-milestone-06/git-transfer/fred-control-study-history.bundle" \
  "$HOME/Projects/fred-control-study-github"
```

This new clone has the bundle as origin, which is not a GitHub remote. After checking `git remote -v`, remove only that bundle origin with `git remote remove origin`, then use the private publishing flow above from this new clone. Do not run this removal in your existing working project or overwrite an existing directory. Prefer publishing the working Mac project when preserving its local edits/history is important. The portable checkpoint is an alternative, not proof that GitHub received it.
