// ESP32 supervisor for the 14 V DC-DC (UCC28950 does the switching). NOT tested on hardware.
// BOOT button (GPIO0) toggles run/stop. CAN ID 0x300 carries telemetry at 10 Hz.
#include <math.h>
#include <stdio.h>
#include "driver/gpio.h"
#include "driver/ledc.h"
#include "driver/twai.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_task_wdt.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "pins.h"
#include "supervisor.h"

#define PIN_BUTTON 0

static adc_oneshot_unit_handle_t adc;
static adc_cali_handle_t cali;

static void io_init(void) {
    gpio_reset_pin(PIN_DRV_EN); gpio_set_level(PIN_DRV_EN, 0); gpio_set_direction(PIN_DRV_EN, GPIO_MODE_OUTPUT);
    gpio_set_direction(PIN_OCP_N, GPIO_MODE_INPUT);
    gpio_set_direction(PIN_BUTTON, GPIO_MODE_INPUT); gpio_set_pull_mode(PIN_BUTTON, GPIO_PULLUP_ONLY);

    adc_oneshot_unit_init_cfg_t u = { .unit_id = ADC_UNIT_1 };
    ESP_ERROR_CHECK(adc_oneshot_new_unit(&u, &adc));
    adc_oneshot_chan_cfg_t ch = { .atten = ADC_ATTEN_DB_12, .bitwidth = ADC_BITWIDTH_12 };
    const adc_channel_t chans[] = { ADC_CHANNEL_6, ADC_CHANNEL_7, ADC_CHANNEL_0 };   // GPIO34, 35, 36
    for (int i = 0; i < 3; i++) ESP_ERROR_CHECK(adc_oneshot_config_channel(adc, chans[i], &ch));
    adc_cali_line_fitting_config_t lf = { .unit_id = ADC_UNIT_1, .atten = ADC_ATTEN_DB_12, .bitwidth = ADC_BITWIDTH_12 };
    ESP_ERROR_CHECK(adc_cali_create_scheme_line_fitting(&lf, &cali));

    ledc_timer_config_t lt = { .speed_mode = LEDC_LOW_SPEED_MODE, .duty_resolution = LEDC_TIMER_10_BIT,
                               .timer_num = LEDC_TIMER_0, .freq_hz = 25000, .clk_cfg = LEDC_AUTO_CLK };
    ledc_channel_config_t lc = { .gpio_num = PIN_FAN, .speed_mode = LEDC_LOW_SPEED_MODE,
                                 .channel = LEDC_CHANNEL_0, .timer_sel = LEDC_TIMER_0 };
    ESP_ERROR_CHECK(ledc_timer_config(&lt));
    ESP_ERROR_CHECK(ledc_channel_config(&lc));

    twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT(PIN_CAN_TX, PIN_CAN_RX, TWAI_MODE_NORMAL);
    twai_timing_config_t t = TWAI_TIMING_CONFIG_500KBITS();
    twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
    ESP_ERROR_CHECK(twai_driver_install(&g, &t, &f));
    ESP_ERROR_CHECK(twai_start());
}

static float read_volts(adc_channel_t c) {
    int sum = 0, raw, mv;
    for (int i = 0; i < 4; i++) { if (adc_oneshot_read(adc, c, &raw) != ESP_OK) return NAN; sum += raw; }
    if (adc_cali_raw_to_voltage(cali, sum / 4, &mv) != ESP_OK) return NAN;
    return mv / 1000.0f;
}

static void can_send(const sv_t *s, sv_in_t in) {
    twai_status_info_t st;
    if (twai_get_status_info(&st) != ESP_OK) return;
    if (st.state == TWAI_STATE_BUS_OFF) { twai_initiate_recovery(); return; }
    if (st.state == TWAI_STATE_STOPPED) { twai_start(); return; }
    twai_message_t m = { .identifier = 0x300, .data_length_code = 8 };
    sv_can_frame(s, in, m.data);
    twai_transmit(&m, 0);   // never block the control loop
}

void app_main(void) {
    io_init();
    sv_t s; sv_init(&s);
    bool run = false;
    int held = 0;
    uint32_t n = 0;
    vTaskPrioritySet(NULL, configMAX_PRIORITIES - 2);
    ESP_ERROR_CHECK(esp_task_wdt_add(NULL));   // a hung loop resets the chip, releasing DRV_EN
    TickType_t wake = xTaskGetTickCount();

    for (;;) {
        vTaskDelayUntil(&wake, 1);
        esp_task_wdt_reset();
        if (gpio_get_level(PIN_BUTTON)) held = 0;
        else if (++held == 30) run = !run;     // 30 ms debounce, one toggle per press

        sv_in_t in = { .vout = read_volts(ADC_CHANNEL_6) / VSENSE_DIV,
                       .iout = read_volts(ADC_CHANNEL_7) / ISENSE_V_PER_A,
                       .temp_c = sv_ntc_celsius(read_volts(ADC_CHANNEL_0)),
                       .hw_fault = !gpio_get_level(PIN_OCP_N),
                       .enable = run };
        sv_out_t o = sv_step(&s, in);
        gpio_set_level(PIN_DRV_EN, o.drv_en);
        ledc_set_duty(LEDC_LOW_SPEED_MODE, LEDC_CHANNEL_0, (uint32_t)(o.fan * 1023));
        ledc_update_duty(LEDC_LOW_SPEED_MODE, LEDC_CHANNEL_0);

        if (++n % 100 == 0) can_send(&s, in);
        if (n % 1000 == 0)
            printf("state=%d fault=%d vout=%.2f iout=%.2f temp=%.1f\n",
                   s.state, s.fault, in.vout, in.iout, in.temp_c);
    }
}
