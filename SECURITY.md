# Security

## Reporting a problem

Please don't report security problems in public issues.

Use GitHub's private reporting instead: go to the
[Security tab](https://github.com/free-kittens/dirigera-exporter/security)
and choose **Report a vulnerability**. Only the maintainer sees the report.

Say what the problem is, how to reproduce it and which versions are affected.
You'll get an answer within a week. Once a fix is released, the advisory is
published and you're credited unless you'd rather not be.

## Supported versions

Only the latest release gets security fixes.

## Running the exporter

The Dirigera token controls your whole home, so treat it like a password: keep it
in `.env` or your container settings, never in an image or in Git. `/metrics`
has no login, and your device names say a lot about your home, so keep the
exporter on your own network.
