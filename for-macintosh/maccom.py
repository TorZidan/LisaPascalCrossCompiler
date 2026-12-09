#!/usr/bin/env python3
"""maccom - copy a resource file made by rmaker.py onto a Macintosh 400K
disk image as an application, as the Lisa Workshop's MacCom does
("F(inder info Y(es L(isa->Mac", file type, creator, bundle bit).

    maccom.py [options] DISK.dc42 RSRC [MACNAME]

  -t TYPE      file type (default APPL)
  -c CREATOR   creator (default ????)
  -B           set the bundle bit (the application has a BNDL resource; set
               it when a creator is given, as Apple's exec files do)
  -v NAME      volume name of a new disk (default: MACNAME)
  -b BOOTDISK  make the new disk a startup disk: copy the boot blocks and
               the System and Finder files from BOOTDISK (e.g. the 5/85 Mac
               Build Disk), so the disk boots in a Macintosh emulator
  -d FILE      also copy a host file (data fork FILE, resource fork
               FILE.rsrc, Finder info FILE.finf, as mfs.py dump writes them)

DISK is a DiskCopy 4.2 image if its name ends in .dc42, otherwise a raw
409,600-byte image.  Use a raw image (e.g. DISK.dsk) for an emulator: Mini
vMac opens a .dc42 image locked, and the Finder can't boot from it.

Icons: the new files are placed in the disk window, in a grid of free
places (a file that replaces one keeps its place). On a new startup disk
(-b), System and Finder are in the disk window too, not in a folder: the
boot disk's folder names are in its DeskTop file, which is not copied.

RSRC becomes the resource fork of MACNAME (default: RSRC without its
extension).  If DISK exists, the file is added to it (replacing a file of
the same name) and the other files are kept; otherwise a new disk is made.
"""
from __future__ import annotations

import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mfs  # noqa: E402

FINDER_BUNDLE = 0x2000
FINDER_INITED = 0x0100


# Icon positions in the disk window (Finder info fdLocation, v then h, the
# icon's top left corner in the window), first free one first. The icon's
# name is centered under it and is wider than the icon, so h must leave room
# for it on the left: at h = 0 the name starts left of the window, and the
# Finder scrolls the window to the right, hiding the icon.
# (v, h) of an icon's top left corner in the disk window. A disk without a
# DeskTop file gets one from the Finder, which then shows the window scrolled
# about 35 pixels to the right (seen in Mini vMac/infinitemac with Finder 4.1):
# the first column is at 64, so that the icons and their names are in view
# and nothing needs scrolling.
ICON_SLOTS = [(v, h) for v in (24, 96, 168) for h in (64, 160, 256)]


def finder_info(ftype: str, creator: str, bundle: bool) -> bytes:
    flags = FINDER_INITED | (FINDER_BUNDLE if bundle else 0)
    return (ftype.ljust(4)[:4].encode('mac_roman') + creator.ljust(4)[:4].encode('mac_roman')
            + struct.pack('>HLH', flags, 0, 0))


def with_place(finfo: bytes, v: int, h: int, folder: int = 0) -> bytes:
    """finfo with the icon at (v, h) in folder (0: the disk window)"""
    return finfo[:10] + struct.pack('>hhh', v, h, folder)


def place(f: 'mfs.MFSFile', taken: set) -> None:
    """put f's icon in the disk window, at the first free slot"""
    for slot in ICON_SLOTS:
        if slot not in taken:
            break
    else:
        slot = (24 + 72 * (len(taken) // 3), 64 + 96 * (len(taken) % 3))
    taken.add(slot)
    f.finfo = with_place(f.finfo, *slot)


def location(f: 'mfs.MFSFile') -> tuple[int, int, int]:
    """(v, h, folder) of f's icon"""
    return struct.unpack('>hhh', f.finfo[10:16])


def main() -> None:
    ap = argparse.ArgumentParser(description='put an application on a Macintosh 400K disk image, as MacCom does')
    ap.add_argument('disk', help='the disk image (.dc42, or a raw 409,600-byte image)')
    ap.add_argument('rsrc', help='the resource file (rmaker.py output)')
    ap.add_argument('macname', nargs='?', help='the Macintosh file name (default: the resource file name)')
    ap.add_argument('-t', '--type', default='APPL', help='file type (default APPL)')
    ap.add_argument('-c', '--creator', default='????', help='creator (default ????)')
    ap.add_argument('-B', '--bundle', action='store_true', help='set the bundle bit')
    ap.add_argument('-v', '--volume', help='volume name of a new disk')
    ap.add_argument('-b', '--boot-from', help='make a new disk a startup disk with the System and Finder of this disk')
    ap.add_argument('-d', '--data-file', action='append', default=[], help='also copy this host file (mfs.py dump format)')
    args = ap.parse_args()
    macname = args.macname or os.path.splitext(os.path.basename(args.rsrc))[0]
    try:
        app = mfs.MFSFile(macname, finder_info(args.type, args.creator, args.bundle),
                          b'', open(args.rsrc, 'rb').read())
        extra = [mfs.read_host_file(p) for p in args.data_file]
        if os.path.exists(args.disk):
            vol = mfs.MFSVolume(mfs.read_image(args.disk))
            volname, boot, crdate = vol.name, vol.boot, vol.crdate
            files = vol.files
        else:
            volname, boot, files, crdate = args.volume or macname, b'', [], 0
            if args.boot_from:
                bvol = mfs.MFSVolume(mfs.read_image(args.boot_from))
                boot = bvol.boot
                files = [f for f in bvol.files if f.name in ('System', 'Finder')]
                if len(files) != 2:
                    raise ValueError('%s has no System and Finder' % args.boot_from)
                # On the boot disk they are in its System Folder, a folder
                # whose name is in that disk's DeskTop file, which is not
                # copied: the Finder would show them in a folder "Unnamed
                # #1". Put them in the disk window instead (placed below).
                for f in files:
                    f.finfo = with_place(f.finfo, 0, 0)
        new = [app] + extra
        old = {f.name.lower(): f for f in files}
        names = {f.name.lower() for f in new}
        files = [f for f in files if f.name.lower() not in names]
        # A file that replaces one of the same name keeps its icon's place;
        # the new files, then any file at (0, 0) of the disk window, get a
        # free place.
        taken = set()
        for f in files:
            v, h, folder = location(f)
            if folder == 0 and (v, h) != (0, 0):
                taken.add((v, h))
        for f in new:
            if f.name.lower() in old and location(old[f.name.lower()]) != (0, 0, 0):
                v, h, folder = location(old[f.name.lower()])
                f.finfo = with_place(f.finfo, v, h, folder)
            else:
                place(f, taken)
        for f in files:
            if location(f) == (0, 0, 0):
                place(f, taken)
        files = files + new
        data = mfs.build_image(volname, files, boot, crdate)
        out = mfs.dc42(data, volname) if args.disk.lower().endswith('.dc42') else data
    except (OSError, ValueError) as e:
        sys.exit('maccom: %s' % e)
    open(args.disk, 'wb').write(out)
    print('%s: %r (%s %s%s, %d bytes) on volume %r with %d files' % (
        args.disk, macname, args.type, args.creator, ', bundle' if args.bundle else '',
        len(app.rsrc), volname, len(files)))


if __name__ == '__main__':
    main()
