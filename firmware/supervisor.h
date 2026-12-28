// Supervisor for the UCC28950 board: enable, fault latch, fan, CAN frame.
// Regulation and cycle-by-cycle limiting are done by the UCC28950 in hardware.
// Call sv_step() every 1 ms.
#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef enum { SV_IDLE, SV_STARTING, SV_RUN, SV_FAULT } sv_state_t;
typedef enum { F_NONE, F_HW, F_OVERVOLT, F_UNDERVOLT, F_OVERCURRENT, F_OVERTEMP, F_SENSOR } sv_fault_t;

typedef struct {
    float vout, iout, temp_c;
    bool hw_fault;   // OCP_N low
    bool enable;     // operator run request; dropping it re-arms after a fault
} sv_in_t;

typedef struct { bool drv_en; float fan; } sv_out_t;

typedef struct {
    sv_state_t state; sv_fault_t fault;
    float fan;
    uint32_t ms, uv_ms;
} sv_t;

#define SV_VMAX      15.3f   // software trip, below the ~15.4 V hardware trip
#define SV_VMIN      11.0f
#define SV_IMAX      42.0f
#define SV_TMAX      100.0f
#define SV_START_MS  200     // controller soft start is about 18 ms
#define SV_UV_MS     50

void sv_init(sv_t *s);
sv_out_t sv_step(sv_t *s, sv_in_t in);
float sv_ntc_celsius(float vadc);   // 3V3 -> NTC -> TSENSE -> 10k; NAN if open/short
void sv_can_frame(const sv_t *s, sv_in_t in, uint8_t d[8]);
