# Amministrazione web

Abilita esplicitamente il server:

```yaml
web:
  enabled: true
  bind: 127.0.0.1
  port: 8080
```

Usa il tunnel SSH: `ssh -L 8080:127.0.0.1:8080 USER@PANEL`, poi apri `http://localhost:8080`. Utente `admin`; password in `data/web_password.txt`. Il bind LAN è facoltativo ma HTTP non è cifrato. Nessun logout nella 1.0. Disponibili configurazione, layout, dispositivi, calendari, meteo, backup e comandi di sistema. Riavvia dopo modifiche YAML. [Manuale completo](../../WEB_ADMIN.md).
