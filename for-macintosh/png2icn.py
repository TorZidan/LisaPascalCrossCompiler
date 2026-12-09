#!/usr/bin/env python3
"""png2icn - a Macintosh application icon (ICN#) from a PNG picture, and back

    png2icn.py [-m MASK.png] [-u RFILE] ICON.png
    png2icn.py -x RFILE ICON.png

ICON.png is a black-and-white picture of 32 x 32 pixels, or a multiple of
that (e.g. 256 x 256: each 8 x 8 square is one pixel of the icon). Dark,
opaque pixels are black in the icon.

The mask says which pixels belong to the icon: the Finder draws them, and
shows the desktop through the others, and the icon is selected by a click
on them. It is, in this order:
  - MASK.png (-m), of the same size: its dark pixels;
  - else, if ICON.png has transparent pixels: its opaque pixels;
  - else, the icon's outline: every pixel except the white ones that can be
    reached from the picture's edge.

Without -u, prints the 64 lines of hex (the icon's 32 rows, then the mask's)
that follow "Type ICN#", the ID line and the count line (2) in an RMaker
resource definition file. With -u RFILE, replaces those lines of the first
ICN# in RFILE.

With -x, does the opposite: writes the first ICN# of RFILE as ICON.png,
32 x 32 pixels, black and white, transparent outside the mask.

Python 3, standard library only.
"""
from __future__ import annotations

import argparse
import re
import struct
import sys
import zlib

N = 32


def read_png(path: str) -> list[list[tuple[int, int]]]:
    """the pixels of an 8-bit, non-interlaced PNG, as (luminance, alpha)"""
    data = open(path, 'rb').read()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        sys.exit('png2icn: %s is not a PNG file' % path)
    pos, idat, palette, trns = 8, b'', None, None
    w = h = depth = ctype = interlace = 0
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos + 4])[0]
        typ, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + ln]
        if typ == b'IHDR':
            w, h, depth, ctype, _, _, interlace = struct.unpack('>IIBBBBB', body)
        elif typ == b'PLTE':
            palette = [body[i:i + 3] for i in range(0, len(body), 3)]
        elif typ == b'tRNS':
            trns = body
        elif typ == b'IDAT':
            idat += body
        pos += 12 + ln
    if depth != 8 or interlace != 0:
        sys.exit('png2icn: %s: only 8-bit, non-interlaced PNGs are supported' % path)
    bpp = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(ctype)
    if bpp is None:
        sys.exit('png2icn: %s: unsupported PNG colour type %d' % (path, ctype))
    raw, stride = zlib.decompress(idat), w * bpp
    lines, prev, p = [], bytearray(stride), 0
    for _ in range(h):
        f, line = raw[p], bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        lines.append(bytes(line))
        prev = line

    def lum(r: int, g: int, b: int) -> int:
        return (299 * r + 587 * g + 114 * b) // 1000

    img = []
    for line in lines:
        row = []
        for x in range(w):
            px = line[x * bpp:(x + 1) * bpp]
            if ctype == 0:
                row.append((px[0], 255 if trns is None or px[0] != struct.unpack('>H', trns[:2])[0] else 0))
            elif ctype == 2:
                row.append((lum(*px), 255))
            elif ctype == 3:
                alpha = trns[px[0]] if trns is not None and px[0] < len(trns) else 255
                row.append((lum(*palette[px[0]]), alpha))
            elif ctype == 4:
                row.append((px[0], px[1]))
            else:
                row.append((lum(px[0], px[1], px[2]), px[3]))
        img.append(row)
    return img


def scaled(img: list[list[tuple[int, int]]], path: str) -> list[list[tuple[int, int]]]:
    """32 x 32 pixels: the centre pixel of each square of a larger picture"""
    h, w = len(img), len(img[0]) if img else 0
    if w != h or w % N:
        sys.exit('png2icn: %s is %d x %d pixels: an icon is 32 x 32, or a multiple of that' % (path, w, h))
    k = w // N
    return [[img[y * k + k // 2][x * k + k // 2] for x in range(N)] for y in range(N)]


def outline_mask(icon: list[list[bool]]) -> list[list[bool]]:
    """every pixel but the white ones reachable from the edge"""
    outside = [[False] * N for _ in range(N)]
    stack = [(x, y) for x in range(N) for y in (0, N - 1)] + [(x, y) for y in range(N) for x in (0, N - 1)]
    while stack:
        x, y = stack.pop()
        if 0 <= x < N and 0 <= y < N and not outside[y][x] and not icon[y][x]:
            outside[y][x] = True
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return [[not outside[y][x] for x in range(N)] for y in range(N)]


def hex_rows(bits: list[list[bool]]) -> list[str]:
    return ['%08X' % int(''.join('1' if b else '0' for b in row), 2) for row in bits]


ICN_RE = re.compile(r'^Type ICN#[^\n]*\n[^\n]*\n\s*2\s*\n((?:[ \t]*[0-9A-Fa-f]{8}[ \t]*\n){64})', re.M)


def read_text(path: str) -> tuple[str, str]:
    """the text of a file, with \\n line ends, and its own line end (\\r for a Lisa file)"""
    raw = open(path, encoding='latin-1', newline='').read()
    eol = '\r\n' if '\r\n' in raw else '\r' if '\r' in raw else '\n'
    return raw.replace(eol, '\n'), eol


def find_icn(text: str, path: str) -> re.Match:
    m = ICN_RE.search(text)
    if not m:
        sys.exit('png2icn: no ICN# with 2 icons of 32 lines of hex in %s' % path)
    return m


def write_png(path: str, icon: list[int], mask: list[int]) -> None:
    """32 x 32 RGBA: black and white inside the mask, transparent outside"""
    raw = bytearray()
    for y in range(N):
        raw.append(0)
        for x in range(N):
            bit = 1 << (31 - x)
            v = 0 if icon[y] & bit else 255
            raw += bytes((v, v, v, 255 if mask[y] & bit else 0))

    def chunk(t: bytes, d: bytes) -> bytes:
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xFFFFFFFF)

    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 6, 0, 0, 0))
                           + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))


def main() -> int:
    ap = argparse.ArgumentParser(description='a Macintosh ICN# icon from a PNG picture, and back')
    ap.add_argument('png', help='the icon picture (32 x 32 pixels, or a multiple)')
    ap.add_argument('-m', '--mask', help='the mask picture (default: the transparency, or the outline)')
    ap.add_argument('-u', '--update', metavar='RFILE', help='replace the ICN# hex in this resource definition file')
    ap.add_argument('-x', '--export', metavar='RFILE', help='write the ICN# of this resource definition file as the PNG')
    args = ap.parse_args()

    if args.export:
        text = read_text(args.export)[0]
        rows = [int(s, 16) for s in find_icn(text, args.export).group(1).split()]
        write_png(args.png, rows[:N], rows[N:])
        print('%s: the ICN# of %s, 32 x 32' % (args.png, args.export))
        return 0

    img = scaled(read_png(args.png), args.png)
    icon = [[a >= 128 and l < 128 for l, a in row] for row in img]
    if args.mask:
        mask = [[a >= 128 and l < 128 for l, a in row] for row in scaled(read_png(args.mask), args.mask)]
    elif any(a < 128 for row in img for _, a in row):
        mask = [[a >= 128 for _, a in row] for row in img]
    else:
        mask = outline_mask(icon)
    lines = hex_rows(icon) + hex_rows(mask)

    if not args.update:
        print('\n'.join(lines))
        return 0
    text, eol = read_text(args.update)
    m = find_icn(text, args.update)
    text = text[:m.start(1)] + ''.join(s + '\n' for s in lines) + text[m.end(1):]
    open(args.update, 'w', encoding='latin-1', newline='').write(text.replace('\n', eol))
    print('%s: ICN# updated from %s' % (args.update, args.png))
    return 0


if __name__ == '__main__':
    sys.exit(main())
