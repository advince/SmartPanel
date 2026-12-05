# Sicurezza e licenze

La 1.0 usa HTTP Basic senza logout né TLS. Mantieni il server su loopback con tunnel SSH o LAN fidata isolata; non esporlo direttamente a Internet. Proteggi token OAuth, credenziali MQTT, cache calendario e backup. Usa ACL del broker e TLS ove configurato. Apache-2.0 si applica a SmartPanel, non ai servizi o dipendenze esterni. La distribuzione commerciale richiede valutazione legale, sicurezza e conformità hardware separate. Autenticazione a sessioni prevista per 1.1, non implementata.
