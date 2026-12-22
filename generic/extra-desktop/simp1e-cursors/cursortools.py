#!/usr/bin/env python3
"""What Simp1e's generator needs of Pillow (open, crop, save) and of xcursorgen.

Reads and writes 8-bit RGBA PNGs without interlacing, as rsvg-convert makes them.
"""
import os
import struct
import sys
import zlib

SIGNATURE = b"\x89PNG\r\n\x1a\n"


class Image:
    def __init__(self, width, height, pixels):
        self.width, self.height, self.pixels = width, height, pixels
        self.size = (width, height)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def crop(self, box):
        left, top, right, bottom = box
        out = bytearray((right - left) * (bottom - top) * 4)
        # what lies outside the picture stays transparent
        x0, x1 = max(left, 0), min(right, self.width)
        for y in range(max(top, 0), min(bottom, self.height)):
            if x0 < x1:
                to = ((y - top) * (right - left) + x0 - left) * 4
                row = y * self.width
                out[to:to + (x1 - x0) * 4] = self.pixels[(row + x0) * 4:(row + x1) * 4]
        return Image(right - left, bottom - top, bytes(out))

    def save(self, path):
        stride = self.width * 4
        rows = b"".join(b"\0" + self.pixels[y * stride:(y + 1) * stride] for y in range(self.height))
        with open(path, "wb") as f:
            f.write(SIGNATURE)
            for kind, data in ((b"IHDR", struct.pack(">IIBBBBB", self.width, self.height, 8, 6, 0, 0, 0)),
                               (b"IDAT", zlib.compress(rows)), (b"IEND", b"")):
                f.write(struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data)))


def open_png(path, _mode="r"):
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != SIGNATURE:
        raise ValueError(f"{path}: not a PNG")
    at, packed = 8, b""
    while at < len(data):
        length, kind = struct.unpack(">I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + length]
        at += length + 12
        if kind == b"IHDR":
            width, height, *form = struct.unpack(">IIBBBBB", body)
            if form != [8, 6, 0, 0, 0]:
                raise ValueError(f"{path}: not a plain 8-bit RGBA PNG")
        elif kind == b"IDAT":
            packed += body
    raw, stride = zlib.decompress(packed), width * 4
    pixels, above = bytearray(), bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        method, row = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        if method:
            for i in range(stride):
                a = row[i - 4] if i >= 4 else 0
                b = above[i]
                c = above[i - 4] if i >= 4 else 0
                if method == 1:
                    guess = a
                elif method == 2:
                    guess = b
                elif method == 3:
                    guess = (a + b) // 2
                else:
                    p = a + b - c
                    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                    guess = a if pa <= pb and pa <= pc else b if pb <= pc else c
                row[i] = (row[i] + guess) & 255
        pixels += row
        above = row
    return Image(width, height, bytes(pixels))


def xcursorgen(prefix, config, output):
    """Lines of `size x y file [delay]` in, one Xcursor file out."""
    images = []
    with open(config) as f:
        for line in f:
            size, x, y, name, *delay = line.split()
            image = open_png(os.path.join(prefix, name))
            argb = bytearray()
            for i in range(0, len(image.pixels), 4):
                r, g, b, a = image.pixels[i:i + 4]
                # colours are stored multiplied by alpha, little-endian
                argb += bytes(((c * a + 127) // 255 for c in (b, g, r))) + bytes((a,))
            images.append((int(size), struct.pack("<9I", 36, 0xFFFD0002, int(size), 1, image.width, image.height,
                                                  int(x), int(y), int(delay[0]) if delay else 0) + argb))
    images.sort(key=lambda i: i[0])
    at = 16 + 12 * len(images)
    contents, chunks = b"", b""
    for size, chunk in images:
        contents += struct.pack("<3I", 0xFFFD0002, size, at + len(chunks))
        chunks += chunk
    with open(output, "wb") as f:
        f.write(b"Xcur" + struct.pack("<3I", 16, 0x10000, len(images)) + contents + chunks)


if __name__ == "__main__":
    if sys.argv[1:] != ["--help"]:
        _, flag, prefix, config, output = sys.argv
        assert flag == "--prefix"
        xcursorgen(prefix, config, output)
