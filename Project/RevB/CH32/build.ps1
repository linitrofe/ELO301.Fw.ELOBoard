param(
 [string]$Toolchain = "C:\MounRiver\MounRiver_Studio2\resources\app\resources\win32\components\WCH\Toolchain\RISC-V Embedded GCC\bin"
)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
 $gcc = Join-Path $Toolchain 'riscv-none-embed-gcc.exe'
 if (!(Test-Path $gcc)) { throw "No se encuentra $gcc. Indique -Toolchain <directorio bin del GCC RISC-V de WCH>." }
 New-Item -ItemType Directory -Force build | Out-Null
 $flags = @('-march=rv32imac','-mabi=ilp32','-msmall-data-limit=8','-msave-restore','-Os','-g',
 '-ffunction-sections','-fdata-sections','-fno-common','-fsigned-char','-std=gnu99','-Wall',
 '-DCH32V20x_D6','-DDAP_FW_V1',
 '-Isrc','-Isrc/USB_Device','-Isrc/UART','-IDAP/Include',
 '-Ivendor/Peripheral/inc','-Ivendor/Core')
 $sources = @(
 'src/main.c','src/delay.c','src/system_ch32v20x.c','src/UART/UART.c',
 'src/USB_Device/usb_desc.c','src/USB_Device/ch32v20x_usbfs_device.c',
 'DAP/Source/DAP.c','DAP/Source/DAP_vendor.c','DAP/Source/SW_DP.c',
 'vendor/Core/core_riscv.c','vendor/Startup/startup_ch32v20x_D6.S'
 )
 foreach ($unit in @('rcc','gpio','misc','dma','usart','tim','flash')) {
  $sources += "vendor/Peripheral/src/ch32v20x_$unit.c"
 }
 $objects = @()
 foreach ($source in $sources) {
  $obj = 'build/' + ($source -replace '[/\\]','_') + '.o'
  & $gcc @flags -c $source -o $obj
  if ($LASTEXITCODE) { throw "Error compilando $source" }
  $objects += $obj
 }
 & $gcc @flags @objects '-Tlink.ld' -nostartfiles '--specs=nano.specs' '--specs=nosys.specs' '-Wl,--gc-sections,-Map=build/ELOBoard-CMSIS-DAP.map,--print-memory-usage' -o build/ELOBoard-CMSIS-DAP.elf
 if ($LASTEXITCODE) { throw 'Error de enlace' }
 foreach ($format in @('ihex','binary')) {
  $ext = if ($format -eq 'ihex') { 'hex' } else { 'bin' }
  & (Join-Path $Toolchain 'riscv-none-embed-objcopy.exe') -O $format build/ELOBoard-CMSIS-DAP.elf "build/ELOBoard-CMSIS-DAP.$ext"
  if ($LASTEXITCODE) { throw 'Error generando imagen' }
 }
 & (Join-Path $Toolchain 'riscv-none-embed-size.exe') build/ELOBoard-CMSIS-DAP.elf
 Get-FileHash build/ELOBoard-CMSIS-DAP.bin -Algorithm SHA256 | Format-List
} finally { Pop-Location }

