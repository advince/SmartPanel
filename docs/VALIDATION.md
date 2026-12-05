# SmartPanel 1.0.0 — Hardware acceptance

Date: 2026-12-05. Target: Raspberry Pi 1, Raspberry Pi OS Trixie Lite, official DSI 7-inch 800×480 display. Results reported by the project owner; not independently reproduced by the assistant.

| Category | Test | Result |
|---|---|---|
| Installation | Upgrade from 0.7 | PASS |
| Installation | Preserve configuration | PASS |
| Installation | Preserve Google accounts and data | PASS |
| Boot | Autostart without login | PASS |
| Boot | SmartPanel splash | PASS |
| Boot | Silent boot | PASS |
| Boot | SSH reachable | PASS |
| Reliability | Crash recovery | PASS |
| Reliability | Watchdog recovery | PASS |
| Reliability | Journald logs | PASS |
| System | Touchscreen reboot | PASS |
| System | Touchscreen shutdown | PASS |
| System | Web reboot | PASS |
| System | Web shutdown | PASS |
| System | Rollback | PASS |
| Regression | Google Calendar | PASS |
| Regression | Weather | PASS |
| Regression | MQTT / smart home | PASS |
| Regression | Web configuration | PASS |
| Regression | Touchscreen | PASS |
| Regression | Power management | PASS |

**Total: 21/21 passed.** Scope is the tested installation, not all hardware variants. Known limitation: HTTP Basic authentication without logout; session authentication deferred to 1.1. CI tests are separate from hardware acceptance and do not replace it.
