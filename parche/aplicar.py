"""Aplica ff2_es.patch a la ISO USA original y genera una ISO nueva (SPEC 02).

Uso: python parche/aplicar.py <iso_original> <iso_salida>

No depende del repo: solo de isofs.py, delta.py y ff2_es.patch (junto a este
script o incrustado por PyInstaller). La ISO original nunca se modifica.
"""
import hashlib
import json
import os
import shutil
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import isofs  # noqa: E402
from delta import apply_delta  # noqa: E402

MAGIC = b"FF2ESPAT"
FORMAT_VERSION = 1
ARCV_ALIGN = 0x800
CHUNK = 1 << 20


class PatchError(Exception):
    """Error con mensaje para el usuario."""


def resource(name):
    """Ruta a un recurso junto al script o dentro del .exe de PyInstaller."""
    base = getattr(sys, "_MEIPASS", HERE)
    return os.path.join(base, name)


def load_patch(path=None):
    with open(path or resource("ff2_es.patch"), "rb") as f:
        raw = f.read()
    if raw[:8] != MAGIC:
        raise PatchError("El archivo de parche está dañado")
    ver, mlen = struct.unpack_from("<II", raw, 8)
    if ver != FORMAT_VERSION:
        raise PatchError(f"Versión de parche no soportada: {ver}")
    manifest = json.loads(raw[16:16 + mlen].decode("utf-8"))
    blocks = raw[16 + mlen:]

    def block(ref):
        return zlib.decompress(blocks[ref["pos"]:ref["pos"] + ref["len"]])

    return manifest, block


def _sha1_region(f, offset, size, progress=None):
    h = hashlib.sha1()
    f.seek(offset)
    left = size
    while left:
        chunk = f.read(min(CHUNK, left))
        if not chunk:
            break
        h.update(chunk)
        left -= len(chunk)
        if progress:
            progress(1 - left / size)
    return h.hexdigest()


def _sha1_file(path, progress=None):
    with open(path, "rb") as f:
        return _sha1_region(f, 0, os.path.getsize(path), progress)


def _sub(progress, a, b, text):
    """Callback de progreso para el tramo [a, b] del total."""
    if not progress:
        return None
    return lambda x: progress(a + (b - a) * x, text)


# --------------------------------------------------------------------------- ARCV

def _read_toc(f):
    f.seek(0)
    header = f.read(64)
    if header[:4] != b"ARCV":
        raise PatchError("ff2_data.bin no es un contenedor ARCV")
    count = struct.unpack_from("<I", header, 4)[0]
    toc = {}
    for i in range(count):
        e = f.read(64)
        name = e[8:56].split(b"\x00")[0].decode("latin-1")
        toc[name] = (0x40 + 64 * i, *struct.unpack_from("<II", e, 0))
    return toc


def _build_arcv(iso, lba, size, files, block, out_path, progress=None):
    """Reconstruye ff2_data.bin en out_path con la misma lógica que arcv.patch()."""
    with open(out_path, "wb") as g:
        iso.seek(lba * isofs.SECTOR)
        left = size
        while left:
            chunk = iso.read(min(CHUNK, left))
            g.write(chunk)
            left -= len(chunk)
            if progress:
                progress(0.8 * (1 - left / size))
    with open(out_path, "r+b") as f:
        toc = _read_toc(f)
        ordered = sorted(toc.values(), key=lambda t: t[1])
        next_start = {off: (ordered[i + 1][1] if i + 1 < len(ordered) else None)
                      for i, (_, off, _) in enumerate(ordered)}
        f.seek(0, os.SEEK_END)
        end = f.tell()
        for name, info in files.items():  # mismo orden que arcv.patch: sorted(mod_files)
            if name not in toc:
                raise PatchError(f"ff2_data.bin no contiene {name}")
            entry, off, sz = toc[name]
            f.seek(off)
            src = f.read(sz)
            if hashlib.sha1(src).hexdigest() != info["src_sha1"]:
                raise PatchError(f"{name} dentro de ff2_data.bin no es el original")
            data = apply_delta(src, block(info["delta"]))
            if hashlib.sha1(data).hexdigest() != info["out_sha1"]:
                raise PatchError(f"Error al reconstruir {name}")
            room = (next_start[off] or end) - off
            if len(data) > room:
                off = (end + ARCV_ALIGN - 1) & ~(ARCV_ALIGN - 1)
                end = (off + len(data) + ARCV_ALIGN - 1) & ~(ARCV_ALIGN - 1)
            f.seek(off)
            f.write(data)
            f.seek(entry)
            f.write(struct.pack("<II", off, len(data)))
            f.seek(entry + 56)
            f.write(struct.pack("<I", len(data)))
        f.seek(0, os.SEEK_END)
        if f.tell() % ARCV_ALIGN:
            f.write(bytes(ARCV_ALIGN - f.tell() % ARCV_ALIGN))
        total = f.tell()
        f.seek(8)
        f.write(struct.pack("<II", total, total))
    if progress:
        progress(1.0)


# --------------------------------------------------------------------------- aplicación

def apply_patch(iso_in, iso_out, progress=None, patch_path=None):
    """Genera iso_out traducida a partir de iso_in. Lanza PatchError con un mensaje claro."""
    manifest, block = load_patch(patch_path)
    boot_m, arcv_m = manifest["boot"], manifest["arcv"]
    boot_path = next(p for p in manifest["iso_inputs"] if p != arcv_m["target"])

    if not os.path.isfile(iso_in):
        raise PatchError("No se encuentra la ISO de entrada")
    if os.path.abspath(iso_out).lower() == os.path.abspath(iso_in).lower() or (
            os.path.exists(iso_out) and os.path.samefile(iso_in, iso_out)):
        raise PatchError("La ISO de salida no puede ser la misma que la original")

    tmp_data = iso_out + ".ff2_data.tmp"
    created = False
    try:
        with open(iso_in, "rb") as iso:
            # 1) Validar (0 – 25 %)
            if progress:
                progress(0.0, "Comprobando la ISO…")
            try:
                entries = isofs.list_entries(iso)
            except isofs.IsoError:
                raise PatchError("El archivo no es una ISO válida")
            needed = list(manifest["iso_inputs"]) + boot_m["targets"]
            missing = [p for p in needed if p.upper() not in entries]
            if missing:
                raise PatchError("Esta no es la ISO USA original esperada de Final Fantasy II "
                                 f"({manifest['disc_id']}): falta {missing[0]}")

            boot_e = entries[boot_path.upper()]
            iso.seek(boot_e.lba * isofs.SECTOR)
            boot = iso.read(boot_e.size)
            boot_sha = hashlib.sha1(boot).hexdigest()
            if boot_sha == boot_m["out_sha1"]:
                raise PatchError("Esta ISO ya está traducida")
            data_e = entries[arcv_m["target"].upper()]
            if data_e.size == arcv_m["out_size"]:
                data_sha = _sha1_region(iso, data_e.lba * isofs.SECTOR, data_e.size,
                                        _sub(progress, 0.0, 0.25, "Comprobando la ISO…"))
                if data_sha == arcv_m["out_sha1"]:
                    raise PatchError("Esta ISO ya está traducida")
            for path, exp in manifest["iso_inputs"].items():
                e = entries[path.upper()]
                if path == boot_path:
                    sha = boot_sha
                elif e.size != exp["size"]:
                    sha = None
                else:
                    sha = _sha1_region(iso, e.lba * isofs.SECTOR, e.size,
                                       _sub(progress, 0.0, 0.25, "Comprobando la ISO…"))
                if e.size != exp["size"] or sha != exp["sha1"]:
                    raise PatchError("Esta no es la ISO USA original esperada de Final Fantasy II "
                                     f"({manifest['disc_id']}): {path.rsplit('/', 1)[-1]} no coincide")

            # Espacio libre: ISO de salida (puede crecer con ff2_data.bin al final) + temporal
            out_dir = os.path.dirname(os.path.abspath(iso_out))
            need = os.path.getsize(iso_in) + 2 * arcv_m["out_size"] + boot_m["out_size"]
            if shutil.disk_usage(out_dir).free < need:
                raise PatchError(f"No hay espacio suficiente en el disco: se necesitan "
                                 f"{need / 2**30:.1f} GB libres")

            # 2) BOOT (25 – 27 %)
            if progress:
                progress(0.25, "Aplicando parche a BOOT.BIN…")
            boot_mod = apply_delta(boot, block(boot_m["delta"]))
            if len(boot_mod) != boot_m["out_size"] or hashlib.sha1(boot_mod).hexdigest() != boot_m["out_sha1"]:
                raise PatchError("Error al aplicar el parche a BOOT.BIN")

            # 3) ff2_data.bin (27 – 55 %)
            _build_arcv(iso, data_e.lba, data_e.size, arcv_m["files"], block, tmp_data,
                        _sub(progress, 0.27, 0.45, "Reconstruyendo ff2_data.bin…"))
            if (os.path.getsize(tmp_data) != arcv_m["out_size"] or
                    _sha1_file(tmp_data, _sub(progress, 0.45, 0.55, "Verificando ff2_data.bin…"))
                    != arcv_m["out_sha1"]):
                raise PatchError("Error al reconstruir ff2_data.bin")

        # 4) Escribir la ISO nueva (55 – 100 %)
        replacements = {t: boot_mod for t in boot_m["targets"]}
        replacements[arcv_m["target"]] = tmp_data
        created = True
        isofs.write_iso(iso_in, iso_out, replacements,
                        _sub(progress, 0.55, 1.0, "Escribiendo la ISO traducida…"))
        if progress:
            progress(1.0, "¡Listo!")
    except BaseException:
        if created and os.path.exists(iso_out):
            os.remove(iso_out)
        raise
    finally:
        if os.path.exists(tmp_data):
            os.remove(tmp_data)


def main(argv):
    if len(argv) != 3:
        print("Uso: python parche/aplicar.py <iso_original> <iso_salida>")
        return 2
    last = [None]

    def progress(x, text):
        pct = int(x * 100)
        if (pct, text) != last[0]:
            last[0] = (pct, text)
            print(f"\r{pct:3d} % {text:40}", end="", flush=True)

    try:
        apply_patch(argv[1], argv[2], progress)
    except (PatchError, isofs.IsoError) as e:
        print(f"\n[-] {e}")
        return 1
    print(f"\n[+] ISO traducida: {argv[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
