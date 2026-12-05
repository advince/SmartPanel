# SmartPanel — Meteo

Manuale v0.5.7 (modulo meteo v0.4.1 e navigazione v0.4.2). Provider Open-Meteo, senza API key per l'uso personale non commerciale.

## Utilizzo nell'app

Il widget nell'intestazione mostra temperatura e condizioni correnti. Toccarlo per aprire Meteo: temperatura percepita, umidità, vento, cinque giorni di previsioni con min/max e probabilità massima giornaliera di precipitazioni. Il pulsante Aggiorna richiede un nuovo download; l'orologio riporta alla Home.

### Cambiare comune

1. Toccare la rotellina → Meteo → Cerca comune.
2. Digitare `INVERIGO` (almeno due caratteri) con la tastiera virtuale e premere Cerca.
3. Consultare i risultati, verificare provincia/regione quando disponibili e premere Salva sul comune corretto. Le frecce scorrono i risultati.
4. Tornare alla pagina Meteo: il servizio richiede subito le nuove previsioni.

La ricerca è limitata all'Italia, fino a 20 risultati, quattro visibili per volta. La tastiera dispone di lettere, spazio, cancellazione e backspace. Non è possibile impostare manualmente coordinate o intervallo dall'app.

## Configurazione YAML

Nel file `~/smartpanel/config.yaml`, aggiungere o modificare la sezione:

```yaml
weather:
  location: Inverigo
  latitude: 45.7381
  longitude: 9.2188
  timezone: Europe/Rome
  refresh_interval: 900
```

| Parametro | Default nel codice | Significato |
|---|---|---|
| location | Milano | Etichetta visualizzata |
| latitude | 45.4642 | Latitudine decimale |
| longitude | 9.19 | Longitudine decimale |
| timezone | Europe/Rome | Fuso richiesto al provider |
| refresh_interval | 900 | Secondi tra richieste, minimo 60 |

Le coordinate di Inverigo sono quelle usate nella configurazione precedente; per ottenere quelle restituite dal geocoder usare la ricerca in app. Modificare insieme nome e coordinate: il nome da solo non cambia le previsioni.

## Priorità delle impostazioni

All'avvio `data/weather_location.json` prevale sui campi omonimi dello YAML. Il touchscreen salva questo file senza modificare `config.yaml`. Esempio:

```json
{"location":"Inverigo","latitude":45.7381,"longitude":9.2188,"timezone":"Europe/Rome"}
```

Per tornare alla configurazione YAML, fermare SmartPanel e, se presente, rinominare il file delle preferenze:

```bash
cd ~/smartpanel
mv data/weather_location.json data/weather_location.json.bak
nano config.yaml
python3 -u main.py
```

Se l'app è gestita da systemd, fermarla prima con `sudo systemctl stop smartpanel` e riavviarla con `sudo systemctl start smartpanel` anziché avviare una seconda istanza.

## Cache e architettura

- `data/weather.json`: ultima risposta, associata a coordinate e fuso; viene caricata solo se corrisponde alla località configurata.
- `data/weather_location.json`: località scelta da touchscreen.
- `services/weather.py`: thread per previsioni e thread per geocoding, richieste HTTP asincrone rispetto alla UI.
- `widgets/weather.py`, `widgets/forecast.py`, `widgets/settings.py`: widget e configurazione.

La cache consente di mostrare l'ultima previsione anche offline; non è un dato live. Cambiando comune lo stato visualizzato viene azzerato in attesa della nuova risposta. L'orario mostrato nella pagina Meteo è il timestamp dei dati correnti restituito dal provider, non necessariamente l'ora di download.

## Diagnostica

- Comune errato: verificare `weather_location.json` prima dello YAML.
- Nessun risultato: verificare rete, digitazione e filtro Italia; provare una parte del nome.
- Offline: verificare DNS e accesso HTTPS a `api.open-meteo.com` e `geocoding-api.open-meteo.com`; premere Aggiorna.
- Cache non valida: fermare l'app, rinominare `data/weather.json` e riavviare. La località salvata resta invariata.
- Non sono previste notifiche di allerta, previsioni orarie o cambio unità dall'app.

## Riferimenti

[Forecast API](https://open-meteo.com/en/docs) · [Geocoding API](https://open-meteo.com/en/docs/geocoding-api) · [Condizioni di utilizzo](https://open-meteo.com/en/terms).

## Configurazione web (v0.6.4)
Pagina Meteo: ricerca e selezione immediata. Impostazioni: coordinate, timezone e intervallo; le preferenze della località prevalgono sullo YAML.
