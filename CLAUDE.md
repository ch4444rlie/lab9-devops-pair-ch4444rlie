# CLAUDE.md — ADSP 31011 Week 9: run the final project like a product team

## What this folder is
A GitHub-only DevOps loop for the team's final-project repo: an Agile board (02_build_board.py), keyless
GitHub → Google Cloud login (01_gcp_github_link.sh), and one multi-stage workflow (.github/workflows/deliver.yml)
that ships lab9_portal/ (the Week 8 Governance Portal) through lint → test → build → dev → approval → prod → release.

## Facts the agent must not guess
- Repo, team and project come from env.sh (OWNER, REPO, TEAM, PROJECT, REGION). Read them; never invent them.
- The workflow reads repository VARIABLES: GCP_PROJECT, GCP_REGION, GCP_WIF_PROVIDER, GCP_SA_EMAIL, TEAM. There are no keys.
- Cloud Run services are <TEAM>-portal-dev and <TEAM>-portal-prod in REGION. Images: REGION-docker.pkg.dev/PROJECT/lab9/<TEAM>-portal.
- Portal users: olivia (owner), sam (steward), ana (US analyst), eva (EU analyst). RBAC masks email for analysts; ABAC limits eva to EU rows.

## How to work here
- Every change goes through a branch named for its issue (e.g. 21-version-endpoint) and a PR that says "Closes #N". Never push to main.
- Every behavior change comes with a test in lab9_portal/tests/. Run `ruff check lab9_portal` and `python -m pytest -q lab9_portal/tests` before suggesting a push.
- When a workflow run fails, read the failing step's log (`gh run view --log-failed`) and explain the cause in one paragraph before proposing a fix. The student makes the fix.
- Never approve a deployment, merge a PR, or change environment protection rules. Those are human decisions.
- Append what you were asked and what you produced to prompts.md.
