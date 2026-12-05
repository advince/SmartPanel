# Hardware e display

Baseline validata: Raspberry Pi 1, DSI ufficiale 7 pollici 800 × 480, Trixie Lite. Altri modelli non sono certificati da questi test. Verifica `ls /dev/dri` e `ls /sys/class/backlight`. KMSDRM richiede Mesa EGL e accesso ai dispositivi video/render/input. La rotazione touch è separata (`touch_rotate` nello YAML). Non modificare alla cieca gli overlay funzionanti. Configura i permessi backlight per il dispositivo reale; non eseguire tutta l’app come root.
