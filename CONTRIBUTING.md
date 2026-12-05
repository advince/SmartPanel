# Contributing

Use `main` for stable releases, `develop` for integration and `feature/<name>` or `fix/<name>` for changes. Open a pull request with scope, test evidence and migration notes. Keep changes small and avoid blocking the UI thread. Never commit live configurations, credentials, caches or backups; review staged changes before pushing.

## Local checks

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m compileall -q main.py authorize.py core services widgets
for f in *.sh; do bash -n "$f" || exit 1; done
node --check services/layout.js
```

Use `requirements-auth.txt` only when authorizing Google accounts on a desktop. Raspberry Pi deployment uses APT through install.sh. Test hardware behavior separately; see docs/VALIDATION.md. Update changelog and docs for behavior changes. Tag releases only after acceptance. Contributions are subject to the Apache License 2.0 (see [LICENSE](LICENSE)). Preserve applicable copyright and attribution notices.
