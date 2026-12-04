# Firmware STM32 de ELOBoard RevB

La carpeta `ELOBoard LED` contiene la aplicación de ejemplo para el STM32G0B1RBT6: conmuta un LED y envía `Hello world!!!` por LPUART1 cada 200 ms.

## Compilar, programar y depurar

1. Importar el proyecto de `ELOBoard LED/STM32CubeIDE` en STM32CubeIDE y compilarlo.
2. Seguir la [guía de programación y depuración con OpenOCD](ELOBoard%20LED/OPENOCD.md), que describe la configuración de STM32CubeIDE con el adaptador CH32 de la tarjeta y el ciclo de alimentación necesario tras programar por primera vez un STM32 en blanco.

Para preparar o actualizar el adaptador, consultar el [README del CH32](../CH32/README.md).
