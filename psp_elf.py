import struct

# Utilidades para BOOT.BIN (ELF MIPS de PSP).
# OJO: el segmento cargable empieza en el offset 0x54 del archivo (tras la cabecera ELF),
# así que RAM = p_vaddr + (offset - p_offset), NO 0x08804000 + offset.


def load_boot(path):
    with open(path, "rb") as f:
        return bytearray(f.read())


def segment(data):
    """Devuelve (p_offset, p_vaddr, p_filesz) del primer PT_LOAD."""
    assert data[:4] == b"\x7fELF", "No es un ELF"
    phoff = struct.unpack_from("<I", data, 28)[0]
    phentsize, phnum = struct.unpack_from("<HH", data, 42)
    for i in range(phnum):
        p_type, p_offset, p_vaddr, _, p_filesz = struct.unpack_from("<5I", data, phoff + i * phentsize)
        if p_type == 1:
            return p_offset, p_vaddr, p_filesz
    raise ValueError("Sin segmento PT_LOAD")


def section(data, name):
    """Devuelve (offset, addr, size) de una sección por nombre."""
    shoff = struct.unpack_from("<I", data, 32)[0]
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", data, 46)
    strtab = struct.unpack_from("<6I", data, shoff + shstrndx * shentsize)[4]
    for i in range(shnum):
        n, _, _, addr, off, size = struct.unpack_from("<6I", data, shoff + i * shentsize)
        end = data.index(b"\x00", strtab + n)
        if data[strtab + n:end].decode() == name:
            return off, addr, size
    raise KeyError(name)


def file_to_ram(data, off):
    p_offset, p_vaddr, p_filesz = segment(data)
    assert p_offset <= off < p_offset + p_filesz, f"0x{off:X} fuera del segmento"
    return p_vaddr + off - p_offset


def ram_to_file(data, addr):
    p_offset, p_vaddr, p_filesz = segment(data)
    off = addr - p_vaddr + p_offset
    assert p_offset <= off < p_offset + p_filesz, f"RAM 0x{addr:08X} fuera del segmento"
    return off


def find_data_refs(data, addr):
    """Offsets (alineados a 4) donde aparece el puntero absoluto addr en Little-Endian."""
    needle = struct.pack("<I", addr)
    return [i for i in range(0, len(data) - 3, 4) if data[i:i + 4] == needle]


def read_cstr(data, off):
    return bytes(data[off:data.index(b"\x00", off)])
