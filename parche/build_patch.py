"""Genera parche/ff2_es.patch desde el repo (SPEC 02).

Uso: python parche/build_patch.py <iso_original>

La ISO solo se usa para leer el DISC_ID de PSP_GAME/PARAM.SFO. Todo lo demás sale
del repo: BOOT.BIN, BOOT_MOD.BIN, ff2_data.bin, ff2_data_mod.bin y mod_files/.
El parche solo lleva deltas y hashes, nunca archivos del juego completos.
"""
import hashlib
import json
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, REPO)

import arcv  # noqa: E402
import isofs  # noqa: E402
from delta import make_delta, apply_delta  # noqa: E402

MAGIC = b"FF2ESPAT"
FORMAT_VERSION = 1
PATCH_VERSION = "1.0"
OUT = os.path.join(HERE, "ff2_es.patch")

ISO_BOOT = "PSP_GAME/SYSDIR/BOOT.BIN"
ISO_EBOOT = "PSP_GAME/SYSDIR/EBOOT.BIN"
ISO_DATA = "PSP_GAME/USRDIR/data/ff2_data.bin"


def repo(*p):
    return os.path.join(REPO, *p)


def sha1_bytes(b):
    return hashlib.sha1(b).hexdigest()


def sha1_file(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_disc_id(sfo):
    """Lee DISC_ID de un PARAM.SFO."""
    if sfo[:4] != b"\x00PSF":
        raise ValueError("PARAM.SFO no válido")
    key_start, data_start, count = struct.unpack_from("<III", sfo, 8)
    for i in range(count):
        koff, _fmt, ln, _max, doff = struct.unpack_from("<HHIII", sfo, 20 + 16 * i)
        key = sfo[key_start + koff:sfo.index(b"\x00", key_start + koff)]
        if key == b"DISC_ID":
            return sfo[data_start + doff:data_start + doff + ln].rstrip(b"\x00").decode("ascii")
    raise ValueError("PARAM.SFO sin DISC_ID")


def main(iso_path):
    with open(iso_path, "rb") as f:
        disc_id = read_disc_id(isofs.read_file(f, "PSP_GAME/PARAM.SFO"))
    print(f"[+] DISC_ID: {disc_id}")

    # Avisar si ff2_data_mod.bin es más antiguo que mod_files/ (habría que correr arcv.py).
    mods = sorted(os.listdir(repo(arcv.MOD_DIR)))
    newest = max(os.path.getmtime(repo(arcv.MOD_DIR, n)) for n in mods)
    if os.path.getmtime(repo(arcv.ARC_MOD)) < newest:
        sys.exit("[-] ff2_data_mod.bin es más antiguo que mod_files/: ejecuta 'python arcv.py' antes.")

    blocks = bytearray()

    def add_block(d):
        z = zlib.compress(d, 9)
        ref = {"pos": len(blocks), "len": len(z)}
        blocks.extend(z)
        return ref

    # BOOT
    boot = open(repo("BOOT.BIN"), "rb").read()
    boot_mod = open(repo("BOOT_MOD.BIN"), "rb").read()
    d = make_delta(boot, boot_mod)
    assert apply_delta(boot, d) == boot_mod
    boot_info = {
        "delta": add_block(d),
        "out_size": len(boot_mod),
        "out_sha1": sha1_bytes(boot_mod),
        "targets": [ISO_BOOT, ISO_EBOOT],
    }
    print(f"[+] BOOT: delta {boot_info['delta']['len']:,} B")

    # Internos de ff2_data.bin (en el orden de arcv.patch: sorted(mod_files))
    files = {}
    with open(repo(arcv.ARC_ORIGINAL), "rb") as f:
        toc = arcv.read_toc(f)
        for name in mods:
            if name not in toc:
                sys.exit(f"[-] {name} no existe en ff2_data.bin")
            _, off, size = toc[name]
            f.seek(off)
            src = f.read(size)
            dst = open(repo(arcv.MOD_DIR, name), "rb").read()
            d = make_delta(src, dst)
            assert apply_delta(src, d) == dst
            files[name] = {"src_sha1": sha1_bytes(src), "out_sha1": sha1_bytes(dst), "delta": add_block(d)}
            print(f"[+] {name}: delta {files[name]['delta']['len']:,} B")

    manifest = {
        "version": PATCH_VERSION,
        "disc_id": disc_id,
        "iso_inputs": {
            ISO_BOOT: {"size": len(boot), "sha1": sha1_bytes(boot)},
            ISO_DATA: {"size": os.path.getsize(repo(arcv.ARC_ORIGINAL)), "sha1": sha1_file(repo(arcv.ARC_ORIGINAL))},
        },
        "boot": boot_info,
        "arcv": {
            "target": ISO_DATA,
            "files": files,
            "out_size": os.path.getsize(repo(arcv.ARC_MOD)),
            "out_sha1": sha1_file(repo(arcv.ARC_MOD)),
        },
    }
    mj = json.dumps(manifest, indent=1).encode("utf-8")
    with open(OUT, "wb") as f:
        f.write(MAGIC + struct.pack("<II", FORMAT_VERSION, len(mj)) + mj + blocks)
    print(f"[+] {OUT}: {os.path.getsize(OUT):,} B")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso: python parche/build_patch.py <iso_original>")
    main(sys.argv[1])
