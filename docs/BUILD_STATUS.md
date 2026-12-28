# Build status (rev G, UCC28950): NOT ready to power
## Changed
- U11 UCC28950 (peak current mode) drives U2/U3 (OUTA-D) and U4 (OUTE/F). Gate-driver input supply moved to 12 V to match its outputs.
- CT1 moved to the DC bus feed (datasheet Figure 7-3), so it also sees leg shoot-through.
- Q11 holds SS low whenever drivers are disabled. COUT6, COUT7 (2 x 470 uF) added.
## Check on the bench BEFORE bus voltage
1. Remove the ESP32 module and feed 3.3 V to the DRV_EN pad from U5's output (the firmware would otherwise fault with no output voltage). Power J2 with a current-limited 12 V. No bus voltage.
2. Scope OUTA/B and OUTC/D: about 100 kHz, complementary, about 280 ns gaps. Gate pins of Q1-Q4 the same. OUTE/F stay low with no load current.
3. Transformer dots: T1 pin 1 and pin 3 (S1) must be same polarity. OUTE drives Q5 (on S1), OUTF drives Q6 (on S2). Wrong polarity shorts the secondary once synchronous rectification starts.
4. CT1: pin 3 must go positive when current flows from VBUS (pin 1) to the bridge (pin 2).
## Assumed, so measure and recalculate (tools/design28950.py)
T1 magnetising inductance 240 uH; output capacitance 1340 uF with 5 mohm ESR; CT ratio 1:100.
## Simulation (firmware/sim/pcm.py), 96 V board only
Instant steps up to 2-36 A stay within 12.9-15.0 V at 82-110 V. The model omits burst mode, ringing, noise, saturation and start-up. The 15.4 V hardware trip has only about 0.4 V margin.
The Leaf board has its own current-sense resistors but has not been simulated, and its transformer is not designed.
## Still open
Placement and routing; footprints for T1, LR1, L1, CT1, CBLK1; remaining part numbers; Leaf gate-driver creepage (7.3 mm); independent isolation review; bring-up per TEST_PLAN.md.
