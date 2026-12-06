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


def finder_info(ftype: str, creator: str, bundle: bool) -> bytes:
    flags = FINDER_INITED | (FINDER_BUNDLE if bundle else 0)
    return (ftype.ljust(4)[:4].encode('mac_roman') + creator.ljust(4)[:4].encode('mac_roman')
            + struct.pack('>HLH', flags, 0, 0))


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
            volname, boot = vol.name, vol.boot
            files = vol.files
        else:
            volname, boot, files = args.volume or macname, b'', []
            if args.boot_from:
                bvol = mfs.MFSVolume(mfs.read_image(args.boot_from))
                boot = bvol.boot
                files = [f for f in bvol.files if f.name in ('System', 'Finder')]
                if len(files) != 2:
                    raise ValueError('%s has no System and Finder' % args.boot_from)
        new = [app] + extra
        names = {f.name.lower() for f in new}
        files = [f for f in files if f.name.lower() not in names] + new
        data = mfs.build_image(volname, files, boot)
        out = mfs.dc42(data) if args.disk.lower().endswith('.dc42') else data
    except (OSError, ValueError) as e:
        sys.exit('maccom: %s' % e)
    open(args.disk, 'wb').write(out)
    print('%s: %r (%s %s%s, %d bytes) on volume %r with %d files' % (
        args.disk, macname, args.type, args.creator, ', bundle' if args.bundle else '',
        len(app.rsrc), volname, len(files)))


if __name__ == '__main__':
    main()
