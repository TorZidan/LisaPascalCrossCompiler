#!/usr/bin/env python3
"""maclink - link a Macintosh program from Lisa Pascal and assembler object
files, as the Lisa Workshop 3.9 Linker does for code compiled with $M+.

    maclink.py -o OUT[.OBJ] [-r OUT.rsrc] [-m MAP.txt] INPUT ...

INPUTs are the program (compiled with {$M+}, or assembled) and the
Macintosh libraries, in link order, as on the Lisa; "<FILE" reads more names
from FILE[.TEXT], one per line, like Apple's Example/MinLink:

    maclink.py -o SAMPL SAMP <Example/MinLink

Names are looked up as lisalinker.py looks them up: in the current
directory, then in the boot folder ($LISA_BOOT).  Set LISA_BOOT to this
folder's lib directory (for-macintosh/lib) to find obj/QuickDraw, ... there.

The output is a Lisa-format linked program (OUT.OBJ, "xxxL.OBJ" in Apple's
exec files) for rmaker.py's "Type CODE" (or maccode.py) to turn into CODE
resources; -r also writes those CODE resources to a resource fork.

What differs from a Lisa link (linker/lisalinker.py does the rest):
  * References to a routine in another segment use the Macintosh jump table:
    JSR/JMP/PEA/LEA d(A5) with d = 32 + 8 * entry + 2, the entry's
    MOVE.W #seg,-(SP) instruction (Inside Macintosh II-61).  The entries
    are the Lisa jump table descriptors, in the same order.
  * Nothing else in the code is changed.  (The main program's LINK A5 keeps
    the value the compiler wrote: the Workshop 3.0 code generator writes 0 in
    a $M+ main program, as in the Menu, Grow and PicScrap examples, while
    Samp's was compiled by a later compiler that writes -(globals size).)
  * There are no intrinsic units: a Lisa intrinsic library in the input
    list is an error.
"""
from __future__ import annotations

import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'linker'))
import lisalinker  # noqa: E402
from lisalinker import LinkError, Linker, input_files, write_program  # noqa: E402
import maccode  # noqa: E402
import rsrcfork  # noqa: E402

def mac_jt_offset(lk: Linker):
    def offset(key):
        return maccode.JT_OFFSET + 8 * lk.desc_index[key] + 2
    return offset


def link(inputs: list[str]) -> tuple[Linker, bytes]:
    # '3.0' selects lisalinker's Lisa object-file profile (MMU numbering,
    # VersionCtrl, OSData), not a Workshop version: there is no separate 3.9
    # profile, and none of those fields end up in the Macintosh CODE resources,
    # which match those of Apple's examples built with the Workshop 3.9.
    lk = Linker(inputs, '3.0')
    lk.select()
    lk.place()
    lk.closure()
    if lk.units or lk.intrinsic:
        raise LinkError('a Lisa intrinsic library is in the input list: a Macintosh program '
                        'is linked with the Macintosh libraries only')
    lk.layout_globals()
    lk.build_jump_table()
    lk.patch(mac_jt_offset(lk))
    return lk, write_program(lk)


def write_map(lk: Linker, path: str) -> None:
    with open(path, 'w') as f:
        f.write('main program %s, globals %d bytes; unit globals %d bytes\n'
                % (lk.main.name.strip(), lk.main_size, lk.data_size))
        for unit, base in sorted(lk.unit_base.items(), key=lambda x: -x[1]):
            f.write('  unit globals %-8s A5%+d\n' % (unit, base))
        for n, s in enumerate(lk.segments, start=1):
            f.write('CODE %d  segment %r  %d bytes\n' % (n, s.name, len(s.image)))
            for m in s.modules:
                f.write('  $%05X %s\n' % (m.offset, m.name))
        for i, name in enumerate(lk.desc_names):
            f.write('jump table entry %3d  A5+$%04X  %s\n' % (i, maccode.JT_OFFSET + 8 * i, name))


def main() -> None:
    ap = argparse.ArgumentParser(description='link a Macintosh program as the Lisa Workshop 3.9 Linker does')
    ap.add_argument('inputs', nargs='+', help='object files and libraries, in link order ("<FILE" reads a list)')
    ap.add_argument('-o', '--output', required=True, help='the linked program (.OBJ is added)')
    ap.add_argument('-r', '--rsrc', help='also write the CODE resources to this resource fork')
    ap.add_argument('-m', '--map', help='write a link map')
    args = ap.parse_args()
    out = args.output if args.output.upper().endswith('.OBJ') else args.output + '.OBJ'
    out = lisalinker.find_ci(out) or out
    try:
        lk, data = link(input_files(args.inputs))
        for w in lk.warnings:
            print(w, file=sys.stderr)
        res = maccode.code_resources(data)
    except (LinkError, ValueError) as e:
        sys.exit('maclink: %s' % e)
    open(out, 'wb').write(data)
    if args.rsrc:
        open(args.rsrc, 'wb').write(rsrcfork.build(res))
    if args.map:
        write_map(lk, args.map)
    for r in res:
        print('CODE %d: %d bytes' % (r.id, len(r.data)))
    print('%s: %d bytes; globals %d bytes (main %d, units %d), %d jump table entries'
          % (out, len(data), maccode.below_a5_size(maccode.LinkedProgram(data)),
             lk.main_size, lk.data_size, len(lk.descriptors)))


if __name__ == '__main__':
    main()
