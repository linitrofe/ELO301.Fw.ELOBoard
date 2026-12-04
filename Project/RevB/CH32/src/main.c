#include "DAP.h"
#include "debug.h"
#include "ch32v20x_usbfs_device.h"
#include "UART.h"
extern volatile uint8_t dap_rx_ready;
extern uint8_t dap_request[64];
static uint8_t response[64] __attribute__((aligned(4)));
int main(void) {
    /* Allow a debugger to attach before PA13/14 become target SWD pins. */
    Delay_Ms(1000);
    DAP_Setup();
    RCC_Configuration();
    TIM2_Init();
    UART2_Init(1, DEF_UARTx_BAUDRATE, DEF_UARTx_STOPBIT, DEF_UARTx_PARITY);
    USB_Serial_Init();
    USBFS_RCC_Init();
    USBFS_Device_Init(ENABLE);
    while (1) {
        if (USBFS_DevEnumStatus) {
            UART2_DataRx_Deal();
            UART2_DataTx_Deal();
            if (dap_rx_ready && !USBFS_Endp_Busy[DEF_UEP4]) {
                memset(response, 0, sizeof(response));
                DAP_ExecuteCommand(dap_request, response);
                NVIC_DisableIRQ(USBFS_IRQn);
                if (USBFS_DevEnumStatus && dap_rx_ready) {
                    USBFS_Endp_DataUp(DEF_UEP4, response, 64, DEF_UEP_CPY_LOAD);
                    dap_rx_ready = 0;
                    USBFSD->UEP4_RX_CTRL = (USBFSD->UEP4_RX_CTRL & ~USBFS_UEP_R_RES_MASK) | USBFS_UEP_R_RES_ACK;
                }
                NVIC_EnableIRQ(USBFS_IRQn);
            }
        }
    }
}
void TIM2_IRQHandler(void) __attribute__((interrupt("WCH-Interrupt-fast")));
void TIM2_IRQHandler(void) {
    Uart.Rx_TimeOut++;
    Uart.USB_Up_TimeOut++;
    TIM2->INTFR = (uint16_t)~TIM_IT_Update;
}
