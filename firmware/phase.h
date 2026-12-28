#pragma once
#define PWM_PERIOD 800   // ticks at 80 MHz = 100 kHz
#define PWM_DEAD   20    // 250 ns, above the ~200 ns set by RDT
// Count to load into leg B's timer when leg A's passes zero, so that B lags A by duty x 180 deg.
// The result stays in (PERIOD/2, PERIOD), so a change never jumps over one of B's switching edges.
static inline unsigned phase_load(float duty) {
    if (!(duty > 0)) duty = 0;
    if (duty > 1) duty = 1;
    unsigned lag = (unsigned)(duty * (PWM_PERIOD / 2));
    if (lag < 2) lag = 2;
    if (lag > PWM_PERIOD / 2 - 2) lag = PWM_PERIOD / 2 - 2;
    return PWM_PERIOD - lag;
}
