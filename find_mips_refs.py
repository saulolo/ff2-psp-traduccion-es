import struct
import sys

from psp_elf import file_to_ram, find_data_refs, load_boot, section

BOOT_PATH = "BOOT.BIN"

# Opcodes MIPS que usan el inmediato bajo (%lo) tras un LUI
LO_OPCODES = {
    0x09: "addiu", 0x0D: "ori",
    0x20: "lb", 0x21: "lh", 0x23: "lw", 0x24: "lbu", 0x25: "lhu",
    0x28: "sb", 0x29: "sh", 0x2B: "sw",
}
WINDOW = 0x400  # distancia máxima entre lui y su instrucción %lo


def hi_lo(addr, opcode):
    """%hi ajustado: addiu/lw suman el inmediato con signo; ori no."""
    if opcode == 0x0D:
        return addr >> 16, addr & 0xFFFF
    return ((addr + 0x8000) >> 16) & 0xFFFF, addr & 0xFFFF


def find_hilo_refs(data, addr):
    """Pares (off_lui, off_lo, mnemónico) que construyen addr en .text."""
    text_off, _, text_size = section(data, ".text")
    hits = []
    for opcode, name in LO_OPCODES.items():
        hi, lo = hi_lo(addr, opcode)
        last_lui = {}  # registro -> offset del último lui con ese hi
        for i in range(text_off, text_off + text_size, 4):
            w = struct.unpack_from("<I", data, i)[0]
            op = w >> 26
            if op == 0x0F and (w & 0xFFFF) == hi:
                last_lui[(w >> 16) & 31] = i
            elif op == opcode and (w & 0xFFFF) == lo:
                rs = (w >> 21) & 31
                if rs in last_lui and i - last_lui[rs] <= WINDOW:
                    hits.append((last_lui[rs], i, name))
    return sorted(hits)


def patch_hilo(data, lui_off, lo_off, new_addr):
    """Reescribe los inmediatos de un par lui/%lo para que construyan new_addr."""
    lo_word = struct.unpack_from("<I", data, lo_off)[0]
    hi, lo = hi_lo(new_addr, lo_word >> 26)
    lui_word = struct.unpack_from("<I", data, lui_off)[0]
    struct.pack_into("<I", data, lui_off, (lui_word & 0xFFFF0000) | hi)
    struct.pack_into("<I", data, lo_off, (lo_word & 0xFFFF0000) | lo)


def main(offsets):
    data = load_boot(BOOT_PATH)
    for off in offsets:
        ram = file_to_ram(data, off)
        print(f"\n-> Offset 0x{off:06X} (RAM 0x{ram:08X})")
        for ref in find_data_refs(data, ram):
            print(f"   [dato] puntero de 32 bits en 0x{ref:06X}")
        for lui_off, lo_off, name in find_hilo_refs(data, ram):
            print(f"   [asm ] lui en 0x{lui_off:06X} + {name} en 0x{lo_off:06X}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python find_mips_refs.py 0x280C00 [0x280C30 ...]")
        sys.exit(1)
    main([int(a, 16) for a in sys.argv[1:]])
