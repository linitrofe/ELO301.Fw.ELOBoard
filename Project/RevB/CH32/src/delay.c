#include "debug.h"
/* Startup uses HSI -> PLL 144 MHz, no external crystal. */
void Delay_Us(uint32_t us) {
    while (us--) {
        for (volatile uint32_t n = 0; n < SystemCoreClock / 4000000U; ++n)
            __asm volatile ("nop");
    }
}
void Delay_Ms(uint32_t ms) { while (ms--) Delay_Us(1000); }
