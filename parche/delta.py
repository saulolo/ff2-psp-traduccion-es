"""Delta binario propio en Python puro (SPEC 02).

Formato (secuencia de operaciones):
    0x01 u32 off u32 len   COPY: copia len bytes del original desde off
    0x02 u32 len <bytes>   INSERT: inserta len bytes nuevos
    0x00                   fin

make_delta busca coincidencias con un índice de bloques de 32 B del original
(alineados) y amplía cada coincidencia hacia delante.
"""
import struct
import sys

BLOCK = 32
MIN_COPY = BLOCK  # coincidencias más cortas no compensan los 9 B de un COPY

OP_END, OP_COPY, OP_INSERT = 0x00, 0x01, 0x02


def _match_len(src, s, dst, d):
    """Longitud de la coincidencia src[s:] == dst[d:], comparando por trozos."""
    n = 0
    limit = min(len(src) - s, len(dst) - d)
    step = 4096
    while n < limit:
        k = min(step, limit - n)
        if src[s + n:s + n + k] == dst[d + n:d + n + k]:
            n += k
            step = min(4096, step * 2)
            continue
        if k <= 8:
            while n < limit and src[s + n] == dst[d + n]:
                n += 1
            return n
        step = max(8, k // 8)
    return n


def make_delta(src: bytes, dst: bytes) -> bytes:
    src, dst = bytes(src), bytes(dst)
    index = {}
    for off in range(0, len(src) - BLOCK + 1, BLOCK):
        index.setdefault(src[off:off + BLOCK], off)

    out = bytearray()
    lit_start = 0          # inicio del literal pendiente en dst
    exp_src = None         # posición esperada en src si se continúa la última copia
    i = 0
    n = len(dst)
    while i + BLOCK <= n:
        best_off, best_len = None, 0
        # 1) misma alineación que la copia anterior (parches in situ)
        if exp_src is not None:
            s = exp_src + (i - lit_start)
            if 0 <= s <= len(src) - BLOCK and src[s:s + BLOCK] == dst[i:i + BLOCK]:
                best_off, best_len = s, _match_len(src, s, dst, i)
        # 2) índice de bloques
        if best_off is None:
            s = index.get(dst[i:i + BLOCK])
            if s is not None:
                best_off, best_len = s, _match_len(src, s, dst, i)
        if best_len >= MIN_COPY:
            if i > lit_start:
                _insert(out, dst[lit_start:i])
            out += struct.pack("<BII", OP_COPY, best_off, best_len)
            i += best_len
            lit_start = i
            exp_src = best_off + best_len
        else:
            i += 1
    if n > lit_start:
        _insert(out, dst[lit_start:])
    out.append(OP_END)
    return bytes(out)


def _insert(out, data):
    out += struct.pack("<BI", OP_INSERT, len(data))
    out += data


def apply_delta(src: bytes, delta: bytes) -> bytes:
    out = bytearray()
    p = 0
    while True:
        op = delta[p]
        if op == OP_END:
            return bytes(out)
        if op == OP_COPY:
            off, ln = struct.unpack_from("<II", delta, p + 1)
            if off + ln > len(src):
                raise ValueError("Delta corrupto: COPY fuera del original")
            out += src[off:off + ln]
            p += 9
        elif op == OP_INSERT:
            ln = struct.unpack_from("<I", delta, p + 1)[0]
            out += delta[p + 5:p + 5 + ln]
            p += 5 + ln
        else:
            raise ValueError(f"Delta corrupto: operación 0x{op:02X} en {p}")


if __name__ == "__main__":
    # Prueba manual: python parche/delta.py <original> <destino>
    a = open(sys.argv[1], "rb").read()
    b = open(sys.argv[2], "rb").read()
    d = make_delta(a, b)
    ok = apply_delta(a, d) == b
    print(f"delta {len(d):,} B / destino {len(b):,} B -> {'OK' if ok else 'FALLO'}")
