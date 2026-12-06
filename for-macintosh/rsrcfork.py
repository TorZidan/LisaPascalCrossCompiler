#!/usr/bin/env python3
"""rsrcfork - read, write and dump Macintosh resource forks.

    rsrcfork.py FILE.rsrc            list the resources (type, ID, attributes, size, name)
    rsrcfork.py -x FILE.rsrc [DIR]   also write each resource to DIR/TYPE_ID.bin
    rsrcfork.py -c A.rsrc B.rsrc     compare two resource forks resource by resource

Format (Inside Macintosh I-128..130, "Format of a Resource File"):
  header (16 bytes): offset of resource data, offset of resource map,
                     length of resource data, length of resource map
  (the header is followed by 240 bytes for the system's use: 256 in all)
  resource data:     each resource is a 4-byte length followed by its bytes
  resource map:      a copy of the header (16), handle to next map (4),
                     file reference number (2), map attributes (2),
                     offset from the map to the type list (2),
                     offset from the map to the name list (2),
                     type list: number of types - 1 (2), then per type
                       the type (4), number of resources - 1 (2), offset from
                       the type list to its reference list (2),
                     reference lists: per resource the ID (2), offset from the
                       name list to its name or -1 (2), attributes (1),
                       offset from the resource data to its data (3), handle (4),
                     name list: Pascal strings
"""
from __future__ import annotations

import os
import struct
import sys

# resource attributes
RES_SYS_HEAP = 0x40
RES_PURGEABLE = 0x20
RES_LOCKED = 0x10
RES_PROTECTED = 0x08
RES_PRELOAD = 0x04
RES_CHANGED = 0x02


class Resource:
    def __init__(self, rtype: bytes, rid: int, data: bytes, attrs: int = 0, name: bytes | None = None):
        self.type = rtype
        self.id = rid
        self.data = data
        self.attrs = attrs
        self.name = name

    def __repr__(self) -> str:
        return 'Resource(%r, %d, %d bytes, attrs=$%02X, name=%r)' % (
            self.type, self.id, len(self.data), self.attrs, self.name)


def parse(fork: bytes) -> list[Resource]:
    """the resources of a resource fork, in map order"""
    if len(fork) < 16:
        return []
    doff, moff, dlen, mlen = struct.unpack('>IIII', fork[:16])
    m = fork[moff:moff + mlen]
    tl_off, nl_off = struct.unpack('>HH', m[24:28])
    ntypes = (struct.unpack('>H', m[tl_off:tl_off + 2])[0] + 1) & 0xFFFF
    out = []
    for t in range(ntypes):
        e = m[tl_off + 2 + 8 * t:tl_off + 10 + 8 * t]
        rtype = e[:4]
        n, ref = struct.unpack('>HH', e[4:8])
        for r in range(n + 1):
            re = m[tl_off + ref + 12 * r:tl_off + ref + 12 * r + 12]
            rid, noff = struct.unpack('>hh', re[:4])
            attrs = re[4]
            off = int.from_bytes(re[5:8], 'big')
            ln = struct.unpack('>I', fork[doff + off:doff + off + 4])[0]
            data = fork[doff + off + 4:doff + off + 4 + ln]
            name = None
            if noff != -1:
                p = nl_off + noff
                name = m[p + 1:p + 1 + m[p]]
            out.append(Resource(rtype, rid, data, attrs, name))
    return out


def build(resources: list[Resource], map_attrs: int = 0) -> bytes:
    """a resource fork holding resources.  Types are listed in order of first
    appearance; resources of a type in their order in the list; data in list
    order.  (RMaker and the Resource Manager build the map this way.)"""
    data = bytearray()
    offsets = []
    for r in resources:
        offsets.append(len(data))
        data += struct.pack('>I', len(r.data)) + r.data
    types: list[bytes] = []
    bytype: dict[bytes, list[int]] = {}
    for i, r in enumerate(resources):
        if r.type not in bytype:
            types.append(r.type)
            bytype[r.type] = []
        bytype[r.type].append(i)
    names = bytearray()
    tl = bytearray(struct.pack('>H', (len(types) - 1) & 0xFFFF))
    refs = bytearray()
    reflist_start = 2 + 8 * len(types)
    for t in types:
        tl += t + struct.pack('>HH', len(bytype[t]) - 1, reflist_start + len(refs))
        for i in bytype[t]:
            r = resources[i]
            noff = -1
            if r.name is not None:
                noff = len(names)
                names += bytes([len(r.name)]) + r.name
            refs += struct.pack('>hhB', r.id, noff, r.attrs) + offsets[i].to_bytes(3, 'big') + bytes(4)
    doff = 256
    mapb = bytearray(16) + bytes(4) + bytes(2) + struct.pack('>H', map_attrs)
    mapb += struct.pack('>HH', 28, 28 + len(tl) + len(refs))
    mapb += tl + refs + names
    moff = doff + len(data)
    hdr = struct.pack('>IIII', doff, moff, len(data), len(mapb))
    mapb[:16] = hdr
    return hdr + bytes(240) + bytes(data) + bytes(mapb)


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.strip())
        return 2
    if argv[0] == '-c':
        a, b = parse(open(argv[1], 'rb').read()), parse(open(argv[2], 'rb').read())
        ka = {(r.type, r.id): r for r in a}
        kb = {(r.type, r.id): r for r in b}
        same = True
        for k in sorted(set(ka) | set(kb)):
            ra, rb = ka.get(k), kb.get(k)
            label = '%s %d' % (k[0].decode('mac_roman'), k[1])
            if ra is None or rb is None:
                print('%-12s only in %s' % (label, argv[1] if rb is None else argv[2]))
                same = False
            elif ra.data != rb.data:
                diffs = [i for i in range(min(len(ra.data), len(rb.data))) if ra.data[i] != rb.data[i]]
                print('%-12s differs: %d vs %d bytes, %d differing bytes%s' % (
                    label, len(ra.data), len(rb.data), len(diffs),
                    (', first at $%X' % diffs[0]) if diffs else ''))
                same = False
            elif ra.attrs != rb.attrs or ra.name != rb.name:
                print('%-12s same data; attrs $%02X/$%02X, name %r/%r' % (
                    label, ra.attrs, rb.attrs, ra.name, rb.name))
                same = False
            else:
                print('%-12s identical (%d bytes)' % (label, len(ra.data)))
        return 0 if same else 1
    extract = argv[0] == '-x'
    if extract:
        argv = argv[1:]
    res = parse(open(argv[0], 'rb').read())
    for r in res:
        print('%s %6d  attrs $%02X %7d  %s' % (r.type.decode('mac_roman'), r.id, r.attrs, len(r.data),
                                              '' if r.name is None else repr(r.name.decode('mac_roman'))))
    if extract:
        out = argv[1] if len(argv) > 1 else '.'
        os.makedirs(out, exist_ok=True)
        for r in res:
            fn = '%s_%d.bin' % (r.type.decode('mac_roman').replace('/', ':').replace(' ', '_'), r.id)
            open(os.path.join(out, fn), 'wb').write(r.data)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
