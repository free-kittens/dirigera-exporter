# Dirigera Prometheus exporter

Reads the devices on an IKEA Dirigera hub over the local network and serves
them as Prometheus metrics on port 8000. People run the published image
(`ghcr.io/free-kittens/dirigera-exporter`) in their homes, next to Prometheus
and Grafana. The code is `app/main.py`; the README says what every metric and
setting means.

This project follows the free-kittens engineering baseline (BL-01 to BL-12).
Tim owns it and is accountable for it; the AI helps.

This file is for every AI assistant used here. `CLAUDE.md` only points to it.

## Commands

- Set up: `python3.15 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt -r requirements-dev.txt`
- Test: `pytest`
- Lint: `ruff check .`
- README banner: `python3 scripts/banner.py --check` (CI fails if the banner is out of date; `python3 scripts/banner.py` rewrites it)
- Build the image: `docker build -t dirigera-exporter .`
- Run locally: `cp .env.example .env`, fill in the hub and token, then `python app/main.py`
- Lock dependencies: edit `requirements.in` (or `requirements-dev.in`), then `uv pip compile requirements.in --universal --python-version 3.15 --generate-hashes -o requirements.txt`. Never edit `requirements.txt` by hand.
- Release: Tim pushes a `vX.Y.Z` tag on `main`, and `image.yml` publishes the image. Never tag or publish.

## Conventions

- Every change is a pull request. Never merge one and never push to `main`: Tim merges. Pull requests are squash-merged.
- Pull request titles and every commit subject follow Conventional Commits: `<type>(<scope>): <summary>`, with types feat, fix, docs, test, ci, build, refactor, perf, style, chore, revert. The `commits` check fails otherwise.
- Commit with the personal free-kittens identity. The `commits` check fails on an ikea.com address.
- New or changed logic in `app/` comes with unit tests in `tests/`, in the same pull request.
- GitHub Actions are pinned to a full commit SHA with the version in a comment (`uses: actions/checkout@<sha> # v7.0.1`), images to `name:version@sha256:...`, and Python packages with hashes in `requirements.txt`.
- Anything a user would notice goes in `CHANGELOG.md` under "Unreleased". Renaming or removing a metric or setting is a breaking change: say so there, because it breaks people's dashboards and alerts.
- Changing a metric or setting means updating the README's tables too.
- After a release, update `IMAGES` in `.github/workflows/sbom-scan.yml` to the new version and digest.
- Write "mold", not "mould".

## Privacy

The exporter runs in people's homes, so:

- Never commit `.env`, tokens or device dumps (`scripts/dump_devices.py` output). `.gitignore` and `.dockerignore` keep them out; don't work around them.
- No real data in tests, examples, issues or pull requests. Device and room names, serial numbers and the hub's location say a lot about a home, so make them up.
- The exporter only talks to the hub: no telemetry, analytics or update checks, and no dependency that adds them.

## Never

- Read, print or ask for the hub token or the contents of `.env`. They are in `.env` on the machine that runs the exporter, never in the repo.
- Merge a pull request, push to `main`, tag a release or publish an image.
- Skip, weaken or delete a failing test or check to make it pass. Say what failed and let Tim decide.
- Rename the `Lint and import` or `Build and test` jobs: the ruleset on `main` requires them by name.

## Decisions

- 2026-12-27: git stays out of the image, because it brought curl, Kerberos, LDAP and most of the image's known vulnerabilities.
- 2026-12-29: the dirigera client comes from PyPI with hashes rather than from a git commit, because pip can't check hashes for a git URL.
- 2026-12-29: the daily scan uses Grype and fails only on critical vulnerabilities with a fix, because a scanner that fails on every finding stays red over Debian issues nobody can fix.
- 2026-12-29: dependency licenses must be permissive (`.grant.yaml`), because the project is MIT licensed and published as an image. Copyleft licenses need Tim's decision. Only the Python packages are checked, not the base image's Debian packages.

## Lessons

- 2026-12-24: quotes around values in `.env` break `docker run --env-file` (Docker keeps them and the hub refuses the token), so examples have no quotes.
