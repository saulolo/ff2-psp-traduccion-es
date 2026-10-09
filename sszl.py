import struct
import sys

# Formato SSZL (rutina del juego en RAM 0x0884A174 / 0x0884A564):
#   cabecera 16 bytes: "SSZL", checksum (siempre 0, el juego no lo calcula),
#   tamaño comprimido, tamaño descomprimido (LE). Si ambos tamaños coinciden el juego
#   copia los datos tal cual (sin comprimir).
#   Datos: LZSS clásico (Okumura): ventana 4096 iniciada a ceros, posición inicial 0xFEE,
#   byte de flags LSB primero (1 = literal), referencia = 2 bytes:
#   offset = b0 | (b1 & 0xF0) << 4, longitud = (b1 & 0x0F) + 3.

MAGIC = b"SSZL"


def is_sszl(data):
    return data[:4] == MAGIC


def decompress(data):
    assert is_sszl(data), "No es SSZL"
    comp_size, size = struct.unpack_from("<II", data, 8)
    src = data[16:16 + comp_size]
    if comp_size == size:
        return bytes(src)
    window = bytearray(4096)
    pos = 0xFEE
    out = bytearray()
    i = 0
    flags = 0
    while len(out) < size:
        flags >>= 1
        if not flags & 0x100:
            flags = src[i] | 0xFF00
            i += 1
        if flags & 1:
            b = src[i]
            i += 1
            out.append(b)
            window[pos] = b
            pos = (pos + 1) & 0xFFF
        else:
            b0, b1 = src[i], src[i + 1]
            i += 2
            off = b0 | (b1 & 0xF0) << 4
            for k in range((b1 & 0x0F) + 3):
                b = window[(off + k) & 0xFFF]
                out.append(b)
                window[pos] = b
                pos = (pos + 1) & 0xFFF
                if len(out) == size:
                    break
    return bytes(out)


def compress(data, max_chain=64):
    """LZSS compatible con el descompresor del juego (cadenas hash de prefijos de 3 bytes).
    Solo referencia datos ya emitidos dentro de los últimos 4096-18 bytes."""
    n = len(data)
    chains = {}
    out = bytearray()
    i = 0
    while i < n:
        flag_pos = len(out)
        out.append(0)
        flags = 0
        for bit in range(8):
            if i >= n:
                break
            best_len, best_j = 0, 0
            if i + 3 <= n:
                max_len = min(18, n - i)
                for j in reversed(chains.get(data[i:i + 3], [])[-max_chain:]):
                    if i - j > 4096 - 18:
                        break
                    length = 3
                    while length < max_len and data[j + length] == data[i + length]:
                        length += 1
                    if length > best_len:
                        best_len, best_j = length, j
                        if length == max_len:
                            break
            step = best_len if best_len >= 3 else 1
            if best_len >= 3:
                off = (0xFEE + best_j) & 0xFFF
                out += bytes([off & 0xFF, ((off >> 4) & 0xF0) | (best_len - 3)])
            else:
                flags |= 1 << bit
                out.append(data[i])
            for k in range(i, min(i + step, n - 2)):
                chains.setdefault(data[k:k + 3], []).append(k)
            i += step
        out[flag_pos] = flags
    return bytes(out)


def pack(data, compressed=False):
    """Empaqueta en SSZL. Sin comprimir por defecto (el juego lo acepta y es instantáneo)."""
    body = compress(data) if compressed else data
    return MAGIC + struct.pack("<III", 0, len(body), len(data)) + body


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, "rb") as f:
        raw = f.read()
    with open(dst, "wb") as f:
        f.write(decompress(raw))
    print(f"[+] {src} -> {dst}")
