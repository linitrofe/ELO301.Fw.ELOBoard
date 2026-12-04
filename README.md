# ELO301.Fw.ELOBoard

Repositorio de firmware para la tarjeta **ELOBoard** del proyecto ELO301. Contiene los proyectos de la revisión **RevB**, tanto para el microcontrolador principal STM32 como para el CH32 que actúa como interfaz USB de programación, depuración y comunicación serie.

## Objetivo

- Desarrollar y probar las aplicaciones del **STM32G0B1RBT6** de la tarjeta. La aplicación actual, `ELOBoard LED`, conmuta un LED y envía `Hello world!!!` por LPUART1 cada 200 ms.
- Mantener el firmware del **CH32V203G8R6**, que implementa un adaptador **CMSIS-DAP v1 sobre USB HID** para programar y depurar el STM32 por SWD, además de un puente USB CDC a UART.
- Reunir las configuraciones de compilación y depuración, las referencias de hardware y las instrucciones de puesta en marcha.

## Estructura

```text
Project/
└── RevB/                           # Firmware de la revisión B
    ├── CH32/                       # Adaptador CMSIS-DAP y puente serie USB
    │   ├── src/                    # Aplicación, configuración DAP, USB y UART
    │   ├── DAP/                    # Motor CMSIS-DAP
    │   ├── vendor/                 # SDK WCH: núcleo, periféricos y arranque
    │   ├── docs/                   # Conectividad y referencias de hardware
    │   ├── tools/                  # Verificación de la imagen compilada
    │   ├── build/                  # Imágenes BIN/HEX, ELF, mapa y checksums
    │   ├── build.ps1               # Script de compilación con GCC RISC-V de WCH
    │   ├── link.ld                 # Distribución de memoria del CH32
    │   └── README.md               # Compilación, carga y uso del adaptador
    └── STM32/
        └── ELOBoard LED/           # Aplicación de ejemplo para el STM32
            ├── Core/              # Código fuente y cabeceras de la aplicación
            ├── Drivers/           # CMSIS y controladores STM32G0 HAL
            ├── STM32CubeIDE/      # Proyecto del IDE, arranque y scripts de enlace
            ├── ELOBoard LED.ioc    # Configuración de STM32CubeMX
            ├── wch_daplink_stm32g0.cfg  # Configuración OpenOCD del adaptador
            └── OPENOCD.md          # Instrucciones de programación y depuración
```

## Por dónde empezar

- **STM32:** importar el proyecto de `Project/RevB/STM32/ELOBoard LED/STM32CubeIDE` en STM32CubeIDE. Consultar la [guía de OpenOCD](Project/RevB/STM32/ELOBoard%20LED/OPENOCD.md) para depurarlo con el CH32 de la tarjeta.
- **CH32:** seguir el [README del adaptador](Project/RevB/CH32/README.md) para recompilar con el toolchain WCH de MounRiver Studio, cargar el firmware y utilizar CMSIS-DAP y el puerto serie.
- **Hardware:** consultar la [documentación de conexiones y validación](Project/RevB/CH32/docs/HARDWARE.md).

Las guías de cada proyecto documentan el alcance de las verificaciones realizadas y las pruebas pendientes sobre la tarjeta física.
