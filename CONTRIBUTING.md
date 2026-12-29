# Contributing

Thanks for helping. Bug reports, questions, docs fixes and code are all
welcome, and you don't need to know Python to help: what the hub reports for a
device whose values don't show up is often the most useful thing there is.
`scripts/dump_devices.py` saves it, but the file holds your location, device
and room names and serial numbers, so remove them before attaching it.

## Where to start

- **Found a bug?** [Open an
  issue](https://github.com/free-kittens/dirigera-exporter/issues/new).
  Include the image version, the hub's firmware version, which devices are
  affected and the exporter's log (with device names and the token removed).
- **Missing something?** [Open an
  issue](https://github.com/free-kittens/dirigera-exporter/issues/new) and
  describe what you'd like to see. For a larger change, ask before writing the
  code, so we can agree on the approach first.
- **Found a security problem?** Don't open an issue. See
  [SECURITY.md](SECURITY.md).
- **A problem with the hub or a device itself?** That's for IKEA, not this
  repo.

## Setting up

The [Development section of the README](README.md#development) shows how to
run the exporter locally. Before opening a pull request, run the same checks
as CI:

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
python -m compileall -q .
(cd app && python -c "import main")
docker build -t dirigera-exporter .
```

If you work with an AI assistant, [AGENTS.md](AGENTS.md) has this repo's
conventions and rules in a form it reads. Keep it up to date when they change.

## Making a change

1. Fork the repo (or branch, if you have write access) and create a branch.
2. Make the change. New or changed logic comes with unit tests in `tests/`,
   using made-up devices (see the privacy rules below). Check the change
   against a real hub if you have one, and say in the pull request which
   devices you tried.
3. If users will notice the change, add it to `CHANGELOG.md` under
   "Unreleased" (add the heading if it isn't there), and update the README if
   a metric or setting changes. Renaming or removing a metric breaks people's
   dashboards and alerts, so say so in the changelog.
4. Run the checks above.
5. Open a pull request. CI runs Ruff (with `ruff.toml`), installs the
   requirements with the Python version from the Dockerfile, checks that the
   app imports, runs the unit tests and builds the image. Pull requests are squash-merged, so the
   title becomes the commit on `main`. Titles and commit messages follow
   [Conventional Commits](https://www.conventionalcommits.org):
   `fix: retry when the API answers 503`, `docs: explain the settings`. A
   `feat` leads to a minor release, a `fix` to a patch release.

GitHub Actions are pinned to a full commit hash, with the version as a
comment: `uses: actions/checkout@<40-character hash> # v7.0.1`. Keep new ones
pinned the same way. Dependabot proposes updates.

Python packages are pinned too, with their hashes. Add or remove a dependency
in `requirements.in`, never in `requirements.txt`, and regenerate the lock
file with [uv](https://docs.astral.sh/uv/):

```bash
uv pip compile requirements.in --universal --python-version 3.15 --generate-hashes -o requirements.txt
```

## Privacy rules

The exporter runs in people's homes, so a pull request that breaks one of
these won't be merged:

- **Never commit `.env`, tokens or device dumps.** `.gitignore` and
  `.dockerignore` keep them out, so don't work around them.
- **No real data in tests, examples or issues.** Device and room names, serial
  numbers and the hub's location say a lot about a home, so make them up.
- **Only talk to the hub.** The exporter makes no other requests: no
  telemetry, analytics or update checks, and no dependency that adds them.

## Versions and releases

Releases use [Semantic Versioning](https://semver.org) and are tagged
`vMAJOR.MINOR.PATCH` on `main`. A renamed or removed metric or setting is a
breaking change and bumps the major version. The tag's workflow publishes the
image to `ghcr.io/free-kittens/dirigera-exporter`, and each tag gets a GitHub
release whose notes are its changelog entry. After a release, point `IMAGES` in
`.github/workflows/sbom-scan.yml` at the new version and its digest, so the
daily scan checks what people run.

## License

By contributing you agree that your contribution is licensed under the [MIT
license](LICENSE), like the rest of the project.
