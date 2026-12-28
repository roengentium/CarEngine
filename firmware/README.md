# Supervisor firmware (ESP-IDF 5.3, ESP32), UCC28950 board
Status: compiles; host tests pass. Never run on a chip or power stage.

    idf.py set-target esp32 && idf.py build flash monitor
    gcc -Wall -Wextra -Werror supervisor.c test_supervisor.c -lm -o t && ./t
    python3 sim/pcm.py     # load-step model of the analog control loop

The ESP32 only sets DRV_EN, watches for faults, drives the fan and sends CAN (ID 0x300, 500 kbit/s).
BOOT button starts and stops; after a fault press once to re-arm and again to start.
Flash with J2 removed: USB and U5 must not both feed the module's 3V3 pin.
