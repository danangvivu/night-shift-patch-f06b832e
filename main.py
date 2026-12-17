"""Night Shift Operator mission patch entry.

Writes the shipped 1024x1024 patch artwork (entry.png, drawn by design.py)
to /output/entry.png and asserts the gate caps: whole PNG, at most 1 MiB.
"""
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("OUTPUT_DIR", "/output")


def main():
    src = os.path.join(HERE, "entry.png")
    data = open(src, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
    assert len(data) <= 1_048_576, f"entry.png is {len(data)} bytes, over 1 MiB"
    # IHDR is the first chunk: width and height are big-endian at bytes 16..24.
    width, height = struct.unpack(">II", data[16:24])
    assert (width, height) == (1024, 1024), f"entry.png is {width}x{height}, not 1024x1024"
    assert data[-12:-4] == b"\x00\x00\x00\x00IEND", "entry.png has no IEND chunk"
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(src, os.path.join(OUT_DIR, "entry.png"))
    print(f"wrote {OUT_DIR}/entry.png ({len(data)} bytes)")


if __name__ == "__main__":
    main()
