# idruide Secure Access: Sekoia.io playbook module

Device actions (lock, restart, lost mode, uninstall an app, wipe…) and compliance tags, run from Sekoia.io playbooks through the Secure Access hub. Setup: [CONFIGURE.md](CONFIGURE.md).

Standalone copy of `idruide/` in our `automation-library` fork, so Sekoia.io can import it (Integrations > Import my custom integration): keep both in step.

Each import needs a new version: bump it in `manifest.json` and `CHANGELOG.md`, commit, push to `main`, import again.

Tests: `uv run pytest` (Python 3.14).

## Detection rules

[rules/CATALOG.md](rules/CATALOG.md) lists the detection rules for idruide events. The correlation rules in `rules/correlation` are to be created by hand in Sekoia.io.
