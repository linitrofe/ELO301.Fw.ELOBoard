"""Validate linked USB descriptors and image/vector bounds; no extra packages."""
import pathlib
import struct

root = pathlib.Path(__file__).resolve().parents[1]
elf = (root / "build/ELOBoard-CMSIS-DAP.elf").read_bytes()
image = (root / "build/ELOBoard-CMSIS-DAP.bin").read_bytes()
assert elf[:6] == b"\x7fELF\x01\x01", "Expected little-endian ELF32"
header = struct.unpack_from("<16sHHIIIIIHHHHHH", elf)
assert header[2] == 243, "Expected RISC-V"
shoff, shsize, shnum = header[6], header[11], header[12]
sections = [struct.unpack_from("<10I", elf, shoff + i * shsize) for i in range(shnum)]
symbols = {}
for section in sections:
    if section[1] != 2:
        continue
    strings_section = sections[section[6]]
    strings = elf[strings_section[4]:strings_section[4] + strings_section[5]]
    for offset in range(section[4], section[4] + section[5], section[9]):
        name, addr, size, info, other, index = struct.unpack_from("<IIIBBH", elf, offset)
        end = strings.find(b"\0", name)
        symbols[strings[name:end].decode()] = (addr, size, index)

def data(name):
    address, size, index = symbols[name]
    section = sections[index]
    offset = section[4] + address - section[3]
    return elf[offset:offset + size]

device = data("MyDevDescr")
assert len(device) == 18 and device[7] == 64
assert device[8:12] == bytes.fromhex("280d0402")
config = data("MyCfgDescr")
assert len(config) == int.from_bytes(config[2:4], "little") == 107
assert config[4] == 3 and config[7] & 0x80
interfaces, endpoints = [], []
offset = 0
while offset < len(config):
    length, kind = config[offset:offset + 2]
    assert length >= 2
    desc = config[offset:offset + length]
    if kind == 4:
        interfaces.append((desc[2], desc[5]))
    if kind == 5:
        endpoints.append((desc[2], desc[3], int.from_bytes(desc[4:6], "little")))
    offset += length
assert offset == len(config)
assert interfaces == [(0, 2), (1, 10), (2, 3)]
assert endpoints == [(0x81, 3, 64), (2, 2, 64), (0x83, 2, 64), (0x84, 3, 64), (4, 3, 64)]
report = data("MyHIDReportDesc")
assert len(report) == config[91] == 34
assert bytes.fromhex("95408102") in report and bytes.fromhex("95409102") in report
for name in ("MyLangDescr", "MyManuInfo", "MyProdInfo", "MySerNumInfo"):
    value = data(name)
    assert value[0] == len(value) and value[1] == 3, name
assert "CMSIS-DAP" in data("MyProdInfo")[2:].decode("utf-16le")
assert len(image) <= 65536
assert symbols["_eusrstack"][0] <= 0x20005000
vector = symbols["_vector_base"][0]
irq = symbols["USBFS_IRQHandler"][0]
assert int.from_bytes(image[vector + 59 * 4:vector + 60 * 4], "little") == irq
assert symbols["SystemCoreClock"][1] == 4
assert int.from_bytes(data("SystemCoreClock"), "little") == 144000000
print(f"OK: RISC-V, USB HID+CDC, 64-byte reports, UID serial, USBFS IRQ, 144 MHz, {len(image)} bytes")
