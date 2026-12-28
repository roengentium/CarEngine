# UCC28950 test board: bench test sheet
Board: 90 x 70 mm, 2 layers, 1.6 mm FR4, 1 oz. **12-16 V only; never connect it to a power stage or high voltage.**
Upload `testboard_gerbers.zip` to a board maker. Parts: `BOM.csv` (0805 resistors 1 %, capacitors 25 V or more, X7R; C0G for CF1 and CLF).
D1 and D2: the bar printed on the board is the cathode. Check every part against its datasheet before soldering; the footprints are hand-made and untested.

## Before power
- Fit JP2 and JP3 on pins 1-2. Leave JP1 (RUN) off.
- Turn both trimmers fully anticlockwise (0 V).
- Supply: 15.0 V, current limit 100 mA. The outputs swing to about 14 V.

## Steps (scope ground to J3 pin 7 or 8)
| # | Do | Expect |
|---|----|--------|
| 1 | Power on, RUN off | D2 lit, VREF 5.0 V, SS near 0 V, outputs A-F quiet |
| 2 | Fit RUN, scope SS | SS ramps over roughly 20 ms; A-D start |
| 3 | A with B, then C with D | about 100 kHz, about 50 % each, never both high, gaps roughly 280 ns |
| 4 | A with D | With FB low the two high times overlap almost fully (maximum power) |
| 5 | Turn RV1 slowly up | Near 14.1 V on JP2 pin 2, COMP falls and the A/D overlap shrinks, then pulses come in bursts or stop |
| 6 | RV1 back to 0. Raise RV2 past about 0.5 V on CS | E and F start switching (below this they are held off) |
| 7 | Keep raising RV2 | A/D overlap starts to shrink somewhere below 2 V |
| 8 | RV2 to 2.1 V or more | Current limit: outputs cut back, then repeated shutdown and restart (hiccup) |
| 9 | RV2 to 0, remove RUN | Outputs stop, SS drops to 0 V |

Record measured values next to each step. Stop if the supply current reaches its limit or any part gets hot.
The voltage loop is open here, so it integrates: small RV1 changes near 14.1 V swing COMP from end to end. That is normal.
A DC level on CS is not a real current waveform. This board does not test loop stability, the CT circuit, gate drivers or the power stage.
