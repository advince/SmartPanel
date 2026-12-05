# Validazione e release

Release 1.0.0: 21/21 test hardware superati secondo il proprietario (installazione 3, boot 4, affidabilità 3, gestione sistema 5, regressione 6). Test automatici: `python3 -m unittest discover -s tests -v`. Crash recovery: `sudo systemctl kill -s SIGKILL smartpanel`; watchdog con SIGSTOP al posto di SIGKILL, su sistema di test con SSH. Non costituiscono certificazione normativa. [Report originale](../../VALIDATION.md). Prossima release prevista: 1.1 autenticazione web.
