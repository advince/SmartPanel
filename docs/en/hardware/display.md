# Hardware and display

Validated baseline: Raspberry Pi 1, official DSI 7-inch 800 × 480, Trixie Lite. Other models are not certified by these tests. Check `ls /dev/dri` and `ls /sys/class/backlight`. KMSDRM needs Mesa EGL and access to video/render/input devices. Touch rotation is separate from display rotation (`touch_rotate` in YAML). Do not change working boot overlays blindly. Configure backlight permissions for the actual device; do not run the whole application as root.
