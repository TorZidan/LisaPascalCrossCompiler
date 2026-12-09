#!/usr/bin/env python3
"""mfs - read and write Macintosh MFS (400K "flat" file system) disk images.

    mfs.py list   IMAGE                 list the files (type, creator, fork sizes)
    mfs.py dump   IMAGE [DIR]           write each file's data fork to DIR/NAME,
                                        its resource fork to DIR/NAME.rsrc and its
                                        Finder info to DIR/NAME.finf (16 bytes)
    mfs.py create IMAGE VOLNAME FILE... make a new 400K disk image holding FILEs
                                        (see "Files to add" below)

IMAGE is a DiskCopy 4.2 image (.dc42, 84-byte header, then 800 x 512-byte
sectors, then 12-byte tags) or a raw 409,600-byte image (.dsk/.img).

Files to add: each FILE is a host path NAME, with an optional NAME.rsrc
(resource fork) and NAME.finf (16 bytes of Finder info: type, creator, flags,
location, folder) next to it, as written by `dump`.  A FILE argument of the
form PATH=MACNAME stores PATH under the Macintosh name MACNAME.

The MFS layout (Inside Macintosh II-119..123, "Data Organization on Volumes"):
  block 0-1   boot blocks (zero unless the disk is a startup disk)
  block 2     Master Directory Block: drSigWord $D2D7, ..., drVN, then the
              volume allocation block map (12-bit entries: 0 free, 1 last
              block of a file, otherwise the next block of the file)
  drDirSt     file directory (drBlLen blocks): entries never cross a
              512-byte block; a flFlags byte of 0 ends a directory block
  drAlBlSt    allocation block 2 (the first one)
"""
from __future__ import annotations

import os
import struct
import sys
import time

SECTOR = 512
SECTORS = 800                      # a 400K single-sided disk
DC42_HEADER = 84
MFS_SIG = 0xD2D7
MAC_EPOCH = 2082844800             # seconds from 1904-01-01 to 1970-01-01


def mac_now() -> int:
    """the current time in Macintosh seconds (since 1 Jan 1904, local)"""
    t = time.time()
    return (int(t - time.timezone) + MAC_EPOCH) & 0xFFFFFFFF


class MFSFile:
    """one file of an MFS volume"""

    def __init__(self, name: str, finfo: bytes, data: bytes, rsrc: bytes,
                 fnum: int = 0, crdate: int = 0, mddate: int = 0, flags: int = 0x80):
        self.name = name
        self.finfo = finfo if len(finfo) == 16 else (finfo + bytes(16))[:16]
        self.data = data
        self.rsrc = rsrc
        self.fnum = fnum
        self.crdate = crdate
        self.mddate = mddate
        self.flags = flags

    @property
    def ftype(self) -> str:
        return self.finfo[0:4].decode('mac_roman')

    @property
    def creator(self) -> str:
        return self.finfo[4:8].decode('mac_roman')

    @property
    def finder_flags(self) -> int:
        return struct.unpack('>H', self.finfo[8:10])[0]


def read_image(path: str) -> bytes:
    """the 409,600 bytes of sector data of a .dc42 or raw image"""
    raw = open(path, 'rb').read()
    if len(raw) == SECTORS * SECTOR:
        return raw
    if len(raw) >= DC42_HEADER + SECTORS * SECTOR and raw[0x52:0x54] == b'\x01\x00':
        return raw[DC42_HEADER:DC42_HEADER + SECTORS * SECTOR]
    raise ValueError('%s: not a 400K raw or DiskCopy 4.2 image' % path)


class MFSVolume:
    """an MFS volume read from a disk image"""

    def __init__(self, disk: bytes):
        self.disk = disk
        mdb = disk[2 * SECTOR:3 * SECTOR]
        (self.sig, self.crdate, self.lsbkup, self.atrb, self.nmfls, self.dirst,
         self.bllen, self.nmalblks, self.alblksiz, self.clpsiz, self.alblst,
         self.nxtfnum, self.freebks) = struct.unpack('>HIIHHHHHIIHIH', mdb[:36])
        if self.sig != MFS_SIG:
            raise ValueError('not an MFS volume (signature $%04X)' % self.sig)
        self.name = mdb[37:37 + mdb[36]].decode('mac_roman')
        self.boot = disk[:2 * SECTOR]
        # the block map follows the MDB's first 64 bytes, and may continue
        # into the next sector(s), up to the directory
        mapbytes = disk[2 * SECTOR + 64:self.dirst * SECTOR]
        self.map = []
        for i in range(self.nmalblks):
            off = (i * 12) // 8
            v = (mapbytes[off] << 8) | mapbytes[off + 1]
            self.map.append((v >> 4) if i % 2 == 0 else (v & 0xFFF))
        self.files = list(self._read_dir())

    def _chain(self, start: int, length: int) -> bytes:
        out = bytearray()
        b = start
        while b not in (0, 1) and len(out) < length:
            off = self.alblst * SECTOR + (b - 2) * self.alblksiz
            out += self.disk[off:off + self.alblksiz]
            b = self.map[b - 2]
        return bytes(out[:length])

    def _read_dir(self):
        for blk in range(self.dirst, self.dirst + self.bllen):
            sec = self.disk[blk * SECTOR:(blk + 1) * SECTOR]
            p = 0
            while p + 51 <= SECTOR and sec[p] & 0x80:
                flags = sec[p]
                finfo = sec[p + 2:p + 18]
                fnum, stblk, lglen, pylen, rstblk, rlglen, rpylen, crdat, mddat = \
                    struct.unpack('>IHIIHIIII', sec[p + 18:p + 50])
                n = sec[p + 50]
                name = sec[p + 51:p + 51 + n].decode('mac_roman')
                yield MFSFile(name, finfo, self._chain(stblk, lglen),
                              self._chain(rstblk, rlglen), fnum, crdat, mddat, flags)
                p += 51 + n
                p += p & 1


def build_image(volname: str, files: list[MFSFile], boot: bytes = b'', crdate: int = 0) -> bytes:
    """a new 400K MFS volume with files (as the Finder initializes a disk:
    12-block directory at block 4, 1K allocation blocks from block 16).
    crdate: the volume's creation date (default: now); its modification
    date is now (MFS keeps it in drLsBkUp, which the Finder shows as the
    disk's "Modified" date)"""
    dirst, bllen, alblst, alblksiz = 4, 12, 16, 1024
    nmalblks = 391                  # as on the Finder's 400K disks (the last 1K is not used)
    disk = bytearray(SECTORS * SECTOR)
    disk[:len(boot)] = boot[:2 * SECTOR]
    bmap = [0] * nmalblks
    nextblk = [2]

    def alloc(content: bytes) -> tuple[int, int]:
        """write content into consecutive allocation blocks: (start, physical length)"""
        if not content:
            return 0, 0
        n = (len(content) + alblksiz - 1) // alblksiz
        start = nextblk[0]
        if start - 2 + n > nmalblks:
            raise ValueError('the files do not fit on a 400K disk')
        for i in range(n):
            b = start + i
            bmap[b - 2] = b + 1 if i < n - 1 else 1
        off = alblst * SECTOR + (start - 2) * alblksiz
        disk[off:off + len(content)] = content
        nextblk[0] += n
        return start, n * alblksiz

    now = mac_now()
    entries = []
    fnum = 1
    for f in files:
        ds, dp = alloc(f.data)
        rs, rp = alloc(f.rsrc)
        nm = f.name.encode('mac_roman')[:63]
        e = struct.pack('>BB16sIHIIHIIII', 0x80, 0, f.finfo, fnum, ds, len(f.data), dp,
                        rs, len(f.rsrc), rp, f.crdate or now, f.mddate or now)
        e += bytes([len(nm)]) + nm
        if len(e) & 1:
            e += b'\0'
        entries.append(e)
        fnum += 1
    # directory: entries never cross a 512-byte block
    blk, p = dirst, 0
    for e in entries:
        if p + len(e) > SECTOR:
            blk, p = blk + 1, 0
            if blk >= dirst + bllen:
                raise ValueError('too many files for the directory')
        off = blk * SECTOR + p
        disk[off:off + len(e)] = e
        p += len(e)
    used = nextblk[0] - 2
    vn = volname.encode('mac_roman')[:27]
    mdb = struct.pack('>HIIHHHHHIIHIH', MFS_SIG, crdate or now, now, 0, len(files), dirst, bllen,
                      nmalblks, alblksiz, 8 * alblksiz, alblst, fnum, nmalblks - used)
    mdb += bytes([len(vn)]) + vn.ljust(27, b'\0')
    # the 12-bit block map
    bits = bytearray((nmalblks * 12 + 7) // 8 + 1)
    for i, v in enumerate(bmap):
        off = (i * 12) // 8
        if i % 2 == 0:
            bits[off] = v >> 4
            bits[off + 1] = (bits[off + 1] & 0x0F) | ((v & 0xF) << 4)
        else:
            bits[off] = (bits[off] & 0xF0) | (v >> 8)
            bits[off + 1] = v & 0xFF
    blob = mdb + bits
    disk[2 * SECTOR:2 * SECTOR + len(blob)] = blob
    return bytes(disk)


def dc42(data: bytes, name: str = '-not a Macintosh disk-') -> bytes:
    """wrap 409,600 bytes of sector data in a DiskCopy 4.2 header (no tags)"""
    def checksum(b: bytes) -> int:
        s = 0
        for i in range(0, len(b), 2):
            s = (s + ((b[i] << 8) | b[i + 1])) & 0xFFFFFFFF
            s = ((s >> 1) | ((s & 1) << 31)) & 0xFFFFFFFF
        return s
    nm = name.encode('mac_roman')[:63]
    hdr = bytes([len(nm)]) + nm.ljust(63, b'\0')
    hdr += struct.pack('>IIIIBBH', len(data), 0, checksum(data), 0, 0, 2, 0x0100)
    return hdr + data


def read_host_file(arg: str) -> MFSFile:
    path, _, macname = arg.partition('=')
    data = open(path, 'rb').read() if os.path.exists(path) else b''
    rsrc = open(path + '.rsrc', 'rb').read() if os.path.exists(path + '.rsrc') else b''
    finf = open(path + '.finf', 'rb').read() if os.path.exists(path + '.finf') else bytes(16)
    if not data and not rsrc:
        raise FileNotFoundError(path)
    return MFSFile(macname or os.path.basename(path), finf, data, rsrc)


def safe_host_name(name: str) -> str:
    return name.replace('/', ':').replace('\0', '')


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ('list', 'dump', 'create'):
        print(__doc__.strip())
        return 2
    cmd, image = argv[0], argv[1]
    if cmd == 'create':
        if len(argv) < 3:
            print('usage: mfs.py create IMAGE VOLNAME FILE...')
            return 2
        files = [read_host_file(a) for a in argv[3:]]
        data = build_image(argv[2], files)
        out = dc42(data) if image.lower().endswith('.dc42') else data
        open(image, 'wb').write(out)
        print('%s: %d files, volume %r' % (image, len(files), argv[2]))
        return 0
    vol = MFSVolume(read_image(image))
    if cmd == 'list':
        print('Volume %r: %d files, %d x %d-byte allocation blocks, %d free'
              % (vol.name, len(vol.files), vol.nmalblks, vol.alblksiz, vol.freebks))
        for f in vol.files:
            print('  %-4s %-4s %04X %7d %7d  %s' % (f.ftype, f.creator, f.finder_flags,
                                                   len(f.data), len(f.rsrc), f.name))
        return 0
    out = argv[2] if len(argv) > 2 else os.path.join('/tmp', 'MFSDump')
    os.makedirs(out, exist_ok=True)
    for f in vol.files:
        base = os.path.join(out, safe_host_name(f.name))
        if f.data:
            open(base, 'wb').write(f.data)
        if f.rsrc:
            open(base + '.rsrc', 'wb').write(f.rsrc)
        open(base + '.finf', 'wb').write(f.finfo)
    print('%d files dumped to %s' % (len(vol.files), out))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
