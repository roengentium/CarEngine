#include "supervisor.h"
#include <math.h>

void sv_init(sv_t *s) { *s = (sv_t){ .state = SV_IDLE }; }

static void go(sv_t *s, sv_state_t st) { s->state = st; s->ms = 0; s->uv_ms = 0; }
static void trip(sv_t *s, sv_fault_t f) { s->fault = f; go(s, SV_FAULT); }
static float clampf(float x, float lo, float hi) { return x < lo ? lo : x > hi ? hi : x; }

static sv_fault_t check(sv_in_t in) {
    if (!isfinite(in.vout) || !isfinite(in.iout) || !isfinite(in.temp_c)) return F_SENSOR;
    if (in.hw_fault) return F_HW;
    if (in.vout > SV_VMAX) return F_OVERVOLT;
    if (in.iout > SV_IMAX) return F_OVERCURRENT;
    if (in.temp_c > SV_TMAX) return F_OVERTEMP;
    return F_NONE;
}

sv_out_t sv_step(sv_t *s, sv_in_t in) {
    sv_out_t o = {0};
    s->ms++;
    // fan: on above 50 C, full at 80 C, off below 45 C; full on a bad sensor
    float t = in.temp_c;
    if (!isfinite(t)) s->fan = 1;
    else if (t >= 50 || (s->fan > 0 && t > 45)) s->fan = clampf(0.4f + (t - 50) * 0.02f, 0.4f, 1);
    else s->fan = 0;
    o.fan = s->fan;

    if (s->state == SV_FAULT) {              // latched until the run request is removed
        if (!in.enable) { s->fault = F_NONE; go(s, SV_IDLE); }
        return o;
    }
    if (!in.enable) { go(s, SV_IDLE); return o; }
    sv_fault_t f = check(in);
    if (f) { trip(s, f); return o; }

    if (s->state == SV_IDLE) go(s, SV_STARTING);
    else if (s->state == SV_STARTING) {
        if (in.vout >= SV_VMIN) go(s, SV_RUN);
        else if (s->ms > SV_START_MS) { trip(s, F_UNDERVOLT); return o; }
    } else {
        s->uv_ms = in.vout < SV_VMIN ? s->uv_ms + 1 : 0;
        if (s->uv_ms > SV_UV_MS) { trip(s, F_UNDERVOLT); return o; }
    }
    o.drv_en = true;
    return o;
}

float sv_ntc_celsius(float v) {
    if (!(v > 0.05f && v < 3.25f)) return NAN;
    float r = 10000.0f * (3.3f - v) / v;               // assumes B = 3950: match your NTC
    return 1.0f / (1.0f / 298.15f + logf(r / 10000.0f) / 3950.0f) - 273.15f;
}

static void put16(uint8_t *d, float x) {
    uint16_t v = (uint16_t)(int16_t)(isfinite(x) ? clampf(x, -3000, 3000) * 10 : -32768.0f);
    d[0] = v & 0xFF; d[1] = v >> 8;
}
// bytes: vout, iout, temp (int16 LE, x10; -32768 = invalid), state, fault
void sv_can_frame(const sv_t *s, sv_in_t in, uint8_t d[8]) {
    put16(d, in.vout); put16(d + 2, in.iout); put16(d + 4, in.temp_c);
    d[6] = s->state; d[7] = s->fault;
}
