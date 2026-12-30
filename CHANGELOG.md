# Changelog

Images are published to `ghcr.io/free-kittens/dirigera-exporter`, tagged with
the version and `latest`. From 1.1.0 they are for `linux/amd64` and
`linux/arm64`; earlier versions are `linux/arm64` only.

## Unreleased

- Fixed: a device that is unpaired or renamed no longer keeps its old
  metrics. After each successful poll the exporter drops series it did not
  set again, so `dirigera_device_present` stops reporting a removed device
  as present. A hub that cannot be reached still keeps its last known
  metrics.
- Added: a Grafana dashboard for mold risk, `dashboards/motorhome-mold.json`.
  Import it in Grafana. The README explains what it shows.
- Added: a Grafana dashboard for everything the hub reports,
  `dashboards/dirigera-overview.json`: plugs, lights, temperature, humidity,
  batteries and a table of all devices.
- The README starts with an ANSI banner, built by `scripts/banner.py`. CI
  checks that it is up to date.
- Unit tests for plug detection and for turning what the hub reports into
  metrics, run by CI on every pull request. `pytest` runs them locally.
- Changed: every Python package is pinned with its hashes in
  `requirements.txt`. The dirigera library comes from PyPI as 1.6.1, the same
  code the image installed from its `main` branch until now, so two builds of
  the same commit install the same code. The build no longer needs git.
- Every morning CI scans the published image and the Python dependencies for
  known vulnerabilities and fails on critical ones that have a fix, and checks
  the dependencies' licenses against `.grant.yaml`. The SBOMs it makes are
  kept with the run for 90 days.

## 1.1.1 (2026-12-27)

- Added: each published image carries an SPDX SBOM listing what is inside it.
  See it with `docker buildx imagetools inspect ghcr.io/free-kittens/dirigera-exporter:<version> --format "{{ json .SBOM }}"`.
- Changed: the image no longer contains git, which was only needed to install
  the dirigera client. That takes out curl, Kerberos, LDAP and the rest of what
  git pulls in, with most of the image's known vulnerabilities, and makes the
  image about a third smaller.

## 1.1.0 (2026-12-24)

No changes to the exporter itself.

- Added: images for `linux/amd64` as well as `linux/arm64`. Pull requests
  build and test the image on both.
- Added: each published image has a signed build provenance attestation.
  Check it with `gh attestation verify`, as the README shows.
- The README now covers the metrics, the settings, creating a token with
  `generate-token`, quoting in `--env-file` and the known limits.
- CI runs Ruff, installs the requirements and imports the app on every pull
  request, and builds the image. Actions are pinned to commit SHAs and
  Dependabot keeps pip packages, the base image and actions up to date.
- Removed the stale SBOM files from the repository.
- Added a security policy (`SECURITY.md`).

## 1.0.0 (2026-12-20)

The first release. Reads devices, sensors and smart plugs from an IKEA
Dirigera hub, including power and energy use, and serves them on `/metrics`
(port 8000). The image leaves out `.env` and device dumps.
