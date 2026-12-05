# Validation and releases

Release 1.0.0: owner-reported 21/21 hardware tests passed (installation 3, boot 4, reliability 3, system management 5, regression 6). Run automated tests with `python3 -m unittest discover -s tests -v`. Test crash recovery with `sudo systemctl kill -s SIGKILL smartpanel`; watchdog with SIGSTOP instead, on a test system with SSH access. These tests are not regulatory certification. [Original validation report](../../VALIDATION.md). Next planned release: 1.1 web authentication.
