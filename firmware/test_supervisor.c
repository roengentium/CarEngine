// gcc -Wall -Wextra -Werror supervisor.c test_supervisor.c -lm -o t && ./t
#include "supervisor.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>

static sv_in_t ok(float v) { return (sv_in_t){ .vout = v, .iout = 10, .temp_c = 30, .enable = true }; }
static sv_out_t run(sv_t *s, sv_in_t in, int n) { sv_out_t o = {0}; while (n--) o = sv_step(s, in); return o; }

int main(void) {
    sv_t s; sv_init(&s);
    assert(run(&s, ok(0), 10).drv_en && s.state == SV_STARTING);
    run(&s, ok(14), 2); assert(s.state == SV_RUN);
    run(&s, ok(10), 40); assert(s.state == SV_RUN);                       // short dip rides through
    run(&s, ok(10), 20); assert(s.fault == F_UNDERVOLT);
    assert(!run(&s, ok(14), 5).drv_en);                                   // stays latched
    sv_in_t off = ok(14); off.enable = false; run(&s, off, 1); assert(s.state == SV_IDLE);
    sv_init(&s); run(&s, ok(0), 300); assert(s.fault == F_UNDERVOLT);     // never starts

    struct { sv_in_t in; sv_fault_t f; } c[] = {
        {ok(15.4f), F_OVERVOLT}, {ok(14), F_OVERCURRENT}, {ok(14), F_OVERTEMP}, {ok(14), F_SENSOR}, {ok(14), F_HW}};
    c[1].in.iout = 43; c[2].in.temp_c = 101; c[3].in.temp_c = NAN; c[4].in.hw_fault = true;
    for (int i = 0; i < 5; i++) { sv_init(&s); assert(!run(&s, c[i].in, 1).drv_en && s.fault == c[i].f); }

    sv_in_t hot = ok(14); hot.temp_c = 60; sv_init(&s); assert(run(&s, hot, 1).fan > 0.5f);
    hot.temp_c = 47; assert(run(&s, hot, 1).fan > 0);
    hot.temp_c = 44; assert(run(&s, hot, 1).fan == 0);
    assert(fabsf(sv_ntc_celsius(1.65f) - 25) < 0.1f && isnan(sv_ntc_celsius(0)));
    uint8_t d[8]; sv_can_frame(&s, ok(14), d); assert(d[0] == 140 && d[1] == 0 && d[2] == 100);
    puts("all tests passed");
}
