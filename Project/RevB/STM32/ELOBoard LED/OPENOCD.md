# Depurar ELOBoard LED con el CH32 de la tarjeta

`wch_daplink_stm32g0.cfg` adapta la configuración original de Downloads al STM32G0B1RBT6 de este proyecto y al firmware CMSIS-DAP v1 HID generado en `../../CH32`. Mantiene conexión bajo reset, SWD a 500 kHz y los tiempos de reset originales. Selecciona explícitamente HID y VID/PID `0D28:0204`.

## STM32CubeIDE

1. Importar el proyecto de la carpeta `STM32CubeIDE` y compilarlo.
2. En **Run > Debug Configurations**, crear o editar una configuración de **STM32 C/C++ Application** para `ELOBoard LED`.
3. En **Debugger**, seleccionar **OpenOCD** y el uso de un archivo de configuración definido por el usuario. Seleccionar `wch_daplink_stm32g0.cfg`, ubicado en la carpeta superior a `STM32CubeIDE`. Si admite variables de workspace, la ruta es `${workspace_loc:/ELOBoard LED/../wch_daplink_stm32g0.cfg}`. También se puede seleccionar mediante su ruta absoluta.
4. Utilizar el ELF generado por la compilación de este proyecto. El archivo CFG no fija una ruta al ELF: CubeIDE realiza la carga y la conexión GDB.
5. Alimentar tanto el STM32 como el CH32, conectar J500 y arrancar el CH32 normalmente, sin puente BOOT0 en J501. Iniciar Debug.

La inversión de PA8/Q500 se resuelve dentro del firmware CH32. No agregar inversión adicional en OpenOCD. J503 reinicia el CH32; el reset del objetivo se realiza por Q500 hacia NRST del STM32.

## Primera programación del STM32 en blanco

Al programar el STM32 por primera vez, con el MCU en blanco, la sesión de debug no va a funcionar inmediatamente después de la carga. Una vez finalizada la programación, cerrar la sesión y realizar un **ciclo completo de alimentación (power cycle)** de la tarjeta: desconectar todas sus fuentes de alimentación y volver a conectarlas. Después de este ciclo se pueden iniciar las sesiones de debug desde STM32CubeIDE. Un reset no sustituye este ciclo de alimentación.
