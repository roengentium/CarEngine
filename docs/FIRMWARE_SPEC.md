# Firmware (firmware/)
The UCC28950 does switching, regulation, soft start and cycle-by-cycle limiting.
The ESP32 raises DRV_EN to run, latches faults (OCP_N low, >15.3 V, <11 V, >42 A, >100 C, bad sensor), drives the fan and reports over CAN.
DRV_EN low: gate drivers disabled and controller SS held low, so each restart soft-starts.
