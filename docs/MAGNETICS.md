# 96 V board magnetics: first design (calculated, not wound or measured)
Basis: 82-110 V in, 14.3 V at the rectifier output, 36 A, 100 kHz primary.

## T1 (8 : 2+2)
- Core: ETD49, 3C95 or N87, ungapped, Ae 211 mm2, with its bobbin.
- Primary: 8 turns litz, about 2.1 mm2 (e.g. 270 x 0.1 mm).
- Secondary: 2 + 2 turns copper foil, 0.3 x 25 mm, centre tap. Interleave as 1/2 S, P, 1/2 S.
- Insulate primary to secondary with at least 3 layers of polyester tape and margin, or use triple-insulated litz.
- 286 uVs per half cycle in regulation: B peak 85 mT. Worst case 440 uVs: 130 mT.
- Secondary rms about 25 A per half (3.4 A/mm2). DC copper loss about 1.2 W; AC loss will be higher.
- Accept if: ratio 4:1 each half, leakage <= 1.5 uH, hipot primary-secondary 1.5 kVdc.

## LR1
1.5 uH total including T1 leakage, 15 A peak without saturating. Measure leakage first, then make up the difference (short LR1 if none is needed). Calculated duty at 82 V including this loss: 0.76 (limit 0.80).

## L1
Coilcraft SER2915H-332KL: 3.3 uH, Isat 62 A (10% drop), Irms 30 A (40 C rise). Ripple 10.4 A pk-pk at 110 V. At 36 A it runs beyond its 40 C rating: measure temperature.

## Other
CBLK1: 4.7 uF 250 V polypropylene, >= 10 A rms (about 7 V pk-pk ripple). RSH1: Bourns CSS2H-2512K-2L00F (5 W at 70 C). CT1: Pulse PA1005.100NL (1:100, 20 A, 1 kV rms; 96 V board only).

Footprints for T1, LR1, L1, CT1 and CBLK1 are still placeholders: draw them from the parts before layout.

## Rev G note
CT1 now sits between VBUS and the bridge. Mark T1 dots on pins 1 and 3. Output capacitors: 4 x 100 uF plus 2 x 470 uF.
