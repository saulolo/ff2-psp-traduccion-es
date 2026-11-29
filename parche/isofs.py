"""Lectura y escritura mínima de ISO 9660 (SPEC 02).

Solo lo necesario para la ISO de PSP: PVD en el sector 16, registros de
directorio con extents únicos (sin multi-extent), nombres con ';1'.
"""
import os
import struct
import sys

SECTOR = 2048
PVD_LBA = 16


class IsoError(Exception):
    pass


class IsoEntry:
    __slots__ = ("path", "lba", "size", "record", "is_dir")

    def __init__(self, path, lba, size, record, is_dir):
        self.path = path        # ruta con '/', sin ';1'
        self.lba = lba          # sector inicial
        self.size = size        # bytes
        self.record = record    # offset absoluto del registro de directorio en la ISO
        self.is_dir = is_dir

    def __repr__(self):
        return f"IsoEntry({self.path!r}, lba={self.lba}, size={self.size})"


def _read_pvd(f):
    f.seek(PVD_LBA * SECTOR)
    pvd = f.read(SECTOR)
    if len(pvd) < SECTOR or pvd[0] != 1 or pvd[1:6] != b"CD001":
        raise IsoError("El archivo no es una ISO válida")
    return pvd


def _parse_record(buf, p):
    ln = buf[p]
    lba = struct.unpack_from("<I", buf, p + 2)[0]
    size = struct.unpack_from("<I", buf, p + 10)[0]
    flags = buf[p + 25]
    nlen = buf[p + 32]
    name = buf[p + 33:p + 33 + nlen]
    return ln, lba, size, flags, name


def _walk(f, lba, size, prefix, out):
    f.seek(lba * SECTOR)
    buf = f.read(size)
    pos = 0
    while pos < len(buf):
        if buf[pos] == 0:  # los registros no cruzan sectores: saltar al siguiente
            pos = (pos // SECTOR + 1) * SECTOR
            continue
        ln, elba, esize, flags, name = _parse_record(buf, pos)
        if name not in (b"\x00", b"\x01"):
            n = name.decode("latin-1").split(";")[0]
            path = prefix + n
            is_dir = bool(flags & 2)
            out[path.upper()] = IsoEntry(path, elba, esize, lba * SECTOR + pos, is_dir)
            if is_dir:
                _walk(f, elba, esize, path + "/", out)
        pos += ln


def list_entries(f):
    """Devuelve {RUTA_EN_MAYÚSCULAS: IsoEntry} de todos los archivos y directorios."""
    pvd = _read_pvd(f)
    _, lba, size, _, _ = _parse_record(pvd, 156)
    out = {}
    try:
        _walk(f, lba, size, "", out)
    except (struct.error, IndexError):
        raise IsoError("El archivo no es una ISO válida")
    return out


def find(f, path):
    """(lba, size, offset_del_registro) de una ruta, o IsoError si no existe."""
    e = list_entries(f).get(path.strip("/").upper())
    if e is None or e.is_dir:
        raise IsoError(f"No se encuentra {path} en la ISO")
    return e.lba, e.size, e.record


def read_file(f, path):
    lba, size, _ = find(f, path)
    f.seek(lba * SECTOR)
    return f.read(size)


def volume_sectors(f):
    return struct.unpack_from("<I", _read_pvd(f), 80)[0]


def _both32(v):
    return struct.pack("<I", v) + struct.pack(">I", v)


def _sectors(n):
    return (n + SECTOR - 1) // SECTOR


def write_iso(src_path, out_path, replacements, progress=None):
    """Copia src_path a out_path y sustituye archivos.

    replacements: {ruta: bytes | ruta_de_archivo_en_disco}.
    Si el archivo nuevo cabe en sus sectores originales, o es el último extent,
    se escribe en su sitio; si no, se añade al final alineado a 2048 B.
    Se actualizan LBA y tamaño (both-endian) del registro de directorio y el
    «volume space size» del PVD si la ISO crece. src_path no se modifica.
    """
    def size_of(v):
        return len(v) if isinstance(v, (bytes, bytearray)) else os.path.getsize(v)

    total_src = os.path.getsize(src_path)
    total_new = sum(size_of(v) for v in replacements.values())
    work = total_src + total_new
    done = 0

    def tick(n):
        nonlocal done
        done += n
        if progress:
            progress(min(1.0, done / work))

    with open(src_path, "rb") as src, open(out_path, "wb") as out:
        while True:
            chunk = src.read(1 << 20)
            if not chunk:
                break
            out.write(chunk)
            tick(len(chunk))

    with open(out_path, "r+b") as f:
        entries = list_entries(f)
        vol = volume_sectors(f)
        files = [e for e in entries.values() if not e.is_dir]
        last = max(files, key=lambda e: e.lba + _sectors(e.size))
        end = max(vol, _sectors(os.path.getsize(out_path)))  # siguiente sector libre

        for path, value in replacements.items():
            e = entries.get(path.strip("/").upper())
            if e is None or e.is_dir:
                raise IsoError(f"No se encuentra {path} en la ISO")
            new_size = size_of(value)
            if new_size <= _sectors(e.size) * SECTOR or e is last:
                lba = e.lba
            else:
                lba = end
            end = max(end, lba + _sectors(new_size))

            f.seek(lba * SECTOR)
            if isinstance(value, (bytes, bytearray)):
                f.write(value)
                tick(len(value))
            else:
                with open(value, "rb") as g:
                    while True:
                        chunk = g.read(1 << 20)
                        if not chunk:
                            break
                        f.write(chunk)
                        tick(len(chunk))
            pad = -new_size % SECTOR
            if pad:
                f.write(bytes(pad))

            f.seek(e.record + 2)
            f.write(_both32(lba) + _both32(new_size))

        if end > vol:
            f.seek(PVD_LBA * SECTOR + 80)
            f.write(_both32(end))
        f.truncate(max(end, vol) * SECTOR)
    if progress:
        progress(1.0)


if __name__ == "__main__":
    # Prueba manual: python parche/isofs.py <iso> [ruta…]
    import hashlib
    with open(sys.argv[1], "rb") as f:
        for p in sys.argv[2:] or [e.path for e in list_entries(f).values() if not e.is_dir]:
            data = read_file(f, p)
            lba, size, rec = find(f, p)
            print(f"{p:45} lba {lba:>7} {size:>11,} B  sha1 {hashlib.sha1(data).hexdigest()}")
