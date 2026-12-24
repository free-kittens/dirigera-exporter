# Changelog

Images are published to `ghcr.io/free-kittens/dirigera-exporter` for
`linux/arm64`, tagged with the version and `latest`.

## Unreleased

No changes to the exporter or the image.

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
