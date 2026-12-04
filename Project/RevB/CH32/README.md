# ELOBoard RevB - CMSIS-DAP para CH32V203G8R6

Firmware para U501 (CH32V203G8R6, QSOP28) que permite programar y depurar U200 (STM32G0B1RBT6) por SWD desde USB J500. Implementa CMSIS-DAP v1 sobre HID y un puerto CDC hacia USART2 del CH32. No requiere cristal externo: HSI + PLL a 144 MHz, USB a 48 MHz. No implementa unidad de disco, programación arrastrando archivos, JTAG ni SWO.

## Imagen lista para cargar

- `build/ELOBoard-CMSIS-DAP.hex`: imagen Intel HEX, con direcciones.
- `build/ELOBoard-CMSIS-DAP.bin`: imagen binaria, comienza en flash `0x00000000`.
- `build/ELOBoard-CMSIS-DAP.elf` y `.map`: símbolos y distribución de memoria.

La compilación utiliza 14 568 bytes de flash y 7 924 bytes de RAM, incluyendo 4 KiB de pila reservada, de los 64 KiB / 20 KiB del G8. La imagen es propia de esta adaptación; no es el binario precompilado del repositorio original.

**Estado de validación:** compilación y enlace realizados con GCC RISC-V de WCH 8.2.0, sin advertencias. Verificados sobre el ELF los descriptores USB, tamaños de informes, número de interfaces y endpoints, vector USBFS, reloj y límites de memoria. No se ha cargado en una placa física ni verificado todavía la enumeración USB o la programación del STM32. Ejecutar la prueba de puesta en marcha antes de dar por validado el conjunto.

## Cargar el CH32 por USB ISP (método recomendado)

Utilizar **WCHISPTool**, disponible en [WCH](https://www.wch.cn/downloads/WCHISPTool_Setup_exe.html). Se programa el CH32, no el STM32, en esta etapa. El manual oficial WCH indica que el ISP admite PB6/PB7; ver [fuente oficial](https://github.com/openwch/ch32v20x/blob/main/EVT/PUB/CH32V20x%20Evaluation%20Board%20Reference-EN.pdf), sección 5.

1. Desconectar la alimentación. Colocar un puente en **J501**: pin 1 = `+3.3V_DAP`, pin 2 = `BOOT0`. El puente pone BOOT0 a nivel alto. J502 es una entrada de modo y no se usa para entrar al ISP.
2. Conectar J500 al computador mediante un cable USB de datos. Si la placa ya estaba alimentada por otra fuente, aplicar un pulso de reset al CH32 cerrando y abriendo **J503**: pin 1 = `CH32_NRST`, pin 2 = GND. BOOT0 debe estar alto durante el reset.
3. Abrir WCHISPTool, seleccionar la familia CH32V20x, el modelo **CH32V203G8** y descarga **USB**. Instalar el controlador ISP de WCH si el programa lo solicita. Verificar que detecta el chip antes de descargar.
4. Seleccionar `build/ELOBoard-CMSIS-DAP.hex`. Ejecutar descarga con verificación. Si se utiliza el `.bin`, seleccionar inicio de flash `0x00000000`; preferir el HEX para evitar ambigüedad de dirección. No cambiar protección de lectura ni bytes de opciones para esta carga.
5. Quitar el puente de J501. R505 mantiene BOOT0 bajo. Reiniciar con J503 o quitar y reconectar alimentación.
6. Al arrancar, el dispositivo debe aparecer como **ELOBoard CMSIS-DAP v1** y como un puerto serie CDC. HID utiliza el controlador del sistema; para CDC utilizar `usbser` en Windows. No sustituir el controlador HID por WinUSB.

Para actualizar o recuperar el CH32, repetir el mismo procedimiento con J501. El firmware libera el puerto de depuración propio del CH32 para usar PA13/PA14 hacia el STM32, por lo que **el ISP USB es la vía de recuperación prevista**. Existe una espera aproximada de un segundo al inicio antes de liberar esos pines.

## Alternativa con WCH-Link

WCH-Link en modo RISC-V puede programar un CH32 sin firmware mediante PA13/PA14, pero aquí esos pines están conectados también al STM32. Si se utiliza esta alternativa, mantener el STM32 en reset mediante su red `NRST` (TP301) y compartir GND; conectar SWDIO del WCH-Link a TP504/U501.28 y SWCLK a TP503/U501.1, con referencia de 3.3 V. Evitar dos fuentes que alimenten simultáneamente la misma línea. Descargar el HEX con la utilidad WCH-LinkUtility. Si no logra conectar porque la aplicación ya reutilizó los pines, volver al ISP USB. No confundir J503 (reset del CH32) con TP301 (reset del STM32).

## Usar el adaptador para programar el STM32

Consultar el [README del STM32](../STM32/README.md) para las instrucciones de compilación, programación y depuración con el adaptador CH32 de la tarjeta.

## Recompilar

Instalar MounRiver Studio con el GCC RISC-V de WCH. El script usa la instalación encontrada en este computador; se puede indicar otra carpeta `bin`:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
# Otra instalación:
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -Toolchain "C:\ruta\RISC-V Embedded GCC\bin"
py -3 tools/verify_image.py
```

Se requieren `riscv-none-embed-gcc`, `objcopy` y `size` del toolchain WCH. La compilación no descarga dependencias. `link.ld` selecciona 64 KiB de flash y 20 KiB de RAM; startup y macro de dispositivo corresponden a `CH32V20x_D6`, que también incluye al G8.

## Verificación de hardware y procedencia

Ver [docs/HARDWARE.md](docs/HARDWARE.md) para la comparación de señales, las evidencias extraídas mediante Altium MCP y las diferencias respecto de la referencia.

Base: [XIVN1987/DAPLink, CH32V203](https://github.com/XIVN1987/DAPLink/tree/2614f93b2f43044c6cbc4d5834bf311052ec390d/CH32V203), commit `2614f93b2f43044c6cbc4d5834bf311052ec390d`. Se conservan el motor CMSIS-DAP y la configuración de reloj, adaptando GPIO y transporte USB. El controlador de referencia utiliza USBD en PA11/PA12; la tarjeta utiliza USBFS/USBHD en PB6/PB7, por lo que el transporte y CDC derivan del ejemplo oficial WCH `USB/USBFS/DEVICE/SimulateCDC-HID`.

SDK WCH: [openwch/ch32v20x](https://github.com/openwch/ch32v20x/tree/b375bbbc7dfe8642d6fb7c17e6d3207ee1c3c9c1), commit `b375bbbc7dfe8642d6fb7c17e6d3207ee1c3c9c1`. Se preservan avisos de autoría y condiciones de uso. `LICENSE` corresponde a DAPLink (MIT); `LICENSE-APACHE-2.0.txt` acompaña los archivos CMSIS-DAP. Los archivos WCH indican uso con microcontroladores WCH.

Se conserva VID/PID de desarrollo de la referencia: `0D28:0204`. No constituye una asignación USB propia para distribución comercial. El número de serie se obtiene del UID de 96 bits del CH32.
