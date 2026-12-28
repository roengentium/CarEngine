# Converter schematics + PCBs (rev B)

Folders `converter_96V/` and `converter_Leaf400V/` each contain: `.kicad_sch`, `.kicad_pcb`, `.kicad_pro`, `fp-lib-table`, `CarEngineGen.pretty/` (footprints), netlist, BOM, and `*_placement.png`.
Open the `.kicad_pcb` or `.kicad_sch` from inside its own folder so `${KIPRJMOD}` finds the footprint library.
Regenerate: copy your `CarEngine.kicad_pcb` next to the script (used as the KiCad-10 file header) and run `python3 tools/gen_converter.py <output_dir>`.

## What changed since rev A
- Hardware over-current protection: LM393 comparator (U8) trips at ~1.8 V on ISENSE (~45 A); the fault pulls EN_G low through D5, Q8 turns off, DRV_DIS goes high and the drivers shut down. The MCU can also read OCP_N.
- Real UCC21520DW pinout (checked against TI SLUSCJ9): both VCCI pins, DT pin with RDT/CDT dead-time network, DIS bypass, bootstrap diode + series resistor.
- Real INA180A1 pinout, RECOM R-78E3.3-0.5 style 3.3 V regulator, ESP32 DevKitC header pin numbers.
- Input TVS (D6), sync-rect and bridge gate pull-downs, 6 PWM/SR pull-downs.
- Every symbol now has a real footprint (project-local library), and the PCB references the same symbols by UUID.

## PCB status (honest)
- **Pours added (rev C):** B.Cu zones PGND (primary half) and SGND (secondary half), 40 stitching vias on each board that tie every SMD ground pad to its pour (short F.Cu stubs, 0.8/0.4 mm vias). THT ground pads connect through thermal reliefs. Pour clearance 0.5 mm (96 V) / 2.0 mm (Leaf). Pour edges sit 2.0 mm (96 V) / 4.5 mm (Leaf) either side of the barrier centreline, so pour-to-pour spacing is 4 / 9 mm.
- Zones are saved unfilled: in KiCad press **B** (Fill all zones) after opening. The zone block uses KiCad-10 name-based nets; I could not test it in KiCad 10. If KiCad refuses the file, open `*_nopour_backup.kicad_pcb` instead and draw the two zones by hand (polygons are the two region outlines on Dwgs.User).
- Remaining unrouted: all signal and power nets other than ground (ratsnest only).
- Placed, ground poured, not routed. 88/89 footprints on the board with nets assigned, outline, 4 mounting holes, barrier marking, and region outlines on Dwgs.User. Placement check: no courtyard overlaps, everything inside the board.
- Board size: 96 V 170x126 mm, Leaf 200x140 mm, 2 layers. Primary left, secondary right, barrier in the middle; T1, U2/U3 (UCC21520), U6 (bias module), CY1 (Y-cap) straddle it by design.
- To do in KiCad: set net classes (wide tracks for VBUS, SW*, SEC*, VOUT*; clearance rules for the HV nets), route, run DRC. 36 A nets (SEC_CT, VOUT_RAW, VOUT, SGND) need heavy copper or bus bars, not normal traces.
- Primary<->secondary spacing: bare regions are 4 mm (96 V) / 10 mm (Leaf) apart. Package-limited crossings: UCC21520DW pads 7.3 mm apart (package creepage spec is 8 mm: verify), bias module and Y-cap as listed in the check output. The Leaf board needs a proper creepage/clearance review for your applicable standard before any HV test.
- Placement is a functional first pass (gate drive near drivers, sync-rect near T1); tighten the switching loops during layout.

## Placeholders you must resolve
- T1 (custom transformer), L1, Lr, film caps, F1: footprints are generic pad patterns.
- U6 isolated bias module: pad order is a placeholder; match the module you pick.
- ESP32 footprint assumes a 38-pin DevKitC-style board with 25.4 mm row spacing; check yours.
- NC_CMP2 (second comparator output) is intentionally unconnected: expect an ERC note.
- Nothing here has been opened in KiCad, ERC'd, DRC'd or simulated. The `.kicad_pro` is minimal: if it misbehaves, delete it and let KiCad create one.

## Rev D (2026-12-26): circuit fixes, both boards
1. D6 (TVS) was drawn anode to VBUS. A unidirectional part fitted to that drawing would short the input. Now cathode to VBUS.
2. U8 (LM393) ran from 3.3 V, so the ~1.81 V trip point was above its guaranteed input common-mode range. Now powered from VCTRL; outputs still pull up to 3.3 V.
3. Sync-rectifier drivers stayed enabled during a fault or disable. New Q9 pulls U4 ENA/ENB low whenever DRV_DIS is high.
4. RDIS1 10k -> 1k. Simulated DRV_DIS rise to 2 V after a trip: 9.3 us -> 0.95 us (simplified model, excludes comparator and driver delay).
5. New COCP1 (1 nF) on OCP_N, to filter the short glitches ESP32 GPIO39 can show when the ADC powers up.

Checked: KiCad 7 netlist export (of a back-dated copy of each schematic) matches PCB pad nets; generator courtyard check clean.
Not done: ERC/DRC in KiCad 10, routing, power-stage simulation, hardware test.

Still open: OCP is not latched in hardware (see FIRMWARE_SPEC.md); OCP senses output current only, so it does not catch primary shoot-through; RSH1 (3 W) dissipates ~2.6 W at 36 A and ~4 W at 45 A, so use a higher-rated shunt.

## Rev E: added features, both boards
- Output over-voltage trip (~15.4 V calculated) on the second half of U8, sharing the OCP_N fault line.
- D7 green LED (3.3 V present), D8 red LED (hardware fault; lit only while the fault is present, not latched).
- J4 fan output, 12 V, <= 0.5 A (Q10, D9 flyback), IO4.
- J5 CAN port (U9 SN65HVD230), IO21 TX / IO22 RX; RTERM1 only if at the end of the bus. Use on your own bus, not wired straight into vehicle CAN. No bus ESD protection fitted.
- firmware/supervisor.c: soft start, voltage loop, fault latch, fan, CAN frame. Host tests pass. PI gains untuned; no ESP32 hardware layer (MCPWM, ADC, TWAI) yet.
- Placement: J4, J5 and the CAN/fan parts landed where space allowed. Move connectors to board edges and group parts before routing.

## Rev F
CT1 in series with T1 primary, rectified (D10-D13, RB1) into U10, sharing OCP_N (~18 A peak, calculated). L1, RSH1, CT1 part numbers; T1, LR1, CBLK1 values from MAGNETICS.md. Firmware: under-voltage needs 50 ms persistence; duty is shed on overshoot; gains revised.

## Rev G
UCC28950 replaces ESP32 PWM. See BUILD_STATUS.md. Sections above that describe ESP32 switching, CT1 in series with T1, U10 or D10-D13 are superseded.
