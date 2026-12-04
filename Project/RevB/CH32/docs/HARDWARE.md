# Comparación de hardware con XIVN1987/DAPLink

Revisión realizada el 2 de diciembre de 2026 mediante Altium MCP sobre `ELOBoard.PrjPcb`, `DAPLINK.SchDoc` y `ELOBoard.PcbDoc`, en `ELO301.Private.Hw/2024/Main.board`. La compilación del proyecto informó cero hojas con modificaciones sin guardar. U501 es CH32V203G8R6; U200 tiene como número de parte STM32G0B1RBT6, aunque la referencia de su símbolo es STM32G0B1RET6.

La tarjeta puede estar basada en el repositorio, pero su asignación de pines no coincide con el firmware CH32V203 publicado. No se propone modificar el hardware: esta adaptación sigue sus conexiones reales.

| Función | Firmware/esquema de referencia | ELOBoard, según Altium |
|---|---|---|
| SWDIO hacia objetivo | PA0, `JTAG_TMS` | PA13, U501.28 -> U200.45, TP504, red `SWDIO` |
| SWCLK hacia objetivo | PA1, `JTAG_TCK` | PA14, U501.1 -> U200.46, TP503, red `SWCLK` |
| Reset de objetivo | PA4, `JTAG_RST`, activo bajo directo | PA8, U501.24 -> Q500.G, red `STM32_RST`; Q500.D -> U200.12, red `NRST` |
| USB D- | PA11, controlador USBD | PB6, U501.2 -> J500 A7/B7, red `USBCHA_N` |
| USB D+ | PA12, controlador USBD | PB7, U501.3 -> J500 A6/B6, red `USBCHA_P` |
| UART TX del adaptador | PA2 | PA2, U501.11 -> U200.20, TP502, `G0RX_CHTX` |
| UART RX del adaptador | PA3 | PA3, U501.12 -> U200.19, TP501, `G0TX_CHRX` |
| LED de estado | PA5, activo alto | PA9, U501.25 -> D500.K, activo bajo |
| BOOT0 del CH32 | Resistencia a GND | U501.4 -> J501.2, R505; J501.1 = +3.3V_DAP |
| Reset del CH32 | `SYS_RST` | U501.8 -> J503.1; J503.2 = GND |
| Entrada de modo | Sin equivalente en configuración usada | PA4, U501.15 -> J502.1; J502.2 = GND; firmware no la usa |

En el [esquema original preservado](reference-DAPLink.pdf), PA13/PA14 se llaman **SYS_SWD/SYS_SWC**: pertenecen a la interfaz para programar/depurar el propio adaptador. Los pines hacia el objetivo se llaman **JTAG_TMS/JTAG_TCK**, en PA0/PA1; se reutilizan para SWD según `DAP_config.h`. Confundir ambas parejas explicaría la diferencia de conexiones. No es posible determinar la intención histórica del diseño solamente a partir de estos archivos.

La conectividad completa consultada del PCB se preserva en [altium-connectivity.json](altium-connectivity.json). Los nombres GPIO y números de encapsulado se consultaron con `get_schematic_pins`; componentes con `get_project_components`; las redes con `get_net_connections`. El resultado corresponde a documentos de diseño, no a una medición de continuidad física.

Adaptaciones realizadas:

- SWD por GPIO en PA13/PA14, deshabilitando la interfaz SWJ propia del CH32 después de una espera de arranque. PA0/PA1 y los pines JTAG del diseño original no se configuran como salidas.
- Sustitución del controlador USB USBD de la referencia por USBFS/USBHD para PB6/PB7, manteniendo CMSIS-DAP v1 HID, informes de 64 bytes y una transacción pendiente anunciada.
- CDC sobre PA2/PA3 utilizando el ejemplo WCH, sin las salidas GPIO de prueba ni el USART de impresión del ejemplo.
- Reset invertido mediante PA8 en push-pull; se arranca con Q500 apagado. R503 mantiene la puerta a GND y el STM32 posee su propia red de reset.
- LED activo bajo en PA9, sin utilizar PA5. JTAG, SWO y timestamps se anuncian como no disponibles.
- Memoria de G8: 64 KiB flash / 20 KiB RAM; número de serie USB desde UID.

## Prueba pendiente en la tarjeta

1. Cargar el CH32 por ISP USB siguiendo el README, quitar BOOT0 y reiniciar.
2. Confirmar HID y CDC, desconectar/reconectar y comprobar enumeración nuevamente.
3. Alimentar el STM32, leer DPIDR con OpenOCD a 100 kHz y luego a 1 MHz.
4. Verificar con osciloscopio que `reset halt` lleva PA8 a alto y NRST del STM32 a bajo, y luego libera NRST.
5. Programar una aplicación conocida del STM32, verificar flash y ejecutar tras reset.
6. Probar CDC con una aplicación del STM32 que haga eco a 115200 8N1.
7. Verificar recuperación del CH32 colocando J501 y reiniciando con J503.

No se ha realizado ninguna de estas pruebas físicas durante la generación del firmware.
