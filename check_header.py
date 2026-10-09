with open("ff2_data.bin", "rb") as f:
    data = f.read(256)

print("--- PRIMEROS BYTES EN HEXADECIMAL ---")
for i in range(0, 128, 16):
    chunk = data[i : i + 16]
    hex_str = " ".join(f"{b:02X}" for b in chunk)
    ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
    print(f"{i:04X}:  {hex_str:<48}  |{ascii_str}|")