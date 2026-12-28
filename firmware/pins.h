// Pin map for the 14 V isolated DC-DC controller (ESP32 DevKitC-style module, U1).
// Matches converter_*/…kicad_sch net labels. Used by main/main.c (not yet tested on hardware).
#pragma once
#define PIN_VSENSE   34   // ADC1, 14 V via 47k/10k divider
#define PIN_ISENSE   35   // ADC1, INA180A1 output
#define PIN_TSENSE   36   // ADC1, 10k NTC divider
#define PIN_OCP_N    39   // input: LOW = hardware over-current tripped
#define PIN_DRV_EN   13   // output: HIGH = request drivers enabled (OCP can still override)
// Scaling
#define VSENSE_DIV   (10.0f/(47.0f+10.0f))     // Vout = Vadc / VSENSE_DIV
#define ISENSE_V_PER_A (0.002f*20.0f)          // 2 mohm shunt x 20 V/V = 0.04 V/A
#define OCP_TRIP_V   (3.3f*10.0f/(8.2f+10.0f)) // ~1.81 V  => ~45 A
#define PIN_FAN      4    // output: PWM to Q10 (12 V fan)
#define PIN_CAN_TX   21   // SN65HVD230 TXD
#define PIN_CAN_RX   22   // SN65HVD230 RXD
// OCP_N is now the shared hardware fault line: LOW = over-current OR output over-voltage (~15.4 V).
