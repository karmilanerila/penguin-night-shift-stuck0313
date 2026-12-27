#!/usr/bin/env python3
"""Penguin night shift: write one validated picture to /output/entry.png."""
import os, struct, sys

MAX_BYTES = 1048576
MAX_DIM = 1024
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "assets", "picture.jpg")

def jpeg_size(data):
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        seg = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + seg
    raise ValueError("no JPEG frame header")

def load_validated():
    data = open(SRC, "rb").read()
    assert data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9", "not JPEG"
    w, h = jpeg_size(data)
    if w > MAX_DIM or h > MAX_DIM or len(data) > MAX_BYTES:
        data = resize_with_pil(w, h)
        w, h = jpeg_size(data)
    assert w <= MAX_DIM and h <= MAX_DIM, (w, h)
    assert len(data) <= MAX_BYTES, len(data)
    return data, w, h

def resize_with_pil(w, h):
    from PIL import Image
    import io
    im = Image.open(SRC).convert("RGB")
    im.thumbnail((MAX_DIM, MAX_DIM))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88, optimize=True)
    return buf.getvalue()

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    data, w, h = load_validated()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    # Re-validate the actual output file, not just the source.
    written = open(out, "rb").read()
    assert written == data and len(written) <= MAX_BYTES
    assert jpeg_size(written) == (w, h)
    print(f"entry {w}x{h} {len(written)} bytes JPEG -> {out}")

if __name__ == "__main__":
    main()
