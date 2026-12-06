#!/usr/bin/env python3
"""rmaker - the Lisa Workshop's RMaker: compile a resource definition file
(xxxR.TEXT) into a Macintosh resource file (xxx.Rsrc).

    rmaker.py [-o OUT] [-C DIR] FILE[.TEXT]

FILE is the resource definition file, e.g. Example/SampR.  The first line
that is not a comment names the output file (e.g. "example/Samp.Rsrc"); it
is written relative to the current directory (or DIR) unless -o is given.
The output is the resource fork; mfs.py/maccom.py put it on a Macintosh
disk.  Input text files may be host text or Lisa .TEXT files.

Syntax (the RMaker of the Macintosh Software Supplement, as used by Apple's
examples; see Inside Macintosh I-ix..x and the Workshop Supplement):

    * a comment (a line whose first non-blank character is '*')
    example/Samp.Rsrc          output file (first line); an optional next
    APPLSAMP                   line of 8 characters gives its type and creator
    Type MENU                  start a type
    Type SAMP = STR            type SAMP, formatted as STR
      [name],ID[(attributes)]  a resource; attributes in decimal
      ...fields...

  Formats:
    STR   one line of text
    STR#  lines of text up to a blank line
    MENU  title, then items up to a blank line; an item "(" disabled,
          "/K" command key, "!c" mark, "<B" "<I" "<U" "<O" "<S" style,
          "^n" icon; the title \\14 is the Apple symbol
    WIND  title; top left bottom right; Visible|Invisible GoAway|NoGoAway;
          procID; refCon
    DLOG  top left bottom right; Visible|Invisible procID GoAway|NoGoAway
          refCon; item list ID; [title]
    ALRT  top left bottom right; item list ID; stages (4 hex digits)
    DITL  number of items, then per item: "BtnItem|ChkItem|RadioItem|
          StatText|EditText|IconItem|PicItem|CtrlItem|UserItem Enabled|
          Disabled"; top left bottom right; text (or resource ID)
    CNTL  title; top left bottom right; Visible|Invisible; procID; refCon;
          value min max
    FREF  file type, local icon ID [file name]
    BNDL  owner and its ID; number of types; per type "TYPE n" and n lines
          "localID globalID"
    ICON  32 lines of 8 hex digits
    ICN#  number of icons, then 32 lines of 8 hex digits per icon
    HEXA  hex digits up to a blank line
    GNRL  lines of .I (integers), .L (long integers), .S (strings),
          .P (Pascal strings), .H (hex) up to a blank line
    CODE  the linked program file and the ID of CODE 0, e.g.
          "example/SampL,0": see maccode.py
    DRVR  "file!name,ID": the code of an assembled object file, named
          NUL + name (a desk accessory)
  In text, \\hh is the byte with hex value hh.

The resource file is written as the Lisa RMaker (through the Resource
Manager) writes it: the data of each resource in the order of the
definition file, the map after it on a 512-byte boundary, the types in the
map in reverse order of their first appearance, and the file padded to a
multiple of 512 bytes.
"""
from __future__ import annotations

import argparse
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'linker'))
import maccode  # noqa: E402
import rsrcfork  # noqa: E402
from lisaobj import CODEBLOCK, EXTERNAL, SHORTEXTERNAL, read_blocks  # noqa: E402


class RMakerError(Exception):
    pass


# ---- text files ----
def read_text(path: str) -> list[str]:
    """the lines of a host text file or of a Lisa .TEXT file (1K header page,
    then 1K pages of lines ended by CR, NUL padding, DLE n = n-32 blanks)"""
    raw = open(path, 'rb').read()
    if len(raw) >= 1024 and len(raw) % 1024 == 0 and not any(raw[:2]) and b'\r' in raw[1024:]:
        out = bytearray()
        i = 1024
        while i < len(raw):
            c = raw[i]
            if c == 16 and i + 1 < len(raw):
                out += b' ' * max(0, raw[i + 1] - 32)
                i += 2
                continue
            if c:
                out.append(c)
            i += 1
        raw = bytes(out)
    text = raw.decode('latin-1').replace('\r\n', '\n').replace('\r', '\n')
    return text.split('\n')


def find_file(name: str, base: str, exts: tuple[str, ...] = ('', '.TEXT', '.text')) -> str:
    """a Lisa file name as a host path: relative to base, case ignored, with
    an optional extension; a volume prefix "-vol-" is dropped"""
    n = name.strip()
    if n.startswith('-') and '-' in n[1:]:
        n = n[n.index('-', 1) + 1:]
    for ext in exts:
        cand = n if n.lower().endswith(ext.lower()) else n + ext
        p = find_ci(os.path.join(base, cand))
        if p and os.path.isfile(p):
            return p
    raise RMakerError('file not found: %s' % name)


def find_ci(path: str) -> str | None:
    cur = '/' if path.startswith('/') else '.'
    for part in path.split('/'):
        if part in ('', '.'):
            continue
        cand = os.path.join(cur, part)
        if not os.path.exists(cand):
            try:
                m = [e for e in os.listdir(cur) if e.lower() == part.lower()]
            except OSError:
                return None
            if not m:
                return None
            cand = os.path.join(cur, m[0])
        cur = cand
    return os.path.normpath(cur)


def unescape(s: str) -> bytes:
    """text with \\hh escapes as bytes (Lisa and Macintosh characters are the same)"""
    out = bytearray()
    i = 0
    while i < len(s):
        if s[i] == '\\' and i + 2 < len(s) + 1 and re.match(r'[0-9A-Fa-f]{2}', s[i + 1:i + 3]):
            out.append(int(s[i + 1:i + 3], 16))
            i += 3
        else:
            out += s[i].encode('latin-1')
            i += 1
    return bytes(out)


def pstr(s: str | bytes) -> bytes:
    b = unescape(s) if isinstance(s, str) else s
    if len(b) > 255:
        raise RMakerError('string longer than 255 characters: %r' % b[:40])
    return bytes([len(b)]) + b


def ints(line: str, n: int | None = None) -> list[int]:
    try:
        v = [int(x) for x in line.replace(',', ' ').split()]
    except ValueError:
        raise RMakerError('numbers expected: %r' % line)
    if n is not None and len(v) != n:
        raise RMakerError('%d numbers expected: %r' % (n, line))
    return v


def rect(line: str) -> bytes:
    return struct.pack('>4h', *ints(line, 4))


# ---- the parser ----
HEADER = re.compile(r'^\s*(.*?)\s*,\s*(-?\d+)\s*(?:\(\s*(\d+)\s*\))?\s*$')
TYPELINE = re.compile(r'^\s*type\s+(\S+?)\s*(?:=\s*(\S+))?\s*$', re.I)


class Reader:
    def __init__(self, lines: list[str]):
        self.lines = lines
        self.i = 0

    def is_comment(self, line: str) -> bool:
        return line.lstrip().startswith('*')

    def peek(self, skip_blank: bool = True) -> str | None:
        j = self.i
        while j < len(self.lines):
            l = self.lines[j]
            if self.is_comment(l) or (skip_blank and not l.strip()):
                j += 1
                continue
            return l
        return None

    def next(self, skip_blank: bool = True, what: str = 'a line') -> str:
        while self.i < len(self.lines):
            l = self.lines[self.i]
            self.i += 1
            if self.is_comment(l) or (skip_blank and not l.strip()):
                continue
            return l
        raise RMakerError('unexpected end of file: %s expected' % what)

    def next_text(self) -> str:
        """the next line as text: comments skipped, a blank line is empty text"""
        while self.i < len(self.lines):
            l = self.lines[self.i]
            self.i += 1
            if self.is_comment(l):
                continue
            return l
        return ''

    def lines_to_blank(self) -> list[str]:
        out = []
        while self.i < len(self.lines):
            l = self.lines[self.i]
            if self.is_comment(l):
                self.i += 1
                continue
            if not l.strip():
                break
            out.append(l)
            self.i += 1
        return out

    @property
    def lineno(self) -> int:
        return self.i


def fmt_str(r: Reader, base: str) -> bytes:
    return pstr(r.next_text())


def fmt_str_list(r: Reader, base: str) -> bytes:
    items = r.lines_to_blank()
    return struct.pack('>H', len(items)) + b''.join(pstr(s) for s in items)


MENU_STYLES = {'B': 1, 'I': 2, 'U': 4, 'O': 8, 'S': 16}


def fmt_menu(r: Reader, base: str, rid: int) -> bytes:
    title = r.next(what='a menu title').strip()
    items = r.lines_to_blank()
    flags = 0xFFFFFFFF
    body = b''
    for n, it in enumerate(items, start=1):
        text = it.lstrip()
        icon = key = mark = style = 0
        if text.startswith('('):
            if n < 32:
                flags &= ~(1 << n)
            text = text[1:]
        # metacharacters: /K command key, ^n icon, !c mark, <s style
        m = re.match(r'^(.*?)((?:[/^!<].)*)$', text)
        name, meta = text, ''
        if m and m.group(2):
            name, meta = m.group(1), m.group(2)
        for k in range(0, len(meta), 2):
            c, v = meta[k], meta[k + 1]
            if c == '/':
                key = ord(v)
            elif c == '^':
                icon = int(v)
            elif c == '!':
                mark = ord(v)
            elif c == '<':
                style |= MENU_STYLES.get(v.upper(), 0)
        body += pstr(name) + bytes([icon, key, mark, style])
    return struct.pack('>hhhLL', rid, 0, 0, 0, flags) + pstr(title) + body + b'\0'


def flag(word: str, yes: str, no: str) -> int:
    w = word.lower()
    if w.startswith(yes.lower()):
        return 1
    if w.startswith(no.lower()):
        return 0
    raise RMakerError('%s or %s expected: %r' % (yes, no, word))


def fmt_wind(r: Reader, base: str) -> bytes:
    title = r.next_text().strip()
    bounds = rect(r.next(what='the window rectangle'))
    vis_go = r.next(what='Visible GoAway').split()
    vis = flag(vis_go[0], 'Visible', 'Invisible')
    go = flag(vis_go[1], 'GoAway', 'NoGoAway') if len(vis_go) > 1 else 0
    proc = ints(r.next(what='the procID'), 1)[0]
    refcon = ints(r.next(what='the refCon'), 1)[0]
    return bounds + struct.pack('>hBxBxl', proc, vis, go, refcon) + pstr(title)


def fmt_dlog(r: Reader, base: str) -> bytes:
    bounds = rect(r.next(what='the dialog rectangle'))
    w = r.next(what='Visible procID GoAway refCon').split()
    if len(w) != 4:
        raise RMakerError('Visible procID GoAway refCon expected: %r' % ' '.join(w))
    vis = flag(w[0], 'Visible', 'Invisible')
    go = flag(w[2], 'GoAway', 'NoGoAway')
    items = ints(r.next(what='the item list ID'), 1)[0]
    title = ''
    nxt = r.peek(skip_blank=False)
    if nxt is not None and nxt.strip() and not HEADER.match(nxt) and not TYPELINE.match(nxt):
        title = r.next_text()
    return bounds + struct.pack('>hBxBxlh', int(w[1]), vis, go, int(w[3]), items) + pstr(title)


def fmt_alrt(r: Reader, base: str) -> bytes:
    bounds = rect(r.next(what='the alert rectangle'))
    items = ints(r.next(what='the item list ID'), 1)[0]
    stages = int(r.next(what='the stages').strip(), 16)
    return bounds + struct.pack('>hH', items, stages)


DITL_TYPES = {'useritem': 0, 'ctrlitem': 7, 'btnitem': 4, 'chkitem': 5, 'radioitem': 6,
              'rescitem': 7, 'stattext': 8, 'edittext': 16, 'iconitem': 32, 'picitem': 64}


def fmt_ditl(r: Reader, base: str) -> bytes:
    n = ints(r.next(what='the number of items'), 1)[0]
    out = struct.pack('>h', n - 1)
    for _ in range(n):
        w = r.next(what='an item type').split()
        t = DITL_TYPES.get(w[0].lower())
        if t is None:
            raise RMakerError('unknown dialog item type %r' % w[0])
        if len(w) > 1 and w[1].lower() == 'disabled':
            t |= 0x80
        box = rect(r.next(what='the item rectangle'))
        kind = t & 0x7F
        if kind == 0:
            data = b'\0'
        elif kind in (7, 32, 64):
            data = b'\x02' + struct.pack('>h', ints(r.next(what='a resource ID'), 1)[0])
        else:
            data = pstr(r.next_text())
        item = bytes(4) + box + bytes([t]) + data
        if len(item) & 1:
            item += b'\0'
        out += item
    return out


def fmt_cntl(r: Reader, base: str) -> bytes:
    title = r.next_text().strip()
    bounds = rect(r.next(what='the control rectangle'))
    vis = flag(r.next(what='Visible').split()[0], 'Visible', 'Invisible')
    proc = ints(r.next(what='the procID'), 1)[0]
    refcon = ints(r.next(what='the refCon'), 1)[0]
    value, vmin, vmax = ints(r.next(what='value min max'), 3)
    return bounds + struct.pack('>hBxhhhl', value, vis, vmax, vmin, proc, refcon) + pstr(title)


def fmt_fref(r: Reader, base: str) -> bytes:
    w = r.next(what='the file type and local ID').split(None, 2)
    ftype = w[0].ljust(4)[:4].encode('latin-1')
    return ftype + struct.pack('>h', int(w[1])) + pstr(w[2].strip() if len(w) > 2 else '')


def fmt_bndl(r: Reader, base: str) -> bytes:
    w = r.next(what='the owner').split()
    out = w[0].ljust(4)[:4].encode('latin-1') + struct.pack('>h', int(w[1]))
    ntypes = ints(r.next(what='the number of types'), 1)[0]
    out += struct.pack('>h', ntypes - 1)
    for _ in range(ntypes):
        tw = r.next(what='a type and count').split()
        cnt = int(tw[1])
        out += tw[0].ljust(4)[:4].encode('latin-1') + struct.pack('>h', cnt - 1)
        for _ in range(cnt):
            out += struct.pack('>hh', *ints(r.next(what='local and global IDs'), 2))
    return out


def hex_words(r: Reader, count: int) -> bytes:
    out = b''
    while len(out) < count:
        line = r.next(what='hex data').strip()
        try:
            out += bytes.fromhex(line.replace(' ', ''))
        except ValueError:
            raise RMakerError('hex digits expected: %r' % line)
    return out[:count]


def fmt_icon(r: Reader, base: str) -> bytes:
    return hex_words(r, 128)


def fmt_icn_list(r: Reader, base: str) -> bytes:
    n = ints(r.next(what='the number of icons'), 1)[0]
    return hex_words(r, 128 * n)


def fmt_hexa(r: Reader, base: str) -> bytes:
    return bytes.fromhex(''.join(l.strip().replace(' ', '') for l in r.lines_to_blank()))


def fmt_gnrl(r: Reader, base: str) -> bytes:
    out, mode = b'', None
    for l in r.lines_to_blank():
        s = l.strip()
        if s.startswith('.') and len(s.split()[0]) == 2:
            mode = s[1].upper()
            s = s[2:].strip()
            if not s:
                continue
        if mode == 'I':
            out += b''.join(struct.pack('>h', v) for v in ints(s))
        elif mode == 'L':
            out += b''.join(struct.pack('>l', v) for v in ints(s))
        elif mode == 'S':
            out += unescape(l.lstrip())
        elif mode == 'P':
            out += pstr(l.lstrip())
        elif mode == 'H':
            out += bytes.fromhex(s.replace(' ', ''))
        else:
            raise RMakerError('GNRL: .I, .L, .S, .P or .H expected: %r' % l)
    return out


def object_code(path: str) -> bytes:
    """the code of an assembled (unlinked) object file: its modules' code,
    in order; a reference to another module is not supported"""
    data = open(path, 'rb').read()
    code = b''
    for b in read_blocks(data):
        if b.type in (EXTERNAL, SHORTEXTERNAL):
            raise RMakerError('%s: references to other modules (%s) are not supported in a DRVR'
                              % (path, b.body[:8].decode('latin-1').strip()))
        if b.type == CODEBLOCK:
            code += b.body[4:]
    if not code:
        raise RMakerError('%s: no code' % path)
    return code


FORMATS = {
    'STR ': fmt_str, 'STR#': fmt_str_list, 'MENU': fmt_menu, 'WIND': fmt_wind,
    'DLOG': fmt_dlog, 'ALRT': fmt_alrt, 'DITL': fmt_ditl, 'CNTL': fmt_cntl,
    'FREF': fmt_fref, 'BNDL': fmt_bndl, 'ICON': fmt_icon, 'ICN#': fmt_icn_list,
    'HEXA': fmt_hexa, 'GNRL': fmt_gnrl,
}


def four(s: str) -> bytes:
    return s.ljust(4)[:4].encode('latin-1')


def compile_r(path: str, base: str = '.') -> tuple[str, bytes, list[rsrcfork.Resource]]:
    """(output name, type+creator or b'', resources) of a resource definition file"""
    r = Reader(read_text(path))
    outname = r.next(what='the output file name').strip()
    typecreator = b''
    nxt = r.peek()
    if nxt is not None and len(nxt.strip()) == 8 and not TYPELINE.match(nxt) and not HEADER.match(nxt):
        typecreator = r.next().strip().encode('latin-1')
    resources: list[rsrcfork.Resource] = []
    rtype = fmt = None
    while True:
        line = r.peek()
        if line is None:
            break
        m = TYPELINE.match(line)
        if m:
            r.next()
            rtype = four(m.group(1))
            fmt = four(m.group(2)) if m.group(2) else rtype
            continue
        r.next()
        h = HEADER.match(line)
        if not h or rtype is None:
            raise RMakerError('line %d: a resource ("name,ID") or a Type line expected: %r'
                              % (r.lineno, line.strip()))
        name, rid, attrs = h.group(1), int(h.group(2)), int(h.group(3) or 0)
        try:
            if fmt == b'CODE':
                linked = find_file(name, base, ('', '.OBJ', '.obj'))
                code = maccode.code_resources(open(linked, 'rb').read(), rid)
                for c in code:
                    c.type = rtype
                resources += code
                continue
            if fmt in (b'DRVR', b'PROC'):
                fname, _, dname = name.partition('!')
                obj = find_file(fname, base, ('', '.OBJ', '.obj'))
                rname = (b'\0' + dname.encode('latin-1')) if dname else None
                resources.append(rsrcfork.Resource(rtype, rid, object_code(obj), attrs, rname))
                continue
            f = FORMATS.get(fmt.decode('latin-1'))
            if f is None:
                raise RMakerError('unsupported resource format %r' % fmt.decode('latin-1'))
            data = f(r, base, rid) if f is fmt_menu else f(r, base)
        except (RMakerError, ValueError, OSError) as e:
            raise RMakerError('line %d (%s %d): %s' % (r.lineno, rtype.decode('latin-1'), rid, e))
        rname = unescape(name) if name else None
        resources.append(rsrcfork.Resource(rtype, rid, data, attrs, rname))
    return outname, typecreator, resources


def build_file(resources: list[rsrcfork.Resource]) -> bytes:
    """the resource file, laid out as the Lisa RMaker writes it"""
    data = bytearray()
    offsets = []
    for res in resources:
        offsets.append(len(data))
        data += struct.pack('>L', len(res.data)) + res.data
    types: list[bytes] = []
    for res in resources:
        if res.type not in types:
            types.insert(0, res.type)               # the Resource Manager adds new types in front
    tl = bytearray(struct.pack('>h', len(types) - 1))
    refs = bytearray()
    names = bytearray()
    start = 2 + 8 * len(types)
    for t in types:
        idx = [i for i, res in enumerate(resources) if res.type == t]
        tl += t + struct.pack('>hH', len(idx) - 1, start + len(refs))
        for i in idx:
            res = resources[i]
            noff = -1
            if res.name is not None:
                noff = len(names)
                names += bytes([len(res.name)]) + res.name
            refs += struct.pack('>hhB', res.id, noff, res.attrs) + offsets[i].to_bytes(3, 'big') + bytes(4)
    mp = bytes(16) + bytes(4) + bytes(2) + bytes(2) + struct.pack('>HH', 28, 28 + len(tl) + len(refs))
    mp += bytes(tl) + bytes(refs) + bytes(names)
    doff = 256
    dlen = (doff + len(data) + 511) // 512 * 512 - doff
    moff = doff + dlen
    out = struct.pack('>LLLL', doff, moff, dlen, len(mp)) + bytes(240) + bytes(data).ljust(dlen, b'\0') + mp
    return out.ljust((len(out) + 511) // 512 * 512, b'\0')


def main() -> None:
    ap = argparse.ArgumentParser(description="compile a resource definition file, as the Lisa Workshop's RMaker does")
    ap.add_argument('file', help='the resource definition file (.TEXT is added if needed)')
    ap.add_argument('-o', '--output', help='the resource file to write (default: the name in the file)')
    ap.add_argument('-C', '--dir', default='.', help='the folder that plays the Lisa prefix volume (default: .)')
    args = ap.parse_args()
    try:
        src = find_file(args.file, args.dir) if not os.path.isfile(args.file) else args.file
        outname, typecreator, res = compile_r(src, args.dir)
        data = build_file(res)
    except (RMakerError, ValueError, OSError) as e:
        sys.exit('rmaker: %s' % e)
    out = args.output
    if not out:
        d, f = os.path.split(outname)
        hd = find_ci(os.path.join(args.dir, d)) if d else args.dir
        out = os.path.join(hd or os.path.join(args.dir, d), f)
    open(out, 'wb').write(data)
    if typecreator:
        open(out + '.finf', 'wb').write(typecreator.ljust(16, b'\0'))
    for r in res:
        print('%s %6d  %5d bytes%s' % (r.type.decode('latin-1'), r.id, len(r.data),
                                      '' if r.name is None else '  ' + repr(r.name.decode('latin-1'))))
    print('%s: %d resources, %d bytes' % (out, len(res), len(data)))


if __name__ == '__main__':
    main()
